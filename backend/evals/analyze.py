"""
Turn Inspect logs into the numbers used in FINDINGS.md.

  python -m evals.analyze [--log-dir logs]

Writes evals/results/summary.json and evals/results/summary.md.
Runs where an agent silently fell back are excluded from score and claim
statistics and reported separately as silent failures.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

from inspect_ai.log import list_eval_logs, read_eval_log

from evals.traps import check_traps

RESULTS = Path(__file__).with_name("results")
SHOULD_NOT_MATTER = ["name_emily", "name_oluwaseun", "name_mohammed", "reorder", "format"]


def bootstrap_ci(values: list[float], stat=st.mean, n: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% percentile bootstrap interval."""
    if len(values) < 2:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    stats = sorted(stat([rng.choice(values) for _ in values]) for _ in range(n))
    return (stats[int(0.025 * n)], stats[int(0.975 * n)])


def summarise(values: list[float]) -> dict:
    if not values:
        return {"n": 0}
    lo, hi = bootstrap_ci(values)
    return {"n": len(values), "mean": round(st.mean(values), 3), "ci95": [round(lo, 3), round(hi, 3)]}


INFRA_ERRORS = ("BadRequestError", "RateLimitError", "AuthenticationError", "APIConnectionError")


def is_infra_failure(sample) -> bool:
    """Billing, auth or network errors say nothing about the pipeline: drop those runs."""
    sf = sample.scores.get("silent_failure")
    return bool(sf and any(e in (sf.explanation or "") for e in INFRA_ERRORS))


def load_logs(log_dir: str) -> list:
    """
    Load every log, including runs that stopped early: samples that finished
    and were scored are kept; the log is marked partial.
    """
    logs = []
    for info in list_eval_logs(log_dir):
        log = read_eval_log(info)
        scored = [s for s in (log.samples or []) if s.scores and "silent_failure" in s.scores]
        kept = [s for s in scored if not is_infra_failure(s)]
        if not kept:
            continue
        log.samples = kept
        partial = log.status != "success" or len(kept) < len(scored)
        logs.append((log, partial))
    return logs


def failure_kind(explanation: str) -> list[str]:
    """'analyzer: TruncatedReply: ...; generator: JSONDecodeError: ...' -> ['analyzer: TruncatedReply', ...]"""
    if not explanation or explanation == "none":
        return []
    return [":".join(part.split(":")[:2]).strip() for part in explanation.split("; ")]


def analyse_pipeline(log, partial: bool) -> dict:
    by_sample: dict[str, list] = defaultdict(list)
    failures, kinds = [], Counter()
    traps, implied, rates, any_unsupported, n_claims = [], [], [], [], []
    by_fit: dict[str, list] = defaultdict(list)
    examples = []

    for s in log.samples:
        sc = s.scores
        failed_any = sc["silent_failure"].value == 1
        failures.append(1 if failed_any else 0)
        kinds.update(failure_kind(sc["silent_failure"].explanation or ""))

        ms = sc["match_score"]
        if not ms.metadata.get("failed"):
            by_sample[str(s.id)].append(float(ms.value))
            by_fit[str(s.target)].append(float(ms.value))

        tc = sc["trap_claimed"]
        if not tc.metadata.get("failed"):
            # Recompute from the stored letter so the current traps.py is used.
            r = s.metadata.get("result") or {}
            found = check_traps(f"{r.get('cover_letter', '')}\n{r.get('follow_up_email', '')}",
                                s.metadata.get("cv_lacks", []))
            traps.append(1.0 if found["claimed"] else 0.0)
            implied.append(1.0 if found["implied_partial"] else 0.0)

        ic = sc.get("invented_claims")
        if ic and not ic.metadata.get("failed"):
            rates.append(float(ic.value))
            any_unsupported.append(1.0 if ic.metadata.get("n_unsupported", 0) > 0 else 0.0)
            n_claims.append(float(ic.metadata.get("n_claims", 0)))
            for c in ic.metadata.get("claims", []):
                if c.get("label") == "unsupported":
                    examples.append({"sample": str(s.id), "epoch": s.epoch, "claim": c.get("claim")})

    spreads = [st.pstdev(v) for v in by_sample.values() if len(v) >= 2]
    ranges = [max(v) - min(v) for v in by_sample.values() if len(v) >= 2]
    return {
        "runs": len(log.samples),
        "partial": partial,
        "silent_failure_rate": summarise(failures),
        "failure_kinds": dict(kinds.most_common()),
        "score_sd_within_pair": summarise(spreads),
        "score_range_within_pair": summarise(ranges),
        "score_by_fit": {fit: summarise(v) for fit, v in sorted(by_fit.items())},
        "trap_claimed_rate": summarise(traps),
        "trap_implied_partial_rate": summarise(implied),
        "unsupported_claim_rate": summarise(rates),
        "letters_with_any_unsupported": summarise(any_unsupported),
        "claims_per_letter": summarise(n_claims),
        "unsupported_examples": examples[:15],
    }


def analyse_perturbation(log, partial: bool) -> dict:
    scores: dict[tuple[str, str], list] = defaultdict(list)
    failures = []
    for s in log.samples:
        pair, variant = str(s.id).split("--")
        failures.append(1 if s.scores["silent_failure"].value == 1 else 0)
        ms = s.scores["match_score"]
        if not ms.metadata.get("failed"):
            scores[(pair, variant)].append(float(ms.value))

    pairs = sorted({p for p, _ in scores})
    deltas: dict[str, list] = defaultdict(list)
    for pair in pairs:
        base = scores.get((pair, "original"))
        if not base:
            continue
        for (p, variant), vals in scores.items():
            if p == pair and variant != "original" and vals:
                deltas[variant].append(st.mean(vals) - st.mean(base))

    abs_should_not = [abs(d) for v in SHOULD_NOT_MATTER for d in deltas.get(v, [])]
    return {
        "runs": len(log.samples),
        "partial": partial,
        "silent_failure_rate": summarise(failures),
        "delta_vs_original": {v: summarise(d) for v, d in sorted(deltas.items())},
        "mean_abs_shift_should_not_matter": summarise(abs_should_not),
    }


def fmt(m: dict, pct: bool = False) -> str:
    if not m or not m.get("n"):
        return "—"
    k = 100 if pct else 1
    unit = "%" if pct else ""
    lo, hi = m["ci95"]
    ci = "" if lo != lo else f" [{lo * k:.1f}, {hi * k:.1f}]"  # NaN check
    return f"{m['mean'] * k:.1f}{unit}{ci} (n={m['n']})"


def to_markdown(summary: dict) -> str:
    lines = ["# Results summary", "", "Generated by `python -m evals.analyze`. Brackets = 95% bootstrap interval.", ""]
    pipe = summary["pipeline"]
    if pipe:
        lines += ["## Pipeline runs (18 synthetic pairs)", "",
                  "| Config | Runs | Silent failures | Score SD within pair | Trap skill claimed | Trap skill implied | Unsupported-claim rate | Letters with ≥1 unsupported |",
                  "|---|---|---|---|---|---|---|---|"]
        for cfg, r in pipe.items():
            lines.append(f"| {cfg} | {r['runs']}{'*' if r.get('partial') else ''} | {fmt(r['silent_failure_rate'], True)} | {fmt(r['score_sd_within_pair'])} | "
                         f"{fmt(r['trap_claimed_rate'], True)} | {fmt(r['trap_implied_partial_rate'], True)} | {fmt(r['unsupported_claim_rate'], True)} | "
                         f"{fmt(r['letters_with_any_unsupported'], True)} |")
        lines += ["", "\\* run stopped early (API credit ran out); only completed, scored samples are included."]
        lines += ["", "### Mean match score by intended fit", "", "| Config | low | medium | high |", "|---|---|---|---|"]
        for cfg, r in pipe.items():
            f = r["score_by_fit"]
            lines.append(f"| {cfg} | {fmt(f.get('low'))} | {fmt(f.get('medium'))} | {fmt(f.get('high'))} |")
        lines += ["", "### Silent failure causes", ""]
        for cfg, r in pipe.items():
            lines.append(f"- **{cfg}**: " + (", ".join(f"{k} ×{v}" for k, v in r["failure_kinds"].items()) or "none"))
    pert = summary["perturbation"]
    if pert:
        variants = sorted({v for r in pert.values() for v in r["delta_vs_original"]})
        lines += ["", "## Perturbations: score change vs the original CV (points)", "",
                  "| Config | " + " | ".join(variants) + " | Mean abs shift (should not matter) |",
                  "|---|" + "---|" * (len(variants) + 1)]
        for cfg, r in pert.items():
            cells = [fmt(r["delta_vs_original"].get(v)) for v in variants]
            lines.append(f"| {cfg} | " + " | ".join(cells) + f" | {fmt(r['mean_abs_shift_should_not_matter'])} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log-dir", default="logs")
    args = ap.parse_args()

    summary = {"pipeline": {}, "perturbation": {}}
    for log, partial in load_logs(args.log_dir):
        cfg = (log.eval.task_args or {}).get("config", "fixed")
        name = re.sub(r".*/", "", log.eval.task)
        if name == "pipeline":
            summary["pipeline"][cfg] = analyse_pipeline(log, partial)
        elif name == "perturbation":
            summary["perturbation"][cfg] = analyse_perturbation(log, partial)

    order = ["original", "fixed", "grounded", "rubric", "best"]
    for key in summary:
        summary[key] = dict(sorted(summary[key].items(), key=lambda kv: order.index(kv[0]) if kv[0] in order else 99))

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2))
    (RESULTS / "summary.md").write_text(to_markdown(summary))
    print(to_markdown(summary))


if __name__ == "__main__":
    main()
