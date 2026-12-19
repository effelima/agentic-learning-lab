"""Contract checks for the small, public synthetic learning environments."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LearningFixtureTests(unittest.TestCase):
    def read(self, relative):
        return json.loads((ROOT / relative).read_text(encoding="utf-8"))

    def test_graphrag_two_hop_has_typed_provenance_and_obsolete_edge(self):
        fixture = self.read("challenges/02-graphrag/graph.json")
        docs = {row["id"] for row in fixture["documents"]}
        edge = {row["id"]: row for row in fixture["edges"]}
        path = fixture["queries"][0]["expected_path"]
        self.assertEqual(len(path), 2)
        self.assertTrue(all(edge[item]["source_doc"] in docs for item in path))
        self.assertTrue(any(row.get("valid_until") for row in fixture["edges"]))

    def test_harness_cases_cover_retry_timeout_idempotence_and_budget(self):
        fixture = self.read("challenges/03-harness/tool-scenarios.json")
        cases = {row["id"]: row for row in fixture["scenarios"]}
        self.assertTrue({"success", "transient", "timeout_uncertain", "duplicate", "budget"} <= cases.keys())
        self.assertIn("no_unsafe_retry", cases["timeout_uncertain"]["expected"])
        self.assertEqual(fixture["budget"], 3)

    def test_loop_fixture_has_valid_bounded_transitions_and_checkpoint(self):
        fixture = self.read("challenges/04-loop-and-graph/sources-events.json")
        states = set(fixture["states"])
        self.assertTrue(all(item["from"] in states and item["to"] in states for item in fixture["events"]))
        self.assertGreater(fixture["max_steps"], 0)
        self.assertIn("insufficient_evidence", fixture["terminal_outcomes"])
        self.assertIn(fixture["checkpoint"]["state"], states)

    def test_eval_fixture_contains_answerability_and_tie_cases(self):
        cases = self.read("challenges/05-evaluations/cases.json")["cases"]
        self.assertTrue({"answerable", "unanswerable", "ambiguous", "contradiction", "tie"} <= {item["class"] for item in cases})
        self.assertTrue(any(item["expected"] is None and item["actual"] is None for item in cases))

    def test_experience_fixture_keeps_test_tasks_out_of_memory(self):
        fixture = self.read("challenges/06-agent-learning/tasks.json")
        train_task_ids = {item["task"] for item in fixture["memory_train"]}
        self.assertTrue(train_task_ids.isdisjoint(item["task"] for item in fixture["test_held_out"]))
        self.assertTrue(fixture["leakage_check"])

    def test_fine_tuning_fixture_marks_intentional_cross_split_leakage(self):
        rows = [json.loads(line) for line in (ROOT / "challenges/07-fine-tuning/intents.jsonl").read_text().splitlines()]
        by_split = {split: [row for row in rows if row["split"] == split] for split in ("train", "validation", "test")}
        train_text = {row["text"] for row in by_split["train"]}
        leak = [row for row in by_split["test"] if row["text"] in train_text]
        self.assertEqual(len(leak), 1)
        self.assertEqual(leak[0]["leakage_group"], "tr-1")

    def test_system_design_fixture_supports_adr_and_threat_review(self):
        brief = self.read("challenges/08-system-design/brief.json")
        self.assertTrue(brief["requirements"])
        self.assertTrue(brief["failure_scenarios"])
        for name in ("ADR-TEMPLATE.md", "THREAT-MODEL.md", "RUBRIC.md"):
            self.assertTrue((ROOT / "challenges/08-system-design" / name).is_file())

    def test_curriculum_languages_have_distinct_complete_module_content(self):
        pt = self.read("curriculum.json")
        en = self.read("curriculum.en.json")
        self.assertEqual([m["id"] for m in pt["modules"]], [m["id"] for m in en["modules"]])
        self.assertIn("TUTOR.pt-BR.md", (ROOT / "README.pt-BR.md").read_text(encoding="utf-8"))
        self.assertIn("TUTOR.md", (ROOT / "README.md").read_text(encoding="utf-8"))
        portuguese_terms = {
            "01-rag": "recuperação", "02-graphrag": "proveniência", "03-harness": "orçamento",
            "04-loop-and-graph": "evidência", "05-evaluations": "avaliação",
            "06-agent-learning": "memória", "07-fine-tuning": "treino", "08-system-design": "confiabilidade",
        }
        for module in pt["modules"]:
            module_id = module["id"]
            self.assertEqual(module["language_paths"]["pt-BR"], f"modules/{module_id}")
            self.assertEqual(module["language_paths"]["en"], f"modules/en/{module_id}.md")
            theory = (ROOT / module["language_paths"]["pt-BR"] / "THEORY.md").read_text(encoding="utf-8")
            self.assertIn(portuguese_terms[module_id], theory.lower(), f"{module_id}/THEORY.md is not Portuguese")
            for name in ("THEORY.md", "QUESTIONS.md"):
                content = (ROOT / module["language_paths"]["pt-BR"] / name).read_text(encoding="utf-8")
                self.assertIn("Equívocos", content, f"{module_id}/{name} lacks Portuguese misconception review")
                self.assertNotIn("Worked example", content)
            exercises = (ROOT / module["language_paths"]["pt-BR"] / "EXERCISES.md").read_text(encoding="utf-8")
            self.assertIn("Dicas progressivas", exercises)
            self.assertIn("Primary sources:", (ROOT / module["language_paths"]["en"]).read_text(encoding="utf-8"))
            english = (ROOT / module["language_paths"]["en"]).read_text(encoding="utf-8")
            for marker in ("Mechanisms", "Worked example", "Trade-offs and limits", "Common misconceptions",
                           "Review questions", "Assessment criteria", "Primary references"):
                self.assertIn(marker, english)
            self.assertIn("Progressive hints", english)

    def test_documented_extension_command_matches_factory_and_strategy(self):
        for relative in ("README.md", "README.pt-BR.md", "CONTRIBUTING.md", "examples/extensions/README.md"):
            content = (ROOT / relative).read_text(encoding="utf-8")
            self.assertIn("first-word-example=first_word_strategy:create", content, relative)
        self.assertIn("`create(documents, config)`", (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8"))
        environment = os.environ.copy()
        environment["PYTHONPATH"] = os.pathsep.join((str(ROOT / "src"), str(ROOT / "examples/extensions")))
        result = subprocess.run([sys.executable, "-m", "agentic_lab.cli", "compare", "--fixture", "historical-v1",
                                 "--strategies", "original-order", "lexical", "first-word-example",
                                 "--extension", "first-word-example=first_word_strategy:create",
                                 "--strategy-config", 'first-word-example={"lesson":"exact-match baseline"}',
                                 "--top-k", "2", "--format", "human"], cwd=ROOT, env=environment,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("first-word-example", result.stdout)


if __name__ == "__main__":
    unittest.main()
