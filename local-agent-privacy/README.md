# "Local" AI agents aren't automatically private: how data actually flows

You commented PRIVATE, so here's the full breakdown.

**The short version.** Running a coding agent app on your laptop does NOT mean your data stays on your laptop. Unless the AI model itself is running locally on your hardware, everything placed in the model's context (prompts, file snippets, tool output) gets sent over the internet to a cloud AI provider's servers. Know where your harness runs, where your model runs, and what IP you should keep off cloud models altogether.

## Harness location vs. model location

People mix these two up constantly:

| Component | Where it runs | What it touches |
|---|---|---|
| **Harness** (Claude Code, Codex CLI, IDE agent, desktop app) | Usually on your laptop | Reads your local files, runs tools, sends prompts to the model |
| **Model** (cloud API like Anthropic, OpenAI, Google) | Remote data center servers | Receives every file, message, and tool result the harness sends in context |
| **Local model** (Ollama, llama.cpp, vLLM on your own box) | Your own GPU / unified memory | Nothing leaves your machine (assuming web search / external tools are off) |

A local harness talking to a cloud model is still a cloud data flow.

## What about "don't train on my data" settings?

Many major AI apps and API plans offer settings or terms that control training on your inputs (defaults differ by vendor and plan, so check each one):

- **Turn training off immediately** in every consumer AI app you use for work.
- **Check retention terms too.** "Not used for training" does not always mean zero retention; providers may still log prompts temporarily for abuse monitoring or debugging unless you are on a zero-data-retention (ZDR) enterprise agreement.
- **Understand the trust boundary.** Even with training off, you are still trusting that vendor's policy, security posture, and employees/subprocessors with whatever you pasted in.

## Practical 3-tier IP rule for businesses and builders

Classify your files before pointing an agent at them:

1. **Tier 1 (Public / low sensitivity):** open-source code, public docs, generic marketing copy. Fine for standard cloud models (with training turned off).
2. **Tier 2 (Internal business data):** customer records, financials, internal operations. Use API/business tiers with documented non-training and retention controls, and strip raw secrets/PII before sending.
3. **Tier 3 (Crown-jewel IP & secrets):** proprietary algorithms, unreleased inventions you cannot risk leaking, raw API keys, private keys, and credentials. **Do not feed these into cloud AI models.** Keep secrets out of agent context entirely, and use a true local model on local hardware (with external web tools disabled) if you want AI help on sensitive IP.

## Quick privacy check (5 minutes)

1. Open your AI app settings and confirm model training / data sharing is toggled OFF.
2. Add sensitive paths (`.env*`, `secrets/`, `*.pem`, crown-jewel IP folders) to your agent's ignore/deny rules so the harness never reads them into context by accident.
3. Before starting a sensitive session, verify which model endpoint is active (cloud API vs. local server).

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
