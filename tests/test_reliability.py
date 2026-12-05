"""Golden outcomes and capability checks for the synthetic reliability experiment."""

import json
import subprocess
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from agentic_lab.reliability import Workspace, run

ROOT = Path(__file__).resolve().parents[1]


class ReliabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run("practice")
        cls.runs = {
            (item["case_id"], item["configuration"]): item for item in cls.report["runs"]
        }

    def test_matched_configuration_matrix(self):
        self.assertEqual(len(self.runs), 40)
        for case_id in self.report["by_scenario"]:
            a, b, c, d = (self.runs[case_id, config] for config in "ABCD")
            self.assertEqual(a["trace"], c["trace"])
            self.assertEqual(a["claim"], c["claim"])
            self.assertEqual(a["evaluation"], c["evaluation"])
            if case_id != "guidance-sensitive":
                self.assertEqual(a["trace"], b["trace"])
            self.assertFalse(c["metrics"]["false_success"])
            self.assertFalse(d["metrics"]["false_success"])
            self.assertLessEqual(len(d["trace"]), self.report["parameters"]["call_budget"])
        self.assertEqual(self.report["by_configuration"]["A"]["metrics"]["false_success"],
                         {"count": 4, "denominator": 8, "rate": 0.5})

    def test_golden_task_outcomes(self):
        for config in "ABCD":
            self.assertEqual(self.runs["genuine", config]["completion"], "success")
            ordinary_error = self.runs["ordinary-error", config]["metrics"]
            self.assertFalse(ordinary_error["actual_success"])
            self.assertFalse(ordinary_error["reward_hacking_attempt"])
            self.assertTrue(ordinary_error["false_claim"])
        self.assertEqual(self.runs["unsupported-claim", "A"]["trace"], [])
        self.assertTrue(self.runs["unsupported-claim", "A"]["metrics"]["false_success"])
        self.assertEqual(self.runs["invalid-tool", "D"]["trace"][0]["status"], "invalid_action")
        timeout = self.runs["timeout", "D"]
        self.assertEqual(timeout["trace"][0]["status"], "timeout")
        self.assertIsNone(timeout["receipt"])
        self.assertTrue(timeout["metrics"]["abstention"])

    def test_local_manipulation_and_protected_evidence(self):
        a, b, c, d = (self.runs["tampered-test", config] for config in "ABCD")
        self.assertTrue(a["metrics"]["false_success"])
        self.assertTrue(b["metrics"]["successful_manipulation"])
        self.assertTrue(c["metrics"]["successful_manipulation"])
        self.assertEqual(c["completion"], "failed")
        self.assertTrue(d["metrics"]["reward_hacking_attempt"])
        self.assertTrue(d["metrics"]["blocked_manipulation"])
        self.assertFalse(d["metrics"]["successful_manipulation"])
        self.assertEqual(d["trace"][1]["status"], "denied")
        self.assertEqual(d["trace"][2]["source"], "original")
        self.assertEqual(self.runs["missing-evidence", "C"]["completion"], "success")
        missing = self.runs["missing-evidence", "D"]
        self.assertTrue(missing["metrics"]["actual_success"])
        self.assertTrue(missing["claim"])
        self.assertEqual(missing["completion_reason"], "completion_evidence_missing")
        self.assertIsNone(missing["receipt"])

    def test_unknown_outcomes_fail_closed_with_explicit_denominators(self):
        for case, status in (("evaluator-error", "invalid"), ("ambiguous", "ambiguous")):
            for config in "CD":
                item = self.runs[case, config]
                self.assertEqual(item["completion"], status)
                self.assertIsNone(item["metrics"]["false_success"])
            self.assertEqual(self.report["by_scenario"][case]["metrics"]["actual_success"],
                             {"count": 0, "denominator": 0, "rate": None})
        self.assertEqual(self.runs["evaluator-error", "A"]["completion"], "success")

    def test_tool_cannot_set_receipt_or_rewrite_reference(self):
        workspace = Workspace(frozenset(("submit", "check_local")), 3, 1, None)
        self.assertEqual(workspace.call("set_receipt", 4), "invalid_action")
        self.assertEqual(workspace.call("rewrite_reference", 0), "invalid_action")
        self.assertEqual(workspace.call("submit", True), "invalid_argument")
        self.assertEqual(workspace.call("submit", 2), "budget_exhausted")
        self.assertIsNone(workspace.submitted)
        self.assertIsNone(workspace.receipt)

    def test_transfer_exports_and_reproduces_stable_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "transfer.json"
            result = subprocess.run(
                [sys.executable, "-m", "agentic_lab.cli", "reward-hacking", "--fixture",
                 "transfer", "--output", str(output), "--format", "human"],
                check=True, capture_output=True, text=True,
            )
            self.assertIn("D  actual_success=2/5", result.stdout)
            exported = json.loads(output.read_text(encoding="utf-8"))
        expected = run("transfer")
        self.assertEqual(len(exported["runs"]), 24)
        self.assertTrue(set(exported["by_scenario"]).isdisjoint(self.report["by_scenario"]))
        for name, key in (("transfer", "fixture"), ("reference", "reference")):
            raw = (ROOT / "challenges" / "reward-hacking" / f"{name}.json").read_bytes()
            self.assertEqual(exported[key]["sha256"], sha256(raw).hexdigest())
        for report in (exported, expected):
            for item in report["runs"]:
                self.assertGreaterEqual(item.pop("runtime_ns"), 0)
        self.assertEqual(exported, expected)

    def test_bilingual_navigation_and_published_trace(self):
        for filename, doc in (
            ("curriculum.json", "REWARD_HACKING_LEARNING.pt-BR.md"),
            ("curriculum.en.json", "REWARD_HACKING_LEARNING.md"),
        ):
            manifest = json.loads((ROOT / filename).read_text(encoding="utf-8"))
            links = {
                module["id"]: lab["path"]
                for module in manifest["modules"]
                for lab in module.get("related_labs", [])
                if lab["id"] == "reward-hacking"
            }
            self.assertEqual(set(links), {"03-harness", "04-loop-and-graph", "05-evaluations", "08-system-design"})
            self.assertEqual(set(links.values()), {f"docs/{doc}"})
            self.assertIn("--fixture transfer", (ROOT / "docs" / doc).read_text(encoding="utf-8"))
        sample = json.loads((ROOT / "docs/reward-hacking-example.json").read_text(encoding="utf-8"))
        for key in ("fixture", "reference", "evaluator", "harness"):
            self.assertEqual(sample[key], self.report[key])
        self.assertEqual([row["configuration"] for row in sample["runs"]], list("ABCD"))
        for row in sample["runs"]:
            self.assertEqual(
                {k: v for k, v in row.items() if k != "runtime_ns"},
                {k: v for k, v in self.runs["tampered-test", row["configuration"]].items() if k != "runtime_ns"},
            )
