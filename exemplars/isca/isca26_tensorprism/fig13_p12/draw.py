"""Generate TensorPrism Figure 13 using editable SVG elements (stdlib only)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "Spade": "#fff1cd", "HotTiles": "#ffe6d6", "gSpTc": "#f1dfeb",
    "TCP": "#e6b6ac", "HyperSB": "#f4b8b6", "TensorPrism": "#ffa2a4",
    "paper": "#ffffff", "ink": "#000000", "grid": "#bbbbbb", "legend_edge": "#d6d6d6",
}
FONTS = dict(family="DejaVu Sans", tick=18.5, legend=18.21, workload=20.58, title=25.11)
LAYOUT = dict(width=992, height=322, left=80.94, right=971.03, top=57.8,
              baseline=278.94, px_per_percent=2.59, bar_fraction=.55,
              legend_box=(57.1, 20.95, 908.7, 32.57), swatch_width=36.55,
              swatch_height=12.65, stroke=1.18)
SERIES = ("Spade", "HotTiles", "gSpTc", "TCP", "HyperSB", "TensorPrism")
# Percentages reconstructed from the rasterized bar tops.
DATA = {
    "uber": (24.979, 24.849, 49.989, 43.383, 58.485, 81.333),
    "nel1": (17.003, 14.952, 22.437, 21.116, 21.807, 43.103),
    "flkr": (29.102, 33.576, 50.779, 44.574, 54.712, 75.098),
    "chcr": (29.453, 29.723, 49.238, 44.905, 49.558, 71.996),
}
LEGEND_X = (64.55, 209.1, 370.0, 510.45, 631.8, 798.22)


def element(parent, tag, **attrs):
    attributes = {k.replace("_", "-"): (f"{v:.4f}" if isinstance(v, float) else str(v))
                  for k, v in attrs.items()}
    return ET.SubElement(parent, tag, attributes)


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, fill, **style):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=fill, **style)


def line(parent, x1, y1, x2, y2, **style):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **style)


def label(parent, x, y, text, role, anchor="start", **style):
    element(parent, "text", x=x, y=y, font_size=FONTS[role],
            text_anchor=anchor, **style).text = str(text)


def swatch(parent, x, y, w, h, series):
    rect(parent, x, y, w, h, PALETTE[series], stroke=PALETTE["ink"],
         stroke_width=LAYOUT["stroke"], id=f"{parent.get('id')}-{series}")


def draw_plot(svg):
    left, right, top, base = (LAYOUT[k] for k in ("left", "right", "top", "baseline"))
    scale = LAYOUT["px_per_percent"]
    grid = group(svg, "horizontal-grid")
    ticks = group(svg, "y-axis")
    for tick in range(0, 81, 20):
        y = base - tick * scale
        if tick:
            line(grid, left, y, right, y, stroke=PALETTE["grid"],
                 stroke_width=.76, stroke_dashoffset=".15", stroke_dasharray="3.44 1.397")
        line(ticks, left - 4.35, y, left, y, stroke=PALETTE["ink"], stroke_width=.85)
        label(ticks, 73.2, y + 7, tick, "tick", "end")
    panel_width = (right - left) / len(DATA)
    slot = panel_width / len(SERIES)
    width = slot * LAYOUT["bar_fraction"]
    clip = element(element(svg, "defs"), "clipPath", id="plot-area")
    rect(clip, left, top, right-left, base-top, "white")
    bars = group(svg, "bars")
    bars.set("clip-path", "url(#plot-area)")
    axes = group(svg, "plot-frame")
    for i, (dataset, values) in enumerate(DATA.items()):
        x = left + i * panel_width
        panel = group(bars, f"bars-{dataset}")
        for j, (series, value) in enumerate(zip(SERIES, values, strict=True)):
            center = x + (j + .5) * slot
            swatch(panel, center - width / 2, base - value * scale, width, value * scale, series)
        if i:
            line(axes, x, top, x, base, stroke=PALETTE["ink"], stroke_width=.94)
        label(axes, x + panel_width / 2, 301.05, dataset, "workload", "middle")
    rect(axes, left, top, right-left, base-top, "none", stroke=PALETTE["ink"], stroke_width=.94)
    label(ticks, 0, 0, "Reuse Efficiency(%)", "title", "middle",
          transform=f"translate(39.99 {(top + base) / 2 - .09}) rotate(-90)")


def draw_legend(svg):
    legend = group(svg, "legend")
    rect(legend, *LAYOUT["legend_box"], PALETTE["paper"], rx=3.4,
         stroke=PALETTE["legend_edge"], stroke_width=.7)
    for series, x in zip(SERIES, LEGEND_X, strict=True):
        entry = group(legend, f"legend-{series}")
        swatch(entry, x, 29.4, LAYOUT["swatch_width"], LAYOUT["swatch_height"], series)
        label(entry, x + 51.10, 41.98, series, "legend")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(w),
                             "height": str(h), "viewBox": f"0 0 {w} {h}",
                             "font-family": FONTS["family"]})
    element(svg, "title").text = "On-chip data reuse efficiency by workload and accelerator"
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    draw_plot(svg)
    draw_legend(svg)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
