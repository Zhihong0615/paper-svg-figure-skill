"""Draw one LSMO iteration in physical-core coordinates. Run with python3 draw.py."""
import math
import xml.etree.ElementTree as ET
from pathlib import Path

PALETTE = {
    "paper": "#FFFFFF", "axis": "#858E95", "ink": "#1E1E1E",
    "blue": "#1870C2", "red": "#DF3030", "green": "#2E9E44",
}
FONTS = {"axis": "DejaVu Sans", "core": "DejaVu Sans", "step": "DejaVu Sans"}
LAYOUT = {
    "width": 571, "height": 385, "left": 56.0, "top": 21.85,
    "pitch": 61.72, "columns": "ABCDEFGH", "rows": 5, "core_side": 37.0,
    "dot_period": 5.245, "dot_length": 0.62, "dot_width": 1.14,
    "dash_length": 5.505, "dash_period": 12.334, "dash_width": 2.58,
}
# Each placement carries its physical site, next site, and neighborhood radius.
CORES = [
    ("L1", "blue", "B4", "C3", 1),
    ("L2", "red", "E2", "E3", 1),
    ("L3", "green", "G4", "F3", 1),
]
# Fine positioning (dx, dy, tail clearance) in canvas units.
ARROW_ADJUSTMENTS = {"L1": (.3, .6, -.5), "L2": (.8, 1.3, 2.3), "L3": (.6, -.1, 6.7)}
STEPS = [(1, 221.09, 40.30), (2, 165.42, 159.22), (3, 222.14, 184.36)]


def element(parent, tag, **attrs):
    def format_value(value):
        return f"{value:.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): format_value(v) for k, v in attrs.items()})


def line(group, start, end, **attrs):
    return element(group, "line", x1=start[0], y1=start[1], x2=end[0], y2=end[1], **attrs)


def label(group, x, y, content, style, size, color):
    node = element(group, "text", x=x, y=y, text_anchor="middle", font_family=FONTS[style],
                   font_size=size, fill=color, stroke="none")
    node.text = str(content)


def site(name):
    col = LAYOUT["columns"].index(name[0])
    row = LAYOUT["rows"] - int(name[1:])
    p = LAYOUT["pitch"]
    return LAYOUT["left"] + (col + .5) * p, LAYOUT["top"] + (row + .5) * p


def draw_grid(svg):
    x, y, p = (LAYOUT[k] for k in ("left", "top", "pitch"))
    cols, rows = len(LAYOUT["columns"]), LAYOUT["rows"]
    length = LAYOUT["dot_length"]
    grid = element(svg, "g", id="physical-grid", stroke=PALETTE["axis"],
                   stroke_width=LAYOUT["dot_width"], stroke_opacity=.88, stroke_linecap="round",
                   stroke_dasharray=f'{length} {LAYOUT["dot_period"] - length}')
    for i in range(cols + 1):
        line(grid, (x+i*p+.04, y+.10), (x+i*p+.04, y+rows*p))
    for j in range(rows + 1):
        line(grid, (x+.25, y+j*p-.02), (x+cols*p, y+j*p-.02))
    axes = element(svg, "g", id="physical-addresses")
    column_offsets = {"A": .6, "B": .2, "D": .5, "E": -1.1, "F": -1.6, "G": .6, "H": .5}
    for i, column in enumerate(LAYOUT["columns"]):
        label(axes, x+(i+.5)*p+1.45+column_offsets.get(column, 0), y+rows*p+33.5, column, "axis", 21.5, PALETTE["axis"])
    for j in range(rows):
        label(axes, 26.0, y+j*p+33.55, rows-j, "axis", 21.5, PALETTE["axis"])


def draw_neighborhood(group, name, color, center, radius):
    p = LAYOUT["pitch"]
    x, y = center
    d = (radius + .5) * p
    element(group, "rect", id=f"region-{name}", x=x-d, y=y-d+.03, width=2*d, height=2*d,
            fill="none", stroke=color, stroke_width=LAYOUT["dash_width"], stroke_linecap="round",
            stroke_dasharray=f'{LAYOUT["dash_length"]} {LAYOUT["dash_period"]-LAYOUT["dash_length"]}')


def draw_core(parent, name, color, start, end):
    g = element(parent, "g", id=f"core-{name}", stroke=color, stroke_linejoin="round")
    x, y = start[0]+.15, start[1]-.09
    half = LAYOUT["core_side"]/2
    element(g, "rect", x=x-half, y=y-half, width=2*half, height=2*half,
            fill=PALETTE["paper"], stroke_width=2.48)
    label(g, x+.1, y+5.9, name, "core", 16.7, color)
    # The arrow endpoints are slightly off the exact cell centers in the figure.
    offset_x, offset_y, gap = ARROW_ADJUSTMENTS.get(name, (0, 0, 0))
    dx, dy = end[0]-start[0], end[1]-start[1]
    length = math.hypot(dx, dy)
    ux, uy = dx/length, dy/length
    edge = half/max(abs(ux), abs(uy)) + gap
    tip = (end[0]+offset_x, end[1]+offset_y)
    tail = (start[0]+ux*edge+offset_x, start[1]+uy*edge+offset_y)
    line(g, tail, tip, stroke_width=2.5, stroke_linecap="round",
         stroke_dasharray="5.55 6.79")
    bx, by = tip[0]-ux*15.0, tip[1]-uy*15.0
    head = [(bx-uy*5.6, by+ux*5.6), tip, (bx+uy*5.6, by-ux*5.6)]
    element(g, "polyline", points=" ".join(f"{a:.3f},{b:.3f}" for a,b in head),
            stroke_width=2.5, stroke_linecap="round", fill="none")


def build():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "LSMO neighborhood-constrained placement update"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    draw_grid(svg)
    regions = element(svg, "g", id="neighborhoods")
    placements = element(svg, "g", id="placement-updates")
    for name, key, current, destination, radius in CORES:
        color, center = PALETTE[key], site(current)
        draw_neighborhood(regions, name, color, center, radius)
        draw_core(placements, name, color, center, site(destination))
    steps = element(svg, "g", id="algorithm-steps")
    for number, x, y in STEPS:
        element(steps, "circle", cx=x, cy=y, r=11.02, fill=PALETTE["paper"],
                stroke=PALETTE["ink"], stroke_width=2.5)
        label(steps, x, y+6.6, number, "step", 19.5, PALETTE["ink"])
    ET.indent(svg, space="  ")
    return ET.ElementTree(svg)


if __name__ == "__main__":
    build().write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
