# Por que os modelos erraram? · Why did the models fail?

[Português](#português) · [English](#english) · [Resultados / Results](results.json) · [Procedimento / Policy](../benchmark/business-rules-v1.md) · [Casos inéditos / Fresh cases](holdout.json)

## Português

Comparamos 24 pedidos já conhecidos (H) e 12 inéditos (J) em conjuntos separados.

**Manter a revisão humana.** O mesmo procedimento produziu erros diferentes em cada modelo. A forma de responder mudou quais pedidos receberam a classificação correta. Retirar apenas os marcadores de título do Markdown não trouxe ganho consistente. Nenhuma das configurações testadas passou pelos critérios de liberação.

- **O que derrubou a nota?** Um acerto completo exige tipo, prioridade e linha de evidência corretos ao mesmo tempo. Nos 12 pedidos inéditos, o Granite acertou o tipo e a prioridade juntos em 7. Só 2 também citavam a linha correta. Em J11 há dois prazos incompatíveis. A regra exige revisão e a segunda linha do conflito. O Granite pediu revisão, mas citou a primeira linha. O Qwen classificou como urgente. O Phi pediu revisão, mas errou o tipo e a linha.
- **O Markdown ajudou?** Nos casos inéditos, passar da instrução genérica ao procedimento completo levou o Qwen de 1 para 5 acertos, o Granite de 2 para 2 e o Phi de 1 para 3. Já remover só os sinais de título levou os totais de 5, 2 e 3 para 4, 2 e 3. Os modelos receberam o texto. Trocar a extensão do arquivo não foi uma condição do teste.
- **O código curto atrapalhou?** No Qwen, inserir espaços entre os códigos deu seis ganhos e uma perda em H, e dois ganhos sem perda de acerto completo em J. Mas em J a identificação das revisões obrigatórias caiu de 1/3 para 0/3. O intervalo ilustrativo de 90% para a diferença de acerto completo em J vai de −24,4 a +48,4 pontos percentuais. No Granite, os espaços levaram a 0/12 apesar de 12/12 trios estáveis. O Phi passou de 3 para 2 acertos. Os três tokenizadores codificaram cada um dos seis pares de letras como um único token ao ler o par isolado. Por exemplo, AU2 pode juntar tipo e prioridade. A análise não identifica a sequência efetivamente amostrada nem prova que a tokenização causou os erros.
- **E se liberarmos a resposta?** Pedimos as mesmas palavras sem obrigar a estrutura na geração. Em H, 12, 24 e 19 respostas, respectivamente, ficaram fora do contrato. Na [contraprova](followup.json), 72/72 respostas tiveram o mesmo hash. Aceitar variações de caixa, espaços e ponto final recuperou um acerto do Qwen, nenhum do Granite e um do Phi. Três saídas do Granite atingiram o limite de geração nessa passagem. Não sabemos quantas respostas inválidas expressavam a decisão certa em outro formato.
- **A política nova entrou em vigor?** A versão v2 passou a tratar amanhã como urgente. Com o código compacto, nenhum dos três modelos exibiu a mudança correta de normal para urgente nos seis casos alterados de H ou nos três de J na primeira passagem. Uma resposta que já dizia urgente pode passar a valer sem mudança de comportamento. Em palavras houve uma transição correta do Phi em H e uma do Granite em J.

**Decisão prática.** Separar a prioridade da evidência na revisão e conferir primeiro os prazos conflitantes. Medir cada nova combinação de modelo e formato antes de trocar. Uma fila mais barata ou respostas mais estáveis ainda podem ocultar uma urgência perdida.

## English

We tested 24 familiar requests (H) and 12 fresh ones (J) separately.

**Keep human review.** The same procedure led to different errors across models. Changing the response format changed which requests were handled correctly. Removing Markdown heading markers produced no consistent gain. No tested configuration met the release criteria.

- **Scoring.** A full match requires the correct type, priority and evidence line together. Granite got type and priority right on 7 of 12 fresh requests. Only 2 also cited the right line. In J11 two deadlines conflict. The rule requires review and the second conflicting line. Granite requested review but cited the first line. Qwen flagged urgency. Phi requested review but missed both type and line.
- **Policy.** Going from generic instructions to the full procedure moved fresh matches from 1 to 5 for Qwen, 2 to 2 for Granite and 1 to 3 for Phi. Removing heading markers alone changed 5, 2 and 3 to 4, 2 and 3. Models received text. We did not compare file extensions.
- **Format.** Spacing out the codes gave Qwen six gains and one loss on H and two gains without a full-match loss on J. Mandatory review recall on J still fell from 1/3 to 0/3. The illustrative 90% interval for the change in joint accuracy on J spans −24.4 to +48.4 percentage points. Granite scored 0/12 with 12/12 stable triples. Phi fell from 3 to 2. Each tokenizer encoded all six isolated letter pairs as single tokens, so AU2 can bundle type and priority. This does not establish which tokens were sampled or what caused each error.
- **Unconstrained generation.** With the same words requested and no grammar, 12, 24 and 19 outputs respectively violated the contract on H. The [follow-up](followup.json) reproduced 72/72 output hashes. Allowing capitalization, whitespace and a trailing period recovered one full match for Qwen, none for Granite and one for Phi. Three Granite outputs reached the generation limit on this pass. Invalid text could still contain a correct decision in a different format.
- **Policy change.** The updated policy made tomorrow urgent. With compact codes, no model correctly switched from normal to urgent on the six changed H cases or the three changed J cases on the first seed. An existing urgent answer can become correct without a behavioral change. With words, Phi made one correct transition on H and Granite one on J.

**Decision.** Review priority separately from evidence and check conflicting deadlines first. Evaluate each model and output contract before switching. Lower costs and higher consistency can hide missed urgent requests.

## Primeira passagem · First pass

Primeira tabela de cada conjunto mostra acertos completos. A segunda detalha a política v1 com saída compacta. U e R contam urgências e revisões detectadas. Estabilidade e latência usam as três sementes. AU2 representa o formato, não uma resposta esperada para todos os casos.

The first table per set counts full matches. The second breaks down the compact v1 baseline. U and R count urgent requests and mandatory reviews detected. Stability and latency cover all three seeds. AU2 illustrates the format. Expected answers vary by case.

### H · n = 24

|Condição / Arm|Qwen|Granite|Phi|
|---|---:|---:|---:|
|Genérica / Generic|2|3|2|
|P1–P3|4|0|3|
|AU2|4|2|3|
|Sem # / No #|6|2|3|
|A U 2|9|1|4|
|Palavras / Words|7|2|6|
|Livre / Free|3|0|2|
|Etapas / Steps|5|1|6|
|Validador / Post-check|4|2|3|
|AU2 v2|6|3|4|
|Palavras v2 / Words v2|10|1|6|

|Modelo / Model|Tipo / Type|Prioridade / Priority|Linha / Line|U|R|Falsas U / False U|Estáveis / Stable|Mediana / Median ms|p95 ms|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Qwen|23|10|12|6/6|1/6|12|15|375|442|
|Granite|22|12|6|3/6|5/6|7|20|260|265|
|Phi|17|10|12|5/6|0/6|9|21|275|287|

### J · n = 12

|Condição / Arm|Qwen|Granite|Phi|
|---|---:|---:|---:|
|Genérica / Generic|1|2|1|
|P1–P3|2|2|3|
|AU2|5|2|3|
|Sem # / No #|4|2|3|
|A U 2|7|0|2|
|Palavras / Words|5|1|4|
|Livre / Free|3|0|1|
|Etapas / Steps|6|1|5|
|Validador / Post-check|5|2|3|
|AU2 v2|8|3|4|
|Palavras v2 / Words v2|6|2|0|

|Modelo / Model|Tipo / Type|Prioridade / Priority|Linha / Line|U|R|Falsas U / False U|Estáveis / Stable|Mediana / Median ms|p95 ms|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Qwen|10|6|10|3/3|1/3|6|10|439|452|
|Granite|9|8|3|2/3|2/3|3|11|263|267|
|Phi|9|7|6|3/3|1/3|5|11|276|285|

## Método e limites · Method and limits

**PT** · Executamos Qwen3.5 4B, IBM Granite 3.3 2B Instruct e Microsoft Phi-4 Mini Instruct, todos GGUF Q4_K_M, num Mac M6 de 16 GiB, com llama.cpp b12969, quatro threads e contexto de 2.048 tokens. O motor usou os modelos de conversa nativos de Granite e Phi e o mesmo texto de controle do Qwen da v2. O arquivo entra no contexto como texto. O nome e a extensão não são enviados. O teto de geração subiu de 8 para 32 tokens para acomodar palavras. As 372 saídas comparáveis do Qwen e suas 93 verificações posteriores coincidiram com as da v2.

Usamos 43 pedidos fictícios por condição, com três para desenvolvimento, quatro regressões conhecidas, 24 casos já abertos (H) e 12 inéditos (J). Dois agentes diferentes criaram e conferiram o gabarito de J antes da inferência. Cada combinação de modelo, condição e caso teve três sementes. A primeira mede qualidade e as demais ajudam a testar repetibilidade. Total de 3.870 inferências e 387 pós-checagens, sem incluir os 90 testes de desenvolvimento prévios nem as 72 chamadas exploratórias adicionais em H. API de R$ 0. Eletricidade e depreciação sem medição. Tempos locais por chamada, incluindo geração, sem carregar o modelo. Downloads simultâneos à execução do Qwen podem ter afetado os tempos.

Uma falha em urgência ou revisão obrigatória em qualquer repetição veta a liberação. Saídas inválidas e abstenções também bloqueiam. O estudo compara configurações concretas. Tamanho, treinamento, tokenizador e modelo de conversa variam juntos. A versão em etapas muda a ordem, explicita o prazo de amanhã e retira exemplos. O teste sem marcadores preserva o conteúdo. As amostras são pequenas e intencionais. Os intervalos de 90% para ganhos menos perdas são ilustrativos, sem ajuste entre contrastes. Não demonstramos equivalência dentro de ±5 pontos percentuais.

**EN** · We ran Qwen3.5 4B, IBM Granite 3.3 2B Instruct and Microsoft Phi-4 Mini Instruct locally on a 16 GiB M6 Mac. All used Q4_K_M, llama.cpp b12969, four threads and a 2,048-token context. Granite and Phi used their embedded chat templates. Qwen retained the previous wrapper. The model receives the policy text without the filename or extension. Raising the generation cap from 8 to 32 tokens accommodated words. All 372 comparable Qwen predictions and 93 post-checks matched the previous run.

Each condition covered 43 fictional requests, including three development cases, four known regressions, 24 previously opened cases (H) and 12 fresh cases (J). Separate agents wrote and checked J before inference. The first seed measures quality. The other two help measure consistency. We ran 3,870 calls and 387 post-checks, excluding 90 preliminary development calls and 72 exploratory H replays. API charges were zero. Electricity and depreciation were unmeasured. Per-call latency includes generation and excludes loading. Concurrent downloads may have affected Qwen timings.

Any missed urgency or mandatory review, invalid output or abstention on any seed blocks release. Scale, training, tokenizer and chat template vary together. Steps reorders the policy, spells out the tomorrow rule and removes examples. Removing heading markers preserves wording. These small purposive samples support illustrative 90% intervals for paired gains minus losses, without adjustment across contrasts. They do not establish equivalence within ±5 percentage points.

## Reprodução local · Local reproduction

[Protocolo / Protocol](PLAN.md) · [SHA-256](freeze.json) · [Fontes e licenças / Sources and licenses](../CREDITS.md) · [Pós-teste / Follow-up](FOLLOWUP.md)

Com os três arquivos verificados em diretório temporário privado, nomeados qwen.gguf, granite.gguf e phi.gguf, defina SERVER como o caminho do executável fixado e WORK como o caminho desse diretório em /private/tmp. Use saídas novas. A reserva agora é pública e uma repetição não cria outra amostra inédita.

Use a private folder under /private/tmp with the verified files named qwen.gguf, granite.gguf and phi.gguf. Set SERVER to the pinned macOS executable and WORK to that folder. Use fresh output paths. J is now public. A rerun cannot restore its holdout status.

```sh
set -e
umask 077
for m in qwen granite phi
do
  python3 -B diagnostic/run.py "$SERVER" "$WORK" "$m" "$WORK/$m-probe.jsonl" --probe
  python3 -B diagnostic/run.py "$SERVER" "$WORK" "$m" "$WORK/$m.jsonl"
done
python3 -B diagnostic/analyze.py "$WORK" > "$WORK/results.json"
python3 -B diagnostic/format_check.py "$SERVER" "$WORK" "$WORK/format.jsonl"
(cd diagnostic && python3 -B -m unittest test_diagnosis)
```
