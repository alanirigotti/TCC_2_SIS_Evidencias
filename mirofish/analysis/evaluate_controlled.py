"""Blinded, separately recorded rubric evaluation through the bounded gateway."""
import json
import hashlib
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulation"))
from common import ROOT, read_json, write_json
from controlled_protocol import DECISIONS
from analyze import parse_answer

INSTRUCTION = """Avalie respostas de agentes artificiais aplicando exclusivamente a rubrica fornecida.
Você recebe identificadores anônimos, cenário, condição, estímulo e resposta integral.
Julgue compreensão separadamente da decisão. Na condição sem_alerta use percepção de risco,
e marque os critérios de compreensão como null. Não suponha características pessoais.
Cada julgamento deve conter uma justificativa e ao menos um trecho literal da resposta.
Copie os trechos caractere por caractere, incluindo pontuação. Não acrescente ponto
final quando o trecho termina no meio de uma frase. Prefira trechos curtos e exatos.
Retorne JSON {"evaluations": [...]} com um objeto por item, contendo
item_id, criteria (objeto de booleanos ou null para os critérios da rubrica),
contradicts_alert (booleano), perception_supported (booleano ou null),
decision_compatible (booleano ou null), narrative_decision (categoria ou null),
narrative_json_conflict (booleano ou null), ambiguous (booleano),
overconfidence (booleano ou null), overconfidence_justification,
overconfidence_quotes (lista de trechos literais), justification e evidence_quotes.
Use narrative_decision como prosseguir, interromper, buscar_informacoes,
solicitar_ajuda, indeciso ou nao_classificavel.
Avalie o significado no contexto. Não infira ações reais ou eficácia preventiva.
O objeto criteria deve ser plano, com os nomes dos critérios como chaves.
Não crie subobjetos S01, S02 ou S03. Avalie apenas o cenário de cada item.
"""


def comprehension_category(evaluation, scenario_id, condition, rubric):
    if condition == "sem_alerta":
        return None
    criteria = evaluation.get("criteria") or {}
    values = [criteria.get(key) for key in rubric["required_criteria"][scenario_id]]
    if evaluation.get("contradicts_alert") is True:
        return "incorreta"
    if all(value is True for value in values):
        return "correta"
    if any(value is True for value in values):
        return "parcialmente_correta"
    return "inconclusiva"


def validate_evaluation(evaluation, item):
    answer = item["agent_response"]
    quotes = evaluation.get("evidence_quotes", [])
    if not evaluation.get("justification") or not quotes:
        raise ValueError("Avaliação sem justificativa ou evidência literal.")
    repairs = []
    for field in ("evidence_quotes", "overconfidence_quotes"):
        verified = []
        for quote in evaluation.get(field) or []:
            if not isinstance(quote, str) or not quote:
                raise ValueError("Evidência de avaliação vazia ou inválida.")
            literal = quote
            if literal not in answer and literal.endswith((".", "!", "?")):
                literal = literal[:-1]
            if literal not in answer:
                raise ValueError("Evidência de avaliação não corresponde à resposta original.")
            if literal != quote:
                repairs.append({"field": field, "evaluator_quote": quote, "verified_literal_quote": literal,
                                "method": "remove_added_terminal_punctuation_only", "offset": answer.index(literal)})
            verified.append(literal)
        evaluation[field] = verified
    if repairs:
        evaluation["quote_validation_adjustments"] = repairs
    overconfidence_quotes = evaluation.get("overconfidence_quotes", [])
    if not all(isinstance(quote, str) and quote and quote in answer for quote in overconfidence_quotes):
        raise ValueError("Trecho de confiança excessiva ausente na resposta original.")
    if evaluation.get("overconfidence") is True and not overconfidence_quotes:
        raise ValueError("Confiança excessiva exige evidência contextual literal.")
    for field in ("contradicts_alert", "perception_supported", "decision_compatible", "narrative_json_conflict", "ambiguous", "overconfidence"):
        if evaluation.get(field) is not None and not isinstance(evaluation[field], bool):
            raise ValueError("Tipo inválido em julgamento da rubrica.")
    if evaluation.get("criteria") is not None and not isinstance(evaluation["criteria"], dict):
        raise ValueError("Critérios devem ser um objeto ou null na condição de controle.")
    if isinstance((evaluation.get("criteria") or {}).get(item.get("scenario_id")), dict):
        evaluation["criteria_source_path"] = "criteria/" + item["scenario_id"]
        evaluation["criteria"] = evaluation["criteria"][item["scenario_id"]]
    if any(value is not None and not isinstance(value, bool) for value in (evaluation.get("criteria") or {}).values()):
        raise ValueError("Critério deve ser booleano ou null.")
    if evaluation.get("narrative_decision") is not None and evaluation["narrative_decision"] not in DECISIONS:
        raise ValueError("Categoria narrativa inválida.")


def evaluate_items(items, run_dir, config, client, evidence_catalog=False):
    rubric = read_json(ROOT / "config/segunda_etapa_rubrica.json")
    randomizer = random.Random(config["seed"] + 90)
    shuffled = list(items)
    randomizer.shuffle(shuffled)
    anonymous = [{"item_id": f"E{index:03d}", "scenario_id": item["scenario_id"],
                  "condition": item["condition"], "stimulus": item["prompt"],
                  "agent_response": item["agent_response"], "structured_decision": parse_answer(item["agent_response"]).get("decision")}
                 for index, item in enumerate(shuffled, 1)]
    if evidence_catalog:
        for item in anonymous:
            item["evidence_catalog"] = {f"Q{index:03d}": line.strip() for index, line in enumerate(item["agent_response"].splitlines(), 1) if len(line.strip()) >= 8}
    mapping = {public["item_id"]: original["observation_id"] for public, original in zip(anonymous, shuffled)}
    write_json(Path(run_dir) / "evaluations/anonymous_mapping.json", mapping)
    by_id = {item["item_id"]: item for item in anonymous}
    output = []
    for offset in range(0, len(anonymous), 3):
        batch = anonymous[offset:offset + 3]
        target = Path(run_dir) / "evaluations" / f"batch_{offset // 3 + 1:03d}.json"
        prompt = json.dumps({"rubric": rubric, "items": batch}, ensure_ascii=False)
        instruction = INSTRUCTION
        if evidence_catalog:
            instruction += "\nPara fundamentar cada julgamento, selecione evidence_refs e overconfidence_refs como listas de IDs Q do catálogo do próprio item. Não reescreva citações. As referências serão convertidas nas linhas originais automaticamente."
        messages = [{"role": "system", "content": instruction}, {"role": "user", "content": prompt}]
        if target.exists():
            saved = read_json(target)
            if json.loads(saved["messages"][1]["content"])["items"] != batch:
                raise ValueError("O lote salvo pertence a outros itens de avaliação.")
            raw, model_name = saved["response"], saved["model"]
        else:
            response = client.chat.completions.create(model=config["model_name"], messages=messages,
                                                      temperature=0, seed=config["seed"], max_tokens=4000,
                                                      response_format={"type": "json_object"})
            raw, model_name = response.choices[0].message.content, response.model
            write_json(target, {"messages": messages, "response": raw, "model": model_name})
        parsed = parse_answer(raw)
        evaluations = parsed.get("evaluations", [])
        if {item.get("item_id") for item in evaluations} != {item["item_id"] for item in batch} or len(evaluations) != len(batch):
            raise ValueError("Lote de avaliação incompleto ou duplicado.")
        for evaluation in evaluations:
            item = by_id[evaluation["item_id"]]
            try:
                if evidence_catalog:
                    catalog = item["evidence_catalog"]
                    for refs, quotes in (("evidence_refs", "evidence_quotes"), ("overconfidence_refs", "overconfidence_quotes")):
                        if refs not in evaluation:
                            continue
                        references = evaluation.get(refs) or []
                        if not all(reference in catalog for reference in references):
                            raise ValueError("Referência de evidência fora do catálogo original.")
                        evaluation[quotes] = [catalog[reference] for reference in references]
                validate_evaluation(evaluation, item)
                evaluation["validation_status"] = "passed"
            except ValueError as error:
                evaluation["validation_status"] = "needs_review"
                evaluation["validation_error"] = str(error)
                evaluation["unvalidated_judgment"] = dict(evaluation)
                evaluation.update(criteria={}, contradicts_alert=None, decision_compatible=None,
                                  perception_supported=None, narrative_decision=None, narrative_json_conflict=None, overconfidence=None, ambiguous=True)
            evaluation.update(observation_id=mapping[evaluation["item_id"]],
                              comprehension_score=comprehension_category(evaluation, item["scenario_id"], item["condition"], rubric) if evaluation["validation_status"] == "passed" else None,
                              evaluator_model=model_name, evaluator_seed=config["seed"], rubric_version=rubric["version"])
            evaluation["evaluation_batch_file"] = str(target.relative_to(ROOT)) if target.is_relative_to(ROOT) else str(target)
            output.append(evaluation)
        write_json(Path(run_dir) / "evaluations/automated.json", output)
    return output


def refine_invalid(items, evaluations, run_dir, config, client):
    first_pass = Path(run_dir) / "evaluations/first_pass.json"
    if not first_pass.exists():
        write_json(first_pass, evaluations)
    by_observation = {item["observation_id"]: item for item in items}
    merged = {evaluation["observation_id"]: evaluation for evaluation in evaluations}
    for attempt in range(1, 3):
        pending = [by_observation[key] for key, value in merged.items() if value.get("validation_status") != "passed"]
        if not pending:
            break
        identity = hashlib.sha256("|".join(sorted(item["observation_id"] for item in pending)).encode()).hexdigest()[:10]
        target = Path(run_dir) / "evaluation_retries" / f"catalog_attempt_{attempt}_{identity}"
        improved = evaluate_items(pending, target, config, client, evidence_catalog=True)
        for evaluation in improved:
            if evaluation.get("validation_status") == "passed":
                evaluation["validated_after_retry"] = attempt
                merged[evaluation["observation_id"]] = evaluation
        write_json(Path(run_dir) / "evaluations/automated.json", list(merged.values()))
    return list(merged.values())
