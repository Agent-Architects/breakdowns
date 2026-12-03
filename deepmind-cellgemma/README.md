# Google DeepMind's CellGemma: AI narrows what to test, the lab checks the result

You commented CELLGEMMA, so here's the full breakdown and primary sources.

**The short version.** On December 1, 2026, Google DeepMind announced **CellGemma**, an open model (Apache 2.0) built to simulate cellular responses so researchers can prioritize which hypotheses are worth testing in a wet lab. CellGemma prioritized candidate drugs, and in lab-grown thyroid cancer cell lines several of them raised levels of a target called GPNMB, which made the cells easier for GPNMB CAR T cells to eliminate in the lab. It is an encouraging research workflow, NOT a clinical cure, diagnosis, or proof of patient benefit.

## How the simulation-to-lab loop worked

Biology has a search-space problem: there are far too many candidate combinations to test every single one physically in a lab.

| Stage | What happened | Evidence level |
|---|---|---|
| **1. Search space** | Over a million virtual simulations across a genome-wide screen of nearly 20,000 human genes and a chemical screen of 15,000 drugs, looking for ways to raise GPNMB on tumor cells. | Problem setup |
| **2. Simulation (CellGemma)** | CellGemma predicted how cells would respond to help researchers narrow the list and prioritize candidates. | **Prediction** |
| **3. Wet-lab test** | Researchers tested the prioritized drugs in thyroid cancer cell lines where GPNMB was low or undetectable. | **Lab experiment** |
| **4. Reported signal** | Several prioritized drugs raised GPNMB on the cells. Cells pretreated with them were then eliminated by GPNMB CAR T cells in co-culture; CAR T cells alone did not eliminate them. | **Lab-grown cell-line result** |
| **5. Clinical boundary** | Cell lines are not human patients. | **Not shown in patients** |

## What this proves (and what it does NOT prove)

Keeping the boundary clear is essential whenever AI news touches medicine:

- **What it shows:** AI models can act as a useful filter in scientific discovery, helping researchers decide *what to test next* instead of testing blind.
- **What it does NOT show:** It does NOT show whether the approach works safely or effectively in human patients, it is NOT a clinical treatment or diagnostic tool, and it does NOT skip wet-lab validation or clinical trials.

The pattern is the same one we see across serious AI work everywhere: **the model proposes candidates; real-world verification decides what is true.**

## Primary sources

- [Google DeepMind announcement: CellGemma (Dec 1, 2026)](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cellgemma/)
- [Google DeepMind first-party video explainer](https://www.youtube.com/watch?v=OMJP67YRNXc)

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
