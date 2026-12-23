# FACT02 · Plano anterior à abertura / Plan before first use

**PT** · Comparar o efeito de retirar a data concreta dos exemplos com o de exigir a transcrição da linha de origem. Dois agentes prepararam e conferiram, separadamente da implementação, 24 novos documentos fictícios em português. Quatro casos por combinação de tipo e prioridade, quatro conflitos ativos e quatro resolvidos. Sem anotação humana. Três pedidos antigos servem apenas para verificar o funcionamento. Entregar ao executor só as três linhas de cada pedido. Não ajustar com M.

**EN** · Test removing the calendar date from examples and requiring a verbatim source line. Separate agents wrote and checked 24 new synthetic Portuguese documents independently of the implementation. Four requests per type and priority combination, four active and four resolved conflicts. No human annotations. Three older requests are preflight checks only. Give the worker only the three lines of each document. No tuning on M.

|Condição / Cell|Exemplo / Example|Citação / Quote|
|---|---|---|
|00|[Original](../fact-study/extraction.md) · 21/06/2026|Não / No|
|10|[DD/MM/AAAA](undated.md)|Não / No|
|01|Original|[Linha inteira / Entire line](citation.md)|
|11|DD/MM/AAAA|Linha inteira / Entire line|

**PT** · Substituir a data de calendário nos dois lados do mesmo exemplo. Preservar exemplos relativos, datas dos documentos e data de referência 10/06/2026. Nos pedidos de citação, acrescentar instrução e campo após a resposta. Conferir a linha indicada pelo modelo para o pedido e a linha solicitada para cada evento. Comparar literalmente, sem remover espaços, pontuação ou acentos. Máximo de 78 caracteres. Medir também se a linha selecionada e o conteúdo factual estão certos. Uma citação correta não garante interpretação correta.

**EN** · Replace the calendar date on both sides of the same example. Keep relative dates, document dates and the 10 June 2026 reference day fixed. Citation cells add an instruction and an output field after the answer. Compare the request quote with the line selected by the model and each event quote with its assigned line. Exact comparison including whitespace, punctuation and accents. Maximum 78 characters. Score line selection and factual accuracy separately. A matching quote cannot establish correct interpretation.

1. Use [the same three models](../diagnostic/run.py), [Hermes adapter](../agent-study/experiment.py) and [Python rules](../fact-study/policy.py) as FACT01. Four independent calls per cell with fresh context. Raise the output cap uniformly to 128 tokens. Input ≤2,016 tokens, 65,536 context, KV Q8_0, temperature 0.2, top-k 20, top-p 0.9. One offline server at a time. Shuffle once with Python 3.9 Random(2401), reverse for seed 137, rotate cell order by position and run.
2. Seed 71 for quality. Seeds 137 and 239 for repeatability and critical failures. Score exact facts per document, event and date per line, omissions and wrong values per dated line, spurious dates per undated line, and occurrences of the example date. For citation cells report exact transcriptions out of 96 and correct facts with supporting quotes. Use the independent labels to evaluate meaning.
3. Score type, priority, evidence and exact decisions out of 24 at three points. Raw Python decision, common literal checks from FACT01, then final decision including quotation veto where requested. Abstentions count as misses. R is an explicit review decision. Report coverage and errors among answers.
4. Primary measure is exact final decisions per model. Pair 00→10, 00→01, 10→11, 01→11 and 00→11 using [illustrative 90% bounds](../benchmark/score.py), equivalence margin ±5 percentage points. Report interaction (11−10)−(01−00) in percentage points. Also compare exact facts and spurious dates. Lines, models and repeated runs do not increase the document count. No population inference.
5. Block automation on any U or R miss, abstention or invalid result on any run. Require perfect reference replay, 95% exact and stable valid decisions, p95 ≤5 s per document and sampled server RSS <8 GiB. Internal thresholds. Fail closed on incomplete batches. Keep failed attempts separate. No external service charges or real actions.
