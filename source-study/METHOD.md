# Método / Method · FACT02

[Relatório / Report](REPORT.md) · [Protocolo congelado / Frozen plan](PLAN.md) · [Controle / Control](../fact-study/extraction.md) · [Exemplo sem data / Undated example](undated.md) · [Citação / Quote](citation.md) · [Créditos / Credits](../CREDITS.md)

## Português

Os dois fatores foram cruzados nos mesmos documentos. Para medir a retirada da data, compare 00 com 10 e 01 com 11. Para medir a exigência de citação, compare 00 com 01 e 10 com 11. A interação mostra quanto o efeito de citar mudou quando retiramos a data. A ordem girou a cada documento. A segunda rodada inverteu a sequência dos pedidos.

O [controlador](run_source.py) carregou a skill original no Hermes e substituiu apenas o corpo verificado da instrução quando necessário. A primeira chamada identificou tipo e linha do pedido. As outras três classificaram um evento por linha e extraíram a data de prazo, inclusive quando descartada. Cada chamada viu o documento inteiro, sem histórico ou ferramentas disponíveis ao modelo. O controlador chamou as duas funções Python pelo registro do Hermes. Nenhuma ação externa foi executada.

O campo de citação veio após os fatos. Pedimos a linha inteira para preservar o contexto de negações e correções. A verificação exigiu texto idêntico, sem o número da linha. Uma linha repetida para justificar o pedido e o evento contou como duas transcrições distintas. Para o pedido, o acerto conjunto da citação e do fato exige também tipo e linha de referência corretos. Para um evento, exige rótulo e data ou ausência de data corretos. O critério é uma comparação com anotações sintéticas de agentes, sem julgamento humano.

O [avaliador](analyze.py) separa a decisão bruta, a checagem comum do tipo e das datas e a decisão final. O efeito de pedir a citação inclui instrução, formato e geração mais longa. Compare a etapa comum à final, dentro de uma condição, para isolar o veto literal. O campo reference_matches inclui a checagem comum. O [reteste](recheck.py) separa o cálculo sobre os fatos de referência e o veto. Os intervalos usam os ganhos e perdas pareados dos 24 documentos. As repetições medem estabilidade.

## English

Both factors varied on the same documents. Compare 00 with 10 and 01 with 11 to measure removal of the date. Compare 00 with 01 and 10 with 11 to measure the quote requirement. Interaction describes how the effect of quoting changed when we removed the date. Cell order rotated with each document. The second run reversed document order.

The [controller](run_source.py) loaded the original skill in Hermes and replaced only the verified instruction body as needed. The first call identified the request type and line. Three other calls each labeled one event and extracted its deadline date, including discarded dates. Each call saw the full document without history or model-accessible tools. The controller called two Python functions through the Hermes registry. It performed no external action.

The quote field followed the facts. We requested the entire line to retain negations and corrections. The check required identical text without the line number. Repeating a line to support both request and event counted as two separate transcriptions. Joint quote and fact accuracy requires the right request type and reference line or, for an event, the correct label and date or date absence. This compares outputs with synthetic agent annotations. No human rating took place.

The [scorer](analyze.py) separates raw decisions, common checks for type and dates, and final decisions. Requesting quotes changes instructions, output format and generation length. Compare the common and final stages within a condition to measure how many answers the exact quote check withheld. The reference_matches field includes the common checks. The [recheck](recheck.py) separates the rule calculation on reference facts from the veto. Intervals use paired gains and losses across 24 documents. Repetitions measure stability.

## Execução local / Local run

Apple M6 · 16 GiB · macOS 27.2.1 · Hermes Agent 1.0.8 · llama.cpp b12969 · Q4_K_M · [Pesos e hashes / Weights and hashes](../diagnostic/run.py) · [Adaptador / Adapter](transport.py). Qwen3.5 4B, Granite 3.3 2B Instruct, Phi-4 Mini Instruct.

|Medida / Measure|Qwen|Granite|Phi|
|---|---:|---:|---:|
|Tokens de entrada por chamada / Input tokens per call|510–639|626–781|468–576|
|Mediana / Median, ms (00, 10, 01, 11)|2597, 2496, 4461, 4483|1861, 1769, 3407, 3353|1917, 1922, 3566, 3721|
|p95, ms (00, 10, 01, 11)|3037, 2865, 5378, 5326|1989, 1982, 3916, 3820|2100, 2002, 4677, 4563|
|Decisão final válida idêntica nas três rodadas, de 24 / Same valid final answer in three runs, of 24 (00, 10, 01, 11)|12, 15, 0, 0|0, 0, 0, 0|0, 0, 0, 0|

**PT** · 3.456 chamadas principais, 2.064.000 tokens de entrada e 66.794 de saída. Excluímos 144 chamadas de pré-teste. Tempo por documento incluindo quatro chamadas e verificações, 72 observações por condição e modelo, sem carga do servidor. Maior memória residente observada do servidor na rodada principal de 6,69 GiB. R$ 0 em serviços. Energia, desgaste e tempo humano sem estimativa financeira. Nenhuma condição atingiu todos os critérios. A [demonstração v2](https://mbpaschoal.github.io/ai-reliability-lab/v2/) continua separada.

**EN** · 3,456 main calls, 2,064,000 input and 66,794 output tokens. Excluded 144 preflight calls. Time per request includes four calls and checks, with 72 observations per cell and model excluding server startup. Peak sampled server RSS in the main run was 6.69 GiB. Service charges were R$ 0. Electricity, wear and human time were not priced. No condition met all criteria. The [v2 demo](https://mbpaschoal.github.io/ai-reliability-lab/v2/#en) remains separate.

**PT** · Execute nesta pasta com Python 3.9 para conferir o resumo, recalcular os indicadores de qualidade e testar as regras. A inferência exige o ambiente isolado e os modelos locais. Os tempos dependem de registros privados.

**EN** · Run in this directory with Python 3.9 to verify the summary, recompute quality metrics and test the rules. Inference requires the isolated environment and local weights. Timing depends on private logs.

```sh
python3 -B -m unittest test_source
python3 -B check_results.py
python3 -B recheck.py
```
