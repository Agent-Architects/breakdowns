#!/usr/bin/env python3
"""verify.py - free, local checks for Nano Banana 3 outputs. No network, no key.

  dims      print pixel size; optionally assert --expect WxH or --min-long N   (stdlib)
  svg       count <text>, <g>, paths and embedded rasters; list the live text  (stdlib)
  alpha     alpha min/max and coverage; composites over dark, light, magenta   (Pillow)
  layers    check a decomposed stack: same size, layer 0 opaque, real alpha    (Pillow)
  composite alpha-composite layers in z-order; optional diff vs the original   (Pillow)
  diff      changed pixels between two images; with --mask, changed OUTSIDE it (Pillow)

Exit code 0 = pass, 1 = check failed, 2 = usage or missing dependency.
Pillow: `python3 -m pip install pillow` (only the last four commands need it).
"""

import argparse
import json
import os
import struct
import sys
import xml.etree.ElementTree as ET

EMPTY_ALPHA = 16  # Google's docs: treat alpha < 16 as empty


def pil():
    try:
        from PIL import Image, ImageChops
        return Image, ImageChops
    except ImportError:
        print("verify: this check needs Pillow. Install it with: python3 -m pip install pillow",
              file=sys.stderr)
        sys.exit(2)


def report(result, ok):
    result["pass"] = bool(ok)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if ok else 1


def image_dims(path):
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


def cmd_dims(a):
    out, ok = [], True
    for p in a.files:
        d = image_dims(p)
        if d is None:
            Image, _ = pil()
            d = Image.open(p).size
        entry = {"file": p, "width": d[0], "height": d[1], "megapixels": round(d[0] * d[1] / 1e6, 2)}
        if a.expect:
            w, h = (int(x) for x in a.expect.lower().split("x"))
            entry["expected"] = a.expect
            ok = ok and (d[0], d[1]) == (w, h)
        if a.min_long:
            ok = ok and max(d) >= a.min_long
        out.append(entry)
    return report({"check": "dims", "files": out}, ok)


def cmd_svg(a):
    try:
        root = ET.parse(a.file).getroot()
    except ET.ParseError as e:
        return report({"check": "svg", "file": a.file, "error": f"not well-formed XML: {e}"}, False)
    local = lambda tag: tag.split("}")[-1] if isinstance(tag, str) else ""
    counts, texts, rasters, fonts = {}, [], 0, set()
    for el in root.iter():
        name = local(el.tag)
        counts[name] = counts.get(name, 0) + 1
        if name == "text":
            s = " ".join("".join(el.itertext()).split())
            if s:
                texts.append(s)
        if name == "image":
            href = el.get("href") or el.get("{http://www.w3.org/1999/xlink}href") or ""
            if href.startswith("data:image/") and "svg" not in href[:30]:
                rasters += 1
        fam = el.get("font-family")
        if fam:
            fonts.add(fam)
    shapes = sum(counts.get(k, 0) for k in ("path", "rect", "circle", "ellipse", "polygon",
                                             "polyline", "line"))
    result = {
        "check": "svg", "file": a.file, "is_svg_root": local(root.tag) == "svg",
        "viewBox": root.get("viewBox"), "width": root.get("width"), "height": root.get("height"),
        "text_elements": counts.get("text", 0), "live_text": texts,
        "groups": counts.get("g", 0), "vector_shapes": shapes,
        "embedded_rasters": rasters, "font_families": sorted(fonts),
        "bytes": os.path.getsize(a.file),
    }
    missing = [t for t in a.expect_text if not any(t.lower() in s.lower() for s in texts)]
    if missing:
        result["missing_text"] = missing
    notes = []
    if rasters:
        notes.append("contains embedded raster <image> data: those parts are not editable vector")
    if not texts:
        notes.append("no live <text>: the type was outlined or rasterized")
    result["notes"] = notes
    ok = result["is_svg_root"] and bool(texts) and counts.get("g", 0) >= a.min_groups and not missing
    if a.no_raster:
        ok = ok and rasters == 0
    return report(result, ok)


def alpha_stats(img):
    alpha = img.getchannel("A")
    lo, hi = alpha.getextrema()
    hist = alpha.histogram()
    total = img.size[0] * img.size[1]
    empty = sum(hist[:EMPTY_ALPHA])
    solid = hist[255]
    bbox = alpha.point(lambda v: 255 if v >= EMPTY_ALPHA else 0).getbbox()
    return {"alpha_min": lo, "alpha_max": hi,
            "empty_pct": round(100 * empty / total, 2),
            "opaque_pct": round(100 * solid / total, 2),
            "partial_pct": round(100 * (total - empty - solid) / total, 2),
            "content_bbox": bbox}


def cmd_alpha(a):
    Image, _ = pil()
    img = Image.open(a.file)
    result = {"check": "alpha", "file": a.file, "mode": img.mode, "size": list(img.size)}
    if "A" not in img.getbands():
        result["notes"] = ["no alpha channel at all"]
        return report(result, False)
    img = img.convert("RGBA")
    result.update(alpha_stats(img))
    ok = result["alpha_min"] < EMPTY_ALPHA and result["alpha_max"] > 250 and \
        a.min_empty <= result["empty_pct"] < 100
    if result["alpha_min"] == 255:
        result["notes"] = ["RGBA mode but every pixel is opaque: this is not a real cutout"]
    if not a.no_composites:
        out_dir = a.out_dir or os.path.dirname(os.path.abspath(a.file))
        os.makedirs(out_dir, exist_ok=True)
        stem = os.path.splitext(os.path.basename(a.file))[0]
        made = []
        for name, color in (("dark", (16, 16, 16, 255)), ("light", (240, 240, 240, 255)),
                            ("magenta", (255, 0, 255, 255))):
            bg = Image.new("RGBA", img.size, color)
            path = os.path.join(out_dir, f"{stem}_over_{name}.png")
            Image.alpha_composite(bg, img).convert("RGB").save(path)
            made.append(path)
        result["composites"] = made
        result["look_for"] = "halos or fringes on the edge, leftover background, a painted checkerboard"
    return report(result, ok)


def cmd_layers(a):
    Image, _ = pil()
    layers = [Image.open(p) for p in a.files]
    sizes = {im.size for im in layers}
    out, ok = [], len(sizes) == 1 and 3 <= len(layers) <= 6
    for i, (p, im) in enumerate(zip(a.files, layers)):
        entry = {"index": i, "file": p, "mode": im.mode, "size": list(im.size)}
        if "A" in im.getbands():
            entry.update(alpha_stats(im.convert("RGBA")))
        if i == 0:
            opaque = "A" not in im.getbands() or entry.get("alpha_min") == 255
            entry["role"] = "background (must be opaque)"
            ok = ok and opaque
        else:
            entry["role"] = "foreground (must have real alpha and some content)"
            real = "alpha_min" in entry and entry["alpha_min"] < EMPTY_ALPHA and \
                entry["empty_pct"] < 99.9
            ok = ok and real
        out.append(entry)
    return report({"check": "layers", "same_size": len(sizes) == 1, "count": len(layers),
                   "layers": out}, ok)


def mean_abs_diff(Image, ImageChops, x, y):
    diff = ImageChops.difference(x.convert("RGB"), y.convert("RGB")).convert("L")
    hist = diff.histogram()
    total = x.size[0] * x.size[1]
    return diff, sum(v * n for v, n in enumerate(hist)) / total


def cmd_composite(a):
    Image, ImageChops = pil()
    canvas = Image.open(a.files[0]).convert("RGBA")
    resized = []
    for p in a.files[1:]:
        layer = Image.open(p).convert("RGBA")
        if layer.size != canvas.size:
            resized.append(p)
            layer = layer.resize(canvas.size, Image.Resampling.LANCZOS)
        canvas = Image.alpha_composite(canvas, layer)
    canvas.save(a.out)
    result = {"check": "composite", "out": a.out, "size": list(canvas.size),
              "layers": a.files, "resized": resized}
    ok = True
    if a.compare:
        ref = Image.open(a.compare).convert("RGB")
        if ref.size != canvas.size:
            ref = ref.resize(canvas.size, Image.Resampling.LANCZOS)
            result["original_resized"] = True
        _, mad = mean_abs_diff(Image, ImageChops, canvas, ref)
        result["mean_abs_diff_vs_original"] = round(mad, 2)
        result["max_allowed"] = a.max_diff
        ok = mad <= a.max_diff
    return report(result, ok)


def cmd_diff(a):
    Image, ImageChops = pil()
    x, y = Image.open(a.before), Image.open(a.after)
    result = {"check": "diff", "before": list(x.size), "after": list(y.size)}
    if x.size != y.size:
        result["notes"] = ["sizes differ: the edit was not pixel-registered. Resizing 'after' to compare."]
        y = y.resize(x.size, Image.Resampling.LANCZOS)
    diff, mad = mean_abs_diff(Image, ImageChops, x, y)
    changed = diff.point(lambda v: 255 if v > a.threshold else 0)
    total = x.size[0] * x.size[1]
    result["changed_pct"] = round(100 * changed.histogram()[255] / total, 3)
    result["mean_abs_diff"] = round(mad, 2)
    result["changed_bbox"] = changed.getbbox()
    ok = True
    if a.mask:
        mask = Image.open(a.mask).convert("L")
        if mask.size != x.size:
            return report({**result, "error": "mask size differs from the image"}, False)
        outside = mask.point(lambda v: 255 if v <= 127 else 0)
        n_out = outside.histogram()[255]
        leak = ImageChops.multiply(changed, outside).histogram()[255]
        result["outside_mask_changed_pct"] = round(100 * leak / max(n_out, 1), 3)
        result["max_outside_pct"] = a.max_outside
        ok = result["outside_mask_changed_pct"] <= a.max_outside
    if a.heatmap:
        diff.point(lambda v: min(255, v * 4)).save(a.heatmap)
        result["heatmap"] = a.heatmap
    return report(result, ok)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("dims"); s.add_argument("files", nargs="+")
    s.add_argument("--expect", help="WxH, e.g. 1817x2272")
    s.add_argument("--min-long", type=int, help="minimum long side in px")
    s.set_defaults(fn=cmd_dims)

    s = sub.add_parser("svg"); s.add_argument("file")
    s.add_argument("--expect-text", action="append", default=[], help="string that must be live text")
    s.add_argument("--min-groups", type=int, default=1)
    s.add_argument("--no-raster", action="store_true", help="fail when a raster is embedded")
    s.set_defaults(fn=cmd_svg)

    s = sub.add_parser("alpha"); s.add_argument("file")
    s.add_argument("--out-dir"); s.add_argument("--no-composites", action="store_true")
    s.add_argument("--min-empty", type=float, default=1.0, help="min %% of empty pixels")
    s.set_defaults(fn=cmd_alpha)

    s = sub.add_parser("layers"); s.add_argument("files", nargs="+", help="layer_0 first")
    s.set_defaults(fn=cmd_layers)

    s = sub.add_parser("composite"); s.add_argument("files", nargs="+", help="bottom to top")
    s.add_argument("--out", required=True); s.add_argument("--compare", help="original image")
    s.add_argument("--max-diff", type=float, default=12.0, help="mean abs diff allowed, 0-255")
    s.set_defaults(fn=cmd_composite)

    s = sub.add_parser("diff"); s.add_argument("before"); s.add_argument("after")
    s.add_argument("--mask", help="white = area allowed to change")
    s.add_argument("--threshold", type=int, default=12, help="per-pixel change that counts")
    s.add_argument("--max-outside", type=float, default=1.0, help="%% changed outside mask allowed")
    s.add_argument("--heatmap", help="write a 4x-amplified diff image here")
    s.set_defaults(fn=cmd_diff)

    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
