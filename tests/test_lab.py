import json
import tempfile
import unittest
from pathlib import Path

from agentic_lab.cli import main
from agentic_lab.core import Action, ChallengeSpec, LearningProgress, Retrieval, RunConfig
from agentic_lab.evaluation import evaluate
from agentic_lab.progress import load, save
from agentic_lab.retrieval import STRATEGY_FACTORIES, Document, LexicalSearch, OriginalOrder, StaticRetrievalEnvironment, load_corpus
from agentic_lab.runner import DATA, compare, run, validate_results


class LabTests(unittest.TestCase):
    def test_metric_edges_and_denominators(self):
        result = evaluate({"q1": ["a", "a", "b"], "q2": []}, {"q1": ["b"], "q2": []}, 2)
        self.assertEqual(result, {"precision@2": 0.25, "recall@2": 0.5, "mrr": 0.25})
        self.assertEqual(evaluate({}, {"q": ["x"]}, 5)["precision@5"], 0)
        self.assertEqual(evaluate({}, {}, 2)["mrr"], 0)

    def test_strategies_real_rankings_and_validation(self):
        docs, _ = load_corpus(DATA / "rag.jsonl")
        lexical = LexicalSearch(docs)
        try:
            self.assertEqual(lexical.retrieve("idempotência retry", 2)[0].document_id, "d5")
            self.assertEqual(lexical.retrieve("no matching vocabulary", 2), [])
            self.assertEqual([r.document_id for r in OriginalOrder(docs).retrieve("any words", 2)], ["d1", "d2"])
            with self.assertRaises(ValueError):
                lexical.retrieve("", 2)
            with self.assertRaises(ValueError):
                lexical.retrieve("valid", 0)
        finally:
            lexical.close()

    def test_ties_duplicates_and_empty_query_fixture(self):
        lexical = LexicalSearch([Document("z", "alpha beta"), Document("a", "alpha beta")])
        try:
            self.assertEqual([r.document_id for r in lexical.retrieve("alpha", 2)], ["a", "z"])
        finally:
            lexical.close()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.jsonl"
            path.write_text('{"id":"x","text":"one"}\n{"id":"x","text":"two"}\n')
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load_corpus(path)

    def test_malformed_strategy_output_is_rejected(self):
        docs = {"d1": object()}
        validate_results([Retrieval("d1", 0.5)], 1, docs)
        cases = (([Retrieval("missing")], 1, "unknown"), ([Retrieval("d1"), Retrieval("d1")], 2, "duplicate"), ([Retrieval("d1"), Retrieval("d1")], 1, "malformed"), ([Retrieval("d1", float("nan"))], 1, "non-finite"))
        for result, top_k, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                validate_results(result, top_k, docs)

    def test_environment_contract(self):
        env = StaticRetrievalEnvironment([Document("d", "document")])
        config = RunConfig("c", "1", "s", "1", 1, "hash")
        env.reset(config)
        observation = env.step(Action("q", "query", 1))
        self.assertEqual((observation.query_id, observation.query), ("q", "query"))
        with self.assertRaises(ValueError):
            env.step(Action("q", "", 1))
        env.close()

    def test_run_comparison_and_artifacts_are_real(self):
        baseline, lexical = compare(1)["runs"]
        self.assertNotEqual(baseline["metrics"]["recall@1"], lexical["metrics"]["recall@1"])
        self.assertEqual(lexical["retrieved"]["q1"][0]["document_id"], "d5")
        self.assertEqual(lexical["resources"], {"tokens": None, "cost": None})
        repeat = run("lexical", 1).to_dict()
        self.assertEqual(repeat["retrieved"], lexical["retrieved"])
        self.assertEqual(repeat["metrics"]["mrr"], lexical["metrics"]["mrr"])

    def test_learner_strategy_extension_and_comparison(self):
        class FirstDocumentStrategy:
            id = "test-first-document"
            version = "test"

            def __init__(self, documents):
                self.document = documents[0]

            def retrieve(self, query, top_k):
                return [Retrieval(self.document.id)]

        STRATEGY_FACTORIES["test-first-document"] = FirstDocumentStrategy
        self.addCleanup(STRATEGY_FACTORIES.pop, "test-first-document", None)
        result = run("test-first-document", 1).to_dict()
        self.assertEqual(result["strategy"]["id"], "test-first-document")
        self.assertEqual(len(compare(1, strategies=("original-order", "test-first-document"))["runs"]), 2)

    def test_progress_round_trip_and_confirmation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".lab" / "progress.json"
            progress = LearningProgress(module="01-rag", stage="predict", hypotheses=["increase k raises recall"])
            save(progress, path)
            self.assertEqual(load(path).hypotheses, progress.hypotheses)
            progress.completion_status = "completed"
            progress.demonstrated_knowledge = ["retrieval ranks candidates"]
            progress.run_refs = ["run-123"]
            progress.results = ["observed precision and recall"]
            progress.reflections = ["The baseline ignores relevance"]
            with self.assertRaisesRegex(ValueError, "confirmation"):
                save(progress, path)
            progress.learner_confirmed = True
            save(progress, path)
            self.assertEqual(load(path).completion_status, "completed")
            path.write_text('{"schema_version":"9"}')
            with self.assertRaisesRegex(ValueError, "schema"):
                load(path)

    def test_cli_smoke_and_error(self):
        from io import StringIO
        from contextlib import redirect_stdout, redirect_stderr

        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["modules"]), 0)
        self.assertEqual(len(json.loads(output.getvalue())["modules"]), 8)
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "run.json"
            with redirect_stdout(StringIO()):
                self.assertEqual(main(["run", "--strategy", "lexical", "--top-k", "2", "--output", str(out)]), 0)
            self.assertEqual(json.loads(out.read_text())["status"], "completed")
        with redirect_stderr(StringIO()):
            self.assertEqual(main(["run", "--top-k", "0"]), 2)

    def test_fixtures_and_module_manifest(self):
        manifest = json.loads((DATA.parent / "curriculum.json").read_text())
        self.assertEqual(len(manifest["modules"]), 8)
        self.assertEqual(len({module["id"] for module in manifest["modules"]}), 8)
        required = {"objectives", "prerequisites", "example", "references", "exercise", "hypothesis", "review", "hints", "assessment", "completion", "technical_requirements", "availability"}
        for module in manifest["modules"]:
            self.assertTrue(required.issubset(module))
            self.assertTrue((DATA.parent / module["references"][0]).is_file())
        challenge = json.loads((DATA.parent / "challenges/retrieval-basics.json").read_text())
        self.assertEqual(ChallengeSpec.from_dict(challenge).id, "retrieval-basics")
        with self.assertRaises(ValueError):
            ChallengeSpec.from_dict({"schema_version": "0"})


if __name__ == "__main__":
    unittest.main()
