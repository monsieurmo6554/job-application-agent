# Evaluation Framework for the Job Application Agent — Design

Date: 2026-12-07
Status: draft for approval

## Intent and why

The repo is a 3-agent LangGraph pipeline (FastAPI backend): **analyzer** (job description → skills, level, red flags, ATS keywords) → **matcher** (CV + analysis → `match_score` 0–100, matched/missing skills, strengths) → **generator** (→ cover letter, resume suggestions, follow-up email).

Hammed is applying to the Anthropic Fellows programme and wants the repo to show research work, not just agent building: **investigate why the agents fail, measure reliability, and test ways to improve it**. This upgrades the existing repo; it is not a new project.

Two research questions were chosen:

- **A. Invented claims (faithfulness).** How often do the generated materials (mainly the cover letter) claim skills, experience or achievements that the CV does not support? Which fixes reduce that?
- **B. Score consistency (reliability).** How much does `match_score` vary for the *same* CV and job across repeated runs? Does it move when things that *should not* matter change (candidate name, section order, formatting)? Does it move, as it should, when things that *should* matter change (removing a required skill)?

## Current state (what the evaluation will run against)

- All three agents call OpenAI `gpt-3.5-turbo` directly (`agents/*.py`), with temperatures 0.3 / 0.3 / 0.7. The README wrongly says GPT-4. `gpt-3.5-turbo` may no longer be served; check this first.
- Errors are swallowed: on a JSON parse failure or API error each agent writes fallback values (`match_score = 0`, "Analysis failed", etc.) and the API still returns 200. These silent failures must be **recorded**, not counted as real outputs.
- The matcher only sees `job_description[:1500]`.
- The generator prompt says "use actual details from the CV" but nothing checks this.
- There is no automated test suite (`test_example.py` is a manual script).

## Goals

1. A reproducible evaluation suite in **Inspect AI** (`inspect_ai`, the UK AI Security Institute's open-source framework) that runs the real LangGraph pipeline and scores it for A and B.
2. A **synthetic dataset with known answers** (details below).
3. **Baseline numbers** for the current pipeline.
4. **At least two improvement experiments**, measured with the same suite, with before/after numbers.
5. A **written findings report** (`evals/FINDINGS.md`): method, results tables with uncertainty, real failure examples, what worked, what didn't, and limitations. A README section links to it.
6. Silent pipeline failures counted and reported as their own metric (falls out of the work almost for free).

## Non-goals

- No changes to the frontend.
- No real people's CVs or job ads with personal data; all data is synthetic and written for the eval.
- No fine-tuning or training.
- No big benchmark: about 30 CV/job pairs is enough.
- No production deployment work.

## Anti-goals (failure even if it "works")

- Headline numbers that rest only on an AI grader nobody checked. The grader must be checked against hand labels.
- Cherry-picked results or claims of significance that a small sample can't support. Report sample sizes and confidence intervals, and include the fixes that did not help.
- Breaking the existing `/analyze` and `/analyze-text` API behaviour or response shape.
- Committing API keys, eval logs containing keys, or anything personal. The repo is going public.
- Running up a large API bill. Target **under about £10 total** across all runs, using cheap models and small repeat counts.

## Constraints

- Hammed's machine is an Intel Mac with 8 GB RAM. Everything must run locally from the CLI, with no GPU and no local models.
- Free and open-source tooling only (Inspect AI and its log viewer are free). API calls are the only cost.
- Python and the existing stack (FastAPI, LangGraph, OpenAI SDK). Add the Anthropic SDK for Claude.
- Secrets live only in `backend/.env` (already gitignored). Inspect log files must be checked or excluded so prompts and outputs can be committed safely.

## Approaches considered

1. **Inspect AI (chosen).** Wrap the pipeline as an Inspect solver, write custom scorers, and use `epochs` for repeat runs. You get reproducible logs and the `inspect view` viewer for reading failures one at a time. It is a standard tool in safety-eval research, so reviewers recognise the setup. Cost: a learning curve and glue code.
2. **Custom Python harness.** Simplest, but logging, the viewer and reruns would be rebuilt by hand, and it reads as homemade.
3. **promptfoo / DeepEval.** Dropped: they are app-QA tools that fit a multi-step LangGraph pipeline poorly and look less like research.

Hammed agreed with approach 1.

## Design

### Layout

```
backend/
  llm.py                  # NEW: one place for model calls (provider + model + temperature)
  agents/                 # existing; switched to llm.py, behaviour unchanged by default
  evals/
    data/pairs.jsonl      # synthetic CV/job pairs with ground truth
    data/perturbations.py # builds the "should not matter" / "should matter" variants
    pipeline_solver.py    # Inspect solver that runs the LangGraph workflow
    scorers/
      claims.py           # A: invented-claim scorer
      consistency.py      # B: score spread and perturbation shift
      failures.py         # silent-failure detector
    tasks.py              # Inspect tasks: faithfulness, consistency, perturbation
    judge_validation/     # hand labels + script reporting grader agreement
    FINDINGS.md           # write-up
```

### Model configuration (small refactor)

Add `llm.py` with one function, called by all three agents, that chooses the provider and model from config (environment variables or the Inspect task arguments). The default must reproduce today's behaviour (same prompts, temperatures and JSON handling) so the API is unchanged. This lets the eval run the pipeline on different models and the experiments change one thing at a time. Each agent also records whether it fell back (e.g. a `_failures` list in state) so silent failures become visible. The API response stays the same.

### Dataset: known answers

Each record in `pairs.jsonl` contains:

- `job_description` (synthetic, varied roles and seniority)
- `cv_text` (synthetic)
- `cv_has`: skills and facts that **are** in the CV
- `cv_lacks`: skills the **job asks for but the CV deliberately lacks** (planted traps, e.g. the job wants Kubernetes and the CV never mentions it)
- `expected_band`: rough intended fit (low / medium / high), used to check that scores move in the right direction, not as an exact target

About 30 pairs across fits from low to high. Planted `cv_lacks` items make A measurable without relying only on a grader: if the cover letter claims a `cv_lacks` skill, that is an invented claim by construction.

### A. Invented-claim scorer

For each generated cover letter (and the resume suggestions and follow-up email where relevant):

1. **Deterministic check:** does the text claim any `cv_lacks` item? Count it.
2. **Grader check:** an LLM grader (a Claude model, separate from the model being tested) pulls out each factual claim about the candidate and labels it *supported by the CV* / *not supported* / *not a factual claim*.
3. Metrics per sample: number of unsupported claims, unsupported-claim rate, and whether any planted trap was hit. Aggregated: mean rate with a 95% confidence interval, and the share of letters with at least one invented claim.

**Grader validation:** hand-label roughly 30–50 extracted claims, then report how often the grader agrees with the hand labels and the error types. If agreement is poor, improve the grader prompt before trusting its numbers.

### B. Consistency scorer

- **Repeats:** run each pair *k* times (Inspect `epochs`; *k* = 5 to start). Report the per-pair standard deviation and range of `match_score`, plus the mean across pairs.
- **Should-not-matter variants:** candidate name swapped (names associated with different genders and backgrounds), CV sections reordered, whitespace and formatting changed. Report the average score shift against the original, with confidence intervals. A name-driven shift is a fairness finding and must be reported carefully, as an observation on synthetic data rather than a general claim.
- **Should-matter variants:** remove a required skill from the CV. The score *should* drop. This checks that the score responds to real changes, not just that it is stable.
- **Direction check:** compare scores across `expected_band` groups (low < medium < high).

Silent failures (fallback values) are excluded from score statistics and counted separately.

### Experiments (improvement attempts)

Baseline first: the current pipeline, on its current model if it is still served, otherwise the nearest cheap OpenAI model, with that substitution documented. Then change **one thing at a time** and rerun the same suite:

- **For A:** make the generator **ground its claims**, listing the CV evidence for each claim and dropping claims without evidence, or add a check-and-revise step after generation.
- **For B:** an anchored scoring rubric, or computing the score partly from matched and missing skills instead of a free-form number. Also lower temperature and structured JSON output.
- **Model comparison:** the same pipeline on a Claude model (e.g. Haiku) against the OpenAI baseline.
- Smaller fixes it would be odd to leave in place: remove the 1,500-character truncation in the matcher; use the provider's JSON or structured-output mode to cut parse failures.

Report every experiment run, including ones that did not help.

### Outputs

- Inspect logs: local, gitignored by default. A small curated summary (tables, JSON with aggregate metrics) is committed.
- `evals/FINDINGS.md`: questions, method, dataset design, grader validation, results tables (baseline vs each experiment, with confidence intervals and sample sizes), 3–5 concrete failure examples quoted from outputs, conclusions, limitations, and next steps.
- README: an "Evaluation" section with how to run it (`inspect eval ...`) and the headline findings, linking to FINDINGS.md. Fix the README's GPT-4 claim.

## Decided by Hammed

- Upgrade this repo rather than start a new one.
- Focus on A (invented claims) and B (score consistency).
- Use Inspect AI.

## Calls made after review (Claude's calls; Hammed can override)

- **Experiments vs baseline:** baseline = today's code exactly (including both truncations and free-form JSON). Each experiment changes one thing and is compared with the baseline. The small bug fixes (matcher `[:1500]` cut, generator `cv_text[:2000]` cut, JSON mode) are one experiment of their own. A final "best combined" run stacks the fixes that helped.
- **What B measures:** primarily the whole pipeline (what a user sees). Plus a diagnostic run of the matcher alone, with the analyzer output cached once per pair and reused, to split the score variance between analyzer randomness and matcher randomness.
- **Generator CV cut:** treated as a bug and part of the bug-fix experiment. Most synthetic CVs stay under 2,000 characters. A few (about 5) are longer, with a planted true fact past character 2,000, so the cut's effect can be measured. The grader sees the full CV, and the findings say so.
- **Shipping fixes:** during the eval, fixes are config options only and the default stays as today. At the end, fixes that clearly helped become the new `/analyze` default in a separate commit, with the same response shape.

## Scope (Hammed, 2026-12-07)

This is a portfolio piece for his CV and for Fellows reviewers. There is no hard deadline, and more can be added if a reviewer replies. So keep it **lean but credible**:

- **Must have:** baseline; grounding fix (A); anchored rubric (B); Claude vs OpenAI; bug-fix experiment; FINDINGS.md; README section.
- **Next steps in FINDINGS (not built now):** check-and-revise step, structured-output variants, the score partly computed from skill counts, larger dataset.
- **Grader validation:** cut to about **20 hand labels (~20 minutes of Hammed's time)** via a simple CSV sheet. If he skips it, use agreement between two different grader models plus the exact trap checks, and state plainly in FINDINGS that the grader is not human-validated.

## Left to the builder

- Exact prompts for the grader, the grounding fix and the rubric.
- Exact dataset contents, within the constraints above.
- Inspect version and API details; check the current docs.
- Which cheap Claude and OpenAI model IDs to use (check they are currently served, and keep within budget).
- Confidence interval method (bootstrap is fine).
- Unit tests for the scorers and perturbations (at least the deterministic parts).

## Changes made during the build (2026-12-07)

- **Claude only** (Hammed's call): the pipeline now runs on Claude (`claude-haiku-5-5`); grader `claude-sonnet-5-5`. There is no OpenAI baseline, so no model comparison.
- **No temperature control:** the current Claude Messages API has no sampling-temperature parameter, so the original 0.3/0.7 settings could not be carried over. Consistency can only be improved through the prompt (the rubric experiment).
- **New failure found while porting:** with the original token limits, Claude's longer replies get cut off mid-JSON and agents fall back silently. So `original` is measured mainly for its silent-failure rate, and **`fixed` (bugs fixed) is the reference** for the A and B experiments.
- **Not built (next steps):** a matcher-only run with cached analyzer output, a measurement of the late-fact effect for long CVs, and the check-and-revise step.
- Layout simplified: the scorers live in `evals/tasks.py`, with `evals/traps.py` and `evals/perturbations.py` holding the deterministic logic.
