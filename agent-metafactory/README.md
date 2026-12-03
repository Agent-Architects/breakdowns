# Stop prompting your agent: build factories and a metafactory

You commented FACTORY, so here's the full breakdown of how I think about agent factories and metafactories.

*(Looking for the 97 PRs in 24 hours software factory blueprint? That lives in [`software-factory/`](../software-factory/).)*

**The short version.** Prompting an agent one task at a time caps your output. Instead of designing one feature, design the factory: the system your agent uses to research, plan, implement, and repeatedly verify its own work to production quality across a whole domain. Once you've built a few one-off factories, build a metafactory: a factory template and repeatable process for spinning up new factories in any domain.

## 1. One task vs. a whole domain

Most people spend their energy prompting an agent on one ticket, one feature, or one deliverable:

- **Task mindset:** "Design the architecture for this feature, write the code, fix this bug."
- **Factory mindset:** "Design the process by which my agent researches, plans, implements, and verifies *any* feature in this codebase."

When you spend an hour improving a one-off prompt, you get one output. When you spend that hour improving the factory, every future task in that domain tends to get better.

## 2. What a factory actually is

All the factory talk can sound abstract, so here is the simplest definition:

> **A factory is the system your agent uses to repeatedly and reliably verify its own work to production quality.**

A real factory has four repeating stages:

1. **Research.** Gather facts from the real codebase, docs, or data before making assumptions.
2. **Plan.** Lock scope, acceptance criteria, and how the output will be verified before touching anything.
3. **Implement.** Execute the plan in an isolated workspace or draft space.
4. **Verify.** Run deterministic checks and independent reviews against the real output, loop on failures, and ship only when checks pass.

Verification is the whole point. Without a reliable verification loop, you don't have a factory. You just have an agent generating drafts faster than you can review them.

## 3. What a metafactory is

If you work with agents a lot, you end up building factories for different parts of your business. Every one-off factory teaches you the same lessons: how to isolate work, how to structure handoffs, how to prevent false passes, and how to separate builders from reviewers.

A **metafactory** is where you:

1. Take everything you learned from your one-off factories and turn it into a reusable **factory template**.
2. Systematize the process of generating a **new factory** from that template whenever you enter a new domain.

Instead of inventing a pipeline from scratch every time, your metafactory stamps out a new domain factory with its research, planning, execution, and verification stages already wired.

## 4. Factories work in any domain

Software is the easiest place to see a factory because code has compilers and unit tests. The exact same pattern works anywhere you can define "production quality":

| Domain | What the factory produces | How the factory verifies its own work |
|---|---|---|
| **Software** | Features, bug fixes, PRs | Typechecks, tests, real-app reproduction, fresh-context code review |
| **Content** | Short-form videos, carousels, breakdowns | Transcript word-diff QA, silence/join checks, frame sampling, brand/voice rules check |
| **Research** | Briefings, market comparisons | Primary-source citation checks, claim-vs-source tables, date and denominator verification |
| **Outreach** | Campaigns, lead lists, sequences | Deliverability checks, personalization facts check, banned-phrase filter, reply tracking |

## 5. Simplest way to start: verification skills

Don't try to build a 10-stage metafactory on day one. Start with the hardest piece: **a skill that builds verification skills**.

In the video I mention Lauren Tan's (`@poteto`) `create-verification-skill` from pstack ([source](https://github.com/cursor/plugins/tree/main/pstack/skills/create-verification-skill)): a meta-skill that teaches your agent how to design a project-specific verification skill for whatever repo or domain you point it at.

### Starter prompt to build your first verification-skill generator

Paste this into Claude Code (or your coding agent) inside any project:

```text
Inspect this project (code, tests, build scripts, and what "shipped" means here).
Then draft a reusable verification skill at .claude/skills/verify-work/SKILL.md that:
1. Lists the exact deterministic commands an agent must run after any change.
2. Defines what visual, behavioral, or output evidence must be checked (not just exit codes).
3. Names the failure modes that must block shipping and force another iteration.
4. Requires a fresh-context check before reporting done.

Do not change application code. Show me the draft SKILL.md and test every command in it once to prove it runs.
```

Once that verification skill works on one project, save the pattern you used to create it as your own `create-verification-skill`. That is the first building block of your metafactory.

## Want more like this?

More factory breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
