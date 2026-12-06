# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "resvg-py>=0.2.0",
#   "pillow>=10.0.0",
#   "numpy>=1.24.0",
# ]
# ///
"""
Render an SVG to PNG using resvg and compare it 1:1 against a target PNG.
Outputs:
  - replica.png (exact target dimensions)
  - compare.png (target vs replica vs amplified diff heatmap)
  - metrics.json (MAE, non-white IoU, pixel match %, quadrant errors)
"""

from __future__ import annotations

import argparse
import io
import json
import os

import numpy as np
import resvg_py
from PIL import Image, ImageDraw


def render_svg_to_pil(svg_path: str, target_w: int, target_h: int) -> Image.Image:
    with open(svg_path, "r", encoding="utf-8") as f:
        svg_str = f.read()
    png_bytes = resvg_py.svg_to_bytes(svg_string=svg_str, width=target_w, height=target_h)
    im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    rgb = bg.convert("RGB")
    if rgb.size != (target_w, target_h):
        rgb = rgb.resize((target_w, target_h), Image.Resampling.LANCZOS)
    return rgb


def compute_metrics(target_arr: np.ndarray, rep_arr: np.ndarray) -> dict:
    diff = np.abs(target_arr.astype(np.float32) - rep_arr.astype(np.float32))
    mae = float(diff.mean())
    max_ch_diff = diff.max(axis=2)
    pix_match_15 = float((max_ch_diff <= 15.0).mean() * 100.0)
    pix_match_30 = float((max_ch_diff <= 30.0).mean() * 100.0)

    # Non-white ink mask IoU (very sensitive to alignment & missing elements)
    t_ink = np.any(target_arr < 245, axis=2)
    r_ink = np.any(rep_arr < 245, axis=2)
    inter = int(np.logical_and(t_ink, r_ink).sum())
    union = int(np.logical_or(t_ink, r_ink).sum())
    ink_iou = float(inter / union) if union > 0 else 1.0

    # Ink-only MAE (error specifically on drawn regions)
    ink_union = np.logical_or(t_ink, r_ink)
    ink_mae = float(diff[ink_union].mean()) if ink_union.any() else 0.0

    # Grid error breakdown (2x2 quadrants) to help pinpoint where discrepancies live
    H, W = target_arr.shape[:2]
    quads = {
        "top_left_mae": round(float(diff[: H // 2, : W // 2].mean()), 2),
        "top_right_mae": round(float(diff[: H // 2, W // 2 :].mean()), 2),
        "bot_left_mae": round(float(diff[H // 2 :, : W // 2].mean()), 2),
        "bot_right_mae": round(float(diff[H // 2 :, W // 2 :].mean()), 2),
    }

    return {
        "width": int(W),
        "height": int(H),
        "mae": round(mae, 2),
        "ink_mae": round(ink_mae, 2),
        "ink_iou": round(ink_iou, 4),
        "pixel_match_within_15_pct": round(pix_match_15, 2),
        "pixel_match_within_30_pct": round(pix_match_30, 2),
        "quadrants": quads,
    }


def make_compare_image(target: Image.Image, replica: Image.Image, target_arr: np.ndarray, rep_arr: np.ndarray) -> Image.Image:
    W, H = target.size
    # Amplified diff heatmap: white where identical, red where target has ink missing in replica, blue where replica has extra ink, magenta where color differs
    diff_mag = np.abs(target_arr.astype(np.float32) - rep_arr.astype(np.float32)).mean(axis=2)
    t_lum = target_arr.mean(axis=2)
    r_lum = rep_arr.mean(axis=2)

    heat = np.full((H, W, 3), 255, dtype=np.uint8)
    # Faint ghost of target for spatial orientation
    ghost = (0.85 * 255 + 0.15 * target_arr.astype(np.float32)).astype(np.uint8)
    heat = ghost.copy()

    err_mask = diff_mag > 12.0
    missing_in_rep = err_mask & (t_lum < r_lum - 10.0)  # target darker -> missing in replica -> RED
    extra_in_rep = err_mask & (r_lum < t_lum - 10.0)    # replica darker -> extra in replica -> BLUE
    color_mismatch = err_mask & (~missing_in_rep) & (~extra_in_rep)  # color/hue mismatch -> ORANGE

    heat[missing_in_rep] = [235, 45, 45]
    heat[extra_in_rep] = [35, 100, 240]
    heat[color_mismatch] = [245, 150, 20]
    diff_img = Image.fromarray(heat)

    border = 4
    bar_h = 28

    def labeled_panel(im: Image.Image, label: str, bar_color: tuple[int, int, int]) -> Image.Image:
        out = Image.new("RGB", (W + 2 * border, H + bar_h + 2 * border), (230, 230, 230))
        d = ImageDraw.Draw(out)
        d.rectangle([border, border, W + border, bar_h + border], fill=bar_color)
        d.text((border + 10, border + 7), label, fill=(255, 255, 255))
        out.paste(im, (border, bar_h + border))
        return out

    p1 = labeled_panel(target, "TARGET (Original)", (40, 40, 40))
    p2 = labeled_panel(replica, "REPLICA (SVG -> PNG)", (20, 110, 60))
    p3 = labeled_panel(diff_img, "DIFF (Red=Missing, Blue=Extra, Orange=Color)", (160, 40, 40))

    if W > H * 1.35:
        # Stack vertically
        canvas = Image.new("RGB", (p1.width, p1.height * 3 + 12), (245, 245, 245))
        canvas.paste(p1, (0, 0))
        canvas.paste(p2, (0, p1.height + 6))
        canvas.paste(p3, (0, p1.height * 2 + 12))
    else:
        # Side by side horizontally
        canvas = Image.new("RGB", (p1.width * 3 + 12, p1.height), (245, 245, 245))
        canvas.paste(p1, (0, 0))
        canvas.paste(p2, (p1.width + 6, 0))
        canvas.paste(p3, (p1.width * 2 + 12, 0))

    # Downscale compare.png slightly if huge so multimodal inspection is crisp and fast
    max_dim = 2200
    if max(canvas.size) > max_dim:
        scale = max_dim / max(canvas.size)
        canvas = canvas.resize((int(canvas.width * scale), int(canvas.height * scale)), Image.Resampling.LANCZOS)
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--svg", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--out-png", required=True)
    parser.add_argument("--out-compare", required=True)
    parser.add_argument("--out-metrics", required=True)
    args = parser.parse_args()

    target = Image.open(args.target).convert("RGB")
    W, H = target.size
    replica = render_svg_to_pil(args.svg, W, H)
    replica.save(args.out_png)

    t_arr = np.asarray(target)
    r_arr = np.asarray(replica)
    metrics = compute_metrics(t_arr, r_arr)
    with open(args.out_metrics, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    comp = make_compare_image(target, replica, t_arr, r_arr)
    comp.save(args.out_compare)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
