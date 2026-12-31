"""Explicit, provider-neutral runtime capability manifests.

This module validates declared capabilities; it does not probe or invoke models.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


_ALLOWED_MODALITIES = {"text", "image", "audio", "video", "structured_data"}
_ALLOWED_EXECUTION = {"local", "self_hosted", "hosted", "unknown"}


@dataclass(frozen=True)
class RuntimeCapabilities:
    model_id: str = "unknown"
    provider: str = "unknown"
    execution: str = "unknown"
    modalities: tuple[str, ...] = ("text",)
    tool_calling: bool = False
    structured_output: bool = False
    context_window_tokens: int | None = None
    max_output_tokens: int | None = None
    notes: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RuntimeCapabilities":
        if not isinstance(data, dict):
            raise ValueError("Capability manifest must be a JSON object.")
        modalities = data.get("modalities", ["text"])
        if not isinstance(modalities, list) or not modalities:
            raise ValueError("'modalities' must be a non-empty list.")
        normalized = tuple(dict.fromkeys(str(item).strip().lower() for item in modalities))
        unknown = sorted(set(normalized) - _ALLOWED_MODALITIES)
        if unknown:
            raise ValueError(f"Unsupported modality labels: {', '.join(unknown)}")
        execution = str(data.get("execution", "unknown")).strip().lower()
        if execution not in _ALLOWED_EXECUTION:
            raise ValueError(f"'execution' must be one of: {', '.join(sorted(_ALLOWED_EXECUTION))}")
        for key in ("tool_calling", "structured_output"):
            if key in data and not isinstance(data[key], bool):
                raise ValueError(f"'{key}' must be a boolean.")
        limits: dict[str, int | None] = {}
        for key in ("context_window_tokens", "max_output_tokens"):
            value = data.get(key)
            if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value <= 0):
                raise ValueError(f"'{key}' must be a positive integer or null.")
            limits[key] = value
        return cls(
            model_id=str(data.get("model_id", "unknown")),
            provider=str(data.get("provider", "unknown")),
            execution=execution,
            modalities=normalized,
            tool_calling=data.get("tool_calling", False),
            structured_output=data.get("structured_output", False),
            context_window_tokens=limits["context_window_tokens"],
            max_output_tokens=limits["max_output_tokens"],
            notes=str(data.get("notes", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["modalities"] = list(self.modalities)
        return result


def inspect_capabilities(capabilities: RuntimeCapabilities) -> dict[str, Any]:
    """Return explicit facts and conservative operating implications."""
    implications = [
        "Treat undeclared capabilities as unavailable until confirmed by the host.",
        "Keep model routing and external data transfer behind explicit authorization.",
        "Verify important outputs independently regardless of model size.",
    ]
    if not capabilities.tool_calling:
        implications.append("Use only tools exposed by the host outside the model, or keep the task self-contained.")
    if not capabilities.structured_output:
        implications.append("Validate structured responses in the host; do not assume schema-constrained generation.")
    if capabilities.context_window_tokens is None:
        implications.append("Context limit is unknown; keep context compact and watch for truncation.")
    if "image" not in capabilities.modalities:
        implications.append("Image input is not declared; request text/OCR descriptions or an image-capable tool when needed.")
    if "audio" not in capabilities.modalities:
        implications.append("Audio input is not declared; use a transcript or an audio-capable tool when needed.")
    if "video" not in capabilities.modalities:
        implications.append("Video input is not declared; use timestamped frames or a video-capable tool when needed.")
    return {"capabilities": capabilities.to_dict(), "operating_implications": implications}
