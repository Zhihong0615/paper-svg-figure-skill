# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "resvg-py>=0.2.0",
#   "pillow>=10.0.0",
# ]
# ///
"""Fast SVG -> PNG renderer using resvg-py for visual self-verification.

Usage:
  uv run scripts/svg_to_png.py --svg out.svg --out out.png [--scale 2]
"""

from __future__ import annotations

import argparse
import io

import resvg_py
from PIL import Image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--svg", required=True, help="Input SVG path")
    parser.add_argument("--out", required=True, help="Output PNG path")
    parser.add_argument("--width", type=int, default=0, help="Optional explicit output width in px")
    parser.add_argument("--height", type=int, default=0, help="Optional explicit output height in px")
    parser.add_argument("--zoom", type=float, default=1.0, help="Zoom factor if width/height not set")
    args = parser.parse_args()

    svg_str = open(args.svg, "r", encoding="utf-8").read()
    kwargs = {"svg_string": svg_str}
    if args.width > 0:
        kwargs["width"] = args.width
    if args.height > 0:
        kwargs["height"] = args.height
    if args.width == 0 and args.height == 0 and args.zoom != 1.0:
        kwargs["zoom"] = args.zoom

    png_bytes = resvg_py.svg_to_bytes(**kwargs)
    im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(args.out)
    print(f"Rendered {args.svg} -> {args.out} ({im.size[0]}x{im.size[1]} px)")


if __name__ == "__main__":
    main()
