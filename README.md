# AI Reliability Lab

[Português](README.pt-BR.md) · [Open the browser demo](https://mbpaschoal.github.io/ai-reliability-lab/v1/#en)

**Would you release a version that gets more cases right but misses an urgent request?** Compare two extraction rules on ten fictional legal requests. Inspect the source passage, recover an interrupted batch and record an approval decision.

## Try the decision

Open the demo and select **Test recovery**. Resume the batch, flag T07 as urgent, switch to the approver role and return the candidate for revision. Export the JSON summary to check the source, counts and decision. Reset to start again. Try version C for a separate comparison.

The held-out sample contains two urgent requests. A classified 8/10 correctly and detected 2/2 urgent requests. B classified 9/10 correctly and detected 1/2. B failed to flag T07 as urgent, blocking the release. C classified 10/10 in this sample. These results describe deterministic rules on synthetic text. Costs in the demo are assumptions.

![Onda home screen](media/home.png)
![Source review](media/review.png)

[Silent walkthrough in Portuguese](media/demo.webm) · [Text walkthrough and methods](METHOD.md)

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
