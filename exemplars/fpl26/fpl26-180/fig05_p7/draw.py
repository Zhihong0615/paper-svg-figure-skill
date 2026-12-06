"""Rebuild Figure 5 with editable SVG text, bars, and axes (stdlib only)."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "iNTT": "#5471AB", "NTT": "#D0885B", "BConv": "#6AA66E",
    "KeyInnerProd": "#B65555", "ink": "#000000", "paper": "#FFFFFF",
    "axis": "#383838",
}
FONTS = {"family": "DejaVu Sans", "tick": 15.57, "row": 17.57, "inside": 17.50,
         "outside": 15.54, "total": 19.76, "axis": 19.66, "legend": 17.57}
LAYOUT = {"width": 1063, "height": 570, "left": 157.81, "right": 831.5,
          "bar_height": 30, "legend_box": (861.25, 228.4, 180.65, 108.9)}
PRIMITIVES = ("iNTT", "NTT", "BConv", "KeyInnerProd")


@dataclass(frozen=True)
class Row:
    method: str
    center: float
    widths: tuple  # Measured segment lengths in viewBox units, before rounding to percentages.
    percentages: tuple
    positions: tuple
    total: str


@dataclass(frozen=True)
class Panel:
    number: int
    level: int
    top: float
    baseline: float
    tick_step: float
    tick_spacing: float
    precision: int
    rows: tuple


PANELS = (
    Panel(1, 8, 20.7, 235.28, .005, 82.82, 3, (
        Row("KLSS", 85.55, (185.6, 74.1, 196.3, 61.9), (36, 14, 38, 12),
            ("inside", "inside", "inside", "below"), "0.03"),
        Row("HKS", 171.25, (55.7, 31.0, 17.7, 18.2), (45, 25, 14, 15),
            ("above", "below", "above", "below"), "0.01"))),
    Panel(2, 38, 288.2, 502.62, .25, 80.59, 2, (
        Row("KLSS", 353.05, (69.3, 92.4, 192.1, 43.2), (17, 23, 48, 11),
            ("inside", "inside", "inside", "below"), "1.23"),
        Row("HKS", 438.72, (37.9, 110.6, 195.6, 173.8), (7, 21, 38, 34),
            ("above", "inside", "inside", "inside"), "1.61"))),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): (f"{v:.4f}".rstrip("0").rstrip(".")
                             if isinstance(v, float) else str(v))
        for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, x, y, value, role, anchor="middle", color="ink"):
    element(parent, "text", x=x, y=y, text_anchor=anchor,
            font_size=FONTS[role], fill=PALETTE[color],
            font_weight="normal" if role in ("tick", "legend") else "bold").text = value


def line(parent, x1, y1, x2, y2, width=1, color="axis"):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
            stroke=PALETTE[color], stroke_width=width)


def axes(parent, panel):
    g = group(parent, f"axes-set-{panel.number}")
    x, end, y = LAYOUT["left"], LAYOUT["right"], panel.baseline
    line(g, x, panel.top, x, y)
    line(g, x, y, end, y)
    for index in range(9):
        tick = x + index * panel.tick_spacing
        line(g, tick, y, tick, y + 3.7)
        label(g, tick - 0.1, y + 19, f"{index * panel.tick_step:.{panel.precision}f}", "tick")
    label(g, (x + end) / 2 - .3, y + 42.6, "Latency (ms)", "axis")


def draw_row(parent, panel, row):
    g = group(parent, f"set-{panel.number}-{row.method.lower()}")
    x, cy, h = LAYOUT["left"], row.center, LAYOUT["bar_height"]
    line(g, x - 4, cy, x, cy)
    label(g, x - 7.4, cy - 1.7, row.method, "row", "end")
    label(g, x - 7.4, cy + 18.0, f"(Set {panel.number}, L={panel.level})", "row", "end")
    for key, w, percent, pos in zip(PRIMITIVES, row.widths, row.percentages, row.positions):
        part = group(g, f"{g.get('id')}-{key}")
        element(part, "rect", x=x, y=cy-h/2, width=w, height=h, fill=PALETTE[key],
                stroke=PALETTE["ink"], stroke_width=1.2)
        mid = x + w/2
        if pos == "inside":
            label(part, mid - .2, cy + 4.95, f"{percent}%", "inside", color="paper")
        else:
            sign = 1 if pos == "below" else -1
            edge = cy + sign * h/2
            line(part, mid, edge + sign*1.5, mid, edge + sign*9.8, 1.1, "ink")
            label(part, mid - .4, edge + (25.2 if sign == 1 else -16.7),
                  f"{percent}%", "outside")
        x += w
    label(g, x + 15.1, cy + 5.65, row.total + " ms", "total", "start")


def legend(parent):
    g = group(parent, "primitive-legend")
    x, y, w, h = LAYOUT["legend_box"]
    element(g, "rect", x=x, y=y, width=w, height=h, rx=3.3, fill=PALETTE["paper"],
            stroke=PALETTE["axis"], stroke_width=1)
    for i, key in enumerate(PRIMITIVES):
        top = y + 7.5 + i*25.85
        element(g, "rect", x=x+6.6, y=top, width=36.4, height=13.6, fill=PALETTE[key])
        label(g, x+56.7, top+12.7, key, "legend", "start")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}",
                     attrib={"font-family": FONTS["family"]})
    element(svg, "title").text = "HKS and KLSS performance breakdown and comparison"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    for panel in PANELS:
        g = group(svg, f"parameter-set-{panel.number}")
        axes(g, panel)
        for row in panel.rows:
            draw_row(g, panel, row)
    legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
