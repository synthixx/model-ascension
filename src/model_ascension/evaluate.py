"""Strict JSONL benchmark validation and baseline comparison."""

from __future__ import annotations

import json
import math
from pathlib import Path


def load_results(path: str | Path) -> list[dict]:
    rows = []
    seen_ids = set()
    with Path(path).open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"Line {line_number} must contain a JSON object.")
            if "success" not in row or not isinstance(row["success"], bool):
                raise ValueError(f"Line {line_number}: 'success' must be true or false.")
            task_id = row.get("task_id")
            if task_id is not None:
                if not isinstance(task_id, str) or not task_id.strip():
                    raise ValueError(f"Line {line_number}: 'task_id' must be a non-empty string.")
                if task_id in seen_ids:
                    raise ValueError(f"Duplicate task_id on line {line_number}: {task_id}")
                seen_ids.add(task_id)
            for key in ("latency_seconds", "tokens", "cost"):
                value = row.get(key)
                if value is not None and (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                    or value < 0
                ):
                    raise ValueError(
                        f"Line {line_number}: '{key}' must be a finite, non-negative number or null."
                    )
            rows.append(row)
    return rows


def summarize(rows: list[dict]) -> dict:
    if not rows:
        return {"tasks": 0, "successes": 0, "success_rate": None}
    successes = sum(1 for row in rows if row["success"])
    summary = {
        "tasks": len(rows),
        "successes": successes,
        "failures": len(rows) - successes,
        "success_rate": round(successes / len(rows), 4),
    }
    for key, output_key in (
        ("latency_seconds", "mean_latency_seconds"),
        ("tokens", "mean_tokens"),
        ("cost", "mean_cost"),
    ):
        values = [row[key] for row in rows if row.get(key) is not None]
        if values:
            summary[output_key] = round(sum(values) / len(values), 4)
    return summary


def compare(baseline: list[dict], ascension: list[dict]) -> dict:
    """Compare matched task IDs when present; reject misleading unpaired comparisons."""
    left, right = summarize(baseline), summarize(ascension)
    if not left["tasks"] or not right["tasks"]:
        delta = None
        paired = None
    else:
        baseline_ids = [row.get("task_id") for row in baseline]
        ascension_ids = [row.get("task_id") for row in ascension]
        has_any_ids = any(item is not None for item in baseline_ids + ascension_ids)
        if has_any_ids:
            if any(item is None for item in baseline_ids + ascension_ids):
                raise ValueError("Both datasets must provide task_id on every row when IDs are used.")
            if set(baseline_ids) != set(ascension_ids):
                missing = sorted(set(baseline_ids) - set(ascension_ids))
                extra = sorted(set(ascension_ids) - set(baseline_ids))
                raise ValueError(f"Task IDs do not match. Missing from Ascension: {missing}; extra: {extra}")
            right_by_id = {row["task_id"]: row for row in ascension}
            paired = [
                {
                    "task_id": row["task_id"],
                    "baseline_success": row["success"],
                    "ascension_success": right_by_id[row["task_id"]]["success"],
                    "improved": not row["success"] and right_by_id[row["task_id"]]["success"],
                    "regressed": row["success"] and not right_by_id[row["task_id"]]["success"],
                }
                for row in baseline
            ]
        else:
            if len(baseline) != len(ascension):
                raise ValueError("Unlabeled datasets must have equal row counts and identical task order.")
            paired = None
        delta = round(right["success_rate"] - left["success_rate"], 4)
    paired_summary = None
    if paired is not None:
        paired_summary = {
            "matched_tasks": len(paired),
            "improved": sum(1 for row in paired if row["improved"]),
            "regressed": sum(1 for row in paired if row["regressed"]),
            "unchanged_success": sum(
                1 for row in paired if row["baseline_success"] and row["ascension_success"]
            ),
            "unchanged_failure": sum(
                1 for row in paired if not row["baseline_success"] and not row["ascension_success"]
            ),
        }
    metric_deltas = {}
    for metric, summary_key in (
        ("latency_seconds", "mean_latency_seconds"),
        ("tokens", "mean_tokens"),
        ("cost", "mean_cost"),
    ):
        if summary_key in left and summary_key in right:
            metric_deltas[metric] = round(right[summary_key] - left[summary_key], 4)
    return {
        "baseline": left,
        "ascension": right,
        "success_rate_delta": delta,
        "paired_task_outcomes": paired,
        "paired_outcome_summary": paired_summary,
        "metric_deltas_ascension_minus_baseline": metric_deltas,
        "warning": "This is a descriptive comparison, not a statistical significance test.",
    }
