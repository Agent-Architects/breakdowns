# Antigravity /swarm: how to get the most out of it

You commented SWARM, so here's the full breakdown.

**The short version.** Type `/swarm <task>` in an Antigravity chat and that chat becomes a coordinator. It never writes code itself. It spins up named worker subagents and usually a `@verifier`, and they all talk to each other on one shared message board. It's the right tool when the work splits into pieces that can move at the same time (different files, packages or questions). It burns quota fast, so watch your usage and put the test command in the prompt.

## What it does

In the video I say: "This chat now becomes the coordinator of the swarm and will not write any code itself." The docs say the same thing. The coordinator names the workers, posts a public brief for each one, and usually adds a verifier ([Antigravity swarm docs](https://antigravity.google/docs/swarm)).

The roles you'll see:

| Role | What it does |
|---|---|
| Coordinator | Your chat. Plans, names workers, posts briefs. Won't do the technical work, even if you ask it to "just fix this file" |
| Workers | Named subagents (`@parser`, `@fix-1` to `@fix-4`). Each one is its own agent doing one piece |
| `@verifier` | Reads the diffs and runs the tests. The docs say a verifier is usual for every two to four workers |
| `@monitor` | Added when the swarm is big enough. Stays asleep while work is moving and only posts if every member goes quiet before the work is done |

The part that makes it different is the board. Every member can post to `@name`, `@group` or `@all`, so workers coordinate with each other instead of everything going through one chat. There's no private worker-to-worker chat: everything is on the board, which is why you can read the whole thing back ([swarm docs](https://antigravity.google/docs/swarm)).

Idle members, including a coordinator waiting on reports, use no tokens. A member that's waiting wakes up when someone mentions it.

## How to start one

```
/swarm Add unit tests for the date utilities in src/utils/date.ts and the currency formatter in src/utils/currency.ts, and run npm test to verify.
```

Type `/swarm`, press Tab or Enter to insert the command chip, then write the task. There are no flags. Everything you want (how many workers, which model, what the verifier checks) goes in the words of the prompt ([CLI reference](https://antigravity.google/docs/cli/reference.md)).

It works in the Antigravity desktop app and the CLI, on all plans. It's still marked Preview. Business and enterprise accounts only get it if an admin allows it ([swarm docs](https://antigravity.google/docs/swarm)).

## Where to watch it

**Desktop app.** The coordinator's reply links to **Open the Swarm UI**. The Swarm pane opens in the side panel with three tabs:

- **Board:** every post with sender, recipients, number and time. Unread posts sit under a **New** divider. Search, filters and a Follow toggle.
- **Members:** the coordinator, then **Active**, **Standing by** and **Retired**. Each row shows status, model and current work. Click a member to open its chat.
- **Graph:** who mentioned whom, with thicker arrows for more posts. You can replay it from the first post.

You can reopen it later from the link, or Overview, then Plugins, then Swarm.

**CLI.** Open the board with `/swarm board`, Alt+S, or arrow down to the status row and press Enter. It's full screen with three panes: the roster (working, waiting or killed, plus model), the posts, and the selected message. On a terminal at least 28 rows tall there's an Overview on top with the goal, tasks done and blocked count ([CLI reference](https://antigravity.google/docs/cli/reference.md), [changelog](https://antigravity.google/changelog.md)).

Board keys: `j`/`k` to move, `f` to follow, `p` to filter to one member, `o` to open that member's conversation, `q` to close. On macOS, Alt+S only works if your terminal sends Option as Alt. `/swarm board` works everywhere.

Small correction to the video: I say "/swarmboard". The command in the CLI reference is `/swarm board`, with a space.

## When to use it (and when not to)

| Use | When |
|---|---|
| `/swarm` | The work splits cleanly: three API handlers, one broken package each, three read-only investigations. Minutes to hours |
| `/boost` | One hard problem that doesn't split: a race condition, an algorithm, a tangled refactor. Paid plans |
| `/teamwork` | A big job with milestones that runs for hours or days, after an interview. Paid plans |

That table is from the swarm, boost and teamwork pages, which agree with each other ([swarm](https://antigravity.google/docs/swarm), [boost](https://antigravity.google/docs/boost), [teamwork](https://antigravity.google/docs/teamwork)).

If the job doesn't split, a swarm is just a more expensive way to do it. One worker per file is the pattern the docs use so no two workers edit the same file.

## Prompts that work

These are the official examples. Each names the files, gives each piece its own worker and says how to check the result.

Parallel files:

```
/swarm Add input validation to the three API handlers in src/routes/users.ts, src/routes/orders.ts, and src/routes/products.ts. Give each handler its own worker, add tests next to each handler, and have a verifier run npm test when they finish.
```

Verifier on a different model:

```
/swarm Add retry with exponential backoff to the HTTP client in pkg/httpclient and the webhook sender in pkg/webhooks. Run the verifier on a different model than the workers, and have it check for race conditions and run go test -race ./....
```

Read-only investigation:

```
/swarm Find out why our CLI takes four seconds to start. Have three read-only workers investigate module imports, configuration loading, and plugin discovery separately, then combine their findings on the board into a ranked list of fixes.
```

One package per worker:

```
/swarm Run pytest across the repository, group the failing tests by package, assign one worker per broken package to fix the failures without deleting assertions, and have a verifier re-run the full suite.
```

Named roles:

```
/swarm Audit this repository's tests and docs in parallel: have @test-audit list untested edge cases, @docs-audit check README commands against project scripts, and @verifier cross-check both reports on the board.
```

## Controls you set in the prompt

- **Model.** Workers use your chat's model unless the prompt names another one you can pick. You can ask the coordinator to move a waiting worker to another model and it keeps its conversation.
- **Working copies.** By default workers share your workspace. If several edit or build at once, the coordinator can give each one its own working copy (it includes staged, unstaged and untracked files). Removing a worker deletes its copy, so the coordinator lands the changes first ([swarm docs](https://antigravity.google/docs/swarm), [changelog](https://antigravity.google/changelog.md)).
- **Worker count.** No published cap. The coordinator decides. Ask for a number if you care.

## Usage: the thing that bites

Every worker is its own agent, so a swarm uses quota much faster than one chat. The CLI menu labels it "Preview & Quota Heavy" ([changelog](https://antigravity.google/changelog.md)). Models in a group share a five-hour limit and a weekly limit ([usage docs](https://antigravity.google/docs/cli/commands/usage)).

What happens when you hit the limit is the catch. The docs say a member shows the quota error once and doesn't retry. It also doesn't restart when the five-hour window refreshes. It stays paused until there's a new board post, a model switch, or a direct message from you ([swarm docs](https://antigravity.google/docs/swarm)). So a swarm you left running can sit dead for hours after the quota is back.

My pro tip from the video: have one session watch Antigravity's usage and ping the other agents when you're getting close to your limits. On top of that:

1. Run `/usage` (alias `/quota`) before you start so you know how much of the five-hour bar you have.
2. If the swarm stalls after a limit, post to the board or message the worker that stopped. That's what wakes it.

## Steering a running swarm

- **Talk to the coordinator for anything everyone needs to know.** A direct message to one worker (typed in its box, or `@verifier also run the integration tests` in the CLI) goes to that worker only and never hits the board.
- **Don't kill a worker you still need.** Killed is permanent. It can't be revived, and its working copy is deleted. The coordinator adds a new worker instead.
- **Approvals.** If a worker is waiting on a tool approval, the CLI footer counts the requests. Alt+J jumps to the next waiting worker, Ctrl+K approves without leaving the main chat, and `/agents` lists the workers.

## Checklist before you hit enter

```markdown
- [ ] The task splits into pieces that can run at the same time
- [ ] Each piece is named (file, package or question), one worker each
- [ ] The prompt says how to check: npm test, go test -race ./..., pytest
- [ ] The prompt asks for a verifier (on a different model if you want a second opinion)
- [ ] Checked /usage: enough of the five-hour bar left
- [ ] Someone (you, or a session) is watching usage and will poke the board if it stalls
- [ ] Uncommitted work is safe (commit or stash) before workers get copies
```

## Copy-paste prompt: turn your task into a good swarm

Paste this into a normal Antigravity chat first (not `/swarm`). It writes the `/swarm` prompt for you.

```text
I want to run /swarm in Antigravity on this task: <describe the task>

Don't change any files. Read the repo and write me a /swarm prompt.

1. Decide if this task really splits into independent pieces. If it
   doesn't, say so and tell me whether /boost (one hard problem) or
   /teamwork (multi-day, milestones) fits better, and stop.
2. Split it into pieces with no two workers editing the same file.
   Name each worker after its piece (e.g. @users-handler).
3. For each piece, write the exact check: the test command, the file
   the tests go in, and what passing means.
4. Add a @verifier that runs the full check at the end and sends
   failures back to the worker who wrote them. Say if it should use a
   different model than the workers.
5. If any piece is read-only (investigation), say so in the prompt.
6. Output one /swarm prompt I can paste, under 120 words, then a list
   of the workers and their files so I can sanity check it.
```

## What goes wrong

- **Swarming a job that doesn't split.** You pay for five agents to step on each other. Use `/boost` or a normal chat.
- **No test command in the prompt.** The verifier has nothing concrete to run.
- **Walking away while near the limit.** Members don't wake up on the quota refresh. Watch usage or poke the board.
- **Messaging one worker when everyone needed the change.** Direct messages skip the board. Go through the coordinator.
- **Killing a worker before its changes landed.** Its working copy is gone.
- **Typing `/swarmboard`.** It's `/swarm board`.

## Sources

| Claim | Source |
|---|---|
| Coordinator doesn't write code, named workers, public briefs, `@verifier` per 2 to 4 workers, `@monitor`, `@name`/`@group`/`@all`, no private worker chat, idle uses no tokens, Board/Members/Graph tabs, model and working-copy controls, killed is permanent, direct messages skip the board, quota pause until a post/model switch/DM, all plans, Preview, admin gate for business | [Antigravity swarm docs](https://antigravity.google/docs/swarm) |
| `/swarm <task>`, `/swarm board` (Alt+S), no flags | [Antigravity CLI reference](https://antigravity.google/docs/cli/reference.md) |
| App v2.31.0 launch, CLI v1.5.5 "Preview & Quota Heavy" label and working copies with uncommitted files, v1.5.14 Overview | [Antigravity changelog](https://antigravity.google/changelog.md) |
| Five-hour and weekly limits shared per model group, `/usage` | [Antigravity usage docs](https://antigravity.google/docs/cli/commands/usage) |
| When to use swarm vs boost vs teamwork | [swarm](https://antigravity.google/docs/swarm), [boost](https://antigravity.google/docs/boost), [teamwork](https://antigravity.google/docs/teamwork) |

Docs checked on Nov 29, 2026. Antigravity ships fast and /swarm is still in Preview, so check the links before you rely on a detail.

## Want more like this?

More agent breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
