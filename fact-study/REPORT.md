# Quem decide a prioridade? / Who sets priority?

[English](#english) · [Método / Method](METHOD.md) · [Plano congelado / Frozen plan](PLAN.md) · [Resultados / Results](results.json) · [Casos / Cases](holdout.json) · [Créditos / Credits](../CREDITS.md)

## Português

**Mantenha a decisão com uma pessoa.** O Python reproduziu as 24 decisões quando recebeu os fatos de referência. Com a extração dos modelos, o fluxo final se absteve nas oito urgências em cada família. Em uma operação, esses pedidos ainda precisariam chegar a alguém a tempo. O teste não enviou pedidos nem mediu atrasos reais.

O Hermes coordenou dois fluxos nos mesmos 24 pedidos fictícios inéditos em português. Em B, a IA leu a política e decidiu. No novo fluxo, a IA extraiu fatos, o Python aplicou as regras e produziu o resultado bruto. A conferência literal das fontes reteve respostas inconsistentes. Chamamos o resultado final de E. A tabela mostra acertos na primeira rodada. Para acertar o pedido completo, era preciso acertar tipo, prioridade e linha que justificava a decisão.

|Modelo|Completo B → bruto → E, de 24|Prioridade B → bruto → E, de 24|Urgências em E, de 8|Revisões obrigatórias em E, de 8|Respostas emitidas em E|Erradas entre as emitidas|
|---|---:|---:|---:|---:|---:|---:|
|Qwen|7 → 11 → 6|9 → 20 → 7|0|2|7/24|1/7|
|Granite|2 → 2 → 0|13 → 17 → 0|0|0|1/24|1/1|
|Phi|2 → 4 → 0|7 → 17 → 0|0|0|0/24|Sem respostas|

**O que falhou.** Qwen acertou a prioridade das oito urgências antes da conferência. Em cinco, a conferência encontrou problemas de data e, nas outras três, faltou o termo de tipo na linha selecionada. O veto se aplicava ao documento inteiro. Retirar a conferência também seria arriscado. Mesmo antes dela, Qwen reconheceu apenas quatro das oito revisões obrigatórias.

**Uma falha que passou pela conferência.** Em L17, a terceira linha dizia que faltava a folha de prazo e que ninguém confirmou a data. O Granite marcou as três linhas como rotina. Como não havia datas para contradizer a extração, o Python aceitou prioridade normal nas três repetições. A política exigia revisão. Já o Qwen inseriu na segunda linha a data 21/06/2026. Essa data aparece no exemplo da [instrução](extraction.md) e em nenhum dos 24 pedidos. Ela apareceu em cinco das 14 linhas sem data nas quais o Qwen acrescentou uma. É uma pista sobre o exemplo. Não houve comparação sem ele para testar a causa.

Veja os detalhes bilíngues abaixo. Uma abstenção conta como erro de cobertura. A indicação explícita de revisão é uma decisão prevista na política. O laboratório não avaliou documentos reais nem autorizou automação. A [demonstração no navegador](https://mbpaschoal.github.io/ai-reliability-lab/v2/) continua reproduzindo o estudo original da v2.

## English

**Keep a person in charge of priority.** Python reproduced all 24 decisions when given the reference facts. With model-extracted facts, the final workflow withheld all eight urgent requests for each family. In practice, someone would still need to see them in time. The study forwarded no requests and measured no real delays.

Hermes coordinated two workflows on the same 24 previously unseen synthetic requests in Portuguese. In B, the model read the procedure and decided. In the new workflow the model extracted facts, then Python applied the rules to produce the raw decision. A literal source check withheld inconsistent answers. E is the final result. The table shows first-pass matches. An exact match requires the request type, priority and supporting line to be correct together.

|Model|Exact B → raw → E, of 24|Priority B → raw → E, of 24|Urgencies in E, of 8|Mandatory reviews in E, of 8|Answers issued in E|Wrong among issued|
|---|---:|---:|---:|---:|---:|---:|
|Qwen|7 → 11 → 6|9 → 20 → 7|0|2|7/24|1/7|
|Granite|2 → 2 → 0|13 → 17 → 0|0|0|1/24|1/1|
|Phi|2 → 4 → 0|7 → 17 → 0|0|0|0/24|No answers|

**Where the workflow failed.** Qwen identified all eight urgent requests before the check. Five had date issues and three lacked the request type word on the selected line. The veto applied to the whole document. Removing the check would also carry risk. Even before the check, Qwen identified only four of eight mandatory reviews.

**One error survived the check.** In L17, line three said the deadline sheet was missing and nobody had confirmed a date. Granite marked all three lines as routine. With no dates to contradict the extraction, Python accepted normal priority in all three runs. The policy required review. Qwen inserted 21 June 2026 on line two. That date appears in the [instruction example](extraction.md) and none of the 24 requests. It accounted for five of the 14 dates Qwen added to undated lines. We did not run a condition without that example to test causality.

Abstentions count as misses. An explicit review label is a policy decision. This study used no real documents and did not clear any workflow for automation. The [browser demo](https://mbpaschoal.github.io/ai-reliability-lab/v2/#en) still replays the original v2 study.

## Fatos e desempenho / Facts and performance

|Acertos na extração / Extraction matches|Qwen|Granite|Phi|
|---|---:|---:|---:|
|Tipo / Type|20/24|12/24|12/24|
|Linha do pedido / Request line|22/24|7/24|7/24|
|Evento / Event|47/72|21/72|16/72|
|Data ou ausência / Date or absence|56/72|37/72|31/72|
|Data presente correta / Correct date when present|29/31|15/31|16/31|
|Evento e data / Event and date|46/72|16/72|13/72|
|Todos os fatos / All facts|4/24|0/24|0/24|

|Erros e recursos / Errors and resources|Qwen|Granite|Phi|
|---|---:|---:|---:|
|Datas omitidas / Omitted dates|2/31|1/31|1/31|
|Datas trocadas / Wrong dates|0/31|15/31|14/31|
|Datas acrescentadas / Spurious dates|14/41|19/41|26/41|
|Acertos ganhos e perdidos de B para E / Exact gains and losses from B to E|6 / 7|0 / 2|0 / 2|
|Diferença e intervalo de 90% em pontos percentuais / Difference and 90% interval in percentage points|−4.2 [−41.3, 34.1]|−8.3 [−27.0, 13.2]|−8.3 [−27.0, 13.2]|
|Respostas válidas idênticas nas três rodadas B → E / Same valid answer across three runs B → E|20 → 7 of 24|24 → 1 of 24|17 → 0 of 24|
|Tempo mediano B → E / Median time B → E (ms)|509 → 2621|343 → 1628|370 → 1655|
|p95 B → E (ms)|566 → 3063|385 → 2000|380 → 2055|
|Entrada por chamada / Input tokens per call|min 507 – max 587|min 612 – max 717|min 463 – max 527|

**PT** · O Qwen acertou dois pedidos completos em E com fatos imperfeitos, L04 e L22. Repetir uma resposta também pode perpetuar um erro, como em L17. Os intervalos pareados são ilustrativos. Todos ultrapassam a margem de equivalência de ±5 pontos. A amostra foi escolhida para testar exceções, com oito casos por prioridade. As repetições medem estabilidade e não aumentam a amostra. Nenhum fluxo cumpriu todos os critérios do plano.

**EN** · Qwen got two final decisions right in E despite imperfect facts, L04 and L22. A stable answer can also repeat an error, as in L17. The illustrative paired intervals all extend beyond the ±5 point equivalence margin. We deliberately sampled exceptions, with eight cases per priority. Repetitions test stability and do not increase sample size. No workflow met all planned criteria.

**PT** · 1.080 inferências locais, cinco por par, com 612.645 tokens de entrada e 7.891 de saída. Outras 45 chamadas de pré-teste ficaram fora da amostra. Pico observado de memória residente do servidor de 6,70 GiB. R$ 0 em serviços. Energia, equipamento e tempo de revisão humana sem medição de custo.

**EN** · 1,080 local inferences, five per pair, with 612,645 input and 7,891 output tokens. Another 45 preflight calls were excluded. Peak sampled server RSS was 6.70 GiB. Service charges were R$ 0. We did not price electricity, hardware or human review time.
