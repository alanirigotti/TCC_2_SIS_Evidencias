# AMPARO — evidências exploratórias MiroFish

Esta pasta reúne os artefatos selecionados das duas etapas da simulação exploratória usada no TCC II AMPARO. Não integra o aplicativo Flutter nem constitui avaliação empírica de eficácia.

## Procedência
- Origem: `alanirigotti/TCC_2_SIS`, branch `publicacao-tcc`.
- Commit de origem: `4c2cc73bb30c625944cc01458f68d6aeef1be6f5`.
- Importação seletiva para o repositório de evidências, mantendo a lógica e os dados dos arquivos copiados.

## Pastas
- `config/`: parâmetros, combinações e rubrica.
- `personas/`, `scenarios/`, `seeds/`: entradas sintéticas e contexto.
- `simulation/`, `adapters/`, `analysis/`, `tests/`: código de simulação, integração, análise e testes.
- `docs/`: protocolo experimental.
- `reports/`: sínteses de cada etapa.
- `results/`: indicadores e tabelas consolidados selecionados.

## Limites da distribuição
Não foram incluídos logs HTTP e LLM, arquivos de credenciais, dumps, bancos SQLite de simulação, execuções intermediárias e dados brutos volumosos. A ausência desses insumos pode impedir a reprodução integral das execuções históricas; scripts e dados sintéticos são mantidos para inspeção metodológica. A execução dos scripts não foi validada nesta importação. A inspeção automática de padrões sensíveis não substitui uma revisão completa de privacidade e licenças antes de tornar o repositório público.

Os resultados são provenientes de **personas sintéticas**; não devem ser apresentados como respostas de participantes reais.
