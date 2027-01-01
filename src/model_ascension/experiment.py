"""Prepare fair, adapter-neutral paired benchmark experiment bundles."""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Any


def load_suite(path: str | Path) -> dict[str, Any]:
    source = Path(path)
    try:
        suite = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read benchmark suite: {exc}") from exc
    if not isinstance(suite, dict) or not isinstance(suite.get("tasks"), list) or not suite["tasks"]:
        raise ValueError("Suite must be an object containing a non-empty tasks array.")
    seen: set[str] = set()
    for index, task in enumerate(suite["tasks"], start=1):
        if not isinstance(task, dict):
            raise ValueError(f"Task {index} must be an object.")
        task_id, prompt, criteria = task.get("task_id"), task.get("prompt"), task.get("acceptance_criteria")
        if not isinstance(task_id, str) or not task_id.strip() or task_id in seen:
            raise ValueError(f"Task {index} must have a unique, non-empty task_id.")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"Task {task_id}: prompt must be a non-empty string.")
        if not isinstance(criteria, list) or not criteria or not all(isinstance(x, str) and x.strip() for x in criteria):
            raise ValueError(f"Task {task_id}: acceptance_criteria must be a non-empty list of strings.")
        seen.add(task_id)
    return suite


def prepare_experiment(
    suite_path: str | Path,
    output_dir: str | Path,
    *,
    trials: int = 1,
    seed: int = 2027,
    force: bool = False,
) -> dict[str, Any]:
    """Export identical task packs for baseline and Ascension conditions.

    This prepares an experiment; it does not invoke a model or score outputs.
    """
    if isinstance(trials, bool) or not isinstance(trials, int) or trials < 1:
        raise ValueError("trials must be a positive integer.")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer.")

    suite_file = Path(suite_path)
    suite = load_suite(suite_file)
    destination = Path(output_dir)
    files = [destination / "baseline.jsonl", destination / "ascension.jsonl", destination / "manifest.json"]
    existing = [str(path) for path in files if path.exists()]
    if existing and not force:
        raise FileExistsError("Experiment files already exist; choose another directory or pass force=True.")

    suite_bytes = suite_file.read_bytes()
    suite_hash = hashlib.sha256(suite_bytes).hexdigest()
    baseline_rows: list[dict[str, Any]] = []
    ascension_rows: list[dict[str, Any]] = []
    order_by_trial: dict[str, list[str]] = {}
    execution_order_by_trial: dict[str, list[str]] = {}
    first_condition = random.Random(seed).choice(["baseline", "ascension"])

    for trial in range(1, trials + 1):
        tasks = list(suite["tasks"])
        random.Random(seed + trial - 1).shuffle(tasks)
        order_by_trial[str(trial)] = [task["task_id"] for task in tasks]
        first = first_condition if trial % 2 == 1 else ("ascension" if first_condition == "baseline" else "baseline")
        execution_order_by_trial[str(trial)] = [first, "ascension" if first == "baseline" else "baseline"]
        for task in tasks:
            row = {
                "task_id": f'{task["task_id"]}::trial-{trial}',
                "source_task_id": task["task_id"],
                "trial": trial,
                "domain": task.get("domain"),
                "prompt": task["prompt"],
                "acceptance_criteria": task["acceptance_criteria"],
            }
            # Separate objects prevent accidental mutation from coupling the packs.
            baseline_rows.append(dict(row))
            ascension_rows.append(dict(row))

    destination.mkdir(parents=True, exist_ok=True)
    for path, rows in ((files[0], baseline_rows), (files[1], ascension_rows)):
        path.write_text(
            "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
            encoding="utf-8",
        )

    manifest = {
        "format_version": "1.0",
        "suite_id": suite.get("suite_id"),
        "suite_version": suite.get("version"),
        "suite_sha256": suite_hash,
        "task_count_per_trial": len(suite["tasks"]),
        "trials": trials,
        "seed": seed,
        "paired_task_order": order_by_trial,
        "execution_order_by_trial": execution_order_by_trial,
        "conditions": {
            "baseline": "Run with the host's normal instructions, without Model Ascension.",
            "ascension": "Run with the exact Model Ascension SKILL.md version under test.",
        },
        "fairness_requirements": [
            "Use the same exact model identifier, runtime, hardware, and quantization in both conditions.",
            "Use identical system-level constraints, tools, permissions, context limits, and sampling settings except for the Ascension treatment.",
            "Use the same per-task time, token, and tool-call budgets.",
            "Randomize or counterbalance condition execution order to reduce order effects.",
            "Score outputs against the supplied acceptance criteria without seeing the condition label where feasible.",
            "Record latency, token usage, cost, tool failures, and exclusions for each task.",
        ],
        "model_and_runtime": None,
        "execution_order": "Counterbalanced by trial: the first condition alternates, with a seeded starting condition.",
        "notes": "Preparation only. No model was called and no performance result was measured.",
    }
    files[2].write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {
        "output_dir": str(destination),
        "tasks_per_condition": len(baseline_rows),
        "trials": trials,
        "suite_sha256": suite_hash,
        "files": [path.name for path in files],
    }



def verify_experiment(output_dir: str | Path) -> dict[str, Any]:
    """Verify that prepared baseline and Ascension packs are byte-identical and match the manifest."""
    directory = Path(output_dir)
    baseline_path = directory / "baseline.jsonl"
    ascension_path = directory / "ascension.jsonl"
    manifest_path = directory / "manifest.json"
    try:
        baseline_bytes = baseline_path.read_bytes()
        ascension_bytes = ascension_path.read_bytes()
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read a complete experiment bundle: {exc}") from exc

    if baseline_bytes != ascension_bytes:
        raise ValueError("Baseline and Ascension task packs differ; paired prompts or criteria were modified.")
    try:
        baseline_rows = [
            json.loads(line) for line in baseline_bytes.decode("utf-8").splitlines() if line.strip()
        ]
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Task pack contains invalid UTF-8 or JSON: {exc}") from exc
    if not isinstance(manifest, dict):
        raise ValueError("Experiment manifest must be a JSON object.")
    trials = manifest.get("trials")
    per_trial = manifest.get("task_count_per_trial")
    if (
        isinstance(trials, bool) or not isinstance(trials, int) or trials < 1
        or isinstance(per_trial, bool) or not isinstance(per_trial, int) or per_trial < 1
    ):
        raise ValueError("Manifest must contain positive integer trials and task_count_per_trial.")
    expected_count = trials * per_trial
    if len(baseline_rows) != expected_count:
        raise ValueError(f"Expected {expected_count} task rows per condition; found {len(baseline_rows)}.")
    if any(not isinstance(row, dict) for row in baseline_rows):
        raise ValueError("Every task-pack line must be a JSON object.")
    task_ids = [row.get("task_id") for row in baseline_rows]
    if any(not isinstance(task_id, str) or not task_id for task_id in task_ids):
        raise ValueError("Every task row must have a non-empty task_id.")
    if len(set(task_ids)) != len(task_ids):
        raise ValueError("Task-pack task_id values must be unique.")
    schedule = manifest.get("execution_order_by_trial")
    if not isinstance(schedule, dict) or set(schedule) != {str(i) for i in range(1, trials + 1)}:
        raise ValueError("Manifest execution_order_by_trial must contain one entry per trial.")
    for trial, order in schedule.items():
        if (
            not isinstance(order, list)
            or len(order) != 2
            or any(not isinstance(condition, str) for condition in order)
            or set(order) != {"baseline", "ascension"}
        ):
            raise ValueError(f"Trial {trial} must schedule baseline and ascension exactly once.")
    return {
        "valid": True,
        "tasks_per_condition": expected_count,
        "trials": trials,
        "paired_packs_identical": True,
        "counterbalanced_schedule_valid": True,
    }
