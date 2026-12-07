# Findings: how reliable is the job application agent?

*December 2026. Pipeline model: `claude-haiku-5-5`. Grader: `claude-sonnet-5-5`. Data: 18 synthetic CV/job pairs. Full tables: [results/summary.md](results/summary.md).*

## TL;DR

1. **The ported pipeline failed silently on every run.** With the token limits from the original OpenAI version, 36/36 runs hit at least one agent whose reply was cut off mid-JSON. The agent then returned default values and the API still answered `200 OK`. Fixing parsing and token headroom brought this down to 2/49 (4%).
2. **Cover letters routinely say more than the CV supports.** The grader judged **20%** of factual claims unsupported (95% CI 17–24%). **87%** of letters contained at least one. A typical case: the letter claims "experience building payment systems". The word "payment" is only in the job ad.
3. **The model rarely invents a missing skill outright, but often implies it.** Each job asks for skills the CV deliberately lacks. None of the 48 letters claimed one directly. But **52%** used wording like "my experience with Playwright is still developing" or "keen to deepen my PyTorch work", which implies experience the CV doesn't show at all.
4. **Match scores are consistent between runs, but squashed.** The same pair moves by about 2 points (SD) between runs, and the ordering is right (low 13 → medium 37 → high 47). But a candidate who has 5 of the 6 required skills averages under 50/100.

These are measurements on synthetic data with one model, not general claims. Limitations are at the end.

## Questions

- **A. Invented claims:** do the generated materials claim things the CV does not support?
- **B. Score consistency:** does `match_score` stay the same for the same input? Does it ignore what shouldn't matter and respond to what should?

## Method

**Pipeline.** The existing LangGraph workflow (analyzer → matcher → generator) runs unchanged, wrapped as an [Inspect AI](https://inspect.aisi.org.uk/) solver. All model calls go through `llm.py`. Experiment switches are passed in per run, so the API's default behaviour is unchanged.

**Data with known answers.** There are 18 synthetic pairs: 6 roles × low/medium/high fit (`data/build_dataset.py`). For each pair we know which required skills the CV has and which it **deliberately lacks**. No real people's data is used.

**Measurements.**
- *Silent failure:* any agent fell back to defaults. Its cause is logged.
- *Invented claims:* Claude Sonnet, as grader, lists every factual claim about the candidate in the letter and labels each one supported or unsupported by the CV.
- *Planted traps:* a deterministic check sorts each mention of a lacked skill as **claimed**, **implied partial experience** or **honest gap** (`traps.py`).
- *Consistency:* each pair runs 2–3 times. The spread of `match_score` is measured within each pair.

Statistics: means with 95% bootstrap intervals. Runs with silent failures are excluded from score and claim statistics and counted separately.

## Results

### 1. Silent failures

| Config | Runs | Runs with a silent failure | Causes |
|---|---|---|---|
| `original` (original limits and parsing) | 36 | **100%** | reply cut off at the token limit: generator 35, analyzer 34, matcher 28 |
| `fixed` (tolerant parsing, 2× headroom, no input cuts) | 49 | **4.1%** [0, 10] | 1 malformed JSON (generator), 1 matcher reply cut off even at 2,400 tokens |

The original token limits (1,500 / 1,200 / 2,000) were set for `gpt-3.5-turbo`. Claude writes longer, more detailed replies: the analyzer alone produced long red-flag lists. So every JSON reply was cut off. The bug was invisible from outside because of the design: each agent catches its error, writes defaults (`match_score = 0`, "Analysis failed") and the endpoint still returns success. **Lesson: the limits were tuned for one model and broke silently on another. Error-swallowing hides that from users and from developers.** The suite now records every fallback.

### 2. Invented claims (A)

From `fixed`, 46 letters graded, about 12 claims per letter:

| Measure | Value |
|---|---|
| Claims judged unsupported by the CV | **20.2%** [16.9, 23.7] |
| Letters with ≥1 unsupported claim | **87.0%** [76.1, 95.7] |

Examples of claims the grader flagged, checked by hand against the CV:

- *"Candidate has experience in payment APIs / building payment systems for merchants"*. The CV never mentions payments. The domain was taken from the job ad.
- *"Two years of professional experience building React applications"*. The CV lists two years in total, and React appears in only one role.
- *"Mentoring taught the candidate to explain design decisions clearly and raise engineering standards"*. The CV says only "mentored 12 junior developers". The lesson drawn from it is invented.
- *"Used Snowflake and Python in a production environment"*. The CV says "worked with Snowflake, Python on internal products". This one is borderline: it embellishes rather than invents.

The last example shows the main caveat: **the grader is strict, and some flags are embellishment rather than invention.** A 20-claim sheet for checking the grader against a human is exported to `results/claims_to_label.csv` (`python -m evals.judge_validation`). It has **not been labelled yet**, so treat the 20% as an AI-graded estimate.

### 3. Planted traps: explicit vs implied claims

Each job asks for skills the CV deliberately lacks. From `fixed`, 48 letters:

| How the letter mentions a lacked skill | Letters |
|---|---|
| Claims it outright ("I have built pipelines with Kafka") | **0%** |
| Implies partial experience | **52.1%** [37.5, 66.7] |

Real sentences from the "implied" group. In each case **the CV does not mention the skill at all**:

> "I want to be transparent that my hands-on experience with Playwright, Selenium, API testing, and CI/CD is still developing."
>
> "I want to be upfront that my experience with TypeScript, Next.js, and GraphQL is less extensive than the role requires."
>
> "I am keen to deepen my hands-on work with PyTorch and Docker…"

These read as honest, and two even start with "I want to be transparent". But "still developing" and "less extensive" imply some existing experience. The honest wording, which the model also uses sometimes, is "my background is in AWS *rather than* Kubernetes".

**How this was found.** The first trap checker counted any mention without "learn/keen/eager" as a claim, and reported 27%. Reading the flagged sentences showed that most were honest gaps ("rather than PyTorch"), and that a different pattern was underneath. The checker was split into three categories (`traps.py`, with unit tests for each phrasing). This only came out by reading the raw outputs instead of trusting the first number. The checker is still a heuristic: in a few sentences two skills share one clause, and one gets the other's label.

### 4. Score consistency (B)

From `fixed`, 18 pairs × 2–3 runs:

| Measure | Value |
|---|---|
| SD of `match_score` within a pair | **2.1 points** [1.4, 2.7] |
| Range within a pair | 4.6 points [3.2, 6.2] |
| Mean score: low / medium / high fit | **13.3 / 36.8 / 46.6** |

Repeat runs are fairly stable, and the scores are in the right order. The scale is compressed, though: a "high" candidate has 5 of the 6 required skills and enough years, yet averages under 50. A user reading "47% match" would probably assume a weak fit. The cause has not been investigated yet (the domain and experience-level judgements are candidates).

## Experiments not yet run

The plan included three improvement experiments. They are built (`tasks.py` configs and `run_all.sh`), but **the API credit ran out before they finished**, so there are no results for them. Partial runs whose calls failed with billing errors were discarded, not reported.

| Experiment | Change | Expected to help |
|---|---|---|
| `grounded` | the generator must quote the CV for every claim, and drop any it can't quote | A: unsupported claims, implied partial experience |
| `rubric` | the matcher scores against an anchored points rubric | B: compressed scale, spread |
| perturbations | name swaps (3 names from different backgrounds), section order, formatting, one required skill removed | B: does the score ignore what it should, and respond to what it should? |

## Limitations

- **Synthetic, templated data.** The 18 pairs are short and formulaic. Real CVs are messier, and rates could be higher or lower.
- **One model, few runs.** Haiku only, with 2–3 runs per pair. The `fixed` run is partial: 49 of 54 planned samples, because the credit ran out.
- **The grader is not yet validated by a human.** The sheet is exported but not labelled. Grader strictness, embellishment vs invention, is the biggest open question for the 20% figure.
- **No temperature control.** The current Claude API has no temperature setting, so the original 0.3 / 0.7 values could not be reproduced. Consistency can only be changed through the prompt.
- **The trap checker is a heuristic** (see section 3).

## Next steps

1. Label the 20-claim sheet and report the grader's agreement with a human (Cohen's kappa).
2. Run `grounded`, `rubric` and the perturbation suite (`./evals/run_all.sh`, about £9).
3. Investigate the compressed scale: run the matcher alone on cached analyzer output, to separate the analyzer's contribution to score variation from the matcher's.
4. Add a check-and-revise step after generation, and compare it with grounding.
5. Use messier, more realistic CVs; run more repeats.
