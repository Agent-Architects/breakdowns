# Nano Banana 3 skill for Claude Code

You commented BANANA, so here's the skill. This folder is the skill itself: give it to Claude Code and your agent can call every new Nano Banana 3 feature through the Gemini API (object edits, layer splits, transparent PNG cutouts, layered SVG with live text, fonts and hex, upscale to 8K) and knows how to prompt each one.

**[Download nano-banana-3.zip](https://github.com/Agent-Architects/breakdowns/raw/main/nano-banana-3/nano-banana-3.zip)**

## Install

Claude Code: unzip it into your skills folder.

```bash
unzip nano-banana-3.zip -d ~/.claude/skills/
export GEMINI_API_KEY=...   # your own key, in your own shell
```

Claude apps: upload the zip under Settings, Capabilities, Skills.

Then just ask for what you want ("split this poster into layers", "cut the bottle out as a transparent PNG", "upscale this to 8K"). The skill loads on its own. Every call costs money (the model has no free tier), so the skill shows each request with `--dry-run` first and tells you before it spends anything.

Files: [`SKILL.md`](SKILL.md), [`references/`](references/) (features, API, checks, sources), [`scripts/`](scripts/) (`nb3.py` request builder, `verify.py` output checks).

More inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
