# Evaluation suite

Measures two things about the 3-agent pipeline, using [Inspect AI](https://inspect.aisi.org.uk/):

- **A. Invented claims.** Does the cover letter claim skills, experience or achievements the CV does not support?
- **B. Score consistency.** Does `match_score` stay the same for the same CV and job, and when the name, section order or formatting change? Does it drop when a required skill is removed?

It also counts **silent failures**: runs where an agent hit an error and quietly returned default values while the API still answered `200 OK`.

Results and discussion: [FINDINGS.md](FINDINGS.md).

## How it works

| Piece | What it does |
|---|---|
| `data/build_dataset.py` | Builds 18 synthetic CV/job pairs (6 roles × low/medium/high fit). Each pair records which required skills the CV has and which it **deliberately lacks** (planted traps). Four CVs are longer than 2,000 characters, with a true fact placed past that point. All people and companies are made up. |
| `perturbations.py` | CV variants: 3 name swaps, reversed section order, reformatting (should not change the score), and one required skill deleted (should lower it). |
| `traps.py` | Deterministic check: does the letter claim a skill the CV lacks? Mentions framed as "keen to learn" don't count. |
| `tasks.py` | Inspect tasks. The solver runs the real LangGraph workflow. Scorers: `silent_failure`, `match_score`, `trap_claimed`, `invented_claims` (an AI grader, Claude Sonnet, lists each factual claim in the letter and labels it supported or unsupported by the CV). |
| `analyze.py` | Reads the Inspect logs and writes `results/summary.md` and `results/summary.json`: means with 95% bootstrap intervals. Failed runs are excluded from score and claim statistics and reported separately. |
| `judge_validation.py` | Exports a balanced sample of grader-labelled claims to a CSV for a person to label, then reports agreement and Cohen's kappa. |

### Pipeline configurations

Every experiment changes one thing relative to `fixed`. The switches live in `backend/llm.py` and reach the agents through the workflow state; the API's default behaviour is unchanged.

| Config | What changes |
|---|---|
| `original` | The original design: token limits 1,500 / 1,200 / 2,000, job ad cut to 1,500 characters, CV cut to 2,000 in the generator, strict fence-strip JSON parsing |
| `fixed` | Bugs fixed: tolerant JSON parsing, 2× token headroom, no input cuts. **The reference for the other experiments** |
| `grounded` | `fixed` + the generator must quote the CV for every claim, and drop claims it can't quote (aimed at A) |
| `rubric` | `fixed` + the matcher scores against an anchored points rubric (aimed at B) |

## Run it

From `backend/`:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r evals/requirements.txt
# ANTHROPIC_API_KEY must be set in backend/.env

python -m pytest tests/            # unit tests, no API calls
python -m evals.data.build_dataset  # rebuild data/pairs.jsonl (already committed)

./evals/run_all.sh                  # every experiment, ~1 hour, about £9 of API usage
python -m evals.analyze             # tables -> evals/results/summary.md
inspect view --log-dir logs         # browse every sample, score and grader explanation
```

A single quick run:

```bash
inspect eval evals/tasks.py@pipeline -T config=fixed --limit 3 --epochs 1 --log-dir logs
```
