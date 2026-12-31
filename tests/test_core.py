import json

import pytest

from model_ascension.evaluate import compare, summarize
from model_ascension.memory import add_memory, search_memory
from model_ascension.planner import build_plan, profile_task
from model_ascension.retrieval import rank_context


def test_simple_task_uses_direct_effort():
    profile = profile_task("What is 2 + 2?")
    assert profile.effort_level == "L0"
    assert len(build_plan(profile)["steps"]) == 2


def test_complex_task_escalates():
    profile = profile_task("Investigate and debug the production API, then verify the fix with regression tests.")
    assert profile.effort_level in {"L2", "L3"}
    assert "verify important claims or changes independently" in profile.recommended_checks


def test_high_risk_task_requires_approval():
    profile = profile_task("Delete the production database")
    assert profile.effort_level == "L3"
    assert any("approval" in check for check in profile.recommended_checks)


def test_empty_task_rejected():
    with pytest.raises(ValueError):
        profile_task("  ")


def test_memory_roundtrip(tmp_path):
    path = tmp_path / "memory.jsonl"
    add_memory("Use PostgreSQL for the project database.", path, ["architecture"])
    results = search_memory("PostgreSQL database", path)
    assert results and "PostgreSQL" in results[0]["text"]


def test_retrieval_ranks_relevant_document():
    docs = [{"id": "a", "text": "PostgreSQL migration compatibility"}, {"id": "b", "text": "CSS animation easing"}]
    ranked = rank_context("database migration", docs)
    assert ranked[0]["id"] == "a"


def test_benchmark_summary_and_comparison():
    baseline = [{"success": True}, {"success": False}]
    ascension = [{"success": True}, {"success": True}]
    assert summarize(baseline)["success_rate"] == 0.5
    assert compare(baseline, ascension)["success_rate_delta"] == 0.5


def test_runtime_capability_manifest_is_model_agnostic():
    from model_ascension.capabilities import RuntimeCapabilities, inspect_capabilities

    runtime = RuntimeCapabilities.from_dict({
        "model_id": "example-model",
        "provider": "self-hosted",
        "execution": "local",
        "modalities": ["text", "image"],
        "tool_calling": True,
        "context_window_tokens": 32768,
    })
    report = inspect_capabilities(runtime)
    assert report["capabilities"]["model_id"] == "example-model"
    assert "video" not in report["capabilities"]["modalities"]
    assert any("Video input is not declared" in item for item in report["operating_implications"])


def test_runtime_capability_manifest_rejects_invalid_limits():
    from model_ascension.capabilities import RuntimeCapabilities

    with pytest.raises(ValueError):
        RuntimeCapabilities.from_dict({"context_window_tokens": -1})


def test_benchmark_compare_requires_matching_task_ids():
    from model_ascension.evaluate import compare

    baseline = [{"task_id": "a", "success": True}, {"task_id": "b", "success": False}]
    ascension = [{"task_id": "a", "success": True}, {"task_id": "c", "success": True}]
    with pytest.raises(ValueError, match="Task IDs do not match"):
        compare(baseline, ascension)


def test_benchmark_compare_reports_paired_regressions():
    from model_ascension.evaluate import compare

    baseline = [{"task_id": "a", "success": True}, {"task_id": "b", "success": False}]
    ascension = [{"task_id": "b", "success": True}, {"task_id": "a", "success": False}]
    result = compare(baseline, ascension)
    assert result["success_rate_delta"] == 0.0
    assert sum(item["regressed"] for item in result["paired_task_outcomes"]) == 1
    assert sum(item["improved"] for item in result["paired_task_outcomes"]) == 1


def test_benchmark_loader_rejects_negative_usage(tmp_path):
    from model_ascension.evaluate import load_results

    path = tmp_path / "bad.jsonl"
    path.write_text(json.dumps({"task_id": "x", "success": True, "tokens": -1}) + "\n")
    with pytest.raises(ValueError, match="non-negative"):
        load_results(path)


def test_benchmark_loader_rejects_duplicate_ids(tmp_path):
    from model_ascension.evaluate import load_results

    path = tmp_path / "duplicate.jsonl"
    row = json.dumps({"task_id": "x", "success": True})
    path.write_text(row + "\n" + row + "\n")
    with pytest.raises(ValueError, match="Duplicate task_id"):
        load_results(path)

def test_openai_compatible_adapter_uses_explicit_endpoint_and_returns_content():
    from model_ascension.openai_compatible import OpenAICompatibleChatClient

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({
                "model": "mock-model",
                "choices": [{"message": {"content": "hello"}, "finish_reason": "stop"}],
                "usage": {"total_tokens": 3},
            }).encode()

    seen = {}

    def fake_opener(request, timeout):
        seen["url"] = request.full_url
        seen["timeout"] = timeout
        seen["body"] = json.loads(request.data.decode())
        return FakeResponse()

    client = OpenAICompatibleChatClient(
        "http://127.0.0.1:11434/v1",
        "local-model",
        timeout=12,
        opener=fake_opener,
    )
    result = client.complete([{"role": "user", "content": "hello"}])
    assert seen["url"] == "http://127.0.0.1:11434/v1/chat/completions"
    assert seen["timeout"] == 12
    assert seen["body"]["model"] == "local-model"
    assert result["content"] == "hello"


def test_openai_compatible_adapter_rejects_invalid_messages():
    from model_ascension.openai_compatible import OpenAICompatibleChatClient

    client = OpenAICompatibleChatClient("http://localhost:1234/v1", "model", opener=lambda *a, **k: None)
    with pytest.raises(ValueError, match="messages"):
        client.complete([])
