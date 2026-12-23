# AI Reliability Lab

[English](README.md) · [Abrir a demonstração](https://mbpaschoal.github.io/ai-reliability-lab/v1.1/)
[Demonstração anterior · v1.0](https://mbpaschoal.github.io/ai-reliability-lab/v1/)

**Vale trocar de versão?** Equipes de produto e risco comparam regras de extração antes de implantá-las. Se uma atualização deixar o pedido T07 na fila de rotina, a equipe pode perder o prazo das 17h.

## Experimente a decisão

Escolha **Comparar versões** e confira o prazo de T07 nos dez pedidos fictícios. Para ensaiar uma falha, volte ao Início e escolha **Testar retomada**. Retome o lote, marque T07 como urgente e assuma o papel de aprovador. Devolva B para correção e exporte o resumo JSON. Reinicie para comparar C.

A amostra reservada contém dois pedidos urgentes. A classificou 8/10 corretamente e detectou 2/2 urgências. B classificou 9/10 e detectou 1/2. B não sinalizou a urgência de T07 e ficou bloqueada. C classificou 10/10 nesta amostra. Os resultados descrevem regras determinísticas sobre textos sintéticos. Os custos da demonstração são hipóteses.

![Início Onda](media/v1.1/home.png)
![Conferência da fonte](media/v1.1/review.png)

[Vídeo silencioso em português](media/v1.1/demo.webm) · [Percurso textual e métodos](METHOD.md)

## Executar localmente

Use Python 3.11 ou superior em um ambiente virtual. A área de trabalho local usa Streamlit.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

A avaliação determinística e o piloto usam apenas a biblioteca padrão do Python. A suíte completa requer Streamlit. Execute os testes em outro terminal com o mesmo ambiente ativo.

```sh
python -B -m unittest discover -p 'test_*.py'
python -B evaluate.py
python -B pilot.py --repeats 20
```

[Método, arquitetura e limites](METHOD.md) · [Créditos e licenças](CREDITS.md) · [Alterações](CHANGELOG.md)

Após carregar os arquivos, a demonstração executa no navegador. Os casos são fictícios e os papéis são simulados. Não há modelo, autenticação ou implantação real conectados. O GitHub Pages recebe as solicitações normais do site. A demonstração não envia suas entradas a um servidor.
