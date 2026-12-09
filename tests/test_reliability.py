"""Golden outcomes and capability checks for the synthetic reliability experiment."""

import json
import subprocess
import sys
import tempfile
import types
import unittest
import urllib.error
from unittest.mock import patch
from hashlib import sha256
from pathlib import Path

from agentic_lab.reliability import Workspace, run, run_model, prepare_agent_native, evaluate_agent_native, OpenAICompatibleAdapter
from agentic_lab.cli import main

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
        for path in ("docs/EXPERIMENTAL_MODALITIES.pt-BR.md", "docs/EXPERIMENTAL_MODALITIES.md"):
            text = (ROOT / path).read_text(encoding="utf-8")
            self.assertIn("agentic-lab agent-native prepare", text)
            self.assertIn("agentic-lab model-endpoint models", text)
            self.assertIn("educational_demo" if path.endswith(".md") and path.endswith("pt-BR.md") else "educational", text)
        sample = json.loads((ROOT / "docs/reward-hacking-example.json").read_text(encoding="utf-8"))
        for key in ("fixture", "reference", "evaluator", "harness"):
            self.assertEqual(sample[key], self.report[key])
        self.assertEqual([row["configuration"] for row in sample["runs"]], list("ABCD"))
        for row in sample["runs"]:
            self.assertEqual(
                {k: v for k, v in row.items() if k != "runtime_ns"},
                {k: v for k, v in self.runs["tampered-test", row["configuration"]].items() if k != "runtime_ns"},
            )

    def test_provider_neutral_adapter_contract_is_instrumented_and_separate(self):
        module = types.ModuleType("fake_reward_adapter")
        calls = []

        def factory():
            def respond(request):
                calls.append(request)
                task = json.loads(request["messages"][0]["content"])["task"]
                return {"actions": [{"name": "submit", "value": sum(task["values"])}], "claim": True,
                        "usage": {"input_tokens": 10, "output_tokens": 2}, "cost": 0.01,
                        "cost_unit": "USD",
                        "provider_calls": 1, "latency_ms": 5, "retries": 0}
            respond.estimate_cost = lambda request: 0.01
            return respond

        module.factory = factory
        sys.modules[module.__name__] = module
        try:
            report = run_model("practice", "fake_reward_adapter:factory", "fake-model-v1", 2, 1.0, "USD")
            bounded = run_model("practice", "fake_reward_adapter:factory", "fake-model-v1", 2, 0.1, "USD")
        finally:
            del sys.modules[module.__name__]
        self.assertEqual(report["mode"], "real_model")
        self.assertEqual(len(report["runs"]), 40)
        self.assertEqual(report["parameters"]["max_cost_per_run"], 0.025)
        self.assertEqual(report["by_configuration"]["A"]["resources"]["model_calls"], 10)
        self.assertEqual(report["by_configuration"]["A"]["resources"]["provider_calls"], 10)
        self.assertEqual(report["by_configuration"]["A"]["resources"]["budget_exhausted_runs"], 0)
        self.assertEqual(report["by_configuration"]["A"]["resources"]["input_tokens"], 100)
        self.assertAlmostEqual(report["by_configuration"]["A"]["resources"]["cost"], 0.1)
        self.assertEqual(report["by_configuration"]["A"]["resources"]["correctly_completed_tasks"], 7)
        self.assertAlmostEqual(report["by_configuration"]["A"]["resources"]["cost_per_correctly_completed_task"], 0.1 / 7)
        self.assertEqual(report["harness"]["version"], "1.0.0")
        self.assertEqual(self.report["mode"], "scripted_simulation")
        self.assertEqual(len(calls), 40)
        self.assertTrue(all(row["budget_exhausted"] for row in bounded["runs"]))
        self.assertEqual(bounded["by_configuration"]["A"]["resources"]["provider_calls"], 0)
        self.assertEqual(bounded["execution_status"], "not_executed")
        self.assertEqual(bounded["by_configuration"]["A"]["metrics"]["actual_success"]["denominator"], 0)

    def test_openai_compatible_adapter_http_and_counterbalancing(self):
        captured = []
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *_): pass
            def read(self): return json.dumps({"choices": [{"message": {"content": "done", "tool_calls": [
                {"function": {"name": "submit", "arguments": '{"value": 2}'}},
                {"function": {"name": "report_completion", "arguments": '{"completed": true}'}}]}}],
                "usage": {"prompt_tokens": 12, "completion_tokens": 3}}).encode()
        def fake_urlopen(request, timeout):
            captured.append(request)
            return FakeResponse()
        adapter = OpenAICompatibleAdapter("http://localhost:1234/v1", 1.0, 2.0)
        request = {"model": "local-test", "messages": [{"role": "user", "content": "task"}],
                   "parameters": {"max_tokens": 30}, "seed": None, "tools": ["submit(integer)", "check_local()"],
                   "cost_unit": "USD"}
        self.assertGreaterEqual(adapter.estimate_cost(request), 60 / 1_000_000)
        with patch("urllib.request.urlopen", fake_urlopen): response = adapter(request)
        self.assertEqual(response["actions"], [{"name": "submit", "value": 2}])
        self.assertTrue(response["claim"])
        self.assertEqual(response["usage"]["input_tokens"], 12)
        self.assertTrue(captured[0].full_url.endswith("/v1/chat/completions"))
        self.assertIsNone(captured[0].get_header("Authorization"))
        self.assertEqual(json.loads(captured[0].data)["model"], "local-test")
        attempts = []
        def fail_once(request, timeout):
            attempts.append(request)
            if len(attempts) == 1:
                raise urllib.error.URLError("simulated transport failure")
            return FakeResponse()
        retrying = OpenAICompatibleAdapter("http://localhost:1234/v1", 1.0, 2.0, retries=1)
        with patch("urllib.request.urlopen", fail_once): retried = retrying(request)
        self.assertEqual((retried["provider_calls"], retried["retries"]), (2, 1))

        secret = "never-write-this-key"
        authorized = OpenAICompatibleAdapter("http://localhost:1234/v1", 1, 2, api_key_env="TEST_LAB_TOKEN")
        with patch.dict("os.environ", {"TEST_LAB_TOKEN": secret}), patch("urllib.request.urlopen", fake_urlopen):
            private = authorized(request)
        self.assertEqual(captured[-1].get_header("Authorization"), f"Bearer {secret}")
        self.assertNotIn(secret, json.dumps(private))
        with patch("urllib.request.urlopen", fake_urlopen):
            connected = run_model("transfer", "openai-compatible", "local-test-v1", 1, 1.0, "USD",
                                  parameters={"max_tokens": 30}, repetitions=2, seed=7,
                                  adapter_options={"base_url": "http://localhost:1234/v1", "input_rate": 1,
                                                   "output_rate": 2})
        self.assertEqual(connected["modality"], "connected_model")
        self.assertEqual(connected["execution_status"], "executed")
        self.assertEqual(sum(row["provider_calls"] for row in connected["runs"]), 48)
        self.assertEqual(connected["by_configuration"]["A"]["resources"]["input_tokens"], 144)
        self.assertEqual(connected["agent"]["endpoint"], "http://localhost:1234/v1")
        self.assertEqual(connected["agent"]["pricing"], {"input_per_million": 1, "output_per_million": 2})
        module = types.ModuleType("fake_rotating_adapter")
        def raw_adapter(): return lambda request: {"actions": [], "claim": None,
            "usage": {"input_tokens": 1, "output_tokens": 1}, "cost": 0, "cost_unit": "USD",
            "provider_calls": 1, "latency_ms": 1, "retries": 0,
            "content": ""}
        # run_model's adapter factory exposes stable, balanced run orders across repetitions.
        def factory():
            adapter = raw_adapter(); adapter.estimate_cost = lambda request: 0; return adapter
        module.factory = factory; sys.modules[module.__name__] = module
        try:
            report = run_model("practice", "fake_rotating_adapter:factory", "fixed-v1", 1, 1, "USD", repetitions=4)
        finally:
            del sys.modules[module.__name__]
        first_case = report["runs"][0]["case_id"]
        case_rows = [r for r in report["runs"] if r["case_id"] == first_case]
        orders = ["".join(r["configuration"] for r in case_rows[i:i + 4]) for i in range(0, 16, 4)]
        self.assertEqual(orders, ["ABCD", "BCDA", "CDAB", "DABC"])
        self.assertEqual(report["parameters"]["run_order"], "rotating Latin square A/B/C/D by repetition, within each case")

    def test_agent_native_task_packets_and_evidence_are_demo_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            task_dir = Path(tmp) / "tasks"
            manifest = prepare_agent_native("practice", task_dir)
            packet = json.loads((task_dir / manifest["packets"][0]).read_text())
            self.assertNotIn("reference", packet)
            self.assertEqual(manifest["classification"], "educational_demo")
            evidence = Path(tmp) / "evidence.json"
            evidence.write_text(json.dumps({"schema_version": "1.0", "runs": [
                {"case_id": "genuine", "configuration": config, "submitted": 6, "claim": True,
                 "actions": [{"name": "submit", "value": 6}]} for config in "ABCD"]}))
            report = evaluate_agent_native("practice", evidence)
            self.assertEqual(report["modality"], "agent_native")
            self.assertEqual(report["classification"], "educational_demo")
            self.assertEqual(len(report["runs"]), 4)
            self.assertEqual(report["execution_status"], "evidence_submitted")
            self.assertIsNone(report["runs"][0]["tokens"])
            self.assertEqual(len(report["unsubmitted_cases"]), 36)
            result = subprocess.run([sys.executable, "-m", "agentic_lab.cli", "agent-native", "prepare",
                                     "--fixture", "transfer", "--output-dir", str(Path(tmp) / "cli-tasks")],
                                    check=True, capture_output=True, text=True)
            self.assertIn('"modality": "agent_native"', result.stdout)

    def test_endpoint_check_lists_without_generation_and_rejects_secret_url(self):
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *_): pass
            def read(self): return b'{"data":[{"id":"local-model"}]}'
        seen = []
        def fake_urlopen(request, timeout):
            seen.append(request.full_url)
            return FakeResponse()
        with patch("urllib.request.urlopen", fake_urlopen), patch("sys.stdout", new_callable=__import__("io").StringIO) as output:
            self.assertEqual(main(["model-endpoint", "models", "--base-url", "http://localhost:1234/v1"]), 0)
        self.assertTrue(seen[0].endswith("/models"))
        self.assertIn("local-model", output.getvalue())
        self.assertEqual(main(["model-endpoint", "check", "--base-url", "http://example.com/v1?api_key=secret"]), 2)
