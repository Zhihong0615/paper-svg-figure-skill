"""Draw the NetCilk parameter sweep as editable SVG, using only the standard library."""
from math import log2
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#a5a6a5",
               series="#1f77b3", legend_edge="#d5d5d5")
FONTS = dict(family="DejaVu Sans", tick=13.9, title=19.45,
             tick_width=0.987, title_width=0.983)
LAYOUT = dict(width=796, height=502, left=80.26, right=769.82,
              top=20.79, bottom=434.75, x_first=149.15, x_last=759.28,
              y_min=20, y_max=101, y_step=10, dash=5.04, gap=2.197,
              line_width=2.78, marker_radius=4.85)
# Efficiencies estimated from marker centers in the reference.
SAMPLES = [(16, 30.365), (32, 45.695), (64, 65.86), (128, 76.275),
           (256, 73.635), (512, 64.15), (1024, 71.25)]
X_LABEL = "Number of tasks stolen per request"
Y_LABEL = "Efficiency (%)"
SERIES_LABEL = "Efficiency"


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v)
                                       for k, v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def line(parent, x1, y1, x2, y2, **style):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **style)


def label(parent, x, y, value, size, anchor="middle", **attrs):
    width_scale = FONTS["title_width" if size == FONTS["title"] else "tick_width"]
    placement = attrs.pop("transform", "")
    transform = f"{placement} translate({x} {y}) scale({width_scale} 1)".strip()
    node(parent, "text", transform=transform, font_size=size, text_anchor=anchor,
         **attrs).text = str(value)


def marker(parent, x, y):
    node(parent, "circle", cx=x, cy=y, r=LAYOUT["marker_radius"],
         fill=PALETTE["series"])


def x_position(value):
    low, high = log2(SAMPLES[0][0]), log2(SAMPLES[-1][0])
    return LAYOUT["x_first"] + (log2(value)-low)/(high-low) * (
        LAYOUT["x_last"] - LAYOUT["x_first"])


def y_position(value):
    d = LAYOUT
    return d["bottom"] - (value-d["y_min"])/(d["y_max"]-d["y_min"]) * (
        d["bottom"]-d["top"])


def draw_axes(root):
    d = LAYOUT
    left, right, top, bottom = (d[k] for k in ("left", "right", "top", "bottom"))
    grid = group(root, "grid", stroke=PALETTE["grid"], stroke_width=1.36,
                 stroke_dasharray=f'{d["dash"]} {d["gap"]}')
    axes = group(root, "axes", stroke=PALETTE["ink"], stroke_width=1.15)
    node(axes, "rect", x=left, y=top, width=right-left, height=bottom-top, fill="none")
    ticks = group(root, "tick-labels")
    for value, _ in SAMPLES:
        x = x_position(value)
        line(grid, x, bottom, x, top)
        line(axes, x, bottom, x, bottom+4.85)
        label(ticks, x, 454.95, value, FONTS["tick"])
    for value in range(d["y_min"], d["y_max"]+1, d["y_step"]):
        y = y_position(value)
        line(grid, left, y, right, y)
        line(axes, left-4.85, y, left, y)
        label(ticks, left-9.55, y+5.1, value, FONTS["tick"], "end")
    titles = group(root, "axis-titles")
    label(titles, (left+right)/2, 478.1, X_LABEL, FONTS["title"])
    label(titles, 0, 0, Y_LABEL, FONTS["title"],
          transform=f"translate(35 {(top+bottom)/2}) rotate(-90)")


def draw_series(root):
    series = group(root, "efficiency-series")
    points = [(x_position(x), y_position(y)) for x, y in SAMPLES]
    node(series, "polyline", points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points),
         stroke=PALETTE["series"], stroke_width=LAYOUT["line_width"],
         stroke_linejoin="round", fill="none")
    marks = group(series, "sample-markers")
    for x, y in points:
        marker(marks, x, y)


def draw_legend(root):
    legend = group(root, "legend")
    node(legend, "rect", x=647.84, y=403.69, width=115.04, height=24.13,
         rx=2.78, fill=PALETTE["paper"], fill_opacity=.8,
         stroke=PALETTE["legend_edge"], stroke_width=1.1)
    line(legend, 652, 414.98, 681.95, 414.98, stroke=PALETTE["series"],
         stroke_width=LAYOUT["line_width"])
    marker(legend, 667, 414.98)
    label(legend, 691.55, 419.98, SERIES_LABEL, FONTS["tick"], "start")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      width=str(w), height=str(h), viewBox=f"0 0 {w} {h}",
                      attrib={"font-family": FONTS["family"], "fill": PALETTE["ink"]})
    node(root, "title").text = "Scheduler efficiency by number of tasks stolen per request"
    node(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    draw_axes(root)
    draw_series(root)
    draw_legend(root)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
