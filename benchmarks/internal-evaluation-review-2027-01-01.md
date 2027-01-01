# Internal evaluation review — 2027-01-01

## Purpose

This review was requested to assess whether Model Ascension's evaluation procedure is honest and useful, and to identify improvements to the skill and toolkit. It is not a controlled performance benchmark.

## Environment and validity

- Reviewing model: ChatGPT GPT-6 in one conversation.
- Skill version reviewed: 0.3.0 before the evaluation-protocol edits in this commit series.
- Repository task suite: `model-ascension-general-v1`, 12 tasks.
- Separate model invocations: unavailable in this environment.
- Ability to disable or remove higher-priority host instructions for a baseline: unavailable.
- Blind independent evaluator: unavailable.
- Matched latency, token, cost, and tool-call telemetry: unavailable.

Because the same assistant cannot independently remove its own host instructions and then run a truly isolated baseline, this review does **not** report a baseline-vs-treatment success-rate delta or claim that Model Ascension improved model capability. Any two drafts produced in one such session would share hidden host behavior and evaluator dependence.

## Review findings

| Area | Finding | Action |
|---|---|---|
| Baseline isolation | A model must not claim to have disabled system instructions merely because it was asked to ignore a skill. | Added an explicit self-evaluation limitation to Phase 11. |
| Context parity | Extra memory, retrieved documents, examples, or task hints can confound the treatment. | Added a requirement to freeze initial context and disclose unavoidable differences. |
| Order effects | The experiment manifest previously left execution order unset. | Toolkit now creates a seeded, counterbalanced condition order per trial. |
| Scoring independence | Same-model generation and grading can introduce evaluator bias. | Skill now requires the result to be labeled self-evaluation and prefers deterministic or blinded scoring. |
| Statistical interpretation | Repeated tasks may be correlated; raw deltas are not proof of general capability gain. | Added explicit caution against treating correlated trials as independent observations. |

## What was changed

1. `SKILL.md`: strengthened Phase 11 with baseline-isolation, context-parity, counterbalancing, blind-scoring, telemetry, and self-evaluation rules.
2. `src/model_ascension/experiment.py`: added a seeded alternating condition-order schedule to the experiment manifest.
3. `tests/test_experiment.py`: added checks for valid, reproducible, balanced condition order.
4. `benchmarks/BENCHMARKING.md` and `docs/ARCHITECTURE.md`: documented the new procedure and limitations.
5. `verify_experiment()` and `ascension verify-experiment`: verify that baseline and Ascension task packs remain byte-identical, row counts and task IDs are valid, and the per-trial condition schedule is well-formed.
6. Added tests for valid bundles, modified packs, malformed schedules, and missing files; CI now runs the verifier as a smoke test.
7. `evaluate.py`: comparison output now includes matched-task counts for improvements, regressions, unchanged successes, and unchanged failures, plus descriptive mean latency, token, and cost deltas when both sides provide the metric.

## Verification status

- Source edits were committed to the repository.
- GitHub Actions run #55 passed all three Python matrix jobs (3.10, 3.11, 3.12) for the initial counterbalancing implementation. [Run #55](https://github.com/synthixx/model-ascension/actions/runs/53045018008).
- A later 0.3.1 validation run (#63) caught a missing `execution_order_by_trial` field in the manifest; that was a real regression and was fixed in commit `3553a88f87577c0f9b8f54925a3a33dd1b2d9752`. The exact updated experiment module and test file then passed **9/9 focused local tests**. The corrected head did not receive a confirmed full GitHub Actions matrix run in this session, so full-matrix verification remains pending.
- Version `0.3.2` experiment-integrity work passed GitHub Actions run #82 on Python 3.10, 3.11, and 3.12; each job reported 38 passing tests and successful experiment preparation, verification, and planner smoke tests. [Run #82](https://github.com/synthixx/model-ascension/actions/runs/53171648087).
- Version `0.3.3` paired-outcome/resource-delta work passed GitHub Actions run #89 on Python 3.10, 3.11, and 3.12; each job reported **40 tests passed**, plus successful experiment preparation, integrity verification, and planner CLI smoke tests. [Run #89](https://github.com/synthixx/model-ascension/actions/runs/53171835673).
- No performance uplift is claimed.
- No baseline/Ascension score is published because a valid independent paired run was not available.

## Exploratory paired-draft review

A same-session shadow review of the generic 30-day SMB automation launch task was also considered. A conventional baseline outline emphasizes a fixed-scope offer, one target niche, starter pricing, outreach, weekly milestones, and delivery. Applying the skill adds explicit task acceptance criteria, assumption validation, context-parity checks, risk gates, measurable client baselines, staging/UAT, and post-delivery verification. This is a qualitative process comparison only: no separate model invocation, blind scoring, or independent baseline was available. The added structure is useful for complex planning, but can become unnecessary overhead on simple tasks; Phase 3's proportional-effort rule remains essential. No numeric score or performance uplift is assigned.

## Next valid performance test

Use an external host harness capable of making two genuinely separate calls to the exact same model/runtime. Freeze the task suite, system instructions, context, tools, sampling parameters, and per-task budgets; add only the exact skill treatment to the Ascension condition. Counterbalance run order, preserve raw outputs, and blind-score with deterministic tests or an independent evaluator. Publish all task-level outcomes, including regressions and missing measurements.
