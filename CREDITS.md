# Créditos e licenças · Credits and licences

**AI Reliability Lab v1.0.0 / v1.1.0 · Beatriz Paschoal** · [Source / Código](https://github.com/mbpaschoal/ai-reliability-lab)

Beatriz definiu a direção do portfólio e aprovou a identidade Onda. O Codex escreveu o código, os exemplos, os testes e a documentação. Um agente de QA preparou os rótulos antes da implementação das regras. Não houve anotação humana. A marca Onda em [mark.svg](docs/v1.1/mark.svg) é do portfólio, versão de 22/12/2026, sem alterações. A curva, as capturas e a gravação silenciosa mostram a interface própria. Nenhuma licença nova é concedida para o trabalho autoral. Sem vínculo oficial com a Enter.

Beatriz set the portfolio direction and approved the Onda identity. Codex wrote the code, cases, tests and documentation. A separate QA agent prepared the labels before the rules were implemented. No human annotation took place. The unchanged [Onda mark](docs/v1.1/mark.svg) belongs to this portfolio (22 December 2026). The curve, screenshots and silent recording show this project's own interface. This release grants no new licence for original work. No official affiliation with Enter.

## Ferramentas · Tools

- [Streamlit 1.69.0, Streamlit contributors](https://github.com/streamlit/streamlit/blob/1.69.0/LICENSE) · Apache-2.0 · Instalação local pelo usuário, sem alterações. Local user installation, unchanged.
- [Playwright 1.62.1, Microsoft](https://github.com/microsoft/playwright/blob/v1.62.1/LICENSE) · Apache-2.0 · Testes e captura locais. Local testing and capture.
- [Python, Python Software Foundation](https://docs.python.org/3/license.html) · PSF-2.0 · Biblioteca padrão. Standard library.

Os pacotes, navegadores, fontes e dependências transitivas dessas ferramentas não são redistribuídos. O site usa apenas arquivos próprios e fontes do dispositivo. No packages, browsers, fonts or transitive dependencies from these tools are bundled. The website uses project files and system fonts.

## Referências conceituais · Conceptual references

Consulta em 23/12/2026. Apenas estudo, sem incorporar textos, códigos, modelos ou conjuntos de terceiros. Reviewed on 23 December 2026 for ideas only. No external copy, source code, templates or datasets were incorporated.

- [NIST AI RMF 1.0, MEASURE](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf) · [NIST AI 600-1, MS-2.5-003](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) · Avaliação independente e citações. Independent assessment and citations.
- [NIST Dataplot, McNemar](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/mcnemar.htm) · Discordâncias pareadas, sem teste inferencial. Paired disagreements only.
- [OpenAI Evals, main](https://github.com/openai/evals/blob/main/docs/eval-templates.md) · Campos estruturados. Structured fields.
- [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [Digital.gov, Plain language](https://digital.gov/guides/plain-language/principles) · [Othneil Drew, Best README Template, main](https://github.com/othneildrew/Best-README-Template) · Teclado, linguagem e organização. Keyboard use, language and structure.
- [CNJ, Resolução 71/2009, art. 1º](https://atos.cnj.jus.br/atos/detalhar/63) · Contexto de triagem. Triage context only. O veto é uma regra interna. The veto is a project decision.

### Primeiro acesso · First visit · v1.1.0

Estudo conceitual em 23/12/2026, sem reprodução. Conceptual references only, reviewed on 23 December 2026. No components or text reused.

- [Inspect AI, UK AI Security Institute, scorers, main](https://github.com/UKGovernmentBEIS/inspect_ai/blob/main/docs/scorers.qmd) · [MIT](https://github.com/UKGovernmentBEIS/inspect_ai/blob/main/LICENSE) · Distinguir pontuação e decisão. Separate scoring from approval.
- [GOV.UK Service Manual, usability testing](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing) · Tarefa sem pistas em revisão por agentes. Unprompted task selection in an agent review.
- [NIST AI 600-1, appendix A.2, 2024](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) · Contexto e limites da avaliação. Evaluation context and limitations.

## v2.0.0 · Avaliação de políticas / Policy evaluation

Beatriz Paschoal propôs a hipótese e aprovou o escopo. Codex produziu o código, os procedimentos fictícios, os testes, a análise e a mídia da v2. Um agente de QA independente criou o gabarito. Outro agente o conferiu. O desenho Onda de Beatriz e os controles de simulação da v1.1 foram reutilizados no projeto, com nova apresentação e lógica de revisão.

Beatriz Paschoal proposed the hypothesis and approved the scope. Codex produced the code, fictional procedures, tests, analysis and v2 media. A separate QA agent created the answer key and another agent checked it. The portfolio’s Onda identity and v1.1 simulation controls were reused with a new presentation and review logic.

### Inferência local / Local inference

- [llama.cpp b12969, ggml authors](https://github.com/ggml-org/llama.cpp/releases/tag/b12969) · [MIT, commit 74e7f4465](https://github.com/ggml-org/llama.cpp/blob/74e7f4465/LICENSE). Executável macOS arm64 sem alterações. Unmodified macOS arm64 executable.
- Qwen Team, Qwen3.5 · [2B](https://huggingface.co/Qwen/Qwen3.5-2B) · [4B](https://huggingface.co/Qwen/Qwen3.5-4B) · [9B](https://huggingface.co/Qwen/Qwen3.5-9B). [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).
- Unsloth, Qwen3.5 GGUF Q4_K_M · [2B](https://huggingface.co/unsloth/Qwen3.5-2B-GGUF/tree/f6d5376be1edb4d416d56da11e5397a961aca8ae) · [4B](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/tree/e87f176479d0855a907a41277aca2f8ee7a09523) · [9B](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/tree/3885219b6810b007914f3a7950a8d1b469d598a5). Apache-2.0. Arquivos usados com os hashes publicados na origem. Inference used files matching the published SHA-256 values in the [protocol](benchmark/protocol.json).

O repositório distribui resultados de casos sintéticos. Não incorpora o motor, seus componentes, pesos, bibliotecas ou respostas livres. This repository shares synthetic evaluation results. No engine, components, weights, packages or free-form completions are bundled.

### Referências de método / Method references

Consulta em 23/12/2026, somente conceitual. Reviewed on 23 December 2026 for concepts only.

- [NIST/SEMATECH, 7.2.4.1](https://itl.nist.gov/div898/handbook/prc/section2/prc241.htm) · Intervalos de proporções / Proportion intervals.
- [Tango, 1998, paired proportions](https://www.site.uottawa.ca/~nat/Courses/csi5388/Tango.paired.pdf) · Motivação para diferenças pareadas. O cálculo implementado usa limites binomiais conservadores. Paired differences motivated the comparison. The implementation uses conservative binomial bounds.
- [UK AI Security Institute, Inspect AI scoring](https://inspect.aisi.org.uk/scorers.html) · [LangSmith, comparison](https://docs.langchain.com/langsmith/compare-experiment-results) · Organização de comparações por caso. No service or library used.

## Diagnóstico de três famílias / Three-family diagnostic

Consulta em 23/12/2026. Os arquivos GGUF Q4_K_M com modelos de conversa embutidos foram usados localmente, sem modificar os pesos ou redistribuir os arquivos. Local use of GGUF Q4_K_M files with embedded chat templates. No weights modified or redistributed. [SHA-256](diagnostic/run.py) · Qwen3.5 4B and llama.cpp as above.

- IBM, [Granite 3.3 2B Instruct](https://huggingface.co/ibm-granite/granite-3.3-2b-instruct) · [IBM GGUF, 7cdf86c](https://huggingface.co/ibm-granite/granite-3.3-2b-instruct-GGUF/tree/7cdf86ccd1f1bb3491c9b7017b033f2e51367397) · [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).
- Microsoft, [Phi-4 Mini Instruct](https://huggingface.co/microsoft/Phi-4-mini-instruct) · [Unsloth GGUF, 78eb92a](https://huggingface.co/unsloth/Phi-4-mini-instruct-GGUF/tree/78eb92a46fc37e6b524df991ed9aca9bc6aa7b80) · [MIT](https://huggingface.co/microsoft/Phi-4-mini-instruct/blob/main/LICENSE).
- Sclar et al., [Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design](https://arxiv.org/abs/2310.11324), 2024. Referência conceitual para variar a forma preservando conteúdo. Conceptual reference for paired formatting changes. No text, data or code reused.

## Estudo com Hermes / Hermes study

- Nous Research, [Hermes Agent v1.0.8, a6a7059](https://github.com/NousResearch/hermes-agent/tree/a6a705983d77be85fa50121eb5f7768f4f6c321d) · [MIT](https://github.com/NousResearch/hermes-agent/blob/a6a705983d77be85fa50121eb5f7768f4f6c321d/LICENSE). Uso local da biblioteca sem alterar seus arquivos. A subclasse e o adaptador do estudo são próprios. Local library use without modifying its files. The study supplies its own subclass and adapter.
- Encode, [HTTPX 0.28.1](https://github.com/encode/httpx/tree/0.28.1) · [BSD-3-Clause](https://github.com/encode/httpx/blob/0.28.1/LICENSE.md). OpenAI, [Python SDK 2.54.0](https://github.com/openai/openai-python/tree/v2.54.0) · [Apache-2.0](https://github.com/openai/openai-python/blob/v2.54.0/LICENSE). Bibliotecas locais sem alterações, transporte em memória. Unmodified local dependencies with in-process transport. No OpenAI service calls.
- Mesmo motor e arquivos Q4_K_M do diagnóstico de três famílias. Nenhuma biblioteca, dependência transitiva, skill de terceiros, credencial, modelo ou binário incluído. Same runtime and Q4_K_M files as the three-family diagnostic. No libraries, transitive dependencies, third-party skills, credentials, models or binaries bundled.
- Referências conceituais consultadas em 23/12/2026 / Conceptual references consulted on 23 December 2026. [Hermes profiles](https://hermesagent.com/docs/user-guide/profiles) · [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents). Separação de estado e verificação independente dos resultados. Separate state and independent outcome checks. No material copied.

## FACT01 · v2.3.0

Mesmas ferramentas, versões e licenças dos estudos locais acima. Os pedidos fictícios, a instrução de extração e as funções deste estudo foram criados para o laboratório com auxílio de IA. Same local tools, versions and licenses as above. The synthetic requests, extraction instructions and functions were created for this lab with AI assistance.

Referências de método, consultadas em 23/12/2026, sem reprodução de conteúdo. Method references consulted on 23 December 2026. No material reproduced.

- NIST, [TAC KBP 2012 Assessment Guidelines v3.1](https://www.nist.gov/tac/2012/KBP/task_guidelines/TAC_KBP_Assessment_Guidelines_V3.1.pdf), pp. 4, 11, 14. Avaliar valor e fonte separadamente / assess values and supporting evidence separately.
- NIST, [AI RMF Playbook, MEASURE 1.3](https://airc.nist.gov/airmf-resources/playbook/measure/). Revisão independente / independent review.
- ggml-org, [llama.cpp b12969, GBNF](https://github.com/ggml-org/llama.cpp/blob/b12969/grammars/README.md), MIT. Restrições de saída / output constraints.

## FACT02 · v2.4.0

Mesmas ferramentas, pesos e licenças de FACT01, sem redistribuição. Pedidos sintéticos e código do estudo criados com auxílio de IA. Same tools, weights and licenses as FACT01, without redistribution. Synthetic requests and study code created with AI assistance.

Referências de método consultadas em 23/12/2026, sem reprodução. Method references consulted on 23 December 2026, with no material reproduced.

- NIST/SEMATECH, e-Handbook of Statistical Methods, [§5.3.3.3](https://www.itl.nist.gov/div898/handbook/pri/section3/pri333.htm), [§5.5.9.4](https://itl.nist.gov/div898/handbook/pri/section5/pri594.htm). Desenho fatorial e interação / factorial design and interaction.
- Gao et al., [Enabling Large Language Models to Generate Text with Citations](https://aclanthology.org/2023.emnlp-main.398/), EMNLP 2023, §3.3. Separar presença da citação e suporte ao fato / distinguish quote presence from factual support.

## ID01 · v3.0.0

Maria Beatriz Paschoal propôs o estudo e aprovou a nova arquitetura. Codex implementou a comparação e a interface. O projeto reutiliza a marca, o simulador econômico e o adaptador de seus estudos anteriores. Mesmas versões e licenças de ferramentas e pesos locais de FACT02. Nenhuma biblioteca, modelo ou dependência transitiva distribuída na nova rota. Os dados, as capturas e o vídeo da v3 foram produzidos para este estudo sintético.

Maria Beatriz Paschoal proposed the study and approved the architecture. Codex implemented the comparison and interface. This release reuses the project’s own mark, economic simulator and adapter. Same local tools, weights and licenses as FACT02. The new route bundles no libraries, weights or transitive dependencies. The synthetic data, screenshots and video were created for this study.

Referências conceituais consultadas em 23/12/2026, sem importar texto, ativos, código ou dados. Conceptual references consulted on 23 December 2026. No text, assets, code or data imported.

- DeYoung et al., [ERASER, ACL 2020 §4](https://aclanthology.org/2020.acl-main.408/). Avaliar evidência e resposta separadamente / score evidence and answers separately.
- Google, [LangExtract](https://github.com/google/langextract), conceito de posição no original / source offsets, concept only. OASIS, [Akoma Ntoso 1.0, 2018](https://docs.oasis-open.org/legaldocml/akn-core/v1.0/os/part1-vocabulary/akn-core-v1.0-os-part1-vocabulary.html), distinção entre evento e vigência / events and validity.
- W3C, [WCAG 2.2](https://www.w3.org/TR/WCAG22/) e [Table Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/table/). Teclado, foco, refluxo e tabela / keyboard, focus, reflow and tables.

## 3.1.0 · Alertas ao analista / Analyst warnings

Beatriz aprovou a investigação. Codex implementou o estudo, a nova interface Onda e os testes. Agentes separados prepararam e conferiram P. Nenhuma anotação humana. Os modelos, o motor, o Hermes e a marca conservam as versões, licenças e avisos da v3.0. Sem distribuição de pesos ou incorporação de código, texto ou recursos das referências abaixo.

Beatriz approved the investigation. Codex implemented the study, interface and tests. Separate agents prepared and checked P. No human annotation. The v3.0 model, engine, Hermes and brand credits still apply. No weights are distributed. The following sources informed the design only.

- [NIST AI RMF 1.0](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf), NIST, 2023, GOVERN 3.2 / MEASURE 2.6. Revisão humana e falha segura / Human review and safe failure.
- [SelectiveNet](https://proceedings.mlr.press/v97/geifman19a.html), Geifman & El-Yaniv, ICML 2019. Cobertura / Coverage.
- [API conventions](https://github.com/kubernetes/community/blob/main/contributors/devel/sig-architecture/api-conventions.md#typical-status-properties), Kubernetes SIG Architecture, 24/12/2026, Apache-2.0. Estados independentes / Separate conditions.
- [Alertmanager](https://github.com/prometheus/alertmanager/blob/v0.31.1/LICENSE), Prometheus Authors v0.31.1, Apache-2.0. Supressão de avisos / Alert suppression.
- [Alerts](https://designsystem.digital.gov/components/alerts/), GSA USWDS [3.13.0](https://github.com/uswds/uswds/blob/v3.13.0/LICENSE.md). Avisos com texto / Text alerts. No third-party assets.
