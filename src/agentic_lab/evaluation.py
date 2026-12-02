"""Versioned retrieval metrics with explicit answerability and tie semantics."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

METRIC_SEMANTICS = "retrieval-v2"


def evaluate(outputs: dict[str, list[str]], labels: dict[str, list[str]], top_k: int) -> dict[str, float]:
    """Preserve v1 P@k, R@k and MRR for historical answerable fixtures."""
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
        raise ValueError("top_k must be at least 1")
    if not labels:
        raise ValueError("query set must not be empty")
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
    count = len(labels)
    return {
        f"precision@{top_k}": sum(precision) / count,
        f"recall@{top_k}": sum(recall) / count,
        "mrr": sum(reciprocal_rank) / count,
    }


def evaluate_queries(
    outputs: Mapping[str, list[str]], queries: list[dict[str, Any]], top_k: int,
) -> dict[str, Any]:
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
        raise ValueError("top_k must be at least 1")
    if not queries:
        raise ValueError("query set must not be empty")
    answerable: dict[str, list[str]] = {}
    per_query: list[dict[str, Any]] = []
    answerable_empty = unanswerable_empty = 0
    for row in queries:
        query_id = row["id"]
        relevant = row["relevant_ids"]
        is_answerable = row["answerable"]
        retrieved = list(dict.fromkeys(outputs.get(query_id, [])))[:top_k]
        empty = not retrieved
        if is_answerable:
            answerable[query_id] = relevant
            answerable_empty += empty
            hits = [item for item in retrieved if item in set(relevant)]
            per_query.append({
                "query_id": query_id,
                "answerable": True,
                "precision": len(hits) / top_k,
                "recall": len(hits) / len(relevant),
                "reciprocal_rank": 1 / (retrieved.index(hits[0]) + 1) if hits else 0.0,
                "retrieval_abstained": empty,
            })
        else:
            unanswerable_empty += empty
            per_query.append({"query_id": query_id, "answerable": False, "precision": None,
                              "recall": None, "reciprocal_rank": None, "retrieval_abstained": empty})
    measured = evaluate(outputs, answerable, top_k) if answerable else {
        f"precision@{top_k}": None, f"recall@{top_k}": None, "mrr": None,
    }
    n_answerable = len(answerable)
    n_unanswerable = len(queries) - n_answerable
    measured.update({
        "metric_semantics": METRIC_SEMANTICS,
        "n_queries": len(queries),
        "n_answerable": n_answerable,
        "n_unanswerable": n_unanswerable,
        "retrieval_abstention_rate_answerable": answerable_empty / n_answerable if n_answerable else None,
        "retrieval_abstention_rate_unanswerable": unanswerable_empty / n_unanswerable if n_unanswerable else None,
        "per_query": per_query,
    })
    return measured
