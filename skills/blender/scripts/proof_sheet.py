#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.1,<13"]
# ///
"""Compare target frames with one or two Blender renders on a PNG review sheet."""

import argparse
import json
import math
import random
from contextlib import contextmanager
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

WIDTH, HEIGHT, PAD, HEADER = 640, 360, 16, 42


def region(value):
    try:
        x, y, w, h = map(float, value.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("expected four numbers x,y,w,h") from None
    if not (0 <= x < 1 and 0 <= y < 1 and w > 0 and h > 0 and x + w <= 1 and y + h <= 1):
        raise argparse.ArgumentTypeError("crop must have positive area within the unit square")
    return x, y, x + w, y + h


def panel(sheet, image, col, top):
    left = PAD + col * (WIDTH + PAD)
    sheet.paste("#090a0b", (left, top, left + WIDTH, top + HEIGHT))
    scale = min(WIDTH / image.width, HEIGHT / image.height)
    size = tuple(max(1, round(n * scale)) for n in image.size)
    fitted = image.resize(size, Image.Resampling.LANCZOS)
    origin = left + (WIDTH - fitted.width) // 2, top + (HEIGHT - fitted.height) // 2
    sheet.paste(fitted, origin, fitted.getchannel("A"))


def proof_sheet(cases, crop, *, revision=False, detail_only=False, blind=False):
    if revision:
        titles = ["Target", "A", "B"] if blind or detail_only else ["Target", "Previous", "Candidate"]
    else:
        titles = ["Storyboard", "Blender render"]
        if crop:
            titles += ["Storyboard detail", "Render detail"]
    stacked = revision and crop is not None and not detail_only
    rows_per_case = 2 if stacked else 1
    pitch = HEADER + HEIGHT + PAD
    size = PAD + len(titles) * (WIDTH + PAD), HEADER + len(cases) * rows_per_case * pitch
    sheet = Image.new("RGB", size, "#16181b")
    draw = ImageDraw.Draw(sheet)
    for i, title in enumerate(titles):
        draw.text((PAD + i * (WIDTH + PAD), PAD), title, "#afbbc5", font_size=17)
    for row, (label, *paths) in enumerate(cases):
        top = 2 * HEADER + row * rows_per_case * pitch
        draw.text((PAD, top - 32), label, "#f6f6f6", font_size=20)
        if stacked:
            draw.text((PAD, top + pitch - 32), f"{label} (detail)", "#f6f6f6", font_size=20)
        for col, path in enumerate(paths):
            with Image.open(path) as source:
                image = ImageOps.exif_transpose(source).convert("RGBA")
            if not detail_only:
                panel(sheet, image, col, top)
            if crop:
                x, y, right, bottom = crop
                box = (math.floor(x * image.width), math.floor(y * image.height),
                       math.ceil(right * image.width), math.ceil(bottom * image.height))
                detail_col = col if revision else col + 2
                detail_top = top + pitch if stacked else top
                panel(sheet, image.crop(box), detail_col, detail_top)
    return sheet


@contextmanager
def new_output(path):
    """Remove only our new file if the sheet or its key fails to write."""
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = path.open("xb")
    try:
        with stream:
            yield stream
    except (OSError, ValueError):
        path.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--pair", action="append", nargs=3,
                        metavar=("LABEL", "TARGET", "ACTUAL"), help="repeat for each row")
    inputs.add_argument("--revision", action="append", nargs=4,
                        metavar=("LABEL", "TARGET", "PREVIOUS", "CANDIDATE"),
                        help="repeat for each comparison, with optional detail below each row")
    parser.add_argument("--crop", type=region, metavar="X,Y,W,H",
                        help="add matching detail views, measured from top left in fractions of each image")
    parser.add_argument("--detail-only", action="store_true",
                        help="show only --revision --crop views as Target, A, B (input order by default)")
    parser.add_argument("--blind-key", type=Path, metavar="KEY.json",
                        help="shuffle A/B once for the entire --revision sheet and save a separate answer key")
    parser.add_argument("--out", type=Path, required=True, help="new PNG file")
    args = parser.parse_args()
    if args.detail_only and not (args.revision and args.crop):
        parser.error("--detail-only requires --revision and --crop")
    if args.blind_key:
        if not args.revision:
            parser.error("--blind-key requires --revision")
        if args.blind_key.suffix.lower() != ".json":
            parser.error("--blind-key must end in .json")
        if args.blind_key.exists():
            parser.error(f"refusing to overwrite {args.blind_key}")
    if args.out.suffix.lower() != ".png":
        parser.error("--out must end in .png")
    if args.out.exists():
        parser.error(f"refusing to overwrite {args.out}")
    cases = args.revision or args.pair
    if any(not label.strip() or len(label.splitlines()) != 1 for label, *_ in cases):
        kind = "revision" if args.revision else "pair"
        parser.error(f"each {kind} needs a nonempty, single-line label")
    if args.blind_key:
        # A column follows the same take across every frame and matching crop.
        roles = ["previous", "candidate"]
        if random.choice([True, False]):
            roles.reverse()
            cases = [(label, target, new, old) for label, target, old, new in cases]
        key = dict(zip("AB", roles))
    try:
        sheet = proof_sheet(cases, args.crop, revision=bool(args.revision),
                            detail_only=args.detail_only, blind=bool(args.blind_key))
        with new_output(args.out) as out:
            sheet.save(out, format="PNG")
            if args.blind_key:
                out.flush()
                with new_output(args.blind_key) as answer:
                    answer.write((json.dumps(key) + "\n").encode("utf-8"))
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.error(str(exc))
    print(args.out)


if __name__ == "__main__":
    main()
