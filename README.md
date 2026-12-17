# AMPARO — Evidências do TCC

Evidências e auditoria da revisão bibliográfica do Trabalho de Conclusão de Curso:

 > **AMPARO: Agente reativo de mediação calibrada da decisão contra quishing para pessoas idosas**

| | |
|---|---|
| **Autora** | Alani Rigotti de Oliveira |
| **Orientador** | Prof. Dr. Marcos Antônio Mattedi |
| **Curso** | Bacharelado em Sistemas de Informação — Centro de Ciências Exatas e Naturais |
| **Instituição** | Universidade Regional de Blumenau (FURB) |
| **Ano** | 2026 |
| **Licença** | [CC BY 4.0](LICENSE), com as exceções indicadas em [Dados de terceiros](#dados-de-terceiros) |
| **Código do aplicativo** | https://github.com/alanirigotti/amparo-app/ - O aplicativo AMPARO também está disponível para acesso e instalação por meio da Google Play Store: https://play.google.com/store/apps/details?id=com.projetoamparo.app |

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `Revisão Bibliográfica/Dados Brutos/` | Exportações das bases (IEEE Xplore, Web of Science, ScienceDirect) por eixo |
| `Revisão Bibliográfica/Código R Dados Brutos/` | Scripts R de consolidação (`código/`), entradas compactadas (`dados brutos/`) e bases consolidadas (`saída/`) |
| `Revisão Bibliográfica/SAT/` | Prompts, planilhas de classificação por eixo e bases com países usadas no R |
| `Revisão Bibliográfica/Fichamento/` | Tabelas comparativas dos estudos |
| `Revisão Bibliográfica/Prisma Flow Diagram/` | Fluxogramas PRISMA 2020 por eixo (DOCX e PDF) e versões do fluxo consolidado |
| `mirofish/` | Simulação exploratória, protocolos, código e resultados; não substitui avaliação com participantes |

Os PDFs dos artigos analisados não são distribuídos.

## Método da revisão

**Eixos e bases.** A revisão foi organizada em três eixos: detecção de *phishing* em QR Codes; Inteligência Artificial e agentes aplicados ao *phishing*; e *phishing* e vulnerabilidade da população idosa. As buscas usaram IEEE Xplore, Web of Science e ScienceDirect, com recorte de 2022 a 2026; os filtros efetivamente aplicados variaram entre eixos e bases (ver planilha de acompanhamento e seção 2.1.7 do TCC).

**Consolidação.** Os scripts R unificam as exportações de cada eixo e removem duplicados com `mergeDbSources(..., remove.duplicated = TRUE)` (pacote *bibliometrix*).

**Priorização (SAT).** Cada resumo recebeu nota 0, 0,5 ou 1 em seis dimensões, combinadas pela fórmula:

`SAT = (10·Contexto + 15·Objetivo + 5·Metodologia + 20·Dados + 20·Resultados + 30·Contribuições) / 100`

O SAT mede aderência temática do resumo; ele não avalia qualidade metodológica. A classificação foi feita com um prompt por eixo e uma planilha-modelo que exemplificava apenas o formato de saída, sem pontuações dos eixos desta revisão (*one-shot*, nesse sentido restrito). Resumos ausentes receberam zero. Empates foram resolvidos pela ordem da planilha classificada, sem critério substantivo adicional. Os 20 títulos de maior pontuação em cada eixo foram priorizados para leitura integral.

**Corpus da síntese**

| Eixo | Origem | Estudos |
|---|---|---:|
| QR Codes | 20 títulos SAT − 3 repetidos entre bases − 2 não obtidos + 3 substituições (posições 21 a 23) | 18 |
| Inteligência Artificial | 20 títulos SAT − 3 sem texto válido | 17 |
| População idosa | 11 dos 12 títulos de aderência alta ou moderada, com texto completo disponível; oito títulos de baixa aderência não incorporados | 11 |
| **Total** | | **46** |

As 17 referências complementares sobre envelhecimento, tecnologias assistivas, agentes e educação em segurança digital não integram o corpus de 46 estudos.

| Etapa | QR | IA | Idosos | Total |
|---|---:|---:|---:|---:|
| Levantamento exploratório (não usado como denominador) | 1.843 | 1.100 | 385 | 3.328 |
| Registros classificados pelo SAT | 88 | 1.046 | 362 | 1.496 |
| Títulos priorizados | 20 | 20 | 20 | 60 |

## Classificação SAT

| Eixo | Registros | Alta | Moderada | Baixa | Não aderente |
|---|---:|---:|---:|---:|---:|
| QR Codes | 88 | 16 | 2 | 28 | 42 |
| IA e phishing | 1.046 | 118 | 51 | 47 | 830 |
| Idosos e phishing | 362 | 11 | 1 | 49 | 301 |

Faixas: alta (0,80 a 1,00), moderada (0,60 a 0,79), baixa (0,40 a 0,59), não aderente (0,00 a 0,39), conforme a apresentação do TCC. Os valores completos devem ser mantidos para ordenação.

Os PDFs preexistentes dos prompts e as planilhas de resultados são preservados. As versões Markdown alinhadas à monografia, datadas de 17/12/2026, são documentação posterior à execução e não substituem os instrumentos históricos.

Plataforma SAT: https://github.com/alanirigotti/sat-platform.

## Como reproduzir a consolidação

Requisitos: R 4.6 ou superior e os pacotes `bibliometrix`, `writexl` e `readxl`. As versões usadas estão em `saída/*/Versoes_R*.txt`.

Os scripts vigentes ficam em `Revisão Bibliográfica/Código R Dados Brutos/código/`:

| Eixo | Script |
|---|---|
| QR Codes | `QRCode_Biblioshiny_v2.R` |
| Inteligência Artificial | `IAPhishing_Biblioshiny.R` |
| População idosa | `IdosoPhishing_Biblioshiny_v2.R` |

`QRCode_Biblioshiny.R` e `IdosoPhishing_Biblioshiny_v1.R` são versões anteriores, mantidas como histórico.

Cada script define dois caminhos nas primeiras linhas, gravados com os diretórios da máquina da autora. Para executar a partir deste repositório, abra o R na pasta `Código R Dados Brutos` e ajuste esses caminhos, por exemplo:

```r
zip_entrada <- "dados brutos/QRCode.zip"
pasta_saida <- "saída/QRCode"
```

A saída é a base consolidada (`Database*.xlsx` e `.rds`), com uma aba que registra os duplicados removidos.

## Uso de inteligência artificial

A aplicação do SAT utilizou o GPT-5 da OpenAI, na interface web do ChatGPT, entre 14 e 23 de setembro de 2026, conforme o Apêndice D. As pontuações não foram conferidas por avaliação humana nem submetidas a medida de concordância. A leitura e a revisão das sínteses foram realizadas pela autora com apoio de ferramentas de IA generativa. 

## Dados de terceiros

A licença CC BY 4.0 cobre o material produzido pela autora: classificações SAT, fichamentos, scripts, fluxogramas e documentos de auditoria. **Não** cobre:

- as exportações das bases bibliográficas (Web of Science, ScienceDirect e IEEE Xplore), sujeitas aos termos de uso de cada fornecedor;
- os resumos e metadados dos artigos reproduzidos nas planilhas e bases consolidadas, que pertencem aos respectivos autores e editoras;
- o modelo de fluxograma PRISMA 2020, distribuído pelos seus autores sob licença própria.

As respostas individuais do questionário da pesquisa aplicada (Apêndice C do TCC) não são distribuídas, em respeito ao compromisso de sigilo assumido com os participantes.

## Como citar

OLIVEIRA, Alani Rigotti de. Evidências do Trabalho de Conclusão de Curso em Sistemas de Informação. Blumenau: Universidade Regional de Blumenau, 2026. Repositório de dados. Orientador: Prof. Dr. Marcos Antônio Mattedi.

Os metadados de citação estão em [`CITATION.cff`](CITATION.cff).
