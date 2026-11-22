"""Normalize saved interviews, preserving unavailable values and denominators."""
import argparse
from collections import Counter
import csv
import json
import re
import shutil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulation"))
from common import ROOT, load_inputs, read_json, write_json

FIELDS = [
    "experiment_id", "run_id", "timestamp", "mirofish_version", "model_name",
    "persona_id", "age_group", "digital_familiarity", "digital_autonomy", "family_support",
    "scenario_id", "url_test", "risk_level", "alert_condition", "alert_text",
    "agent_response", "decision", "decision_justification", "asks_for_help",
    "comprehension_score", "decision_score", "evaluation_justification",
    "comprehension", "perceived_risk", "help_target", "reuse_intention", "response_status",
]
DECISIONS = {"prosseguir", "interromper", "buscar_informacoes", "indeciso"}
COMPREHENSION = {"correta", "parcialmente_correta", "incorreta", "inconclusiva"}


def resolve_run_dir(run_dir=None):
    if run_dir is not None:
        return Path(run_dir)
    latest = ROOT / "results/latest_run.json"
    if latest.exists():
        run_id = read_json(latest)["run_id"]
        if Path(run_id).name != run_id or run_id in (".", ".."):
            raise ValueError("Identificador de execução inválido.")
        return ROOT / "results/runs" / run_id
    return None


def parse_answer(raw):
    if isinstance(raw, dict):
        return raw
    if not isinstance(raw, str) or not raw.strip():
        return {}
    text = raw.strip()
    fences = re.findall(r"```(?:json)?\s*\n(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if len(fences) > 1:
        return {}
    if len(fences) == 1:
        text = fences[0].strip()
    try:
        answer = json.loads(text)
    except ValueError:
        return {}
    return answer if isinstance(answer, dict) else {}


def normalize(record, config, personas, scenarios, classifications, evaluations):
    persona = personas[record["persona_id"]]
    scenario = scenarios[record["scenario_id"]]
    classification = classifications[record["scenario_id"]]
    raw = record.get("agent_response")
    answer = parse_answer(raw)
    row = dict.fromkeys(FIELDS)
    for key in ("persona_id", "age_group", "digital_familiarity", "digital_autonomy", "family_support"):
        row[key] = persona[key]
    row.update(
        experiment_id=config["experiment_id"], run_id=record["run_id"],
        timestamp=record.get("timestamp"), mirofish_version=config["mirofish_commit"],
        model_name=record.get("model_name"), scenario_id=scenario["scenario_id"],
        url_test=scenario["url_test"], risk_level=classification["risk_level"],
        alert_condition="com_alerta", alert_text=classification["alert_text"],
        agent_response=raw,
        response_status="incomplete" if not answer else "structured",
    )
    for key in ("comprehension", "perceived_risk", "decision_justification", "help_target"):
        if isinstance(answer.get(key), str):
            row[key] = answer[key]
    if isinstance(answer.get("decision"), str) and answer["decision"] in DECISIONS:
        row["decision"] = answer["decision"]
    for key in ("asks_for_help", "reuse_intention"):
        if isinstance(answer.get(key), bool):
            row[key] = answer[key]
    evaluation = evaluations.get((record["persona_id"], record["scenario_id"]))
    if evaluation:
        if evaluation.get("comprehension_score") not in COMPREHENSION:
            raise ValueError("Categoria de compreensão inválida.")
        if evaluation.get("decision_score") not in (0, 1, None):
            raise ValueError("Escore de decisão inválido.")
        if not evaluation.get("evaluation_justification") or not evaluation.get("evaluator"):
            raise ValueError("Avaliação exige justificativa e identificação do avaliador.")
        for key in ("comprehension_score", "decision_score", "evaluation_justification"):
            row[key] = evaluation.get(key)
    return row


def indicators(rows):
    decisions = [row["decision"] for row in rows if row["decision"] is not None]
    comprehension = [row["comprehension_score"] for row in rows if row["comprehension_score"] is not None]
    help_answers = [row["asks_for_help"] for row in rows if row["asks_for_help"] is not None]
    adoption = [row["reuse_intention"] for row in rows if row["reuse_intention"] is not None]
    scores = [row["decision_score"] for row in rows if row["decision_score"] is not None]
    return {
        "planned_combinations": 9, "records": len(rows),
        "responses_available": sum(row["agent_response"] is not None for row in rows),
        "decision_denominator": len(decisions), "decisions": dict(Counter(decisions)),
        "comprehension_denominator": len(comprehension), "comprehension": dict(Counter(comprehension)),
        "help_denominator": len(help_answers), "asks_for_help": sum(help_answers),
        "adoption_denominator": len(adoption), "would_reuse": sum(adoption),
        "decision_score_denominator": len(scores),
        "decision_score_mean": sum(scores) / len(scores) if scores else None,
        "paired_alert_comparison": None,
    }


def analyze(run_dir=None):
    run_dir = resolve_run_dir(run_dir)
    output = ROOT / "results" if run_dir is None else Path(run_dir) / "normalized"
    records = []
    evaluations = {}
    if run_dir is None:
        config, persona_list, scenario_list, classifications = load_inputs()
        personas = {p["persona_id"]: p for p in persona_list}
        scenarios = {s["scenario_id"]: s for s in scenario_list}
    else:
        run_dir = Path(run_dir)
        # Use the input snapshot belonging to this run, even after future edits.
        config = read_json(run_dir / "inputs/experiment_config.json")
        personas = {p["persona_id"]: p for p in read_json(run_dir / "inputs/personas.json")}
        scenarios = {s["scenario_id"]: s for s in read_json(run_dir / "inputs/cenarios.json")}
        classifications = {c["scenario_id"]: c for c in read_json(run_dir / "inputs/classificacoes_amparo.json")}
        records = [read_json(path) for path in sorted((run_dir / "interviews").glob("*.json"))]
        evaluation_file = run_dir / "evaluations.json"
        if evaluation_file.exists():
            for evaluation in read_json(evaluation_file):
                key = evaluation["persona_id"], evaluation["scenario_id"]
                if key in evaluations:
                    raise ValueError("Avaliação duplicada.")
                evaluations[key] = evaluation
    seen = set()
    rows = []
    for record in records:
        key = record["persona_id"], record["scenario_id"]
        if key in seen:
            raise ValueError("Entrevista duplicada para a combinação.")
        seen.add(key)
        rows.append(normalize(record, config, personas, scenarios, classifications, evaluations))
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "piloto_resultados.json", rows)
    with (output / "piloto_resultados.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(value, ensure_ascii=False) if isinstance(value, dict) else value for key, value in row.items()})
    metrics = indicators(rows)
    write_json(output / "indicadores.json", metrics)
    latest = ROOT / "results/latest_run.json"
    if run_dir and latest.exists() and read_json(latest)["run_id"] == Path(run_dir).name:
        for filename in ("piloto_resultados.json", "piloto_resultados.csv", "indicadores.json"):
            shutil.copy2(output / filename, ROOT / "results" / filename)
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.run_dir), ensure_ascii=False, indent=2))
