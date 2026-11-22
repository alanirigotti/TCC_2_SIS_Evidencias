# Revisão bibliográfica — TCC II AMPARO

Evidências e auditoria da revisão bibliográfica do Trabalho de Conclusão de Curso:

> **AGENTES INTELIGENTES PARA MITIGAÇÃO DE PHISHING EM POPULAÇÃO IDOSA:** arquitetura de inclusão e segurança digital diante de desafios demográficos, econômicos e tecnológicos

| | |
|---|---|
| **Autora** | Alani Rigotti de Oliveira |
| **Orientador** | Prof. Dr. Marcos Antônio Mattedi |
| **Curso** | Bacharelado em Sistemas de Informação — Centro de Ciências Exatas e Naturais |
| **Instituição** | Universidade Regional de Blumenau (FURB) |
| **Ano** | 2026 |
| **Licença** | [CC BY 4.0](LICENSE), com as exceções indicadas em [Dados de terceiros](#dados-de-terceiros) |
| **Código do aplicativo** | [`alanirigotti/TCC_2_SIS`](https://github.com/alanirigotti/TCC_2_SIS/tree/publicacao-tcc), branch `publicacao-tcc` |

O trabalho desenvolve o **AMPARO**, aplicativo móvel que analisa preventivamente endereços obtidos por QR Codes e apresenta alertas compreensíveis a pessoas idosas. Este repositório reúne apenas a revisão bibliográfica: buscas, tratamento dos registros, priorização pelo Score de Aderência Temática (SAT), fluxogramas e a conferência entre essas evidências e o texto do TCC. O código do aplicativo e o experimento de avaliação com o MiroFish estão em [`alanirigotti/TCC_2_SIS`](https://github.com/alanirigotti/TCC_2_SIS/tree/publicacao-tcc), branch `publicacao-tcc` (licença MIT).

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `03. Revisão Bibliográfica/relatório tcc II e strings de busca.xlsx` | Diário da pesquisa, strings de busca, filtros e lista dos 60 títulos priorizados (aba `Artigos SAT`) |
| `03. Revisão Bibliográfica/Dados Brutos/` | Exportações das bases (IEEE Xplore, Web of Science, ScienceDirect) por eixo |
| `03. Revisão Bibliográfica/Código R Dados Brutos/` | Scripts R de consolidação (`código/`), entradas compactadas (`dados brutos/`) e bases consolidadas (`saída/`) |
| `03. Revisão Bibliográfica/SAT/` | Prompts, planilhas de classificação por eixo e bases com países usadas no R |
| `03. Revisão Bibliográfica/Fichamento/` | Tabelas comparativas dos estudos |
| `03. Revisão Bibliográfica/Prisma Flow Diagram/` | Fluxogramas PRISMA 2020 por eixo (DOCX e PDF) e rascunhos do fluxo consolidado |
| `03. Revisão Bibliográfica/Arquivados/` | Exportações do Biblioshiny que originaram as Figuras 5 a 7 e versões anteriores dos scripts |
| `auditoria/` | Conferência entre as evidências e o texto do TCC, com matrizes de rastreabilidade |

Os PDFs dos artigos analisados não são distribuídos. A correspondência entre títulos, DOIs e arquivos está em `auditoria/09_matriz_rastreabilidade_63_v26_2.csv`.

## Método da revisão

**Eixos e bases.** A revisão foi organizada em três eixos: detecção de *phishing* em QR Codes; Inteligência Artificial e agentes aplicados ao *phishing*; e *phishing* e vulnerabilidade da população idosa. As buscas usaram IEEE Xplore, Web of Science e ScienceDirect, com artigos em inglês publicados entre 2022 e 2026 (aba `Filtros` da planilha de acompanhamento).

**Consolidação.** Os scripts R unificam as exportações de cada eixo e removem duplicados com `mergeDbSources(..., remove.duplicated = TRUE)` (pacote *bibliometrix*).

**Priorização (SAT).** Cada resumo recebeu nota 0, 0,5 ou 1 em seis dimensões, combinadas pela fórmula:

`SAT = (10·Contexto + 15·Objetivo + 5·Metodologia + 20·Dados + 20·Resultados + 30·Contribuições) / 100`

O SAT mede aderência temática do resumo; ele não avalia qualidade metodológica. A classificação foi feita com apoio de modelo de linguagem, em procedimento *one-shot*. Os 20 títulos de maior pontuação em cada eixo foram priorizados para leitura integral.

**Corpus da síntese (versão v26.2 do TCC).**

| Eixo | Origem | Estudos |
|---|---|---:|
| QR Codes | 20 títulos SAT − 3 repetidos entre bases − 2 não obtidos + 3 substituições (posições 21 a 23) | 18 |
| Inteligência Artificial | 20 títulos SAT − 3 sem texto válido | 17 |
| População idosa | 11 títulos SAT de aderência alta ou moderada com texto completo + 17 estudos do acervo da revisão integrativa do TCC I | 28 |
| **Total** | | **63** |

| Etapa | QR | IA | Idosos | Total |
|---|---:|---:|---:|---:|
| Levantamento exploratório (não usado como denominador) | 1.843 | 1.100 | 385 | 3.328 |
| Registros classificados pelo SAT | 88 | 1.046 | 362 | 1.496 |
| Títulos priorizados | 20 | 20 | 20 | 60 |

**Observação sobre nomes de arquivos.** Os arquivos e pastas chamados `Scopus` (nos eixos IA e idosos e em `Tema1_Scopus_QRCode.bib`) contêm exportações da **ScienceDirect**. O nome é legado; a origem é confirmada pelas URLs dos registros e pela coluna de base das planilhas SAT.

## Como reproduzir a consolidação

Requisitos: R 4.6 ou superior e os pacotes `bibliometrix`, `writexl` e `readxl`. As versões usadas estão em `saída/*/Versoes_R*.txt`.

Os scripts vigentes ficam em `03. Revisão Bibliográfica/Código R Dados Brutos/código/`:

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

## Auditoria

A pasta `auditoria/` registra a conferência entre as evidências e o texto do TCC: procedência de cada estudo, arquivos com problema (nome trocado, conteúdo de outro artigo, ausência de texto extraível), recorte temporal e limitações. Os documentos vigentes e os históricos estão indicados em [`auditoria/README.md`](auditoria/README.md).

## Uso de inteligência artificial

A classificação SAT foi feita com apoio de modelo de linguagem. A redação preliminar das sínteses e a elaboração de figuras contaram com o ChatGPT (OpenAI) e o Claude (Anthropic), com revisão da autora, conforme o Apêndice D do TCC. A auditoria desta pasta também foi conduzida com apoio do Claude.

## Dados de terceiros

A licença CC BY 4.0 cobre o material produzido pela autora: planilhas de acompanhamento, classificações SAT, fichamentos, scripts, fluxogramas e documentos de auditoria. **Não** cobre:

- as exportações das bases bibliográficas (Web of Science, ScienceDirect e IEEE Xplore), sujeitas aos termos de uso de cada fornecedor;
- os resumos e metadados dos artigos reproduzidos nas planilhas e bases consolidadas, que pertencem aos respectivos autores e editoras;
- o modelo de fluxograma PRISMA 2020, distribuído pelos seus autores sob licença própria.

As respostas individuais do questionário da pesquisa aplicada (Apêndice C do TCC) não são distribuídas, em respeito ao compromisso de sigilo assumido com os participantes.

## Como citar

OLIVEIRA, Alani Rigotti de. **Revisão bibliográfica — TCC II AMPARO**: evidências e auditoria. Blumenau: Universidade Regional de Blumenau, 2026. Repositório de dados. Orientador: Marcos Antônio Mattedi.

Os metadados de citação estão em [`CITATION.cff`](CITATION.cff).
