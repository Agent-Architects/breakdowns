# Features: call, prompt, gotchas, check

One section per feature. Commands use `scripts/nb3.py`; add `--dry-run` to see the exact request
for free. Request fields are explained in `api.md`, checks in `verify.md`.

## Contents
1. Generate
2. Transparent PNG (alpha)
3. Targeted edit by description
4. Targeted edit with a hard mask
5. Cut out one object ("select")
6. Layer decomposition
7. Layered SVG with live text
8. Upscale to 2K, 4K, 8K
9. Fonts, hex colors, text
10. Consistency across images and turns
11. Localization

---

## 1. Generate

```bash
python3 scripts/nb3.py generate "PROMPT" --aspect 4:5 --size 2K --out job
```

**Prompt template**

```
A [style] [type of image] for [purpose and audience]. [Subject, described specifically].
[Setting and lighting]. [Composition or camera: wide shot, low angle, centered...].
The text "[EXACT WORDS]" in [type style description], placed [where].
[Palette, with hex codes if the brand has them].
```

**Gotchas**
- The default size is 1K. Ask for `2K` when the image will be edited, split or upscaled.
- Without `--mime`, the API may return JPEG. `nb3.py` asks for PNG by default.
- Write sentences, not tag lists. Say what should be there ("an empty street") instead of what
  should not ("no cars").
- For long or exact copy, settle the words first, then put them in quotes in the prompt.
- `--search` grounds the image in Google Search (extra cost per search).

**Check:** `verify.py dims out.png` and look at the image. Read every word of rendered text.

---

## 2. Transparent PNG (alpha)

```bash
python3 scripts/nb3.py generate "A brass steampunk compass game icon with crisp silhouette edges" \
  --background transparent --aspect 1:1 --size 2K --out job
```

Request switch: `response_format.background: "transparent"` (PNG only).

**Prompt template**

```
[The subject only, described specifically], with crisp silhouette edges,
zero white outline, zero outer glow, and zero drop shadow.
```

For glass, smoke or soft shadow: `"a crystal goblet, semi-transparent in the alpha channel"`.

**Gotchas**
- Never write "checkerboard" in the prompt: the model can paint the squares into the pixels.
- Never write "white background", "black background" or "solid background": it leaves light or
  dark fringes. Describe only the subject, or say "isolated on a transparent background".
- `transparent` with `image/jpeg` returns 400.
- Editing an RGBA PNG keeps its alpha. Set `--background transparent` to stay transparent or
  `--background opaque` to place it on a new scene.
- Alpha stores coverage, not refraction: glass will not bend the new background.

**Check:** `verify.py alpha out.png`. Pass means alpha really goes from empty to solid. Then
open the three composites it writes (dark, light, magenta) and look at the edges.

---

## 3. Targeted edit by description

The API form of "tap the thing and change it" when a description is enough.

```bash
python3 scripts/nb3.py edit "PROMPT" --image poster.png --out job
```

**Prompt template** (Google's)

```
Using the provided image, change only the [specific element] to [new element/description].
Keep everything else in the image exactly the same, preserving the original style,
lighting, and composition.
```

Add or remove: `Using the provided image of [subject], please [add/remove/modify] [element].
Ensure the change [matches the lighting / perspective / style].`

**Gotchas**
- This is a soft edit. The model redraws the whole frame, so small drift outside the target is
  possible. When the rest must be untouched, use the hard mask (section 4).
- One change per turn. Chain with `--prev INTERACTION_ID` instead of stacking five changes.
- `nb3.py edit` sends the source image's nearest aspect ratio so the frame does not reflow.

**Check:** `verify.py diff poster.png out.png --heatmap heat.png`. The changed box should sit
on the element you asked about. A large `changed_pct` means the whole image moved.

---

## 4. Targeted edit with a hard mask

Use when "everything else stays the same" has to be true at the pixel level.

```bash
python3 scripts/nb3.py mask-edit base.png mask.png \
  "Replace the cracked blue mug inside the masked area with a matte terracotta ceramic mug, matching the soft workshop lighting." \
  --out job
```

Request: two image blocks tagged `reference_type: "base_image"` and `"mask"`, a text block, and
`response_modalities: ["text", "image"]`.

**Making the mask:** a PNG the exact pixel size of the base, white where edits are allowed,
black where pixels must be kept. Paint it in any editor, or build it from a cutout:

```python
from PIL import Image, ImageFilter, ImageOps
base = ImageOps.exif_transpose(Image.open("base.jpg")); base.save("base.png")
cut = Image.open("cutout.png").convert("RGBA").resize(base.size)   # from section 5
mask = cut.getchannel("A").point(lambda v: 255 if v >= 16 else 0)
mask.filter(ImageFilter.MaxFilter(15)).convert("L").save("mask.png")  # grow the edge a little
```

**Prompt template**

```
Replace [what is there] inside the masked area with [what you want], matching [the lighting /
perspective / material of the scene].
```

**Gotchas**
- Mask must be PNG (JPEG returns 400), same width and height as the base, with some white.
- Camera JPEGs: apply the EXIF rotation to the base before you make the mask.
- Base must be at least 512x512, at most the 2K budget, aspect at most 8:1. Downscale larger
  files first, edit, then upscale.
- Grow the mask a few pixels past the object so the new edge can blend.

**Check:** `verify.py diff base.png out.png --mask mask.png`. `outside_mask_changed_pct`
should be near zero. If the output size differs from the base, the check says so.

---

## 5. Cut out one object ("select")

The app lets you tap or doodle on an object. The API has three ways to say which object.

```bash
# a) by description
python3 scripts/nb3.py cutout scene.jpg --object "the red espresso machine" --out job

# b) by markup, for crowded scenes: draw a bold red box on a COPY
python3 scripts/nb3.py cutout shelf.png --marked shelf_marked.png --object "the clear glass bottle" --out job

# c) centered standalone asset instead of canvas-aligned
python3 scripts/nb3.py cutout scene.jpg --object "the red espresso machine" --centered --out job
```

**Prompt templates** (Google's)

```
Segment and extract only [the object] onto a transparent background. Keep the object at its
original canvas position, scale, lighting, and edge detail. Remove all other objects,
shadows [on the surface], and background.
```

```
Image 1 is the clean original photo. Image 2 has a red box around one specific [object].
Extract ONLY the [object] indicated by the red box from Image 1 onto a transparent background,
keeping its original canvas position, scale, and [detail]. Do not include the red box or any
neighboring objects.
```

Several objects in one call: `Extract 3 separate full-canvas transparent cutouts from this
image, one image per object in this order: (1) ..., (2) ..., (3) ...` (use `nb3.py edit
--background transparent` with that prompt; every image block is saved in order).

**Gotchas**
- With markup, send the clean image first and the marked copy second, so no red bleeds into
  the cutout.
- Say whether the shadow stays or goes. A contact shadow helps when you re-place the object.
- Canvas-aligned cutouts drop straight back over the original; centered ones are for catalogs.
- The model may return a different number of cutouts than asked. Count the files.

**Check:** `verify.py alpha cutout.png`, then for canvas-aligned cutouts
`verify.py composite scene.png cutout.png --out check.png --compare scene.png`: the object
should land exactly on itself (low `mean_abs_diff_vs_original`).

---

## 6. Layer decomposition

```bash
python3 scripts/nb3.py decompose poster.png --out job \
  --layer "the vermilion torii gate" \
  --layer "the calico cat and stone lantern" \
  --layer "the 'KYOTO' title lettering"
```

Returns 3 to 6 full-canvas PNGs in one request: `layer_0.png` is the background with the
foreground removed and filled in; `layer_1..N` are the named elements on transparency, each at
its original position and scale. `--layer` order is bottom to top.

**Prompt template** (Google's; `nb3.py` builds it from the `--layer` values)

```
Decompose this image into N separate full-canvas registered layers, keeping every element at
its EXACT original pixel coordinates and scale (do not re-center, enlarge, or crop any layer):
(1) the clean, fully inpainted background with all foreground subjects and text removed,
(2) [element] isolated at its exact original position and size on a transparent background,
(3) [element] isolated at its exact original position and size on a transparent background, and
(4) [element] isolated at its exact original position and size on a transparent background.
```

**Gotchas**
- Do not set `background`. `"transparent"` makes the background layer transparent too. Leave
  it out (or `"auto"`) and set `mime_type: "image/png"` so layer 0 is not a JPEG.
- Match the source aspect ratio (`nb3.py` picks the nearest one from the file).
- Name each layer. "Split into layers" gives muddy boundaries.
- Use `high` thinking for dense layouts (the script's default here); `medium` is fine and
  faster for a simple 3-layer product shot.
- Layers are raster. The title layer is a picture of text, not editable text. For editable
  type, leave the text out of the split and set it in your editor, or see section 7.
- Layer 0 is repainted across the whole frame, so background pixels that were never covered can
  shift slightly. If they must match the original exactly, keep the original and use layer 0
  only inside a grown mask of the foreground layers.
- One request bills one image per layer and can take minutes. Timeout 300 s or more.
- Layers come back at the requested tier's pixel size, which can differ from the source file.

**Check**
```bash
python3 scripts/verify.py layers job/layer_0.png job/layer_1.png job/layer_2.png job/layer_3.png
python3 scripts/verify.py composite job/layer_*.png --out job/rebuilt.png --compare poster.png
```
The first proves layer 0 is opaque and the others have real alpha and content. The second
rebuilds the poster and compares it with the original; open `rebuilt.png` next to the source.

**Edit one layer and rebuild:** edit `layer_0.png` alone with `nb3.py edit --background opaque`
(for a new backdrop), then composite the untouched foreground layers back on top.

---

## 7. Layered SVG with live text

```bash
python3 scripts/nb3.py svg "A minimalist mid-century modern poster for a jazz festival in Paris, bold geometric saxophone silhouette, warm terracotta, navy, and cream palette, clean title 'PARIS JAZZ 2026'." \
  --aspect 3:4 --size 2K --out job
```

Request switch: `generation_config.image_config.task: "svg_layering"` with
`response_modalities: ["text", "image"]`. Returns an `image/svg+xml` block (with `<text>`
elements and `<g>` groups) and a flattened PNG preview. The script saves both.

**Prompt template**

```
A [style] [poster / logo / infographic] for [purpose], [main shapes described as flat or
geometric forms], [palette], clean title '[EXACT TEXT]' [and other text lines in quotes].
```

**Gotchas**
- Single turn only: no `previous_interaction_id`. No tools.
- Flat, graphic styles suit vector. Photographic prompts do not make sense as SVG.
- The docs only show text to SVG. UNVERIFIED: sending an existing image to get it back as a
  layered SVG. If a user needs that, try one call, run the check, and say plainly whether it
  worked. The supported route for an existing image is layers (section 6) plus real text in
  the editor.
- UNVERIFIED: "scene-aware effects" in SVG output (launch post wording only).
- Live text needs the font on the machine that opens it, or it falls back to another face.

**After generation, the SVG is yours to fix.** It is plain XML, so brand-exact type and color
do not depend on the model: set `font-family` on the `<text>` elements and replace fill values
with the brand hex in a text editor, a script or Illustrator. Keep the raw file too.

**SVG plus a big PNG for print.** The PNG preview and the SVG are two renderings of one design,
and the preview does not follow later edits to the SVG. For print, rasterize the final SVG
yourself at the pixel size you need (Illustrator or Inkscape export, `rsvg-convert -w 7000`,
or `cairosvg`); vector scales without an upscaler and keeps your font and hex. Upscaling the
preview with section 8 is the fallback when you want the model's own rendering; check the
preview is 2K tier before asking for 8K.

**Check:** `verify.py svg job/svg_0.svg --expect-text "PARIS JAZZ 2026" --no-raster`. It lists
the live text strings, counts groups and shapes, and fails if the "SVG" is really an embedded
bitmap. Then open the file, select the title and retype it.

---

## 8. Upscale to 2K, 4K, 8K

```bash
python3 scripts/nb3.py upscale poster_2k.png --size 4K --out job
python3 scripts/nb3.py upscale a.png b.png c.png --size 4K --out job   # up to 14, same order back
python3 scripts/nb3.py upscale --prev INTERACTION_ID --size 4K --out job
```

Request switch: `generation_config.image_config.task: "upscale"` plus
`response_format.image_size`. Default target is 2K.

**No prompt.** Images only. A text prompt returns 400; so does `aspect_ratio`.

**Gotchas**
- 8K needs a 2K-tier input. From 1K: upscale to 2K, then upscale that file to 8K (two calls).
- Asking for 4K scales small inputs 4x and larger ones 2x, so a 512 px input comes back about
  2048 px, not 4096. Bills at the size actually produced.
- `thinking_level` has no effect and tools are not allowed.
- 8K files are huge (a 9:16 8K image is 6120x10880). Most video timelines want 4K at most.
- UNVERIFIED: whether an RGBA input keeps its alpha through upscaling, and whether `--prev`
  works with no `input` field at all (the docs say "or pass previous_interaction_id" without
  showing that request). Run `verify.py alpha` on the result before relying on it.

**Check:** `verify.py dims out.png --min-long 4000`, then compare a 100% crop with the source:
text edges, faces and fine patterns are where an upscaler invents detail.

---

## 9. Fonts, hex colors, text

There is no font parameter and no color parameter. Both are prompt text.

**Prompt templates**

```
Using the provided image, change only the color of [object] to exactly #1F6FEB.
Keep everything else in the image exactly the same.
```

```
Using the provided image, restyle only the headline text in [font name], [weight], [case].
Keep the wording, size, position and everything else exactly the same.
```

```
Create a [image] with the text "[EXACT WORDS]" in a clean, bold, sans-serif font. The color
scheme is [colors with hex codes].
```

**Gotchas**
- UNVERIFIED: named fonts and exact hex values are launch-post claims ("Recolor an object with
  a specific hex code, or restyle text by naming a font"). The API docs only say to describe
  the font style. Treat the result as close, then measure.
- Also describe the font in words ("geometric sans, heavy weight") in case the name is not
  followed.
- For brand-exact type or color, the dependable route is: split the layers, then set real text
  and real fills in the editor or in the SVG.

**Check:** sample the pixel color and compare with the hex:
```python
from PIL import Image
print('#%02X%02X%02X' % Image.open("out.png").convert("RGB").getpixel((x, y)))
```
Sample a flat, unshaded area; lighting changes the value everywhere else. Check fonts by eye
against a specimen of the real face.

---

## 10. Consistency across images and turns

- **Across turns:** keep working in one chain with `--prev ID`. The model sees the earlier
  image, so characters, lighting and layout hold while you change one thing.
- **Across separate images:** pass references with `--ref` (up to 14: up to 10 objects at high
  fidelity and up to 4 characters). Say what each reference is for:
  `Image 1 is the product. Image 2 is the model. Create ... keeping the product's label and
  shape exactly as in image 1.`
- **Detail that must survive** (a face, a logo): describe it in the prompt as well as showing
  it, e.g. `Ensure the woman's facial features remain completely unchanged.`

**Check:** put source and result side by side at 100% on the thing that must match (logo,
face, label text). `verify.py diff` is not meaningful between different compositions.

---

## 11. Localization

```bash
python3 scripts/nb3.py edit "Update this poster to be in Spanish. Do not change any other elements of the image." \
  --prev INTERACTION_ID --out job
# or from a file: --image poster.png instead of --prev
```

**Prompt template** (Google's): `Update this [infographic/poster] to be in [language]. Do not
change any other elements of the image.`

**Gotchas**
- Give the translated copy yourself when wording matters:
  `Replace the headline with "ABIERTO HASTA TARDE" ...`. Do not let the image model choose
  marketing copy.
- Longer translations reflow. Say what may shrink: "reduce the type size if needed to keep the
  layout".
- Best-supported languages are listed in `api.md` (Limits). Others may misspell.

**Check:** read every word in the output, including small print, against the approved copy.
`verify.py diff source.png out.png --heatmap heat.png` shows whether anything besides the text
moved.
