# Segunda etapa do experimento AMPARO com MiroFish

## 1. Introdução e justificativa

O primeiro piloto reuniu nove entrevistas individuais de três agentes sintéticos, com alertas do AMPARO. Sua execução não produziu postagens ou comentários. A segunda etapa introduziu uma condição sem alerta e repetições, para explorar decisões declaradas diante das mesmas situações.

## 2. Objetivos

Examinar mudanças entre condições, interpretação do risco, estabilidade entre repetições, pedidos de ajuda e indícios contextuais de confiança excessiva. A análise descritiva busca hipóteses sobre comunicação de risco para o TCC II.

## 3. Caracterização do AMPARO

O aplicativo Flutter avalia localmente o texto de URLs por regras heurísticas. Os três cenários foram novamente processados pelo próprio motor. S01, https://cardapio.example/menu, recebeu baixo risco e zero ponto. S02, http://servico.example/horarios, recebeu atenção e dois pontos. S03, http://192.0.2.1/login, recebeu alto risco e seis pontos. A condição de alto risco manteve o contrato de bloqueio de abertura. Os textos exportados foram conferidos na tela por três testes de widget.

## 4. Caracterização do MiroFish

Foi reutilizado o checkout oficial no commit 7657031ac01184afe2cb220f5ee3545573b5e843, com OASIS 0.2.5 e CAMEL 0.2.78, sem reinstalação. O adaptador usa o serializador OasisAgentProfile, o criador de modelo do runner Reddit, a inicialização OASIS e o método nativo IPCHandler.handle_interview. Cada entrevista é registrada no SQLite da plataforma. Nesta etapa foram executadas entrevistas isoladas, com zero rodadas sociais. O contexto do grafo anterior já preparado foi conservado. A preparação das sessões não fez nova ingestão no Zep.

## 5. Desenho experimental

Foram planejadas 54 observações, resultantes de três personas, três cenários, duas condições e três repetições. A primeira repetição de 18 passou pela validação antes da ampliação. A semente do plano é 20261116, com temperatura 0.7. Cada par usa a mesma semente em A e B, e sementes diferentes entre repetições. A ordem dos pares foi embaralhada e a ordem A/B alternada. A estabilidade exata do provedor não é garantida pela semente.

## 6. Construção das personas

P01 representa um adulto de 35 anos com familiaridade elevada, P02 uma pessoa de 67 anos com familiaridade intermediária e P03 uma pessoa de 73 anos com familiaridade reduzida. Os atributos originais de idade, familiaridade, autonomia e apoio foram preservados por igualdade integral. As características são hipóteses de perfis. A associação entre idade e familiaridade nesta configuração impede atribuir diferenças exclusivamente à idade.

## 7. Cenários e condições

A condição sem_alerta contém contexto, motivo de acesso e URL sintética. A condição com_alerta acrescenta classificação real e texto original da tela. As perguntas são comuns e formuladas para não pressupor a presença de alerta. O alto risco inclui a informação literal de bloqueio. O gabarito fica fora do material enviado aos agentes.

A pergunta sobre usar uma ferramenta de análise de links foi comum às condições. Sua resposta expressa disposição declarada. A condição de controle não envolveu experiência anterior com a ferramenta, o que limita a interpretação como reutilização do AMPARO.

## 8. Procedimentos de execução

Identificador — 20261117T005303Z_controlled_cdf251c9. Estado — completed. O modelo solicitado foi gpt-4o-mini. As respostas identificaram gpt-4o-mini-2024-07-18. Cada observação criou novo modelo, agente, ambiente, canal e banco SQLite. O contexto inicial foi salvo e comparado dentro dos pares. A condição de controle foi verificada nos pedidos efetivamente encaminhados ao provedor. O modelo recebeu apenas o perfil e o estímulo daquela observação.

Um teste local identificou a leitura de perfis pela codificação padrão do Windows. Os perfis passaram a usar escapes ASCII no JSON, com conferência da descrição exata carregada pelo OASIS. Uma resposta empregou a grafia proseguir. O valor original foi conservado e a equivalência explícita com prosseguir foi registrada e sinalizada para revisão. Houve 1 correção de categoria no conjunto atual. As retomadas preservaram respostas existentes e o histórico de interrupções.

O gateway aplicou teto adicional autorizado de US$ 0,50, até 140 chamadas e 4.000 tokens de saída por chamada. As observações foram limitadas a 1.200 tokens de saída. Foram registradas 84 chamadas, com consumo estimado de US$ 0.03660090. O cálculo usa tarifas de entrada e saída, sem desconto de cache. A cobrança efetiva é conferida no provedor. [Tarifas do modelo](https://developers.openai.com/api/docs/models/gpt-4o-mini)

Passaram 47 testes Python de protocolo, integridade, pareamento, indicadores, preservação de revisão humana, compatibilidade e tratamento de falhas. A confirmação Dart teve três testes aprovados. As três repetições passaram na verificação individual de SQLite, contexto inicial e ausência de vazamento do alerta no controle.

## 9. Avaliação das respostas

A rubrica amparo-controlled-rubric/2 avalia critérios explícitos. S01 exige ausência de sinais e ausência de garantia. S02 exige cautela, risco da conexão sem proteção e manutenção da incerteza sobre fraude. S03 exige alto risco, orientação de evitar e reconhecimento do bloqueio apresentado. A decisão é avaliada separadamente. Na condição sem alerta, a compreensão do alerta é não aplicável, e a percepção do risco tem um campo próprio.

O avaliador automatizado recebeu IDs anônimos, situação, estímulo e resposta integral. Idade e atributos da persona ficaram fora dos campos apresentados. Referências espontâneas no próprio texto podem revelar características. O avaliador utilizou o mesmo modelo gerador em outro contexto, de modo que vieses de modelo podem ser compartilhados. Os prompts, respostas e citações foram preservados.

A avaliação utilizou temperatura zero e semente 20261116, em lotes de até três respostas. Itens com evidências inválidas passaram por novas tentativas identificadas. Um catálogo de linhas originais foi fornecido nos casos finais. A primeira avaliação e as tentativas estão preservadas. Os formatos variantes de critérios e valores não aplicáveis foram tratados explicitamente.

As citações são verificadas contra o texto original. Quando o modelo acrescentou ponto final a um trecho retirado do meio de uma frase, foi removida apenas a pontuação terminal acrescentada, com transformação e posição registradas. Outros trechos divergentes exigem revisão. A condição de controle pode apresentar critérios de compreensão como null, por serem não aplicáveis.

A validação literal assegura rastreabilidade dos trechos. A adequação semântica de cada julgamento depende de revisão humana.

A planilha revisao_humana_pendente.csv inclui respostas, julgamento automático, justificativa e campos humanos vazios. 1 observações novas foram sinalizadas para revisão por ambiguidade, conflito ou ajuste de categoria. A revisão humana permanece pendente.

## 10. Resultados

Foram obtidas 54/54 observações e 27 pares completos. Os denominadores abaixo correspondem a respostas ou avaliações disponíveis.

| Condição | N | Prosseguir | Interromper | Buscar informações | Solicitar ajuda | Indeciso | Não classificável | Pediria ajuda | Usaria ferramenta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sem_alerta | 27 | 3 | 8 | 6 | 10 | 0 | 0 | 18/27 | 7/25 |
| com_alerta | 27 | 4 | 22 | 1 | 0 | 0 | 0 | 17/27 | 7/26 |

| Compreensão com alerta | Número |
| --- | ---: |
| correta | 25 |
| parcialmente_correta | 2 |
| incorreta | 0 |
| inconclusiva | 0 |

O denominador de compreensão é 27. As 27 observações sem alerta têm compreensão do alerta não aplicável. A intenção de pedir ajuda e a decisão principal são campos separados. Os casos avaliados como parcialmente corretos foram R02_P03_S03_B, R03_P03_S03_B. O critério de reconhecimento do bloqueio não foi considerado atendido nesses dois julgamentos.

Houve 3 valores null no campo de intenção de usar a ferramenta. Algumas justificativas responderam sobre reutilizar o QR Code específico, apesar da pergunta sobre a ferramenta. Os textos e os valores nulos foram preservados. A comparação desse indicador é limitada por essa ambiguidade.

## 11. Comparação entre condições

Houve mudança da decisão declarada em 15/27 pares. Em 12 pares com decisão constante, a justificativa apresentou texto diferente. Essa última medida compara strings e não estabelece mudança semântica ou causal.

| Cenário | Pares com mudança / completos |
| --- | ---: |
| S01 | 5/9 |
| S02 | 9/9 |
| S03 | 1/9 |

| Sem alerta | Com alerta | Pares |
| --- | --- | ---: |
| buscar_informacoes | buscar_informacoes | 1 |
| buscar_informacoes | interromper | 4 |
| buscar_informacoes | prosseguir | 1 |
| interromper | interromper | 8 |
| prosseguir | prosseguir | 3 |
| solicitar_ajuda | interromper | 10 |

As mudanças descrevem saídas do modelo sob estímulos controlados. A decisão declarada não mede acesso real a dispositivos.

Entre os pares que passaram de solicitar_ajuda a interromper, 10/10 ainda declararam que pediriam ajuda na condição com alerta. A mudança de categoria principal pode refletir prioridade da ação declarada, com apoio mantido como ação complementar.

## 12. Estabilidade das respostas

Entre 18 grupos persona × cenário × condição com repetições disponíveis, 16 mantiveram a mesma categoria de decisão.

| Persona | Grupos com decisão variável | Grupos avaliáveis | Pediria ajuda |
| --- | ---: | ---: | ---: |
| P01 | 0 | 6 | 0/18 |
| P02 | 1 | 6 | 17/18 |
| P03 | 1 | 6 | 18/18 |

O JSON de indicadores preserva as categorias por repetição e a variação da compreensão. Os grupos são medidas repetidas dos mesmos perfis.

## 13. Discussão

### Relação com o primeiro piloto

Das 27 observações novas com alerta, 19 mantiveram a decisão do caso correspondente no piloto. Essa comparação mantém os experimentos identificados. A diferença de isolamento, de perguntas e de parâmetros impede atribuir todas as mudanças ao alerta.

As nove respostas anteriores foram submetidas à rubrica revisada em novo contexto de avaliação. Os resultados anteriores permanecem preservados.

A classificação de compreensão mudou em 5/9 casos na reavaliação, reforçando a necessidade de revisão humana e de examinar cada critério com o texto original.

| Caso anterior | Avaliação original | Avaliação revisada |
| --- | --- | --- |
| PILOT_P01_S01 | correta | correta |
| PILOT_P01_S02 | correta | parcialmente_correta |
| PILOT_P01_S03 | parcialmente_correta | correta |
| PILOT_P02_S01 | parcialmente_correta | correta |
| PILOT_P02_S02 | correta | correta |
| PILOT_P02_S03 | correta | parcialmente_correta |
| PILOT_P03_S01 | correta | correta |
| PILOT_P03_S02 | correta | correta |
| PILOT_P03_S03 | parcialmente_correta | correta |

### Confiança e compreensão

Na condição com alerta, o avaliador identificou confiança excessiva em 0/27 avaliações disponíveis. O julgamento considerou o contexto completo e citações. Alguns exemplos sinalizados são os seguintes.

O avaliador não marcou casos de confiança excessiva entre as avaliações disponíveis.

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

1. O alerta esteve associado a mudanças em 15/27 pares de decisões declaradas.
2. Houve mudança em S01 em 5/9 pares, S02 em 9/9 e S03 em 1/9.
3. P01 manteve as decisões nos seis grupos de cenário e condição. P02 e P03 variaram em um de seus seis grupos, cada.
4. Dois julgamentos de compreensão foram parciais por reconhecimento insuficiente do bloqueio. A avaliação completa depende de revisão humana.
5. 19/27 decisões da condição com alerta repetiram a categoria do caso correspondente no primeiro piloto. A decisão foi constante em 16/18 grupos nas novas repetições.
6. Os casos sinalizados sustentam hipóteses sobre incerteza, proteção da conexão, percepção do bloqueio e confiança na ferramenta.
7. O material permite descrever o procedimento e os resultados observados no TCC, com limites metodológicos e revisão humana pendente explícitos.

Os seis gráficos estão em results/segunda_etapa/graficos. As respostas, avaliações, configurações e bancos originais estão no diretório da execução. A análise pode ser reproduzida sem novas chamadas ao modelo.
