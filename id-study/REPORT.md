# Vale trocar o fluxo de extração? / Should we switch extraction workflows?

[English](#english) · [Demonstração / Demo](https://mbpaschoal.github.io/ai-reliability-lab/v3/) · [Plano / Plan](PLAN.md) · [Método / Method](METHOD.md) · [Resultados / Results](results.json) · [Créditos / Credits](../CREDITS.md)

## Português

**Mantenha a revisão humana e bloqueie a troca.** Nos 24 pedidos inéditos, o Qwen passou de 5 para 7 acertos completos. Ganhou cinco casos e perdeu três. O novo fluxo deixou de reconhecer duas urgências que o anterior acertava, N04 e N15. Também perdeu duas revisões obrigatórias, N09 e N23. A mediana caiu de 2,82 para 1,93 segundos. O ganho de tempo não justifica esses riscos.

O fluxo anterior B repetiu a condição 10 da v2.4, com DD/MM/AAAA no exemplo e sem citação obrigatória. No fluxo I, a IA selecionou o pedido e interpretou as linhas numeradas. O Python recuperou os originais e aplicou a [política](business-rules-v1.1.md). O Hermes coordenou os dois fluxos localmente. Cada acerto completo exige tipo, prioridade e linha de evidência corretos. Uma resposta retida conta como erro. Uma indicação explícita de revisão é uma resposta.

**Onde o fluxo falhou.** Em N04 e N15, o cálculo bruto do Qwen por IDs acertou a urgência e a linha. O verificador reteve N04 porque a IA atribuiu rotina sem apoio na linha 2. Em N15, a IA marcou uma correção sem data na linha 1. O filtro bloqueou as duas respostas inteiras. Já em N03, o Phi tratou a correção como um terceiro prazo vigente, sugeriu revisão e deixou passar a urgência.

**O teste conhecido M conta outra história.** Em 24 pedidos da v2.4, o Qwen caiu de 12 para 3 acertos completos nesta nova execução. Com os fatos de referência, o novo verificador deixou passar corretamente M04 e M22. Com os fatos do Qwen, reteve ambos. Em M07, o fluxo anterior sugeriu prioridade normal usando uma data invalidada. O novo detectou a divergência e reteve a resposta. Nenhum desses três pedidos recebeu a proposta urgente correta no resultado final por IDs. O fluxo anterior teve 11 acertos na execução histórica da v2.4. A repetição atual teve 12, portanto usamos os dois braços da execução atual para comparar.

**Troca de fornecedor.** No fluxo por IDs em N, trocar Qwen por Granite ou Phi perderia os sete acertos completos e as três urgências detectadas pelo Qwen. Os três falharam nos critérios de segurança. O ensaio compara implementações locais específicas e não classifica fornecedores em geral.

## English

**Keep human review and block the switch.** Across 24 fresh requests, Qwen rose from 5 to 7 exact matches. It gained five cases and lost three. The new workflow missed two urgent requests the previous one had detected, N04 and N15. It also lost two mandatory reviews, N09 and N23. Median time fell from 2.82 to 1.93 seconds. That speed gain cannot justify the risk.

Baseline B reran v2.4 condition 10 with DD/MM/AAAA in the example and no quote requirement. In workflow I the model selected the request and interpreted numbered lines. Python recovered originals and applied the [policy](business-rules-v1.1.md). Hermes coordinated both workflows locally. Exact matches require correct type, priority and supporting line. Withheld answers count as misses. An explicit review label is an answer.

**Where the workflow failed.** In N04 and N15, the raw ID-based calculation with Qwen got both urgency and evidence right. The checker withheld N04 because the model assigned an unsupported routine label to line two. In N15 the model marked an amendment without a date on line one. The check held both entire answers. In N03, Phi interpreted an amendment as a third active deadline, suggested review and missed the urgency.

**Known regression set M tells a different story.** Across 24 v2.4 requests, Qwen dropped from 12 to 3 exact matches in this run. With reference facts, the new checker correctly accepted M04 and M22. With Qwen's facts it withheld both. In M07 the previous workflow proposed normal priority using an invalidated date. The new checks caught the discrepancy and withheld the answer. None of these three requests received the correct urgent proposal in the final ID-based output. The previous workflow scored 11 in the historical v2.4 run and 12 in this rerun. The comparison uses both arms from the current run.

**Provider change.** Under the ID workflow on N, switching from Qwen to Granite or Phi would lose all seven exact matches and the three urgent cases Qwen detected. All three failed the safety criteria. The results apply to these local configurations and cannot rank providers in general.

## N · 24 pedidos inéditos / 24 fresh requests

Primeira rodada, de B para I. Cada modelo recebeu os mesmos documentos. / First pass, B to I. Each model processed the same documents.

|Métrica / Metric|Qwen3.5 4B|Granite 3.3 2B Instruct|Phi-4 Mini Instruct|
|---|---:|---:|---:|
|Linha do pedido / Request ID, 24|24 → 24|8 → 6|9 → 15|
|Evento / Event, 72|40 → 33|26 → 40|17 → 24|
|Data ou ausência / Date or absence, 72|55 → 64|31 → 54|27 → 65|
|Data de prazo correta / Correct deadline date, 34|27 → 32|20 → 18|17 → 34|
|Datas indevidas / Spurious dates, 38|10 → 6|27 → 2|28 → 7|
|Registro factual completo / Exact fact record, 24|3 → 3|0 → 0|0 → 0|
|Decisão bruta correta / Exact raw decision, 24|12 → 14|2 → 3|2 → 3|
|Decisão final correta / Exact final decision, 24|5 → 7|0 → 0|0 → 0|
|Urgências identificadas / Urgent detected, 8|2 → 3|0 → 0|0 → 0|
|Revisões identificadas / Mandatory reviews detected, 8|3 → 1|1 → 0|0 → 0|
|Urgências retidas / Urgent cases withheld, 8|4 → 5|8 → 8|8 → 7|
|Revisões retidas / Mandatory reviews withheld, 8|4 → 6|7 → 8|8 → 8|
|Abstenções / Abstentions, 24|13 → 16|23 → 24|24 → 23|
|Erros entre respostas emitidas / Wrong among answers issued|6/11 → 1/8|1/1 → 0/0¹|0/0¹ → 1/1|
|Resposta válida idêntica em três rodadas / Same valid answer across three runs, 24|11 → 8|1 → 0|0 → 1|
|Mediana / Median, ms|2821 → 1932|1945 → 1331|2026 → 1433|
|p95, ms|3198 → 2002|2085 → 1367|2099 → 1506|

¹ Nenhuma resposta emitida, taxa indefinida. / No answer issued, rate undefined.

**PT** · Em N, o intervalo pareado ilustrativo de 90% para a diferença no acerto completo do Qwen foi de −25,2 a +39,5 pontos percentuais, com estimativa de +8,3. Em Granite e Phi, diferença zero, intervalo de −14,2 a +14,2. Nenhum demonstra equivalência na margem de ±5 pontos. As repetições não ampliam a amostra e uma resposta estável pode estar errada. As [comparações entre modelos](switches.json) usam os mesmos pedidos em cada fluxo.

**EN** · On N, the illustrative 90% paired interval for Qwen’s change in exact matches was −25.2 to +39.5 percentage points, with an estimate of +8.3. Granite and Phi had zero difference with intervals of −14.2 to +14.2. None establishes equivalence at ±5 points. Repetition does not increase sample size. A stable answer can be wrong. [Model switches](switches.json) use the same requests per workflow.

## M · Regressão conhecida / Known regression

|Primeira e única rodada / Single run|Qwen|Granite|Phi|
|---|---:|---:|---:|
|Acertos completos / Exact matches, 24|12 → 3|0 → 0|0 → 0|
|Urgências / Urgent detected, 8|5 → 1|0 → 0|0 → 0|
|Revisões / Reviews detected, 8|1 → 0|0 → 0|0 → 0|
|Abstenções / Abstentions, 24|9 → 20|24 → 23|24 → 22|
|p95, ms|2933 → 1968|2051 → 1351|2057 → 1476|

**PT** · Com o gabarito factual, o cálculo reproduziu 24/24 decisões em N e 24/24 em M. A checagem anterior deixou passar 17/24 e 22/24, respectivamente. A nova deixou passar 24/24 em cada amostra. Isso não valida a interpretação do texto. O teste de um documento fictício adicional mostrou que um recebimento pode ser confundido com um prazo mesmo com IDs válidos.

**EN** · Given the reference facts, Python reproduced 24/24 decisions in N and 24/24 in M. The previous checks accepted 17/24 and 22/24 respectively. The new checks accepted 24/24 on each set. This does not validate text interpretation. An additional synthetic test showed that a date of receipt can still be mistaken for a deadline despite valid IDs.

## Recursos / Resources

**PT** · 2.304 chamadas principais e 72 de pré-teste. 1.178.000 tokens de entrada e 15.629 de saída na medição principal. Pico amostrado de memória residente do servidor de 6,68 GiB. Os tempos cobrem quatro chamadas e verificações, sem inicialização do servidor, 72 observações por modelo e fluxo em N e 24 em M. R$ 0 em serviços. Energia e custo humano não mensurados. Os pedidos são sintéticos. Não houve validação em documentos reais ou decisão em produção.

**EN** · 2,304 main calls and 72 preflight calls. Main run totals were 1,178,000 input tokens and 15,629 output tokens. Peak sampled server RSS was 6.68 GiB. Timing covers four calls and checks, excluding server startup, with 72 observations per model and workflow in N and 24 in M. Service charges were R$ 0. Electricity and human costs were not measured. All requests were synthetic. No real-document validation or production decision took place.
