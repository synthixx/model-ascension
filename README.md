# Model Ascension

**A model-agnostic capability-amplification skill and lightweight toolkit for small language models (2B, 4B, 8B and beyond).**

Help smaller AI models perform more reliably on demanding real-world tasks through better task decomposition, context selection, persistent working memory, tool discipline, independent verification, and evidence-driven refinement.

> **The honest promise:** Model Ascension does not add parameters, retrain weights, or magically turn a small model into a trillion-parameter model. It helps an agent make better use of the model, tools, context, and inference-time compute it already has. Improvements must be measured task by task.

[![Tests](https://github.com/synthixx/model-ascension/actions/workflows/tests.yml/badge.svg)](https://github.com/synthixx/model-ascension/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-portable-7C3AED.svg)](SKILL.md)

## Why Model Ascension?

Small and local models are becoming easier to run, but they can struggle with long tasks, ambiguous requirements, context overload, tool use, and recovery after mistakes. Simply asking the model to "think harder" is not a reliable engineering strategy.

Model Ascension provides a repeatable workflow that externalizes the parts of an agent system that do not need to live inside model weights:

- **Task architecture:** turn vague requests into explicit goals, constraints, subtasks, and acceptance tests.
- **Adaptive reasoning:** choose a lightweight or deeper workflow based on task risk and complexity.
- **Context engineering:** retrieve and prioritize relevant information instead of flooding the context window.
- **Working memory:** preserve decisions, discoveries, constraints, and failed attempts across steps.
- **Tool strategy:** use tools deliberately, with bounded actions and observable outputs.
- **Independent critique:** check results against requirements rather than trusting fluent output.
- **Failure recovery:** diagnose the failure and change the approach instead of repeating the same prompt.
- **Evidence-based evaluation:** compare the same model with and without the workflow under controlled conditions.

## What it can and cannot do

| It can | It cannot guarantee |
|---|---|
| Improve task structure and execution discipline | Frontier-model intelligence from a small model |
| Reduce avoidable context waste | More factual knowledge than the model has access to |
| Add retrieval, memory, tools, tests, and review loops | Correctness without suitable tools or evidence |
| Improve measured success on selected tasks | Universal wins across every benchmark |
| Work with local or hosted models through a compatible agent | Directly change model weights or parameter count |

## Quick start

### 1. Install the skill

Copy `SKILL.md` into the skills directory supported by your agent. Common locations:

| Agent | Suggested location |
|---|---|
| Claude Code | `.claude/skills/model-ascension/SKILL.md` |
| Codex | `.agents/skills/model-ascension/SKILL.md` |
| Cursor | `.cursor/skills/model-ascension/SKILL.md` |
| OpenCode | `.opencode/skills/model-ascension/SKILL.md` |

Agent skill discovery conventions can change. Follow the current documentation for your agent if its directory differs. The skill is plain Markdown and can also be pasted into another agent's instruction system.

### 2. Install the optional local toolkit

Requires Python 3.10+. No paid API, model download, GPU, or third-party Python package is required for the core toolkit.

```bash
git clone https://github.com/synthixx/model-ascension.git
cd model-ascension
python -m pip install -e .
```

Check a task and generate a structured plan:

```bash
ascension plan "Investigate why the API returns intermittent 500 errors and propose a tested fix"
```

Save and retrieve project memory:

```bash
ascension memory-add "The service uses PostgreSQL; migrations must remain backward compatible."
ascension memory-search "database migration"
```

Evaluate a JSONL benchmark file:

```bash
ascension evaluate benchmarks/sample.jsonl
```

### 3. Use it with your model

Ask your coding or research agent to follow the installed Model Ascension skill. The skill guides the host agent; it does not itself host, call, or control a model. For local inference, connect your preferred compatible agent/runtime (for example, Ollama, llama.cpp, or another local serving layer) separately.

## How the workflow works

```text
USER GOAL
   |
TASK PROFILE + RISK CHECK
   |
STRATEGY SELECTION
   |
CONTEXT RETRIEVAL + WORKING MEMORY
   |
PLAN -> EXECUTE WITH TOOLS
   |
INDEPENDENT VERIFICATION
   |
FAILURE DIAGNOSIS -> TARGETED RETRY
   |
ACCEPTANCE CHECKS -> RESULT + TRACE
```

The workflow is adaptive: a simple question should not trigger an expensive multi-agent process. High-risk or multi-step work gets stronger planning, evidence gathering, and verification. See [the architecture](docs/ARCHITECTURE.md).

## Repository map

- `SKILL.md` — portable agent instructions and operating protocol.
- `src/model_ascension/` — optional local planning, memory, retrieval, and evaluation toolkit.
- `benchmarks/` — benchmark format, sample tasks, and evaluation guidance.
- `docs/` — architecture, installation, evaluation, and limitations.
- `tests/` — automated tests for the local toolkit.

## Benchmarking: prove the improvement

Do not compare unrelated demos or cherry-pick easy prompts. Run the same task set against the same model, system prompt baseline, tools, context limits, and compute/time budget. Record task success, rubric score, test pass rate, tool errors, tokens, latency, and cost where available. Publish raw task definitions and traces when safe.

No performance claims are made until reproducible results are published. Read [BENCHMARKING.md](benchmarks/BENCHMARKING.md) and use the included [result template](benchmarks/results-template.json).

## Design principles

1. **Model-agnostic:** no vendor lock-in and no mandatory API.
2. **Local-first:** the core toolkit uses only the Python standard library.
3. **Evidence over hype:** publish baselines, failures, and limitations.
4. **Proportional compute:** spend extra inference-time effort only when expected value justifies it.
5. **Human control:** require approval for destructive, external, financial, or privacy-sensitive actions.
6. **No hidden data collection:** memory stays in the project-local directory unless the user chooses otherwise.

## Contributing

Issues, benchmark tasks, adapters, and reproducible experiments are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Please do not submit fabricated benchmark numbers or claims that a particular model has been "upgraded" without controlled evidence.

## Search keywords

small language models, SLM, 2B model, 4B model, 8B model, local LLM, AI agent skill, agentic workflow, context engineering, adaptive reasoning, test-time compute, agent memory, model orchestration, LLM evaluation, local AI, model-agnostic AI assistant.

## License

MIT. See [LICENSE](LICENSE).
