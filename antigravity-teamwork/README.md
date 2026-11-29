# Antigravity /teamwork: the full prompt to build it in your own harness

You commented TEAMWORK, so here's the full prompt.

**The short version.** `/teamwork` in Antigravity is a software factory in one command. It interviews you about what "done" means (not how to build it), writes a prompt file you approve once, then runs a team: an orchestrator that splits the work into milestones, read-only explorers, workers that write the code, and three separate reviewers per milestone (critic, challenger, auditor), plus one final success auditor. It's built into Antigravity, but the pattern works in any harness that can spawn subagents. The prompt below has your agent build it as a skill in your harness.

## How /teamwork works

### 1. The interview

In the video I say the agent asks you about "the completion criteria of what you want done, not how it should be done." Antigravity's docs call this "specify what, not how" ([teamwork docs](https://antigravity.google/docs/teamwork)). It asks for:

1. Scope and goal: what to build, why (demo, production, eval, exploration), and who it's for.
2. Requirements, only for the parts you care about.
3. An objective check for each requirement: a test suite, a benchmark script, or an independent agent with a written rubric.
4. Acceptance criteria you can test.
5. A working directory (default `~/teamwork_projects/{PROJECT_NAME}`).
6. Which shortcuts are off limits.

Most important is point 3. Those checks are the testing surfaces your agents drive like a user would to prove their work is correct.

### 2. Integrity mode

Your shortcut answers set the integrity mode, which is what the auditor enforces ([teamwork docs](https://antigravity.google/docs/teamwork)):

| Mode | What the auditor allows |
|---|---|
| `development` | Default. Flags fabricated output and fake implementations. Libraries and existing code are fine |
| `demo` | Also blocks copying core logic from open source, handing the core off to an external tool, and reading tests to reverse the expected answer |
| `benchmark` | From scratch, language standard library only. You get this if you rule out all four shortcuts |

Small correction to the video: I say "development, demo or production mode." The third mode in the docs is `benchmark`.

### 3. The prompt file

From the interview, the agent writes a prompt artifact that sets the parameters for the whole run. You edit it and approve it once. After that you can go hands off. Nothing gets built before that approval.

### 4. The team

| Role | Job |
|---|---|
| Sentinel | Records the request, routes the work, posts progress, spawns the success auditor, hands you the finished project |
| Project orchestrator | Splits the plan into milestones and parallel tracks, delegates every unit. Gets replaced by a fresh orchestrator between milestones so its context doesn't rot |
| Explorers | Read-only. Trace the code and compare approaches for a milestone, then hand that to the workers |
| Workers | Write the code. Each file has one owner, so two workers never edit the same file |

Each agent gets its own scratch folder for scripts and logs, not the project root ([teamwork docs](https://antigravity.google/docs/teamwork)).

### 5. Three reviewers per milestone, one at the end

| Gate | Job |
|---|---|
| Critic | Classic review of the worker's code: correctness, completeness, robustness, interfaces, style |
| Challenger | Writes adversarial tests and edge cases, worst-case time and memory |
| Auditor | Checks the critic's and challenger's tests really ran (not mocks or skips), that they test what "passing" actually means, and that the integrity mode held |
| Success auditor | After every milestone is done, one full end-to-end pass over the whole project before you see it |

### 6. When to use it

It's for jobs too big for one chat: a migration across a repo, a simulator, a proof. It runs for hours to days, it's on paid plans, and it won't write code during the interview. For one hard bug use `/boost`. For work that splits cleanly and finishes today, use `/swarm` ([teamwork docs](https://antigravity.google/docs/teamwork)).

## Copy-paste prompt: build /teamwork in your harness

Paste this into Claude Code, Codex, OpenCode or whatever harness you use, in the repo or folder where you keep your skills. It builds the skill. It doesn't run it.

```text
I want you to build a "teamwork" skill for this harness, modeled on
Antigravity's /teamwork command. Build the skill files only. Do not run
a teamwork session yet.

First, find out what this harness supports and tell me before you write
anything:
- where skills or custom commands live and their file format
- how you spawn a subagent or a separate session, and whether a
  subagent can spawn its own subagents
- whether subagents can be read-only (tool restrictions)
- how a subagent gets a fresh context, and how you pass it files
If something below isn't possible here, say what you'll do instead.

## What the skill does

When I invoke it with a goal, it runs these phases in order.

### Phase 1: interview (no code)
Ask me, one short block at a time, about WHAT done looks like, never HOW
to build it:
1. Goal, why (demo, production, eval, exploration) and who it's for.
2. Requirements, only for parts I care about.
3. For every requirement, an objective check: a test command, a
   benchmark script, or a written rubric an independent agent grades.
   Push back if a requirement has no check.
4. The real surfaces to verify on: the commands, URLs, screens or APIs
   an agent should drive like a user would.
5. Acceptance criteria I can test.
6. The working directory (default ~/teamwork_projects/<project-name>).
7. Which shortcuts are off limits: using existing libraries or code,
   copying core logic from open source, handing the core to an external
   tool, reading tests to reverse the expected answer.
Map the shortcut answers to an integrity mode:
- development: libraries and existing code OK; no fake or fabricated
  output
- demo: also no copied core logic, no outsourced core, no reading tests
  to reverse answers
- benchmark: all four shortcuts banned, from scratch, standard library
  only

### Phase 2: the prompt file
Write <workdir>/teamwork/REQUEST.md with: goal, requirements, the check
for each, verification surfaces, acceptance criteria, integrity mode,
working directory, and what's out of scope. Show it to me and wait for
my explicit approval. Apply my edits. Nothing is built before I approve.
After approval, don't ask me anything except tool approvals and real
blockers.

### Phase 3: the team
Roles, each its own subagent or session with its own scratch folder at
<workdir>/teamwork/scratch/<role>/:
- Sentinel (the session I invoked): keeps REQUEST.md, routes work,
  updates <workdir>/teamwork/PROGRESS.md, spawns the success auditor,
  hands me the result.
- Project orchestrator: reads REQUEST.md, writes
  <workdir>/teamwork/PLAN.md with milestones, parallel tracks and
  dependencies, then delegates every unit. It never writes code. Start a
  FRESH orchestrator for each milestone, passing only REQUEST.md,
  PLAN.md and PROGRESS.md, so its context doesn't rot.
- Explorers: read-only. For each milestone they trace the code, compare
  approaches and write a short findings file for the workers.
- Workers: write the code. Assign every file to exactly one worker.
  Two workers never edit the same file. Each worker runs the checks for
  its unit before reporting done.

### Phase 4: gates after every milestone
Three separate reviewer subagents, each with fresh context, none of
which wrote the code:
1. Critic: reviews the diff for correctness, completeness, robustness,
   interfaces and style. Lists issues with file and line.
2. Challenger: writes adversarial tests and edge cases, including worst
   case time and memory, and runs them.
3. Auditor: checks that the critic's and challenger's tests actually
   ran (no mocks standing in for the real thing, no skipped tests, real
   output), that they test what passing really means for this
   requirement, and that the integrity mode held.
Any failure goes back to the owning worker. The milestone isn't done
until all three pass. Record each verdict in PROGRESS.md.

### Phase 5: success audit
After the last milestone, one fresh success auditor runs every
acceptance criterion end to end on the real verification surfaces from
REQUEST.md and writes <workdir>/teamwork/FINAL.md: each criterion,
the exact command or steps, the evidence, PASS or FAIL. The sentinel
hands me FINAL.md. If anything fails, it goes back to the orchestrator.

## Rules for the skill
- Cost: every role is an agent. Before phase 3, estimate how many agents
  will run and tell me.
- Usage limits: if a subagent stops on a limit, the sentinel notes it in
  PROGRESS.md and restarts it when the limit resets.
- Keep REQUEST.md, PLAN.md and PROGRESS.md as the only shared state.
  Corrections go into the files, not into a chat you hope a fresh
  agent remembers.
- Never mark a milestone or the project done without the gate evidence.

## What to deliver
1. The skill files in the right place for this harness, with a
   description that triggers on "teamwork" and on big multi-milestone
   jobs.
2. Reviewer subagent definitions (critic, challenger, auditor, success
   auditor) if this harness supports named subagents.
3. A short README: how to invoke it, what each phase does, and what it
   can't do in this harness.
4. A dry run of phase 1 and 2 only, on a toy goal I can approve or
   reject, so I can see the interview and REQUEST.md before using it
   for real.
```

## Make it work well

- **Answer the interview with checks, not architecture.** Each requirement needs a test, a benchmark or a rubric. That's what the auditors grade.
- **Read the prompt file before you approve.** It's the last normal stop. After that, fixes go in the file, because the orchestrator gets replaced with a fresh one between milestones on purpose.
- **Say which shortcuts are off limits.** Silence means `development`, where libraries and existing code are fine.
- **Use it for big jobs only.** A one-bug fix through four review gates is a lot of agents for nothing.

## What goes wrong

- **Requirements with no check.** The auditors have nothing to grade, so "done" becomes the workers' opinion.
- **Reviewers that share the workers' context.** The point of the critic, challenger and auditor is fresh eyes. Spawn them clean.
- **Two workers on one file.** Assign file ownership up front.
- **One orchestrator for the whole run.** By milestone four its context is full of stale plans. Start a fresh one per milestone.
- **Mocked tests that pass.** That's exactly what the auditor is for. Make it check the tests really ran.
- **Running out of usage mid-run.** Every role burns the same limits. Estimate the agent count first.

## Sources

| Claim | Source |
|---|---|
| Interview ("specify what, not how"), objective checks, working directory, integrity modes `development`/`demo`/`benchmark`, prompt artifact approved once, Sentinel, Project Orchestrator replaced between milestones, read-only Explorers, Workers with one owner per file, scratch folders, Critic, Challenger, Auditor, Success Auditor, paid plans, hours to days | [Antigravity teamwork docs](https://antigravity.google/docs/teamwork) |
| `/teamwork <task>`, no flags | [Antigravity CLI reference](https://antigravity.google/docs/cli/reference.md) |
| When to use swarm vs boost vs teamwork | [swarm](https://antigravity.google/docs/swarm), [boost](https://antigravity.google/docs/boost), [teamwork](https://antigravity.google/docs/teamwork) |

Docs checked on Nov 29, 2026. Antigravity changes fast, so check the links before you rely on a detail.

## Want more like this?

More agent breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
