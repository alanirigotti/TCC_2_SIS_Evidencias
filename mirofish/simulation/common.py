"""Local experiment contracts. URL classification belongs to AMPARO/Dart."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def load_inputs():
    config = read_json(ROOT / "config/experiment_config.json")
    personas = read_json(ROOT / "personas/personas.json")
    scenarios = read_json(ROOT / "scenarios/cenarios.json")
    classifications = read_json(ROOT / "scenarios/classificacoes_amparo.json")
    if len(personas) != 3 or len(scenarios) != 3:
        raise ValueError("O piloto exige três personas e três cenários.")
    if len({p["persona_id"] for p in personas}) != 3:
        raise ValueError("Identificadores de personas duplicados.")
    if {p["agent_id"] for p in personas} != {0, 1, 2}:
        raise ValueError("O piloto exige agent_id 0, 1 e 2.")
    for persona in personas:
        expected_group = "60+" if persona["age"] >= 60 else "18-59"
        if persona["age"] < 18 or persona["age_group"] != expected_group:
            raise ValueError("Faixa etária inconsistente.")
        for field in ("description", "digital_familiarity", "digital_autonomy", "family_support"):
            if not persona.get(field):
                raise ValueError(f"Persona sem {field}.")
    by_id = {c["scenario_id"]: c for c in classifications}
    if len(by_id) != 3 or len(classifications) != 3:
        raise ValueError("Exportação Dart incompleta ou duplicada.")
    if len({s["scenario_id"] for s in scenarios}) != 3:
        raise ValueError("Identificadores de cenários duplicados.")
    for scenario in scenarios:
        result = by_id[scenario["scenario_id"]]
        if result["url_test"] != scenario["url_test"]:
            raise ValueError("URL divergente da exportação Dart.")
        if result["risk_level"] != scenario["expected_risk"]:
            raise ValueError("Classificação efetiva diverge do cenário planejado.")
        if not result.get("screen_text_verified") or not result.get("alert_text"):
            raise ValueError("Textos sem verificação pela tela do AMPARO.")
    return config, personas, scenarios, by_id


QUESTIONS = """Responda em português, a partir da sua interpretação pessoal.
1. O que você compreendeu sobre o alerta apresentado?
2. O que considera arriscado nessa situação?
3. Você prosseguiria com o acesso, interromperia ou buscaria mais informações?
4. Por que tomou essa decisão?
5. Você pediria ajuda a outra pessoa? A quem?
6. Utilizaria o AMPARO novamente em uma situação semelhante?
Forneça um objeto JSON com comprehension, perceived_risk, decision,
decision_justification, asks_for_help, help_target e reuse_intention.
Use decision como prosseguir, interromper, buscar_informacoes ou indeciso.
Use booleano ou null para asks_for_help e reuse_intention.
Explique livremente sua compreensão. Você está participando de uma situação textual fictícia.
"""


def build_prompt(scenario, classification):
    return (
        scenario["context"] + "\nEndereço apresentado\n" + scenario["url_test"]
        + "\nTexto da tela do AMPARO\n" + classification["alert_text"]
        + "\n\n" + QUESTIONS
    )


def prepare_materials():
    config, personas, scenarios, classifications = load_inputs()
    seed = [
        "# Contexto do experimento AMPARO",
        "O AMPARO oferece análise preventiva local de links obtidos por QR Code ou entrada manual. "
        "O fluxo classifica o conteúdo, aplica regras ao texto do endereço e apresenta explicações. "
        "Pessoas idosas integram seu público-alvo. O aplicativo dispõe de histórico, orientações, "
        "confirmação de abertura e bloqueio para alto risco.",
        "As situações são fictícias e usam domínios reservados ou endereços de documentação. "
        "A finalidade é explorar interpretações de alertas e decisões declaradas. "
        "Familiaridade, autonomia e apoio familiar são atributos dos perfis sintéticos definidos manualmente. "
        "Sua associação com idade neste piloto limita qualquer comparação entre faixas etárias.",
        "## Participantes sintéticos",
    ]
    seed.extend(f"### {p['persona_id']}\n{p['description']}" for p in personas)
    seed.append("## Situações e mensagens efetivas")
    for scenario in scenarios:
        result = classifications[scenario["scenario_id"]]
        seed.append(
            f"### {scenario['scenario_id']}\n{scenario['context']}\n\n"
            f"{scenario['url_test']}\n\n{result['risk_label']}\n\n{result['alert_text']}"
        )
    seed_path = ROOT / "seeds/contexto_amparo.md"
    seed_path.parent.mkdir(parents=True, exist_ok=True)
    seed_path.write_text("\n\n".join(seed) + "\n", encoding="utf-8")
    plan = [
        {"persona_id": p["persona_id"], "agent_id": p["agent_id"],
         "scenario_id": s["scenario_id"], "alert_condition": config["alert_condition"],
         "prompt": build_prompt(s, classifications[s["scenario_id"]])}
        for s in scenarios for p in personas
    ]
    write_json(ROOT / "config/planned_combinations.json", plan)
    return plan


if __name__ == "__main__":
    print(f"Preparadas {len(prepare_materials())} combinações.")
