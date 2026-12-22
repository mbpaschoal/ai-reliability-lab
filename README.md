# AI Reliability Lab

[Português](README.pt-BR.md)

Evaluate legal extraction changes against a fixed set of labelled cases.

**Design stage.** This repository contains the project specification. Implementation is planned.

## Proposed acceptance scenario

Compare two versions on ten cases, including two urgent requests. Version A detects both with eight correct classifications overall. Version B gets nine correct but misses one urgent request. Flag the drop in urgent recall from 100% to 50%.

## Planned browser demo

Streamlit · Compare two extraction runs and inspect missed urgent cases before recommending a release.

Target a free, resettable walkthrough under three minutes with synthetic examples, an accessible mobile layout, reproducible tests, a short video and a public demo link.
