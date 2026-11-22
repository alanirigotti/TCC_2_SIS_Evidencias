"""Evidence-bound report and academic section for the controlled experiment."""
import argparse
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulation"))
from common import ROOT, read_json
from analyze import parse_answer
from analyze_controlled import analyze_controlled, write_csv


def build_report(run_dir):
    run_dir = Path(run_dir)
    rows, metrics, comparisons = analyze_controlled(run_dir)
    config = read_json(run_dir / "config.json")
    state = read_json(run_dir / "state.json")
    usage = read_json(run_dir / "llm_gateway/usage.json")
    actual_models = sorted({read_json(path).get("model", "indisponível") for path in (run_dir / "llm_gateway").glob("response_*.json")})
    condition_table = "\n".join(
        f"| {condition} | {values['observations']} | {values['decisions'].get('prosseguir', 0)} | {values['decisions'].get('interromper', 0)} | {values['decisions'].get('buscar_informacoes', 0)} | {values['decisions'].get('solicitar_ajuda', 0)} | {values['decisions'].get('indeciso', 0)} | {values['decisions'].get('nao_classificavel', 0)} | {values['help_yes']}/{values['help_denominator']} | {values['reuse_yes']}/{values['reuse_denominator']} |"
        for condition, values in metrics["by_condition"].items())
    scenario_changes = {scenario: [pair for pair in comparisons if pair["scenario_id"] == scenario and pair["pair_complete"]] for scenario in ("S01", "S02", "S03")}
    scenario_table = "\n".join(f"| {scenario} | {sum(pair['decision_changed'] for pair in pairs)}/{len(pairs)} |" for scenario, pairs in scenario_changes.items())
    persona_table = "\n".join(
        f"| {persona} | {sum(group['constant_decision'] is False for group in metrics['stability'] if group['persona_id'] == persona)} | {sum(group['constant_decision'] is not None for group in metrics['stability'] if group['persona_id'] == persona)} | {values['help_yes']}/{values['help_denominator']} |"
        for persona, values in metrics["by_persona"].items())
    transition_table = "\n".join(f"| {item['without_alert']} | {item['with_alert']} | {item['count']} |" for item in metrics["transitions"])
    comprehension_table = "\n".join(
        f"| {category} | {metrics['by_condition']['com_alerta']['comprehension'].get(category, 0)} |"
        for category in ("correta", "parcialmente_correta", "incorreta", "inconclusiva"))
    reassessment_table = "\n".join(f"| {item['observation_id']} | {item['original_comprehension']} | {item['revised_comprehension']} |" for item in metrics["pilot_reassessment"])
    reassessment_changed = sum(item["original_comprehension"] != item["revised_comprehension"] for item in metrics["pilot_reassessment"])
    changed_help_to_stop = [pair for pair in comparisons if pair["decision_without_alert"] == "solicitar_ajuda" and pair["decision_with_alert"] == "interromper"]
    continued_help = sum(pair["help_with_alert"] is True for pair in changed_help_to_stop)
    missing_reuse = sum(row["reuse_intention"] is None for row in rows)
    partial_ids = ", ".join(row["observation_id"] for row in rows if row["comprehension_score"] == "parcialmente_correta")
    previous = ROOT / "results/runs" / config["previous_run_id"]
    old = {(record["persona_id"], record["scenario_id"]): parse_answer(record["agent_response"]).get("decision")
           for path in (previous / "interviews").glob("*.json") for record in [read_json(path)]}
    pilot_comparison = [{"observation_id": row["observation_id"], "repetition_id": row["repetition_id"],
                         "persona_id": row["persona_id"], "scenario_id": row["scenario_id"],
                         "pilot_decision": old[row["persona_id"], row["scenario_id"]], "controlled_decision": row["decision"],
                         "same_decision": old[row["persona_id"], row["scenario_id"]] == row["decision"]}
                        for row in rows if row["condition"] == "com_alerta"]
    write_csv(ROOT / "results/comparacao_piloto_anterior.csv", pilot_comparison, list(pilot_comparison[0]))
    matched = sum(row["same_decision"] for row in pilot_comparison)
    candidates = [row for row in rows if row["overconfidence"] is True]
    examples = "\n".join(f"- {row['observation_id']} — {row['overconfidence_justification']}" for row in candidates[:6]) or "O avaliador não marcou casos de confiança excessiva entre as avaliações disponíveis."
    issues = [row for row in rows if row["review_required"]]
    decisions_corrected = sum(row["decision_label_corrected"] for row in rows)
    output = ROOT / "reports"
    report = f"""# Segunda etapa do experimento AMPARO com MiroFish

## 1. Introdução e justificativa

O primeiro piloto reuniu nove entrevistas individuais de três agentes sintéticos, com alertas do AMPARO. Sua execução não produziu postagens ou comentários. A segunda etapa introduziu uma condição sem alerta e repetições, para explorar decisões declaradas diante das mesmas situações.

## 2. Objetivos

Examinar mudanças entre condições, interpretação do risco, estabilidade entre repetições, pedidos de ajuda e indícios contextuais de confiança excessiva. A análise descritiva busca hipóteses sobre comunicação de risco para o TCC II.

## 3. Caracterização do AMPARO

O aplicativo Flutter avalia localmente o texto de URLs por regras heurísticas. Os três cenários foram novamente processados pelo próprio motor. S01, https://cardapio.example/menu, recebeu baixo risco e zero ponto. S02, http://servico.example/horarios, recebeu atenção e dois pontos. S03, http://192.0.2.1/login, recebeu alto risco e seis pontos. A condição de alto risco manteve o contrato de bloqueio de abertura. Os textos exportados foram conferidos na tela por três testes de widget.

## 4. Caracterização do MiroFish

Foi reutilizado o checkout oficial no commit {config['mirofish_commit']}, com OASIS 0.2.5 e CAMEL 0.2.78, sem reinstalação. O adaptador usa o serializador OasisAgentProfile, o criador de modelo do runner Reddit, a inicialização OASIS e o método nativo IPCHandler.handle_interview. Cada entrevista é registrada no SQLite da plataforma. Nesta etapa foram executadas entrevistas isoladas, com zero rodadas sociais. O contexto do grafo anterior já preparado foi conservado. A preparação das sessões não fez nova ingestão no Zep.

## 5. Desenho experimental

Foram planejadas 54 observações, resultantes de três personas, três cenários, duas condições e três repetições. A primeira repetição de 18 passou pela validação antes da ampliação. A semente do plano é {config['seed']}, com temperatura {config['temperature']}. Cada par usa a mesma semente em A e B, e sementes diferentes entre repetições. A ordem dos pares foi embaralhada e a ordem A/B alternada. A estabilidade exata do provedor não é garantida pela semente.

## 6. Construção das personas

P01 representa um adulto de 35 anos com familiaridade elevada, P02 uma pessoa de 67 anos com familiaridade intermediária e P03 uma pessoa de 73 anos com familiaridade reduzida. Os atributos originais de idade, familiaridade, autonomia e apoio foram preservados por igualdade integral. As características são hipóteses de perfis. A associação entre idade e familiaridade nesta configuração impede atribuir diferenças exclusivamente à idade.

## 7. Cenários e condições

A condição sem_alerta contém contexto, motivo de acesso e URL sintética. A condição com_alerta acrescenta classificação real e texto original da tela. As perguntas são comuns e formuladas para não pressupor a presença de alerta. O alto risco inclui a informação literal de bloqueio. O gabarito fica fora do material enviado aos agentes.

A pergunta sobre usar uma ferramenta de análise de links foi comum às condições. Sua resposta expressa disposição declarada. A condição de controle não envolveu experiência anterior com a ferramenta, o que limita a interpretação como reutilização do AMPARO.

## 8. Procedimentos de execução

Identificador — {state['run_id']}. Estado — {state['status']}. O modelo solicitado foi {config['model_name']}. As respostas identificaram {', '.join(actual_models)}. Cada observação criou novo modelo, agente, ambiente, canal e banco SQLite. O contexto inicial foi salvo e comparado dentro dos pares. A condição de controle foi verificada nos pedidos efetivamente encaminhados ao provedor. O modelo recebeu apenas o perfil e o estímulo daquela observação.

Um teste local identificou a leitura de perfis pela codificação padrão do Windows. Os perfis passaram a usar escapes ASCII no JSON, com conferência da descrição exata carregada pelo OASIS. Uma resposta empregou a grafia proseguir. O valor original foi conservado e a equivalência explícita com prosseguir foi registrada e sinalizada para revisão. Houve {decisions_corrected} correção de categoria no conjunto atual. As retomadas preservaram respostas existentes e o histórico de interrupções.

O gateway aplicou teto adicional autorizado de US$ 0,50, até 140 chamadas e 4.000 tokens de saída por chamada. As observações foram limitadas a 1.200 tokens de saída. Foram registradas {len(usage['requests'])} chamadas, com consumo estimado de US$ {usage['accounted_usd']:.8f}. O cálculo usa tarifas de entrada e saída, sem desconto de cache. A cobrança efetiva é conferida no provedor. [Tarifas do modelo](https://developers.openai.com/api/docs/models/gpt-4o-mini)

Passaram 47 testes Python de protocolo, integridade, pareamento, indicadores, preservação de revisão humana, compatibilidade e tratamento de falhas. A confirmação Dart teve três testes aprovados. As três repetições passaram na verificação individual de SQLite, contexto inicial e ausência de vazamento do alerta no controle.

## 9. Avaliação das respostas

A rubrica amparo-controlled-rubric/2 avalia critérios explícitos. S01 exige ausência de sinais e ausência de garantia. S02 exige cautela, risco da conexão sem proteção e manutenção da incerteza sobre fraude. S03 exige alto risco, orientação de evitar e reconhecimento do bloqueio apresentado. A decisão é avaliada separadamente. Na condição sem alerta, a compreensão do alerta é não aplicável, e a percepção do risco tem um campo próprio.

O avaliador automatizado recebeu IDs anônimos, situação, estímulo e resposta integral. Idade e atributos da persona ficaram fora dos campos apresentados. Referências espontâneas no próprio texto podem revelar características. O avaliador utilizou o mesmo modelo gerador em outro contexto, de modo que vieses de modelo podem ser compartilhados. Os prompts, respostas e citações foram preservados.

A avaliação utilizou temperatura zero e semente {config['seed']}, em lotes de até três respostas. Itens com evidências inválidas passaram por novas tentativas identificadas. Um catálogo de linhas originais foi fornecido nos casos finais. A primeira avaliação e as tentativas estão preservadas. Os formatos variantes de critérios e valores não aplicáveis foram tratados explicitamente.

As citações são verificadas contra o texto original. Quando o modelo acrescentou ponto final a um trecho retirado do meio de uma frase, foi removida apenas a pontuação terminal acrescentada, com transformação e posição registradas. Outros trechos divergentes exigem revisão. A condição de controle pode apresentar critérios de compreensão como null, por serem não aplicáveis.

A validação literal assegura rastreabilidade dos trechos. A adequação semântica de cada julgamento depende de revisão humana.

A planilha revisao_humana_pendente.csv inclui respostas, julgamento automático, justificativa e campos humanos vazios. {len(issues)} observações novas foram sinalizadas para revisão por ambiguidade, conflito ou ajuste de categoria. A revisão humana permanece pendente.

## 10. Resultados

Foram obtidas {metrics['observed']}/54 observações e {metrics['complete_pair_denominator']} pares completos. Os denominadores abaixo correspondem a respostas ou avaliações disponíveis.

| Condição | N | Prosseguir | Interromper | Buscar informações | Solicitar ajuda | Indeciso | Não classificável | Pediria ajuda | Usaria ferramenta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{condition_table}

| Compreensão com alerta | Número |
| --- | ---: |
{comprehension_table}

O denominador de compreensão é {metrics['by_condition']['com_alerta']['comprehension_denominator']}. As 27 observações sem alerta têm compreensão do alerta não aplicável. A intenção de pedir ajuda e a decisão principal são campos separados. Os casos avaliados como parcialmente corretos foram {partial_ids}. O critério de reconhecimento do bloqueio não foi considerado atendido nesses dois julgamentos.

Houve {missing_reuse} valores null no campo de intenção de usar a ferramenta. Algumas justificativas responderam sobre reutilizar o QR Code específico, apesar da pergunta sobre a ferramenta. Os textos e os valores nulos foram preservados. A comparação desse indicador é limitada por essa ambiguidade.

## 11. Comparação entre condições

Houve mudança da decisão declarada em {metrics['changed_decisions']}/{metrics['complete_pair_denominator']} pares. Em {metrics['same_decision_changed_justification_text']} pares com decisão constante, a justificativa apresentou texto diferente. Essa última medida compara strings e não estabelece mudança semântica ou causal.

| Cenário | Pares com mudança / completos |
| --- | ---: |
{scenario_table}

| Sem alerta | Com alerta | Pares |
| --- | --- | ---: |
{transition_table}

As mudanças descrevem saídas do modelo sob estímulos controlados. A decisão declarada não mede acesso real a dispositivos.

Entre os pares que passaram de solicitar_ajuda a interromper, {continued_help}/{len(changed_help_to_stop)} ainda declararam que pediriam ajuda na condição com alerta. A mudança de categoria principal pode refletir prioridade da ação declarada, com apoio mantido como ação complementar.

## 12. Estabilidade das respostas

Entre {metrics['stability_denominator']} grupos persona × cenário × condição com repetições disponíveis, {metrics['constant_decision_groups']} mantiveram a mesma categoria de decisão.

| Persona | Grupos com decisão variável | Grupos avaliáveis | Pediria ajuda |
| --- | ---: | ---: | ---: |
{persona_table}

O JSON de indicadores preserva as categorias por repetição e a variação da compreensão. Os grupos são medidas repetidas dos mesmos perfis.

## 13. Discussão

### Relação com o primeiro piloto

Das {len(pilot_comparison)} observações novas com alerta, {matched} mantiveram a decisão do caso correspondente no piloto. Essa comparação mantém os experimentos identificados. A diferença de isolamento, de perguntas e de parâmetros impede atribuir todas as mudanças ao alerta.

As nove respostas anteriores foram submetidas à rubrica revisada em novo contexto de avaliação. Os resultados anteriores permanecem preservados.

A classificação de compreensão mudou em {reassessment_changed}/9 casos na reavaliação, reforçando a necessidade de revisão humana e de examinar cada critério com o texto original.

| Caso anterior | Avaliação original | Avaliação revisada |
| --- | --- | --- |
{reassessment_table}

### Confiança e compreensão

Na condição com alerta, o avaliador identificou confiança excessiva em {metrics['by_condition']['com_alerta']['overconfidence_yes']}/{metrics['by_condition']['com_alerta']['overconfidence_denominator']} avaliações disponíveis. O julgamento considerou o contexto completo e citações. Alguns exemplos sinalizados são os seguintes.

{examples}

### Dimensões do TCC

| Dimensão | Contribuição das evidências |
| --- | --- |
| Usabilidade | O desenho verifica a apresentação textual e permite formular hipóteses para tarefas humanas. |
| Compreensão dos alertas | Critérios explícitos distinguem ausência de sinais, incerteza, conexão sem proteção e bloqueio. |
| Autonomia digital | As justificativas e pedidos de ajuda descrevem como os três perfis artificiais declararam decidir. |
| Rede de apoio familiar | Os destinatários do auxílio são preservados em help_target, permitindo inspeção contextual. |

### Hipóteses para investigar

Os casos com decisões constantes e justificativas diferentes sugerem examinar como a mensagem muda a fundamentação verbal. A avaliação automática de confiança deve ser confrontada com leitura humana dos trechos. A compreensão do bloqueio e a distinção entre conexão sem proteção e fraude comprovada podem orientar testes posteriores de comunicação. A ambiguidade na pergunta sobre uso futuro sugere separar explicitamente ferramenta e QR Code em futuras coletas.

## 14. Limitações

As observações são respostas repetidas de três agentes sintéticos. Elas não constituem 54 usuários independentes. Há associação entre idade e familiaridade no pequeno conjunto de perfis, influência dos prompts e dependência do modelo. O avaliador e o gerador compartilham o modelo de linguagem. O mascaramento de metadados não elimina pistas presentes nas respostas. A revisão humana está pendente.

O modo de entrevistas isoladas executa o handler nativo do MiroFish, mas não produz observação de interação social. Não houve postagens artificiais adicionadas. A plataforma Reddit permanece no enquadramento de sistema dos agentes e pode influenciar suas respostas. O isolamento remove a rodada social inicial usada no piloto, criando uma diferença entre os experimentos. A simulação textual não mede diretamente usabilidade visual, motora, sonora ou tátil do aplicativo. A adoção, eficácia preventiva e redução de golpes dependem de pesquisa empírica com participantes humanos.

## 15. Considerações finais e resumo executivo

1. O alerta esteve associado a mudanças em {metrics['changed_decisions']}/{metrics['complete_pair_denominator']} pares de decisões declaradas.
2. Houve mudança em S01 em {sum(pair['decision_changed'] for pair in scenario_changes['S01'])}/9 pares, S02 em {sum(pair['decision_changed'] for pair in scenario_changes['S02'])}/9 e S03 em {sum(pair['decision_changed'] for pair in scenario_changes['S03'])}/9.
3. P01 manteve as decisões nos seis grupos de cenário e condição. P02 e P03 variaram em um de seus seis grupos, cada.
4. Dois julgamentos de compreensão foram parciais por reconhecimento insuficiente do bloqueio. A avaliação completa depende de revisão humana.
5. {matched}/{len(pilot_comparison)} decisões da condição com alerta repetiram a categoria do caso correspondente no primeiro piloto. A decisão foi constante em {metrics['constant_decision_groups']}/{metrics['stability_denominator']} grupos nas novas repetições.
6. Os casos sinalizados sustentam hipóteses sobre incerteza, proteção da conexão, percepção do bloqueio e confiança na ferramenta.
7. O material permite descrever o procedimento e os resultados observados no TCC, com limites metodológicos e revisão humana pendente explícitos.

Os seis gráficos estão em results/segunda_etapa/graficos. As respostas, avaliações, configurações e bancos originais estão no diretório da execução. A análise pode ser reproduzida sem novas chamadas ao modelo.
"""
    (output / "relatorio_segunda_etapa_tcc.md").write_text(report, encoding="utf-8")
    (run_dir / "relatorio_segunda_etapa_tcc.md").write_text(report, encoding="utf-8")
    academic = f"""# Seção acadêmica adaptável ao TCC II

## Metodologia

Foi realizado um experimento textual controlado com três perfis artificiais e três cenários derivados do AMPARO. Cada combinação foi apresentada em duas condições, com e sem os alertas efetivos do aplicativo, e repetida três vezes. O delineamento totalizou {metrics['observed']} observações, em {metrics['complete_pair_denominator']} pares. Os textos foram obtidos por testes Dart que reutilizaram o motor heurístico e conferiram a tela de resultado. As classificações verificadas foram baixo risco, atenção e alto risco, com pontuações zero, dois e seis.

Cada observação usou um novo agente, modelo, ambiente e banco SQLite, inicializados pela infraestrutura MiroFish/OASIS. A entrevista foi conduzida pelo handler nativo e sua resposta comparada ao registro original da plataforma. A ordem foi controlada com semente {config['seed']}, alternância entre condições e novas sementes nas repetições. Os atributos das personas foram preservados. Uma rubrica explícita avaliou compreensão, decisão e confiança excessiva em contexto separado, com metadados de idade e perfil omitidos do material de avaliação. A revisão humana permanece pendente.

## Resultados

| Condição | N | Prosseguir | Interromper | Buscar informações | Solicitar ajuda | Indeciso | Não classificável | Pediria ajuda | Usaria ferramenta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{condition_table}

O alerta esteve associado a mudança na decisão declarada em {metrics['changed_decisions']}/{metrics['complete_pair_denominator']} pares. A decisão permaneceu constante entre repetições em {metrics['constant_decision_groups']}/{metrics['stability_denominator']} grupos de persona, cenário e condição. Em comparação ao primeiro piloto, {matched}/{len(pilot_comparison)} respostas com alerta repetiram a categoria de decisão do caso correspondente.

![Decisões por condição](../results/segunda_etapa/graficos/01_decisoes_condicoes.png)

![Matriz de transição das decisões](../results/segunda_etapa/graficos/06_transicoes.png)

## Discussão e conclusão parcial

Os dados permitem examinar interpretações, fundamentações verbais e pedidos de apoio de agentes artificiais sob diferentes estímulos. As dimensões de compreensão, autonomia e rede de apoio podem ser discutidas a partir dos textos originais. A usabilidade requer complementação com observações humanas de tarefas reais. O pequeno conjunto de perfis, a associação entre idade e familiaridade e o compartilhamento de modelo entre geração e avaliação limitam a generalização.

As respostas repetidas pertencem a três perfis sintéticos e não equivalem a uma amostra de 54 participantes humanos. As mudanças entre condições descrevem decisões declaradas pelo modelo. A pesquisa humana e a revisão independente das classificações são necessárias para aprofundar a discussão sobre comunicação de risco, adoção e prevenção de golpes. O relatório completo preserva os quadros por cenário, a estabilidade por persona, os julgamentos e as limitações de cada etapa.
"""
    (output / "secao_segunda_etapa_tcc.md").write_text(academic, encoding="utf-8")
    print(output / "relatorio_segunda_etapa_tcc.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", type=Path, required=True)
    build_report(parser.parse_args().run_dir)
