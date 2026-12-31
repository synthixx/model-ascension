"""Small, transparent, project-local JSONL memory store."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Iterable


def default_memory_path() -> Path:
    return Path(".ascension") / "memory.jsonl"


def _tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-zA-Z0-9_'-]{2,}", text.lower())}


def add_memory(text: str, path: Path | str | None = None, tags: Iterable[str] = ()) -> dict:
    if not text or not text.strip():
        raise ValueError("Memory text must not be empty.")
    target = Path(path) if path else default_memory_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "text": text.strip(),
        "tags": [str(tag).strip() for tag in tags if str(tag).strip()],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def search_memory(query: str, path: Path | str | None = None, limit: int = 5) -> list[dict]:
    if limit < 1:
        raise ValueError("limit must be at least 1")
    target = Path(path) if path else default_memory_path()
    if not target.exists():
        return []
    query_terms = _tokens(query)
    if not query_terms:
        return []
    ranked = []
    with target.open(encoding="utf-8") as handle:
        for index, line in enumerate(handle):
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            searchable = " ".join([record.get("text", ""), *record.get("tags", [])])
            terms = _tokens(searchable)
            overlap = len(query_terms & terms)
            if overlap:
                score = overlap / max(len(query_terms), 1)
                ranked.append((score, index, record))
    ranked.sort(key=lambda item: (-item[0], -item[1]))
    return [{"score": round(score, 4), **record} for score, _, record in ranked[:limit]]
