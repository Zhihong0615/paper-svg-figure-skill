"""Rebuild the HLS4ML scaling chart from editable SVG primitives."""
from math import log10
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "latency": "#1f77b4",
    "resource": "#ff7f0e", "aie": "#8b0000", "ample": "#dff0d8",
    "latency_wall": "#fdebd0", "resource_wall": "#f8d7da",
    "grid": "#b0b0b0", "divider": "#808080", "legend_edge": "#cccccc",
}
FONTS = {"family": "DejaVu Sans", "title": 25.5, "axis": 21.9,
         "legend": 20.13, "tick": 18.25}
LAYOUT = {"width": 951, "height": 687, "left": 95.3, "right": 928.9,
          "top": 51.9, "bottom": 531.8, "decade_height": 188.15,
          "y_min": 100, "legend_x": 104.3, "legend_y": 60.9,
          "legend_width": 338, "row_height": 29.65, "radius": 6.35}
TITLE = "Scaling Comparison of hls4ml and AIE on Synthetic workloads"
NETWORKS = ["1x64x64", "1x64x128", "1x128x128", "2x128x128", "4x128x128",
            "8x128x128", "16x128x128", "32x128x128", "64x128x128"]
# Intervals (ns) reconstructed from the log-axis marker positions.
SERIES = [
    ("latency", "hls4ml Latency Strategy", [132, 132, 132, 158, 27500]),
    ("resource", "hls4ml Resource Strategy", [158, 158, 158, 289, 550, 930, 1800, 3400, 13350]),
    ("aie", "Naive AIE (1 layer per tile)", [187, 308, 515] + [571] * 6),
]
# First category in each regime. Interior starts also locate the dotted walls.
REGIMES = [(0, "ample", "Ample PL resource"),
           (3, "latency_wall", "Latency Strategy Wall"),
           (7, "resource_wall", "Resource Strategy wall")]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, color, width, **style):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=color, stroke_width=width, **style)


def label(parent, x, y, value, size, anchor="start", **style):
    node = element(parent, "text", x=x, y=y, font_size=size, text_anchor=anchor, **style)
    node.text = value
    return node


def xpos(i):
    return LAYOUT["left"] - .45 + (i + .5) * (LAYOUT["right"] - LAYOUT["left"]) / len(NETWORKS)


def ypos(ns):
    return LAYOUT["bottom"] - LAYOUT["decade_height"] * log10(ns / LAYOUT["y_min"])


def axes(svg):
    l, r, t, b = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    bands = group(svg, "resource-regimes")
    starts = [l] + [xpos(i) for i, _, _ in REGIMES[1:]] + [r]
    for (_, key, _), x1, x2 in zip(REGIMES, starts, starts[1:]):
        element(bands, "rect", x=x1, y=t, width=x2-x1, height=b-t, fill=PALETTE[key])
    grid = group(svg, "grid")
    ticks = group(svg, "axis-ticks")
    for exponent in range(2, 5):
        for m in range(1, 10):
            y = ypos(m * 10**exponent)
            if not t <= y <= b:
                continue
            line(grid, l, y, r, y, PALETTE["grid"], 1.4, opacity=.30)
            line(ticks, l-(7 if m == 1 else 4), y, l, y, PALETTE["ink"], 1)
            if m == 1:
                label(ticks, l-34.7, y+7.9, "10", FONTS["tick"], "middle")
                label(ticks, l-23, y+1, str(exponent), 12.5)
    for i, name in enumerate(NETWORKS):
        x = xpos(i)
        line(grid, x, t, x, b, PALETTE["grid"], 1.4, opacity=.30)
        line(ticks, x, b, x, b+7, PALETTE["ink"], 1.2)
        label(ticks, 0, 0, name, FONTS["tick"], "end",
              transform=f"translate({x-4.1} {b+24.1}) rotate(-45)")
    element(group(svg, "plot-frame"), "rect", x=l, y=t, width=r-l, height=b-t,
            fill="none", stroke=PALETTE["ink"], stroke_width=1.35)


def data(svg):
    series = group(svg, "interval-series")
    for key, _, values in SERIES:
        g = group(series, key)
        points = [(xpos(i), ypos(ns)) for i, ns in enumerate(values)]
        element(g, "polyline", points=" ".join(f"{x:.2f},{y:.2f}" for x, y in points),
                fill="none", stroke=PALETTE[key], stroke_width=3.65, stroke_linejoin="round")
        for x, y in points:
            element(g, "circle", cx=x, cy=y, r=LAYOUT["radius"], fill=PALETTE[key])
    walls = group(svg, "regime-boundaries")
    for i, _, _ in REGIMES[1:]:
        line(walls, xpos(i), LAYOUT["top"], xpos(i), LAYOUT["bottom"],
             PALETTE["divider"], 2.4, stroke_dasharray="3.5 3.8")


def legend(svg):
    g = group(svg, "legend")
    x, y = LAYOUT["legend_x"], LAYOUT["legend_y"]
    element(g, "rect", x=x, y=y, width=LAYOUT["legend_width"], height=185.3,
            rx=4, fill=PALETTE["paper"], fill_opacity=.80,
            stroke=PALETTE["legend_edge"], stroke_width=1.4)
    entries = [(k, s) for k, s, _ in SERIES] + [(k, s) for _, k, s in REGIMES]
    for i, (key, name) in enumerate(entries):
        cy = y + 17.4 + i * LAYOUT["row_height"]
        row = group(g, f"legend-{key}")
        if i < len(SERIES):
            line(row, x+6.3, cy, x+50, cy, PALETTE[key], 3.65)
            element(row, "circle", cx=x+28.7, cy=cy, r=LAYOUT["radius"], fill=PALETTE[key])
        else:
            element(row, "rect", x=x+7.2, y=cy-7.1, width=40.8, height=14.3, fill=PALETTE[key])
        label(row, x+63.3, cy+7.0, name, FONTS["legend"])


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    svg.set("font-family", FONTS["family"])
    element(svg, "title").text = TITLE
    element(svg, "rect", x=0, y=0, width=w, height=h, fill=PALETTE["paper"])
    # Match the soft antialiasing of the published figure; all content stays editable.
    root = svg
    effects = element(element(root, "defs"), "filter", id="print-softening",
                      filterUnits="userSpaceOnUse", x=0, y=0, width=w, height=h,
                      color_interpolation_filters="sRGB")
    element(effects, "feGaussianBlur", stdDeviation=".65")
    svg = element(root, "g", id="chart", filter="url(#print-softening)")
    axes(svg)
    data(svg)
    g = group(svg, "titles")
    center = (LAYOUT["left"] + LAYOUT["right"]) / 2
    label(g, center-1.4, 40.6, TITLE, FONTS["title"], "middle")
    label(g, center, 662.5, "Network Size: Layers x In x Out", FONTS["axis"], "middle")
    label(g, 0, 0, "Interval (ns)", FONTS["axis"], "middle",
          transform="translate(36.8 292.3) rotate(-90)")
    legend(svg)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
