# Sources and confidence

All sources are Google's own pages, read on 2026-12-08. The model and its docs are new, so
re-read the first two links when something does not behave as written here.

## Sources

| # | Page | Used for |
| :--- | :--- | :--- |
| 1 | https://ai.google.dev/gemini-api/docs/image-generation | Requests, parameters, every feature section, prompting guide, best practices, limitations |
| 2 | https://ai.google.dev/gemini-api/docs/models/gemini-nano-banana-3 | Model id, capabilities, token limits, pricing |
| 3 | https://ai.google.dev/gemini-api/docs/interactions | The Interactions API shape |
| 4 | https://ai.google.dev/gemini-api/docs/api-key | Key setup and env variable names |
| 5 | https://ai.google.dev/gemini-api/docs/pricing | Pricing |
| 6 | https://ai.google.dev/gemini-api/docs/rate-limits | Rate limits |
| 7 | https://ai.google.dev/gemini-api/docs/models and /libraries | Model list, SDK install |
| 8 | https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/ | Launch post: app features, font and hex claim, SynthID and C2PA |
| 9 | https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/ | Flow: editor, Style Packs, Flow Tools, batch editing |

Tip: adding `.md.txt` to an ai.google.dev docs URL returns the page as plain text.

Not used: https://deepmind.google/models/nano-banana/nano-banana-3/ (could not be read cleanly).
There is no separate "prompting guide" page for this model; the guide is the "Prompting guide
and strategies" and "Best Practices" sections of source 1.

## Confirmed in the API docs

| Item | Where |
| :--- | :--- |
| Model id `gemini-nano-banana-3`, paid tier only, Batch supported | 2 |
| Interactions endpoint, headers, `input` blocks, `steps[]` output | 1, 3 |
| `response_format`: `mime_type`, `aspect_ratio`, `image_size` 1K to 8K, `background` | 1 |
| `generation_config.thinking_level` minimal / medium / high | 1, 2 |
| Native alpha: `background: "transparent"`, RGBA in keeps alpha, prompting tips | 1 |
| Layer decomposition: 3 to 6 registered raster layers, prompt pattern, tips | 1 |
| Object segmentation: one object, several objects, visual markup | 1 |
| Hard mask editing: `annotations` with `reference_type` `base_image` / `mask`, mask rules | 1 |
| Direct upsampling: `image_config.task: "upscale"`, rules, billing | 1 |
| Layered SVG: `image_config.task: "svg_layering"`, `<text>` and `<g>`, PNG preview | 1, 2 |
| Multi-turn with `previous_interaction_id`, localization example | 1 |
| Up to 14 reference images | 1 |
| Google Search grounding | 1, 2 |
| SynthID on all generated images | 1 |

Also in the docs and not covered by this skill: promptable dense visual perception
(segmentation maps, depth, surface normals), video-to-image, interleaved text and images.

## App-only (not in the API)

| Item | Where it lives | Source |
| :--- | :--- | :--- |
| Tap or doodle on an object to select it | Gemini app, Flow image editor | 8, 9 |
| Interactive image editor with object selection and color and text controls | Flow | 9 |
| Style Packs | Flow | 9 |
| Batch editing, up to 5 images | Flow | 9 |
| Flow Tools (layer decomposition, vector SVG extraction, text manipulation as one-click tools) | Flow | 9 |

API equivalents for selection: a text description, a marked-up copy, or a hard mask.

## UNVERIFIED

| Item | Why |
| :--- | :--- |
| Named font and exact hex color control | Launch-post claim (8). No API parameter; the docs only say to describe the font style. Prompt-level, accuracy not tested |
| SVG layering from an existing image | The docs show text to SVG only. Flow advertises "SVG extraction" as an app tool |
| "Scene-aware effects" in SVG output | Launch-post wording only (8) |
| Whether `image_size` 4K / 8K in a generation call is native or an internal upscale | Launch post says native 1K and 2K with upscale to 4K and 8K; the model page lists all four as output resolutions |
| Whether upscaling keeps an alpha channel | Not stated in the docs |
| Upscale with `previous_interaction_id` and no `input` field | The docs describe it but show no request |
| The `generateContent` request form | The model page names the fields (`imageConfig.background`, `imageConfig.task: "UPSCALE"` / `"SVG_LAYERING"`, `Part.image_metadata.reference_type`) but shows no full request, so this skill uses the Interactions API |
| Minimum `google-genai` SDK version | Not stated |
| Exact error text for billing and rate-limit failures | No live call was made |
| Pixel sizes for aspect ratios other than 1:1, 4:5, 9:16 (and 16:9 at 8K) | Not captured from the size tables |
| Anything not listed under "Confirmed by live calls" below | Checked against the docs and with `--dry-run` only |

When you confirm or disprove one of these with a real call, tell the user and update this file.

## Confirmed by live calls (2026-12-08, 10 paid calls, one project)

A later test run with a real key confirmed the request shapes for generate (1K and 2K), layer
decomposition (5 layers), cutout, hard mask edit, description edit, `svg_layering` and `upscale`
(2K to 8K). All returned 200 on the first try with the requests `nb3.py` builds. What it showed:

| Finding | Detail |
| :--- | :--- |
| C2PA on API output | Confirmed: returned PNGs contain a C2PA block (`caBX` chunk), including the 8K upscale. No longer UNVERIFIED. SynthID is not visible in the response |
| Thinking is billed | Each call reported 600 to 5,200 thought tokens, billed at the text rate on top of the image tokens. Add roughly 0.005 to 0.04 USD per call |
| Measured cost per call | 1K image about 0.05 USD, 2K image, edit, cutout or mask edit about 0.06, 5-layer split at 2K about 0.29, layered SVG about 0.05, 8K upscale 0.34 |
| Measured time | 14 to 25 s per 1K or 2K image, 97 s for a 5-layer split at `high` thinking, 31 s for SVG, 69 s for 2K to 8K |
| Pixel sizes | 4:5 gave 895x1120 (1K), 1817x2272 (2K), 7268x9088 (8K); 9:16 at 2K gave 1530x2720, as documented |
| SVG preview | The PNG preview came back 1200x1500 for a 4:5 request at 2K and was not billed as image tokens. It is below 2K tier, so it cannot go straight to 8K |
| SVG content | Live `<text>`, 7 groups, 32 shapes, no embedded raster; fonts are named with fallbacks and not embedded |
| Hex color | Asked for exactly #1A73E8 on a glass bottle (mask edit): the body measured about #2376BA. Right hue, not exact, as expected on a lit surface. Still treat exact hex as UNVERIFIED |
| Response size | `thought` steps carry a `signature` string of several megabytes. Do not log raw responses; `nb3.py` shortens them |
| Upscale usage | No thought tokens, 11,340 image tokens for 8K, as documented |

Still UNVERIFIED after this run: named fonts, image to SVG, alpha through upscaling, upscale
with `previous_interaction_id` and no input, native vs upscaled 4K and 8K generation.
