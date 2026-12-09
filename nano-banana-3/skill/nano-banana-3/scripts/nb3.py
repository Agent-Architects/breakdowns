#!/usr/bin/env python3
"""nb3.py - Nano Banana 3 (gemini-nano-banana-3) through the Gemini Interactions REST API.

Standard library only. Every subcommand builds one request, sends it, saves every
image block the model returns (in order) and appends one line to a jsonl log.

  generate   text -> image (optional reference images, optional transparent background)
  edit       image(s) + instruction -> image (optionally chained with --prev)
  cutout     isolate one object onto a transparent PNG (optional marked-up copy)
  decompose  image -> 3 to 6 registered full-canvas layers (layer_0 = background)
  mask-edit  base image + binary PNG mask + instruction -> edit inside the mask only
  svg        text -> layered SVG with live <text> plus a PNG preview
  upscale    image(s) -> 2K / 4K / 8K, no prompt

Use --dry-run to print the request (base64 shortened) without a key and without
any network call. The key is read only from an environment variable (GEMINI_API_KEY
by default, change with --key-env) and is never printed or logged.

Request shapes follow https://ai.google.dev/gemini-api/docs/image-generation
(read 2026-12-08). See ../references/api.md.
"""

import argparse
import base64
import hashlib
import json
import math
import os
import struct
import sys
import time
import urllib.error
import urllib.request

MODEL = "gemini-nano-banana-3"
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
API_REVISION = "2026-05-20"
ASPECTS = ["1:1", "1:4", "1:8", "2:3", "3:2", "3:4", "4:1", "4:3", "4:5", "5:4",
           "8:1", "9:16", "16:9", "21:9"]
SIZES = ["1K", "2K", "4K", "8K"]
MIME_BY_EXT = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
               ".webp": "image/webp"}
EXT_BY_MIME = {"image/png": ".png", "image/jpeg": ".jpg", "image/svg+xml": ".svg",
               "image/webp": ".webp"}


def die(msg):
    print(f"nb3: {msg}", file=sys.stderr)
    sys.exit(2)


# ---------- local image helpers (no Pillow needed) ----------

def image_dims(path):
    """Return (width, height) for PNG or JPEG, or None when unknown."""
    with open(path, "rb") as f:
        head = f.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:2] == b"\xff\xd8":
            f.seek(2)
            while True:
                marker = f.read(2)
                if len(marker) < 2 or marker[0] != 0xFF:
                    return None
                while marker[1] == 0xFF:
                    marker = bytes([0xFF]) + f.read(1)
                code = marker[1]
                if code in (0xD8, 0x01) or 0xD0 <= code <= 0xD7:
                    continue
                seg = f.read(2)
                if len(seg) < 2:
                    return None
                length = struct.unpack(">H", seg)[0]
                if 0xC0 <= code <= 0xCF and code not in (0xC4, 0xC8, 0xCC):
                    data = f.read(5)
                    h, w = struct.unpack(">HH", data[1:5])
                    return (w, h)
                f.seek(length - 2, 1)
    return None


def nearest_aspect(w, h):
    target = math.log(w / h)
    def dist(a):
        x, y = a.split(":")
        return abs(math.log(int(x) / int(y)) - target)
    return min(ASPECTS, key=dist)


def image_block(path, reference_type=None):
    ext = os.path.splitext(path)[1].lower()
    mime = MIME_BY_EXT.get(ext)
    if not mime:
        die(f"unsupported image extension for {path} (use png, jpg or webp)")
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    block = {"type": "image", "mime_type": mime, "data": data}
    if reference_type:
        block["annotations"] = [{"type": "image_metadata", "reference_type": reference_type}]
    return block


def text_block(text):
    return {"type": "text", "text": text}


# ---------- request builders ----------

def response_format(args, mime=None, background=None, aspect=None, size=None, allow_aspect=True):
    fmt = {"type": "image"}
    mime = getattr(args, "mime", None) or mime
    background = getattr(args, "background", None) or background
    aspect = getattr(args, "aspect", None) or aspect
    size = getattr(args, "size", None) or size
    if mime:
        fmt["mime_type"] = mime
    if background:
        fmt["background"] = background
    if aspect and allow_aspect:
        fmt["aspect_ratio"] = aspect
    if size:
        fmt["image_size"] = size
    if fmt.get("background") == "transparent" and fmt.get("mime_type") == "image/jpeg":
        die("background=transparent needs image/png (the API returns 400 for image/jpeg)")
    return fmt


def base_request(args, inputs, fmt, thinking=None, task=None, modalities=False):
    req = {"model": args.model, "input": inputs, "response_format": fmt}
    gen = {}
    level = getattr(args, "thinking", None) or thinking
    if level:
        gen["thinking_level"] = level
    if task:
        gen["image_config"] = {"task": task}
    if gen:
        req["generation_config"] = gen
    if modalities:
        req["response_modalities"] = ["text", "image"]
    if getattr(args, "prev", None):
        req["previous_interaction_id"] = args.prev
    if getattr(args, "search", False):
        req["tools"] = [{"type": "google_search"}]
    return req


def source_aspect(path):
    dims = image_dims(path)
    return nearest_aspect(*dims) if dims else None


def build_generate(args):
    inputs = [image_block(p) for p in args.ref] + [text_block(args.prompt)]
    if len(args.ref) > 14:
        die("at most 14 reference images")
    if not args.ref:
        inputs = args.prompt
    return base_request(args, inputs, response_format(args, mime="image/png"))


def build_edit(args):
    if not args.image and not args.prev:
        die("edit needs --image or --prev")
    inputs = [image_block(p) for p in args.image] + [text_block(args.prompt)]
    if not args.image:
        inputs = args.prompt
    aspect = source_aspect(args.image[0]) if args.image else None
    return base_request(args, inputs, response_format(args, mime="image/png", aspect=aspect))


CUTOUT_PROMPT = (
    "Segment and extract only {obj} onto a transparent background. "
    "Keep the object at its original canvas position, scale, lighting, and edge detail. "
    "Remove all other objects, shadows, and background."
)
CUTOUT_MARKED_PROMPT = (
    "Image 1 is the clean original. Image 2 has a red mark around one specific object: {obj}. "
    "Extract ONLY the object indicated by the red mark from Image 1 onto a transparent "
    "background, keeping its original canvas position, scale, and edge detail. "
    "Do not include the red mark or any neighboring objects."
)


def build_cutout(args):
    inputs = [image_block(args.image)]
    if args.marked:
        inputs.append(image_block(args.marked))
        prompt = CUTOUT_MARKED_PROMPT.format(obj=args.object)
    else:
        prompt = CUTOUT_PROMPT.format(obj=args.object)
    if args.centered:
        prompt = prompt.replace(
            "Keep the object at its original canvas position, scale, lighting, and edge detail.",
            "Center the object as a standalone cutout, keeping its lighting and edge detail.")
    inputs.append(text_block(prompt))
    fmt = response_format(args, mime="image/png", background="transparent",
                          aspect=None if args.centered else source_aspect(args.image))
    return base_request(args, inputs, fmt)


def decompose_prompt(layers, background):
    n = len(layers) + 1
    parts = [f"(1) {background}"]
    for i, desc in enumerate(layers, start=2):
        parts.append(f"({i}) {desc} isolated at its exact original position and size "
                     "on a transparent background")
    body = ", ".join(parts[:-1]) + ", and " + parts[-1] if len(parts) > 1 else parts[0]
    return (f"Decompose this image into {n} separate full-canvas registered layers, keeping "
            "every element at its EXACT original pixel coordinates and scale (do not "
            f"re-center, enlarge, or crop any layer): {body}.")


def build_decompose(args):
    n = len(args.layer) + 1
    if not 3 <= n <= 6:
        die(f"decompose returns 3 to 6 layers; got {n} (background + {len(args.layer)} --layer)")
    if getattr(args, "background", None) == "transparent":
        die("do not set background=transparent for decompose: it makes layer 0 transparent too")
    prompt = decompose_prompt(args.layer, args.background_desc)
    inputs = [image_block(args.image), text_block(prompt)]
    fmt = response_format(args, mime="image/png", aspect=source_aspect(args.image), size="2K")
    return base_request(args, inputs, fmt, thinking="high")


def build_mask_edit(args):
    if not args.mask.lower().endswith(".png"):
        die("the mask must be a PNG (a JPEG mask returns 400)")
    bd, md = image_dims(args.base), image_dims(args.mask)
    if bd and md and bd != md:
        die(f"mask {md[0]}x{md[1]} must match base {bd[0]}x{bd[1]} exactly")
    if bd and (min(bd) < 512 or max(bd) / min(bd) > 8):
        die("base image must be at least 512x512 with an aspect of at most 8:1")
    inputs = [image_block(args.base, "base_image"), image_block(args.mask, "mask"),
              text_block(args.prompt)]
    fmt = response_format(args, mime="image/png", size="2K")
    return base_request(args, inputs, fmt, thinking="medium", modalities=True)


def build_svg(args):
    if getattr(args, "prev", None):
        die("svg_layering is single-turn: --prev is not supported")
    fmt = response_format(args, size="2K")
    return base_request(args, args.prompt, fmt, thinking="medium", task="svg_layering",
                        modalities=True)


def build_upscale(args):
    if not args.image and not args.prev:
        die("upscale needs image files or --prev")
    if len(args.image) > 14:
        die("at most 14 images per upscale call")
    if args.aspect:
        die("upscale keeps each input's aspect ratio: --aspect returns 400")
    size = args.size or "2K"
    if size == "1K":
        die("upscale targets are 2K, 4K or 8K")
    for p in args.image:
        d = image_dims(p)
        if d and size == "8K" and max(d) < 4096 and d[0] * d[1] <= 2048 * 1024:
            die(f"{p} is {d[0]}x{d[1]}: 8K needs a 2K-tier input. Upscale to 2K first, "
                "then upscale that result to 8K.")
    args.size = size
    fmt = response_format(args, mime="image/png", allow_aspect=False)
    inputs = [image_block(p) for p in args.image]
    req = base_request(args, inputs, fmt, task="upscale")
    req.get("generation_config", {}).pop("thinking_level", None)
    if not inputs:
        del req["input"]
    return req


# ---------- send, save, log ----------

def redact(req):
    """Copy of the request with base64 payloads shortened, for printing and logging."""
    def walk(node):
        if isinstance(node, dict):
            out = {}
            for k, v in node.items():
                if k == "data" and isinstance(v, str) and len(v) > 120:
                    raw = base64.b64decode(v)
                    out[k] = f"<base64 {len(raw)} bytes sha256:{hashlib.sha256(raw).hexdigest()[:12]}>"
                elif isinstance(v, str) and len(v) > 2000:
                    # thought-step signatures run to megabytes; keep the log small
                    out[k] = f"<{len(v)} chars omitted sha256:{hashlib.sha256(v.encode()).hexdigest()[:12]}>"
                else:
                    out[k] = walk(v)
            return out
        if isinstance(node, list):
            return [walk(x) for x in node]
        return node
    return walk(req)


def send(req, key, timeout):
    body = json.dumps(req).encode("utf-8")
    http_req = urllib.request.Request(ENDPOINT, data=body, method="POST", headers={
        "x-goog-api-key": key,
        "Content-Type": "application/json",
        "Api-Revision": API_REVISION,
    })
    try:
        with urllib.request.urlopen(http_req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:2000]
        die(f"HTTP {e.code} from the API:\n{detail}")
    except urllib.error.URLError as e:
        die(f"network error: {e.reason}")
    except TimeoutError:
        die(f"timed out after {timeout}s (raise --timeout; 4K, 8K and layer splits are slow)")


def save_outputs(resp, out_dir, stem, layered):
    os.makedirs(out_dir, exist_ok=True)
    saved, texts, i = [], [], 0
    for step in resp.get("steps") or []:
        if step.get("type") != "model_output":
            continue
        for block in step.get("content") or []:
            if block.get("type") == "text" and block.get("text"):
                texts.append(block["text"])
            if block.get("type") != "image" or not block.get("data"):
                continue
            mime = block.get("mime_type") or "image/png"
            raw = base64.b64decode(block["data"])
            ext = EXT_BY_MIME.get(mime, ".bin")
            name = f"layer_{i}{ext}" if layered else f"{stem}_{i}{ext}"
            path = os.path.join(out_dir, name)
            with open(path, "wb") as f:
                f.write(raw)
            saved.append({"path": path, "mime_type": mime, "bytes": len(raw),
                          "sha256": hashlib.sha256(raw).hexdigest(),
                          "dims": image_dims(path) if ext in (".png", ".jpg") else None})
            i += 1
    return saved, texts


BUILDERS = {}


def main(argv=None):
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--out", default="nb3-out", help="output folder (default nb3-out)")
    common.add_argument("--name", help="file name stem (default: the subcommand)")
    common.add_argument("--model", default=MODEL)
    common.add_argument("--size", choices=SIZES, help="image_size (API default is 1K)")
    common.add_argument("--aspect", choices=ASPECTS, help="aspect_ratio")
    common.add_argument("--mime", choices=["image/png", "image/jpeg"])
    common.add_argument("--thinking", choices=["minimal", "medium", "high"])
    common.add_argument("--prev", help="previous_interaction_id to chain from")
    common.add_argument("--timeout", type=int, default=300, help="seconds (default 300)")
    common.add_argument("--key-env", default="GEMINI_API_KEY",
                        help="name of the env var that holds the key")
    common.add_argument("--log", help="jsonl log path (default <out>/nb3-log.jsonl)")
    common.add_argument("--dry-run", action="store_true",
                        help="print the request and exit: no key, no network, no cost")

    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("generate", parents=[common], help="text -> image")
    s.add_argument("prompt")
    s.add_argument("--ref", action="append", default=[], help="reference image (repeatable, max 14)")
    s.add_argument("--background", choices=["auto", "transparent", "opaque"])
    s.add_argument("--search", action="store_true", help="ground with Google Search")
    BUILDERS["generate"] = build_generate

    s = sub.add_parser("edit", parents=[common], help="image + instruction -> image")
    s.add_argument("prompt")
    s.add_argument("--image", action="append", default=[], help="input image (repeatable)")
    s.add_argument("--background", choices=["auto", "transparent", "opaque"])
    BUILDERS["edit"] = build_edit

    s = sub.add_parser("cutout", parents=[common], help="one object -> transparent PNG")
    s.add_argument("image")
    s.add_argument("--object", required=True, help="e.g. 'the red espresso machine'")
    s.add_argument("--marked", help="copy of the image with a bold red box/circle on the target")
    s.add_argument("--centered", action="store_true", help="standalone centered cutout")
    BUILDERS["cutout"] = build_cutout

    s = sub.add_parser("decompose", parents=[common], help="image -> registered layers")
    s.add_argument("image")
    s.add_argument("--layer", action="append", default=[], required=True,
                   help="one foreground layer, bottom to top (repeat 2 to 5 times)")
    s.add_argument("--background-desc", default="the clean, fully inpainted background with "
                   "all foreground subjects and text removed")
    BUILDERS["decompose"] = build_decompose

    s = sub.add_parser("mask-edit", parents=[common], help="edit only inside a binary mask")
    s.add_argument("base")
    s.add_argument("mask", help="PNG, same pixel size as base, white = editable")
    s.add_argument("prompt")
    BUILDERS["mask-edit"] = build_mask_edit

    s = sub.add_parser("svg", parents=[common], help="text -> layered SVG + PNG preview")
    s.add_argument("prompt")
    BUILDERS["svg"] = build_svg

    s = sub.add_parser("upscale", parents=[common], help="image(s) -> 2K / 4K / 8K")
    s.add_argument("image", nargs="*")
    BUILDERS["upscale"] = build_upscale

    args = p.parse_args(argv)
    req = BUILDERS[args.cmd](args)

    if args.dry_run:
        print(json.dumps(redact(req), indent=2, ensure_ascii=False))
        print(f"nb3: dry run, nothing sent. A real run POSTs this body to {ENDPOINT} with "
              f"headers x-goog-api-key (from ${args.key_env}), Content-Type: application/json, "
              f"Api-Revision: {API_REVISION}; timeout {args.timeout}s.", file=sys.stderr)
        return 0

    key = os.environ.get(args.key_env)
    if not key:
        die(f"env var {args.key_env} is not set. Export your Gemini API key there "
            "(paid tier: this model has no free tier), or use --dry-run.")

    started = time.time()
    resp = send(req, key, args.timeout)
    elapsed = round(time.time() - started, 2)
    saved, texts = save_outputs(resp, args.out, args.name or args.cmd, args.cmd == "decompose")

    log_path = args.log or os.path.join(args.out, "nb3-log.jsonl")
    entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "cmd": args.cmd,
             "model": args.model, "elapsed_s": elapsed, "interaction_id": resp.get("id"),
             "request": redact(req), "outputs": saved, "usage": resp.get("usage"),
             "text": texts, "response": redact(resp)}
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print(json.dumps({"interaction_id": resp.get("id"), "elapsed_s": elapsed,
                      "outputs": saved, "log": log_path}, indent=2))
    if not saved:
        print("nb3: the response had no image block. Model text: "
              + (" ".join(texts)[:500] or "(none)"), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
