"""Transparent, heuristic prompt-readiness checks (not semantic evaluation)."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class PromptCheck:
    dimension: str
    weight: int
    present: bool
    evidence: str
    suggestion: str


@dataclass(frozen=True)
class PromptReport:
    score: int
    max_score: int
    level: str
    checks: tuple[PromptCheck, ...]
    limitations: tuple[str, ...]

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "max_score": self.max_score,
            "level": self.level,
            "checks": [asdict(item) for item in self.checks],
            "limitations": list(self.limitations),
        }


_RULES = (
    ("goal", 25, r"\b(build|create|write|draft|design|analy[sz]e|research|explain|compare|fix| plan|develop|summari[sz]e|generate|review|improve)\b",
     "State the concrete outcome you want."),
    ("context", 15, r"\b(context|background|currently|existing|for my|about|project|business|audience|customer|user|repo|repository|here is|attached)\b",
     "Add the relevant background, audience, or current state."),
    ("constraints", 20, r"\b(must|must not|don't|do not|avoid|only|within|budget|deadline|by |limit|constraint|platform|version|compatible|language)\b",
     "Mention important boundaries such as platform, budget, deadline, or must-not-haves."),
    ("deliverable", 20, r"\b(format|deliverable|output|provide|return|include|file|report|table|code|script|steps|checklist|length|word|minute|slides)\b",
     "Specify what the result should look like and how it should be delivered."),
    ("verification", 20, r"\b(verify|validate|test|acceptance|success criteria|check|source|cite|evidence|proof|regression|accurate|working)\b",
     "Say how correctness or completion should be checked."),
)


def check_prompt(prompt: str) -> PromptReport:
    """Run a deliberately shallow lexical lint over a prompt.

    The score measures detected instruction signals only. It is not a
    prediction of model quality and cannot determine semantic sufficiency.
    """
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt must be a non-empty string")

    normalized = re.sub(r"\s+", " ", prompt).strip().lower()
    checks: list[PromptCheck] = []
    for dimension, weight, pattern, suggestion in _RULES:
        match = re.search(pattern, normalized, flags=re.IGNORECASE)
        checks.append(PromptCheck(
            dimension=dimension,
            weight=weight,
            present=bool(match),
            evidence=(f"matched phrase: {match.group(0)!r}" if match else "no matching cue detected"),
            suggestion=("" if match else suggestion),
        ))

    score = sum(item.weight for item in checks if item.present)
    level = "strong signals" if score >= 80 else "some signals" if score >= 40 else "few signals"
    return PromptReport(
        score=score,
        max_score=100,
        level=level,
        checks=tuple(checks),
        limitations=(
            "This is a transparent keyword-based lint, not an AI or semantic review.",
            "A missing cue may be implied by context; a matched cue may still be vague or incorrect.",
            "Prompt length does not increase the score, and the score does not predict answer quality.",
        ),
    )
