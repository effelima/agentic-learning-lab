"""Experiment orchestration. Reference labels enter only at evaluation time."""

from __future__ import annotations

import json
import math
import time
import uuid
from pathlib import Path
from typing import Any

from .core import Action, ChallengeSpec, Retrieval, RunConfig, RunResult
from .evaluation import evaluate
from .retrieval import StaticRetrievalEnvironment, create_strategy, load_corpus, load_queries, validate_search

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "datasets"


def run(strategy_id: str, top_k: int, corpus_path: Path = DATA / "rag.jsonl", query_path: Path = DATA / "rag-queries.jsonl") -> RunResult:
    validate_search("fixture query", top_k)
    documents, corpus_hash = load_corpus(corpus_path)
    documents_by_id = {doc.id: doc for doc in documents}
    queries, query_hash = load_queries(query_path)
    unknown_labels = sorted({item for row in queries for item in row["relevant_ids"]} - documents_by_id.keys())
    if unknown_labels:
        raise ValueError(f"query labels reference unknown document IDs: {', '.join(unknown_labels)}")
    strategy = create_strategy(strategy_id, documents)
    challenge_data = json.loads((ROOT / "challenges/retrieval-basics.json").read_text(encoding="utf-8"))
    challenge = ChallengeSpec.from_dict(challenge_data)
    strategy_config = {"ranking": "SQLite FTS5 bm25()"} if strategy_id == "lexical" else {"ranking": "original corpus order"} if strategy_id == "original-order" else {"parameters": {}}
    config = RunConfig(challenge.id, challenge.version, strategy.id, strategy.version, top_k, corpus_hash, limits={"queries": len(queries), "top_k": top_k}, strategy_config=strategy_config)
    environment = StaticRetrievalEnvironment(documents)
    environment.reset(config)
    output: dict[str, list[str]] = {}
    retrieved: dict[str, list[dict[str, Any]]] = {}
    trace: list[dict[str, Any]] = []
    start = time.perf_counter_ns()
    try:
        for row in queries:
            qid, query = str(row["id"]), str(row["query"])
            action = Action(qid, query, top_k)
            request = environment.step(action)
            results = strategy.retrieve(request.query, top_k)
            validate_results(results, top_k, documents_by_id)
            output[qid] = [item.document_id for item in results]
            retrieved[qid] = [{"document_id": item.document_id, "score": item.score} for item in results]
            obs = environment.observe(qid, query, results)
            trace.append({"action": {"query_id": qid, "query": query, "top_k": top_k}, "observation": {"query_id": request.query_id, "document_ids": [doc.id for doc in obs.documents], "retrievals": [{"document_id": item.document_id, "score": item.score} for item in obs.retrievals]}})
        elapsed_ms = (time.perf_counter_ns() - start) / 1_000_000
        labels = {str(row["id"]): [str(item) for item in row["relevant_ids"]] for row in queries}
        metrics = evaluate(output, labels, top_k)
        metrics.update({"retrieved_documents": float(sum(map(len, output.values()))), "context_characters": float(sum(len(documents_by_id[doc_id].text) for ids in output.values() for doc_id in ids))})
        metrics["latency_ms"] = elapsed_ms
        return RunResult("1.0", str(uuid.uuid4()), {"id": challenge.id, "version": challenge.version}, {"id": environment.id, "version": environment.version}, corpus_hash, {"id": strategy.id, "version": strategy.version}, {"top_k": top_k, "seed": config.seed, "query_dataset_hash": query_hash, "limits": config.limits, "environment_config": config.environment_config, "strategy_config": config.strategy_config}, "completed", retrieved, metrics, trace, elapsed_ms, {"tokens": None, "cost": None}, [])
    finally:
        strategy.close() if hasattr(strategy, "close") else None
        environment.close()


def compare(top_k: int, corpus_path: Path = DATA / "rag.jsonl", query_path: Path = DATA / "rag-queries.jsonl", strategies: tuple[str, ...] = ("original-order", "lexical")) -> dict[str, Any]:
    if not strategies or len(strategies) != len(set(strategies)):
        raise ValueError("comparison strategies must be a non-empty unique list")
    return {"schema_version": "1.0", "runs": [run(name, top_k, corpus_path, query_path).to_dict() for name in strategies]}


def validate_results(results: object, top_k: int, documents: dict[str, object]) -> None:
    if not isinstance(results, list) or len(results) > top_k or any(not isinstance(item, Retrieval) for item in results):
        raise ValueError("strategy returned malformed results or exceeded top_k")
    ids = [item.document_id for item in results]
    if len(ids) != len(set(ids)) or any(item not in documents for item in ids):
        raise ValueError("strategy returned duplicate or unknown document IDs")
    if any(item.score is not None and (not isinstance(item.score, (int, float)) or isinstance(item.score, bool) or not math.isfinite(item.score)) for item in results):
        raise ValueError("strategy returned a non-finite score")


def export(result: RunResult | dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = result.to_dict() if isinstance(result, RunResult) else result
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
