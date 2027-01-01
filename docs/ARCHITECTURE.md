# Architecture

Model Ascension separates the **portable agent operating protocol** from optional local utilities and future runtime adapters. It is universal by design: it has no fixed model-size, provider, or runtime target.

## Layer 1: capability-aware portable skill

`SKILL.md` instructs a compatible host agent to:
1. inspect the model/runtime capabilities actually exposed;
2. profile task complexity, modality, constraints, and risk;
3. select proportional effort and optional model/tool routing;
4. retrieve and prepare relevant context and memory;
5. plan independently verifiable outcomes;
6. execute with controlled tool use;
7. verify against evidence and acceptance criteria;
8. diagnose failures and refine the strategy;
9. deliver results with limitations and provenance.

The host agent remains responsible for model inference and tool invocation. The skill does not alter model weights or create unavailable capabilities.

## Layer 2: local toolkit

The Python package provides deterministic, inspectable helpers:

- `planner.py`: keyword-based task/risk heuristic and plan skeleton.
- `capabilities.py`: validates an explicit, provider-neutral runtime capability manifest and explains conservative operating implications.
- `openai_compatible.py`: opt-in standard-library text adapter for endpoints implementing the common OpenAI-compatible chat-completions protocol; no request occurs until explicitly invoked.
- `retrieval.py`: lexical document ranking baseline.
- `memory.py`: append-only JSONL project memory.
- `evaluate.py`: strict JSONL validation, task-paired outcome comparisons, and success/latency/token/cost aggregation.
- `experiment.py`: reproducible, adapter-neutral paired task-pack preparation with seeded task ordering, counterbalanced condition order by trial, a suite hash manifest, and a bundle integrity verifier exposed through the CLI.
- `cli.py`: command-line interface, including paired experiment preparation and integrity verification.

These components do not call an LLM (the opt-in chat adapter is the explicit exception), make network requests during experiment preparation, or execute arbitrary project commands. The planner is a simple heuristic, not a learned capability estimator. The retrieval module is lexical, not semantic.

## Layer 3: optional runtime adapters (extension boundary)

Future adapters may connect model-serving runtimes, tool registries, vector stores, agent frameworks, or evaluation harnesses. Each adapter must:
- be optional and isolated from the portable skill;
- expose model identity and supported capabilities when available;
- declare context, output, tool, privacy, and cost constraints where known;
- avoid silently routing private data or incurring paid usage;
- provide observable outputs and clear error handling;
- include tests and a documented fallback path.

No provider-specific adapter is currently required by the core package.

## Why not force multi-agent orchestration?

Multiple agents can add cost, latency, and correlated errors. Model Ascension recommends role separation only when it creates independent value and can be checked. A single model can use separate planner/executor/reviewer passes, but those passes are not statistically independent simply because their prompts differ.

## Data and privacy

Memory defaults to `.ascension/memory.jsonl` in the current working directory. It is plain text, local, and user-inspectable. Do not store credentials or sensitive personal data. Add `.ascension/` to `.gitignore` in projects where memory should never be committed.
