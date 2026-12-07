"""Draw the Aquila reuse-efficiency comparison using editable SVG geometry."""
from math import ceil, floor
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "divider": "#7f807f",
    "grid": "#d9d9d9", "legend_edge": "#d4d4d4",
    "Sextans": "#93c4de", "Spade": "#6aadd5", "HotTiles": "#4a97c9",
    "ReGNN": "#2d7dbb", "I-GCN": "#1764ab",
}
FONTS = {"family": "DejaVu Sans", "labels": 23.35, "legend": 20.431,
         "axis": 20.431}
LAYOUT = dict(width=1008, height=315, left=75.26, right=987.35,
              base=264.43, top=60, pixels_per_percent=2.7933,
              first_center=195.38, group_step=222.462, series_step=37.8185,
              bar_width=26.695, ticks=(0, 20, 40, 60),
              legend_box=(169.72, 21.15, 723.16, 36.73))
# Series order, hatch style, and horizontal position of each legend key.
SERIES = [
    ("Sextans", "dots", 177.9), ("Spade", "rising", 336.9),
    ("HotTiles", "falling", 478.55), ("ReGNN", "cross", 638.56),
    ("I-GCN", "horizontal", 788.44),
]
# Percentages recovered from the heights and axis scale of the source figure.
DATA = [
    ("PAP", "0.43M", [34.664, 42.854, 43.451, 37.874, 31.615]),
    ("WIKI", "1.79M", [64.79, 66.551, 69.299, 69.702, 58.385]),
    ("GAP", "23.95M", [35.99, 47.576, 43.138, 50.026, 58.436]),
    ("RED", "0.23M", [3.104, 6.738, 5.07, 8.471, 20.345]),
]


def node(parent, tag, **attrs):
    attributes = {k.replace("_", "-"): (f"{v:.4f}" if isinstance(v, float)
                  else str(v)) for k, v in attrs.items()}
    return ET.SubElement(parent, tag, attributes)


def rect(parent, x, y, w, h, **attrs):
    return node(parent, "rect", x=x, y=y, width=w, height=h, **attrs)


def line(parent, x1, y1, x2, y2, **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, x, y, string, size, **attrs):
    node(parent, "text", x=x, y=y, font_size=size, **attrs).text = string


def lattice(lo, hi, phase, pitch):
    for k in range(ceil((lo-phase)/pitch), floor((hi-phase)/pitch)+1):
        yield k, phase + k*pitch


def swatch(parent, defs, name, style, ident, x, y, w, h):
    """Use one clipped, uniformly spaced hatch lattice for a bar or key."""
    group = node(parent, "g", id=ident)
    rect(group, x, y, w, h, fill=PALETTE[name])
    clip = node(defs, "clipPath", id="clip-"+ident)
    rect(clip, x, y, w, h)
    hatch = node(group, "g", clip_path=f"url(#clip-{ident})")
    pen = dict(stroke=PALETTE["ink"], stroke_width=1.46)
    if style == "dots":
        pitch = 105/18
        for k, cy in lattice(y-2, y+h+2, 4.89, pitch):
            for _, cx in lattice(x-2, x+w+2, 1.36+(k%2)*pitch/2, pitch):
                node(hatch, "circle", cx=cx, cy=cy, r=1.33)
    if style in ("rising", "cross"):
        for _, b in lattice(x+y-2, x+w+y+h+2, 9.16, 105/9):
            line(hatch, b-y, y, b-y-h, y+h, **pen)
    if style in ("falling", "cross"):
        pitch = 105/(6 if style == "falling" else 9)
        for _, b in lattice(x-y-h-2, x+w-y+2, -.48, pitch):
            line(hatch, b+y, y, b+y+h, y+h, **pen)
    if style == "horizontal":
        for _, cy in lattice(y-1, y+h+1, 6.22, 105/12):
            line(hatch, x, cy, x+w, cy, **pen)
    rect(group, x, y, w, h, fill="none", **pen)


def build():
    p = LAYOUT
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     width=str(p["width"]), height=str(p["height"]),
                     viewBox=f'0 0 {p["width"]} {p["height"]}')
    svg.set("font-family", FONTS["family"])
    defs = node(svg, "defs")
    rect(svg, 0, 0, p["width"], p["height"], fill=PALETTE["paper"])
    left, right, base, top = (p[k] for k in ("left", "right", "base", "top"))
    grid = node(svg, "g", id="grid-and-ticks")
    for tick in p["ticks"]:
        y = base - tick*p["pixels_per_percent"]
        line(grid, left, y, right, y, stroke=PALETTE["grid"],
             stroke_dasharray="4.32 1.87", stroke_width=1.17)
        line(grid, left-5.1, y, left, y, stroke="black", stroke_width=1.17)
        label(grid, left-10.22, y+7.77, str(tick), FONTS["axis"], text_anchor="end")

    bars = node(svg, "g", id="workloads")
    for i, (dataset, count, values) in enumerate(DATA):
        center = p["first_center"] + i*p["group_step"]
        group = node(bars, "g", id=dataset)
        for j, ((name, style, _), value) in enumerate(zip(SERIES, values, strict=True)):
            x = center + (j-(len(SERIES)-1)/2)*p["series_step"] - p["bar_width"]/2
            height = value*p["pixels_per_percent"]
            swatch(group, defs, name, style, dataset+"-"+name,
                   x, base-height, p["bar_width"], height)
        label(group, center, base+27.40, f"{dataset} (N={count})",
              FONTS["labels"], text_anchor="middle")
        if i < len(DATA)-1:
            x = center+p["group_step"]/2+1.37
            line(group, x, base, x, top, stroke=PALETTE["divider"],
                 stroke_width=2.19, stroke_dasharray="8.1 3.5")

    axes = node(svg, "g", id="axes")
    rect(axes, left, top, right-left, base-top, fill="none",
         stroke=PALETTE["ink"], stroke_width=1.17)
    label(axes, 0, 0, "Reuse Efficiency (%)", FONTS["axis"], font_weight="bold",
          transform="translate(36.1 279.83) rotate(-90) scale(1.008 1)")
    legend = node(svg, "g", id="legend")
    rect(legend, *p["legend_box"], rx=4.1, fill=PALETTE["paper"],
         stroke=PALETTE["legend_edge"], stroke_width=1.15)
    for name, style, x in SERIES:
        swatch(legend, defs, name, style, "key-"+name, x, 29.32, 20.43, 18.29)
        label(legend, x+36.78, 45.9, name, FONTS["legend"])
    return svg


if __name__ == "__main__":
    root = build()
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)
