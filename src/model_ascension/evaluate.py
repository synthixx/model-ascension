"""Aggregate simple JSONL benchmark outcomes without inventing metrics."""

from __future__ import annotations

import json
from pathlib import Path


def load_results(path: str | Path) -> list[dict]:
    rows = []
    with Path(path).open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
            if "success" not in row:
                raise ValueError(f"Line {line_number} is missing required 'success' field.")
            if not isinstance(row["success"], bool):
                raise ValueError(f"Line {line_number}: 'success' must be true or false.")
            rows.append(row)
    return rows


def summarize(rows: list[dict]) -> dict:
    if not rows:
        return {"tasks": 0, "successes": 0, "success_rate": None}
    successes = sum(1 for row in rows if row["success"])
    summary = {
        "tasks": len(rows),
        "successes": successes,
        "success_rate": round(successes / len(rows), 4),
    }
    numeric = [row["latency_seconds"] for row in rows if isinstance(row.get("latency_seconds"), (int, float))]
    if numeric:
        summary["mean_latency_seconds"] = round(sum(numeric) / len(numeric), 4)
    tokens = [row["tokens"] for row in rows if isinstance(row.get("tokens"), (int, float))]
    if tokens:
        summary["mean_tokens"] = round(sum(tokens) / len(tokens), 2)
    return summary


def compare(baseline: list[dict], ascension: list[dict]) -> dict:
    """Compare success rates; caller is responsible for matched task IDs/budgets."""
    left, right = summarize(baseline), summarize(ascension)
    if not left["tasks"] or not right["tasks"]:
        delta = None
    else:
        delta = round(right["success_rate"] - left["success_rate"], 4)
    return {"baseline": left, "ascension": right, "success_rate_delta": delta}
