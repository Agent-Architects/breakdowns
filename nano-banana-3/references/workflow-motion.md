# Hand-off: layers to a video or motion editor

What the editor needs from you: full-canvas PNG layers that all share one pixel size, a known
stacking order, and a note of anything that is not what it looks like (raster text, repainted
background). This file covers the delivery folder and the import step per tool.

The import notes are general editor practice, not from Google's docs. Menu names move between
versions; check the tool if a step does not match.

## The delivery folder

```
job/
  layer_0.png        background, opaque, repainted where foreground was removed
  layer_1.png        lowest foreground element, transparent
  layer_2.png        ...
  layer_N.png        top element (usually the title)
  rebuilt.png        the layers composited, for a visual check against the source
  layers.json        order, names, size, notes
  nb3-log.jsonl      what was requested, when, with file hashes
```

`layers.json`, written by you after the checks pass:

```json
{
  "source": "poster.png",
  "canvas": [1817, 2272],
  "order_bottom_to_top": [
    {"file": "layer_0.png", "name": "background", "alpha": false},
    {"file": "layer_1.png", "name": "woman in red coat", "alpha": true, "bbox": [412, 380, 1320, 2272]},
    {"file": "layer_2.png", "name": "title BLUE HOUR", "alpha": true, "bbox": [140, 120, 1680, 520], "raster_text": true}
  ],
  "alpha": "straight (unpremultiplied)",
  "notes": ["Title is raster. Retype it in the editor if the copy may change."]
}
```

Take `canvas` from `verify.py dims` and each `bbox` from `content_bbox` in `verify.py layers`.
PNG alpha is straight (not premultiplied); say so, because some tools ask.

Rename the files for humans if you like (`01_background.png`, `02_woman.png`), but keep a
numeric prefix so the order survives sorting.

## Before you hand off

1. `verify.py layers` passes.
2. `verify.py composite ... --compare source` passes and `rebuilt.png` looks right.
3. Each foreground layer looked at over magenta (`verify.py alpha`), no leftover background.
4. If layers will move far (parallax, slide-in), look at `layer_0.png` on its own: the area
   behind each element was invented by the model and will be seen once the element moves.
5. Sized for the timeline. A 2K 9:16 layer is 1530x2720, already larger than 1080x1920. Only
   upscale when the edit zooms in or the timeline is 4K.

## Import, per tool

**After Effects.** Import the PNGs as footage (not as a sequence: untick "PNG Sequence"), make
a composition at the canvas size, drop the layers in order. They line up at the default
position because every layer is full-canvas. Interpret alpha as Straight. For parallax, make
the layers 3D and offset them in Z, then scale each back up to cover.

**Premiere Pro.** Stack the PNGs on video tracks V1 (background) upward. Set the sequence to
the delivery frame size and use "Set to Frame Size" (not "Scale to Frame Size") so all layers
scale by the same factor and stay registered.

**DaVinci Resolve.** Stack on tracks in the Edit page, or bring each layer in as a MediaIn and
Merge in Fusion. Keep the same scale on every layer.

**CapCut.** Background on the main track, each other layer as an overlay above it. Apply the
same scale and position to every layer before animating any of them.

**Remotion or the web.** Absolutely positioned `<Img>` elements in one container the size of
the canvas, in stack order; animate with transforms. An SVG from the `svg` task can be inlined
so the `<text>` and `<g>` nodes are animatable on their own.

**Figma, Illustrator, Affinity.** Place all PNGs at x 0, y 0 on a frame the size of the canvas.
An SVG from the `svg` task opens with live text and groups.

## Motion ideas that suit this kind of split

- Parallax: background drifts slowly, subject a little faster, title fastest.
- Staggered entrance: layers fade or slide in bottom to top.
- Title swap: hide the raster title layer and type the new line as real text in its place.
- Backdrop swap: replace `layer_0.png` with a new background (edit it with `nb3.py edit
  --background opaque`) and keep every foreground layer.

## When the text must stay editable

Layer decomposition gives a picture of the title, not text. Options, most dependable first:

1. Decompose without the title (leave it out of the layer list and ask for the background
   "with all text removed"), then set the title as real text in the editor.
2. Keep the raster title layer as a position and style guide, type over it, then hide it.
3. Generate a vector version with the `svg` task from a text prompt, which returns live
   `<text>`. It is a new design from the prompt, not a conversion of the poster (image to SVG
   is UNVERIFIED).
