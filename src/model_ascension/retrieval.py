"""Dependency-free lexical ranking for small local context collections."""

from __future__ import annotations

from collections import Counter
import math
import re
from typing import Iterable


def _terms(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9_'-]{2,}", text.lower())


def rank_context(query: str, documents: Iterable[dict], limit: int = 5) -> list[dict]:
    """Rank {id, text, ...} documents with a simple TF-IDF-like score.

    This is a lightweight lexical baseline, not semantic search. Use embeddings
    or domain-specific retrieval when lexical overlap is insufficient.
    """
    docs = list(documents)
    if limit < 1:
        raise ValueError("limit must be at least 1")
    q = set(_terms(query))
    if not q or not docs:
        return []
    tokenized = [Counter(_terms(str(doc.get("text", "")))) for doc in docs]
    df = {term: sum(1 for counts in tokenized if counts[term] > 0) for term in q}
    scored = []
    for index, (doc, counts) in enumerate(zip(docs, tokenized)):
        score = 0.0
        total = max(sum(counts.values()), 1)
        for term in q:
            tf = counts[term] / total
            idf = math.log(1 + (len(docs) + 1) / (df[term] + 1))
            score += tf * idf
        if score > 0:
            scored.append((score, index, doc))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [{"score": round(score, 6), **doc} for score, _, doc in scored[:limit]]
