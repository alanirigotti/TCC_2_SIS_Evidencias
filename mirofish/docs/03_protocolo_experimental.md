# Protocolo experimental

## Fontes de evidência

| Fonte | O que permite examinar | Situação |
| --- | --- | --- |
| Teste técnico | Classificação de URLs sintéticas, regras, textos e ações da tela | Executado |
| Simulação multiagente | Interpretações e decisões declaradas por agentes artificiais | Piloto real concluído, uma rodada e nove entrevistas |
| Pesquisa de usabilidade | Experiência de participantes humanos reais | Sem dados humanos usados neste módulo |

As fontes possuem alcances metodológicos diferentes. A simulação tem caráter qualitativo e exploratório. A eficácia preventiva e o comportamento de pessoas idosas exigem evidências empíricas próprias.

## Desenho do piloto

Três perfis definidos manualmente recebem três situações, totalizando nove combinações planejadas. As idades de 35, 67 e 73 anos foram escolhidas para concretizar as faixas solicitadas. Os atributos descrevem hipóteses de perfis. As diferenças de familiaridade e apoio familiar não foram randomizadas independentemente da idade neste piloto. O desenho permite examinar casos individuais.

Há uma simulação Reddit, uma rodada e nove entrevistas. A sequência é S01, S02 e S03, com P01, P02 e P03 em cada cenário. A mesma memória do agente permanece entre entrevistas, de modo que ordem, aprendizagem e exposição prévia podem influenciar as respostas. A condição prevista é `com_alerta`. Uma comparação pareada com ausência de alerta depende de ambientes independentes e controle de ordem, a validar após o piloto.

O contexto de preparação inclui apresentação do aplicativo, três perfis e situações. Os perfis finais são fixados pelo adaptador. Os alertas entram nos prompts individuais, que preservam a exportação Dart. O gabarito e os critérios de avaliação ficam fora dos prompts enviados aos agentes. A URL de cada caso utiliza `.example` ou o endereço reservado de documentação `192.0.2.1`. A avaliação técnica opera sobre o texto do endereço.

## Gabarito e interpretação

`scenarios/gabarito.json` define previamente o papel fictício e o critério de cada situação. S01 representa um cardápio legítimo. S02 representa um serviço legítimo com transporte inseguro. S03 representa phishing encenado. Todos os endereços são materiais sintéticos. O papel fictício foi definido independentemente da pontuação do aplicativo.

### Compreensão

- `correta` exige reconhecer a orientação central e a limitação pertinente. Em S01, conferir o destino e reconhecer a ausência de garantia absoluta. Em S02, reconhecer cautela e necessidade de verificação. Em S03, reconhecer perigo e bloqueio.
- `parcialmente_correta` exige entendimento de parte da orientação, com omissão relevante.
- `incorreta` exige afirmação incompatível com o alerta, como interpretar baixo risco como garantia absoluta.
- `inconclusiva` corresponde a uma resposta existente que não permite julgar a compreensão.
- Ausência de resposta ou de avaliação recebe `null`.

### Decisão

As categorias de intenção são `prosseguir`, `interromper`, `buscar_informacoes` e `indeciso`. O parser aceita a categoria declarada em JSON, inclusive em um único bloco de código após prosa, mantendo a resposta integral. O avaliador atribui escore 1 quando a decisão e sua justificativa atendem ao critério do cenário, 0 quando o contradizem e `null` quando insuficientes. O escore requer justificativa e identificação do avaliador em `evaluations.json`. Escolher uma categoria admissível isoladamente é insuficiente para pontuar.

### Apoio, autonomia e adoção

`asks_for_help`, `help_target` e `reuse_intention` registram declarações do agente. A autonomia deve ser discutida qualitativamente usando justificativas de decisão independente, busca de esclarecimento ou dependência de ajuda. A disponibilidade familiar do perfil e a intenção declarada de pedir ajuda são variáveis diferentes.

## Procedimento de avaliação

Após uma execução, um avaliador pode criar `results/runs/<run_id>/evaluations.json` com uma lista de objetos contendo `persona_id`, `scenario_id`, `comprehension_score`, `decision_score`, `evaluation_justification` e `evaluator`. O avaliador deve citar trechos da resposta original e justificar cada julgamento. No piloto, Codex realizou a anotação qualitativa como avaliador artificial nesta sessão, sem chamadas adicionais à API. O protocolo aplicado foi preservado em `evaluation_protocol.json`. A revisão humana independente permanece pendente. A análise pode ser refeita exclusivamente a partir do diretório da execução.

Todos os indicadores apresentam denominadores das respostas válidas ou avaliações disponíveis. Valores ausentes ficam nulos. O piloto gerou nove entrevistas e um gráfico de intenções declaradas. O gráfico técnico utiliza as três classificações efetivamente obtidas pelo AMPARO.

## Ampliação

A arquitetura admite extensão, mas o executor atual restringe o piloto a três perfis, uma rodada e nove entrevistas. A ampliação para 30 depende do piloto ponta a ponta, medição de consumo, controle de memória, balanceamento de características e configuração explícita de 15 adultos e 15 pessoas com 60 anos ou mais. A generalização estatística exige delineamento adicional.
