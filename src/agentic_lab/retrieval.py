"""Synthetic static retrieval environment and deterministic strategies."""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from pathlib import Path
from typing import Callable

from .core import Action, Document, Observation, Retrieval, RunConfig, Strategy

TOKEN_RE = re.compile(r"[\w]+", re.UNICODE)


def read_jsonl(path: Path) -> list[dict[str, object]]:
    try:
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read fixture {path}: {exc}") from exc


def load_corpus(path: Path) -> tuple[list[Document], str]:
    rows = read_jsonl(path)
    if any(not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"] or not isinstance(row.get("text"), str) or not row["text"].strip() for row in rows):
        raise ValueError("dataset documents require non-empty string IDs and text")
    documents = [Document(row["id"], row["text"]) for row in rows]
    ids = [document.id for document in documents]
    if len(ids) != len(set(ids)):
        raise ValueError("dataset contains duplicate document IDs")
    if not documents or any(not doc.id or not doc.text for doc in documents):
        raise ValueError("dataset documents require non-empty IDs and text")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return documents, digest


def load_queries(path: Path) -> tuple[list[dict[str, object]], str]:
    rows = read_jsonl(path)
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError("each query fixture line must be a JSON object")
    if not rows:
        raise ValueError("query fixture must contain at least one query")
    allowed = {"id", "query", "relevant_ids", "answerable"}
    if any(set(row) - allowed for row in rows):
        unknown = sorted(set().union(*(set(row) - allowed for row in rows)))
        raise ValueError(f"unknown query fields: {', '.join(unknown)}")
    if any(not isinstance(row.get("id"), str) or not row["id"] or not isinstance(row.get("query"), str) or not row["query"].strip() or not isinstance(row.get("relevant_ids"), list) or any(not isinstance(item, str) or not item for item in row["relevant_ids"]) for row in rows):
        raise ValueError("queries require non-empty string IDs/text and string relevant_ids")
    for row in rows:
        if len(row["relevant_ids"]) != len(set(row["relevant_ids"])):
            raise ValueError(f"query {row['id']!r} contains duplicate relevant IDs")
        declared = row.get("answerable", bool(row["relevant_ids"]))
        if not isinstance(declared, bool):
            raise ValueError(f"query {row['id']!r} answerable must be boolean")
        if declared != bool(row["relevant_ids"]):
            raise ValueError(f"query {row['id']!r} answerable must agree with relevant_ids")
        row["answerable"] = declared
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("query fixture contains duplicate query IDs")
    return rows, hashlib.sha256(path.read_bytes()).hexdigest()


class StaticRetrievalEnvironment:
    id = "static-retrieval"
    version = "1.0"

    def __init__(self, documents: list[Document]):
        self.documents = documents
        self.by_id = {doc.id: doc for doc in documents}

    def reset(self, config: RunConfig) -> None:
        validate_search("fixture query", config.top_k)

    def step(self, action: Action) -> Observation:
        if not isinstance(action.query_id, str) or not action.query_id:
            raise ValueError("query_id must not be empty")
        validate_search(action.query, action.top_k)
        return Observation(action.query_id, action.query, tuple())

    def observe(self, query_id: str, query: str, results: list[Retrieval]) -> Observation:
        return Observation(query_id, query, tuple(self.by_id[item.document_id] for item in results), tuple(results))

    def close(self) -> None:
        pass


class OriginalOrder:
    id = "original-order"
    version = "1.0"
    config = {"ranking": "original corpus order"}
    capabilities = ["deterministic", "ranked-results"]

    def __init__(self, documents: list[Document]):
        self.documents = documents

    def retrieve(self, query: str, top_k: int) -> list[Retrieval]:
        validate_search(query, top_k)
        return [Retrieval(doc.id, None) for doc in self.documents[:top_k]]

    def tie_diagnostics(self, query: str, top_k: int) -> dict[str, object]:
        return {"known": False, "tie_groups": [], "at_cutoff": None, "reason": "strategy does not expose comparable scores"}


class LexicalSearch:
    id = "lexical"
    version = "1.0"
    config = {"engine": "SQLite FTS5", "ranking": "BM25", "tie_break": "document_id ascending"}
    capabilities = ["deterministic", "ranked-results", "tie-diagnostics"]

    def __init__(self, documents: list[Document]):
        self.db = sqlite3.connect(":memory:")
        try:
            self.db.execute("CREATE VIRTUAL TABLE docs USING fts5(id UNINDEXED, text)")
        except sqlite3.OperationalError as exc:
            self.db.close()
            raise RuntimeError("SQLite was built without FTS5; use a Python build with FTS5 enabled") from exc
        self.db.executemany("INSERT INTO docs(id,text) VALUES (?,?)", [(doc.id, doc.text) for doc in documents])

    def retrieve(self, query: str, top_k: int) -> list[Retrieval]:
        validate_search(query, top_k)
        tokens = TOKEN_RE.findall(query)
        if not tokens:
            return []
        match = " OR ".join('"' + token.replace('"', '""') + '"' for token in tokens)
        rows = self.db.execute(
            "SELECT id, bm25(docs) AS rank FROM docs WHERE docs MATCH ? ORDER BY rank ASC, id ASC LIMIT ?",
            (match, top_k),
        ).fetchall()
        return [Retrieval(doc_id, -float(rank)) for doc_id, rank in rows]

    def tie_diagnostics(self, query: str, top_k: int) -> dict[str, object]:
        validate_search(query, top_k)
        tokens = TOKEN_RE.findall(query)
        if not tokens:
            return {"known": True, "tie_groups": [], "at_cutoff": False}
        match = " OR ".join('"' + token.replace('"', '""') + '"' for token in tokens)
        rows = self.db.execute(
            "SELECT id, bm25(docs) AS rank FROM docs WHERE docs MATCH ? ORDER BY rank ASC, id ASC",
            (match,),
        ).fetchall()
        candidates = [(doc_id, -float(rank)) for doc_id, rank in rows]
        groups: list[dict[str, object]] = []
        start = 0
        while start < len(candidates):
            end = start + 1
            while end < len(candidates) and math.isclose(candidates[start][1], candidates[end][1], rel_tol=1e-12, abs_tol=1e-15):
                end += 1
            if end - start > 1:
                groups.append({"document_ids": [item[0] for item in candidates[start:end]],
                               "rank_start": start + 1, "rank_end": end, "score": candidates[start][1]})
            start = end
        at_cutoff = any(group["rank_start"] <= top_k < group["rank_end"] for group in groups)
        return {"known": True, "tie_groups": groups, "at_cutoff": at_cutoff,
                "candidate_count": len(candidates), "tie_break": "document_id ascending"}

    def close(self) -> None:
        self.db.close()


STRATEGY_FACTORIES: dict[str, Callable[[list[Document]], Strategy]] = {
    "original-order": OriginalOrder,
    "lexical": LexicalSearch,
}


def create_strategy(strategy_id: str, documents: list[Document]) -> Strategy:
    try:
        return STRATEGY_FACTORIES[strategy_id](documents)
    except KeyError as exc:
        raise ValueError(f"unknown strategy {strategy_id!r}; available: {', '.join(STRATEGY_FACTORIES)}") from exc


def validate_search(query: str, top_k: int) -> None:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must not be empty")
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
        raise ValueError("top_k must be a positive integer")
