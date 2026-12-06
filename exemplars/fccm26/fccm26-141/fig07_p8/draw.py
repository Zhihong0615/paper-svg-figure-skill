"""Rebuild the visible crop of FCCM Figure 7 with editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "grid": "#D0D0D0", "legend_edge": "#D5D6D5",
    "cool": "#1F77B4", "warm": "#FF7F0E",
    "dashed": "#0000FF", "dotted": "#FF0000",
}
FONTS = {"axis": "Liberation Serif", "ticks": "Nimbus Roman"}
LAYOUT = {
    "width": 1032, "height": 326, "crop": (20, 20, 992, 286),
    "left": 59.36, "right": 1012, "bottom": 240.10,
    "x_at_two": 103.42, "x_step": 146.91,
    "y_at_two": 226.73, "y_step": 53.60,
    "radius": 10.14, "outline": 2.22,
    "x_title": "# Pyramidal levels", "y_title": "Execution time",
}
# Latencies reconstructed from marker positions in the supplied crop.
SERIES = {
    "cool": (2.116, 2.028, 1.964, 2.426, 4.394, 5.579, 5.665),
    "warm": (2.693, 2.700, 2.793, 3.193, 4.617, 5.424),
}
BASELINES = (("dashed", 4.851, "10.83 4.57"), ("dotted", 3.895, "2.87 4.83"))


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def x(level):
    return LAYOUT["x_at_two"] + (level - 2) * LAYOUT["x_step"]


def y(latency):
    return LAYOUT["y_at_two"] - (latency - 2) * LAYOUT["y_step"]


def line(parent, x1, y1, x2, y2, **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, px, py, value, size, role="ticks", anchor="middle", **attrs):
    element(parent, "text", x=px, y=py, text_anchor=anchor,
            font_family=FONTS[role], font_size=size, **attrs).text = str(value)


def draw_grid(parent):
    left, right, bottom = (LAYOUT[k] for k in ("left", "right", "bottom"))
    grid = group(parent, "grid", stroke=PALETTE["grid"], stroke_width=1.14,
                 stroke_dasharray="4.28 1.88")
    for level in range(2, 9):
        line(grid, x(level), bottom, x(level), 0)
    for tick in range(2, 7):
        line(grid, left, y(tick), right, y(tick))


def draw_data(parent):
    refs = group(parent, "single-resolution-baselines")
    for color, value, pattern in BASELINES:
        line(refs, LAYOUT["left"], y(value), LAYOUT["right"], y(value),
             stroke=PALETTE[color], stroke_width=2.87, stroke_dasharray=pattern)
    for color, values in SERIES.items():
        markers = group(parent, color + "-latencies", fill=PALETTE[color],
                        stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])
        for level, value in enumerate(values, 2):
            element(markers, "circle", cx=x(level), cy=y(value), r=LAYOUT["radius"])


def draw_axes(parent):
    left, right, bottom = (LAYOUT[k] for k in ("left", "right", "bottom"))
    axes = group(parent, "axes-and-ticks", stroke=PALETTE["ink"], stroke_width=1.15)
    line(axes, left, 0, left, bottom)
    line(axes, left - .57, bottom, right, bottom)
    labels = group(parent, "axis-labels")
    for level in range(2, 9):
        line(axes, x(level), bottom, x(level), bottom + 5.1)
        label(labels, x(level), 267, level, 23.75)
    for tick in range(2, 7):
        line(axes, left - 5.1, y(tick), left, y(tick))
        label(labels, 49.3, y(tick) + 8.2, tick, 24, anchor="end")
    label(labels, 0, 0, LAYOUT["x_title"], 25.5, "axis",
          transform=f"translate({(left + right) / 2 + 1.2} 298) scale(1.132 1)")
    label(labels, 0, 0, LAYOUT["y_title"], 28, "axis",
          transform="translate(24 105) rotate(-90)")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "End-to-end latency by number of pyramidal levels"
    defs = element(root, "defs")
    clip = element(defs, "clipPath", id="source-crop")
    cx, cy, cw, ch = LAYOUT["crop"]
    element(clip, "rect", x=cx, y=cy, width=cw, height=ch)
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    chart = group(root, "figure", clip_path="url(#source-crop)")
    draw_grid(chart)
    draw_data(chart)
    draw_axes(chart)
    frame = group(chart, "cropped-legend")
    element(frame, "rect", x=72.1, y=-14, width=483.5, height=37.5, rx=5,
            fill=PALETTE["paper"], fill_opacity=.8, stroke=PALETTE["legend_edge"])
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
