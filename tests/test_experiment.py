import json

import pytest

from model_ascension.experiment import load_suite, prepare_experiment


def _suite(path):
    path.write_text(json.dumps({
        "suite_id": "test-suite",
        "version": "1",
        "tasks": [
            {"task_id": "a", "prompt": "Prompt A", "acceptance_criteria": ["A passes"]},
            {"task_id": "b", "prompt": "Prompt B", "acceptance_criteria": ["B passes"]},
            {"task_id": "c", "prompt": "Prompt C", "acceptance_criteria": ["C passes"]},
        ],
    }), encoding="utf-8")
    return path


def _rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_prepare_experiment_creates_identical_paired_packs(tmp_path):
    suite = _suite(tmp_path / "suite.json")
    output = tmp_path / "experiment"
    summary = prepare_experiment(suite, output, trials=2, seed=41)

    baseline = _rows(output / "baseline.jsonl")
    ascension = _rows(output / "ascension.jsonl")
    assert baseline == ascension
    assert len(baseline) == 6
    assert len({row["task_id"] for row in baseline}) == 6
    assert summary["tasks_per_condition"] == 6

    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["trials"] == 2
    assert manifest["notes"].startswith("Preparation only")
    assert len(manifest["paired_task_order"]["1"]) == 3\n    assert set(manifest["paired_task_order"]["1"]) == {"a", "b", "c"}


def test_prepare_experiment_is_reproducible(tmp_path):
    suite = _suite(tmp_path / "suite.json")
    first = prepare_experiment(suite, tmp_path / "one", trials=3, seed=9)
    second = prepare_experiment(suite, tmp_path / "two", trials=3, seed=9)
    assert _rows(tmp_path / "one" / "baseline.jsonl") == _rows(tmp_path / "two" / "baseline.jsonl")
    assert first["suite_sha256"] == second["suite_sha256"]


@pytest.mark.parametrize("trials, seed", [(0, 1), (-1, 1), (True, 1), (1, True)])
def test_prepare_experiment_rejects_invalid_parameters(tmp_path, trials, seed):
    suite = _suite(tmp_path / "suite.json")
    with pytest.raises(ValueError):
        prepare_experiment(suite, tmp_path / "out", trials=trials, seed=seed)


def test_prepare_experiment_refuses_to_overwrite(tmp_path):
    suite = _suite(tmp_path / "suite.json")
    output = tmp_path / "out"
    prepare_experiment(suite, output)
    with pytest.raises(FileExistsError):
        prepare_experiment(suite, output)


def test_load_suite_rejects_duplicate_task_ids(tmp_path):
    suite = tmp_path / "bad.json"
    suite.write_text(json.dumps({"tasks": [
        {"task_id": "same", "prompt": "one", "acceptance_criteria": ["ok"]},
        {"task_id": "same", "prompt": "two", "acceptance_criteria": ["ok"]},
    ]}), encoding="utf-8")
    with pytest.raises(ValueError, match="unique"):
        load_suite(suite)
