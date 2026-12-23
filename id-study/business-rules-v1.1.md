# Política da fila · v1.1

Mesmas decisões de negócio de [v1](../benchmark/business-rules-v1.md). Esta revisão especifica a recuperação da fonte e a triagem humana. A data de referência do ensaio é 10/06/2026, horário de Brasília.

## P1 · Pedido
Use o pedido atual. A indica acesso e C indica cópia. Recupere a linha original do pedido pelo número local no documento avaliado.

## P2 · Prazo
U indica prazo ativo vencido ou que vence até hoje, inclusive. N indica prazo ativo posterior ou rotina explícita. Datas de emissão, abertura ou diagramação sem valor de prazo ficam fora do cálculo.

## P3 · Evidência
Cite a linha determinante para a prioridade. Cada ID só vale para a versão exata do documento de origem. Registre separadamente a fonte do pedido.

## P4 · Exceções
Ignore prazos descartados, inclusive os negados e os já cancelados. Uma correção ou prorrogação explícita substitui os prazos anteriores. Prazos vigentes incompatíveis exigem R na segunda linha conflitante. Ausência ou ambiguidade exige R na linha da lacuna. R significa revisão obrigatória.

## P5 · Conferência
Retenha como abstenção quando faltar fonte, houver divergência nos controles de vigência ou o formato não for suportado. Encaminhe cada caso ao analista. Um código é uma sugestão. Nenhuma decisão automática está autorizada.

## Parâmetros da execução

```json
{"version":"1.1","reference":"2026-06-10","due_inclusive":true,"max_dates_per_line":1,"human_review":"all"}
```
