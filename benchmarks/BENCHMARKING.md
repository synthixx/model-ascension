# Benchmarking Model Ascension

This repository ships an evaluation format, not pre-claimed performance results. The purpose of benchmarking is to find out where the workflow helps, where it does not, and what it costs.

## Minimum fair comparison

Run two conditions:

- **Baseline:** the model and agent setup without Model Ascension instructions/toolkit.
- **Ascension:** the same model and setup with Model Ascension enabled.

Keep constant wherever possible:
- exact model identifier, quantization, runtime, and hardware;
- task set, task wording, and initial repository/state;
- tool access and tool permissions;
- context-window and output-token limits;
- sampling parameters;
- maximum wall-clock time and tool-call budget.

Counterbalance condition order across trials (baseline-first and Ascension-first) and record the schedule. Keep task order paired within each trial. Use multiple trials for stochastic models. Blind-score outputs when human rubric grading is required. If the same model generates and grades the outputs, label the result as self-evaluation and do not present it as independent evidence.

## Report

At minimum publish:
- number of tasks and task IDs;
- success rate and task-level outcomes;
- acceptance-test pass rate;
- latency and token usage, if available;
- tool failures and retries;
- hardware, model/runtime versions, and configuration;
- excluded tasks and reasons;
- raw traces or redacted traces sufficient to reproduce the result.

Do not compare one model's best run to another model's average. Do not change the task set after seeing the results without documenting it.

## Starter task suite

The repository includes [task-suite-v1.json](task-suite-v1.json), a 12-task starter set spanning reasoning, quantitative work, extraction, planning, research methodology, coding, debugging, writing, multilingual instruction following, safety judgment, data analysis, and uncertainty calibration. It defines prompts and acceptance criteria, not expected benchmark scores. Add domain-specific suites rather than assuming this small starter set represents all real-world capability.

## Cross-size comparison

To test whether a small model can match or beat a larger model on a **specific task suite**, compare both under clearly stated budgets. Report per-task and aggregate outcomes. A win on a narrow suite does not establish general intelligence equivalence.

## CLI format

One JSON object per line:

```json
{"task_id":"task-001","success":true,"latency_seconds":12.4,"tokens":1800,"notes":"All acceptance tests passed"}
{"task_id":"task-002","success":false,"latency_seconds":8.1,"tokens":900,"notes":"Missed edge case"}
```

Required field: `success` (boolean). Optional fields: `task_id`, `latency_seconds`, `tokens`, `notes`.

Run:

```bash
ascension evaluate benchmarks/sample.jsonl
ascension compare benchmarks/baseline.jsonl benchmarks/ascension.jsonl
```

The comparison command validates matching task IDs when supplied, reports task-level outcomes and aggregate counts of improvements, regressions, unchanged successes, and unchanged failures. It also reports descriptive mean latency, token, and cost deltas when both conditions provide those measurements, alongside the success-rate delta. It does not perform statistical significance testing or verify that budgets/configurations match; document and check those independently. Negative latency, token, or cost values and duplicate task IDs are rejected.

## Reproducible experiment preparation

Prepare identical paired task packs with the optional CLI:

```bash
ascension prepare-experiment --suite benchmarks/task-suite-v1.json --output ./experiment --trials 3 --seed 2027
```

The output directory contains `baseline.jsonl`, `ascension.jsonl`, and `manifest.json`. Each task is repeated with a stable trial-specific ID; both conditions receive identical prompts and acceptance criteria, and each trial uses a seeded shuffled task order. The manifest records the source suite SHA-256 and fairness requirements.

This command does **not** invoke a model, enforce runtime budgets, blind-score outputs, or prove that the two conditions were executed fairly. It does create a seeded, counterbalanced condition-order schedule in the manifest. Execute both packs with the same model/runtime and budgets, follow that schedule, record one result row per task/trial in the documented JSONL format, then compare the result files. Keep raw outputs and configuration metadata separately; redact private data and secrets. A same-model self-review or a simulation that cannot isolate baseline instructions is exploratory only, not a controlled A/B test. The `--force` flag overwrites the three named output files and should be used deliberately.

## Results policy

Never add invented numbers, cherry-picked examples, or unsupported claims to README badges or release notes. Publish negative and mixed results too.


### Verify prepared task packs

After preparing an experiment, run `ascension verify-experiment <directory>`. This checks that baseline and Ascension JSONL files are byte-identical, that task IDs and row counts are valid, and that the manifest contains a valid baseline/Ascension execution order for every trial. It does not verify model execution, scoring, or runtime parity.
