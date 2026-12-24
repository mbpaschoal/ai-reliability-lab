# O alerta chega ao analista? / Does the analyst see the warning?

[Demo PT](https://mbpaschoal.github.io/ai-reliability-lab/v3-1/) · [EN](https://mbpaschoal.github.io/ai-reliability-lab/v3-1/#en) · [English notes](#reading-the-tables)

**Mantenha a revisão humana e bloqueie a troca.** Com o Qwen, o novo verificador mostrou 7 das 8 urgências com a linha correta, ante 2. Nas revisões obrigatórias, passou de 1 para 7 em 8. Os acertos completos ficaram em 3 de 24. P15 ilustra o risco. A resposta vencia em maio, mas uma vistoria em junho levou a um aviso de revisão na linha errada. Em P06, a revisão era necessária. O aviso apontou a data da digitalização em vez da linha que dizia que o vencimento estava ilegível.

O ganho veio de uma segunda leitura das mesmas linhas por regras em Python. O modelo não recebeu treinamento adicional. A faixa descritiva de Wilson de 95% para 7/8 vai de 52,9% a 97,8%. Nenhum dos três modelos perdeu um aviso correto da v3.0 em P. Todos ainda deixaram passar urgências. A demo soma classe incorreta e linha errada em “avisos incorretos”. Para o Qwen, foram quatro falsos R e um R na linha errada entre 24 pedidos.

**Keep human review and block the switch.** With Qwen, the new check surfaced 7 of 8 urgent requests with the correct source line, up from 2. Mandatory reviews rose from 1 to 7 out of 8. Complete matches stayed at 3 of 24. In P15, a June inspection date distracted the checker from a May response deadline. In P06, the review warning pointed to the scanning date instead of the illegible deadline.

Python rules reread the same passages. The model received no further training. The descriptive 95% Wilson interval for 7/8 is 52.9% to 97.8%. Each model preserved its previously correct warnings on P, yet all still missed urgent cases. The demo counts both wrong classes and wrong lines as incorrect warnings. Qwen had four false review alerts and one review on the wrong line in 24 cases.

|Amostra / Set|Modelo / Model|U + linha / line|R + linha / line|Falsos U / False U|Falsos R / False R|Exatos / Exact|Retidos / Held|
|---|---|---|---|---|---|---|---|
|P|qwen|2→7 / 8|1→7 / 8|0→0|0→4|3→3|20→21|
|P|granite|0→5 / 8|0→8 / 8|0→0|0→6|0→0|24→24|
|P|phi|0→3 / 8|0→6 / 8|0→0|0→9|0→0|24→24|
|M|qwen|1→8 / 8|0→8 / 8|0→0|1→0|3→3|20→21|
|M|granite|0→8 / 8|0→6 / 8|0→0|1→0|0→0|23→24|
|M|phi|0→7 / 8|0→8 / 8|0→0|2→1|0→0|22→24|
|N|qwen|3→8 / 8|1→8 / 8|0→0|0→0|7→7|16→17|
|N|granite|0→8 / 8|0→8 / 8|0→0|0→0|0→0|24→24|
|N|phi|0→7 / 8|0→8 / 8|0→0|1→1|0→0|23→24|

|P · modelo / model|U ganhos / perdas · gained / lost|R ganhos / perdas · gained / lost|Estáveis / stable|Mediana / median ms|p95 ms|
|---|---|---|---|---|---|
|qwen|5 / 0|6 / 0|24→24|1952|2034|
|granite|5 / 0|8 / 0|24→24|1330|1498|
|phi|3 / 0|6 / 0|24→24|1458|1578|

## Como interpretar

Cada linha compara a v3.0 com a v3.1. A v3.0 só mostrava o alerta por meio de uma proposta emitida. A v3.1 pode emitir um aviso de urgência (U) ou de revisão obrigatória (R) mesmo quando retém a proposta. O alerta precisa acertar a prioridade e a linha. Cada falso U ou R conta a indicação da classe em um caso de outra classe. A linha errada na classe certa conta como perda de evidência. Os [resultados](results.json) detalham esses erros e todos os pares. “Exatos” exige também o tipo de pedido correto e uma proposta emitida. Retidos continuam no denominador de 24. Todos os casos aguardam analista.

**Por que M piorou na v3.0?** O Qwen acertou 12/24 com o fluxo anterior, na repetição comparativa. Com identificadores, acertou 9/24 antes do verificador. Seis desses acertos foram retidos, entre eles M04 e M22, com datas incidentais. Sobraram 3/24. Em M07 a regra recebeu uma data invalidada como vigente. Agora o aviso aponta para o prazo vencido na primeira linha. N04 e N15 recuperam o sinal urgente da terceira linha. N09 e N23 apontam a falta de prazo nas linhas 1 e 2, respectivamente. Os sete exemplos orientaram o ajuste e passaram em 21/21 verificações. Só P mede o primeiro contato com casos novos.

**Desenho e limites.** P tem 24 pedidos sintéticos, oito por classe e quatro por combinação de classe e tipo. Agentes distintos redigiram e conferiram o gabarito. A primeira rodada usa a semente 71. As repetições 137 e 239 avaliam a estabilidade da proposta na v3.0 e do par proposta e aviso na v3.1. Uma abstenção repetida é estável. M e N reutilizam as respostas registradas na v3.0. Os padrões de texto em português foram ajustados em M e N. Mudanças de vocabulário e negativas podem confundi-los. A comparação não demonstra equivalência entre modelos nem mede o benefício da IA sobre regras isoladas.

**Medição.** Qwen3.5 4B, Granite 3.3 2B Instruct e Phi-4 Mini Instruct em Q4_K_M, [configuração da v3.0](../id-study/METHOD.md). Hermes coordenou localmente 864 chamadas principais e 72 de desenvolvimento. Quatro chamadas por pedido, 72 tempos por modelo, excluindo inicialização e o novo verificador. Os dois verificadores usam a mesma inferência. R$ 0 em serviços, sem medir energia e custo humano. A fila simula interrupção e recuperação serial em memória. Não houve operação real nem pesquisa com usuários.

## Reading the tables

Each arrow goes from v3.0 to v3.1. In v3.0 the only visible warning was an issued proposal. Version 3.1 can surface an urgent warning (U) or a mandatory review (R) while withholding the proposal. Both the priority and supporting line must match. False U and R count alerts on requests of a different class. A wrong source line counts as missed evidence. See [paired outcomes](results.json) for the breakdown. An exact match also requires the right request type and an issued proposal. Held requests stay in the denominator of 24. Every case awaits an analyst.

**Why did Qwen regress on M?** The earlier workflow scored 12/24 in the comparative rerun. The ID workflow got 9/24 right before verification. The checker withheld six of those, including M04 and M22 with incidental dates. Only 3/24 remained. In M07 an invalidated date had been treated as current. The warning now points to the overdue deadline on line one. N04 and N15 recover the urgent signal on line three. N09 and N23 point to missing deadlines on lines one and two. These seven examples informed the changes and passed 21/21 checks. Only P tests previously unseen cases.

**Design and limitations.** Separate agents drafted and checked 24 synthetic requests, eight per class, four per class and request type. Seed 71 is primary. Seeds 137 and 239 measure stability of the proposal in v3.0 and the proposal plus warning in v3.1. Repeated abstentions can be stable. M and N replay archived v3.0 outputs. Portuguese patterns tuned on M and N can misread negation or unfamiliar wording. This comparison establishes neither model equivalence nor the incremental benefit of AI over rules alone.

**Measurement.** Three local Q4_K_M models used the [v3.0 setup](../id-study/METHOD.md). Hermes coordinated 864 main calls and 72 development calls, four per request. Each model has 72 timings, excluding startup and the added check. Both checks use the same inference. Service charges were R$ 0. Energy and staff time were not priced. The queue simulates sequential in-memory recovery. No live deployment, real documents or user testing.

## Reprodução / Replay
From the repository root / Na raiz do repositório

```sh
python3 -B alert-study/replay.py
(cd alert-study && python3 -B -m unittest test_alerts test_handoff)
```

[Plano / Plan](PLAN.md) · [Política / Protocol](PROTOCOL.md) · [Respostas sintéticas / Synthetic observations](observations.json) · [Créditos / Credits](../CREDITS.md)
