# v2 · Procedimentos e modelos / Procedures and models

[Experimentos e limitações · Experiments and limitations](benchmark/REPORT.md) · [PT](https://mbpaschoal.github.io/ai-reliability-lab/v2/) · [EN](https://mbpaschoal.github.io/ai-reliability-lab/v2/#en)

## Arquitetura e percurso do vídeo

O executor Python envia tokens a um processo local isolado por modelo. O pontuador confronta as respostas com o gabarito. A exportação verifica a cobertura e gera o conjunto estático para o navegador. A interface recalcula contagens e cenários, sem executar os modelos. As decisões ficam na aba. Se os IDs ou a política divergirem, suspenda a troca e encaminhe à revisão humana. A pessoa responsável deve autorizar qualquer mudança.

O vídeo mostra o Início, a pausa após 12 pedidos, a retomada e o reenvio dos 24 IDs. Na fila, a pessoa confere o trecho e aplica o gabarito sem alterar a pontuação. Muda o volume para 600 pedidos por mês e assume a aprovação. A expansão continua bloqueada. Ela mantém a revisão humana, exporta o JSON e reinicia.

## Architecture and video transcript

The Python runner passes tokens to one isolated local process per model. The scorer compares responses with an independent key. The exporter checks coverage and creates a static browser dataset. The interface recalculates counts and scenarios without running models. Decisions stay in the tab. If IDs or the policy do not match, suspend the switch and return to human review. A person must authorise any change.

The video shows Home, a pause after 12 requests, recovery and resubmission of 24 IDs. The reviewer checks the passage and applies the reference without changing the score. Monthly volume changes to 600. The approver sees that expansion remains blocked, keeps human review, exports JSON and resets.

---

## Histórico v1 · Previous v1 study

# Método e arquitetura · Method and architecture

[Português](#português) · [English](#english) · [Demo](https://mbpaschoal.github.io/ai-reliability-lab/v1.1/) · [Credits](CREDITS.md)

## Português

### Decisão e amostra

A demonstração v1.1 testa a decisão de substituir uma versão antes da implantação. A triagem de dez pedidos jurídicos é o exemplo. O navegador compara resultados de regras determinísticas já calculados. Os custos são hipotéticos e os papéis são fictícios. O campo `version` do resumo identifica a interface como `1.1.0`. A medição continua vinculada às regras v1 e à mesma reserva sintética.

Uma equipe de risco avalia se deve trocar a regra que identifica urgências na triagem. O corpus sintético contém 20 pedidos. Cinco servem ao desenvolvimento, cinco à regressão e dez à reserva. `cases.json` guarda a fonte e `gold.json` os rótulos independentes. Os arquivos têm hashes fixados em `evaluate.py`. A reserva foi aberta após fixar as regras. Uma nova alteração exigirá outra reserva para medir generalização.

A regra A detecta palavras e prazos. B trata negações e perde a indicação de prazo. C recupera essa indicação. A avaliação compara urgência, ação e citação por ID. Um campo ausente ou uma citação divergente conta como erro. A precisão dos alertas divide os alertas corretos pelos emitidos. A detecção divide as urgências encontradas pelas urgências do gabarito. Sem urgências no gabarito, a taxa fica indisponível.

| Reserva | A | B | C |
|---|---:|---:|---:|
| Classificações corretas | 8/10 | 9/10 | 10/10 |
| Urgências detectadas | 2/2 | 1/2 | 2/2 |
| Campos corretos | 28/30 | 29/30 | 30/30 |
| Custo hipotético por pedido | R$ 0,10 | R$ 0,04 | R$ 0,08 |

B elimina dois falsos alertas e perde T07, cujo prazo vence hoje às 17h. A regra interna bloqueia a expansão quando há perda crítica. Corrigir a fila não muda a medição da extração. A amostra foi construída para expor esse risco. Os resultados não estimam a qualidade de um modelo real.

### Arquitetura e operação

- `rules.py` executa regras locais sobre o texto. `evaluate.py` compara os campos, calcula pares e mede tempo de execução local. `evidence.json` registra uma execução de referência. Os tempos variam por máquina.
- `pilot.py` simula contratos, interrupção, checkpoint, reconciliação e aprovação em memória. Os lotes maiores repetem textos. A restauração rejeita estado inválido e verifica IDs antes da decisão. Os papéis não representam controle de acesso real.
- `app.py` oferece a interface Streamlit local. `docs/v1.1/` serve uma simulação estática com cálculos no navegador. Os resultados de extração vêm dos exemplos empacotados. A página recalcula indicadores e premissas econômicas em memória.
- No navegador, a expansão exige lote completo com pelo menos uma urgência, zero erros nos três campos, premissas válidas e saldo positivo. O aprovador pode expandir uma candidata elegível, devolver para correção ou interromper. Uma falha crítica impede expansão mesmo quando o saldo hipotético é positivo. Exportar salva um resumo local. Reiniciar limpa o estado da sessão da página.

### Percurso textual do vídeo

1. Abra o Início e escolha Testar retomada.
2. Confira a interrupção após cinco pedidos e retome. Compare as contagens.
3. Abra T07, leia o prazo e marque o pedido como urgente.
4. Troque para aprovador, devolva B para correção e exporte o JSON.
5. Reinicie ou compare C em outro lote.

O vídeo silencioso mostra esse percurso. A demonstração não conecta serviços reais e não envia dados de entrada. O provedor de hospedagem pode registrar solicitações de acesso. A simulação econômica usa hipóteses editáveis de volume, adesão, tempo líquido, custo e conversão de capacidade em benefício. Não há retorno financeiro observado.

### Autoria e limites

Beatriz definiu o objetivo e aprovou a identidade Onda. Codex pesquisou, escreveu o código, preparou os testes e documentou o resultado. Um agente de QA criou o gabarito sem anotação humana. A decisão de aprovação permanece humana. Os papéis são fictícios. Não há OCR, LLM, integração de produção ou validação com usuários. A revisão jurídica de um caso real exige responsável qualificado.

A avaliação pareada se inspira no [NIST AI RMF, MEASURE](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf#page=33) e na verificação de fontes do [perfil generativo](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf#page=35). O veto é uma escolha deste projeto. Consulte [créditos](CREDITS.md) para as demais referências.

## English

The v1.1 demo helps teams decide whether to replace a version before deployment. Legal triage is the example. The browser compares precomputed outputs from deterministic rules. Costs are hypothetical and roles are fictional. The exported `version` field identifies the interface as `1.1.0`. The measurements still refer to the v1 rules and the same synthetic holdout.

### Decision and sample

A risk team decides whether to replace the rule that flags urgent requests. The synthetic corpus has 20 requests. Five are for development, five for regression and ten are held out. `cases.json` contains sources and `gold.json` contains independent labels. `evaluate.py` pins their hashes. The held-out set was opened after the rules were fixed. Future changes need a new holdout to assess generalization.

A detects keywords and deadlines. B handles negation and misses the deadline signal. C restores that signal. Evaluation compares urgency, action and quote by ID. Missing fields and mismatched quotes count as errors. Alert precision divides correct alerts by issued alerts. Urgent recall divides detected urgent requests by labelled urgent requests. Recall is unavailable when the denominator is zero.

| Held-out set | A | B | C |
|---|---:|---:|---:|
| Correct classifications | 8/10 | 9/10 | 10/10 |
| Urgent requests detected | 2/2 | 1/2 | 2/2 |
| Correct fields | 28/30 | 29/30 | 30/30 |
| Assumed cost per request | R$ 0.10 | R$ 0.04 | R$ 0.08 |

B removes two false alerts and misses T07, due today at 5 p.m. The project rule blocks expansion after a critical miss. Correcting the queue leaves the raw extraction score unchanged. This deliberately constructed sample does not estimate real model quality.

### Architecture and operation

`rules.py` runs local rules. `evaluate.py` compares fields, records paired differences and measures local runtime. `evidence.json` contains a reference run. Timing varies by machine. `pilot.py` simulates contracts, interruption, checkpoints, reconciliation and approval in memory. Larger batches repeat texts. Invalid checkpoints are rejected. Roles provide no real access control.

`app.py` provides the local Streamlit workspace. `docs/v1.1/` runs a static browser simulation using packaged extraction results and recalculated indicators. Browser expansion requires a complete batch with at least one urgent request, no errors across all three fields, valid inputs and a positive net benefit. The approver can expand an eligible candidate, return it for revision or stop. A critical miss blocks expansion even with positive hypothetical returns. Export saves a local summary. Reset clears the page session.

### Video walkthrough

Open Home and select Test recovery. Resume after five requests and check the counts. Inspect T07, read its deadline and flag it as urgent. Switch to approver, return B for revision and export the JSON. Reset or compare C in a new batch. The silent Portuguese video follows these steps.

No real service receives demo inputs. The hosting provider may log site requests. Economic scenarios use editable assumptions for volume, adoption, net time, cost and conversion of capacity into benefits. No financial return has been observed.

### Attribution and limits

Beatriz set the goal and approved the Onda identity. Codex researched the task, wrote the code and tests and documented the results. A separate QA agent labelled the cases without human annotation. Approval remains a human decision. Roles are fictional. The project has no OCR, LLM, production integration or user validation. Real legal review requires a qualified person.

[NIST AI RMF, MEASURE](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf#page=33) and the [Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf#page=35) informed paired evaluation and source checking. The veto is an internal project choice. See [credits](CREDITS.md).

## Suporte · Support

O avaliador confere IDs e trechos e reenvia o lote após uma falha. Se os totais divergirem, interrompa o piloto e encaminhe a fila para revisão manual. A equipe de engenharia reproduz o incidente com os testes locais. A pessoa responsável pelo risco confere o novo lote antes de decidir. Para reproduzir o vídeo, reenvie depois de retomar e mude o volume para 600 pedidos por mês antes de decidir.

The reviewer checks IDs and source passages, then resubmits after a failure. If totals differ, stop the pilot and route requests to manual review. Engineering reproduces the incident with local tests. The risk owner checks a new batch before deciding. To match the video, resubmit after resuming and set monthly volume to 600 before deciding.
