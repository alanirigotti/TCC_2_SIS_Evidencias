"""Reprocess saved controlled observations and evaluations without API access."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulation"))
from common import ROOT, read_json, write_json
from controlled_protocol import DECISIONS, canonical_decision
from analyze import parse_answer

OUTPUT = ROOT / "results"
HUMAN_FIELDS = ["classificacao_humana", "decisao_humana", "justificativa_humana", "divergencia_com_automatica", "classificacao_final", "revisor_humano", "data_revisao"]


def write_csv(path, rows, fields):
    with Path(path).open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def normalize_record(record, classifications, evaluation=None):
    evaluation = evaluation or {}
    answer = parse_answer(record["agent_response"])
    original_label = answer.get("decision")
    structured = canonical_decision(original_label)
    narrative = evaluation.get("narrative_decision")
    classification = classifications[record["scenario_id"]]
    row = {key: record.get(key) for key in (
        "run_id", "observation_id", "repetition_id", "persona_id", "scenario_id", "condition",
        "presentation_order", "pair_order", "seed", "model_name", "temperature", "memory_config",
        "timestamp", "prompt", "actual_prompt", "agent_response",
    )}
    row.update(
        url_test=classification["url_test"], risk_level=classification["risk_level"], score=classification["score"],
        alert_present=record["condition"] == "com_alerta",
        alert_text=classification["alert_text"] if record["condition"] == "com_alerta" else None,
        decision=structured or narrative or "nao_classificavel", structured_decision=structured,
        original_decision_label=original_label, decision_label_corrected=bool(structured and structured != original_label),
        narrative_decision=narrative, decision_justification=answer.get("decision_justification"),
        asks_for_help=answer.get("asks_for_help") if isinstance(answer.get("asks_for_help"), bool) else None,
        help_target=answer.get("help_target"), reuse_intention=answer.get("reuse_intention") if isinstance(answer.get("reuse_intention"), bool) else None,
        reuse_justification=answer.get("reuse_justification"), comprehension_score=evaluation.get("comprehension_score"),
        perception_supported=evaluation.get("perception_supported"),
        decision_score=int(evaluation["decision_compatible"]) if isinstance(evaluation.get("decision_compatible"), bool) else None,
        overconfidence=evaluation.get("overconfidence"), overconfidence_justification=evaluation.get("overconfidence_justification"),
        evaluation_justification=evaluation.get("justification"), narrative_json_conflict=evaluation.get("narrative_json_conflict"),
        review_required=bool(evaluation.get("ambiguous") or evaluation.get("narrative_json_conflict") or not evaluation or (structured and structured != original_label)),
    )
    return row


def compare_conditions(rows):
    groups = defaultdict(dict)
    for row in rows:
        key = row["repetition_id"], row["persona_id"], row["scenario_id"]
        if row["condition"] in groups[key]:
            raise ValueError("Condição duplicada dentro do par.")
        groups[key][row["condition"]] = row
    comparisons = []
    for (repeat, persona, scenario), pair in sorted(groups.items()):
        before, after = pair.get("sem_alerta"), pair.get("com_alerta")
        comparisons.append({
            "repetition_id": repeat, "persona_id": persona, "scenario_id": scenario,
            "decision_without_alert": before["decision"] if before else None,
            "decision_with_alert": after["decision"] if after else None,
            "decision_changed": before["decision"] != after["decision"] if before and after else None,
            "justification_text_changed": before["decision_justification"] != after["decision_justification"] if before and after else None,
            "help_without_alert": before["asks_for_help"] if before else None,
            "help_with_alert": after["asks_for_help"] if after else None,
            "pair_complete": bool(before and after),
        })
    return comparisons


def stability(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["persona_id"], row["scenario_id"], row["condition"]].append(row)
    output = []
    for (persona, scenario, condition), group in sorted(groups.items()):
        decisions = [row["decision"] for row in sorted(group, key=lambda item: item["repetition_id"])]
        comprehension = [row["comprehension_score"] for row in group if row["comprehension_score"] is not None]
        output.append({"persona_id": persona, "scenario_id": scenario, "condition": condition,
                       "observations": len(group), "decisions": decisions,
                       "constant_decision": len(set(decisions)) == 1 if len(group) >= 2 else None,
                       "comprehension_varied": len(set(comprehension)) > 1 if len(comprehension) >= 2 else None})
    return output


def group_metrics(rows):
    help_rows = [row for row in rows if row["asks_for_help"] is not None]
    reuse_rows = [row for row in rows if row["reuse_intention"] is not None]
    evaluated = [row for row in rows if row["overconfidence"] is not None]
    comprehension = [row["comprehension_score"] for row in rows if row["comprehension_score"] is not None]
    return {"observations": len(rows), "decisions": dict(Counter(row["decision"] for row in rows)),
            "help_yes": sum(row["asks_for_help"] for row in help_rows), "help_denominator": len(help_rows),
            "reuse_yes": sum(row["reuse_intention"] for row in reuse_rows), "reuse_denominator": len(reuse_rows),
            "overconfidence_yes": sum(row["overconfidence"] for row in evaluated), "overconfidence_denominator": len(evaluated),
            "comprehension": dict(Counter(comprehension)), "comprehension_denominator": len(comprehension),
            "narrative_json_conflicts": sum(row["narrative_json_conflict"] is True for row in rows)}


def calculate_metrics(rows, comparisons, stable):
    complete = [row for row in comparisons if row["pair_complete"]]
    transitions = Counter((row["decision_without_alert"], row["decision_with_alert"]) for row in complete)
    return {"planned_observations": 54, "observed": len(rows), "synthetic_personas": 3,
            "by_condition": {condition: group_metrics([r for r in rows if r["condition"] == condition]) for condition in ("sem_alerta", "com_alerta")},
            "by_scenario": {scenario: group_metrics([r for r in rows if r["scenario_id"] == scenario]) for scenario in ("S01", "S02", "S03")},
            "by_persona": {persona: group_metrics([r for r in rows if r["persona_id"] == persona]) for persona in ("P01", "P02", "P03")},
            "complete_pair_denominator": len(complete), "changed_decisions": sum(r["decision_changed"] for r in complete),
            "same_decision_changed_justification_text": sum(not r["decision_changed"] and r["justification_text_changed"] for r in complete),
            "transitions": [{"without_alert": before, "with_alert": after, "count": count} for (before, after), count in sorted(transitions.items())],
            "stability": stable, "stability_denominator": sum(row["constant_decision"] is not None for row in stable),
            "constant_decision_groups": sum(row["constant_decision"] is True for row in stable),
            "non_independent_sampling_note": "Respostas repetidas de três perfis artificiais; não representam 54 participantes humanos."}


def human_review_rows(rows, evaluations, previous_run):
    review = []
    for row in rows:
        evaluation = evaluations.get(row["observation_id"], {})
        review.append({"observation_id": row["observation_id"], "source": "segunda_etapa", "scenario_id": row["scenario_id"],
                       "condition": row["condition"], "agent_response": row["agent_response"],
                       "auto_comprehension": row["comprehension_score"], "auto_decision": row["decision"],
                       "auto_justification": row["evaluation_justification"], "review_required": row["review_required"],
                       "auto_evidence_quotes": "\n".join(evaluation.get("evidence_quotes", [])),
                       "evaluation_validation": evaluation.get("validation_status"),
                       "original_pilot_comprehension": None})
    original_scores = {(row["persona_id"], row["scenario_id"]): row["comprehension_score"] for row in read_json(previous_run / "evaluations.json")}
    for path in sorted((previous_run / "interviews").glob("*.json")):
        record = read_json(path)
        key = "PILOT_" + record["persona_id"] + "_" + record["scenario_id"]
        revised = evaluations.get(key, {})
        review.append({"observation_id": key, "source": "piloto_anterior", "scenario_id": record["scenario_id"],
                       "condition": "com_alerta", "agent_response": record["agent_response"],
                       "auto_comprehension": revised.get("comprehension_score"),
                       "auto_decision": parse_answer(record["agent_response"]).get("decision"),
                       "auto_justification": revised.get("justification"), "review_required": True,
                       "auto_evidence_quotes": "\n".join(revised.get("evidence_quotes", [])),
                       "evaluation_validation": revised.get("validation_status"),
                       "original_pilot_comprehension": original_scores[record["persona_id"], record["scenario_id"]]})
    target = OUTPUT / "revisao_humana_pendente.csv"
    existing = {}
    if target.exists():
        with target.open(encoding="utf-8-sig", newline="") as handle:
            existing = {row["observation_id"]: row for row in csv.DictReader(handle)}
    for row in review:
        for field in HUMAN_FIELDS:
            row[field] = existing.get(row["observation_id"], {}).get(field, "")
    return review


def analyze_controlled(run_dir=None):
    if run_dir is None:
        latest = ROOT / "results/segunda_etapa/latest_run.json"
        if latest.exists():
            run_dir = ROOT / "results/segunda_etapa/runs" / read_json(latest)["run_id"]
    config = read_json(Path(run_dir) / "config.json" if run_dir else ROOT / "config/segunda_etapa_config.json")
    classifications = {row["scenario_id"]: row for row in read_json(Path(run_dir) / "classificacoes_amparo.json" if run_dir else ROOT / "results/segunda_etapa/protocolo/classificacoes_amparo.json")}
    evaluation_file = Path(run_dir) / "evaluations/automated.json" if run_dir else None
    evaluations = {row["observation_id"]: row for row in read_json(evaluation_file)} if evaluation_file and evaluation_file.exists() else {}
    records = [read_json(path) for path in sorted((Path(run_dir) / "observations").glob("*/record.json"))] if run_dir else []
    rows = [normalize_record(record, classifications, evaluations.get(record["observation_id"])) for record in records if record["status"] == "completed"]
    personas = {row["persona_id"]: row for row in read_json(Path(run_dir) / "personas.json" if run_dir else ROOT / "personas/personas.json")}
    for row in rows:
        for field in ("age_group", "digital_familiarity", "digital_autonomy", "family_support"):
            row[field] = personas[row["persona_id"]][field]
    if len({row["observation_id"] for row in rows}) != len(rows):
        raise ValueError("Observações duplicadas.")
    comparisons = compare_conditions(rows)
    stable = stability(rows)
    metrics = calculate_metrics(rows, comparisons, stable)
    previous = ROOT / "results/runs" / config["previous_run_id"]
    review = human_review_rows(rows, evaluations, previous)
    metrics["pilot_reassessment"] = [{"observation_id": row["observation_id"], "original_comprehension": row["original_pilot_comprehension"],
                                       "revised_comprehension": row["auto_comprehension"]} for row in review if row["source"] == "piloto_anterior"]
    metrics["evaluation_validation"] = dict(Counter(row.get("validation_status", "not_available") for row in evaluations.values()))
    OUTPUT.mkdir(exist_ok=True)
    write_json(OUTPUT / "segunda_etapa_resultados.json", rows)
    write_json(OUTPUT / "segunda_etapa_indicadores.json", metrics)
    fields = list(rows[0]) if rows else ["run_id", "observation_id", "repetition_id", "persona_id", "scenario_id", "condition", "agent_response", "decision"]
    write_csv(OUTPUT / "segunda_etapa_resultados.csv", rows, fields)
    write_csv(OUTPUT / "comparacao_com_sem_alerta.csv", comparisons, list(comparisons[0]) if comparisons else ["repetition_id", "persona_id", "scenario_id", "decision_without_alert", "decision_with_alert", "decision_changed", "pair_complete"])
    write_csv(OUTPUT / "revisao_humana_pendente.csv", review, list(review[0]))
    if run_dir:
        target = Path(run_dir) / "normalized"
        target.mkdir(exist_ok=True)
        import shutil
        for filename in ("segunda_etapa_resultados.json", "segunda_etapa_resultados.csv", "segunda_etapa_indicadores.json", "comparacao_com_sem_alerta.csv", "revisao_humana_pendente.csv"):
            shutil.copy2(OUTPUT / filename, target / filename)
    return rows, metrics, comparisons


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", type=Path)
    args = parser.parse_args()
    rows, metrics, comparisons = analyze_controlled(args.run_dir)
    print(f"Observações disponíveis: {len(rows)}; pares completos: {metrics['complete_pair_denominator']}")
