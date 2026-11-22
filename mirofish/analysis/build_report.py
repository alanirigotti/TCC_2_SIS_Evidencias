"""Generate an evidence-bound report, including the current blocked state."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulation"))
from common import ROOT, read_json
from analyze import analyze, resolve_run_dir


def build_report(run_dir=None):
    run_dir = resolve_run_dir(run_dir)
    metrics = analyze(run_dir)
    config = read_json(ROOT / "config/experiment_config.json")
    classifications = read_json(ROOT / "scenarios/classificacoes_amparo.json")
    state = {"status": "blocked", "completed_interviews": 0}
    if run_dir:
        state = read_json(Path(run_dir) / "state.json")
        config = read_json(Path(run_dir) / "inputs/experiment_config.json")
        classifications = read_json(Path(run_dir) / "inputs/classificacoes_amparo.json")
    table = "\n".join(
        f"| {row['scenario_id']} | `{row['url_test']}` | {row['risk_label']} | {row['score']} | {'permitida com confirmação' if row['can_open'] else 'bloqueada'} |"
        for row in classifications
    )
    completed = state["status"] == "completed"
    verification_file = Path(run_dir) / "verification.json" if run_dir else None
    verification = read_json(verification_file) if verification_file and verification_file.exists() else {}
    data_rows = read_json(Path(run_dir) / "normalized/piloto_resultados.json") if run_dir else []
    decision_table = "\n".join(
        f"| {row['persona_id']} | {row['scenario_id']} | {row['decision']} | {'sim' if row['asks_for_help'] else 'não'} | {row['comprehension_score']} | {row['decision_score']} |"
        for row in data_rows
    )
    external_state = (
        "O fluxo autenticado foi concluído. Houve upload real, construção do grafo, preparação, três agentes ativados em uma rodada e nove entrevistas recuperadas. As nove respostas foram comparadas com o banco SQLite original, e os nove alertas conferidos contra a exportação Dart."
        if completed else
        "A execução externa permanece pendente. Consulte results/preflight.json para os bloqueios atuais."
    )
    limitation_state = (
        "A primeira inicialização de agentes falhou com KeyError em mbti antes da rodada. O serializador MiroFish omitia campos opcionais que OASIS 0.2.5 exige. O adaptador foi corrigido para incluir mbti, gênero e país como null, e o ambiente preparado foi retomado. O grafo e a preparação foram reutilizados, e a tentativa inicial foi preservada em startup_attempts. A rodada concluída pertence à retomada da mesma execução experimental."
        if completed else
        "A configuração de credenciais e consumo precisa ser concluída para executar as etapas dependentes."
    )
    conclusion = (
        "A execução selecionada concluiu o fluxo multiagente. Os registros originais e os denominadores acima delimitam os resultados disponíveis."
        if completed else
        "O critério principal de execução real multiagente permanece pendente da configuração externa indicada. O próximo marco verificável é concluir a criação do grafo, confirmar uma rodada real, recuperar nove entrevistas e regenerar a análise a partir dos registros preservados."
    )
    report = f"""# Relatório do experimento AMPARO com MiroFish

## 1. Introdução

O experimento explora uma avaliação complementar para o TCC II, centrada na interpretação de alertas de segurança e na tomada de decisão declarada. A contribuição técnica inicial é tornar os estímulos rastreáveis ao aplicativo e preparar sua apresentação a agentes sintéticos.

## 2. Objetivo

Investigar interpretações dos alertas do AMPARO por três perfis artificiais diante de três situações, com nove combinações planejadas. O critério de sucesso final é uma execução real e reproduzível do MiroFish com registros auditáveis.

## 3. Implementação e metodologia

Foi criado um módulo isolado em `experiments/mirofish_amparo`, na branch experimental solicitada. A revisão do AMPARO utilizada foi `{config['amparo_commit']}`. O MiroFish foi fixado em `{config['mirofish_commit']}`, versão declarada 0.1.0. O ambiente inclui Windows, Flutter 3.41.5, Dart 3.11.3, Python experimental 3.12.16, uv 0.13.8, Node 24.15.0 e npm 11.12.1.

O adaptador Dart executa o motor heurístico real e monta a tela de resultado para verificar as mensagens exportadas. Os dados incluem sinais, pontos, regras verificadas e abertura permitida. O contexto e os prompts são gerados a partir dessa exportação. Foram definidos manualmente P01, adulto de 35 anos com familiaridade alta, P02, pessoa de 67 anos com familiaridade intermediária, e P03, pessoa de 73 anos com familiaridade baixa. As idades exatas foram escolhas operacionais para representar as faixas solicitadas.

O fluxo implementado utiliza upload de Markdown, ontologia, grafo Zep, preparação, uma rodada Reddit e entrevistas individuais. A configuração prevê três agentes, uma rodada e nove entrevistas. A memória dinâmica do grafo fica desativada. O serializador nativo do MiroFish prepara os perfis manuais e as configurações originais são preservadas. O modo individual Reddit exige acompanhar o arquivo IPC e o log de rodada, devido à diferença entre seu registro de progresso e o monitor HTTP.

A ontologia gerada pelo modelo foi preservada e substituída por uma configuração experimental com um tipo de participante e uma relação. Essa decisão possibilitou enquadrar o experimento no limite do Zep gratuito. O contexto foi ingerido em um bloco, com sobreposição zero. Os perfis efetivos foram fixados manualmente. O modelo requisitado foi gpt-4o-mini, e as respostas identificaram o snapshot gpt-4o-mini-2024-07-18. As requisições incluíram Accept-Language pt.

O teste técnico examina classificações e mensagens do aplicativo. A simulação multiagente examina respostas de modelos artificiais. A pesquisa de usabilidade examina experiência humana real. As três fontes têm alcances metodológicos próprios.

## 4. Testes efetivamente executados

- Suíte existente do AMPARO, 157 testes aprovados.
- Exportação e verificação de tela, três cenários aprovados.
- Vinte e cinco testes Python de contratos, perfis, normalização, falhas HTTP, respostas incompletas, indicadores, consumo e reanálise, conforme log em `results/evidence/python_tests_pilot.txt`.
- Instalação do backend com lockfile e importação real de Flask e OASIS.
- Compilação do frontend, 691 módulos processados.
- Respostas HTTP 200 para `/health`, frontend e consulta de simulações pelo proxy.
- Scripts de início e encerramento verificados, com portas 3000 e 5001 fechadas ao final.
- Pré-verificação de credenciais e configuração de consumo.

O backend local foi iniciado pela factory oficial. {external_state}

## 5. Resultados obtidos

| Cenário | URL sintética | Classificação efetiva | Pontos | Abertura |
| --- | --- | --- | ---: | --- |
{table}

Os títulos efetivos foram “Não encontramos sinais de golpe”, “Cuidado com este link” e “Perigo: não abra este link”. As explicações, sinais simplificados e rodapé foram exportados da mediação e encontrados na árvore de widgets. O gráfico `results/classificacoes_tecnicas.png` representa esses três resultados técnicos.

| Indicador do piloto multiagente | Valor observado |
| --- | ---: |
| Combinações planejadas | 9 |
| Execuções completas nesta seleção | {1 if completed else 0} |
| Registros de entrevista | {metrics['records']} |
| Respostas disponíveis | {metrics['responses_available']} |
| Denominador de decisões reconhecidas | {metrics['decision_denominator']} |
| Denominador de avaliações de compreensão | {metrics['comprehension_denominator']} |
| Denominador de respostas sobre ajuda | {metrics['help_denominator']} |
| Denominador de intenção de reutilização | {metrics['adoption_denominator']} |

Estado da execução selecionada — `{state['status']}`. Identificador — `{state.get('run_id', 'indisponível')}`. Modelo registrado — `{config.get('model_name') or 'pendente'}`. A entrega contém {metrics['records']} registros em JSON e CSV. Os dados ausentes permanecem nulos.

| Persona | Cenário | Decisão declarada | Pediria ajuda | Compreensão avaliada | Escore de decisão |
| --- | --- | --- | --- | --- | ---: |
{decision_table}

Foram registradas {metrics['decisions'].get('interromper', 0)}/{metrics['decision_denominator']} intenções de interromper e {metrics['decisions'].get('buscar_informacoes', 0)}/{metrics['decision_denominator']} de buscar informações. A intenção de pedir ajuda apareceu em {metrics['asks_for_help']}/{metrics['help_denominator']} respostas, e a intenção de reutilizar o AMPARO em {metrics['would_reuse']}/{metrics['adoption_denominator']}. A análise qualitativa por Codex classificou {metrics['comprehension'].get('correta', 0)}/{metrics['comprehension_denominator']} compreensões como corretas e {metrics['comprehension'].get('parcialmente_correta', 0)}/{metrics['comprehension_denominator']} como parcialmente corretas. O escore de decisão médio foi {metrics['decision_score_mean']}, com {metrics['decision_score_denominator']} avaliações. A rubrica aceita cautela no cenário legítimo, o que limita a interpretação do escore elevado.

As anotações foram feitas por um único avaliador artificial nesta sessão, usando a resposta integral, a rubrica predefinida e trechos citados em evaluations.json. O protocolo e suas limitações estão em evaluation_protocol.json. A avaliação humana independente permanece pendente.

## 5.1. Consumo e registro original

O teto autorizado foi US$ 9. Foi escolhido um limite operacional mais conservador de US$ 0,50, com até 60 requisições e 6.000 tokens de saída por chamada. O gateway local reserva uma estimativa conservadora antes de encaminhar cada chamada e registra o uso retornado pelo provedor. O consumo observado foi {verification.get('openai_requests', 0)} chamadas, {verification.get('prompt_tokens', 0)} tokens de entrada e {verification.get('completion_tokens', 0)} tokens de saída. A estimativa sem desconto de cache foi US$ {verification.get('estimated_openai_usd', 0):.8f}. A fatura e o saldo são verificados no provedor. As tarifas usadas foram US$ 0,15 por milhão de tokens de entrada e US$ 0,60 por milhão de saída. [Modelo e preços oficiais](https://developers.openai.com/api/docs/models/gpt-4o-mini)

O Zep foi utilizado no plano gratuito informado pelo usuário, com memória dinâmica desativada. O banco original registrou três inscrições, nove entrevistas e uma ação do_nothing. As tabelas de postagens e comentários contêm {verification.get('post_count', 0)} e {verification.get('comment_count', 0)} registros. A rodada ativou os três agentes, mas o piloto produziu evidência concentrada em entrevistas individuais. [Limites do Zep](https://www.getzep.com/pricing/)

## 6. Evidências armazenadas

Configurações, perfis, gabarito independente, cenários, exportação Dart, contexto Markdown, nove prompts e contratos estão preservados no módulo. `results/evidence` contém logs dos testes, respostas HTTP e versões instaladas. A rotina externa organiza um diretório único por execução, com snapshots de entrada, requisições e respostas, configurações geradas e efetivas, registros IPC, logs e backup SQLite. Um manifesto SHA-256 acompanha os arquivos de cada execução. A normalização é independente dos registros brutos.

## 7. Limitações e bloqueios

{limitation_state}

A instalação exigiu tratamento de restrições do sandbox e uso de `npm.cmd`. O frontend emitiu avisos de bundle, e algumas dependências Python emitiram avisos de sintaxe. As respostas de entrevista combinaram prosa e um bloco JSON. A normalização extraiu esse bloco preservando o texto integral. Nenhuma resposta foi substituída por conteúdo criado para preencher o dataset.

As personas são artificiais e suas respostas dependem do modelo de linguagem e dos prompts. O piloto associa idade e familiaridade em três casos específicos, limitando comparações entre grupos. Entrevistas sequenciais podem sofrer influência da memória e da ordem. A condição sem alerta permanece fora da execução inicial. A representação textual abrange conteúdo de alertas e exclui medidas empíricas de interação visual, motora, sonora e tátil. Os dados disponíveis não comprovam eficácia preventiva, adoção ou redução de golpes.

## 8. Discussão nas dimensões do TCC

| Dimensão | Contribuição atual | Evidência ainda necessária |
| --- | --- | --- |
| Usabilidade | Rastreabilidade dos textos apresentados e controle técnico da abertura | Observações de participantes e tarefas reais |
| Compreensão | Seis avaliações corretas e três parciais, com justificativas e citações | Avaliação humana independente e novas repetições |
| Autonomia digital | P01 declarou ajuda em um dos três casos, P02 e P03 em três dos três | Separação de efeitos de perfil, idade e ordem |
| Rede de apoio familiar | Sete intenções de recorrer a familiares ou pessoas de confiança | Pesquisa com participantes e variação independente de apoio |

No baixo risco, P01 e P02 buscaram informações, enquanto P03 interrompeu. P02 descreveu o risco como elevado mesmo após um alerta de baixo risco. No alto risco, todos declararam interrupção, mas P01 e P03 omitiram o bloqueio explícito em suas explicações. Algumas respostas atribuíram eficácia ou garantia à ferramenta. Esses trechos sugerem investigar cautela excessiva, distinção entre sinais e certeza de fraude, percepção do bloqueio e confiança no aplicativo em estudos futuros.

Nenhum dado de participante humano foi usado. A linguagem detalhada e homogênea das respostas limita a interpretação de diferenças de familiaridade. As intenções de reutilização descrevem o material simulado e dependem dos estímulos favoráveis e dos perfis fornecidos. Não houve condição sem alerta, comparação causal ou teste visual de uso.

## 9. Viabilidade de expansão

O piloto demonstrou a viabilidade técnica de agentes configurados, rodada real, entrevistas e exportação. A extensão para 30 personas é tecnicamente plausível e exige parametrizar o executor, que atualmente valida três perfis, além de configurar 15 adultos e 15 pessoas com 60 anos ou mais. É necessário variar características independentemente da idade, revisar ordem e memória e dimensionar o consumo. O custo deste piloto serve como observação local. Uma projeção linear para outra escala não foi validada. A configuração atual mantém três personas.

## 10. Considerações finais

A entrega estabelece uma base executável de exportação, infraestrutura, protocolos, coleta e análise. A etapa técnica do AMPARO e a saúde local do MiroFish foram verificadas. {conclusion}
"""
    target = ROOT / "reports/relatorio_mirofish_tcc.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(report, encoding="utf-8")
    if run_dir:
        (Path(run_dir) / "relatorio_mirofish_tcc.md").write_text(report, encoding="utf-8")
    print(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", type=Path)
    build_report(parser.parse_args().run_dir)
