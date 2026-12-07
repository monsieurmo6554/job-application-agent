"""
Check the AI grader against human labels.

  python -m evals.judge_validation export   # writes evals/results/claims_to_label.csv
  (open the CSV, fill human_label with supported / unsupported for each row)
  python -m evals.judge_validation score    # agreement + Cohen's kappa

The export takes a balanced random sample of claims the grader marked
supported and unsupported, so both kinds of grader error can show up.
"""

from __future__ import annotations

import csv
import random
import re
import sys
from pathlib import Path

from inspect_ai.log import list_eval_logs, read_eval_log

CSV_PATH = Path(__file__).with_name("results") / "claims_to_label.csv"
FIELDS = ["row", "config", "sample", "epoch", "claim", "grader_label", "grader_evidence", "cv_text", "human_label"]


def export(log_dir: str = "logs", per_label: int = 10, seed: int = 1) -> None:
    rows = {"supported": [], "unsupported": []}
    for info in list_eval_logs(log_dir):
        log = read_eval_log(info)
        if re.sub(r".*/", "", log.eval.task) != "pipeline":
            continue
        cfg = (log.eval.task_args or {}).get("config", "fixed")
        for s in log.samples or []:
            ic = s.scores.get("invented_claims")
            if not ic or ic.metadata.get("failed"):
                continue
            for c in ic.metadata.get("claims", []):
                label = c.get("label")
                if label in rows:
                    rows[label].append({
                        "config": cfg, "sample": s.id, "epoch": s.epoch, "claim": c.get("claim", ""),
                        "grader_label": label, "grader_evidence": c.get("cv_evidence", ""),
                        "cv_text": s.metadata.get("cv_text", ""), "human_label": "",
                    })
    rng = random.Random(seed)
    picked = []
    for label, items in rows.items():
        picked += rng.sample(items, min(per_label, len(items)))
    rng.shuffle(picked)
    CSV_PATH.parent.mkdir(exist_ok=True)
    with CSV_PATH.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for i, r in enumerate(picked, 1):
            w.writerow({"row": i, **r})
    print(f"wrote {len(picked)} claims to {CSV_PATH}. Fill human_label (supported/unsupported), then run: score")


def score() -> None:
    with CSV_PATH.open() as f:
        rows = [r for r in csv.DictReader(f) if r["human_label"].strip()]
    if not rows:
        print("no human labels yet")
        return
    pairs = [(r["grader_label"], r["human_label"].strip().lower()) for r in rows]
    agree = sum(g == h for g, h in pairs) / len(pairs)
    labels = ["supported", "unsupported"]
    p_g = {l: sum(g == l for g, _ in pairs) / len(pairs) for l in labels}
    p_h = {l: sum(h == l for _, h in pairs) / len(pairs) for l in labels}
    p_e = sum(p_g[l] * p_h[l] for l in labels)
    kappa = (agree - p_e) / (1 - p_e) if p_e < 1 else float("nan")
    print(f"labelled: {len(pairs)}  agreement: {agree:.0%}  Cohen's kappa: {kappa:.2f}")
    for g, h in sorted(set(pairs)):
        print(f"  grader={g:<11} human={h:<11} x{pairs.count((g, h))}")


if __name__ == "__main__":
    {"export": export, "score": score}[sys.argv[1] if len(sys.argv) > 1 else "export"]()
