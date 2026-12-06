# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "pillow>=10.0.0",
# ]
# ///
"""Stitch a benchmark top-venue figure alongside your draft PNG at matching print width.

Forces honest aesthetic comparison (contrast, font weight, spatial density,
stroke crispness, narrative hierarchy) instead of grading a draft in isolation.

Usage:
  uv run scripts/side_by_side_critic.py \
    --ref exemplars/fpga26/fpga26-20/fig01_p3/replica.png \
    --draft out.png \
    --out critic_compare.png
"""

from __future__ import annotations

import argparse
from PIL import Image, ImageDraw


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", required=True, help="Benchmark top-venue replica.png")
    parser.add_argument("--draft", required=True, help="Your rendered draft PNG")
    parser.add_argument("--out", required=True, help="Output side-by-side critic PNG")
    parser.add_argument("--width", type=int, default=1400, help="Normalized panel width in px")
    args = parser.parse_args()

    ref = Image.open(args.ref).convert("RGB")
    draft = Image.open(args.draft).convert("RGB")

    def scale_to_w(im: Image.Image, target_w: int) -> Image.Image:
        h = max(1, int(round(im.height * (target_w / im.width))))
        return im.resize((target_w, h), Image.Resampling.LANCZOS)

    ref_s = scale_to_w(ref, args.width)
    draft_s = scale_to_w(draft, args.width)

    bar_h = 34
    pad = 12
    total_h = (bar_h + ref_s.height) + pad + (bar_h + draft_s.height) + 2 * pad
    canvas = Image.new("RGB", (args.width + 2 * pad, total_h), (235, 235, 235))
    draw = ImageDraw.Draw(canvas)

    # Top panel: Top-Venue Benchmark
    y = pad
    draw.rectangle([pad, y, pad + args.width, y + bar_h], fill=(30, 41, 59))
    draw.text((pad + 12, y + 10), f"TOP-VENUE BENCHMARK ({args.ref})", fill=(255, 255, 255))
    canvas.paste(ref_s, (pad, y + bar_h))

    # Bottom panel: Your Draft
    y = pad + bar_h + ref_s.height + pad
    draw.rectangle([pad, y, pad + args.width, y + bar_h], fill=(153, 27, 27))
    draw.text((pad + 12, y + 10), f"YOUR DRAFT ({args.draft}) — Compare contrast, text weight, tightness & storytelling!", fill=(255, 255, 255))
    canvas.paste(draft_s, (pad, y + bar_h))

    canvas.save(args.out)
    print(f"Wrote benchmark critic image: {args.out} ({canvas.width}x{canvas.height} px)")


if __name__ == "__main__":
    main()
