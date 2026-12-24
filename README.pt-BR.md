# AI Reliability Lab

[Português · Abrir a v3.1](https://mbpaschoal.github.io/ai-reliability-lab/v3-1/) · [English](README.md) · [Resultados e limites](alert-study/REPORT.md)

**Se a IA erra um detalhe, o alerta de prazo ainda chega ao analista?** Compare os dois verificadores com a mesma resposta da IA. No exemplo N04, confira a linha 3. A v3.0 reteve a proposta inteira. A v3.1 mostra o aviso e mantém a decisão com uma pessoa.

Escolha um dos três modelos e examine os 24 pedidos fictícios da amostra P. M e N são exemplos já conhecidos. O navegador reproduz medições locais e simula a fila, sem chamar modelos. A troca continua bloqueada.

[Percurso sem áudio](media/v3-1/demo.webm) · [Método](alert-study/PROTOCOL.md) · [Créditos](CREDITS.md)

![O alerta e a decisão de revisão](media/v3-1/review.png)

## Arquivo da v3.0

[English](README.md) · [Abrir o laboratório](https://mbpaschoal.github.io/ai-reliability-lab/v3/) · [Estudo dos quatro experimentos](benchmark/REPORT.md)

**Uma troca de modelo pode esconder um prazo vencido?** Produto e Risco podem comparar a mesma fila antes e depois da mudança. Na v3, a IA identifica o pedido e interpreta trechos numerados. O Python recupera as datas originais e aplica a [política](id-study/business-rules-v1.1.md). O Hermes coordena as chamadas locais. A decisão continua com o analista.

## Experimente a v3

1. Selecione **Comparar versões**. Confira o total de acertos, as urgências e as revisões obrigatórias em 24 pedidos fictícios inéditos. Mude de modelo e examine uma divergência.
2. No Início, abra **Ver prazo perdido**. Em M07, confira qual prazo ainda vale. Alterne a condição para comparar a resposta com e sem IDs.
3. Em **Simular interrupção**, retome o lote, confira uma proposta e altere as premissas econômicas. Como aprovador, registre um parecer e exporte o resumo. Os controles impedem expansão.

[Comparação e limites](id-study/REPORT.md) · [Método, alternativa textual e execução](id-study/METHOD.md) · [Resultados por caso](id-study/results.json) · [Vídeo silencioso da v3](media/v3/demo.webm)

![Comparação de modelos na versão 3](media/v3/home.png)
![Conferência dos trechos de um pedido](media/v3/review.png)

## Estudos preservados

[A IA copia datas dos exemplos?](source-study/REPORT.md) · Trocar a data do exemplo por DD/MM/AAAA eliminou a repetição dessa data nos três modelos em 24 novos pedidos fictícios. Exigir quatro citações literais por pedido reteve todas as decisões.

[O Python pode decidir?](fact-study/REPORT.md) · Em 24 pedidos fictícios inéditos, o Python acertou todas as decisões com os fatos de referência. Com a extração por IA, o fluxo final reteve todas as urgências nos três modelos.

[Estudo com Hermes](agent-study/REPORT.md) · Como Qwen, Granite e Phi trataram 12 casos inéditos quando o Hermes carregou o procedimento como um conjunto reutilizável de instruções (uma skill), dividiu a tarefa em etapas ou verificou as respostas localmente?

[Diagnóstico com três famílias](diagnostic/REPORT.md) · Estudo anterior de instruções e formatos. A demonstração v2 reproduz o estudo original com Qwen.

**Sua empresa documentou os procedimentos. Como saber se a IA realmente os está seguindo?**

Produto e Risco precisam decidir se podem trocar de modelo sem deixar um pedido com prazos conflitantes passar sem revisão. Neste teste, as três variantes do Qwen3.5 receberam o mesmo [procedimento em Markdown](benchmark/business-rules-v1.md). Nenhuma cumpriu os critérios de troca. A recomendação é manter a revisão humana.

## [Reproduzir a v2 original](https://mbpaschoal.github.io/ai-reliability-lab/v2/)

1. Escolha **Comparar modelos**. Confira o tipo, a prioridade e a linha que sustenta a resposta.
2. Em **Mudança de política**, examine H01. Amanhã passou a ser urgente. O 4B respondeu “urgente” antes e depois. O acerto na nova versão, sozinho, não prova que o modelo acompanhou a mudança.
3. Volte ao Início e escolha **Testar retomada**. Retome a fila, corrija uma divergência e altere o volume. Como aprovador, decida se mantém a revisão humana e exporte o resumo. Reinicie para limpar a sessão.

![Início da avaliação de políticas](media/v2/home.png)
![Comparação e revisão da fonte](media/v2/review.png)

[Vídeo silencioso](media/v2/demo.webm) · [Alternativa textual e arquitetura](METHOD.md)

## O que foi medido na v2

O laboratório executou 558 chamadas locais em 31 pedidos fictícios com três sementes. A primeira passagem em 24 pedidos reservados mede qualidade. As demais medem estabilidade. Um acerto completo exige os três campos corretos. Acertar a urgência não compensa ignorar uma revisão obrigatória.

| Qwen3.5 · procedimento v1 | Acertos completos | Urgências detectadas | Revisões obrigatórias detectadas |
|---|---:|---:|---:|
| 2B | 0/24 | 6/6 | 0/6 |
| 4B | 4/24 | 6/6 | 1/6 |
| 9B | 7/24 | 6/6 | 0/6 |

As entradas foram idênticas entre modelos. A equivalência ficou inconclusiva na margem de ±5 pontos percentuais. A amostra intencional, as respostas de três caracteres e a única família de modelos limitam a conclusão. A demonstração v2 cobre apenas a família Qwen e pedidos fictícios.

## Reproduza sem chamar um modelo

A página usa medições gravadas. Ela simula a fila, os papéis e as premissas econômicas. As entradas ficam na aba e a exportação é local. O GitHub Pages pode registrar o IP da visita. O controle de acerto total usa o gabarito e serve apenas para testar a aprovação.

Com Python 3.9 ou superior, execute os testes da pontuação e da exportação. A [reprodução da inferência](benchmark/REPORT.md) exige instalação local separada. A execução de referência não teve cobrança de API. Energia e equipamento não foram precificados.

```sh
cd benchmark
python3 -B -m unittest test_score test_publish
```

[Plano congelado](benchmark/PLAN.md) · [Resultados](benchmark/results.json) · [Créditos e licenças](CREDITS.md) · [Alterações](CHANGELOG.md)

As [versões 1.1](https://mbpaschoal.github.io/ai-reliability-lab/v1.1/) e [1.0](https://mbpaschoal.github.io/ai-reliability-lab/v1/) comparam regras determinísticas. O [Streamlit local da v1](https://github.com/mbpaschoal/ai-reliability-lab/blob/v1.1.0/README.pt-BR.md) continua disponível. Beatriz Paschoal definiu a hipótese. Codex implementou e executou o ensaio com revisão independente por agentes.
