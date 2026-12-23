# Como o Hermes foi testado / How Hermes was tested

[Plano / Plan](PLAN.md) · [Código do estudo / Study code](experiment.py) · [Créditos / Credits](../CREDITS.md) · [Resultados / Results](REPORT.md)

## Português

O controle A enviou o procedimento diretamente ao motor local. Em B e C, uma instância de AIAgent por modelo executou turnos reais de uma única chamada. O carregador do Hermes abriu uma skill própria com o corpo integral da política v1. O estudo substituiu o prompt padrão para limitar o contexto à tarefa e à skill pré-carregada. O cliente do SDK serializou as mensagens e um transporte HTTPX em memória verificou o par sistema/usuário, sem histórico nem ferramentas oferecidas ao modelo. Um adaptador enviou os tokens por socket Unix ao llama.cpp. O endereço de loopback no código é um identificador local para o SDK. A inferência não usa IP. Resultados não descrevem o chat padrão do Hermes.

Em C, a primeira etapa escolheu o tipo e a linha antes de classificar a prioridade. A segunda leu o pedido e a seleção. Em D, o controlador chamou duas funções pelo registro de ferramentas do Hermes. A primeira recalculou uma data inequívoca na linha proposta. A segunda, escrita por outro agente, conferiu padrões de pedido, prazo e exceções. A referência K permaneceu fora da execução. O autor do verificador chegou a ver alguns textos anteriores, sem rótulos, durante a preparação. Esse verificador é limitado ao vocabulário programado. Ele não resolve qualquer texto jurídico. Uma abstenção registra que o sistema não emitiu uma resposta. Na operação proposta, o pedido precisaria de conferência humana. O ensaio não enviou pedidos a ninguém. Uma resposta R reconhece que a própria política exige revisão. São resultados distintos.

O tempo inclui a chamada local e o processamento do turno, sem a inicialização da skill, do agente ou do servidor. D soma o tempo das duas funções ao tempo registrado em C. O limite de 8 GiB se aplica às amostras de memória residente do servidor. Não é o consumo total do equipamento. A janela de 65.536 tokens atende ao mínimo do Hermes nesta instalação. O estudo limitou as entradas a 2.016 tokens e cada resposta a 32. Para manter os três modelos dentro do limite local, o cache de atenção foi quantizado em Q8_0. Por isso A foi medido de novo. Não atribua diferenças com a versão anterior ao Hermes.

## English

A sent the procedure directly to the local engine. B and C used one AIAgent instance per model with real single-call turns. The native loader opened a study skill containing the complete v1 policy. We overrode the default system prompt to keep only the task and the preloaded skill. The SDK serialized the messages. An in-process HTTPX transport checked the system and user messages with no previous turns or tools offered to the model. An adapter sent the tokens to llama.cpp over a Unix socket. The loopback address in the code identifies the local client to the SDK. Inference used no IP connection. These results do not describe default Hermes chat.

C first selected the type and evidence line. A second turn read the request and selection to decide priority. D reused C and invoked two functions through the Hermes tool registry. One recalculated an unambiguous date on the proposed line. A check written by a separate agent looked for supporting language and exceptions. The checker author saw a few older examples without labels during setup. The new K reference stayed out of the worker. The checker is vocabulary-specific. An abstention records that the system withheld an answer. In the proposed workflow a person would need to check the case. The study did not forward any requests. An R prediction means the system identified a mandatory review under the policy.

Timing includes local inference and turn processing, excluding server, skill and agent startup. D adds the two calls to the observed C time. The 8 GiB cap covers sampled server RSS, not total system memory. Hermes required a larger window, so we used 65,536 tokens while limiting input to 2,016 and generation to 32. Q8_0 attention caching kept the three models under the local cap. A was remeasured. Changes from the previous study cannot be attributed to Hermes.

## Verificação sem modelo / Offline checks

```sh
(cd agent-study && python3 -B -m unittest test_study)
python3 -B agent-study/design.py
```

O primeiro comando testa os controles e o segundo verifica o manifesto e emite apenas os textos fictícios. O executor de pesquisa depende de um ambiente isolado. A página pública continua reproduzindo o estudo v2. O histórico da v2.1 permanece disponível.

The first command tests the controls. The second checks the frozen manifest and prints only fictional documents. The research worker requires an isolated environment. The public demo still replays v2. The v2.1 diagnostic remains available.
