# AI Reliability Lab

[Open v3.1](https://mbpaschoal.github.io/ai-reliability-lab/v3-1/#en) · [Português](README.pt-BR.md) · [Results and limits](alert-study/REPORT.md)

**If the model gets one detail wrong, does the deadline warning still reach the analyst?** Compare two checks on the same model output. In N04, look at line 3. Version 3.0 withheld the entire proposal. Version 3.1 shows the warning and leaves the decision to a person.

Select a model and inspect 24 previously unseen synthetic requests in P. M and N are known regression sets. The browser replays local measurements and simulates a queue. It runs no inference. Switching remains blocked.

[Silent walkthrough in Portuguese](media/v3-1/demo.webm) · [Method](alert-study/PROTOCOL.md) · [Credits](CREDITS.md)

![The alert and the review decision](media/v3-1/review-en.png)

## v3.0 archive

[Português](README.pt-BR.md) · [Open the lab](https://mbpaschoal.github.io/ai-reliability-lab/v3/#en) · [Four experiments](benchmark/REPORT.md)

**Could switching models hide an overdue request?** Product and risk teams can compare the same queue before and after a change. In v3, the model identifies the request and interprets numbered passages. Python retrieves the original dates and applies the [policy](id-study/business-rules-v1.1.md). Hermes coordinates local calls. An analyst retains the decision.

## Try v3

1. Choose **Compare versions**. Check exact matches, urgent cases and mandatory reviews on 24 fresh synthetic requests. Change the model and inspect a mismatch.
2. On Home, open **See missed deadline**. In M07, check which deadline still applies. Switch conditions to compare answers with and without IDs.
3. Choose **Simulate interruption**, resume the batch, check a proposal and edit the financial assumptions. As approver, record a verdict and export the summary. Expansion is blocked.

[Comparison and limits](id-study/REPORT.md) · [Method, text alternative and setup](id-study/METHOD.md) · [Case results](id-study/results.json) · [Silent v3 walkthrough in Portuguese](media/v3/demo.webm)

![Comparing models in v3](media/v3/home-en.png)
![Checking the original passages for a request](media/v3/review-en.png)

## Preserved studies

[Does the model copy dates from examples?](source-study/REPORT.md) · Replacing the example date with DD/MM/AAAA stopped all three models from repeating it on 24 new synthetic requests. Requiring four verbatim quotes per request withheld every decision.

[Can Python make the decision?](fact-study/REPORT.md) · On 24 fresh synthetic requests, Python matched all reference decisions given the correct facts. With model extraction, the final workflow withheld every urgent request in all three families.

[Hermes study](agent-study/REPORT.md) · How did Qwen, Granite and Phi handle 12 new cases when Hermes loaded the procedure as a reusable instruction set (a skill), split extraction into two steps or checked the results locally?

[Three-family diagnostic](diagnostic/REPORT.md) · Earlier study of wording and output formats. The v2 demo replays the original Qwen study.

**Your company documented its procedures. How can you tell if AI actually follows them?**

Product and risk teams need to decide whether switching models could let a request with conflicting deadlines bypass mandatory review. Three Qwen3.5 models received the same [Markdown procedure](benchmark/business-rules-v1.md). None met the release criteria. Keep human review in place.

## [Replay the original v2](https://mbpaschoal.github.io/ai-reliability-lab/v2/#en)

1. Choose **Compare models**. Check the request type, priority and supporting line.
2. In **Policy update**, inspect H01. Tomorrow now counts as urgent. The 4B model answered “urgent” both before and after the change. Getting the new answer right does not show that the model adapted.
3. Return to Home and choose **Test recovery**. Resume the queue, correct a discrepancy and change the volume. Switch to approver, decide whether to keep human review and export the summary. Reset to clear the session.

![Policy comparison home screen in Portuguese](media/v2/home.png)
![Reviewing the evidence in Portuguese](media/v2/review.png)

[Silent walkthrough in Portuguese](media/v2/demo.webm) · [Text alternative and architecture](METHOD.md)

## What we measured in v2

The lab ran 558 local calls across 31 fictional requests using three seeds. The first pass over 24 held-out requests measures quality. The other passes measure consistency. A full match requires all three fields. Catching urgent requests cannot offset missing mandatory reviews.

| Qwen3.5 · policy v1 | Full matches | Urgent requests caught | Mandatory reviews caught |
|---|---:|---:|---:|
| 2B | 0/24 | 6/6 | 0/6 |
| 4B | 4/24 | 6/6 | 1/6 |
| 9B | 7/24 | 6/6 | 0/6 |

All models received identical inputs. Equivalence remains inconclusive at a ±5 percentage point margin. The deliberately selected cases, three-character outputs and single model family limit interpretation. The v2 demo covers only Qwen and fictional requests.

## Reproduce checks without running a model

The site replays recorded measurements and simulates a queue, roles and financial assumptions. Inputs stay in the tab and exports are local. GitHub Pages may log your IP. The perfect control uses the answer key solely to exercise approval.

Run the scoring and export tests with Python 3.9 or later. [Reproducing inference](benchmark/REPORT.md) requires a separate local setup. The reference run incurred no API charge. Electricity and hardware were not priced.

```sh
cd benchmark
python3 -B -m unittest test_score test_publish
```

[Frozen plan](benchmark/PLAN.md) · [Results](benchmark/results.json) · [Credits and licences](CREDITS.md) · [Changelog](CHANGELOG.md)

Earlier versions [1.1](https://mbpaschoal.github.io/ai-reliability-lab/v1.1/#en) and [1.0](https://mbpaschoal.github.io/ai-reliability-lab/v1/#en) compare deterministic rules. The [v1 Streamlit workspace](https://github.com/mbpaschoal/ai-reliability-lab/blob/v1.1.0/README.md) remains available. Beatriz Paschoal proposed the hypothesis. Codex implemented and ran the experiments with separate agent reviews.
