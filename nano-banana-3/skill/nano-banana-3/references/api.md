# Nano Banana 3 API reference

Source: Google's Gemini API docs, read 2026-12-08 (links in `sources.md`). Fields not listed here
do not exist as far as those docs show. Do not guess new ones.

## Contents
- Model
- Auth
- Endpoint and headers
- Request body
- Response body
- Python SDK form
- curl form
- Sizes and aspect ratios
- Limits
- Errors
- Cost and quotas

## Model

| | |
| :--- | :--- |
| Model id | `gemini-nano-banana-3` (stable) |
| Input | text, image, video |
| Output | image and text |
| Token limits | 131,072 in, 65,536 out |
| Supported | Google Search grounding (web and image), thinking, Batch API |
| Not supported | function calling, structured outputs, code execution, context caching, Live API |
| Free tier | Not available. Paid tier only |

The alpha, layer, mask, SVG and upscale features are documented for the `v1beta` API version.

## Auth

Create a key in Google AI Studio (https://aistudio.google.com/apikey) on a project with billing.
Put it in an environment variable and read it from there:

```bash
export GEMINI_API_KEY=...     # typed by the user in their shell or a secrets manager
```

The SDK reads `GEMINI_API_KEY` or `GOOGLE_API_KEY` on its own; if both are set, `GOOGLE_API_KEY`
wins. To use another variable name, pass it explicitly: `genai.Client(api_key=os.environ["MY_KEY"])`,
or `nb3.py --key-env MY_KEY`. Never paste the key into code, a prompt, a log or a chat.

## Endpoint and headers

```
POST https://generativelanguage.googleapis.com/v1beta/interactions
x-goog-api-key: $GEMINI_API_KEY
Content-Type: application/json
Api-Revision: 2026-05-20
```

## Request body

```json
{
  "model": "gemini-nano-banana-3",
  "input": "a prompt string, or a list of blocks",
  "response_format": {
    "type": "image",
    "mime_type": "image/png",
    "aspect_ratio": "4:5",
    "image_size": "2K",
    "background": "auto"
  },
  "generation_config": {
    "thinking_level": "medium",
    "image_config": {"task": "upscale"}
  },
  "response_modalities": ["text", "image"],
  "previous_interaction_id": "id of the earlier turn",
  "tools": [{"type": "google_search"}]
}
```

Only `model` and `input` are needed for a plain generation. Add the rest as the feature needs.

**`input` blocks**

```json
{"type": "text", "text": "..."}
{"type": "image", "mime_type": "image/png", "data": "<base64>"}
{"type": "image", "mime_type": "image/png", "data": "<base64>",
 "annotations": [{"type": "image_metadata", "reference_type": "base_image"}]}
```

`reference_type` is `"base_image"` or `"mask"` and is only used for hard mask editing.

**`response_format`** (with `"type": "image"`)

| Field | Values | Notes |
| :--- | :--- | :--- |
| `mime_type` | `image/png`, `image/jpeg` | If unset and the input is opaque and no transparency is asked, the model returns JPEG. Set PNG for lossless |
| `aspect_ratio` | 1:1, 1:4, 1:8, 2:3, 3:2, 3:4, 4:1, 4:3, 4:5, 5:4, 8:1, 9:16, 16:9, 21:9 | Default: matches the input image, else 1:1 |
| `image_size` | `1K`, `2K`, `4K`, `8K` | Default `1K` (default `2K` for the upscale task). Upper-case K |
| `background` | `auto`, `transparent`, `opaque` | `transparent` + `image/jpeg` returns 400 |

Pass a list (`[{"type": "text"}, {"type": "image"}]`) to get text and image back together.

**`generation_config`**

| Field | Values | Notes |
| :--- | :--- | :--- |
| `thinking_level` | `minimal`, `medium` (default), `high` | `high` for dense layouts and tight registration; slower |
| `image_config.task` | `upscale`, `svg_layering` | Omit for normal generation, editing, cutouts and layer splits |

Do not send `max_output_tokens` (can cause incomplete or failed requests). `temperature` and
`top_p` are deprecated for image sampling.

**`response_modalities`**: `["text", "image"]` is shown in the docs for hard mask editing and
SVG layering. Use it there.

**`previous_interaction_id`**: chains a turn to an earlier one, so you can say "now make it
Spanish" without re-uploading. Interactions are stored by default; `store: false` turns chaining
off. Not supported with `svg_layering`.

## Response body

The images are in `steps[]`. Take every `model_output` step, then every `image` block, in order:

```bash
jq -r '.steps[] | select(.type=="model_output") | .content[] | select(.type=="image") | .data' resp.json
```

Each image block has `mime_type` (`image/png`, `image/jpeg`, `image/svg+xml`) and base64 `data`.
The response `id` is the value for the next `previous_interaction_id`. In the SDK,
`interaction.output_image.data` is a shortcut to the last image; when a call returns several
images (layers, multi-object cutouts, SVG + preview, multi-image upscale) iterate `steps`.

The docs do not promise the order of the SVG and its PNG preview, so pick blocks by
`mime_type`, not by position. `nb3.py` saves every image block in order with the right file
extension and logs the id.

## Python SDK form

```python
import base64, os
from google import genai   # pip install google-genai

client = genai.Client(http_options={"api_version": "v1beta", "timeout": 300_000})

with open("poster.png", "rb") as f:
    b64 = base64.b64encode(f.read()).decode()

interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input=[
        {"type": "image", "mime_type": "image/png", "data": b64},
        {"type": "text", "text": "Using the provided image, change only the headline to 'OPEN LATE'. "
                                 "Keep everything else in the image exactly the same, preserving the "
                                 "original style, lighting, and composition."},
    ],
    response_format={"type": "image", "mime_type": "image/png", "aspect_ratio": "4:5", "image_size": "2K"},
)

i = 0
for step in interaction.steps or []:
    if step.type != "model_output":
        continue
    for block in step.content or []:
        if block.type == "image" and block.data:
            ext = "svg" if "svg" in (block.mime_type or "") else ("jpg" if "jpeg" in (block.mime_type or "") else "png")
            with open(f"out_{i}.{ext}", "wb") as f:
                f.write(base64.b64decode(block.data))
            i += 1
print(interaction.id)   # keep for the next turn
```

UNVERIFIED: the minimum `google-genai` version that has `client.interactions` with these fields.
If the SDK raises on an unknown field, upgrade it or use the REST form (`nb3.py`).

## curl form

```bash
base64 < poster.png | tr -d '\n' > poster.b64

jq -n --rawfile img poster.b64 '{
  model: "gemini-nano-banana-3",
  input: [
    {type: "image", mime_type: "image/png", data: $img},
    {type: "text", text: "Using the provided image, change only the headline to OPEN LATE. Keep everything else in the image exactly the same, preserving the original style, lighting, and composition."}
  ],
  response_format: {type: "image", mime_type: "image/png", aspect_ratio: "4:5", image_size: "2K"}
}' > req.json

curl -sS --max-time 300 -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" \
  -H "Api-Revision: 2026-05-20" -d @req.json -o resp.json

jq -r '[.steps[] | select(.type=="model_output") | .content[] | select(.type=="image")][0].data' \
  resp.json | base64 -d > out.png
```

Build the body with `jq --rawfile` and send it with `-d @file`: a base64 image does not fit on a
command line.

## Sizes and aspect ratios

Tiers are defined by pixel area, not by standard video sizes. Pixel sizes confirmed in the docs:

| Aspect | 1K | 2K | 4K | 8K |
| :--- | :--- | :--- | :--- | :--- |
| 1:1 | 1024x1024 | 2048x2048 | 4096x4096 | 8192x8192 |
| 4:5 | 895x1120 | 1817x2272 | 3634x4544 | 7268x9088 |
| 9:16 | 756x1344 | 1530x2720 | 3060x5440 | 6120x10880 |
| 16:9 | | | | 10880x6120 |

So a 9:16 "2K" image is 1530x2720, larger than a 1080x1920 frame, and a 16:9 "4K" image is not
exactly 3840x2160. Measure the real output (`verify.py dims`) and let the editor scale to the
timeline. Other ratios: see the size tables on the image generation doc page.

UNVERIFIED: whether asking for `image_size` 4K or 8K in a generation call renders natively or
upscales inside the service. The launch post says "native 1K and 2K outputs, with options to
upscale up to 4K and 8K"; the model page lists 1K, 2K, 4K and 8K output resolutions.

## Limits

- Reference images: up to 14 per request (up to 10 objects at high fidelity, up to 4 characters).
- Layer decomposition: 3 to 6 layers per request.
- Hard mask: base between 512x512 and the 2K budget, aspect at most 8:1; mask PNG, same pixel
  size as the base after EXIF orientation, at least one white pixel.
- Upscale: 1 to 14 images, each side 16 to 16,384 px, at most 8192x8192 total pixels, aspect
  between 1:8 and 8:1. 8K needs a 2K-tier input (long side 4,096 px or more, or more than about
  2.1 megapixels).
- SVG layering: single turn, no tools.
- Text in images works best in: EN, ar-EG, de-DE, es-MX, fr-FR, hi-IN, id-ID, it-IT, ja-JP,
  ko-KR, pt-BR, ru-RU, ua-UA, vi-VN, zh-CN.
- The model does not always return the exact number of images asked for. Count what came back.
- Search grounding does not use real-world images of people from web search.
- Timeouts: layer splits, SVG, 4K and 8K can take several minutes. Use 300 seconds or more.

## Errors

| You see | Likely cause | Fix |
| :--- | :--- | :--- |
| 400 INVALID_ARGUMENT | `background: transparent` with `image/jpeg` | use `image/png` |
| 400 INVALID_ARGUMENT | upscale with a text prompt or an `aspect_ratio` | image-only input, no aspect |
| 400 INVALID_ARGUMENT | upscale 1K straight to 8K | go to 2K first, then 8K |
| 400 INVALID_ARGUMENT | JPEG mask, mask size differs, or all-black mask | PNG mask, exact size, some white |
| 400 on `svg_layering` | `previous_interaction_id` or tools set | single turn, no tools |
| 403 or "free tier not available" style error | key's project has no billing | enable billing on the project |
| 429 | rate limit | back off and retry later; limits are per project and tier |
| Client timeout | large output or `high` thinking | raise the timeout to 300 s or more |
| 200 but no image block | the model answered in text (refusal or a question) | read the text block, adjust the prompt |

The exact error strings for billing and rate limits were not observed (no live call was made).

## Cost and quotas

Every call is billed; this model has no free tier. Prices change, so read the current numbers
before quoting any:

- Pricing: https://ai.google.dev/gemini-api/docs/models/gemini-nano-banana-3#pricing and
  https://ai.google.dev/gemini-api/docs/pricing
- Rate limits: https://ai.google.dev/gemini-api/docs/rate-limits (the live numbers for a project
  are in Google AI Studio)

What the model page showed on 2026-12-08, as a snapshot only: image output is billed in tokens,
with a fixed token count per size tier (1K 1,120 tokens, 2K 1,680, 4K 3,780, 8K 11,340), which
the page prices at about 0.03 USD for a 1K image, 0.05 for 2K, 0.11 for 4K and 0.34 for 8K. The
Batch API is listed at half price. A layer split returns several images, so it bills several
images. Thinking tokens are billed too, at the text output rate; measured per-call costs from a
live test are in `sources.md`. An upscale bills by the size actually produced.

Cheap habits: draft at 1K or 2K with `minimal` or `medium` thinking, move to `high`, 4K or 8K
only for the final, and use `--dry-run` to check a request before paying for it.
