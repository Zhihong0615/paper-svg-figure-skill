"""Rebuild the HPCA 2026 AUM cycle-distribution chart using SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "rule": "#434343", "grid": "#D8D9D8",
    "retiring-light": "#FFF1CC", "retiring-dark": "#BE9000", "retiring": "#FFD966",
    "speculation": "#C8C8C8",
    "frontend-light": "#DEEBF7", "frontend-dark": "#2D75B6", "frontend": "#9DC3E6",
    "backend-light": "#E1EFD9", "backend-dark": "#538235", "backend": "#A9D18E",
}
FONTS = {"family": "Lato", "size": 26}
LAYOUT = {
    "width": 1081, "height": 453, "left": 201, "right": 1029,
    "top": 36.85, "bottom": 385.25, "bar_height": 31.1,
    "stroke": 2.9, "label_x": 174.5, "ticks_y": 432.1,
    "tick_step": 20, "rule_start": 22.6, "rule_end": 1032.5, "rule_y": 20.5,
}

# Segment weights preserve measured widths, including the thin unlabelled
# shares. The annotation is the rounded integer printed in the paper.
AU = ("retiring-light", "retiring-dark", "speculation", "frontend-light",
      "frontend-dark", "backend-light", "backend-dark")
BASELINE = ("retiring", "speculation", "frontend", "backend")
# Name, label advance, segment colors, relative widths, printed percentages
ROWS = [
    ("GenA:GEMM", 155.5, AU, (6.5,22,2.5,7,7,758.5,25.5), (None,None,None,None,None,92,3)),
    ("GenA:D", 91.5, AU, (11,14,2.5,3,1,636.5,160), (None,None,None,None,None,77,19)),
    ("GenA:P", 88.5, AU, (15.3,21.2,1.6,16.6,8.5,578.5,186.3), (None,3,None,None,None,70,22)),
    ("GenB:P", 87.5, AU, (16.5,63.5,0,9,64.5,489.5,185), (None,8,None,None,8,59,22)),
    ("GenC:P", 87.5, AU, (18.5,42,0,16.5,10,451,290), (None,5,None,None,None,55,35)),
    ("SPEC:mcf", 111, BASELINE, (132.5,41.3,74.5,579.7), (16,5,9,70)),
    ("Google:ads", 133.5, BASELINE, (116,24.7,165.5,521.8), (14,3,20,63)),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, color, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=color, **attrs)


def line(parent, x1, y1, x2, y2, color, width):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=width)


def label(parent, x, baseline, value, advance, anchor="middle"):
    element(parent, "text", x=x, y=baseline, text_anchor=anchor,
            textLength=advance, lengthAdjust="spacingAndGlyphs").text = str(value)


def draw_row(parent, index, row):
    name, advance, colors, weights, annotations = row
    d = LAYOUT
    pitch = (d["bottom"] - d["top"]) / len(ROWS)
    cy = d["top"] + (index + 0.5) * pitch
    row_group = group(parent, name.lower().replace(":", "-"))
    label(row_group, d["label_x"], cy + 8.5, name, advance, "end")
    x = d["left"]
    for color, weight, value in zip(colors, weights, annotations, strict=True):
        if not weight:
            continue
        width = weight / sum(weights) * (d["right"] - d["left"])
        segment = group(row_group, row_group.get("id") + "-" + color)
        rect(segment, x, cy - d["bar_height"]/2, width, d["bar_height"],
             PALETTE[color], stroke=PALETTE["ink"], stroke_width=d["stroke"])
        if value is not None:
            label(segment, x + width/2, cy + 10.4, value, 14.5 * len(str(value)))
        x += width


def build():
    d = LAYOUT
    w, h = d["width"], d["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    svg.set("font-family", FONTS["family"])
    svg.set("font-size", str(FONTS["size"]))
    element(svg, "title").text = "CPU cycle distributions across platforms and workloads"
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    axes = group(svg, "plot-and-percentage-axis")
    line(axes, d["rule_start"], d["rule_y"], d["rule_end"], d["rule_y"], PALETTE["rule"], 1)
    for tick in range(0, 101, d["tick_step"]):
        x = d["left"] + (d["right"] - d["left"]) * tick/100
        if 0 < tick < 100:
            line(axes, x, d["top"], x, d["bottom"], PALETTE["grid"], 2.2)
        label(axes, x, d["ticks_y"], f"{tick}%", 14.5 * len(str(tick)) + 21)
    rows = group(svg, "workload-rows")
    for index, row in enumerate(ROWS):
        draw_row(rows, index, row)
    rect(group(svg, "plot-frame"), d["left"], d["top"], d["right"]-d["left"],
         d["bottom"]-d["top"], "none", stroke=PALETTE["ink"], stroke_width=d["stroke"],
         stroke_linejoin="round")
    ET.indent(svg)
    return ET.ElementTree(svg)


if __name__ == "__main__":
    build().write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
