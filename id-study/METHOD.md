# Do documento ao analista / From document to analyst

[Relatório / Report](REPORT.md) · [Plano / Plan](PLAN.md) · [Regra / Policy](business-rules-v1.1.md) · [Créditos / Credits](../CREDITS.md)

## Português

**Entrada.** O [catálogo](resolve.py) associa a cada versão do pedido um identificador SHA-256. Os IDs locais 1, 2 e 3 apontam para intervalos de caracteres no texto original. O Python reconhece hoje, ontem, amanhã e datas no formato dia/mês/ano com quatro dígitos no ano. Localizar uma data não determina se ela é um prazo. O ensaio admite até uma expressão de data por linha.

**Interpretação.** O [controlador](runner.py) adapta o Hermes Agent em ambiente descartável. Cada fluxo usa quatro chamadas independentes ao mesmo modelo local. Em B, o código da condição 10 da v2.4 pede tipo, linha do pedido e uma classificação com data por linha. Em I, a IA escolhe o tipo e o ID do pedido atual. Em seguida, classifica cada ID como prazo, correção, descartado, rotina, incerto ou outro. O controlador fixa o ID que cada chamada deve interpretar. A IA não transcreve datas e não escolhe ferramentas. O Python vincula os papéis aos trechos da mesma versão e recupera as datas.

**Decisão.** As regras ficam no Markdown versionado. O Python verifica o arquivo e seus parâmetros e executa a implementação correspondente de [P1 a P4](../fact-study/policy.py). Alterar o texto exige revisar o código e repetir os testes. O Hermes despacha funções determinísticas e registra o resultado bruto e os motivos de retenção. O novo verificador procura sinais de cancelamento, data incidental, alteração e vigência. Essas pistas de linguagem têm cobertura limitada. Um ID válido pode apontar para a linha errada.

**Revisão.** O [encaminhamento simulado](review.py) mantém todas as propostas pendentes, inclusive as que acertaram. Uma abstenção retém a resposta. R indica necessidade explícita de revisão prevista na política. O [avaliador](assess.py) conta ambas as situações separadamente. O gabarito fica fora do executor. A gravação experimental falha diante de um lote incompleto. A retomada no navegador simula uma fila por IDs e não reinicia a inferência.

**Alternativa textual ao vídeo.** Abra Comparar versões. Confira os acertos por pedido, as urgências e as revisões. No Início, abra Ver prazo perdido. Em M07, compare o vencimento de ontem com a data invalidada da segunda linha. Troque a condição para Por ID e volte ao mesmo pedido. No Início, simule uma interrupção, retome o lote, confira uma proposta e passe ao papel de aprovador. Registre a necessidade de correção e reinicie. As premissas financeiras são hipotéticas e editáveis. O estudo não estima o custo humano de cada erro.

## English

**Input.** The [catalog](resolve.py) assigns a SHA-256 identifier to each document version. Local IDs 1, 2 and 3 point to character ranges in the original text. Python identifies Portuguese expressions for today, yesterday and tomorrow, and dates in dd/mm/yyyy format. Finding a date does not establish that it is a deadline. The study supports at most one date expression per line.

**Interpretation.** The [controller](runner.py) adapts Hermes Agent in a disposable environment. Each workflow makes four independent calls to the same local model. B runs v2.4 condition 10 to obtain request type, request line, and an event and date per line. In I, the model selects the current request type and ID. It then labels each ID as deadline, amendment, discarded, routine, uncertain or other. The controller fixes the ID for each classification call. The model neither transcribes dates nor chooses tools. Python links the roles to passages in the same document version and retrieves the dates.

**Decision.** The Markdown file versions the business rules. Python verifies the file and parameters and executes the corresponding [P1–P4 implementation](../fact-study/policy.py). Editing the text requires code review and retesting. Hermes dispatches deterministic functions and records raw outcomes and reasons for withholding. The new checker looks for signs of cancellation, incidental dates, amendment and validity. These language cues have limited coverage. A valid ID can still point to the wrong line.

**Review.** The [simulated handoff](review.py) keeps every proposal pending, even correct ones. An abstention withholds the answer. R is an explicit mandatory review under the policy. The [scorer](assess.py) counts these separately. The worker has no reference labels. Incomplete experimental batches fail validation. Browser recovery simulates an ID queue and does not resume inference.

**Video text alternative.** Open Compare versions. Check exact matches, urgent requests and mandatory reviews. From Home, open See missed deadline. In M07, contrast yesterday’s deadline with the invalidated date on line two. Switch to By ID and return to the same request. From Home, simulate an interruption, resume the batch, check a proposal and switch to approver. Record a request for corrections and reset. Financial assumptions are hypothetical and editable. The study does not estimate human cost per error.

## Verificação / Verification

Apple M6 · 16 GiB · macOS 27.2.1 · Python 3.14.9 (Hermes), 3.9.6 (analysis) · Hermes Agent 1.0.8 · llama.cpp b12969 · 4 threads · Q4_K_M · KV Q8_0 · 65,536 context · input ≤2,016 · output ≤128 · temperature 0.2 · top-k 20 · top-p 0.9 · [weights](../diagnostic/run.py) · [transport](../source-study/transport.py).

Na pasta id-study, verifique a versão com Python 3.9. O último comando compara as trocas entre modelos. / From id-study, check this release with Python 3.9. The last command compares model switches.

```sh
python3 -B -m unittest test_ids
python3 -B check_results.py
```

A reprodução da inferência requer os modelos e o ambiente local isolado. Os tempos agregados dependem dos registros privados. A demonstração usa os [dados publicados](results.json) e funciona sem instalação. / Repeating inference requires the weights and isolated local setup. Aggregate timing depends on private run records. The browser uses [published data](results.json) and requires no installation.
