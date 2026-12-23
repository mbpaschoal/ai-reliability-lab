# Paired diagnosis · DIAG01

**PT** · Congelamento anterior à rodada. Mantemos o ensaio v2 como referência e separamos desenvolvimento D (3), regressão conhecida G (4), repetição H (24) e nova reserva J (12). A referência sintética de J foi criada e conferida por agentes distintos, sem anotação humana. Cada chamada recebe apenas a tarefa, as regras e as três linhas. Sem ID, gabarito ou conversa anterior. A ordem de J é embaralhada antes da execução.

**EN** · Before measuring, freeze the runner, the v2 inputs, the following contrasts and the independent J labels. D has three development examples, G four known regressions, H 24 previously opened test examples and J 12 new synthetic cases. J was written and checked by separate agents. Only J is fresh. No human labels. No IDs, conversation history or answers in prompts.

| Arm | PT | EN |
|---|---|---|
| generic | Sem política | No policy |
| structured | P1–P3 | Core rules |
| 4B | Política v1 completa e código compacto em todos os modelos | Full v1 compact baseline on every model, legacy arm ID |
| validated | Pós-checagem da mesma saída | Post-check only, no generation |
| plain | Só remove # dos títulos | Strip heading markers only |
| spaced | Insere espaços entre códigos e ajusta o pedido | Space-separated codes and matching instruction |
| words | Palavras com gramática | Constrained words |
| free | Mesmo pedido em palavras, sem gramática | Identical words prompt, no grammar |
| steps | Procedimento reescrito em etapas com saída em palavras | Reordered policy with explicit tomorrow rule, no examples, constrained words |
| v2 | Nova política, código compacto | Updated policy, compact |
| words2 | Nova política, palavras | Updated policy, constrained words |

Primary contrasts within each model are 4B → plain, 4B → spaced, 4B → words, words → free and words → steps. Compare models on 4B and words. Secondary contrasts reproduce the original instruction ladder and compare policy changes under both contracts. Steps changes wording, content and order together. Model comparisons include tokenizer, chat template, scale and training. No causal attribution to architecture. Use native templates except the preserved Qwen wrapper. Keep Q4_K_M, context 2048, three seeds and sampling from [v2](../benchmark/protocol.json). Raise the common generation cap to 32 from 8 to fit words. Strict formats, invalid or token-limited output counts as a miss on every field. The validator may only abstain.

First seed primary, seeds 137 and 239 for stability. Use [v2 criteria](../benchmark/PLAN.md) including the critical veto in any seed, 95% joint and stability, latency and memory limits. Record gains and losses per field, exact match, 90% illustrative bounds with ±5 pp equivalence margin, false urgency and missed U/R. Two correct classifications before and after an actual change are required for a successful transition. An unchanged wrong prediction that becomes correct is not a transition. Small purposive samples and multiple comparisons preclude population conclusions. No tuning from H or J. Rehearse on D only. Keep aborted runs separate. A new model starts with a fresh process and exclusive output. Never pool repeats as independent observations.
