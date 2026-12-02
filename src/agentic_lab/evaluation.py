"""Independent retrieval metrics with documented edge-case behavior."""

from __future__ import annotations


def evaluate(outputs: dict[str, list[str]], labels: dict[str, list[str]], top_k: int) -> dict[str, float]:
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    precision: list[float] = []
    recall: list[float] = []
    reciprocal_rank: list[float] = []
    for query_id, relevant in labels.items():
        expected = set(relevant)
        retrieved = list(dict.fromkeys(outputs.get(query_id, [])))[:top_k]
        hits = [item for item in retrieved if item in expected]
        precision.append(len(hits) / top_k)
        recall.append(len(hits) / len(expected) if expected else 0.0)
        reciprocal_rank.append(1 / (retrieved.index(hits[0]) + 1) if hits else 0.0)
    count = len(labels) or 1
    return {
        f"precision@{top_k}": sum(precision) / count,
        f"recall@{top_k}": sum(recall) / count,
        "mrr": sum(reciprocal_rank) / count,
    }
