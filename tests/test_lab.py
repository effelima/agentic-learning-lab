import json
import os
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from agentic_lab.cli import main
from agentic_lab.core import Action, ChallengeSpec, LearningProgress, Retrieval, RunConfig
from agentic_lab.evaluation import evaluate, evaluate_queries
from agentic_lab.progress import ProgressBook, accept_legacy, load, resolve_progress_path, save, select_module
from agentic_lab.retrieval import STRATEGY_FACTORIES, Document, LexicalSearch, OriginalOrder, StaticRetrievalEnvironment, load_corpus, load_queries
from agentic_lab.runner import DATA, compare, run, validate_results


class LabTests(unittest.TestCase):
    def test_metric_edges_and_denominators(self):
        result = evaluate({"q1": ["a", "a", "b"], "q2": []}, {"q1": ["b"], "q2": []}, 2)
        self.assertEqual(result, {"precision@2": 0.25, "recall@2": 0.5, "mrr": 0.25})
        self.assertEqual(evaluate({}, {"q": ["x"]}, 5)["precision@5"], 0)
        with self.assertRaisesRegex(ValueError, "must not be empty"):
            evaluate({}, {}, 2)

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

    def test_query_fixture_rejects_empty_unknown_and_inconsistent_records(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "queries.jsonl"
            for content, expected in (("", "at least one"),
                                      ('{"id":"q","query":"hello","relevant_ids":[],"answerable":true}\n', "agree"),
                                      ('{"id":"q","query":"hello","relevant_ids":[],"note":"ignored?"}\n', "unknown query fields"),
                                      ('{"id":"q","query":"hello","relevant_ids":["d","d"]}\n', "duplicate relevant")):
                path.write_text(content, encoding="utf-8")
                with self.subTest(expected=expected), self.assertRaisesRegex(ValueError, expected):
                    load_queries(path)

    def test_answerability_metrics_have_manual_values_and_null_undefined(self):
        queries = [
            {"id": "q1", "answerable": True, "relevant_ids": ["a"]},
            {"id": "q2", "answerable": True, "relevant_ids": ["a", "b"]},
            {"id": "q3", "answerable": False, "relevant_ids": []},
        ]
        result = evaluate_queries({"q1": ["x"], "q2": ["b"], "q3": []}, queries, 1)
        self.assertEqual(result["n_answerable"], 2)
        self.assertEqual(result["n_unanswerable"], 1)
        self.assertEqual(result["precision@1"], 0.5)
        self.assertEqual(result["recall@1"], 0.25)
        self.assertEqual(result["mrr"], 0.5)
        self.assertIsNone(result["per_query"][2]["recall"])
        self.assertTrue(result["per_query"][2]["retrieval_abstained"])
        no_answers = evaluate_queries({"q": ["a"]}, [{"id": "q", "answerable": False, "relevant_ids": []}], 1)
        self.assertIsNone(no_answers["recall@1"])
        self.assertIsNone(no_answers["retrieval_abstention_rate_answerable"])
        with self.assertRaisesRegex(ValueError, "must not be empty"):
            evaluate_queries({}, [], 1)

    def test_tie_diagnostics_detect_cutoff_and_deterministic_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            corpus = root / "corpus.jsonl"
            queries = root / "queries.jsonl"
            corpus.write_text('{"id":"z","text":"alpha beta"}\n{"id":"a","text":"alpha beta"}\n', encoding="utf-8")
            queries.write_text('{"id":"q","query":"alpha","answerable":true,"relevant_ids":["a"]}\n', encoding="utf-8")
            result = run("lexical", 1, corpus, queries).to_dict()
            self.assertEqual(result["retrieved"]["q"][0]["document_id"], "a")
            diagnostic = result["diagnostics"]["ties_by_query"]["q"]
            self.assertTrue(diagnostic["known"])
            self.assertTrue(diagnostic["at_cutoff"])
            self.assertEqual(diagnostic["tie_groups"][0]["document_ids"], ["a", "z"])
            self.assertEqual(diagnostic["tie_break"], "document_id ascending")

    def test_historical_metrics_preserved_and_new_fixtures_show_tradeoffs(self):
        legacy = compare(1)
        self.assertEqual(legacy["schema_version"], "2.0")
        original, lexical = legacy["runs"]
        self.assertEqual((original["metrics"]["precision@1"], original["metrics"]["recall@1"], original["metrics"]["mrr"]), (0.25, 0.25, 0.25))
        self.assertEqual((lexical["metrics"]["precision@1"], lexical["metrics"]["recall@1"], lexical["metrics"]["mrr"]), (1.0, 1.0, 1.0))
        practice = compare(1, DATA / "v2/corpus.jsonl", DATA / "v2/queries.jsonl")
        self.assertEqual(practice["runs"][0]["metrics"]["n_unanswerable"], 3)
        self.assertGreater(practice["runs"][1]["metrics"]["recall@1"], practice["runs"][0]["metrics"]["recall@1"])
        transfer = compare(1, DATA / "v2/transfer-corpus.jsonl", DATA / "v2/transfer-queries.jsonl")
        baseline, lexical = transfer["runs"]
        self.assertGreater(baseline["diagnostics"]["per_query"][0]["recall"], lexical["diagnostics"]["per_query"][0]["recall"])
        self.assertGreater(lexical["diagnostics"]["per_query"][3]["recall"], baseline["diagnostics"]["per_query"][3]["recall"])

    def test_explicit_external_strategy_runs_without_core_changes(self):
        root = Path(__file__).resolve().parents[1]
        environment = dict(os.environ)
        environment["PYTHONPATH"] = os.pathsep.join((str(root / "src"), str(root / "examples/extensions")))
        command = [sys.executable, "-m", "agentic_lab.cli", "run", "--fixture", "historical-v1",
                   "--strategy", "first-word-example", "--extension", "first_word_strategy:create",
                   "--strategy-config", '{"lesson":"external"}', "--top-k", "1"]
        result = subprocess.run(command, cwd=root, env=environment, capture_output=True, text=True, check=True)
        artifact = json.loads(result.stdout)
        self.assertEqual(artifact["strategy"]["id"], "first-word-example")
        self.assertEqual(artifact["config"]["strategy_config"]["lesson"], "external")
        self.assertEqual(artifact["strategy"]["capabilities"], ["deterministic", "demonstration-only"])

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

    def test_exported_progress_artifacts_are_private_and_atomic_destination_exists(self):
        from agentic_lab.runner import export

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / ".lab" / "result.json"
            export(run("original-order", 1), target)
            self.assertTrue(target.is_file())
            if os.name != "nt":
                self.assertEqual(target.stat().st_mode & 0o777, 0o600)
                self.assertEqual(target.parent.stat().st_mode & 0o777, 0o700)

    def test_module_challenges_and_language_paths_are_navigable(self):
        root = DATA.parent
        manifest = json.loads((root / "curriculum.json").read_text())
        challenges = json.loads(subprocess.run([sys.executable, "-m", "agentic_lab.cli", "challenges"],
                                      cwd=root, capture_output=True, text=True, check=True).stdout)
        self.assertEqual(len(challenges), 9)
        self.assertEqual({item["module"] for item in challenges},
                         {module["id"] for module in manifest["modules"]})
        reward_lab = next(item for item in challenges if item["id"] == "reward-hacking")
        self.assertEqual(reward_lab["availability"], "runnable_reference_lab")
        self.assertEqual(ChallengeSpec.from_dict(reward_lab).module, "03-harness")
        for module in manifest["modules"]:
            self.assertTrue((root / module["language_paths"]["en"]).is_file())
            self.assertTrue((root / module["path"] / "TUTOR_GUIDE.md").is_file())
        for path in sorted((root / "challenges").glob("*/challenge.json")):
            self.assertEqual(ChallengeSpec.from_dict(json.loads(path.read_text())).module, path.parent.name)
        english = json.loads((root / "curriculum.en.json").read_text(encoding="utf-8"))
        self.assertEqual(english["language"], "en")
        self.assertEqual([item["id"] for item in english["modules"]], [item["id"] for item in manifest["modules"]])
        self.assertEqual(len(json.loads(subprocess.run([sys.executable, "-m", "agentic_lab.cli", "modules", "--language", "en"],
                                       cwd=root, capture_output=True, text=True, check=True).stdout)["modules"]), 8)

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
            book = ProgressBook()
            progress = select_module(book, "01-rag")
            progress.stage = "predict"
            progress.hypotheses = ["increase k raises recall"]
            save(book, path)
            self.assertEqual(load(path).modules["01-rag"].hypotheses, progress.hypotheses)
            progress.completion_status = "completed"
            progress.demonstrated_knowledge = ["retrieval ranks candidates"]
            progress.run_refs = ["run-123"]
            progress.results = ["observed precision and recall"]
            progress.reflections = ["The baseline ignores relevance"]
            with self.assertRaisesRegex(ValueError, "confirmation"):
                save(book, path)
            progress.learner_confirmed = True
            save(book, path)
            self.assertEqual(load(path).modules["01-rag"].completion_status, "completed")
            path.write_text('{"schema_version":"9"}')
            with self.assertRaisesRegex(ValueError, "schema"):
                load(path)

    def test_progress_switch_back_and_current_module_isolated(self):
        book = ProgressBook()
        first = select_module(book, "01-rag")
        first.stage = "reflect"
        first.hypotheses = ["h1"]
        first.completion_status = "completed"
        first.learner_confirmed = True
        second = select_module(book, "02-graphrag")
        self.assertEqual(second.completion_status, "in_progress")
        self.assertFalse(second.learner_confirmed)
        self.assertEqual(second.hypotheses, [])
        self.assertEqual(book.current_module, "02-graphrag")
        self.assertIs(select_module(book, "01-rag"), first)
        self.assertEqual(book.modules["01-rag"].hypotheses, ["h1"])
        self.assertEqual(book.modules["02-graphrag"].hypotheses, [])

    def test_progress_resumes_in_a_fresh_cli_process_and_is_gitignored(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private-progress.json"
            command = [sys.executable, "-m", "agentic_lab.cli", "progress", "--path", str(path),
                       "--module", "03-harness", "--stage", "build", "--exercise", "fake timeout",
                       "--open-question", "Was the side effect committed?"]
            subprocess.run(command, cwd=root, check=True, capture_output=True, text=True)
            resumed = subprocess.run([sys.executable, "-m", "agentic_lab.cli", "progress", "--path", str(path)],
                                     cwd=root, check=True, capture_output=True, text=True)
            record = json.loads(resumed.stdout)
            self.assertEqual(record["current_module"], "03-harness")
            self.assertEqual(record["modules"]["03-harness"]["exercises"], ["fake timeout"])
        ignored = subprocess.run(["git", "check-ignore", "-q", ".lab/progress.json"], cwd=root)
        self.assertEqual(ignored.returncode, 0)

    def test_progress_cli_all_fields_validation_and_deduplication(self):
        from io import StringIO
        from contextlib import redirect_stderr, redirect_stdout

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".lab" / "progress.json"
            args = ["progress", "--path", str(path), "--module", "01-rag", "--profile", "beginner",
                    "--language", "pt-BR", "--assistance-status", "mixed", "--stage", "predict",
                    "--hypothesis", "h", "--exercise", "e", "--open-question", "q", "--open-question", "q",
                    "--attempt", "a", "--result", "r", "--run-ref", "run-1", "--reflection", "f",
                    "--demonstrated-knowledge", "k", "--next-step", "next"]
            with redirect_stdout(StringIO()):
                self.assertEqual(main(args), 0)
            saved = load(path).modules["01-rag"]
            self.assertEqual((saved.learner_profile, saved.language, saved.assistance_status), ("beginner", "pt-BR", "mixed"))
            self.assertEqual((saved.exercises, saved.open_questions), (["e"], ["q"]))
            self.assertEqual((saved.hypotheses, saved.attempts, saved.results, saved.run_refs, saved.reflections),
                             (["h"], ["a"], ["r"], ["run-1"], ["f"]))
            error = StringIO()
            with redirect_stderr(error):
                self.assertEqual(main(["progress", "--path", str(path), "--module", "banana-99"]), 2)
            self.assertIn("unknown module", error.getvalue())

    def test_v1_migration_quarantines_then_requires_explicit_module_confirmation(self):
        from dataclasses import asdict

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".lab" / "progress.json"
            old = asdict(LearningProgress(module="02-graphrag", stage="reflect", hypotheses=["old h"],
                                          demonstrated_knowledge=["old explanation"], attempts=["old attempt"],
                                          results=["old result"], reflections=["old reflection"],
                                          run_refs=["old run"], completion_status="completed", learner_confirmed=True))
            old["schema_version"] = "1.0"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(old), encoding="utf-8")
            book = load(path)
            self.assertIsNone(book.current_module)
            self.assertEqual(book.modules, {})
            self.assertEqual(book.legacy_unassigned[0]["status"], "needs_review")
            migrated = accept_legacy(book, "02-graphrag")
            self.assertEqual(migrated.hypotheses, ["old h"])
            self.assertEqual(migrated.completion_status, "in_progress")
            self.assertFalse(migrated.learner_confirmed)
            save(book, path)
            self.assertTrue(path.with_name("progress.json.v1.bak").exists())
            self.assertEqual(json.loads(path.with_name("progress.json.v1.bak").read_text()), old)
            self.assertEqual(load(path).modules["02-graphrag"].results, ["old result"])

    def test_legacy_acceptance_refuses_existing_module_without_mutation(self):
        from dataclasses import asdict

        existing = LearningProgress(module="02-graphrag", hypotheses=["new hypothesis"],
                                    open_questions=["new question"], exercises=["new exercise"],
                                    results=["new result"])
        legacy = asdict(LearningProgress(module="01-rag", hypotheses=["legacy hypothesis"],
                                         results=["legacy result"]))
        legacy["schema_version"] = "1.0"
        book = ProgressBook(current_module="02-graphrag", modules={"02-graphrag": existing},
                            legacy_unassigned=[{"status": "needs_review", "record": legacy}])
        before = json.dumps({"current": book.current_module, "modules": {k: asdict(v) for k, v in book.modules.items()},
                             "legacy": book.legacy_unassigned}, sort_keys=True)
        with self.assertRaisesRegex(ValueError, "refusing to overwrite"):
            accept_legacy(book, "02-graphrag")
        after = json.dumps({"current": book.current_module, "modules": {k: asdict(v) for k, v in book.modules.items()},
                            "legacy": book.legacy_unassigned}, sort_keys=True)
        self.assertEqual(after, before)

    def test_legacy_acceptance_validates_before_mutation(self):
        legacy = {"schema_version": "1.0", "module": "01-rag", "hypotheses": ["kept"]}
        book = ProgressBook(legacy_unassigned=[{"status": "needs_review", "record": legacy}])
        with self.assertRaisesRegex(ValueError, "unknown module"):
            accept_legacy(book, "not-a-module")
        self.assertEqual(book.legacy_unassigned[0]["record"], legacy)
        self.assertIsNone(book.current_module)

    def test_corrupt_progress_is_preserved_and_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".lab" / "progress.json"
            path.parent.mkdir()
            original = b'{"schema_version":'
            path.write_bytes(original)
            with self.assertRaisesRegex(ValueError, "original file was preserved"):
                load(path)
            self.assertEqual(path.read_bytes(), original)
            with self.assertRaisesRegex(ValueError, "refusing to replace unreadable"):
                save(ProgressBook(), path)
            self.assertEqual(path.read_bytes(), original)

    def test_workspace_resolution_from_nested_and_outside_checkout(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(resolve_progress_path(cwd=root / "modules/01-rag"), root / ".lab/progress.json")
        with tempfile.TemporaryDirectory() as directory:
            outside = resolve_progress_path(cwd=Path(directory))
            self.assertEqual(outside.parts[-2:], ("agentic-engineering-lab", "progress.json"))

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

    def test_historical_fixture_hashes_and_docs_stay_in_sync(self):
        root = DATA.parent
        expected = {
            "rag.jsonl": "7b3736bb447118b7d7e730939428a1b92cdae9a41e76739a8e4310a7921a435e",
            "rag-queries.jsonl": "955b910c4fdace925231a20325bf4cf7ced882c31c42b4d95a6440164f25f867",
        }
        for name, digest in expected.items():
            self.assertEqual(hashlib.sha256((DATA / name).read_bytes()).hexdigest(), digest)
        readme = (root / "README.md").read_text(encoding="utf-8")
        self.assertIn("v0.3.0-alpha", readme)
        self.assertIn("not a complete RAG pipeline", readme)
        demo = (root / "docs/DEMO.md").read_text(encoding="utf-8")
        for metric in ("0.166667", "0.472222", "0.722222"):
            self.assertIn(metric, demo)
        actual = subprocess.run([sys.executable, "-m", "agentic_lab.cli", "compare", "--fixture", "practice-v2",
                                 "--top-k", "3", "--format", "human"], cwd=root, capture_output=True,
                                text=True, check=True).stdout
        for strategy in ("original-order", "lexical"):
            documented_line = next(line.split() for line in demo.splitlines() if line.startswith(strategy + " "))
            actual_line = next(line.split() for line in actual.splitlines() if line.startswith(strategy + " "))
            self.assertEqual(documented_line[1:6], actual_line[1:6])
        transfer_docs = (root / "docs/metrics-and-fixtures.md").read_text(encoding="utf-8")
        for name in ("transfer-corpus.jsonl", "transfer-queries.jsonl"):
            digest = hashlib.sha256((DATA / "v2" / name).read_bytes()).hexdigest()
            self.assertIn(digest, transfer_docs)


if __name__ == "__main__":
    unittest.main()
