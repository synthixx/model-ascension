import json

import pytest

from model_ascension.evaluate import compare, load_results, summarize


def _write_jsonl(path, rows):
    path.write_text(
        "".join(json.dumps(row, allow_nan=True) + "\n" for row in rows),
        encoding="utf-8",
    )
    return path


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf"), -0.1, True, "3"])
def test_load_results_rejects_invalid_numeric_metrics(tmp_path, value):
    path = _write_jsonl(tmp_path / "results.jsonl", [{"task_id": "a", "success": True, "latency_seconds": value}])
    with pytest.raises(ValueError, match="finite, non-negative"):
        load_results(path)


def test_load_results_accepts_null_optional_metrics(tmp_path):
    path = _write_jsonl(
        tmp_path / "results.jsonl",
        [{"task_id": "a", "success": True, "latency_seconds": None, "tokens": 10}],
    )
    rows = load_results(path)
    result = summarize(rows)
    assert result["success_rate"] == 1.0
    assert "mean_latency_seconds" not in result
    assert result["mean_tokens"] == 10


def test_compare_pairs_by_task_id_not_row_order():
    baseline = [
        {"task_id": "a", "success": False},
        {"task_id": "b", "success": True},
    ]
    ascension = [
        {"task_id": "b", "success": False},
        {"task_id": "a", "success": True},
    ]
    result = compare(baseline, ascension)
    assert result["success_rate_delta"] == 0.0
    assert [row["task_id"] for row in result["paired_task_outcomes"]] == ["a", "b"]
    assert result["paired_task_outcomes"][0]["improved"] is True
    assert result["paired_task_outcomes"][1]["regressed"] is True


def test_compare_rejects_different_task_sets():
    with pytest.raises(ValueError, match="Task IDs do not match"):
        compare(
            [{"task_id": "a", "success": True}],
            [{"task_id": "b", "success": True}],
        )
