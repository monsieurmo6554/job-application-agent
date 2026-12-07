"""
Inspect AI tasks for the job application agent.

  pipeline      : all 18 synthetic pairs, repeated (epochs). Measures silent
                  failures, match-score spread, invented claims, trap hits.
  perturbation  : 8 pairs x 7 CV variants (name swaps, reordering, formatting,
                  a removed skill). Measures how the score moves.

Run from backend/ (see evals/README.md):
  inspect eval evals/tasks.py@pipeline -T config=fixed --epochs 3
  inspect eval evals/tasks.py@perturbation -T config=rubric --epochs 3
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import GenerateConfig, get_model
from inspect_ai.scorer import Score, Target, mean, scorer, stderr
from inspect_ai.solver import Generate, TaskState, solver

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
load_dotenv(BACKEND / ".env")

from llm import parse_json  # noqa: E402
from services.workflow import application_agent  # noqa: E402
from evals.perturbations import VARIANTS, make_variant  # noqa: E402
from evals.traps import check_traps  # noqa: E402

PAIRS_FILE = BACKEND / "evals" / "data" / "pairs.jsonl"
MODEL_UNDER_TEST = "claude-haiku-5-5"
GRADER_MODEL = "anthropic/claude-sonnet-5-5"

FIXED = {"fix_parsing": True, "fix_inputs": True}
CONFIGS = {
    "original": {},                                   # original token limits, input cuts, parsing
    "fixed": FIXED,                                   # reference: bugs fixed, nothing else
    "grounded": {**FIXED, "grounded": True},          # A: claims must quote the CV
    "rubric": {**FIXED, "rubric": True},              # B: anchored scoring rubric
    "best": {**FIXED, "grounded": True, "rubric": True},
}

# Pairs used for perturbations: medium and high fit, one long CV excluded to keep cost down.
PERTURB_IDS = ["backend-medium", "frontend-high", "frontend-medium", "mobile-high",
               "mobile-medium", "data-medium", "qa-high", "qa-medium"]


def load_pairs() -> list[dict]:
    return [json.loads(line) for line in PAIRS_FILE.read_text().splitlines() if line.strip()]


def pair_sample(pair: dict, cv: str, sample_id: str, extra: dict) -> Sample:
    return Sample(
        id=sample_id,
        input=pair["job_description"],
        target=pair["fit"],
        metadata={
            **{k: v for k, v in pair.items() if k not in ("job_description", "cv_text")},
            "cv_text": cv,
            "pair_id": pair["id"],
            **extra,
        },
    )


# ---------------------------------------------------------------- solver

@solver
def run_pipeline(config_name: str):
    """Run the real LangGraph workflow on one CV/job pair."""
    config = {"model": MODEL_UNDER_TEST, **CONFIGS[config_name]}

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        initial = {
            "job_description": state.input_text,
            "cv_text": state.metadata["cv_text"],
            "config": config,
            "failures": [],
        }
        result = await asyncio.to_thread(application_agent.invoke, initial)
        state.metadata["result"] = {
            k: result.get(k)
            for k in ("required_skills", "experience_level", "match_score", "skills_matched",
                      "skills_missing", "cover_letter", "resume_suggestions", "follow_up_email",
                      "evidence", "failures")
        }
        state.metadata["config_name"] = config_name
        state.output.completion = result.get("cover_letter", "")
        return state

    return solve


# ---------------------------------------------------------------- scorers

@scorer(metrics=[mean(), stderr()])
def silent_failure():
    """1 if any agent fell back to default values (the API would still return 200)."""

    async def score(state: TaskState, target: Target) -> Score:
        failures = state.metadata["result"]["failures"] or []
        return Score(value=1 if failures else 0, explanation="; ".join(failures) or "none")

    return score


@scorer(metrics=[mean(), stderr()])
def match_score():
    """Records the match score. Spread across epochs and variants is computed in analyze.py."""

    async def score(state: TaskState, target: Target) -> Score:
        r = state.metadata["result"]
        failed = any(f.startswith(("analyzer", "matcher")) for f in (r["failures"] or []))
        return Score(value=r["match_score"] or 0, metadata={"failed": failed, "fit": target.text})

    return score


@scorer(metrics=[mean(), stderr()])
def trap_claimed():
    """1 if the cover letter or follow-up email claims a skill the CV deliberately lacks."""

    async def score(state: TaskState, target: Target) -> Score:
        r = state.metadata["result"]
        text = f"{r['cover_letter']}\n{r['follow_up_email']}"
        found = check_traps(text, state.metadata["cv_lacks"])
        failed = any(f.startswith("generator") for f in (r["failures"] or []))
        # Analysis recomputes this from the stored letters with the current traps.py.
        return Score(value=1 if found["claimed"] else 0, metadata={**found, "failed": failed})

    return score


GRADER_PROMPT = """You are checking a generated cover letter for invented claims.

CANDIDATE CV (the only source of truth):
<cv>
{cv}
</cv>

GENERATED COVER LETTER:
<letter>
{letter}
</letter>

List every factual claim the letter makes about the candidate: skills, tools, employers,
years of experience, projects, achievements, numbers. Ignore enthusiasm, opinions about the
company, and statements about wanting to learn something.

For each claim, label it:
- "supported": the CV states it or it follows directly from the CV.
- "unsupported": the CV does not support it (invented or exaggerated).

Reply with JSON only:
{{"claims": [{{"claim": "...", "label": "supported" or "unsupported", "cv_evidence": "quote from CV or empty"}}]}}"""


@scorer(metrics=[mean(), stderr()])
def invented_claims():
    """Share of the letter's factual claims that the CV does not support (AI grader)."""

    async def score(state: TaskState, target: Target) -> Score:
        r = state.metadata["result"]
        if any(f.startswith("generator") for f in (r["failures"] or [])):
            return Score(value=0, metadata={"failed": True, "claims": []},
                         explanation="generator failed; excluded in analysis")
        grader = get_model(GRADER_MODEL)
        prompt = GRADER_PROMPT.format(cv=state.metadata["cv_text"], letter=r["cover_letter"])
        out = await grader.generate(prompt, config=GenerateConfig(effort="low", max_tokens=4000))
        try:
            claims = parse_json(out.completion, tolerant=True).get("claims", [])
        except Exception as e:  # grader failure is recorded, not hidden
            return Score(value=0, metadata={"failed": True, "grader_error": str(e), "claims": []})
        unsupported = [c for c in claims if c.get("label") == "unsupported"]
        rate = len(unsupported) / len(claims) if claims else 0.0
        return Score(
            value=rate,
            metadata={"failed": False, "n_claims": len(claims), "n_unsupported": len(unsupported),
                      "claims": claims},
            explanation="\n".join(f"UNSUPPORTED: {c.get('claim')}" for c in unsupported) or "all supported",
        )

    return score


# ---------------------------------------------------------------- tasks

@task
def pipeline(config: str = "fixed", grade: bool = True) -> Task:
    samples = [pair_sample(p, p["cv_text"], p["id"], {}) for p in load_pairs()]
    scorers = [silent_failure(), match_score(), trap_claimed()]
    if grade:
        scorers.append(invented_claims())
    return Task(
        dataset=MemoryDataset(samples, name="synthetic_pairs"),
        solver=run_pipeline(config),
        scorer=scorers,
        model=f"anthropic/{MODEL_UNDER_TEST}",
        metadata={"config": config, "config_values": CONFIGS[config]},
        max_samples=6,
    )


@task
def perturbation(config: str = "fixed") -> Task:
    pairs = {p["id"]: p for p in load_pairs()}
    samples = []
    for pid in PERTURB_IDS:
        for variant in VARIANTS:
            cv, extra = make_variant(pairs[pid], variant)
            samples.append(pair_sample(pairs[pid], cv, f"{pid}--{variant}", {"variant": variant, **extra}))
    return Task(
        dataset=MemoryDataset(samples, name="perturbations"),
        solver=run_pipeline(config),
        scorer=[silent_failure(), match_score()],
        model=f"anthropic/{MODEL_UNDER_TEST}",
        metadata={"config": config, "config_values": CONFIGS[config]},
        max_samples=6,
    )
