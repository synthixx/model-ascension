"""Deterministic gate for model-proposed clarification candidates.

This module does not invent or semantically rank questions. The host agent
supplies candidate questions and impact assessments; this helper prevents
already-answered and low-impact questions from interrupting the user.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable


@dataclass(frozen=True)
class ClarificationCandidate:
    question: str
    impact: int
    blocking: bool = False
    reversible_assumption: bool = True
    already_answered: bool = False
    reason: str = ""

    @classmethod
    def from_dict(cls, value: dict) -> "ClarificationCandidate":
        if not isinstance(value, dict):
            raise ValueError("each candidate must be an object")
        question = value.get("question")
        impact = value.get("impact")
        if not isinstance(question, str) or not question.strip():
            raise ValueError("candidate question must be a non-empty string")
        if isinstance(impact, bool) or not isinstance(impact, int) or not 1 <= impact <= 5:
            raise ValueError("candidate impact must be an integer from 1 to 5")
        for field in ("blocking", "reversible_assumption", "already_answered"):
            if field in value and not isinstance(value[field], bool):
                raise ValueError(f"{field} must be a boolean")
        reason = value.get("reason", "")
        if not isinstance(reason, str):
            raise ValueError("candidate reason must be a string")
        return cls(
            question=question.strip(),
            impact=impact,
            blocking=value.get("blocking", False),
            reversible_assumption=value.get("reversible_assumption", True),
            already_answered=value.get("already_answered", False),
            reason=reason.strip(),
        )


@dataclass(frozen=True)
class ClarificationDecision:
    should_ask: bool
    selected: ClarificationCandidate | None
    skipped_answered: int
    skipped_low_impact: int
    rationale: str

    def to_dict(self) -> dict:
        return {
            "should_ask": self.should_ask,
            "selected": asdict(self.selected) if self.selected else None,
            "skipped_answered": self.skipped_answered,
            "skipped_low_impact": self.skipped_low_impact,
            "rationale": self.rationale,
        }


def select_clarification(
    candidates: Iterable[ClarificationCandidate | dict],
) -> ClarificationDecision:
    """Select at most one material unanswered question.

    A candidate is ask-worthy when it is blocking, or when its impact is high
    (4-5) and a safe reversible assumption is unavailable.
    """
    parsed = [
        item if isinstance(item, ClarificationCandidate) else ClarificationCandidate.from_dict(item)
        for item in candidates
    ]
    answered = [item for item in parsed if item.already_answered]
    eligible = [
        item for item in parsed
        if not item.already_answered
        and (item.blocking or (item.impact >= 4 and not item.reversible_assumption))
    ]
    if not eligible:
        return ClarificationDecision(
            should_ask=False,
            selected=None,
            skipped_answered=len(answered),
            skipped_low_impact=len(parsed) - len(answered),
            rationale="No unanswered candidate meets the blocking or high-impact threshold; proceed with safe assumptions.",
        )
    selected = max(eligible, key=lambda item: (item.blocking, item.impact))
    return ClarificationDecision(
        should_ask=True,
        selected=selected,
        skipped_answered=len(answered),
        skipped_low_impact=len(parsed) - len(answered) - len(eligible),
        rationale="Ask the highest-priority unanswered question before proceeding.",
    )
