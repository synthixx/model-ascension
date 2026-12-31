# Architecture

Model Ascension separates the **agent operating protocol** from optional local utilities.

## Layer 1: portable skill

`SKILL.md` instructs a compatible host agent to:
1. profile task complexity and risk;
2. choose proportional effort;
3. retrieve relevant context;
4. plan verifiable subtasks;
5. execute with controlled tool use;
6. independently verify;
7. diagnose and refine failures;
8. deliver evidence and retain safe project memory.

The host agent remains responsible for model inference and tool invocation.

## Layer 2: local toolkit

The Python package provides deterministic, inspectable helpers:

- `planner.py`: keyword-based task/risk heuristic and plan skeleton.
- `retrieval.py`: lexical document ranking baseline.
- `memory.py`: append-only JSONL project memory.
- `evaluate.py`: JSONL success/latency/token aggregation.
- `cli.py`: command-line interface.

These components do not call an LLM, make network requests, or execute arbitrary project commands.

## Why not force multi-agent orchestration?

Multiple agents can add cost, latency, and correlated errors. Model Ascension recommends role separation only when it creates independent value and can be checked. A single model can use separate planner/executor/reviewer passes, but those passes are not statistically independent simply because their prompts differ.

## Future adapter boundary

Model-specific integrations should be optional modules with explicit interfaces. A future adapter may connect a local runtime, embeddings store, or agent framework, but the portable skill must remain useful without those dependencies.

## Data and privacy

Memory defaults to `.ascension/memory.jsonl` in the current working directory. It is plain text, local, and user-inspectable. Do not store credentials or sensitive personal data. Add `.ascension/` to `.gitignore` in projects where memory should never be committed.
