# Gemini for work: Google's AI coworker design, in 5 layers

You commented GEMINI, so here's the full breakdown and primary sources behind Google's announced design.

**The short version.** Google's Gemini at Work 2026 posts describe identity, four memory types, skills, multi-agent execution and governance. Here is how I group them into five layers: **Identity, Memory, Skills, Execution, and Controls**. Rather than treating an AI agent as a single chat box, each coworker agent gets its own Workspace identity, scoped memory types, a shared skills registry, isolated multi-step execution, and enterprise access/spend controls.

*(Note: This breakdown covers features Google announced in its October 2026 posts. The five-layer grouping is mine, not Google's. Several pieces are preview, not GA: Agent Gateway model routing and token cost controls were announced as coming in preview this quarter, and Agent Compute Engine was announced, with preview expected in the coming months. Check Google Cloud's current release notes for exact availability on your Workspace or Cloud tier before planning a rollout.)*

## Follow one request through all 5 layers

Suppose you ask a coworker agent to **"Draft a launch brief from approved docs."** Here is how it moves through the five layers, using what Google describes for each part:

### 01. Identity (a real coworker identity)
Instead of borrowing a human employee's login with full blast radius, Google describes giving a Gemini coworker agent its own Workspace account, with its own **email address, calendar, Drive, and presence in the company directory**.

### 02. Memory (four separate types, with permissions)
Google describes four distinct memory types, each governed by permissions rather than one flat memory pool shared across the whole company:

| Memory type | What it holds | Launch-brief example |
|---|---|---|
| **Session** | Active task working state | Current brief outline and open questions |
| **Semantic** | Stable facts and shared knowledge | Approved product names and specs |
| **Procedural** | How to execute recurring workflows | Launch brief format and checklist |
| **Episodic** | History of past runs and outcomes | Notes from the previous launch review |

### 03. Skills (playbook separate from tools)
Reusable **skills** live in a shared registry and describe *how* to do the job (for example, a "Launch brief" skill). Authorized **tools** grant access to specific systems (like reading approved Drive documents). Keeping the playbook separate from tool permissions lets teams update procedures without handing out broad credentials.

### 04. Execution (subagents, routing, and isolated compute)
A single request can branch into specialized jobs (for example, a research lane and a drafting lane) before merging into the final draft. Per Google, Gemini orchestrates multiple job-specific subagents, model routing sends each job to the model that fits (Agent Gateway model routing, in preview), and **Agent Compute Engine** (announced, preview coming) runs agents in isolated microVMs that can pause and resume from snapshots.

### 05. Controls (access boundaries and spend limits)
Enterprise governance sits around the whole flow: identity rules, document permissions (approved product docs flow in; restricted files stop at the access boundary), tool policies, and spend controls.

## Why this architecture matters (even if you don't use Google Workspace)

Whether you build on Google, Anthropic, OpenAI, or your own stack, these layers are a useful checklist for any agent system:

1. **Give agents their own scoped identities** instead of sharing your admin credentials.
2. **Split memory by purpose and permission** instead of dumping everything into one giant file.
3. **Separate skills (instructions) from tools (access)** so you can audit both cleanly.
4. **Isolate execution** when agents run multi-step jobs or spawn subagents.
5. **Enforce access and spend limits in the platform**, not just in the prompt.

## Primary sources

- [Google Cloud Blog: Welcome to Gemini at Work 2026](https://cloud.google.com/blog/products/ai-machine-learning/welcome-to-gemini-at-work-2026)
- [Google Cloud Blog: Introducing Agent Compute Engine and Expanded Agent Governance](https://cloud.google.com/blog/topics/ai-infrastructure/introducing-agent-compute-engine-and-expanded-agent-governance)
- [Meta Newsroom: Introducing Muse: The World's First Personal AI Agent Built for Everyone](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
