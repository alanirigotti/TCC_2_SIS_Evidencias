# AMPARO / REVISÃO BIBLIOGRÁFICA / EIXO 03
**PROMPT SAT | Instrumento padronizado**
Phishing e vulnerabilidade da população idosa
Versão: 2.0 documental | Data: 17 de dezembro de 2026 | Uso: triagem por resumo e priorização temática, sem
avaliação de qualidade metodológica.

## 1. Fundamentação e alinhamento ao TCC

Título: AMPARO: Agente reativo de mediação calibrada da decisão contra quishing para pessoas idosas.

O OE3 foi previsto, mas a caracterização do desempenho em base rotulada não foi concluída. O agente implementado é reativo, com análise heurística local da URL; risco baixo não constitui garantia de segurança. A arquitetura multiagente é referência futura.

O procedimento de setembro usou uma planilha-modelo apenas como exemplo de formato, sem pontuações referentes aos eixos, e um prompt por eixo. Não houve conferência humana das notas nem medida de concordância. Os empates foram resolvidos pela ordem da planilha classificada. As instruções de justificativa abaixo destinam-se a futuras aplicações.
Objetivo geral do TCC II (seção 1.1). Desenvolver um protótipo de aplicativo móvel que analise
preventivamente URLs obtidas pela leitura de QR Codes e apresente alertas compreensíveis a pessoas
idosas, apoiando suas decisões antes do acesso e verificando o atendimento aos requisitos funcionais e de
usabilidade definidos para a solução.
### Objetivos específicos do TCC II relacionados ao instrumento

- OE1. Especificar os requisitos, os fluxos de interação e a arquitetura de referência multiagente do AMPARO,
delimitando o agente reativo do protótipo e as extensões futuras.

- OE2. Implementar um protótipo móvel com análise heurística local de URLs obtidas por QR Codes,
classificação do nível de risco e orientações vinculadas aos sinais identificados.

- OE3. Avaliar o desempenho técnico da análise heurística em uma base rotulada de URLs, por meio de
precisão, sensibilidade e taxa de falsos positivos.

- OE4. Verificar a usabilidade do protótipo com pessoas idosas, em tarefas simuladas, considerando a
compreensão dos alertas e do alcance da análise realizada, a identificação das ações disponíveis e a
conclusão das tarefas, para orientar ajustes na solução.

### Questão da revisão correspondente ao eixo

 Q3 - Quais fatores cognitivos, tecnológicos e sociais são
associados, na literatura, à exposição, à percepção de risco e à resposta de pessoas idosas diante de
phishing, fraudes on-line e engenharia social?

### Objetivo operacional

 Avaliar a proximidade temática de resumos relativos a pessoas
idosas e phishing, engenharia social, fraudes digitais ou práticas de segurança online. Identificar achados
sobre percepção de risco, letramento e experiência digital, acessibilidade, compreensão de alertas,
autonomia e apoio à decisão que orientem requisitos e tarefas simuladas do AMPARO.

### Rastreabilidade com os objetivos específicos

| Objetivo | Contribuição investigada neste eixo |
|---|---|
| OE1 | Requisitos de acessibilidade, fluxos compreensíveis, autonomia e mediação da decisão. |
| OE2 | Formulação de mensagens e ações coerentes com sinais de risco e limites da inspeção. |
| OE3 | Sem relação direta necessária: não confundir suscetibilidade humana com métricas do classificador. |
| OE4 | Compreensão dos avisos, ações disponíveis, execução de tarefas e dificuldades de uso por pessoas idosas. |


**Escopo da leitura.** Analisar somente o conteúdo da coluna resumo / abstract de cada registro.
Metadados (título, DOI, ano, fonte, base) podem ser preservados como identificação, mas não justificam
notas. Não consultar o texto completo ou fontes externas nesta etapa.

## 2. Prompt de execução para a LLM
Atue como avaliador de aderência temática em uma revisão bibliográfica aplicada a Sistemas de
Informação. Para cada registro recebido, avalie exclusivamente seu resumo em relação à questão deste
eixo e aos objetivos do TCC. Siga obrigatoriamente as seguintes regras:
1. Analise cada registro individualmente. Não elimine, una ou altere registros no processo de pontuação;
duplicidade e elegibilidade são controladas em etapas distintas.
2. Atribua a cada uma das seis dimensões uma nota exatamente igual a 0, 0,5 ou 1, com base nos critérios
da seção 3. Justifique brevemente cada nota por informação que apareça no resumo; quando ela não
aparecer, declare a ausência.
3. Não complete resultados, amostras, métricas, citações, características do público ou capacidades de
sistemas por suposição. Não deduza o método nem os resultados a partir apenas de títulos ou
palavras-chave.
4. Avalie a contribuição para o AMPARO como relação de aplicabilidade identificável, sem afirmar que o
artigo estudou o AMPARO nem que a técnica foi implementada nele.
5. Calcule o SAT sem arredondamento intermediário, classifique a faixa de aderência e mantenha um
registro auditável da evidência e da justificativa usadas.
6. Conserve os identificadores e a sequência de registros do conjunto de entrada. A ordenação decrescente é
uma visão de priorização separada, e não altera a base original.
7. Não imponha novos filtros de ano, idioma, acesso, base de dados ou tipo de documento durante a
pontuação; tais decisões pertencem ao protocolo de busca e à elegibilidade documentados no TCC.

## 3. Dimensões, pesos e âncoras de pontuação
Escala comum aos três eixos: 0 = ausência de evidência ou de relação pertinente no resumo; 0,5 = relação
parcial ou indireta; 1 = relação direta e suficientemente identificável. A nota mede aderência ao recorte,
não rigor ou mérito científico.
 | Dimensão | Peso | Âncoras de pontuação |
|---|---:|---|
| Contexto / problema | 10 | 0: sem idosos nem segurança relevante. 0,5: idosos em uso/assistência digital sem fraude. 1: idosos diante de phishing, fraude, engenharia social ou segurança online. |
| Objetivo | 15 | 0: não examina público ou problema pertinente. 0,5: busca inclusão/usabilidade digital, indiretamente útil. 1: investiga suscetibilidade, percepção, proteção ou resposta de idosos a ameaças digitais. |
| Metodologia | 5 | 0: sem delineamento identificável. 0,5: caracteriza parcialmente estudo ou abordagem. 1: informa pesquisa, amostra, intervenção, observação ou procedimento pertinente. |
| Dados | 20 | 0: não descreve população ou objetos. 0,5: cita idosos genericamente ou material insuficiente. 1: identifica grupo, contexto, instrumentos, tarefas, corpus ou respostas observadas. |
| Resultados | 20 | 0: sem achados ligados ao eixo. 0,5: afirma tendências sem especificá-las. 1: relata fator, resposta, limitação ou resultado delimitado sobre público/contexto estudado. |
| Contribuições | 30 | 0: sem requisito ou orientação derivável. 0,5: contribuição indireta para inclusão ou interface. 1: subsidia alerta acessível, orientação, privacidade, autonomia, tarefa ou avaliação de usabilidade. |

Interpretação transversal. Metodologia indica que abordagem o resumo informa, não sua qualidade. Dados
abrangem também participantes, documentos, corpus e objetos conceituais explicitamente descritos, quando
adequados ao delineamento; não se deve inventar um conjunto de dados experimental. Resultados incluem achados
qualitativos e conclusões analíticas específicas, sem exigir métricas numéricas quando não cabíveis.

## 4. Regras interpretativas específicas do eixo
- Aderência direta exige público idoso explicitamente identificado e relação com phishing, golpes digitais,
engenharia social ou proteção/segurança online.
- Estudos sobre tecnologias assistivas, envelhecimento ativo ou usabilidade sem fraude/segurança podem
ter relevância indireta para OE1 e OE4, mas não devem ser pontuados como evidência de eficácia contra
phishing.
- Não generalize características individuais, cognitivas ou tecnológicas a todas as pessoas idosas nem
presuma vulnerabilidade a partir da idade isolada.
- Distinga evidência sobre conhecimento, percepção, intenção, interação, reconhecimento de golpes,
comportamento observado e vitimização real; não os trate como desfechos equivalentes.
Contribuição diretamente pertinente: Pesquisas sobre pessoas idosas em phishing, fraude digital,
engenharia social, conscientização e segurança online, com achados específicos.
Contribuição indireta, com transferência a justificar: Trabalhos sobre tecnologias assistivas, experiência
digital e acessibilidade que não investigam ameaças, mas apoiam decisões de interface.
Limite de inferência: Não alegar que um estudo de aceitação tecnológica comprova proteção contra
phishing nem que a idade determina suscetibilidade; a efetividade para o público-alvo requer avaliação
própria.

## 5. Cálculo do SAT e faixas de interpretação
Manter os pesos originais do instrumento fornecido, idênticos nos três eixos. Esses valores refletem uma
priorização interpretativa de utilidade para o projeto; não foram apresentados como pesos
estatisticamente estimados ou validados.
| Dimensão | Peso |
|---|---:|
| Contexto / problema | 10 |
| Objetivo | 15 |
| Metodologia | 5 |
| Dados / objeto de análise | 20 |
| Resultados / achados | 20 |
| Contribuições ao AMPARO | 30 |
| **Total** | **100** |
SAT = Σ(nᵢ × wᵢ) / Σ(wᵢ) = Σ(nᵢ × wᵢ) / 100
Em que nᵢ é uma das notas 0, 0,5 ou 1, e wᵢ é o peso correspondente. O resultado varia de 0 a 1. Guardar o valor
completo para ordenação; arredondar para duas casas decimais apenas na apresentação, se previsto no modelo da
planilha.
| Faixa de aderência | Intervalo |
|---|---|
| Alta | 0,80 ≤ SAT ≤ 1,00 |
| Moderada | 0,60 ≤ SAT < 0,80 |
| Baixa | 0,40 ≤ SAT < 0,60 |
| Não aderente | 0,00 ≤ SAT < 0,40 |
Resumo ausente. Conforme a regra dos prompts originais, atribuir 0 às seis dimensões e SAT = 0, registrando
adicionalmente o status “Sem resumo / não avaliável”. Esse status distingue falta de conteúdo de evidência
efetiva de não aderência. Não inferir uma conclusão científica sobre o artigo apenas do valor zero.

## 6. Saída e priorização
- Modelo obrigatório: utilizar a planilha planilha_modelo_da_analise, se disponibilizada na execução,
preservando nomes/ordem das colunas, fórmulas existentes, cores e layout. Se a planilha não for
fornecida, solicitar o arquivo antes de prometer uma saída visualmente idêntica.
- Rastreabilidade: preservar, nos campos existentes, o identificador de origem do registro, tema/eixo,
resumo analisado, notas por dimensão, SAT e classificação. Disponibilizar justificativa por dimensão e
indicação “direto/indireto/não identificado” em campo/aba auxiliar apenas se o modelo comportar isso;
caso contrário, gerar relatório complementar separado sem mudar o modelo.
- Conferência: verificar que todas as notas pertencem a {0; 0,5; 1}, que a soma dos pesos é 100 e que o
SAT calculado corresponde às seis notas. Sinalizar linhas sem resumo, dados incompletos e inconsistências
de identificação.
- Priorização: produzir visão ordenada pelo SAT decrescente, sem substituir o conjunto original; a seleção
inicial de 20 títulos por eixo é uma decisão posterior, documentada com elegibilidade, acesso ao
texto completo e resolução explícita de empates.
- Sem extrapolação: não converter SAT em índice de qualidade científica, avaliação de eficácia ou prova de
atendimento aos objetivos do TCC; a análise integral e a síntese crítica permanecem etapas distintas.

## 7. Justificativa metodológica e condições de reprodução
As seis dimensões foram preservadas dos prompts originais para manter comparabilidade entre os eixos.
Contexto (10) e objetivo (15) delimitam a correspondência com a pergunta de revisão; metodologia (5)
identifica a abordagem relatada, sem substituir leitura crítica; dados (20) e resultados (20) favorecem
resumos que explicitam o que foi estudado e encontrado; contribuições (30) priorizam a relação rastreável
com requisitos, implementação, avaliação técnica e usabilidade do AMPARO. A ênfase em contribuição é
escolha de projeto para priorizar leitura, não propriedade validada da literatura. Um resumo pouco
informativo pode obter nota menor independentemente da qualidade do trabalho completo.
O uso de uma LLM para esta triagem requer arquivar, junto aos resultados, o prompt integral e sua versão,
data, conjunto de entrada, ordem dos registros e configuração do modelo quando disponível. Uma revisão
deste prompt não altera retroativamente as análises já realizadas; se o novo texto for empregado para
produzir os números finais, os registros do eixo deverão ser reavaliados de forma consistente. A verificação
de notas por revisão humana, sempre que possível, melhora a auditabilidade sem significar validação
estatística automática.
Relação com o PRISMA. O SAT constitui apoio à priorização temática, não substitui a triagem segundo
critérios de inclusão/exclusão, nem a reconciliação de registros e duplicatas, nem o levantamento de textos
completos. A figura PRISMA precisa refletir contagens reais de cada etapa, não números assumidos pelo
prompt.
Documentação de origem
Instrumento consolidado a partir de: (i) TCC II — versão com ajustes da banca, especialmente as seções 1.1 (objetivos), 2.1.1
(questões da revisão), 2.1.5 (triagem e SAT) e 2.1.6 (extração e síntese); e (ii) os três prompts SAT encaminhados
para padronização. Não foram incorporados estudos científicos ou dados empíricos não fornecidos.
Nota de versão: revisão documental de 17/12/2026, posterior à aplicação do SAT (14 a 23/09/2026, GPT-5, ChatGPT web). Não foi utilizada para gerar os resultados publicados. Os instrumentos históricos permanecem preservados.
