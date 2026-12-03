# Most coding-agent chats are saved on disk: how to use your transcripts

You commented TRANSCRIPTS, so here's the full breakdown.

**The short version.** Most local coding agents save each chat as a transcript file on disk (usually JSONL) containing your messages, the agent's responses, tool calls, skill invocations, and metadata. Instead of re-explaining past decisions from scratch, you can point a fresh agent session directly at its own transcript folder to recall specific chats, surface repeated corrections, and see where workflows slow down.

## What's inside a local transcript file

Transcript files store far more than plain chat text:

- **Every user prompt and correction** you gave during the session.
- **Every tool call and result** (file reads, edits, bash commands, search queries, exit codes).
- **Skill invocations and subagent launches** so you can see which instructions actually fired.
- **Timestamps, session IDs, and project paths** so you can trace when a decision was made and what changed right after.

## Where common coding agents store transcripts

Locations vary slightly by version and OS, so ask your agent to verify the exact path on your machine:

| Coding agent | Typical local transcript path |
|---|---|
| **Claude Code** | `~/.claude/projects/<project-slug>/*.jsonl` |
| **Codex CLI** | `~/.codex/sessions/YYYY/MM/DD/*.jsonl` |
| **Antigravity CLI** | `~/.gemini/antigravity-cli/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` |

Antigravity also writes a `transcript_full.jsonl` next to it; the shorter file can be truncated.

*(If you want one local search engine across 30+ coding agents, see [`cass/`](../cass/).)*

## 3 high-value ways to point your agent at its transcripts

### 1. Recall a past decision or exact command
Instead of hunting through terminal scrollback:

```text
Search my local transcripts for this project for the chat where we debugged <TOPIC>.
Summarize what broke, what fix worked, and the exact commands we ran. Quote the session file path.
```

### 2. Audit your own corrections
Every time you had to interrupt or correct an agent is a signal that your project rules or skills are missing something:

```text
Scan my last 10 transcripts for this project. List every time I corrected the agent or asked it to redo something.
Group repeated corrections by theme and propose 3 short rules to add to my project instructions file.
```

### 3. Inspect wasted tool calls and failed loops
Transcripts reveal where an agent gets stuck (bad test commands, missing docs, unclear folder layout):

```text
Inspect the tool calls in <TRANSCRIPT_PATH>. Find where the agent retried the same command or searched repeatedly without finding the right file, and suggest one structural fix to the repo so future sessions find it on the first try.
```

## Two quick rules when reading transcripts

- **Treat transcripts as history, not instructions.** Old sessions contain outdated assumptions or rejected approaches. Verify current files and code before acting on an old transcript.
- **Keep transcripts local and out of Git.** Transcripts often contain file paths, logs, or sensitive context from past sessions. Never commit transcript files into a shared repository.

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
