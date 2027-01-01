from model_ascension.prompt_quality import check_prompt


def test_prompt_check_detects_explicit_execution_contract():
    report = check_prompt(
        "Create a Python report for small business owners. "
        "Use Python 3.11, avoid paid services. Return a table and file. "
        "Verify calculations and cite sources."
    )
    assert report.score == 100
    assert report.level == "strong signals"
    assert all(item.present for item in report.checks)


def test_prompt_check_flags_missing_dimensions_without_inventing_them():
    report = check_prompt("Explain photosynthesis.")
    missing = {item.dimension for item in report.checks if not item.present}
    assert "context" in missing
    assert "constraints" in missing
    assert "deliverable" in missing
    assert "verification" in missing
    assert report.score < 100


def test_prompt_check_is_not_length_scoring():
    short = check_prompt("Create a report.")
    long = check_prompt("Create a report. " + ("Please do this carefully. " * 30))
    assert short.score == long.score


def test_prompt_check_rejects_empty_input():
    import pytest

    with pytest.raises(ValueError, match="non-empty"):
        check_prompt("   ")


def test_prompt_check_discloses_heuristic_limitations():
    report = check_prompt("Write a report.")
    assert any("keyword-based" in item for item in report.limitations)


def test_prompt_check_detects_plan_goal_at_start():
    report = check_prompt("Plan a launch strategy.")
    assert report.checks[0].present
