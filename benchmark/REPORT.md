# Relatório experimental v2 · Experimental report v2

[Português](#português) · [English](#english) · [Plan](PLAN.md) · [Protocol](protocol.json) · [Results](results.json)

## Resultados da primeira passagem · First-pass results

H · 24 pedidos por condição / 24 requests per condition. Latência em ms para 72 chamadas por linha, três sementes. A validação reutiliza as chamadas de 4B. Latency in ms across 72 calls per row, three seeds. Post-check reuses 4B calls. RSS amostrado em MiB / sampled RSS in MiB.

|Condição / Arm|Tipo / Type|Prioridade / Priority|Linha / Line|Trio / Joint|Estáveis / Stable|Mediana / Median|p95|RSS|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|2B v1|14|6|7|0|18|169|193|1501|
|4B v1|23|10|12|4|15|377|442|2945|
|9B v1|21|9|18|7|19|653|797|1964|
|4B genérica / generic|16|6|8|2|17|273|283|2945|
|4B estruturada / structured|24|6|12|4|21|288|350|2945|
|4B pós-validação / post-check|8|6|5|4|5|377|442|2945|
|4B v2|23|16|11|6|17|377|442|2945|

## Português

### Desenho e resultados

A fila jurídica sintética exige tipo, prioridade e linha de evidência. D contém três casos de desenvolvimento, G quatro de regressão conhecida e H 24 casos reservados. As referências foram escritas e revisadas separadamente da execução. Apenas H sustenta a comparação principal. Não houve anotação humana.

1. Comparamos 2B, 4B e 9B da mesma família Qwen3.5 com procedimento v1 e entradas idênticas. No primeiro ciclo, os trios corretos em H foram 0/24, 4/24 e 7/24.
2. No 4B, comparamos instrução genérica, estrutura, procedimento completo e validação posterior das mesmas respostas. O validador só pode abster-se. A comparação altera conteúdo e estrutura juntos.
3. Comparamos v1 e v2 no 4B. A v2 acertou 6/24 trios e 16/24 prioridades, incluindo 12/12 U e 1/6 R. Nos seis prazos de amanhã, o 4B respondeu urgente tanto em v1 quanto em v2 nas três rodadas. Acertou assim 6/6 sob a nova regra, com 0/6 transições corretas e 0/6 respostas iguais à antiga prioridade esperada sob v2. Em 18 casos sem mudança, H08 e H19 perderam o acerto de prioridade, enquanto H16 e H23 o recuperaram. A primeira invocação v2 em H foi a sequência 88. A presença da versão na chamada não prova propagação de software.
4. Repetimos com sementes 71, 137 e 239. A primeira repetição é principal. Estabilidade exige trio válido idêntico nas três. As repetições não ampliam a amostra.

O 9B ganhou cinco acertos completos e perdeu dois em relação ao 4B. Diferença de +12,5 pontos percentuais, intervalo ilustrativo de 90% de −19,9 a +41,1. Nenhum dos três passou no veto. A decisão é manter a revisão humana. Os três detectaram 6/6 urgências, mas produziram 18, 12 e 12 alertas de urgência indevidos, respectivamente. A saída restrita a três símbolos pode favorecer certas classes. Não isolamos esse efeito.

A orientação estruturada acrescentou dois acertos completos. Com exceções e exemplos, dois casos melhoraram e dois pioraram. A validação não recuperou nenhum acerto completo e recusou quatro das seis urgências. Não se pode atribuir o resultado só à sintaxe Markdown.

O executor enviou entre 170 e 412 tokens por chamada, com 2.048 de contexto e oito reservados para geração. O motor registrou 182.322 tokens de entrada em 558 inferências, sem truncamento. Para os mesmos 24 pedidos, os três modelos receberam sequências idênticas sob v1. O custo de latência inclui a chamada local e exclui construção e tokenização. A primeira versão v2 entrou na chamada 4 do 4B, antes de H. No conjunto conhecido G, a prioridade piorou em G02. O procedimento em disco é verificado antes da rodada e incluído no contexto por chamada. Nenhuma base empresarial foi atualizada.

G permanece separado como regressão conhecida. Consulte os erros, recuperações e regressões de casos inalterados em results.json. U indica urgência e R exige revisão. A versão v2 bloqueia a liberação por falhas críticas e baixa exatidão. A validação posterior se abstém em 16/24 casos H na primeira repetição e preserva os acertos conjuntos da saída original.

### Incerteza e limites

Os intervalos pareados usam limites binomiais exatos para ganhos e perdas, combinados conservadoramente. A margem de equivalência interna é ±5 pontos percentuais por campo e trio. Intervalos que cruzam a margem são inconclusivos. Os casos foram selecionados para testar exceções e não constituem amostra aleatória. Não há inferência populacional. Códigos compactos limitam a transferência para respostas abertas. Modelos da mesma família não isolam efeitos de arquitetura ou fornecedor.

Hardware Apple M6, 16 GiB, macOS arm64, Python 3.9.6 e llama.cpp b12969 com Metal disponível. O RSS é amostrado e não inclui toda alocação de GPU ou Metal. A latência é local por documento. O custo direto de API foi R$ 0. Eletricidade e custo do equipamento não foram medidos.

### Reprodução isolada

Use macOS arm64, o binário llama-server b12969 e os GGUF cujos SHA-256 constam em protocol.json e run_local.py. Obtenha os arquivos pelas fontes oficiais correspondentes e confira os hashes. O executor valida binário, pesos e arquivos congelados. Use uma pasta nova em /private/tmp e um socket Unix local. O processo isolado usa um socket Unix privado com conexões IP bloqueadas. Não use dados reais ou serviços remotos.

```sh
python3 -B benchmark/run_local.py /caminho/llama-server /pasta/gguf /private/tmp/ensaio-novo.jsonl
```

Use os arquivos Q4_K_M indicados nos [créditos](../CREDITS.md), com nomes locais 2B.gguf, 4B.gguf e 9B.gguf. O binário macOS é verificado pelo hash exato. Para conferir a pontuação, consulte a interface de score.py. Preserve a saída original e execute em ambiente isolado. Conferimos os originais locais e ajustamos apenas o metadado de contexto nas cópias de execução (32.768 → 262.144) para reproduzir os hashes publicados. Os tensores permaneceram idênticos. A execução usou 2.048 tokens de contexto.

NIST AI RMF orienta delimitar a avaliação. Inspect orientou a pontuação por caso. Tango motivou a comparação pareada. As fórmulas, os limiares e o veto são escolhas deste projeto.

## English

### Design and results

The synthetic legal queue requires a kind, priority and evidence line. D has three development cases, G four familiar regression cases and H 24 held-out cases. References were authored and reviewed separately from execution. Only H supports the primary comparison. No human annotation was performed.

1. We compared 2B, 4B and 9B from the same Qwen3.5 family with the v1 procedure and identical inputs. First-run exact triples on H were 0/24, 4/24 and 7/24.
2. At 4B we compared generic guidance, structure, the full procedure and a post-check on the same outputs. The validator can only abstain. Content and structure change together.
3. We compared v1 and v2 at 4B. V2 got 6/24 triples and 16/24 priorities right, including 12/12 U and 1/6 R. The 4B model flagged all six next-day requests as urgent under both policies in all runs. The new rule matched 6/6 answers with 0/6 correct transitions and 0/6 old expected labels under v2. Among 18 unchanged cases, H08 and H19 lost correct priority while H16 and H23 recovered it. The first v2 invocation on H was sequence 88. A version supplied to a call does not establish software propagation.
4. We repeated with seeds 71, 137 and 239. The first repetition is primary. Stability requires identical valid triples across all three. Repetitions do not increase sample size.

Compared with 4B, 9B gained five exact matches and lost two. The difference was +12.5 percentage points with an illustrative 90% interval from −19.9 to +41.1. None met the safety gate. Keep human review. All caught 6/6 urgent requests but raised 18, 12 and 12 false urgency alerts respectively. Restricted three-symbol decoding may favour particular labels. We did not isolate this effect.

Structured guidance gained two full matches. Exceptions and examples gained two and lost two. The post-check recovered no full matches and rejected four of six urgent requests. These changes do not isolate Markdown syntax.

Each call contained 170–412 prompt tokens, with a 2,048-token context and eight tokens reserved for generation. The engine counted 182,322 input tokens across 558 inferences without truncation. All three models received identical token sequences on the same 24 requests under v1. Latency includes the local call and excludes prompt assembly and tokenization. Policy v2 first entered 4B call 4, before H. In the familiar G set, G02 lost correct priority. The file is checked before the run and included per call. No enterprise system was updated.

G remains a separate regression set. See results.json for errors, recoveries and regressions on unchanged cases. U denotes urgency and R requires review. Critical failures and low exact accuracy block release. The post-check abstains on 16/24 H cases in the first repetition and retains the original exact matches.

### Uncertainty and limits

Paired intervals conservatively combine exact binomial bounds for gains and losses. The internal equivalence margin is ±5 percentage points per field and joint outcome. Intervals crossing the margin are inconclusive. Deliberately selected exception cases do not support population inference. Compact output codes limit transfer to open responses. Models from one family cannot isolate architecture or provider effects.

Hardware was Apple M6, 16 GiB, macOS arm64, Python 3.9.6 and llama.cpp b12969 with Metal available. RSS is sampled and excludes total GPU or Metal allocations. Latency is local per document. Direct API charges were R$ 0. Electricity and hardware costs were unmeasured.

### Isolated reproduction

Use macOS arm64, llama-server b12969 and the GGUF files identified by SHA-256 in protocol.json and run_local.py. Obtain the matching files from official sources and verify hashes. The runner validates the binary, weights and frozen files. Use a new path under /private/tmp and a local Unix socket. The isolated process uses a private Unix socket with IP connections blocked. Use no real data or remote services.

```sh
python3 -B benchmark/run_local.py /path/to/llama-server /weights/folder /private/tmp/new-run.jsonl
```

Use the Q4_K_M files in [credits](../CREDITS.md) with local filenames 2B.gguf, 4B.gguf and 9B.gguf. The macOS executable must match the precise reference hash. See score.py for scoring. Preserve the original output. We checked the local originals and adjusted only the context metadata in the working copies (32,768 → 262,144) to match the published hashes. Tensors were identical. The runtime context was 2,048 tokens.

NIST AI RMF informs evaluation scope. Inspect informed case-level scoring. Tango motivated the paired analysis. The formulas, thresholds and veto are project choices.
