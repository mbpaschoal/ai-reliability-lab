# Alterações · Changelog

## 3.1.0

[PT](https://mbpaschoal.github.io/ai-reliability-lab/v3-1/) · [EN](https://mbpaschoal.github.io/ai-reliability-lab/v3-1/#en) · [ALERT01](alert-study/REPORT.md)

Separação de alertas e propostas, comparação pareada em P, regressões M/N e recuperação com conferência dos recibos. Revisão humana integral.

Separate alerts and proposals, paired testing on P, M/N regression replay and receipt checks during recovery. Every case requires human review.

## 3.0.0

- [Demonstração PT/EN](https://mbpaschoal.github.io/ai-reliability-lab/v3/) com os estudos históricos, inspeção do original, fila e decisão simuladas. [Teste por IDs](id-study/REPORT.md) em 24 casos novos e 24 conhecidos, separados. Automação bloqueada. A versão 2 permanece disponível.
- [Bilingual demo](https://mbpaschoal.github.io/ai-reliability-lab/v3/#en) with historical studies, original text inspection, simulated queue and human verdict. [ID study](id-study/REPORT.md) with 24 new and 24 known cases reported separately. Automation blocked. Version 2 remains available.

## 2.4.0

- [Datas e fontes](source-study/REPORT.md). Duas mudanças testadas separadamente e em conjunto. Revisão humana mantida.
- [Dates and sources](source-study/REPORT.md). Two changes tested separately and together. Human review remains necessary.

## 2.3.0

- [Extração com IA e decisão em Python](fact-study/REPORT.md) em 24 novos pedidos fictícios. O Hermes coordenou o teste local. A demonstração v2 permanece igual.
- [Model extraction and Python decisions](fact-study/REPORT.md) on 24 new synthetic requests. Hermes coordinated the local study. The v2 demo is unchanged.

## 2.2.0

- [Hermes em ambiente isolado](agent-study/REPORT.md). Quatro fluxos locais com três famílias, 40 pedidos conhecidos e 12 inéditos. Resultados de abstenção, erros e custo de revisão em quantidade de casos. O navegador continua na v2.
- [Isolated Hermes study](agent-study/REPORT.md). Four local workflows across three model families, 40 familiar requests and 12 fresh ones. Reports abstentions, errors and review workload in cases. The browser demo stays on v2.

## 2.1.0

- [Diagnóstico](diagnostic/REPORT.md) com três famílias, 24 pedidos conhecidos e 12 inéditos. Comparações pareadas de instruções e formatos. A demonstração v2 e as medições anteriores continuam intactas.
- [Diagnostic](diagnostic/REPORT.md) across three families, 24 familiar requests and 12 new ones. Paired comparisons of instructions and formats. The v2 demo and earlier measurements are unchanged.

## 2.0.0

[PT](https://mbpaschoal.github.io/ai-reliability-lab/v2/) · [EN](https://mbpaschoal.github.io/ai-reliability-lab/v2/#en)

- Quatro experimentos locais com três Qwen3.5, duas políticas e referência independente. A nova rota reproduz medições e simula a decisão. As rotas anteriores continuam disponíveis.
- Four local experiments with three Qwen3.5 models, two policies and an independent key. The new route replays measurements and simulates approval. Earlier routes remain available.

## 1.1.0

[PT](https://mbpaschoal.github.io/ai-reliability-lab/v1.1/) · [EN](https://mbpaschoal.github.io/ai-reliability-lab/v1.1/#en)

- O Início mostra a decisão antes da implantação, o risco de atraso de T07 e as urgências detectadas por versão. A exportação identifica a interface v1.1.0. As regras, os casos e a rota anterior permanecem iguais.
- Home introduces the release decision, the risk of delay for T07 and how many urgent requests each version caught. Exports identify interface v1.1.0. Rules, cases and the previous route are unchanged.

## 1.0.0

- Comparação pareada de regras A, B e C em 20 pedidos sintéticos, com dez reservados. Paired comparison on 20 synthetic requests, including ten held out.
- Área Streamlit e demonstração Onda PT/EN com interrupção, retomada, revisão e exportação local. Local Streamlit workspace and PT/EN browser demo with recovery, review and local export.
- Piloto local com checkpoint, reconciliação e reversão. Local pilot with checkpoint validation, reconciliation and rollback.
- Cenários econômicos com premissas editáveis. Economic scenarios with editable assumptions.

[Demo](https://mbpaschoal.github.io/ai-reliability-lab/v1/) · [Método / Method](METHOD.md)
