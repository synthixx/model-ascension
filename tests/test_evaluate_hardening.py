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



def test_compare_reports_paired_outcome_counts_and_resource_deltas():
    baseline = [
        {"task_id": "a", "success": False, "latency_seconds": 10, "tokens": 100, "cost": 0.01},
        {"task_id": "b", "success": True, "latency_seconds": 20, "tokens": 200, "cost": 0.02},
        {"task_id": "c", "success": False, "latency_seconds": 30, "tokens": 300, "cost": 0.03},
        {"task_id": "d", "success": True, "latency_seconds": 40, "tokens": 400, "cost": 0.04},
    ]
    ascension = [
        {"task_id": "a", "success": True, "latency_seconds": 12, "tokens": 120, "cost": 0.012},
        {"task_id": "b", "success": False, "latency_seconds": 18, "tokens": 180, "cost": 0.018},
        {"task_id": "c", "success": False, "latency_seconds": 28, "tokens": 280, "cost": 0.028},
        {"task_id": "d", "success": True, "latency_seconds": 42, "tokens": 420, "cost": 0.042},
    ]
    result = compare(baseline, ascension)
    assert result["paired_outcome_summary"] == {
        "matched_tasks": 4,
        "improved": 1,
        "regressed": 1,
        "unchanged_success": 1,
        "unchanged_failure": 1,
    }
    assert result["metric_deltas_ascension_minus_baseline"] == {
        "latency_seconds": 0.0,
        "tokens": 0.0,
        "cost": 0.0,
    }


def test_compare_omits_metric_delta_when_metric_is_missing():
    result = compare(
        [{"task_id": "a", "success": True, "latency_seconds": 2}],
        [{"task_id": "a", "success": True}],
    )
    assert result["metric_deltas_ascension_minus_baseline"] == {}
