"""Deterministic task profiling and adaptive effort recommendations."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re


@dataclass(frozen=True)
class TaskProfile:
    task: str
    complexity: int
    risk: int
    effort_level: str
    signals: tuple[str, ...]
    recommended_checks: tuple[str, ...]

    def to_dict(self) -> dict:
        data = asdict(self)
        data["signals"] = list(self.signals)
        data["recommended_checks"] = list(self.recommended_checks)
        return data


_HIGH_RISK = (
    "delete", "drop database", "production", "deploy", "payment", "transfer",
    "password", "secret", "credential", "medical", "legal", "security",
    "personal data", "irreversible",
)
_COMPLEX = (
    "debug", "investigate", "architecture", "migrate", "refactor", "integrate",
    "research", "compare", "multi-step", "end-to-end", "design a system",
    "implement", "analyze", "root cause",
)
_TEST_WORDS = ("test", "verify", "validate", "benchmark", "regression")


def profile_task(task: str) -> TaskProfile:
    """Score task signals heuristically; this is guidance, not a model capability score."""
    if not task or not task.strip():
        raise ValueError("Task must not be empty.")
    text = task.lower()
    signals: list[str] = []
    complexity = 0
    risk = 0

    for word in _COMPLEX:
        if word in text:
            complexity += 1
            signals.append(f"complex:{word}")
    for word in _HIGH_RISK:
        if word in text:
            risk += 2
            signals.append(f"risk:{word}")
    if re.search(r"\b(and|then|after|before|multiple|several)\b", text):
        complexity += 1
        signals.append("multi-step language")
    if len(text.split()) > 35:
        complexity += 1
        signals.append("long task description")
    if any(word in text for word in _TEST_WORDS):
        signals.append("verification requested")

    complexity = min(complexity, 5)
    risk = min(risk, 5)
    if risk >= 3:
        level = "L3"
    elif complexity >= 3 or risk >= 1:
        level = "L2"
    elif complexity >= 1:
        level = "L1"
    else:
        level = "L0"

    checks = ["confirm output matches the requested outcome"]
    if level in {"L1", "L2", "L3"}:
        checks.append("review constraints and assumptions")
    if level in {"L2", "L3"}:
        checks.extend(["verify important claims or changes independently", "record unresolved uncertainty"])
    if level == "L3":
        checks.extend(["require explicit approval before consequential side effects", "prepare rollback or recovery steps"])

    return TaskProfile(
        task=task.strip(),
        complexity=complexity,
        risk=risk,
        effort_level=level,
        signals=tuple(signals),
        recommended_checks=tuple(checks),
    )


def build_plan(profile: TaskProfile) -> dict:
    """Return a compact, model-agnostic plan skeleton."""
    steps = [
        {"step": 1, "name": "Clarify outcome", "done_when": "goal and constraints are explicit"},
        {"step": 2, "name": "Gather relevant context", "done_when": "key facts have sources or are marked unknown"},
        {"step": 3, "name": "Choose strategy", "done_when": "effort is proportional to complexity and risk"},
        {"step": 4, "name": "Execute in verifiable units", "done_when": "each subtask has an observable result"},
        {"step": 5, "name": "Verify independently", "done_when": "acceptance checks pass or limitations are reported"},
    ]
    if profile.effort_level == "L0":
        steps = [steps[0], steps[-1]]
    return {
        "profile": profile.to_dict(),
        "steps": steps,
        "guardrails": [
            "Do not claim a task is complete without evidence.",
            "Do not repeat an unchanged failed action.",
            "Ask before destructive or externally visible actions.",
            "Escalate effort only when evidence justifies it.",
        ],
    }
