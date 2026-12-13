# Open source vs closed source harnesses: which one to run your agent in

You commented OPENSOURCE, so here's the full breakdown, written so you can hand this page straight to your agent.

**The short version.** A closed source harness is an app you can use but can't see inside or change. It's polished and it's the easiest pick for non-technical knowledge work. An open source harness is code you can download. Your agent can read that code and change it for you: a different interface, your own rules, your own workflows. Claude Code and the ChatGPT app are closed. OpenCode, Cline and Goose are open.

## What a harness is

The model is the brain. The harness is the app around it that turns the brain into an agent. It writes the system prompt, gives the model tools (read files, run commands, search the web), runs the loop that feeds results back in, and decides what you see on screen. Same model, different harness, different agent. For more on that, see [Model vs harness](../model-vs-harness/).

## Closed vs open

| | Closed source | Open source |
|---|---|---|
| Code access | You get the app, not the code | The full code is on GitHub, you can download it |
| Customization | Only through the doors the vendor gives you: instruction files, settings, skills, hooks | Everything above, plus you can change the code itself: interface, prompts, tools, the loop |
| Polish | Usually higher. A company ships, tests and supports it | Varies. Some are very polished, some are rough |
| Updates | Arrive on their own. You get new features and changes whether you want them or not | You choose when to pull updates. If you changed the code, you may have to merge your changes with theirs |
| Cost and model choice | Usually tied to the vendor's plan and the vendor's models | The software is free. You pick the model provider and pay them (or run a local model) |

One thing people get wrong: closed doesn't mean you can't customize at all. Claude Code, for example, reads a `CLAUDE.md` file, supports skills and hooks, and has settings. You just can't go past what those features allow.

## Who should pick which

**Pick closed if:**

- You do mostly knowledge work: writing, research, docs, email, planning.
- You want it to just work, with support and a polished app.
- You're happy with one vendor's models and plan.

**Pick open if:**

- You want to change how the app looks or works, not just what it's told.
- You want rules and workflows the closed app doesn't support.
- You want to pick your own model, switch between providers, or run local models.
- You want to read exactly what the harness sends to the model.

You don't have to pick one forever. Plenty of people use a closed app for daily work and an open one for the stuff they want to bend to their needs.

## The examples from the video

### Closed

**Claude Code** (Anthropic). A coding agent that "reads your codebase, edits files, runs commands, and integrates with your development tools," and runs in the terminal, IDEs, a desktop app and the browser ([overview](https://code.claude.com/docs/en/overview)). There is a public GitHub repo, but it holds docs, examples and plugins, not the app's source code. Its license reads "© Anthropic PBC. All rights reserved" ([LICENSE.md](https://github.com/anthropics/claude-code/blob/main/LICENSE.md)). Most surfaces need a Claude subscription or an Anthropic Console account. You customize it with `CLAUDE.md`, skills and hooks.

**ChatGPT / Codex app** (OpenAI). The ChatGPT desktop app is where you "Choose ChatGPT or Codex" in one workspace, on macOS, Windows or Linux ([app docs](https://learn.chatgpt.com/docs/app)). It isn't on OpenAI's open source list, and that list marks the Codex IDE extension and Codex cloud as "Not open source" ([Codex open source page](https://learn.chatgpt.com/codex/open-source)).

A catch worth knowing: the **Codex CLI** is open source under Apache 2.0 ([github.com/openai/codex](https://github.com/openai/codex)), along with the Codex SDK and app server. So the terminal version of Codex is something you can read and fork. OpenAI says that repo doesn't accept outside code contributions, so changes stay in your own fork.

### Open

**OpenCode.** "The open source AI coding agent." It runs as a terminal app, a desktop app or a web app, and supports many model providers ([docs](https://opencode.ai/docs)). License: MIT. Code: [github.com/anomalyco/opencode](https://github.com/anomalyco/opencode). Site: [opencode.ai](https://opencode.ai). It reads `AGENTS.md` (or `CLAUDE.md` if there's no `AGENTS.md`) for rules ([rules docs](https://opencode.ai/docs/rules/)), and you can add your own slash commands as markdown files ([commands docs](https://opencode.ai/docs/commands/)).

**Cline.** "The open source coding agent in your IDE, terminal, & desktop!" It runs as a VS Code extension, a JetBrains plugin, a CLI and a desktop app. License: Apache 2.0. Code: [github.com/cline/cline](https://github.com/cline/cline). Site: [cline.bot](https://cline.bot). You can bring your own key for cloud providers or local models ([docs](https://docs.cline.bot/getting-started/what-is-cline)). Rules live in a `.clinerules/` folder in your project ([rules docs](https://docs.cline.bot/customization/cline-rules)).

**Goose.** A general-purpose agent "for coding, research, writing, automation, and data analysis," with a desktop app and a CLI, that connects to "over 85 providers" ([README](https://github.com/aaif-goose/goose)). License: Apache 2.0. Code: [github.com/aaif-goose/goose](https://github.com/aaif-goose/goose). Docs: [goose-docs.ai](https://goose-docs.ai/). It started at Block (the repo used to live at `github.com/block/goose`) and is now part of the Agentic AI Foundation at the Linux Foundation. Rules go in `AGENTS.md` or `.goosehints` ([hints docs](https://goose-docs.ai/docs/guides/context-engineering/using-goosehints)), and "recipes" package prompts, extensions and settings into reusable workflows ([recipes](https://goose-docs.ai/docs/guides/recipes/)).

| Harness | Open source? | License | Official link |
|---|---|---|---|
| Claude Code | No | All rights reserved | [code.claude.com](https://code.claude.com/docs/en/overview) |
| ChatGPT / Codex app | No (the Codex CLI is) | Not published (CLI: Apache 2.0) | [learn.chatgpt.com](https://learn.chatgpt.com/docs/app) |
| OpenCode | Yes | MIT | [opencode.ai](https://opencode.ai) |
| Cline | Yes | Apache 2.0 | [cline.bot](https://cline.bot) |
| Goose | Yes | Apache 2.0 | [goose-docs.ai](https://goose-docs.ai/) |

## How to start customizing an open source harness

Using OpenCode as the example. The same steps work for Cline or Goose.

1. **Clone it.** `git clone https://github.com/anomalyco/opencode.git`, then open the folder in the agent you already use.
2. **Have your agent read the codebase.** Ask it to map where the system prompt lives, how tools are defined, how the interface is drawn, and how config and rules are loaded. Don't change anything yet. You want a map first.
3. **Change a rule before you change code.** Most of what you want is a rule. Put it in an `AGENTS.md` file in your project (or the global one at `~/.config/opencode/AGENTS.md`). Only edit the system prompt or source code when a rule can't do it.
4. **Add a custom command or workflow.** In OpenCode, a markdown file at `.opencode/commands/review.md` becomes the `/review` command. The file body is the prompt, and `$ARGUMENTS` is whatever you type after the command. For bigger changes (a new panel, a new tool), have your agent make the change in the source and run the project's tests.
5. **Keep your changes in git.** Make your own branch or fork, commit each change with a clear message, and pull updates from the original repo on your schedule. That way an update never silently wipes your work, and you can always see what you changed.

## Copy-paste prompt

Give this to your agent from inside the cloned repo.

```text
This folder is an open source AI agent harness. I want to customize it.
Don't edit any files yet.

1. Read the README, the docs folder and the main source folders. Give me
   a short map: where the system prompt is built, where tools are defined,
   where the interface is drawn, how rules and config files are loaded,
   and how custom commands or workflows are added.
2. Tell me which customizations need no code at all (rules files, config,
   custom commands) and which need source changes.
3. Propose 5 customizations that would help me, based on how I work:
   [describe your work here]. For each one: what it does, which files
   change, how hard it is (easy, medium, hard), and how we'd test it.
4. Tell me how to keep my changes in git so I can still pull updates
   from the original repo.

Wait for me to pick one before you change anything.
```

## Things to watch

- **You own your changes.** When the original project updates, your edits can conflict. Small, well-named commits make that easy to fix.
- **Read the license.** MIT and Apache 2.0 both let you use and modify the code. Check the license file before you share a modified version.
- **Polish varies.** An open source harness can be rougher than a paid app. Try it on a small project first.
