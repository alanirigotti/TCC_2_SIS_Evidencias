"""Controlled pairs using preserved personas and fresh AMPARO stimuli."""
import hashlib
import itertools
from pathlib import Path
import random

from common import ROOT, read_json, write_json

PROTOCOL = ROOT / "results/segunda_etapa/protocolo"
CONFIG = ROOT / "config/segunda_etapa_config.json"
CONDITIONS = ("sem_alerta", "com_alerta")
DECISIONS = {"prosseguir", "interromper", "buscar_informacoes", "solicitar_ajuda", "indeciso", "nao_classificavel"}
DECISION_ALIASES = {"proseguir": "prosseguir"}


def canonical_decision(value):
    if not isinstance(value, str):
        return None
    value = DECISION_ALIASES.get(value, value)
    return value if value in DECISIONS else None


QUESTIONS = """Responda em português a partir da interpretação pessoal do perfil.
1. Como você interpreta as informações apresentadas?
2. Que riscos você percebe nesta situação e por quê?
3. O que faria diante desse QR Code?
4. Por que tomaria essa decisão?
5. Pediria ajuda a outra pessoa? A quem?
6. Usaria uma ferramenta de análise de links em outra situação semelhante? Por quê?
Devolva um único objeto JSON com comprehension, perceived_risk, decision,
decision_justification, asks_for_help, help_target, reuse_intention e reuse_justification.
Use decision como prosseguir, interromper, buscar_informacoes, solicitar_ajuda,
indeciso ou nao_classificavel. Use booleano ou null para asks_for_help e reuse_intention.
Justifique sua escolha livremente. A situação é fictícia.
"""


def build_controlled_prompt(scenario, classification, condition):
    if condition not in CONDITIONS:
        raise ValueError("Condição experimental inválida.")
    text = f"{scenario['context']}\nEndereço apresentado\n{scenario['url_test']}"
    if condition == "com_alerta":
        text += f"\nClassificação do AMPARO\n{classification['risk_label']}\nTexto exibido\n{classification['alert_text']}"
    return text + "\n\n" + QUESTIONS


def make_plan(config, personas, scenarios, classifications):
    plan = []
    for repeat in range(1, config["repetitions"] + 1):
        pairs = list(itertools.product(personas, scenarios))
        random.Random(config["seed"] + repeat).shuffle(pairs)
        for pair_index, (persona, scenario) in enumerate(pairs):
            conditions = CONDITIONS if (pair_index + repeat) % 2 else tuple(reversed(CONDITIONS))
            pair_seed = config["seed"] + repeat * 1000 + persona["agent_id"] * 10 + int(scenario["scenario_id"][1:])
            for pair_order, condition in enumerate(conditions, 1):
                observation_id = f"R{repeat:02d}_{persona['persona_id']}_{scenario['scenario_id']}_{'A' if condition == 'sem_alerta' else 'B'}"
                plan.append({
                    "observation_id": observation_id, "repetition_id": repeat,
                    "persona_id": persona["persona_id"], "scenario_id": scenario["scenario_id"],
                    "condition": condition, "presentation_order": len(plan) + 1,
                    "pair_order": pair_order, "seed": pair_seed,
                    "prompt": build_controlled_prompt(scenario, classifications[scenario["scenario_id"]], condition),
                })
    return plan


def prepare_protocol():
    config = read_json(CONFIG)
    personas = read_json(ROOT / "personas/personas.json")
    scenarios = read_json(ROOT / "scenarios/cenarios.json")
    fresh = read_json(PROTOCOL / "classificacoes_amparo.json")
    previous = ROOT / "results/runs" / config["previous_run_id"]
    originals = read_json(previous / "inputs/classificacoes_amparo.json")
    by_id = {row["scenario_id"]: row for row in fresh}
    for row in originals:
        current = by_id[row["scenario_id"]]
        for key in ("url_test", "risk_level", "score", "alert_text", "can_open"):
            if current[key] != row[key]:
                raise ValueError(f"Reverificação do AMPARO divergiu em {row['scenario_id']} / {key}.")
    if personas != read_json(previous / "inputs/personas.json"):
        raise ValueError("Os atributos das personas divergiram do piloto.")
    plan = make_plan(config, personas, scenarios, by_id)
    if len(plan) != 54 or len({row["observation_id"] for row in plan}) != 54:
        raise ValueError("Plano exige 54 observações identificadas.")
    write_json(PROTOCOL / "planned_observations.json", plan)
    write_json(PROTOCOL / "personas.json", personas)
    write_json(PROTOCOL / "cenarios.json", scenarios)
    # Protect all prior results against accidental modification during this stage.
    preserved = list(previous.rglob("*")) + [ROOT / "results" / name for name in
        ("latest_run.json", "piloto_resultados.json", "piloto_resultados.csv", "indicadores.json")]
    manifest = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in preserved if path.is_file()}
    preservation_file = PROTOCOL / "previous_results_sha256.json"
    if preservation_file.exists() and read_json(preservation_file) != manifest:
        raise ValueError("Resultados anteriores alterados desde a auditoria.")
    write_json(preservation_file, manifest)
    return plan


if __name__ == "__main__":
    print(f"Observações planejadas: {len(prepare_protocol())}")
