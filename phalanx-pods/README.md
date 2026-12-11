# The phalanx pod: 3 harnesses, 3 model families, one long task

You commented PHALANX, so here's the full system from the video, written so you can hand this page straight to your agents.

**The short version.** I don't run one agent on a long task. I run a pod of three: one orchestrator, one implementer, one verifier. Each one is a different harness running a model from a different family. I only talk to the orchestrator. It designs the testing harness with me, then runs implement and verify loops between the other two until my completion criteria are met. For bigger projects I run several pods in parallel, one per long horizon task.

## Why a triangle and not a rectangle

A classic phalanx is a rectangle of identical soldiers. Running three copies of the same model is that rectangle: three context windows with the same blind spots.

Every model carries bias from the training data it was trained on. When the implementer and the checker come from the same family, they tend to make the same mistakes and approve each other's mistakes. Put three model families in the pod and you get three separate opinions and three separate context windows feeding one output. The result comes out more balanced.

## The pod

| Role | Harness | Model (effort) | Job |
|---|---|---|---|
| Orchestrator | Antigravity | Gemini 4 Neon (high) | Talks to you. Plans the work, designs the testing harness with you, runs the loop, decides when it's done. Writes no product code. |
| Implementer | Claude Code | Claude Opus 5.5 (high) | Builds. One persistent session in one worktree so it keeps its context across rounds. Never grades its own work. |
| Verifier | Codex | GPT-6.2 Sol (high) | Checks the implementer's work against the testing harness. Reports pass or a list of findings with evidence. Never writes the fix. |

The exact models matter less than the rule: **three different model families, three different harnesses, three separate context windows.** If one of these isn't available to you, swap in the best model you have from another family.

## The system, step by step

### 1. Plan with the orchestrator (you only talk to this one)

Open the orchestrator and describe the task. Before any code gets written, the orchestrator writes a plan file with you:

- **Goal:** what you want, in one paragraph.
- **Completion criteria:** the exact pass or fail bar. "Done" has to be a fact you can check, not a feeling.
- **Out of scope:** what the pod must not touch.

### 2. Design the testing harness together (before any code)

This is the step that makes the whole thing work. The orchestrator designs, with you, the harness the verifier will use to check the implementer's work:

- **What gets run:** the tests, scripts, or commands that prove each completion criterion.
- **What gets driven:** for anything a user touches, the verifier uses the real app or CLI like a person would, not just unit tests.
- **What counts as evidence:** test output, logs, screenshots, recordings. A claim without evidence is a fail.
- **One acceptance line per criterion:** a single concrete check the verifier repeats to call it a pass.

You approve the harness. Now nobody (including the implementer) can move the goalposts later.

### 3. Implement

The orchestrator hands the implementer one ticket at a time: what's wrong or what to build, the plan, and the acceptance line. The implementer builds it in its own worktree, runs its own local tests, and reports back to the orchestrator.

### 4. Verify

The orchestrator hands the verifier the ticket, the diff, and the testing harness. The verifier runs the harness and returns either `PASS` with evidence or `FINDINGS` with evidence for each one.

### 5. Loop until the criteria are met

All findings go through the orchestrator back to the same implementer. The implementer and verifier never talk to each other directly. The loop repeats until every completion criterion passes. If the same root cause fails twice, the orchestrator stops and rethinks the design instead of letting the implementer patch symptoms in circles.

### 6. Report

The orchestrator comes back to you with what was built, the verifier's evidence for every criterion, and anything left open.

## Running pods in parallel

One pod owns one long horizon task. For a bigger project, split it into tasks that don't touch the same files and deploy one pod per task, all running at once. Give each pod its own worktree and its own branch so they don't collide. You still only talk to each pod's orchestrator.

## Copy-paste brief for your orchestrator

Paste this into your orchestrator session (Antigravity with Gemini 4 Neon high, or your own pick) and fill in the task:

```text
You are the orchestrator of a phalanx pod. You write no product code.

Pod:
- Implementer: Claude Code running Claude Opus 5.5 on high effort, one persistent session in one git worktree.
- Verifier: Codex running GPT-6.2 Sol on high effort, a separate session that never writes fixes.

Task: <DESCRIBE THE TASK>

Process:
1. Write PLAN.md with me: goal, completion criteria (exact pass/fail checks), out of scope.
2. Design the testing harness with me before any code: the commands and real-app checks that prove each
   criterion, the evidence required, and one acceptance line per criterion. Wait for my approval.
3. Split the work into tickets. For each ticket, brief the implementer with the plan and the acceptance line.
4. When the implementer reports done, brief the verifier with the ticket, the diff, and the testing harness.
   The verifier returns PASS with evidence or FINDINGS with evidence.
5. Route every finding back to the same implementer. Implementer and verifier never talk directly.
   If the same root cause fails twice, stop and rethink the design with me.
6. Repeat until every completion criterion passes, then report to me: what was built, the verifier's
   evidence per criterion, and anything left open.
```

## Quick rules

- Three model families, not three copies of one model.
- Plan and testing harness first, code second.
- The implementer never verifies its own work. The verifier never writes the fix.
- Everything goes through the orchestrator.
- "Done" means the verifier passed every completion criterion with evidence.

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
