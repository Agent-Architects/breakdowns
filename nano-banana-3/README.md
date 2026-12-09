# Nano Banana 3: the skill that lets Claude Code use every new feature

You commented BANANA, so here's the skill from the video. Drop it into Claude Code and your agent knows how to call every new Nano Banana 3 feature through the Gemini API, and how to prompt it.

**The short version.** Nano Banana 3 is Google's new image model (API id `gemini-nano-banana-3`). The big change is production files: it can cut one object out as a real transparent PNG, split a flat image into separate layers, edit only inside a mask, export layered SVG with live text, and upscale to 4K or 8K. I built this skill from Google's API docs and prompting guide, then tested the main calls against the live API. Every image in the video was made with it.

## Install

```bash
# Claude Code looks for skills in ~/.claude/skills (or .claude/skills inside a project)
git clone https://github.com/Agent-Architects/breakdowns.git
cp -R breakdowns/nano-banana-3/skill/nano-banana-3 ~/.claude/skills/
export GEMINI_API_KEY=...   # your own key, in your own shell
```

Then just ask Claude Code for what you want ("split this poster into layers", "make a transparent PNG of the bottle", "upscale this to 8K"). The skill loads on its own.

The model has no free tier, so every call costs money. The skill builds and shows each request with `--dry-run` first (free), and tells you the size before it spends anything.

## What's inside

| File | What it does |
|---|---|
| [`SKILL.md`](skill/nano-banana-3/SKILL.md) | The rules, setup, and a "pick the call" table for every feature |
| [`references/features.md`](skill/nano-banana-3/references/features.md) | One section per feature: the API call, the prompt template, gotchas, and how to check the output |
| [`references/api.md`](skill/nano-banana-3/references/api.md) | Auth, the Interactions API request shape, Python SDK and curl versions, cost |
| [`references/verify.md`](skill/nano-banana-3/references/verify.md) | Free local checks: is the PNG really transparent, is the SVG really layered with live text, did anything change outside the edit |
| [`references/workflow-motion.md`](skill/nano-banana-3/references/workflow-motion.md) | The workflow from the video: poster, layers, exports, hand-off to a video or motion editor |
| [`references/sources.md`](skill/nano-banana-3/references/sources.md) | Every Google source with the date read, what was confirmed by live calls, and what is still unverified |
| [`scripts/nb3.py`](skill/nano-banana-3/scripts/nb3.py) | Request builder for generate, edit, mask edit, cutout, layers, SVG, upscale (Python standard library only) |
| [`scripts/verify.py`](skill/nano-banana-3/scripts/verify.py) | The output checks (needs Pillow for the pixel checks) |

## The five features from the video

1. **Edit one object.** In the Gemini app and Flow you tap or draw on it. Through the API you describe it, or send a hard mask so only that area changes. `verify.py` diffs everything outside the mask so you can prove the rest stayed put.
2. **Split a flat image into layers.** One call returns registered layers (background, objects, text), with the hidden parts filled in. In my test a 5-layer split at 2K took about 97 seconds.
3. **Production files.** Transparent PNG cutouts with real alpha, and layered SVG with live `<text>` you can retype in your own editor.
4. **Fonts and hex codes.** These go in the prompt (there is no API parameter for them). In my test the color landed on the right hue but not the exact hex, so check it.
5. **Resolution.** Native 1K and 2K, upscale to 4K and 8K. It's rolling out in the Gemini app, AI Studio, Flow and the API.

## What it cost me to test

Measured on 2026-12-08: about 0.05 USD for a 1K image, about 0.06 for a 2K image or an edit, about 0.29 for a 5-layer split at 2K, and 0.34 for an 8K upscale. Thinking tokens are billed on top. Prices change, so check Google's pricing page before you run a batch.

Some things are marked UNVERIFIED in the skill (named fonts, image to SVG, whether alpha survives upscaling). They come from the launch post or weren't tested yet, and the skill tells your agent to say so when it relies on one. Results vary, so check the outputs yourself.

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
