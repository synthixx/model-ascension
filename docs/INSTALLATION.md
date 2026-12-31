# Installation

## Skill-only installation

Copy `SKILL.md` into the skill directory recognized by your agent. Suggested paths are listed in the root README. If your agent supports a skill registry or package manager, follow its current install procedure.

## Optional CLI toolkit

Requirements: Python 3.10 or newer.

```bash
python -m pip install -e .
ascension --help
```

For development:

```bash
python -m pip install -e ".[dev]"
```

The core package has no runtime dependencies. To run tests, install pytest separately:

```bash
python -m pip install pytest
pytest
```

## Local memory

The default store is `.ascension/memory.jsonl`. You can specify another path with `--path`. The memory store is not encrypted. Protect it using your operating system's normal file permissions and do not save secrets.
