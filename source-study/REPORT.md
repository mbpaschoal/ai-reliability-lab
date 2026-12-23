# Quando a IA copia o exemplo / When a model copies the example

[English](#english) · [Método / Method](METHOD.md) · [Plano / Plan](PLAN.md) · [Dados / Results](results.json) · [Gabarito / Reference](cases.json) · [Créditos / Credits](../CREDITS.md)

## Português

**Retire a data específica do exemplo e mantenha a revisão humana.** Trocar 21/06/2026 por DD/MM/AAAA eliminou a repetição dessa data nos três modelos. Outros erros de data persistiram. Exigir a transcrição de quatro linhas por pedido impediu o fluxo de emitir qualquer decisão. Um pedido urgente retido ainda precisa chegar a alguém em tempo.

O Hermes coordenou quatro versões nos mesmos 24 pedidos fictícios inéditos. A IA extraiu os fatos. O Python aplicou a política e conferiu as fontes. Cada acerto final exigiu tipo, prioridade e linha de evidência corretos. As abstenções contam como erros. A tabela mostra a primeira das três rodadas.

|Mudança|Qwen|Granite|Phi|
|---|---:|---:|---:|
|00 · Exemplo original|9/24|0/24|0/24|
|10 · Só retirar a data concreta|11/24|0/24|0/24|
|01 · Só exigir citação literal|0/24|0/24|0/24|
|11 · Combinar as duas mudanças|0/24|0/24|0/24|

**A melhora do Qwen tem limites.** Sem data concreta, acertou dois pedidos adicionais e deixou de perder duas urgências, passando de 3 para 5 das 8. As respostas erradas emitidas passaram de 4 em 13 para 5 em 16. Reconheceu apenas 1 das 8 revisões obrigatórias nas duas versões. Em M07, o prazo vigente venceu ontem. O Qwen descartou esse prazo e adotou uma data futura já invalidada. Classificou a urgência como normal nas três rodadas, com e sem a data no exemplo. Nos fluxos com Granite e Phi, os controles retiveram todas as respostas nas quatro condições da primeira rodada.

**O que a citação mudou.** Com a data original, o Qwen acertou 53 eventos em 72 linhas ao pedir citações, ante 42 sem elas. Acertou 12 decisões após os controles comuns. Nenhuma passou na exigência adicional das quatro transcrições exatas. O Granite copiou 42 de 96 linhas exatamente, mas só 11 cópias acompanharam um fato correto. A verificação de significado continua necessária.

**O próprio verificador errou.** Com fatos de referência, o Python acertou as 24 decisões. A checagem de fontes reteve duas urgências corretas. Em M04, confundiu a data de diagramação do manual com um prazo. Em M22, fez o mesmo com a data de emissão do protocolo. O primeiro auditor parou em M04. Uma segunda leitura separou o cálculo da checagem de fontes. Mantivemos todos os casos e os resultados originais.

**Reteste exploratório.** O Qwen acrescentou o número correto antes de 41 linhas em 01 e 42 em 11. Aceitar também esse formato nos resultados já gravados recuperaria apenas 2 e 1 decisões, respectivamente, todas corretas. Nenhuma no Granite ou Phi. Este [recálculo](recheck.py) não altera a avaliação inicial.

## English

**Remove the specific example date and keep human review.** Replacing 21 June 2026 with DD/MM/AAAA eliminated repetitions of that date across all three models. Other date errors persisted. Requiring four verbatim lines per request prevented the workflow from issuing any decisions. Someone still needs to see withheld urgent cases in time.

Hermes coordinated four versions on the same 24 fresh synthetic requests. The models extracted facts. Python applied the policy and checked sources. An exact final match required the correct type, priority and evidence line. Abstentions count as misses. The table shows the first of three runs.

|Change|Qwen|Granite|Phi|
|---|---:|---:|---:|
|00 · Original example|9/24|0/24|0/24|
|10 · Remove the calendar date only|11/24|0/24|0/24|
|01 · Require verbatim quotes only|0/24|0/24|0/24|
|11 · Both changes|0/24|0/24|0/24|

**Qwen's gains were limited.** Without the specific date, Qwen got two additional requests right and identified 5 of 8 urgent cases, up from 3. Incorrect answers rose from 4 of 13 issued to 5 of 16. It recognized only 1 of 8 mandatory reviews in both versions. In M07, the active deadline expired yesterday. Qwen discarded it and used an invalidated future date. It marked the urgent case as normal in all three runs, with and without the example date. In the Granite and Phi workflows, the checks withheld every answer in all four first-pass conditions.

**What quoting changed.** With the original example date, Qwen correctly labeled 53 events across 72 lines when asked for quotes, up from 42. It got 12 decisions right after the common checks. None met the additional four-quote requirement. Granite copied 42 of 96 lines exactly, but only 11 of those copies accompanied a correct fact. Meaning still needs verification.

**The checker also failed.** Given the reference facts, Python got all 24 decisions right. The source check withheld two correct urgent decisions. It mistook a manual's layout date in M04 and a filing receipt's issue date in M22 for deadlines. The first audit stopped at M04. A second audit separated policy accuracy from source checks. All cases and original outcomes remain in the analysis.

**Exploratory recheck.** Qwen added the correct line number to 41 quotes in 01 and 42 in 11. Allowing that prefix in the recorded answers would recover just 2 and 1 decisions respectively, all correct. It recovered none for Granite or Phi. This [recalculation](recheck.py) leaves the original scores unchanged.

## Resultados por mudança / Results by change

Na ordem 00, 10, 01, 11. A data do exemplo não aparece em nenhum documento. As 35 linhas sem data de prazo incluem datas incidentais. / Order is 00, 10, 01, 11. No document contained the example date. The 35 lines without a deadline date include incidental dates.

|Medição na primeira rodada / First-pass measure|Qwen|Granite|Phi|
|---|---|---|---|
|Repetições de 21/06/2026 em 72 campos / Example date repetitions in 72 fields|1, 0, 1, 0|2, 0, 4, 0|1, 0, 3, 0|
|Datas indevidas em 35 linhas / Spurious dates in 35 lines|6, 3, 5, 6|20, 20, 19, 17|26, 24, 30, 27|
|Datas corretas entre 37 / Correct dates of 37|34, 35, 37, 37|18, 18, 15, 15|16, 18, 16, 15|
|Fatos completos em 24 / Exact fact records of 24|3, 4, 8, 6|0, 0, 0, 0|0, 0, 0, 0|
|Decisões brutas corretas em 24 / Correct raw decisions of 24|13, 15, 12, 11|0, 1, 1, 1|1, 2, 0, 0|
|Acertos após controles comuns em 24 / Matches after common checks of 24|9, 11, 12, 10|0, 0, 0, 0|0, 0, 0, 0|
|Abstenções finais em 24 / Final abstentions of 24|11, 8, 24, 24|24, 24, 24, 24|24, 24, 24, 24|
|Citações exatas em 96, só 01 e 11 / Exact quotes of 96, only 01 and 11|23, 21|42, 41|4, 3|
|Citação e fato corretos em 96, 01 e 11 / Correct quote and fact of 96, 01 and 11|20, 16|11, 11|2, 1|

**PT** · Na primeira rodada, remover a data sem pedir citações gerou dois ganhos e nenhuma perda de acerto conjunto no Qwen. Diferença de +8,3 pontos percentuais, intervalo ilustrativo de 90% de −13,2 a +27,0. A interação entre as mudanças foi −8,3 pontos no Qwen e zero nos demais. O resultado depende do veto à resposta inteira. Sem evidência de equivalência dentro de ±5 pontos. A amostra dirigida não mede frequência de produção.

**EN** · On the first pass, removing the date without asking for quotes yielded two gains and no losses in exact matches for Qwen. The difference was +8.3 percentage points, with an illustrative 90% interval of −13.2 to +27.0. Interaction was −8.3 points for Qwen and zero for the other models. The result depends on withholding the whole answer. Equivalence within ±5 points was not established. This targeted sample cannot estimate live error rates.
