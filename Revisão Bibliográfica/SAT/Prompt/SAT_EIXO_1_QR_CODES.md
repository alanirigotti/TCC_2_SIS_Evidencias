# AMPARO / REVISÃO BIBLIOGRÁFICA / EIXO 01
**PROMPT SAT | Instrumento padronizado**
Detecção de phishing em QR Codes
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

 Q1 - Quais técnicas têm sido empregadas na detecção,
análise ou prevenção de phishing por QR Codes, incluindo a avaliação dos links neles codificados?

### Objetivo operacional

 Avaliar a proximidade temática de resumos que investiguem QR
Codes como vetor de phishing (quishing), a análise de URLs extraídas desses códigos e medidas
preventivas antes da navegação. Identificar evidências que subsidiem a leitura segura, as heurísticas
locais, a classificação de risco e a explicação dos alertas do protótipo.

### Rastreabilidade com os objetivos específicos

| Objetivo | Contribuição investigada neste eixo |
|---|---|
| OE1 | Ameaças e pontos do fluxo de leitura/decodificação a representar na especificação. |
| OE2 | Indícios analisáveis localmente em URLs; alertas, confirmação e interrupção preventiva. |
| OE3 | Atributos, conjuntos rotulados, métricas de classificação e limitações técnicas. |
| OE4 | Alertas compreensíveis, informação pré-acesso e condições de tomada de decisão. |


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
| Contexto / problema | 10 | 0: sem risco ligado a QR Code ou link associado. 0,5: phishing/URL sem QR Code, mas potencialmente pertinente. 1: quishing ou risco do QR Code explicitamente central. |
| Objetivo | 15 | 0: investiga tema alheio. 0,5: protege URLs em geral ou etapa adjacente. 1: busca compreender, detectar, prevenir ou avaliar phishing associado a QR Codes. |
| Metodologia | 5 | 0: não descreve abordagem. 0,5: nomeia técnica sem aplicação clara. 1: informa procedimento de análise, detecção, experimento ou estudo de uso ligado ao QR Code. |
| Dados | 20 | 0: não identifica objeto/dados. 0,5: cita QR Codes, links ou usuários genericamente. 1: caracteriza códigos, URLs extraídas, páginas, corpus ou participantes pertinentes. |
| Resultados | 20 | 0: não relata achados. 0,5: apresenta ganho ou risco sem delimitação. 1: relata evidência específica, medida ou conclusão sobre quishing, proteção ou comportamento. |
| Contribuições | 30 | 0: sem aplicação discernível. 0,5: subsidia controle indireto ou extensão. 1: fundamenta diretamente análise prévia da URL, sinais, classificação, alertas, ação ou teste do fluxo. |

Interpretação transversal. Metodologia indica que abordagem o resumo informa, não sua qualidade. Dados
abrangem também participantes, documentos, corpus e objetos conceituais explicitamente descritos, quando
adequados ao delineamento; não se deve inventar um conjunto de dados experimental. Resultados incluem achados
qualitativos e conclusões analíticas específicas, sem exigir métricas numéricas quando não cabíveis.

## 4. Regras interpretativas específicas do eixo
- Priorize como aderência direta o estudo que relaciona explicitamente QR Codes, quishing ou links
decodificados ao phishing ou à proteção do usuário.
- Detecção genérica de URLs sem menção a QR Codes constitui, no máximo, relação indireta: não atribua
aderência direta ao contexto e ao objetivo apenas pela possibilidade de reutilização.
- Separe inspeção da URL antes do acesso de inspeção da página, certificação de autenticidade e proteção
após a navegação; estas últimas são extensões ou comparadores, não funcionalidades demonstradas do
protótipo.
- Não trate bons resultados de detecção de QR Codes como evidência de usabilidade com pessoas idosas
sem relato dessa população e desse desfecho no resumo.
Contribuição diretamente pertinente: Relatos de quishing, comportamento de leitura, análise de URLs
contidas em QR Codes, avisos pré-acesso e experimentos ou protótipos relacionados.
Contribuição indireta, com transferência a justificar: Classificadores de URLs sem cenário QR,
autenticação de códigos, análise pós-acesso ou políticas organizacionais cuja transferência requer adaptação.
Limite de inferência: Não atribuir ao AMPARO capacidade de avaliar integralmente a página de destino nem
de identificar fraudes com certeza; o TCC delimita a análise ao endereço obtido do QR Code.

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
