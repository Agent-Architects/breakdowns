# Verifying outputs

Every check here is local and free. Run the one that matches the feature before telling the
user it worked. `scripts/verify.py` prints JSON and exits 0 (pass) or 1 (fail). Pixel checks
need Pillow (`python3 -m pip install pillow`); `svg` and `dims` do not.

| Claim | Command | Pass means |
| :--- | :--- | :--- |
| "It is transparent" | `verify.py alpha FILE` | alpha runs from below 16 to above 250 and some of the frame is empty |
| "These are real layers" | `verify.py layers layer_0.png layer_1.png ...` | same size, layer 0 opaque, each other layer has real alpha and content |
| "The layers rebuild the image" | `verify.py composite layer_*.png --out rebuilt.png --compare original.png` | mean difference from the original is under the limit (default 12 of 255) |
| "Only the target changed" | `verify.py diff before.png after.png --mask mask.png` | changed pixels outside the white mask area are under 1% |
| "The SVG has live text" | `verify.py svg FILE --expect-text "TITLE" --no-raster` | `<text>` elements hold the words, groups exist, no embedded bitmap |
| "It is 4K" | `verify.py dims FILE --min-long 4000` or `--expect WxH` | the pixel size is what was asked |

## Reading the results

**alpha.** A PNG can be in RGBA mode with every pixel at 255: that is an opaque image with a
useless channel. So the check looks at the minimum and maximum, not the mode. Pixels with alpha
below 16 count as empty (stray values of 1 to 5 are normal in empty areas). The check writes
three composites: over dark, over light and over magenta. Look at them. Numbers cannot see a
white halo, a dark fringe or a painted-in checkerboard, your eyes can. A fake checkerboard
drawn inside an otherwise transparent frame passes the numbers; over magenta it is obvious,
because real transparency turns magenta and painted squares stay gray. `partial_pct` is the
soft edge and any glass or shadow; zero partial alpha on a hair or fur cutout means a hard,
jagged edge.

**layers.** `content_bbox` per layer tells you where the element sits. A foreground layer whose
box covers the whole canvas probably still contains background. A layer that is 100% empty
means the model did not find the element: rename it more specifically and rerun.

**composite.** A low difference shows the stack rebuilds the picture. It does not show the
split is clean, since a layer that wrongly contains background still composites correctly. Use
it together with `layers` and a look at each layer over magenta (`verify.py alpha layer_1.png`).
If `original_resized` is true, the layers came back at a different pixel size than the source;
that is normal (tiers are area-based) but tell the editor which size is the working size.

**diff.** Without a mask it reports how much changed and the bounding box of the change. With a
mask it reports the change outside the editable area. A hard-mask edit should score near zero.
A description-only edit will score higher, because the model redraws the frame; judge it by
whether the changed box sits on the target. `--heatmap` writes a picture of where change is.
`--threshold` (default 12) sets how big a per-pixel change counts; JPEG sources need it, since
recompression alone moves pixels by a few levels.

**svg.** `live_text` lists the strings a designer can retype. `embedded_rasters` above zero
means part of the file is a bitmap wrapped in SVG. `font_families` shows which fonts the file
expects; if they are not installed, the text renders in a fallback face.

**dims.** Tiers are pixel-area based, so compare against the table in `api.md`, not against
3840x2160.

## Things only a person can check

- Spelling and wording of every piece of text in the image, including small print.
- Whether a face, logo or product still looks like the original.
- Whether a named font was really used.
- Upscaled detail at 100%: text edges, skin, fine patterns.

Say which of these you looked at and which you did not.

## Provenance

- Google's API docs: "All generated images include a SynthID watermark" (invisible, in the
  pixels).
- Google's launch post: images generated or edited with Nano Banana 3 carry SynthID and C2PA
  Content Credentials, checkable in the Gemini app, Search, Chrome and the SynthID Detector.
- Confirmed in a live test on 2026-12-08: PNGs returned by the API contain a C2PA block (the
  API docs mention SynthID only). To check a file yourself: `c2patool out.png` (https://github.com/contentauth/c2pa-rs)
  or upload it at https://contentcredentials.org/verify.
- Recompositing, re-encoding or exporting from an editor usually drops C2PA metadata. SynthID
  is designed to survive common edits, but nothing here tests that.
- Do not help remove or hide either mark. If a platform asks whether content is AI-made, the
  honest answer for these outputs is yes.
