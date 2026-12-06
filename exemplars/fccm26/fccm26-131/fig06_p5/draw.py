"""Generate the editable traversal-order diagram using only the standard library."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", grid="#042433", row="#e97131", column="#4e95d9",
               text="#000000", note="#0e2841", green="#91d050", pale="#d9f2d0")
FONTS = dict(family="Lato", compact="Inter", style="italic")
LAYOUT = {
    "canvas": (746, 308),
    "y_rules": (50.04, 84.84, 119.01, 153.26, 187.74, 222.18, 256.62),
    "panels": (
        ("generation", (49.02, 83.33, 117.76, 151.99, 186.67, 220.99, 255.2),
         (67.2, 101.54, 136.17, 170.5, 204.83, 239.11), "row"),
        ("scan", (518.65, 552.99, 587.15, 621.98, 656.04, 690.5, 724.91),
         (535.45, 570.08, 604.4, 638.78, 672.98, 707.65), "column"),
    ),
    "shaft": 3.57, "head_length": 10.8, "head_width": 10.8,
    "return_width": 2.4, "dash": "7.15 2.4", "mismatch_center": (376.1, 160.75),
}

# Optical glyph origins in local pixel coordinates keep every label editable
# as one text object. Omit the origins for automatic spacing on a new label.
# Each type setting is (family, size, width scale, glyph origins).
TYPE_SETTINGS = {
    "channel": (FONTS["compact"], 19, 1, (6.0, 16.0, 27.0, 39.0, 50.5, 62.0, 73.0)),
    "token": (FONTS["compact"], 19, 1, (7.5, 14.5, 25.5, 35.0, 45.5)),
    "Data Generation": (FONTS["compact"], 25, 0.93, (8.5, 25.5, 41.0, 49.0, 60.0, 71.0, 89.0, 102.5, 117.5, 131.0, 140.5, 156.0, 165.0, 171.5, 186.0)),
    "Associative Scan": (FONTS["family"], 26, 1.07, (8.5, 25.0, 36.0, 47.5, 62.0, 74.5, 81.0, 95.5, 105.0, 111.0, 124.5, 134.0, 143.5, 157.0, 169.0, 183.5)),
    "Access Pattern": (FONTS["family"], 23, 1, (8.0, 22.5, 33.0, 43.0, 55.5, 65.0, 73.0, 81.0, 93.5, 106.5, 115.0, 123.0, 135.5, 144.0)),
    "Mismatch": (FONTS["family"], 23, 1.07, (7.5, 29.0, 34.0, 44.5, 64.0, 78.0, 85.5, 96.0)),
}

# Each placement specifies the string, baseline origin and rotation angle.
LABELS = {
    "generation": [("channel", 110, 36, 0), ("token", 36, 185, -90),
                   ("Data Generation", 48, 287, 0)],
    "scan": [("channel", 576.65, 36, 0), ("token", 505.3, 185, -90),
             ("Associative Scan", 515, 287, 0)],
    "mismatch": [("Access Pattern", 294, 137, 0), ("Mismatch", 318, 198, 0)],
}


def node(parent, tag, **attrs):
    def value(v):
        return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): value(v) for k, v in attrs.items()})


def line(parent, start, end, color, width, **attrs):
    node(parent, "line", x1=start[0], y1=start[1], x2=end[0], y2=end[1],
         stroke=color, stroke_width=width, **attrs)


def polygon(parent, points, **attrs):
    node(parent, "polygon", points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points), **attrs)


def arrow(parent, start, tip, color, dashed=False):
    dx, dy = tip[0]-start[0], tip[1]-start[1]
    length = hypot(dx, dy)
    ux, uy = dx/length, dy/length
    depth = 9.6 if dashed else LAYOUT["head_length"]
    half = 4.8 if dashed else LAYOUT["head_width"]/2
    bx, by = tip[0]-depth*ux, tip[1]-depth*uy
    style = {"stroke_dasharray": LAYOUT["dash"]} if dashed else {}
    line(parent, start, (bx+ux, by+uy), color,
         LAYOUT["return_width"] if dashed else LAYOUT["shaft"], **style)
    polygon(parent, [tip, (bx-half*uy, by+half*ux), (bx+half*uy, by-half*ux)], fill=color)


def labels(parent, key):
    group = node(parent, "g", id=key+"-labels", font_family=FONTS["family"],
                 font_style=FONTS["style"],
                 fill=PALETTE["note" if key=="mismatch" else "text"])
    for string, x, y, rotation in LABELS[key]:
        family, size, scale, origins = TYPE_SETTINGS.get(string, (FONTS["family"], 23, 1, ()))
        item = node(group, "text", transform=f"translate({x} {y}) rotate({rotation}) scale({scale} 1)",
                    font_family=family, font_size=size)
        if origins:
            item.set("x", " ".join(f"{position/scale:.3f}" for position in origins))
        item.text = string


def panel(root, name, xs, lanes, order):
    group = node(root, "g", id=name)
    grid = node(group, "g", id=name+"-grid")
    ys = LAYOUT["y_rules"]
    x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]
    node(grid, "rect", x=x0, y=y0, width=x1-x0, height=y1-y0,
         fill="none", stroke=PALETTE["grid"], stroke_width=1.6)
    for x in xs[1:-1]:
        line(grid, (x, y0), (x, y1), PALETTE["grid"], 1.94)
    for y in ys[1:-1]:
        line(grid, (x0, y), (x1, y), PALETTE["grid"], 1.94)
    streams = node(group, "g", id=name+"-traversal")
    def endpoints(lane):
        return ((x0, lane), (x1, lane)) if order=="row" else ((lane, y0), (lane, y1))
    for i, lane in enumerate(lanes):
        start, end = endpoints(lane)
        arrow(streams, start, end, PALETTE[order])
        if i+1 < len(lanes):
            next_start = endpoints(lanes[i+1])[0]
            if order == "row":
                # The diagonal connector tips sit just below the shaft centers.
                end = (end[0]+0.3, end[1]+0.3)
                next_start = (next_start[0]+0.3, next_start[1]+0.3)
            else:
                end = (end[0]+0.44, end[1])
                next_start = (next_start[0]+0.12, next_start[1])
            arrow(streams, end, next_start, PALETTE[order], dashed=True)
    labels(group, name)


def draw():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    node(root, "title").text = "Token-major generation and channel-major associative scan"
    node(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for spec in LAYOUT["panels"]:
        panel(root, *spec)
    group = node(root, "g", id="mismatch")
    cx, cy = LAYOUT["mismatch_center"]
    outline = [(-33.5,0),(-21.7,-11.8),(-21.7,-6),(21.7,-6),(21.7,-11.8),
               (33.5,0),(21.7,11.8),(21.7,6),(-21.7,6),(-21.7,11.8)]
    polygon(group, [(cx+x,cy+y) for x,y in outline], fill=PALETTE["pale"],
            stroke=PALETTE["green"], stroke_width=2.35)
    labels(group, "mismatch")
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    draw()
