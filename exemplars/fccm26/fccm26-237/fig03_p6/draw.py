"""Generate the editable vector Gather Module diagram with the Python standard library."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "panel": "#ffe6cc", "panel_edge": "#d69a00",
    "node": "#fab16e", "node_edge": "#bd6f00", "neighbor": "#a8c3eb",
    "neighbor_edge": "#7da6df", "flow": "#ff8000", "ink": "#000000",
}
FONTS = {"sans": "Liberation Sans", "math": "Liberation Serif"}
LAYOUT = {
    "canvas": (1004, 454), "panel": (21.0, 21.4, 961.6, 412.0),
    "row_tops": (108.2, 179.2, 247.9, 316.7),
    "source_x": 103.25, "fifo_x": 215.9, "cell_w": 57.6, "cell_h": 48.1,
    "buffer": (539.55, 108.2, 137.5, 256.6, 10),
    "banks": (767.85, 108.55, 91.6, 194.45, 5),
}
EDGE_INDICES = ((0, 1, 2, 3, 4), (1, 5, 3, 2, 6),
                (2, 4, 5, 6, 7), (3, 6, 2, 4, 5))


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, x, y, width, height, fill, edge=None, **attrs):
    return element(parent, "rect", x=x, y=y, width=width, height=height,
                   fill=PALETTE[fill], stroke=PALETTE[edge] if edge else "none", **attrs)


def label(parent, value, x, baseline, size, *, math=False, anchor="middle"):
    text = element(parent, "text", x=x, y=baseline, font_size=size, text_anchor=anchor,
                   font_family=FONTS["math" if math else "sans"],
                   font_style="italic" if math else "normal", fill=PALETTE["ink"])
    text.text = str(value)
    return text


def arrow(parent, points, length=14.5, breadth=7.1, width=2.2, color="ink", both=False):
    """Polyline with concave filled heads, including at both ends of dimension lines."""
    points = list(points)
    tips = [-1, 0] if both else [-1]
    color = PALETTE[color]
    for i in tips:
        x, y = points[i]
        px, py = points[-2 if i == -1 else 1]
        dx, dy = x - px, y - py
        norm = hypot(dx, dy)
        ux, uy = dx / norm, dy / norm
        bx, by = x - length * ux, y - length * uy
        notch = (x - 0.76 * length * ux, y - 0.76 * length * uy)
        corners = [(x, y), (bx - breadth * uy, by + breadth * ux),
                   notch, (bx + breadth * uy, by - breadth * ux)]
        element(parent, "polygon", points=" ".join(f"{a},{b}" for a, b in corners), fill=color)
        points[i] = notch
    element(parent, "polyline", points=" ".join(f"{a},{b}" for a, b in points),
            stroke=color, stroke_width=width, fill="none")


def cell(parent, x, y, w, h, selected):
    role = "node" if selected else "neighbor"
    box(parent, x, y, w, h, role, role + "_edge", stroke_width=1.15)


def draw_fifos(root):
    fifo = group(root, "edge-index-fifos")
    sx, fx, w, h = (LAYOUT[k] for k in ("source_x", "fifo_x", "cell_w", "cell_h"))
    for i, (y, indices) in enumerate(zip(LAYOUT["row_tops"], EDGE_INDICES)):
        row = group(fifo, f"fifo-row-{i}")
        cell(row, sx, y, w, h, True)
        arrow(row, [(sx+w, y+h/2), (fx, y+h/2)], 10.5, 5.35, 1.35)
        for j, index in enumerate(indices):
            x = fx + j*w
            cell(row, x, y, w, h, j == 0)
            label(row, f"({i},{index})", x+w/2-(1.15 if j == 0 else 0.4), y+28.85, 16.06)
    label(fifo, "Edge Index FIFOs", 367.45, 402.03, 22.93)


def draw_stack(root, key, title, title_x):
    stack = group(root, "feature-" + key)
    x, y, w, h, count = LAYOUT[key]
    step = h / count
    for i in reversed(range(count)):
        cell(stack, x, y+i*step, w, step, i == 0)
        if key == "banks":
            label(stack, i, x+w/2-1.0, y+(i+0.5)*step+6.1, 18.3)
    label(stack, title, title_x, 93.02, 22.92)


def draw():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Gather Mesh"
    panel = group(root, "enclosure")
    box(panel, 0, 0, w, h, "paper")
    box(panel, *LAYOUT["panel"], "panel", "panel_edge", rx=8, stroke_width=1.15)
    label(panel, "Gather Mesh", 51.09, 72.99, 34.4, anchor="start")

    flow = group(root, "feature-access")
    arrow(flow, [(244.1,108.2), (244.1,89.25), (512.65,89.25),
                 (512.65,120.5), (539.1,120.5)], color="flow")
    arrow(flow, [(677.1,126.65), (767.35,127.25)], color="flow")
    draw_fifos(root)
    draw_stack(root, "buffer", "Feature Buffer", 616.25)
    draw_stack(root, "banks", "Feature Banks", 821.83)

    dims = group(root, "dimensions")
    for x, top, bottom in [(86.65,107.65,364.4), (699.3,107.65,364.4),
                           (870.25,107.85,304.95)]:
        arrow(dims, [(x, top), (x, bottom)], both=True)
    arrow(dims, [(539.1,379.1), (676.9,379.1)], both=True)
    arrow(dims, [(767.1,315.15), (859.1,315.15)], both=True)
    for value, x, y, size in [("n",72.3,241.1,28), ("N",721,241,28),
                              ("k",887.8,214.0,28), ("D",616,409,29),
                              ("D",795,345,29), ("H",832,345,29),
                              ("×",874.2,356.5,26), ("H",898,355.4,29),
                              ("×",805,396.7,24), ("n",822.2,396.1,26)]:
        text = label(dims, value, x, y, size, math=True)
        if value in ("N", "n"):
            text.set("transform", f"translate({x} 0) scale(1.17 1) translate({-x} 0)")
    element(dims, "line", x1=817.35, y1=324.2, x2=807.45, y2=350.75,
            stroke=PALETTE["ink"], stroke_width=1.45)
    for x in (795.3,813.6,832.0):
        element(dims, "circle", cx=x, cy=370.65, r=3.45)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
