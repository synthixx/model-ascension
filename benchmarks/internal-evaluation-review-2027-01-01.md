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

## Verification status

- Source edits were committed to the repository.
- Automated test status: pending the GitHub Actions run for the final code commit.
- No performance uplift is claimed.
- No baseline/Ascension score is published because a valid independent paired run was not available.

## Next valid performance test

Use an external host harness capable of making two genuinely separate calls to the exact same model/runtime. Freeze the task suite, system instructions, context, tools, sampling parameters, and per-task budgets; add only the exact skill treatment to the Ascension condition. Counterbalance run order, preserve raw outputs, and blind-score with deterministic tests or an independent evaluator. Publish all task-level outcomes, including regressions and missing measurements.
