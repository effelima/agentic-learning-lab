"""Deterministic contract tests for optional vector and hybrid retrieval."""

import builtins
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agentic_lab.core import Document
from agentic_lab.semantic import (
    HybridSearch,
    SemanticSearch,
    cosine_similarity,
    reciprocal_rank_fusion,
    validate_vectors,
)


class FakeEncoder:
    model_id = "test/multilingual"
    version = "test-1"
    model_revision = "revision-1"
    dimension = 2

    def __init__(self):
        self.calls = []

    def encode(self, texts):
        self.calls.append(list(texts))
        return [[1.0, 0.0] if text in {"first", "query"} else [0.0, 1.0] for text in texts]


class SemanticRetrievalTests(unittest.TestCase):
    def test_cosine_known_values_and_invalid_vectors(self):
        self.assertEqual(cosine_similarity([1, 0], [1, 0]), 1.0)
        self.assertEqual(cosine_similarity([1, 0], [0, 1]), 0.0)
        self.assertAlmostEqual(cosine_similarity([1, 1], [1, 0]), 2 ** -0.5)
        for left, right in (([], []), ([1], [1, 2]), ([0, 0], [1, 0]), ([float("nan")], [1])):
            with self.subTest(left=left, right=right), self.assertRaises(ValueError):
                cosine_similarity(left, right)

    def test_vector_count_dimension_and_finiteness_validation(self):
        validate_vectors([[1.0, 0.0]], 1, 2)
        for vectors, count, dimension, message in (([], 1, 2, "returned"),
                                                    ([[1.0]], 1, 2, "dimension"),
                                                    ([[float("inf"), 0]], 1, 2, "non-finite")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                validate_vectors(vectors, count, dimension)

    def test_cache_reuse_and_corpus_model_or_version_invalidation(self):
        docs = [Document("d1", "first"), Document("d2", "second")]
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            first_encoder = FakeEncoder()
            first = SemanticSearch(docs, {"vector_cache": cache}, encoder=first_encoder)
            self.assertFalse(first.cache_hit)
            self.assertEqual(first.index_size_bytes, next(cache.glob("*.json")).stat().st_size)
            first.close()

            warm_encoder = FakeEncoder()
            warm = SemanticSearch(docs, {"vector_cache": cache}, encoder=warm_encoder)
            self.assertTrue(warm.cache_hit)
            self.assertEqual(len(warm_encoder.calls), 0)
            self.assertEqual(warm.retrieve("query", 1)[0].document_id, "d1")
            warm.close()

            changed_corpus = SemanticSearch([Document("d1", "changed")], {"vector_cache": cache}, encoder=FakeEncoder())
            self.assertFalse(changed_corpus.cache_hit)
            changed_corpus.close()

            changed_model = FakeEncoder()
            changed_model.model_id = "test/another-model"
            changed = SemanticSearch(docs, {"vector_cache": cache}, encoder=changed_model)
            self.assertFalse(changed.cache_hit)
            changed.close()

            changed_version = FakeEncoder()
            changed_version.version = "test-2"
            versioned = SemanticSearch(docs, {"vector_cache": cache}, encoder=changed_version)
            self.assertFalse(versioned.cache_hit)
            versioned.close()

            changed_threads = SemanticSearch(docs, {"vector_cache": cache, "threads": 2}, encoder=FakeEncoder())
            self.assertFalse(changed_threads.cache_hit)
            changed_threads.close()

            changed_revision = FakeEncoder()
            changed_revision.model_revision = "revision-2"
            revisioned = SemanticSearch(docs, {"vector_cache": cache}, encoder=changed_revision)
            self.assertFalse(revisioned.cache_hit)
            revisioned.close()

    def test_semantic_sort_ties_are_document_id_ascending_and_empty_documents(self):
        encoder = FakeEncoder()
        with tempfile.TemporaryDirectory() as directory:
            strategy = SemanticSearch([Document("z", "first"), Document("a", "first")],
                                      {"vector_cache": Path(directory)}, encoder=encoder)
            # Both vectors are identical, so the documented secondary key decides.
            result = strategy.retrieve("query", 2)
            self.assertEqual([item.document_id for item in result], ["a", "z"])
            strategy.close()
            empty = SemanticSearch([], {"vector_cache": Path(directory) / "empty"}, encoder=FakeEncoder())
            self.assertEqual(empty.retrieve("unanswerable query", 3), [])
            empty.close()

    def test_rrf_known_values_order_ties_and_validation(self):
        ranking = reciprocal_rank_fusion([["a", "b"], ["b", "c"]], rrf_k=2)
        self.assertEqual([doc_id for doc_id, _ in ranking], ["b", "a", "c"])
        self.assertAlmostEqual(dict(ranking)["b"], 1 / 4 + 1 / 3)
        self.assertEqual(reciprocal_rank_fusion([["z", "a"], ["a", "z"]], rrf_k=1)[0][0], "a")
        self.assertEqual(reciprocal_rank_fusion([[], []]), [])
        for args in (([["a"]], 0, None), ([["a"]], 1, [-1]), ([["a"]], 1, [True]),
                     ([["a"]], 1, [1, 2]), ([["a", "a"]], 1, None)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                reciprocal_rank_fusion(args[0], rrf_k=args[1], weights=args[2])

    def test_hybrid_uses_both_rankings_and_respects_top_k(self):
        docs = [Document("d1", "first"), Document("d2", "second")]
        with tempfile.TemporaryDirectory() as directory:
            strategy = HybridSearch(docs, {"vector_cache": Path(directory), "rrf_k": 2,
                                           "lexical_candidates": 2, "semantic_candidates": 2}, encoder=FakeEncoder())
            results = strategy.retrieve("first", 1)
            self.assertEqual(len(results), 1)
            self.assertEqual(strategy.config["fusion"], "weighted-reciprocal-rank-fusion")
            strategy.close()

    def test_runner_compares_all_four_strategies_on_same_fixture_with_explicit_config(self):
        from agentic_lab.runner import DATA, compare
        import agentic_lab.semantic as semantic

        with tempfile.TemporaryDirectory() as directory:
            common = {"vector_cache": str(Path(directory) / "vectors")}
            configs = {"semantic": common | {"candidate_count": 3},
                       "hybrid": common | {"lexical_candidates": 3, "semantic_candidates": 3, "rrf_k": 60}}
            with patch.object(semantic, "FastEmbedEncoder", side_effect=lambda *args, **kwargs: FakeEncoder()):
                result = compare(2, DATA / "v2/corpus.jsonl", DATA / "v2/queries.jsonl",
                                 ("original-order", "lexical", "semantic", "hybrid"), strategy_configs=configs)
            self.assertEqual([run["strategy"]["id"] for run in result["runs"]],
                             ["original-order", "lexical", "semantic", "hybrid"])
            for run in result["runs"]:
                self.assertEqual(run["config"]["top_k"], 2)
                self.assertEqual(run["config"]["corpus_hash"], result["runs"][0]["config"]["corpus_hash"])

    def test_missing_optional_dependency_has_actionable_error(self):
        real_import = builtins.__import__

        def missing_fastembed(name, *args, **kwargs):
            if name == "fastembed":
                raise ImportError("missing for test")
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=missing_fastembed):
            from agentic_lab.semantic import FastEmbedEncoder

            with self.assertRaisesRegex(RuntimeError, "optional; install it"):
                FastEmbedEncoder()

    def test_download_requires_explicit_cli_confirmation(self):
        from agentic_lab.cli import main
        from contextlib import redirect_stdout
        from io import StringIO

        with patch("agentic_lab.cli.FastEmbedEncoder") as encoder:
            self.assertEqual(main(["download-model"]), 2)
            encoder.assert_not_called()
            with redirect_stdout(StringIO()):
                self.assertEqual(main(["download-model", "--confirm-download"]), 0)
            encoder.assert_called_once()
            self.assertTrue(encoder.call_args.kwargs["allow_download"])

    def test_cached_model_loading_failure_is_clear_and_does_not_download(self):
        import types
        from agentic_lab.semantic import FastEmbedEncoder

        class UnavailableModel:
            received = None

            def __init__(self, **kwargs):
                UnavailableModel.received = kwargs
                raise OSError("model not cached")

        with patch.dict("sys.modules", {"fastembed": types.SimpleNamespace(TextEmbedding=UnavailableModel)}):
            with self.assertRaisesRegex(RuntimeError, "download-model --confirm-download"):
                FastEmbedEncoder()
        self.assertIs(UnavailableModel.received["local_files_only"], True)


if __name__ == "__main__":
    unittest.main()
