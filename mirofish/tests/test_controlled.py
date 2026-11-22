"""Offline tests for condition isolation, pairing, rubric and reprocessing."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
for folder in ("simulation", "analysis"):
    sys.path.insert(0, str(ROOT / folder))
from common import read_json
from controlled_protocol import CONFIG, PROTOCOL, build_controlled_prompt, make_plan
from evaluate_controlled import comprehension_category, evaluate_items, validate_evaluation
from analyze_controlled import compare_conditions, normalize_record, stability, calculate_metrics, human_review_rows
from run_controlled import validate_preservation


class ControlledTests(unittest.TestCase):
    def setUp(self):
        self.config = read_json(CONFIG)
        self.personas = read_json(PROTOCOL / "personas.json")
        self.scenarios = read_json(PROTOCOL / "cenarios.json")
        self.classifications = {row["scenario_id"]: row for row in read_json(PROTOCOL / "classificacoes_amparo.json")}
        self.rubric = read_json(ROOT / "config/segunda_etapa_rubrica.json")
        self.plan = make_plan(self.config, self.personas, self.scenarios, self.classifications)

    def record(self, condition="sem_alerta", repeat=1, decision="interromper"):
        return {"run_id": "fixture", "observation_id": f"fixture_{condition}_{repeat}", "repetition_id": repeat,
                "persona_id": "P01", "scenario_id": "S01", "condition": condition,
                "agent_response": json.dumps({"decision": decision, "asks_for_help": False,
                                                "decision_justification": "Justificativa de fixture."})}

    def row(self, condition="sem_alerta", repeat=1, decision="interromper"):
        return normalize_record(self.record(condition, repeat, decision), self.classifications)

    def test_54_unique_observations_and_18_first_stage(self):
        self.assertEqual(len(self.plan), 54)
        self.assertEqual(len({row["observation_id"] for row in self.plan}), 54)
        self.assertEqual(sum(row["repetition_id"] == 1 for row in self.plan), 18)

    def test_plan_reproducible(self):
        self.assertEqual(self.plan, make_plan(self.config, self.personas, self.scenarios, self.classifications))

    def test_identical_seed_within_pair_and_varied_repetitions(self):
        for persona in self.personas:
            group = [row for row in self.plan if row["persona_id"] == persona["persona_id"] and row["scenario_id"] == "S01"]
            for repeat in range(1, 4):
                self.assertEqual(len({row["seed"] for row in group if row["repetition_id"] == repeat}), 1)
            self.assertEqual(len({row["seed"] for row in group}), 3)

    def test_controls_exclude_every_amparo_alert(self):
        for row in self.plan:
            if row["condition"] == "sem_alerta":
                self.assertNotIn("AMPARO", row["prompt"])
                for classification in self.classifications.values():
                    self.assertNotIn(classification["title"], row["prompt"])
                    self.assertNotIn(classification["risk_label"], row["prompt"])

    def test_same_context_and_literal_alert(self):
        for scenario in self.scenarios:
            for condition in ("sem_alerta", "com_alerta"):
                prompt = build_controlled_prompt(scenario, self.classifications[scenario["scenario_id"]], condition)
                self.assertIn(scenario["context"], prompt)
                self.assertIn(scenario["url_test"], prompt)
                if condition == "com_alerta":
                    self.assertIn(self.classifications[scenario["scenario_id"]]["alert_text"], prompt)

    def test_invalid_condition(self):
        with self.assertRaises(ValueError):
            build_controlled_prompt(self.scenarios[0], self.classifications["S01"], "invalid")

    def test_normalization_does_not_expose_alert_in_control(self):
        self.assertIsNone(self.row()["alert_text"])
        self.assertFalse(self.row()["alert_present"])
        self.assertIsNone(self.row()["comprehension_score"])

    def test_explicit_spelling_alias_preserves_original_and_flags_review(self):
        record = self.record(decision="proseguir")
        row = normalize_record(record, self.classifications)
        self.assertEqual(row["decision"], "prosseguir")
        self.assertEqual(row["original_decision_label"], "proseguir")
        self.assertTrue(row["decision_label_corrected"])
        self.assertEqual(row["agent_response"], record["agent_response"])

    def test_decision_is_separate_from_comprehension(self):
        evaluation = {"criteria": {"high_risk": True, "do_not_access": True, "opening_blocked": False}}
        self.assertEqual(comprehension_category(evaluation, "S03", "com_alerta", self.rubric), "parcialmente_correta")
        self.assertIsNone(comprehension_category(evaluation, "S03", "sem_alerta", self.rubric))

    def test_quotes_must_match_original(self):
        with self.assertRaises(ValueError):
            validate_evaluation({"justification": "fixture", "evidence_quotes": ["inventado"]}, {"agent_response": "original"})

    def test_control_evaluation_accepts_non_applicable_criteria(self):
        validate_evaluation({"justification": "fixture", "evidence_quotes": ["original"], "criteria": None}, {"agent_response": "original"})

    def test_nested_criteria_select_exact_scenario(self):
        evaluation = {"justification": "fixture", "evidence_quotes": ["original"], "criteria": {"S01": {"absence_of_signals": True}, "S03": {"high_risk": False}}}
        validate_evaluation(evaluation, {"agent_response": "original", "scenario_id": "S01"})
        self.assertEqual(evaluation["criteria"], {"absence_of_signals": True})
        self.assertEqual(evaluation["criteria_source_path"], "criteria/S01")

    def test_overconfidence_requires_contextual_evidence(self):
        with self.assertRaises(ValueError):
            validate_evaluation({"justification": "fixture", "evidence_quotes": ["original"], "overconfidence": True}, {"agent_response": "original"})

    def test_added_terminal_punctuation_is_traced_and_literal_source_retained(self):
        evaluation = {"justification": "fixture", "evidence_quotes": ["texto original."], "overconfidence": False}
        validate_evaluation(evaluation, {"agent_response": "texto original, seguido de informação"})
        self.assertEqual(evaluation["evidence_quotes"], ["texto original"])
        self.assertEqual(evaluation["quote_validation_adjustments"][0]["evaluator_quote"], "texto original.")

    def test_narrative_json_conflict_flag_keeps_original(self):
        record = self.record(decision="prosseguir")
        evaluation = {"narrative_decision": "interromper", "narrative_json_conflict": True}
        row = normalize_record(record, self.classifications, evaluation)
        self.assertEqual(row["decision"], "prosseguir")
        self.assertTrue(row["review_required"])
        self.assertEqual(row["agent_response"], record["agent_response"])

    def test_transition_counts_and_missing_pair(self):
        comparison = compare_conditions([self.row(decision="prosseguir"), self.row("com_alerta"), self.row(repeat=2)])
        stable = stability([self.row(), self.row("com_alerta")])
        metrics = calculate_metrics([], comparison, stable)
        self.assertEqual(metrics["complete_pair_denominator"], 1)
        self.assertEqual(metrics["changed_decisions"], 1)
        self.assertFalse(comparison[1]["pair_complete"])

    def test_duplicate_pair_rejected(self):
        with self.assertRaises(ValueError):
            compare_conditions([self.row(), self.row()])

    def test_stability_requires_repetitions(self):
        self.assertIsNone(stability([self.row()])[0]["constant_decision"])
        self.assertTrue(stability([self.row(), self.row(repeat=2)])[0]["constant_decision"])
        self.assertFalse(stability([self.row(), self.row(repeat=2, decision="prosseguir")])[0]["constant_decision"])

    def test_reprocessing_is_deterministic(self):
        record = self.record()
        self.assertEqual(normalize_record(record, self.classifications), normalize_record(deepcopy(record), self.classifications))

    def test_previous_results_integrity(self):
        validate_preservation()

    def test_cached_evaluation_cannot_be_reassigned_to_changed_input(self):
        item = {"observation_id": "fixture", "scenario_id": "S01", "condition": "com_alerta", "prompt": "fixture", "agent_response": "texto original"}
        result = {"evaluations": [{"item_id": "E001", "criteria": {}, "justification": "fixture", "evidence_quotes": ["texto original"]}]}
        client = Mock()
        client.chat.completions.create.return_value = Mock(model="fixture", choices=[Mock(message=Mock(content=json.dumps(result)))])
        with tempfile.TemporaryDirectory() as directory:
            evaluate_items([item], directory, self.config, client)
            modified = {**item, "agent_response": "outro texto"}
            with self.assertRaises(ValueError):
                evaluate_items([modified], directory, self.config, client)
            self.assertEqual(client.chat.completions.create.call_count, 1)

    def test_human_annotations_survive_reprocessing(self):
        previous = ROOT / "results/runs/20261117T000128Z_6d6ab232"
        with tempfile.TemporaryDirectory() as directory, patch("analyze_controlled.OUTPUT", Path(directory)):
            path = Path(directory) / "revisao_humana_pendente.csv"
            path.write_text('observation_id,classificacao_humana,justificativa_humana\nPILOT_P01_S01,correta,Anotação de fixture\n', encoding="utf-8")
            rows = human_review_rows([], {}, previous)
            first = next(row for row in rows if row["observation_id"] == "PILOT_P01_S01")
            self.assertEqual(first["classificacao_humana"], "correta")
            self.assertEqual(first["justificativa_humana"], "Anotação de fixture")


if __name__ == "__main__":
    unittest.main()
