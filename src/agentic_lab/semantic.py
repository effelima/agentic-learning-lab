"""Optional local semantic and hybrid retrieval strategies."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import math
import os
import tempfile
import time
from pathlib import Path
from typing import Any, Protocol

from .core import Document, Retrieval
from .retrieval import LexicalSearch, validate_search

DEFAULT_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DEFAULT_CACHE = Path.home() / ".cache" / "agentic-learning-lab" / "fastembed"
DEFAULT_VECTOR_CACHE = Path(".lab") / "retrieval-embeddings"
DEFAULT_RRF_K = 60


class Encoder(Protocol):
    model_id: str
    version: str
    dimension: int

    def encode(self, texts: list[str]) -> list[list[float]]: ...


class FastEmbedEncoder:
    """Thin adapter around FastEmbed; model resolution is offline by default."""

    def __init__(self, model_id: str = DEFAULT_MODEL, cache_dir: Path = DEFAULT_CACHE,
                 *, allow_download: bool = False, threads: int = 1):
        _positive_int(threads, "threads")
        try:
            from fastembed import TextEmbedding
        except ImportError as exc:
            raise RuntimeError("semantic retrieval is optional; install it with `python -m pip install -e '.[semantic]'`") from exc
        try:
            model_start = time.perf_counter_ns()
            self.model = TextEmbedding(
                model_name=model_id, cache_dir=str(cache_dir), threads=threads,
                providers=["CPUExecutionProvider"], local_files_only=not allow_download,
            )
        except Exception as exc:
            if not allow_download:
                raise RuntimeError(
                    f"embedding model {model_id!r} is not available locally; run `agentic-lab download-model --confirm-download` first"
                ) from exc
            raise RuntimeError(f"could not load embedding model {model_id!r}: {exc}") from exc
        self.model_id = model_id
        self.version = importlib.metadata.version("fastembed")
        self.dimension = int(self.model.embedding_size)
        model_engine = getattr(self.model, "model", None)
        model_dir = getattr(model_engine, "_model_dir", None)
        model_path = Path(model_dir) if model_dir else None
        self.model_revision = model_path.name if model_path and model_path.parent.name == "snapshots" else f"fastembed-{self.version}-registry"
        self.model_load_ms = (time.perf_counter_ns() - model_start) / 1_000_000

    def encode(self, texts: list[str]) -> list[list[float]]:
        return [[float(value) for value in vector] for vector in self.model.embed(texts)]

    def close(self) -> None:
        del self.model


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or len(left) != len(right):
        raise ValueError("vectors must be non-empty and have equal dimensions")
    if any(not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value)
           for value in (*left, *right)):
        raise ValueError("vectors must contain finite numbers")
    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if left_norm == 0 or right_norm == 0:
        raise ValueError("cosine similarity is undefined for a zero vector")
    return sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)


def validate_vectors(vectors: list[list[float]], expected_count: int, dimension: int) -> None:
    if len(vectors) != expected_count:
        raise ValueError(f"encoder returned {len(vectors)} vectors for {expected_count} texts")
    for index, vector in enumerate(vectors):
        if len(vector) != dimension:
            raise ValueError(f"embedding {index} has dimension {len(vector)}; expected {dimension}")
        if any(not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value)
               for value in vector):
            raise ValueError(f"embedding {index} contains non-finite values")


def reciprocal_rank_fusion(rankings: list[list[str]], *, rrf_k: int = DEFAULT_RRF_K,
                           weights: list[float] | None = None) -> list[tuple[str, float]]:
    if not rankings:
        return []
    if not isinstance(rrf_k, int) or isinstance(rrf_k, bool) or rrf_k < 1:
        raise ValueError("rrf_k must be a positive integer")
    if weights is None:
        weights = [1.0] * len(rankings)
    if len(weights) != len(rankings) or any(
        not isinstance(weight, (int, float)) or isinstance(weight, bool)
        or not math.isfinite(weight) or weight < 0 for weight in weights
    ):
        raise ValueError("weights must be finite non-negative values matching the rankings")
    scores: dict[str, float] = {}
    for ranking, weight in zip(rankings, weights):
        if len(ranking) != len(set(ranking)):
            raise ValueError("each ranking must contain unique document IDs")
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + weight / (rrf_k + rank)
    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))


class SemanticSearch:
    id = "semantic"
    version = "1.0"
    capabilities = ["local-model", "cosine-ranked-results", "cached-index"]

    def __init__(self, documents: list[Document], config: dict[str, Any] | None = None,
                 *, encoder: Encoder | None = None):
        config = dict(config or {})
        allowed = {"model", "cache_dir", "vector_cache", "threads", "candidate_count"}
        unknown = set(config) - allowed
        if unknown:
            raise ValueError(f"unknown semantic configuration: {', '.join(sorted(unknown))}")
        model_id = config.get("model", DEFAULT_MODEL)
        if not isinstance(model_id, str) or not model_id:
            raise ValueError("model must be a non-empty string")
        threads = _positive_int(config.get("threads", 1), "threads")
        candidate_count = config.get("candidate_count")
        if candidate_count is not None:
            _positive_int(candidate_count, "candidate_count")
        self.model_id = model_id
        self.vector_cache = Path(config.get("vector_cache", DEFAULT_VECTOR_CACHE))
        self.encoder = encoder or FastEmbedEncoder(
            self.model_id, Path(config.get("cache_dir", DEFAULT_CACHE)), threads=threads)
        self.model_load_ms = float(getattr(self.encoder, "model_load_ms", 0.0))
        self.candidate_count = candidate_count
        self.dimension = self.encoder.dimension
        if self.dimension < 1:
            raise ValueError("encoder dimension must be positive")
        self.config = {"model": self.encoder.model_id, "model_package": "fastembed",
                       "model_package_version": self.encoder.version, "dimension": self.dimension,
                       "model_revision": getattr(self.encoder, "model_revision", f"fastembed-{self.encoder.version}-registry"),
                       "similarity": "cosine", "normalization": "none; cosine normalizes at scoring",
                       "threads": threads,
                       "candidate_count": self.candidate_count,
                       "cache_format": "embedding-cache-v1"}
        self.documents = documents
        self.indexing_ms = 0.0
        self.cache_hit = False
        self._cache_path: Path | None = None
        start = time.perf_counter_ns()
        self.vectors = self._load_or_build_index()
        self.indexing_ms = (time.perf_counter_ns() - start) / 1_000_000
        self.index_size_bytes = self._cache_path.stat().st_size if self._cache_path and self._cache_path.exists() else sum(len(v) * 4 for v in self.vectors)

    def _cache_key(self) -> str:
        identity = {"schema": "embedding-cache-v1", "model": self.encoder.model_id,
                    "model_package_version": self.encoder.version, "dimension": self.dimension,
                    "model_revision": getattr(self.encoder, "model_revision", f"fastembed-{self.encoder.version}-registry"),
                    "threads": self.config["threads"],
                    "documents": [(document.id, document.text) for document in self.documents]}
        return hashlib.sha256(json.dumps(identity, ensure_ascii=False, sort_keys=True,
                                         separators=(",", ":")).encode()).hexdigest()

    def _load_or_build_index(self) -> list[list[float]]:
        key = self._cache_key()
        self.vector_cache.mkdir(parents=True, exist_ok=True)
        if os.name != "nt":
            os.chmod(self.vector_cache, 0o700)
        path = self.vector_cache / f"{key}.json"
        self._cache_path = path
        if path.is_file():
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                vectors = payload["vectors"]
                if payload["key"] == key:
                    validate_vectors(vectors, len(self.documents), self.dimension)
                    self.cache_hit = True
                    return vectors
            except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
                pass
        vectors = self.encoder.encode([document.text for document in self.documents])
        validate_vectors(vectors, len(self.documents), self.dimension)
        payload = json.dumps({"key": key, "model": self.encoder.model_id,
                              "model_package_version": self.encoder.version,
                              "model_revision": self.config["model_revision"],
                              "dimension": self.dimension, "vectors": vectors},
                             separators=(",", ":")) + "\n"
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.vector_cache,
                                         delete=False) as temporary:
            temporary.write(payload)
            temporary_path = Path(temporary.name)
        if os.name != "nt":
            os.chmod(temporary_path, 0o600)
        temporary_path.replace(path)
        return vectors

    def retrieve(self, query: str, top_k: int) -> list[Retrieval]:
        validate_search(query, top_k)
        candidate_count = self.candidate_count or top_k
        query_vector = self.encoder.encode([query])
        validate_vectors(query_vector, 1, self.dimension)
        ranked = [(document.id, cosine_similarity(query_vector[0], vector))
                  for document, vector in zip(self.documents, self.vectors)]
        ranked.sort(key=lambda item: (-item[1], item[0]))
        return [Retrieval(doc_id, score) for doc_id, score in ranked[:min(candidate_count, top_k)]]

    def close(self) -> None:
        close = getattr(self.encoder, "close", None)
        if callable(close):
            close()


class HybridSearch:
    id = "hybrid"
    version = "1.0"
    capabilities = ["local-model", "lexical-semantic-fusion", "rrf", "cached-index"]

    def __init__(self, documents: list[Document], config: dict[str, Any] | None = None,
                 *, encoder: Encoder | None = None):
        config = dict(config or {})
        allowed = {"model", "cache_dir", "vector_cache", "threads", "semantic_candidates",
                   "lexical_candidates", "rrf_k", "semantic_weight", "lexical_weight"}
        unknown = set(config) - allowed
        if unknown:
            raise ValueError(f"unknown hybrid configuration: {', '.join(sorted(unknown))}")
        self.semantic_candidates = _positive_int(config.get("semantic_candidates", 10), "semantic_candidates")
        self.lexical_candidates = _positive_int(config.get("lexical_candidates", 10), "lexical_candidates")
        self.rrf_k = _positive_int(config.get("rrf_k", DEFAULT_RRF_K), "rrf_k")
        self.weights = [_weight(config.get("lexical_weight", 1.0), "lexical_weight"),
                        _weight(config.get("semantic_weight", 1.0), "semantic_weight")]
        semantic_config = {key: config[key] for key in ("model", "cache_dir", "vector_cache", "threads") if key in config}
        self.semantic = SemanticSearch(documents, semantic_config, encoder=encoder)
        self.lexical = LexicalSearch(documents)
        self.config = {**self.semantic.config, "lexical_candidates": self.lexical_candidates,
                       "semantic_candidates": self.semantic_candidates, "rrf_k": self.rrf_k,
                       "weights": {"lexical": self.weights[0], "semantic": self.weights[1]},
                       "fusion": "weighted-reciprocal-rank-fusion"}

    @property
    def indexing_ms(self) -> float:
        return self.semantic.indexing_ms

    @property
    def model_load_ms(self) -> float:
        return self.semantic.model_load_ms

    @property
    def index_size_bytes(self) -> int:
        return self.semantic.index_size_bytes

    @property
    def cache_hit(self) -> bool:
        return self.semantic.cache_hit

    def retrieve(self, query: str, top_k: int) -> list[Retrieval]:
        validate_search(query, top_k)
        lexical = self.lexical.retrieve(query, self.lexical_candidates)
        semantic = self.semantic.retrieve(query, self.semantic_candidates)
        fused = reciprocal_rank_fusion([[item.document_id for item in lexical],
                                       [item.document_id for item in semantic]],
                                      rrf_k=self.rrf_k, weights=self.weights)
        return [Retrieval(doc_id, score) for doc_id, score in fused[:top_k]]

    def close(self) -> None:
        self.lexical.close()
        self.semantic.close()


def _positive_int(value: Any, name: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _weight(value: Any, name: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a finite non-negative number")
    return float(value)
