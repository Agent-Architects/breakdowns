# Amazon Ergo (1.1T total / 55B active): what the numbers mean and how to test it

You commented ERGO, so here's the full breakdown, primary sources, and a clean evaluation scorecard for testing it on your own work.

**The short version.** On December 1, 2026, Amazon released **Ergo 1.0**, an open-weight Mixture-of-Experts (MoE) model with **1.1 trillion total parameters** and **55 billion active parameters per token**. You can run it via Amazon Bedrock (under your AWS Agreement) or download the weights from [Hugging Face](https://huggingface.co/Amazon-FMR/Ergo) under the Amazon Ergo Open-Weights License. Just don't confuse "55B active" with a small download. Amazon's benchmark numbers are self-reported, so test it on your own tasks.

## 1. The architecture: 1.1T total vs. 55B active

Ergo uses sparse Mixture-of-Experts (MoE) routing:

- **01 Model (1.1T total parameters):** The full set of weights stored in the model across all experts and shared layers.
- **02 Router:** For each incoming token, a router chooses which subset of experts should process that token.
- **03 Experts (55B active per token):** Only ~55B parameters are activated to compute a single token, and different tokens can route through different subsets of experts.

## 2. The catch: active parameters are NOT download size

A common misunderstanding with sparse MoE models is assuming "55B active" means it deploys like a dense 55B model:

- **Compute per token** scales closer to the **55B active** count.
- **The weight bundle** still includes **all 1.1T parameters** across every expert, because the router needs every expert available as tokens arrive.

Per the Hugging Face model card, the download is 626 GB in MXFP4, 1.17 TB in MXFP8 and 2.22 TB in BF16. Check the card for exact serving requirements before planning self-hosted infrastructure.

## 3. Two ways to run Amazon Ergo

| Option | How it works | What to check first |
|---|---|---|
| **Amazon Bedrock** | Managed API endpoint in AWS, used under your AWS Agreement | Available only through US Geo and Global cross-Region inference (no in-Region). List price on Global: $1.00 per 1M input tokens, $3.00 per 1M output tokens (US Geo: $1.10 / $3.30). Check your account quotas |
| **Downloadable weights** | Self-host from [Hugging Face](https://huggingface.co/Amazon-FMR/Ergo) on your own cloud/cluster | Exact terms of the Amazon Ergo Open-Weights License on the Hugging Face card before commercial deployment |

## 4. Test it on your own work (scorecard template)

Public benchmarks tell you whether a model belongs on your shortlist. Running the exact same task on Ergo and your current daily model tells you whether to switch. Copy this table and run 5 to 10 real tasks from your workflow:

| Task | Model | Accepted result? (Y/N) | Elapsed time | Retries needed | Total cost | Notes |
|---|---|---|---|---|---|---|
| Task 1 | Current model | | | | | |
| Task 1 | Amazon Ergo 1.0 | | | | | |
| Task 2 | Current model | | | | | |
| Task 2 | Amazon Ergo 1.0 | | | | | |
| Task 3 | Current model | | | | | |
| Task 3 | Amazon Ergo 1.0 | | | | | |

*(For a deeper guide on building a model-selection scorecard, see [`model-selection-field-test/`](../model-selection-field-test/).)*

## Primary sources

- [AWS Bedrock Model Card: Amazon Ergo 1.0](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html)
- [Amazon launch announcement: Amazon Ergo](https://www.aboutamazon.com/amazon-ergo)
- [Hugging Face model card and license: Amazon-FMR/Ergo](https://huggingface.co/Amazon-FMR/Ergo)

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
