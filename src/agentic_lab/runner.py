"""Experiment orchestration. Reference labels enter only at evaluation time."""

from __future__ import annotations

import json
import math
import os
import platform
import sqlite3
import sys
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any

from .core import Action, ChallengeSpec, Retrieval, RunConfig, RunResult
from .evaluation import evaluate_queries
from .resources import path as resource_path
from .retrieval import StaticRetrievalEnvironment, load_corpus, load_queries, validate_search
from .strategies import build_strategy

DATA = resource_path("datasets")


def run(strategy_id: str, top_k: int, corpus_path: Path = DATA / "rag.jsonl", query_path: Path = DATA / "rag-queries.jsonl", *, extension: str | None = None, strategy_config: dict[str, Any] | None = None) -> RunResult:
    validate_search("fixture query", top_k)
    documents, corpus_hash = load_corpus(corpus_path)
    documents_by_id = {doc.id: doc for doc in documents}
    queries, query_hash = load_queries(query_path)
    unknown_labels = sorted({item for row in queries for item in row["relevant_ids"]} - documents_by_id.keys())
    if unknown_labels:
        raise ValueError(f"query labels reference unknown document IDs: {', '.join(unknown_labels)}")
    strategy = build_strategy(strategy_id, documents, extension, strategy_config)
    challenge_data = json.loads(resource_path("challenges/retrieval-basics.json").read_text(encoding="utf-8"))
    challenge = ChallengeSpec.from_dict(challenge_data)
    recorded_config = dict(getattr(strategy, "config", {}))
    json.dumps(recorded_config)
    config = RunConfig(challenge.id, challenge.version, strategy.id, strategy.version, top_k, corpus_hash,
                       limits={"queries": len(queries), "top_k": top_k}, strategy_config=recorded_config)
    environment = StaticRetrievalEnvironment(documents)
    environment.reset(config)
    output: dict[str, list[str]] = {}
    retrieved: dict[str, list[dict[str, Any]]] = {}
    trace: list[dict[str, Any]] = []
    tie_diagnostics: dict[str, Any] = {}
    start = time.perf_counter_ns()
    retrieval_elapsed_ns = 0
    try:
        for row in queries:
            qid, query = str(row["id"]), str(row["query"])
            action = Action(qid, query, top_k)
            request = environment.step(action)
            retrieval_start = time.perf_counter_ns()
            results = strategy.retrieve(request.query, top_k)
            retrieval_elapsed_ns += time.perf_counter_ns() - retrieval_start
            validate_results(results, top_k, documents_by_id)
            output[qid] = [item.document_id for item in results]
            retrieved[qid] = [{"document_id": item.document_id, "score": item.score} for item in results]
            obs = environment.observe(qid, query, results)
            trace.append({"action": {"query_id": qid, "query": query, "top_k": top_k}, "observation": {"query_id": request.query_id, "document_ids": [doc.id for doc in obs.documents], "retrievals": [{"document_id": item.document_id, "score": item.score} for item in obs.retrievals]}})
            diagnose_ties = getattr(strategy, "tie_diagnostics", None)
            tie_diagnostics[qid] = diagnose_ties(query, top_k) if callable(diagnose_ties) else {
                "known": False, "tie_groups": [], "at_cutoff": None,
                "reason": "strategy does not expose tie diagnostics",
            }
        elapsed_ms = (time.perf_counter_ns() - start) / 1_000_000
        metrics = evaluate_queries(output, queries, top_k)
        per_query = metrics.pop("per_query")
        metrics.update({"retrieved_documents": float(sum(map(len, output.values()))), "context_characters": float(sum(len(documents_by_id[doc_id].text) for ids in output.values() for doc_id in ids))})
        metrics["latency_ms"] = elapsed_ms
        config_data = {"top_k": top_k, "seed": config.seed, "corpus_hash": corpus_hash,
                       "query_dataset_hash": query_hash, "metric_semantics": metrics["metric_semantics"],
                       "evaluator": {"id": "retrieval-evaluator", "version": metrics["metric_semantics"]},
                       "runtime": {"python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
                                   "implementation": platform.python_implementation()},
                       "corpus_name": corpus_path.name, "query_dataset_name": query_path.name,
                       "limits": config.limits, "environment_config": config.environment_config,
                       "strategy_config": config.strategy_config, "extension": extension,
                       "retrieval_runtime": {
                           "query_retrieval_latency_ms": retrieval_elapsed_ns / 1_000_000,
                           "model_load_ms": getattr(strategy, "model_load_ms", None),
                           "indexing_ms": getattr(strategy, "indexing_ms", None),
                           "index_size_bytes": getattr(strategy, "index_size_bytes", None),
                           "embedding_index_cache_hit": getattr(strategy, "cache_hit", None),
                       }}
        return RunResult("2.0", str(uuid.uuid4()), {"id": challenge.id, "version": challenge.version},
                         {"id": environment.id, "version": environment.version}, corpus_hash,
                         {"id": strategy.id, "version": strategy.version, "capabilities": list(getattr(strategy, "capabilities", []))},
                         config_data, "completed", retrieved, metrics, trace,
                         {"per_query": per_query, "ties_by_query": tie_diagnostics}, elapsed_ms,
                         {"tokens": None, "cost": None}, [])
    finally:
        strategy.close() if hasattr(strategy, "close") else None
        environment.close()


def compare(top_k: int, corpus_path: Path = DATA / "rag.jsonl", query_path: Path = DATA / "rag-queries.jsonl", strategies: tuple[str, ...] = ("original-order", "lexical"), *, extensions: dict[str, str] | None = None, strategy_configs: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    if not strategies or len(strategies) != len(set(strategies)):
        raise ValueError("comparison strategies must be a non-empty unique list")
    extensions = extensions or {}
    strategy_configs = strategy_configs or {}
    unselected = (set(extensions) | set(strategy_configs)) - set(strategies)
    if unselected:
        raise ValueError(f"extension/config provided for unselected strategies: {', '.join(sorted(unselected))}")
    return {"schema_version": "2.0", "runs": [run(name, top_k, corpus_path, query_path,
            extension=extensions.get(name), strategy_config=strategy_configs.get(name)).to_dict() for name in strategies]}


def validate_results(results: object, top_k: int, documents: dict[str, object]) -> None:
    if not isinstance(results, list) or len(results) > top_k or any(not isinstance(item, Retrieval) for item in results):
        raise ValueError("strategy returned malformed results or exceeded top_k")
    ids = [item.document_id for item in results]
    if len(ids) != len(set(ids)) or any(item not in documents for item in ids):
        raise ValueError("strategy returned duplicate or unknown document IDs")
    if any(item.score is not None and (not isinstance(item.score, (int, float)) or isinstance(item.score, bool) or not math.isfinite(item.score)) for item in results):
        raise ValueError("strategy returned a non-finite score")


def export(result: RunResult | dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.parent.name == ".lab" and os.name != "nt":
        os.chmod(path.parent, 0o700)
    data = result.to_dict() if isinstance(result, RunResult) else result
    content = (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    with tempfile.NamedTemporaryFile("wb", dir=path.parent, delete=False) as temporary:
        temporary.write(content)
        temporary_path = Path(temporary.name)
    if os.name != "nt":
        os.chmod(temporary_path, 0o600)
    temporary_path.replace(path)
