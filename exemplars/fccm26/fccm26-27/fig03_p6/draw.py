"""Generate the three placements in AIE4ML Figure 3 using array coordinates."""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#afb0af",
    "blue": "#1f77b4", "orange": "#ff7f0e", "green": "#2ca02c",
    "red": "#d62728", "purple": "#9467bd", "brown": "#8c564b",
    "pink": "#e377c2", "gray": "#7e7f7e",
}
FONTS = {"family": "DejaVu Sans", "tick": 36.4, "graph": 29.12,
         "axis": 25.48, "panel": 29.12}
LAYOUT = {"width": 874, "height": 726, "left": 96.85, "cell": 18.371,
          "bottoms": (180.37, 400.94, 621.52), "columns": 38, "rows": 8,
          "frame": 2.94, "box": 3.27, "tick": 12.85, "marker": 12.86}

# Lower-left column, lower-left row, width and height in AIE tiles, G0 to G3.
PLACEMENTS = {
    "a": [(0, 0, 16, 3), (16, 0, 11, 3), (24, 3, 14, 3), (27, 0, 11, 2)],
    "b": [(0, 0, 16, 3), (16, 0, 11, 3), (0, 3, 14, 3), (14, 3, 11, 2)],
    "c": [(0, 0, 16, 3), (0, 4, 11, 3), (16, 0, 14, 3), (16, 4, 11, 2)],
}
PORT_COLORS = [("blue", "orange"), ("green", "red"), ("purple", "brown"), ("pink", "gray")]


def element(parent, tag, **attrs):
    def fmt(v):
        return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): fmt(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, width, color="ink", **style):
    return element(parent, "line", x1=x1, x2=x2, y1=y1, y2=y2,
                   stroke=PALETTE[color], stroke_width=width, **style)


def label(parent, x, y, value, style, **attrs):
    element(parent, "text", x=x, y=y, text_anchor="middle", font_family=FONTS["family"],
            font_size=FONTS[style], **attrs).text = str(value)


def outline(parent, x, y, width, height, stroke_width):
    element(parent, "rect", x=x, y=y, width=width, height=height, fill="none",
            stroke=PALETTE["ink"], stroke_width=stroke_width)


def arrow(parent, start, end):
    x, y = start
    dx, dy = end[0]-x, end[1]-y
    length = math.hypot(dx, dy)
    ux, uy = dx/length, dy/length
    tx, ty = end[0]-2.8*ux, end[1]-2.8*uy
    style = {"stroke_linecap": "round"}
    line(parent, x, y, tx, ty, 2.94, **style)
    for sign in (-1, 1):
        line(parent, tx, ty, tx-14*ux-sign*7*uy, ty-14*uy+sign*7*ux, 2.94, **style)


def panel(root, key, bottom):
    p = group(root, "placement-" + key)
    cell, left = LAYOUT["cell"], LAYOUT["left"]
    width, height = cell*LAYOUT["columns"], cell*LAYOUT["rows"]
    top, right = bottom-height, left+width
    boxes = group(p, "footprints-"+key)
    # Grid crosses footprint edges and sits beneath labels and endpoints.
    grid = group(p, "grid-"+key)
    ports = group(p, "ports-"+key)
    labels = group(p, "graph-labels-"+key)
    connections = group(p, "connections-"+key)
    ends = []
    for i, (col, row, w, h) in enumerate(PLACEMENTS[key]):
        x, y = left+cell*col, bottom-cell*(row+h)
        cy = y+h*cell/2
        outline(boxes, x, y, w*cell, h*cell, LAYOUT["box"])
        label(labels, x+w*cell/2, cy+8.0, f"{i}:G{i}", "graph")
        # Ports occupy tile centers, including in even-height footprints.
        cy = bottom-cell*(row+h//2+.5)
        a, b = (x+cell/2, cy), (x+(w-.5)*cell, cy)
        ends.append((a,b))
        size = LAYOUT["marker"]
        ci, co = PORT_COLORS[i]
        element(ports, "circle", cx=a[0], cy=cy, r=size/2, fill=PALETTE[ci])
        element(ports, "rect", x=b[0]-size/2, y=cy-size/2, width=size, height=size, fill=PALETTE[co])
    for previous, following in zip(ends, ends[1:]):
        arrow(connections, previous[1], following[0])

    axes = group(p, "axes-"+key)
    grid_style = dict(stroke_dasharray="1.84 2.97")
    for col in range(0, LAYOUT["columns"]+1, 6):
        x = left+cell*col
        line(grid, x, bottom, x, top, 1.84, "grid", **grid_style)
        line(axes, x, bottom, x, bottom+LAYOUT["tick"], LAYOUT["frame"])
        if key == "c":
            label(axes, x, bottom+53.55, col, "tick")
    for row in range(0, LAYOUT["rows"]+1, 2):
        y = bottom-cell*row
        line(grid, left,y,right,y,1.84,"grid", **grid_style)
        line(axes, left-LAYOUT["tick"],y,left,y,LAYOUT["frame"])
        label(axes, 60.0, y+13.63, row, "tick")
    outline(axes, left, top, width, height, LAYOUT["frame"])
    label(axes, 0, 0, "Rows", "axis", transform=f"translate(39.1 {(bottom+top)/2}) rotate(-90)")
    label(axes, right+36.8, bottom-13.25, f"({key})", "panel", font_weight="bold")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Placement of four graphs on a 38 × 8 AIE array"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for key, bottom in zip(PLACEMENTS, LAYOUT["bottoms"]):
        panel(root, key, bottom)
    label(root, LAYOUT["left"]+LAYOUT["cell"]*LAYOUT["columns"]/2, 705.0, "Columns", "axis")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
