"""Rebuild the five-radar comparison with editable SVG polygons and type."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000",
    "light": "#dbedf3", "dark": "#b7dde8",
    "covered_light": "#a1d3e0", "covered_dark": "#8bc9da",
}
FONTS = {"family": "Inter", "caption": 16.6, "heading": 16.6, "axis": 12}
LAYOUT = {
    "width": 1015, "height": 257, "center_y": 130.15,
    "bands": ((92.95, 88.9), (72.15, 68.95), (52.9, 50.65), (30.15, 28.9)),
    "line_height": 19.25,
}


@dataclass(frozen=True)
class Radar:
    name: str
    center: float
    # Distances from the origin in compass order N, E, S, W (figure pixels).
    extent: tuple
    caption_x: float
    baseline: float
    labels: tuple


RADARS = (
    Radar("hummingbird-plus", 116.75, (88.9, 52.9, 88.9, 80.0), 200.9, 218.1, ("Hummingbird+",)),
    Radar("flightllm", 313.23, (68.95, 92.95, 28.9, 92.95), 402.8, 193.95, ("FlightLLM", "EdgeLLM", "AccLLM")),
    Radar("chatopu", 507.93, (50.65, 72.15, 28.9, 92.95), 598.3, 193.95, ("ChatOPU", "LoopLynx", "Chen et al.")),
    Radar("hummingbird", 700.46, (68.95, 30.15, 68.95, 72.15), 786.1, 208.2, ("Li et al.", "Hummingbird")),
    Radar("tellme", 891.05, (28.9, 52.9, 68.95, 72.15), 955.2, 208.2, ("TeLLMe", "Xiang et al.")),
)
HEADINGS = (
    (205.8, 34.1, ("A: Supported", "LLM Quality")),
    (405.0, 34.1, ("B: Decode", "Speed")),
    (599.3, 34.1, ("C: Prefill", "Speed")),
    (792.8, 33.2, ("D: Cost", "Efficiency")),
)


def group(parent, name):
    return ET.SubElement(parent, "g", id=name)


def diamond(parent, cx, cy, extent, **attrs):
    north, east, south, west = extent
    vertices = ((cx, cy-north), (cx+east, cy), (cx, cy+south), (cx-west, cy))
    points = " ".join(f"{x:.3f},{y:.3f}" for x, y in vertices)
    return ET.SubElement(parent, "polygon", points=points, attrib=attrs)


# Optical adjustments for fitting the editable type to the reference artwork.
# Each row gives size, horizontal scale, x/y baseline offsets, and oblique angle.
TYPE_FIT = {
    "A: Supported": (16.00, 1.002, -1.97, -0.01, -18.4),
    "LLM Quality": (17.50, 0.887, -1.10, 0.65, -17.2),
    "B: Decode": (16.14, 0.930, -0.82, -0.03, -18.6),
    "Speed": (16.07, 0.958, -0.74, 0.23, -17.6),
    "C: Prefill": (15.93, 0.979, -2.75, -0.04, -18.6),
    "D: Cost": (16.00, 0.900, -1.23, -0.14, -18.1),
    "Efficiency": (16.00, 0.950, -0.86, 0.12, -18.4),
    "Hummingbird+": (17.50, 0.943, 0.16, 0.73, 0.0),
    "FlightLLM": (16.68, 0.955, 0.20, 0.16, 0.0),
    "EdgeLLM": (16.18, 0.949, 0.12, -0.12, 0.0),
    "AccLLM": (16.00, 0.908, -0.09, -0.38, 0.0),
    "ChatOPU": (17.43, 0.891, -0.06, 0.47, 0.0),
    "LoopLynx": (16.00, 1.002, -0.04, -0.12, 0.0),
    "Chen et al.": (16.00, 0.965, -0.22, -0.36, 0.0),
    "Li et al.": (15.82, 0.965, -0.10, -0.12, 0.0),
    "Hummingbird": (16.00, 1.031, -0.10, 0.62, 0.0),
    "TeLLMe": (15.82, 0.968, -0.03, -0.12, 0.0),
    "Xiang et al.": (16.18, 0.963, 0.27, 0.68, 0.0),
    "A": (12.63, 0.951, 0.03, 0.07, 0.0),
    "D": (12.32, 0.985, -0.16, 0.07, 0.0),
}


def text_lines(parent, x, y, lines, role):
    for i, line in enumerate(lines):
        default_slant = -17 if role == "heading" else 0
        size, scale, dx, dy, slant = TYPE_FIT.get(line, (FONTS[role], 1, 0, 0, default_slant))
        baseline = y + i * LAYOUT["line_height"] + dy
        transform = f"translate({x + dx:.3f} {baseline:.3f}) skewX({slant}) scale({scale} 1)"
        ET.SubElement(parent, "text", transform=transform, attrib={
            "text-anchor": "middle", "font-size": str(size),
        }).text = line


def draw_radar(root, defs, radar):
    panel = group(root, "radar-" + radar.name)
    cx, cy = radar.center, LAYOUT["center_y"]
    clip_id = "clip-" + radar.name
    clip = ET.SubElement(defs, "clipPath", id=clip_id)
    diamond(clip, cx, cy, radar.extent)
    # The filled data area has two measured shades where it overlaps the rings.
    for covered in (False, True):
        layer = group(panel, ("profile-" if covered else "bands-") + radar.name)
        if covered:
            layer.set("clip-path", f"url(#{clip_id})")
        for i, (rx, ry) in enumerate(LAYOUT["bands"]):
            tone = ("covered_" if covered else "") + ("dark" if i % 2 else "light")
            diamond(layer, cx, cy, (ry, rx, ry, rx), fill=PALETTE[tone])
    diamond(panel, cx, cy, radar.extent, fill="none", stroke=PALETTE["ink"],
            **{"stroke-width": "0.55", "stroke-dasharray": "3.8 2.3"})
    axes = group(panel, "axes-" + radar.name)
    text_lines(axes, cx, 38, ("A",), "axis")
    text_lines(axes, cx, 237, ("D",), "axis")
    text_lines(group(panel, "caption-" + radar.name), radar.caption_x, radar.baseline,
               radar.labels, "caption")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}",
                      attrib={"font-family": FONTS["family"], "fill": PALETTE["ink"]})
    defs = ET.SubElement(root, "defs")
    ET.SubElement(root, "rect", id="background", width=str(w), height=str(h), fill=PALETTE["paper"])
    for radar in RADARS:
        draw_radar(root, defs, radar)
    outer_axes = group(root, "outer-axes")
    text_lines(outer_axes, 22.75, 151.15, ("B",), "axis")
    text_lines(outer_axes, 980.1, 152.2, ("C",), "axis")
    titles = group(root, "dimension-headings")
    for x, y, lines in HEADINGS:
        text_lines(group(titles, "dimension-" + lines[0][0]), x, y, lines, "heading")
    ET.indent(root)
    ET.ElementTree(root).write(Path("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
