# O Hermes ajudou? / Did Hermes help?

[Português](#português) · [English](#english) · [Método / Method](METHOD.md) · [Protocolo / Plan](PLAN.md) · [Dados / Results](results.json) · [Gabarito K / K reference](holdout.json)

## Português

**Manter a revisão humana.** A configuração B, que combina o Hermes com a skill, melhorou alguns resultados e piorou outros. A verificação por regras reteve tantas respostas que quase toda a fila ainda exigiria conferência. Não encontramos um fluxo adequado à liberação automática.

A primeira passagem pelos 12 pedidos fictícios inéditos (K) mede qualidade. Cada um exige acertar o tipo, a prioridade e a linha que a justifica. Comparamos Qwen3.5 4B, IBM Granite 3.3 2B Instruct e Microsoft Phi-4 Mini Instruct. Nas listas abaixo, os números seguem essa ordem.

1. **A · Markdown direto.** Os modelos acertaram os três campos em 2, 2 e 1 pedidos. Os três detectaram as quatro urgências, mas identificaram apenas 2, 3 e 0 das quatro revisões obrigatórias.
2. **B · Skill no Hermes.** Os totais passaram para 3, 0 e 2. Todos ainda detectaram as urgências. Nenhum reconheceu uma revisão obrigatória. No Qwen, dois pedidos passaram a ser classificados corretamente e um piorou. O ganho líquido de 8,3 pontos percentuais tem intervalo ilustrativo de 90% entre −36,4 e +48,2 pontos. A amostra não demonstra equivalência nem vantagem geral.
3. **C · Duas etapas.** Os totais foram 4, 1 e 1. O Qwen repetiu o mesmo resultado para cada pedido nas três sementes, inclusive os oito erros. O Phi deixou passar as quatro urgências nas três repetições. Escolher uma linha antes de decidir a prioridade limita a segunda etapa, que não pode corrigir a linha. Também mudamos os códigos para palavras. O ensaio não separa esses dois efeitos.
4. **D · Cálculo de datas e verificação independente.** Antes do veto, o cálculo produziu 4, 2 e 1 acertos. Após o veto, o Qwen respondeu apenas a K03 e acertou. Granite e Phi se abstiveram em todos os pedidos. Assim, 11, 12 e 12 pedidos ainda precisariam de análise. Uma abstenção não identifica a urgência nem garante que um prazo será protegido.

**O que falhou em H20?** No conjunto conhecido H, duas áreas sustentavam prazos incompatíveis, hoje e amanhã. A segunda linha não repetia a palavra “prazo”. O verificador reconheceu a primeira data e deixou de relacioná-la à segunda. Granite e Phi emitiram AU1 no fluxo D, indicando urgência. A política exigia AR2, revisão humana com evidência na segunda linha. O erro ocorreu nas três sementes de cada modelo.

**Reteste exploratório separado.** Reaplicamos as ferramentas do Hermes a 216 respostas armazenadas de H, sem novas inferências. Todas reproduziram D. Acrescentamos um [veto experimental](conflict_retest.py) para expressões de conflito. Apenas as seis respostas erradas de H20 mudaram para abstenção. São repetições de um único pedido. O veto também pode bloquear “divergência resolvida”. Ele não foi testado em K, não substitui os resultados medidos e ainda requer nova reserva. [Diferenças](retest.json).

## English

**Keep human review.** Configuration B, which combines Hermes with the skill, improved some results and worsened others. The rule-based check withheld so many outputs that nearly the entire queue still needed attention. No workflow qualified for automatic release.

We measured accuracy on the first pass through 12 new fictional requests (K). Each full match requires request type, priority and supporting line. Numbers below follow Qwen3.5 4B, IBM Granite 3.3 2B Instruct and Microsoft Phi-4 Mini Instruct, in that order.

1. **A · Direct Markdown.** Full matches were 2, 2 and 1. All three models detected all four urgent cases, but only 2, 3 and 0 of the four mandatory reviews.
2. **B · Hermes skill.** Full matches were 3, 0 and 2. All three still detected urgency. None identified a mandatory review. Qwen gained two matches and lost one. The net gain of 8.3 percentage points has an illustrative 90% interval from −36.4 to +48.2 points. This sample establishes neither equivalence nor a general advantage.
3. **C · Two stages.** Full matches were 4, 1 and 1. Qwen repeated the same answer per request on all three seeds, including eight errors. Phi missed all four urgent requests on every seed. Selecting the evidence line first prevents the second turn from revising it. This arm also switched from compact codes to words, so it cannot isolate the two effects.
4. **D · Date calculation and independent checks.** Before the veto, date calculation produced 4, 2 and 1 full matches. After the veto, Qwen answered only K03 and got it right. Granite and Phi abstained on every case. That leaves 11, 12 and 12 cases requiring attention. Abstention neither identifies urgency nor guarantees a deadline will be protected.

**What happened on H20?** In the familiar set H, two teams maintained incompatible deadlines, today and tomorrow. The second line did not repeat the word for deadline. The checker recognized the first date without connecting it to the second. Granite and Phi returned AU1 in D on all three seeds, indicating urgency. Policy required AR2, mandatory review with the second line as evidence.

**Separate exploratory retest.** We ran the Hermes tools again on 216 cached H outputs with no additional inference. All reproduced D. An [experimental veto](conflict_retest.py) for explicit disagreement changed only the six incorrect H20 answers to abstentions. These are repeated observations of one request. It can also block a resolved disagreement. It was never tested on K, does not replace measured results and requires a fresh holdout. [Differences](retest.json).

## K · 12 casos inéditos / 12 fresh cases

|Modelo / Model|Fluxo / Arm|Tipo / Type|Prioridade / Priority|Linha / Line|Trio / Joint|U|R|Respostas erradas¹ / Wrong outputs¹|Abstenções / Abstained|Estáveis / Stable|Mediana / Median ms|p95 ms|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Qwen|A|10|8|7|2|4/4|2/4|10|0|8|442|446|
|Qwen|B|11|5|9|3|4/4|0/4|9|0|8|520|758|
|Qwen|C|10|7|7|4|4/4|0/4|8|0|12|955|966|
|Qwen|D|1|1|1|1|0/4|0/4|0|11|1|955|966|
|Granite|A|8|8|4|2|4/4|3/4|10|0|8|271|282|
|Granite|B|9|5|3|0|4/4|0/4|12|0|11|379|390|
|Granite|C|6|4|7|1|4/4|0/4|11|0|12|699|708|
|Granite|D|0|0|0|0|0/4|0/4|0|12|0|700|708|
|Phi|A|6|4|5|1|4/4|0/4|11|0|9|283|294|
|Phi|B|8|5|6|2|4/4|0/4|10|0|11|371|382|
|Phi|C|8|3|4|1|0/4|0/4|11|0|11|721|738|
|Phi|D|0|0|0|0|0/4|0/4|0|12|0|722|739|

¹ Respostas emitidas com pelo menos um campo errado. Não houve aprovação real. U e R mostram quantas urgências e revisões obrigatórias foram identificadas. A estabilidade exige o mesmo trio válido nas três sementes. Os tempos cobrem 36 observações por linha.

¹ Returned answers with at least one wrong field. No real approvals. U and R count detected urgent and mandatory review cases. Stability requires the same valid triple across all three seeds. Times cover 36 observations per row.

## Todos os conjuntos / All sets

Acertos completos na primeira semente. A proposta é o resultado do cálculo de data antes do veto em D. G, H e J são conhecidos. Apenas K é inédito.

Full matches on the first seed. Proposal is the output of date calculation before the D veto. G, H and J are familiar. Only K is fresh.

|Amostra / Set|Modelo / Model|A|B|C|Proposta / Proposal|D|D emitidas / Answered|
|---|---|---:|---:|---:|---:|---:|---:|
|G · 4|Qwen|1|1|2|2|2|2|
|G · 4|Granite|1|1|0|2|2|2|
|G · 4|Phi|1|1|1|1|1|1|
|H · 24|Qwen|5|8|5|13|9|9|
|H · 24|Granite|3|1|1|5|2|3|
|H · 24|Phi|1|3|3|3|2|3|
|J · 12|Qwen|5|4|5|7|2|2|
|J · 12|Granite|2|4|1|1|0|0|
|J · 12|Phi|2|1|2|4|1|1|
|K · 12|Qwen|2|3|4|4|1|1|
|K · 12|Granite|2|0|1|2|0|0|
|K · 12|Phi|1|2|1|1|0|0|

## Escopo e custo / Scope and cost

52 pedidos por modelo, três sementes, quatro chamadas por combinação (A, B e duas em C). D reaproveita C. Das 1.872 inferências principais, 1.404 foram turnos do Hermes. A execução local teve 920.472 tokens de entrada e 7.659 de saída. Não houve truncamento de entrada. Houve 72 chamadas adicionais de desenvolvimento. Maior leitura de memória residente do servidor de 6,71 GiB. API de R$ 0. Não medimos eletricidade, desgaste, tempo de revisão humana nem retorno financeiro.

52 requests per model, three seeds and four calls per combination (A, B and two in C). D reuses C. Of 1,872 main inferences, 1,404 ran through Hermes. Local inference processed 920,472 input and 7,659 output tokens without input truncation. Development added 72 calls. The largest sampled server RSS was 6.71 GiB. API charges were zero. Electricity, hardware wear, human review time and financial return were not measured.

[Estudo anterior / Previous diagnostic](../diagnostic/REPORT.md) · Nos 120 pares conhecidos de cada modelo, a entrada de A preservou texto e tokens. Mudaram 8, 12 e 69 respostas. A configuração do servidor mudou e impede atribuir esses desvios à skill. On the 120 familiar pairs per model, A preserved text and tokenization. Outputs changed on 8, 12 and 69 pairs. Server settings changed, precluding attribution to the skill.
