# Model Ascension

**A universal, model-agnostic capability-amplification skill and toolkit for AI agents — across model families, sizes, providers, and runtimes.**

Model Ascension helps an agent get the strongest reliable performance available from whichever model it is using: compact or frontier-scale, local or hosted, open-weight or proprietary, text-only or multimodal. It does this through capability-aware task routing, adaptive reasoning, context engineering, memory, tool orchestration, verification, and evidence-driven refinement.

> **The honest promise:** Model Ascension does not add parameters, retrain weights, or guarantee that one model becomes equivalent to another. It improves how effectively an agent uses its available model, context, tools, memory, and inference-time compute. Results must be measured on real tasks.

[![Tests](https://github.com/synthixx/model-ascension/actions/workflows/tests.yml/badge.svg)](https://github.com/synthixx/model-ascension/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-portable-7C3AED.svg)](SKILL.md)

## Universal model support

There is no fixed parameter-count or provider target. The same operating protocol adapts to the actual model and environment available at runtime.

- Small, medium, and large language models.
- Local, self-hosted, and cloud-hosted inference.
- Open-weight and proprietary model families.
- Reasoning and non-reasoning models.
- Text, vision, audio, and other modalities when the host model and tools support them.
- Single-model, multi-model, and multi-agent workflows.

A model is never assumed to have a capability just because another model has it. Model Ascension first checks the available interface and calibrates its strategy to observed performance, context limits, tool support, latency, privacy constraints, and budget.

## What Model Ascension adds

- **Capability-aware adaptation:** identify what the current model can reliably do, what needs tools, and where escalation is justified.
- **Task architecture:** turn vague requests into explicit goals, constraints, subtasks, and acceptance tests.
- **Adaptive reasoning:** select a proportional workflow instead of blindly maximizing chain length or agent count.
- **Prompt-specific clarification:** ask only high-impact questions derived from the user's actual request, using progressive discovery without unnecessary questionnaires.
- **Context engineering:** retrieve, rank, compress, and refresh relevant context.
- **Persistent working memory:** preserve durable decisions and lessons while avoiding stale or unsafe memory.
- **Tool orchestration:** select tools by capability, permission, reliability, and observable output.
- **Independent verification:** validate against evidence, tests, and acceptance criteria.
- **Failure recovery:** classify errors, change strategy, and retry only what failed.
- **Cross-model routing:** optionally use a stronger, cheaper, faster, or specialized model when an explicit policy allows it.
- **Continuous evaluation:** compare baseline and Ascension under controlled, reproducible conditions.

## What it can and cannot do

| It can | It cannot guarantee |
|---|---|
| Improve task structure and execution discipline | New knowledge or reasoning ability that the model does not possess |
| Make better use of context, tools, and memory | A change to model weights or parameter count |
| Route subtasks to suitable available models or tools | Frontier-level performance on every task |
| Add verification and recovery loops | Correctness when evidence and tests are unavailable |
| Improve measured success on selected task suites | Universal wins across every domain or benchmark |

## Quick start

### 1. Install the skill

Copy `SKILL.md` into the skills directory supported by your agent. Common locations:

| Agent | Suggested location |
|---|---|
| Claude Code | `.claude/skills/model-ascension/SKILL.md` |
| Codex | `.agents/skills/model-ascension/SKILL.md` |
| Cursor | `.cursor/skills/model-ascension/SKILL.md` |
| OpenCode | `.opencode/skills/model-ascension/SKILL.md` |

Follow the current installation documentation for your agent if its discovery convention differs. The skill is plain Markdown and can also be adapted to another Markdown-capable agent environment.

### 2. Install the optional local toolkit

Requires Python 3.10+. The core toolkit has no mandatory runtime dependencies, paid API, model download, or GPU requirement.

```bash
git clone https://github.com/synthixx/model-ascension.git
cd model-ascension
python -m pip install -e .
```

Run a prompt-readiness lint (keyword-based; not a semantic quality score):

```bash
ascension prompt-check "Create a Python report for small business owners. Return a table and verify calculations."
```

Generate a task profile and structured plan:

```bash
ascension plan "Investigate why the API returns intermittent 500 errors and propose a tested fix"
```

Save and retrieve project memory:

```bash
ascension memory-add "The service uses PostgreSQL; migrations must remain backward compatible."
ascension memory-search "database migration"
```

Inspect an explicit, provider-neutral runtime capability manifest:

```bash
ascension inspect-runtime examples/runtime-capabilities.example.json
```

Evaluate JSONL benchmark outcomes:

```bash
ascension evaluate benchmarks/sample.jsonl

# Prepare matched task packs with counterbalanced condition order (3 trials)
ascension prepare-experiment --suite benchmarks/task-suite-v1.json --output ./experiment --trials 3 --seed 2027
ascension verify-experiment ./experiment

# After executing both packs and recording results
ascension compare ./experiment/baseline.jsonl ./experiment/ascension.jsonl
```

### 3. Connect your model

Use Model Ascension with the model and agent runtime you already have. For local inference, connect a compatible host/runtime such as Ollama, llama.cpp, or another serving layer separately. For hosted models, use the provider integration already available in your agent.

The portable skill guides the host agent; it does not itself host, download, or invoke a model. The optional Python toolkit currently supplies deterministic planning, explicit runtime-capability manifest inspection, local memory, lexical retrieval, benchmark utilities including paired experiment preparation with counterbalanced run order, and an opt-in OpenAI-compatible text chat adapter. See [adapter setup and security notes](docs/OPENAI_COMPATIBLE_ADAPTER.md).

## Adaptive workflow

```text
AVAILABLE MODEL + TOOLS + POLICIES
              |
       CAPABILITY PROFILE
              |
      TASK + RISK ANALYSIS
              |
    STRATEGY / MODEL ROUTING
              |
   CONTEXT + MEMORY PREPARATION
              |
       PLAN -> EXECUTE
              |
    VERIFY AGAINST EVIDENCE
              |
   DIAGNOSE -> TARGETED RECOVERY
              |
      ACCEPTANCE GATE
              |
       RESULT + TRACE
```

The strategy adapts to the task and the actual runtime. A simple task should stay simple. A complex task may need retrieval, tools, multiple passes, or specialist models. A high-impact task needs stronger checks and approval gates. See [the architecture](docs/ARCHITECTURE.md) and [universal model adaptation](docs/UNIVERSAL_MODEL_SUPPORT.md).

## Repository map

- `SKILL.md` — portable agent instructions and operating protocol.
- `src/model_ascension/` — optional local planning, capability-manifest inspection, memory, retrieval, evaluation, and compatible runtime adapter.
- `benchmarks/` — benchmark format, sample tasks, paired experiment workflow, and evaluation guidance.
- `docs/` — architecture, installation, model adaptation, and CI notes.
- `tests/` — automated tests for the local toolkit.

## Version 0.4.3

Adds a deterministic clarification gate that filters already-answered and low-impact questions and selects at most one eligible candidate. The host model still supplies and semantically assesses candidate questions; the helper does not pretend to understand user intent.

## Version 0.4.2

Adds context-aware prompt intelligence guidance: inventory current request, relevant conversation, project files, external evidence, and material unknowns; classify facts as confirmed, assumed, unknown, or conflicting; ask only high-impact blocking questions; and update the execution contract after each answer. Also tightens prompt-lint goal detection and adds regression coverage.

## Version 0.4.1

Adds an optional local `ascension prompt-check` command. It reports transparent keyword-based readiness signals for goal, context, constraints, deliverable, and verification. The score is a static lint indicator only—not semantic prompt understanding or a prediction of answer quality. The skill metadata and Python package version are aligned at 0.4.1.

## Version 0.4.0

Adds **Prompt Ascension**, a portable prompt-engineering protocol that turns simple or underspecified user requests into precise, capability-aware execution contracts. It covers intent preservation, context grounding, proportional clarification, capability calibration, deliverable and acceptance criteria, domain-specific adaptation, privacy and approval boundaries, and verification. The skill normally applies this internally so users do not need to write long prompts. See [Prompt Ascension](docs/PROMPT_ASCENSION.md).

## Version 0.3.3

The paired experiment preparer now writes a reproducible, counterbalanced condition execution schedule for each trial. The new `ascension verify-experiment <directory>` command checks that baseline and Ascension task packs remain byte-identical and that the manifest's schedule is valid. `ascension compare` now also reports paired improvement/regression counts and descriptive latency, token, and cost deltas when both result sets contain those metrics. See [the internal evaluation review](benchmarks/internal-evaluation-review-2027-01-01.md) for the limits of same-session self-evaluation; no model-performance uplift is claimed.

## Benchmarking: prove the improvement

Compare the same model and runtime with and without Model Ascension. Keep the task set, initial context, tools, context limits, sampling settings, and compute/time budget consistent. Counterbalance condition order across trials and blind-score where feasible. If the same model generates and grades outputs, disclose that evaluator dependence. For cross-model comparisons, document each model's exact identifier and its available budget. Report per-task results, failures, latency, token usage, and cost where available.

No performance claims are made until reproducible results are published. The sample data is illustrative, not a benchmark result. Start with the [domain-diverse task suite](benchmarks/task-suite-v1.json), read [BENCHMARKING.md](benchmarks/BENCHMARKING.md), and use the [result template](benchmarks/results-template.json).

## Design principles

1. **Universal, not size-bound:** adapt to the model actually available.
2. **Model-agnostic:** no mandatory vendor or runtime.
3. **Local-first:** core toolkit uses only the Python standard library.
4. **Evidence over hype:** publish baselines, failures, and limitations.
5. **Proportional compute:** spend extra inference-time effort only when it has expected value.
6. **Privacy by policy:** do not silently send private context to another model or service.
7. **Human control:** require approval for destructive, external, financial, or privacy-sensitive actions.

## Contributing

Issues, model adapters, benchmark tasks, and reproducible experiments are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Do not submit fabricated benchmark numbers or unsupported model-upgrade claims.

## Search keywords

model-agnostic AI agent, universal agent skill, AI capability amplification, small language models, large language models, local LLM, cloud AI models, agent orchestration, adaptive reasoning, context engineering, test-time compute, agent memory, multimodal AI, model routing, LLM evaluation, local AI.

## License

MIT. See [LICENSE](LICENSE).
