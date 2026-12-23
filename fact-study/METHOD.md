# Da linha à decisão / From source line to decision

[Relatório / Report](REPORT.md) · [Protocolo / Plan](PLAN.md) · [Versões e licenças / Versions and licenses](../CREDITS.md)

## Português

Em cada pedido, o Hermes carregou as instruções e conduziu os turnos do modelo local com o [adaptador da v2.2](../agent-study/experiment.py). O [controlador](worker.py) definiu a sequência. No controle B o modelo recebeu a [política](../benchmark/business-rules-v1.md) e respondeu em uma chamada. Em E recebeu uma [instrução de extração](extraction.md) em quatro chamadas independentes, sempre com as três linhas. A primeira procurou o tipo e a linha do pedido. Cada uma das outras classificou um evento e copiou uma data de uma linha específica. A gramática limitou os formatos possíveis.

O controlador chamou duas funções [Python](policy.py) pelo registro do Hermes. A primeira resolveu a prioridade e a linha que a justifica. A segunda conferiu a presença do termo de tipo e das datas nas linhas indicadas. Uma inconsistência reteve a resposta inteira. A linha do pedido e a da prioridade podem ser diferentes. O modelo não escolheu as ferramentas. Uma data correta pode pertencer a um prazo cancelado. A classificação desse evento ainda depende da IA.

O [gabarito](holdout.json) foi preparado e conferido por agentes distintos antes da rodada. O executor recebeu só as linhas projetadas por [design.py](design.py). O teste com fatos de referência, feito depois, separa o cálculo da leitura do texto. A diferença entre B e E inclui alterações de instrução, formato, número de chamadas e lógica. Só a comparação entre o resultado bruto e E isola a conferência literal.

## English

Hermes loaded the instructions and ran the local model turns using the [v2.2 adapter](../agent-study/experiment.py). The [controller](worker.py) fixed their order. In control B the model read the [policy](../benchmark/business-rules-v1.md) and answered in one call. In E it received [extraction instructions](extraction.md) in four independent calls, each with all three lines. The first identified the current request type and its source line. Each remaining call labeled one line's event and copied its date. A grammar constrained the response format.

The controller invoked two [Python functions](policy.py) through the Hermes registry. The first determined priority and its supporting line. The second checked the type word and dates against their cited lines. A mismatch withheld the full answer. The request line can differ from the priority evidence line. The model had no choice of tools. A correctly copied date could belong to a canceled deadline. Interpreting that event still depends on the model.

Separate agents prepared and checked the [reference](holdout.json) before the run. The worker saw only the lines projected by [design.py](design.py). Running Python on reference facts afterward separates calculation from text interpretation. B and E differ in instructions, output format, number of calls and logic. Only the raw result versus E isolates the literal check.

## Configuração / Setup

|Parâmetro / Parameter|Valor / Value|
|---|---|
|Plataforma / Platform|Apple M6 · 16 GiB · macOS 27.2.1 · Python 3.14.9 (Hermes), 3.9.6 (scoring)|
|Motor / Engine|Hermes Agent 1.0.8 · llama.cpp b12969 · 4 threads · Unix socket · offline|
|Modelos / Models|Qwen3.5 4B, Granite 3.3 2B Instruct, Phi-4 Mini Instruct · Q4_K_M · [SHA-256](../diagnostic/run.py)|
|Amostragem / Sampling|temperature 0.2 · top-k 20 · top-p 0.9 · seeds 71, 137, 239|
|Contexto / Context|65,536 tokens · KV Q8_0 · input ≤2,016 · output ≤32 · no prompt caching|
|Tempo / Timing|72 pedidos por fluxo e modelo / 72 requests per arm and model · wall time · p95 nearest rank · exclui carga do modelo / excludes model loading|

**Verificação local** · Na pasta deste estudo, execute os comandos abaixo com Python 3.9 e a biblioteca padrão. Eles validam os arquivos congelados, testam as regras e recalculam as decisões da primeira rodada a partir dos fatos publicados. O código de inferência depende de um ambiente descartável com o motor offline, bibliotecas, duas skills e modelos locais. O repositório contém os resultados por caso e omite os registros privados de execução. O verificador compara o resumo ao hash publicado no código e recalcula os critérios de decisão. A latência depende dos registros privados. Os comandos não repetem a inferência.

**Local checks** · Run these commands in this directory with Python 3.9 and its standard library to verify the frozen files, test the rules and recompute first-pass decisions from published facts. Inference requires a disposable environment with the offline engine, libraries, two skills and local weights. This release includes case results and omits private run logs. The checker compares the summary with the hash embedded in the code and recomputes the decision gates. Timing depends on the private records. The checks do not rerun inference.

```sh
python3 -B design.py > /dev/null
python3 -B -m unittest test_facts
python3 -B check_results.py
```
