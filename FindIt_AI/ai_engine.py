"""Text matching utilities for FindIt AI."""

from __future__ import annotations

from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _item_text(item: dict[str, Any]) -> str:
    """Build searchable text from an item's fields."""
    fields = [
        item.get("name", ""),
        item.get("category", ""),
        item.get("description", ""),
        item.get("location", ""),
    ]
    return " ".join(str(value).strip() for value in fields if value)


def find_matches(lost_item: dict[str, Any], found_items: list[dict[str, Any]], limit: int = 10) -> list[dict[str, Any]]:
    """Return found items ranked by TF-IDF cosine similarity.

    Similarity is a text similarity score, not a probability or proof of identity.
    """
    if not found_items:
        return []

    lost_text = _item_text(lost_item)
    if not lost_text.strip():
        return []

    found_texts = [_item_text(item) for item in found_items]
    all_texts = [lost_text] + found_texts

    try:
        matrix = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
        ).fit_transform(all_texts)
    except ValueError:
        # Happens when all input text consists only of stop words/punctuation.
        return [dict(item, similarity=0.0) for item in found_items[:limit]]

    scores = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
    ranked = []
    for item, score in zip(found_items, scores):
        result = dict(item)
        result["similarity"] = round(float(score) * 100, 2)
        ranked.append(result)

    ranked.sort(key=lambda row: row["similarity"], reverse=True)
    return ranked[: max(1, int(limit))]
