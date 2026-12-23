# AI Reliability Lab

[Português](README.pt-BR.md) · [Open the browser demo](https://mbpaschoal.github.io/ai-reliability-lab/v1.1/#en)
[Previous demo · v1.0](https://mbpaschoal.github.io/ai-reliability-lab/v1/#en)

**Should you switch versions?** Product and risk teams compare extraction rules before deployment. If an update sends request T07 to the routine queue, the team could miss the 5 p.m. deadline.

## Try the decision

Choose **Compare versions** and check T07’s deadline in the batch of ten fictional requests. To simulate an outage, go back to Home and select **Test recovery**. Resume the batch, flag T07 as urgent and switch to the approver role. Return B for revision and export the JSON summary. Reset to compare C.

The held-out sample contains two urgent requests. A classified 8/10 correctly and detected 2/2 urgent requests. B classified 9/10 correctly and detected 1/2. B failed to flag T07 as urgent, blocking the release. C classified 10/10 in this sample. These results describe deterministic rules on synthetic text. Costs in the demo are assumptions.

![Onda home screen](media/v1.1/home.png)
![Source review](media/v1.1/review.png)

[Silent walkthrough in Portuguese](media/v1.1/demo.webm) · [Text walkthrough and methods](METHOD.md)

## Run locally

Use Python 3.11 or newer in a virtual environment. Streamlit is needed for the local workspace.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For the deterministic evaluation and pilot, only the Python standard library is needed. The full test suite requires Streamlit. Run the tests in another terminal with the same environment activated.

```sh
python -B -m unittest discover -p 'test_*.py'
python -B evaluate.py
python -B pilot.py --repeats 20
```

[Method, architecture and limits](METHOD.md) · [Credits and licenses](CREDITS.md) · [Changes](CHANGELOG.md)

The browser demo runs locally in your browser after loading its assets. It uses packaged fictional cases and simulated roles. No model, authentication or real deployment is connected. GitHub Pages receives ordinary site requests. The demo does not send your inputs to a server.
