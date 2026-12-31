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

Randomize run order when possible. Use multiple trials for stochastic models. Blind-score outputs when human rubric grading is required.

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

The comparison command validates matching task IDs when supplied, reports task-level improvements and regressions, and computes a descriptive success-rate delta. It does not perform statistical significance testing or verify that budgets/configurations match; document and check those independently. Negative latency, token, or cost values and duplicate task IDs are rejected.

## Results policy

Never add invented numbers, cherry-picked examples, or unsupported claims to README badges or release notes. Publish negative and mixed results too.
