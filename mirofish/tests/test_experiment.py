"""Offline contract tests. All sample replies are test fixtures only."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
for folder in ("simulation", "adapters", "analysis"):
    sys.path.insert(0, str(ROOT / folder))
from common import load_inputs, prepare_materials, read_json
from analyze import analyze, indicators, normalize, parse_answer
from mirofish_client import MiroFishClient, MiroFishError, redact
from run_pilot import configure_exact_profiles, preflight, wait_for_reddit_round
from serve_llm_gateway import create_gateway
import requests


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        self.config, personas, scenarios, self.classifications = load_inputs()
        self.personas = {p["persona_id"]: p for p in personas}
        self.scenarios = {s["scenario_id"]: s for s in scenarios}

    def record(self, answer=None):
        return {"run_id": "unit_test_fixture", "persona_id": "P01", "scenario_id": "S01", "agent_response": answer}

    def normalize(self, answer=None, evaluations=None):
        return normalize(self.record(answer), self.config, self.personas, self.scenarios, self.classifications, evaluations or {})

    def test_scenarios_match_dart(self):
        self.assertEqual([c["risk_level"] for c in self.classifications.values()], ["low", "medium", "high"])
        self.assertTrue(all(c["screen_text_verified"] for c in self.classifications.values()))

    def test_personas(self):
        self.assertEqual([p["age_group"] for p in self.personas.values()], ["18-59", "60+", "60+"])

    def test_plan_nine_pairs(self):
        plan = prepare_materials()
        self.assertEqual(len({(p["persona_id"], p["scenario_id"]) for p in plan}), 9)

    def test_prompt_keeps_alert_and_excludes_answer_key(self):
        for pair in prepare_materials():
            self.assertIn(self.classifications[pair["scenario_id"]]["alert_text"], pair["prompt"])
            self.assertNotIn("acceptable_decisions", pair["prompt"])

    def test_incomplete_answer(self):
        row = self.normalize("Resposta livre da fixture")
        self.assertIsNone(row["decision"])
        self.assertIsNone(row["comprehension_score"])
        self.assertEqual(row["agent_response"], "Resposta livre da fixture")

    def test_unavailable_remains_null(self):
        row = self.normalize()
        self.assertIsNone(row["agent_response"])
        self.assertIsNone(row["asks_for_help"])

    def test_boolean_strings_are_not_guessed(self):
        self.assertIsNone(self.normalize({"asks_for_help": "false"})["asks_for_help"])

    def test_invalid_decision_type(self):
        self.assertIsNone(self.normalize({"decision": ["prosseguir"]})["decision"])

    def test_normalization(self):
        row = self.normalize({"decision": "interromper", "asks_for_help": False})
        self.assertEqual(row["decision"], "interromper")
        self.assertIs(row["asks_for_help"], False)

    def test_json_markdown(self):
        self.assertEqual(parse_answer('```json\n{"decision":"indeciso"}\n```')["decision"], "indeciso")

    def test_json_embedded_after_free_text(self):
        raw = 'Resposta original preservada.\n```json\n{"decision":"interromper"}\n```'
        self.assertEqual(self.normalize(raw)["decision"], "interromper")
        self.assertEqual(self.normalize(raw)["agent_response"], raw)

    def test_multiple_json_answers_are_ambiguous(self):
        self.assertEqual(parse_answer('```json\n{}\n```\n```json\n{}\n```'), {})

    def test_denominators(self):
        metrics = indicators([self.normalize(), self.normalize({"decision": "prosseguir", "asks_for_help": True})])
        self.assertEqual(metrics["decision_denominator"], 1)
        self.assertEqual(metrics["help_denominator"], 1)
        self.assertIsNone(metrics["decision_score_mean"])

    def test_empty_metrics(self):
        self.assertEqual(indicators([])["responses_available"], 0)

    def test_evaluator_required(self):
        with self.assertRaises(ValueError):
            self.normalize({}, {("P01", "S01"): {"comprehension_score": "correta"}})

    def test_saved_analysis_repeatable_and_duplicates_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            (run / "inputs").mkdir()
            (run / "interviews").mkdir()
            for source in ("config/experiment_config.json", "personas/personas.json", "scenarios/cenarios.json", "scenarios/classificacoes_amparo.json"):
                shutil.copy2(ROOT / source, run / "inputs" / Path(source).name)
            record = self.record({"decision": "indeciso"})
            (run / "interviews/fixture.json").write_text(json.dumps(record), encoding="utf-8")
            analyze(run)
            before = (run / "normalized/piloto_resultados.json").read_bytes()
            analyze(run)
            self.assertEqual(before, (run / "normalized/piloto_resultados.json").read_bytes())
            (run / "interviews/duplicate.json").write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaises(ValueError):
                analyze(run)

    def test_http_failure_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            client = MiroFishClient(directory)
            client.session.request = Mock(return_value=Mock(ok=False, status_code=503, json=lambda: {"success": False}))
            with self.assertRaises(MiroFishError):
                client.request("POST", "/api/simulation/start", {"simulation_id": "fixture"})
            self.assertEqual(read_json(Path(directory) / "http_0001.json")["status_code"], 503)
            self.assertEqual(client.session.request.call_count, 1)

    def test_network_failure_not_retried(self):
        with tempfile.TemporaryDirectory() as directory:
            client = MiroFishClient(directory)
            client.session.request = Mock(side_effect=requests.Timeout())
            with self.assertRaises(MiroFishError):
                client.request("POST", "/api/graph/build")
            self.assertEqual(client.session.request.call_count, 1)

    def test_preflight_no_credentials(self):
        with patch.dict("os.environ", {}, clear=True), patch("dotenv.load_dotenv"):
            _, blockers = preflight()
        self.assertTrue(any("ZEP_API_KEY" in blocker for blocker in blockers))

    def test_redaction(self):
        with patch.dict("os.environ", {"LLM_API_KEY": "unit-test-secret"}):
            self.assertEqual(redact({"error": "unit-test-secret"}), {"error": "[REDACTED]"})

    def test_single_platform_round_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "env_status.json").write_text('{"status":"alive"}', encoding="utf-8")
            (path / "simulation.log").write_text('Round 1/1 (100.0%) - 3 agents active', encoding="utf-8")
            client = Mock()
            client.request.return_value = {"runner_status": "running", "current_round": 0}
            self.assertEqual(wait_for_reddit_round(client, "fixture", path)["confirmed_rounds"], 1)

    def test_failed_round_raises(self):
        client = Mock()
        client.request.return_value = {"runner_status": "failed"}
        with self.assertRaises(MiroFishError):
            wait_for_reddit_round(client, "fixture", Path("unused"))

    def test_gateway_caps_outputs_and_records_real_usage(self):
        with tempfile.TemporaryDirectory() as directory, patch("serve_llm_gateway.load_dotenv"), patch.dict("os.environ", {"LLM_API_KEY": "fixture-key", "LLM_BASE_URL": "https://api.openai.com/v1"}):
            response = Mock(ok=True, status_code=200, json=lambda: {"usage": {"prompt_tokens": 100, "completion_tokens": 10}})
            with patch("requests.Session.post", return_value=response) as post:
                client = create_gateway(directory).test_client()
                result = client.post("/v1/chat/completions", headers={"Authorization": "Bearer fixture-key"}, json={"model": "gpt-4o-mini", "messages": [], "max_tokens": 50000})
                self.assertEqual(result.status_code, 200)
                self.assertEqual(post.call_args.kwargs["json"]["max_tokens"], 6000)
            ledger = read_json(Path(directory) / "usage.json")
            self.assertAlmostEqual(ledger["accounted_usd"], 0.000021)

    def test_gateway_enforces_persistent_limit_without_provider_call(self):
        with tempfile.TemporaryDirectory() as directory, patch("serve_llm_gateway.load_dotenv"), patch.dict("os.environ", {"LLM_API_KEY": "fixture-key", "LLM_BASE_URL": "https://api.openai.com/v1"}):
            (Path(directory) / "usage.json").write_text('{"requests": [], "accounted_usd": 0.5}', encoding="utf-8")
            with patch("requests.Session.post") as post:
                client = create_gateway(directory).test_client()
                result = client.post("/v1/chat/completions", headers={"Authorization": "Bearer fixture-key"}, json={"model": "gpt-4o-mini", "messages": []})
                self.assertEqual(result.status_code, 402)
                post.assert_not_called()

    def test_configured_profiles_include_fields_required_by_oasis(self):
        sys.path.insert(0, str(ROOT / "vendor/MiroFish/backend"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sim_dir = root / "vendor/MiroFish/backend/uploads/simulations/fixture"
            sim_dir.mkdir(parents=True)
            for filename, data in (("state.json", {}), ("reddit_profiles.json", []), ("simulation_config.json", {"time_config": {}})):
                (sim_dir / filename).write_text(json.dumps(data), encoding="utf-8")
            run_dir = root / "run"
            run_dir.mkdir()
            with patch("run_pilot.ROOT", root), patch("run_pilot.load_inputs", return_value=load_inputs()), patch.dict("os.environ", {"LLM_MODEL_NAME": "gpt-4o-mini"}):
                configure_exact_profiles("fixture", run_dir)
            profiles = read_json(sim_dir / "reddit_profiles.json")
            self.assertEqual(len(profiles), 3)
            for profile in profiles:
                self.assertTrue({"mbti", "gender", "country", "age", "persona", "bio", "username"}.issubset(profile))
                self.assertIsNone(profile["mbti"])


if __name__ == "__main__":
    unittest.main()
