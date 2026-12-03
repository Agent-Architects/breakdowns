# How AI agent tool calls actually work under the hood

You commented TOOLCALL, so here's the full breakdown.

**The short version.** An AI model by itself cannot browse the web, edit a file, or run a command. It is just math running on model weights: text in, text out. The **harness** (the code wrapping the model) is what actually executes tools. Every time an agent "does" something in the real world, the model outputs a structured request asking for a tool, the harness intercepts that output, runs the real code on your machine or over the network, and feeds the result back into the model's next input.

## The 5-step tool-call loop

Every coding agent and AI assistant follows this exact cycle:

```text
1. Harness sends context + tool definitions to the model
        |
        v
2. Model outputs a structured tool request
   (e.g. tool: "web_search", args: { query: "..." })
        |
        v
3. Harness parses the model's output and detects the tool request
        |
        v
4. Harness executes the real code (HTTP request, bash command, file read)
        |
        v
5. Harness appends the tool's output to the conversation and calls the model again
```

The model never touches your filesystem, your terminal, or the internet directly. It only ever writes text requesting that the harness act on its behalf.

## Why understanding this changes how you build with agents

Once you see the split between **model** (text generator) and **harness** (tool executor), four things click immediately:

1. **Tool results burn context tokens.** Everything the harness returns in step 5 goes straight back into the model's prompt. A noisy command that dumps 20,000 lines of logs clogs the model's working memory. Filtering output (`head`, `tail`, `--quiet`, JSON fields) makes the agent smarter and cheaper.
2. **Permissions and safety live in the harness, not the prompt.** Telling a model "please never delete files" is a soft suggestion. Blocking dangerous commands or requiring approval inside the harness before step 4 executes is a hard boundary.
3. **Better tools beat longer prompts.** If a model keeps guessing wrong, don't write a 500-word lecture. Give the harness a clean deterministic tool (a test script, linter, schema checker, or query CLI) that returns exact ground truth in step 5.
4. **Errors are just feedback for the next loop.** When a tool returns a clear error message instead of failing silently, the model reads that error on the next turn and self-corrects.

## Good tool vs. frustrating tool (for an agent)

| Trait | Weak tool for agents | Strong tool for agents |
|---|---|---|
| **Output size** | Dumps huge raw logs or full HTML pages | Returns concise, structured results |
| **Error messages** | Silent exit or generic "Error 500" | Prints exact cause and what argument failed |
| **Determinism** | Depends on interactive clicks or hidden state | Accepts explicit arguments, returns repeatable output |
| **Safety** | Destructive by default | Supports `--dry-run` or read-only checks first |

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
