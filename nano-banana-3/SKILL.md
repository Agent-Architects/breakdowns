---
name: nano-banana-3
description: Use Google's Nano Banana 3 image model (API id gemini-nano-banana-3) through the Gemini API - generate and edit images, cut one object out as a transparent PNG, split a poster or photo into registered layers, edit only inside a mask, export layered SVG with live text, upscale to 4K or 8K, localize text, and hand layers to a video or motion editor. Use this skill whenever the user mentions Nano Banana, Gemini image generation or editing, transparent or alpha PNGs, cutouts, background removal, layer decomposition, "make this poster editable", parallax or animatable layers, SVG export of generated art, AI upscaling to 4K or 8K, or translating the text inside an image, even if they never name the model or the API. Includes tested request builders, prompt templates from Google's docs, and free local checks that prove an output is really transparent, really layered and really untouched outside the edit.
---

# Nano Banana 3

Nano Banana 3 is Google's image model with production-asset outputs: real alpha, registered
layers, hard masks, layered SVG and direct upscaling. This skill is the API route to each of them.

Everything here comes from Google's own documentation, read 2026-12-08 (`references/sources.md`).
The main calls were each run once against the live API on 2026-12-08 (results in
`references/sources.md`); anything marked UNVERIFIED was not. Treat the first real call of a
feature as a test and run the matching check from `references/verify.md`.

## Rules that keep you out of trouble

- **Model id:** `gemini-nano-banana-3`. API: the Interactions API on `v1beta`.
- **Paid only.** The model has no free tier, so every call costs money. Before the first call in
  a session, tell the user the size you plan to request and point them at the pricing page
  (`references/api.md`, Cost). Build and show the request with `--dry-run` first; it is free.
- **Key from the environment only.** Read `GEMINI_API_KEY` (or the variable name the user gives
  you). Never write a key into a file, a command line, a log or a reply.
- **Do not invent parameters.** If a control is not in `references/api.md`, it is a prompt, not a
  parameter. Items marked UNVERIFIED in `references/sources.md` are launch-post claims or
  untested paths: say so when you rely on one.
- **Verify before you say it worked.** A PNG can be RGBA and still fully opaque; a "layered" SVG
  can be one embedded bitmap. `scripts/verify.py` checks these for free.
- **Set a 300 second timeout** or more for layer splits, SVG, 4K and 8K.

## Setup

```bash
export GEMINI_API_KEY=...        # the user does this in their own shell; never echo it
python3 scripts/nb3.py generate "A test prompt" --dry-run    # prints the request, no key, no cost
```

`scripts/nb3.py` uses only the Python standard library. `scripts/verify.py` needs Pillow for the
pixel checks (`python3 -m pip install pillow`); its `svg` and `dims` checks need nothing.

If the user prefers the official SDK (`pip install google-genai`) or curl, `references/api.md`
has the same call in both forms.

```python
from google import genai
client = genai.Client(http_options={"api_version": "v1beta", "timeout": 300_000})  # key from env
interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input="A minimalist poster for a jazz night, title 'BLUE HOUR'",
    response_format={"type": "image", "mime_type": "image/png",
                     "aspect_ratio": "4:5", "image_size": "2K"},
)
```

## Pick the call

| The user wants | Call | The switch that matters |
| :--- | :--- | :--- |
| A new image | `nb3.py generate` | `response_format.image_size` (default is 1K, ask for 2K) |
| A sticker, icon or asset with no background | `nb3.py generate --background transparent` | `background: "transparent"` + PNG |
| Change one thing, keep the rest | `nb3.py edit` | prompt: "change only X, keep everything else exactly the same" |
| Change one thing and guarantee the rest is untouched | `nb3.py mask-edit` | base image + binary PNG mask, white = editable |
| Pull one object out ("select this") | `nb3.py cutout` | `background: "transparent"`, describe or mark the object |
| Split a poster or photo into layers | `nb3.py decompose` | name every layer; do NOT set `background` |
| Editable vector with live text | `nb3.py svg` | `image_config.task: "svg_layering"` |
| Bigger file for print or a 4K timeline | `nb3.py upscale` | `image_config.task: "upscale"`, no prompt, no aspect |
| Same design in another language | `nb3.py edit --prev ID` | multi-turn with `previous_interaction_id` |
| Same character or product across images | `nb3.py generate --ref a.png --ref b.png` | up to 14 reference images |

Each row has its own section in `references/features.md` with the request, a prompt template,
the gotchas and the check to run. Read the section for the feature you are about to use; the
gotchas are where the money gets wasted.

## What is API and what is app-only

People will ask for things they saw in a demo. Be exact about where each one lives.

| Seen in the launch | In the API? | What to do |
| :--- | :--- | :--- |
| Tap or draw on an object to select it | No. Gemini app and Flow UI only | Describe the object, or send a marked-up copy, or send a hard mask |
| Split an image into layers | Yes | `decompose` |
| Transparent PNG | Yes | `background: "transparent"` |
| SVG with editable text | Yes, from a text prompt | `svg`. From an existing image: UNVERIFIED |
| Name a font, give a hex code | Prompt only, no parameter. UNVERIFIED accuracy | Put the font name and hex in the prompt, then check the result |
| 4K and 8K | Yes | `image_size`, or `upscale` an existing image |
| Flow Style Packs, batch edit, Flow Tools | No. Flow only | Not available through the API |

## The workflow: poster to motion-ready layers

This is the main use: one flat poster in, a folder a video editor can animate out.

1. **Get the poster.** Use the user's file, or generate one at `--aspect 4:5 --size 2K`
   (9:16 for vertical video). Generate at 2K: 8K upscaling needs a 2K-tier input.
2. **List the layers with the user** before calling. Name each element that should move on its
   own (subject, prop, title, badge). 2 to 5 foreground layers; the background is layer 0.
3. **Decompose.**
   ```bash
   python3 scripts/nb3.py decompose poster.png --out job \
     --layer "the woman in the red coat" \
     --layer "the 'BLUE HOUR' title lettering" \
     --layer "the gold date badge in the top right corner"
   ```
   Writes `job/layer_0.png` (background) to `job/layer_3.png` in z-order.
4. **Check the stack.** `verify.py layers` (layer 0 opaque, the rest truly transparent), then
   `verify.py composite ... --compare poster.png` (the stack rebuilds the poster). If a layer is
   shifted, cropped or empty, rerun with a more specific layer description. Do not "fix" it by
   nudging in the editor.
5. **Editable type (optional).** Decomposed layers are raster, so the title cannot be retyped.
   If the text must stay editable, either leave the title out of the split and set it as real
   text in the editor, or make a vector version with `nb3.py svg` (text-prompt driven).
6. **Upscale what needs it.** For a 4K timeline, `nb3.py upscale job/layer_*.png --size 4K`.
   One call takes up to 14 images and returns them in input order. Check that alpha survived
   with `verify.py alpha` on an upscaled foreground layer (UNVERIFIED: the docs do not say
   whether upscaling keeps the alpha channel). If it did not, upscale the flat poster instead
   and decompose the larger file, or keep 2K layers and scale them in the editor.
7. **Hand off.** Deliver the folder: `layer_0.png` ... `layer_N.png`, a `layers.json` with the
   order, names and pixel size, the rebuilt composite, and the jsonl log. Every layer is
   full-canvas and registered, so the editor imports them at position 0,0 with no alignment.
   Import notes for After Effects, Premiere, DaVinci, CapCut and Remotion are in
   `references/workflow-motion.md`.

## Prompting, in one paragraph

Describe the scene in sentences, not keyword lists. Be specific about what you want and why
("a logo for a high-end minimalist skincare brand"). Say what should be there instead of what
should not ("an empty street" rather than "no cars"). For edits, name the one thing that
changes and state that everything else stays the same. For text, write the exact words in
quotes and describe the type style. Change one thing per turn and chain turns with
`previous_interaction_id`. Templates per feature are in `references/features.md`.

## Provenance and honesty

Google's docs state that every generated image carries an invisible SynthID watermark, and the
launch post adds C2PA Content Credentials. Never offer to remove or evade either. Tell the user
their outputs are marked as AI-made. Details and how to check: `references/verify.md`.

## Files

- `references/api.md` - endpoint, headers, request and response shape, every parameter, limits,
  errors, cost pointer.
- `references/features.md` - one section per feature: call, prompt template, gotchas, check.
- `references/verify.md` - what each check proves and how to read it.
- `references/workflow-motion.md` - the hand-off to video and motion tools.
- `references/sources.md` - every source with the date read, and the confirmed / app-only /
  UNVERIFIED table.
- `scripts/nb3.py` - request builder and caller (`--help`, `--dry-run`).
- `scripts/verify.py` - free local checks.
