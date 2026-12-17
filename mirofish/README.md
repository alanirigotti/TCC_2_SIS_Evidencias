# AMPARO — evidências exploratórias MiroFish

Esta pasta reúne os artefatos selecionados das duas etapas da simulação exploratória usada no TCC II AMPARO. Não integra o aplicativo Flutter nem constitui avaliação empírica de eficácia.

## Procedência
- Origem: `alanirigotti/TCC_2_SIS`, branch `publicacao-tcc`.
- Commit de origem: `4c2cc73bb30c625944cc01458f68d6aeef1be6f5`.
- Importação seletiva para o repositório de evidências, mantendo a lógica e os dados dos arquivos copiados.

## Delineamento e alcance

Conforme as seções 3.4.5 e 3.4.6 do TCC, foi utilizado MiroFish 0.1.0 (commit 7657031), com entrevistas individuais de agentes artificiais, sem interação social entre personas ou manipulação direta do aplicativo. O piloto reuniu nove entrevistas; a segunda etapa reuniu 54 observações (três personas, três cenários, duas condições e três repetições), formando 27 pares. As duas etapas ocorreram em 16/11/2026, no horário de Brasília. As 54 observações não correspondem a 54 participantes independentes.

Na etapa controlada, 8 de 27 respostas sem alerta e 22 de 27 com alerta indicaram interrupção como decisão principal; 25 de 27 respostas com alerta foram classificadas automaticamente como compreensão correta e duas como parcial. A classificação pelo Codex não teve revisão humana independente. Os resultados descrevem decisões declaradas de modelos, não comportamento humano nem efeito causal sobre pessoas idosas. A compreensão sem alerta não foi avaliada.

## Pastas
- `config/`: parâmetros, combinações e rubrica.
- `personas/`, `scenarios/`, `seeds/`: entradas sintéticas e contexto.
- `simulation/`, `adapters/`, `analysis/`, `tests/`: código de simulação, integração, análise e testes.
- `docs/`: protocolo do piloto; a etapa controlada está descrita em `config/` e `reports/`.
- `reports/`: sínteses de cada etapa.
- `results/`: indicadores e tabelas consolidados selecionados.

## Limites da distribuição
Não foram incluídos logs HTTP e LLM, arquivos de credenciais, dumps, bancos SQLite de simulação, execuções intermediárias e dados brutos volumosos. A ausência desses insumos pode impedir a reprodução integral das execuções históricas; scripts e dados sintéticos são mantidos para inspeção metodológica. A execução dos scripts não foi validada nesta importação. A inspeção automática de padrões sensíveis não substitui uma revisão completa de privacidade e licenças antes de tornar o repositório público.

Os resultados são provenientes de **personas sintéticas**; não devem ser apresentados como respostas de participantes reais.
