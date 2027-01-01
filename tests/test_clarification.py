import pytest

from model_ascension.clarification import select_clarification


def test_clarification_gate_skips_already_answered_candidates():
    result = select_clarification([
        {"question": "Which platform?", "impact": 5, "blocking": True, "already_answered": True},
        {"question": "Preferred accent color?", "impact": 2},
    ])
    assert not result.should_ask
    assert result.skipped_answered == 1


def test_clarification_gate_selects_highest_impact_blocker():
    result = select_clarification([
        {"question": "Preferred color?", "impact": 2},
        {"question": "Which database?", "impact": 5, "blocking": True},
        {"question": "Which font?", "impact": 4, "reversible_assumption": False},
    ])
    assert result.should_ask
    assert result.selected.question == "Which database?"


def test_clarification_gate_allows_safe_reversible_assumptions():
    result = select_clarification([
        {"question": "Should headings be blue?", "impact": 5, "reversible_assumption": True},
        {"question": "Should the title be bold?", "impact": 3},
    ])
    assert not result.should_ask


def test_clarification_gate_rejects_invalid_impact():
    with pytest.raises(ValueError, match="impact"):
        select_clarification([{"question": "Which region?", "impact": 9}])


def test_clarification_gate_asks_only_one_question():
    result = select_clarification([
        {"question": "Which market?", "impact": 5, "blocking": True},
        {"question": "Which format?", "impact": 5, "blocking": True},
    ])
    assert result.should_ask
    assert result.selected is not None
