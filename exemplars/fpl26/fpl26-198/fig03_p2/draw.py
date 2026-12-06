"""Rebuild Figure 3 with editable SVG geometry and live, nested math labels."""
from pathlib import Path
from xml.etree import ElementTree as ET
import math

PALETTE = {
    "paper": "#ffffff", "neighbor": "#4dabe9", "initial": "#2f318d",
    "updated": "#4aa45b", "edge": "#da3c37", "message": "#da2f8a",
    "operation": "#949599", "outline": "#070809",
}
FONTS = {"serif": "Nimbus Roman", "variable": 36.6, "index": 21.4, "nested": 19.7}
LAYOUT = {
    "size": (1002, 340), "center": (274.1, 134.65), "panel_dx": 537.0,
    "label_shift": (544.1, -0.35), "radius": 11.98, "outline": 2.0,
    "edge_width": 2, "head_length": 15.2, "head_half_width": 6.25,
}
# Neighbor position, printed label baseline, link ends, message label baseline.
NEIGHBORS = [
    ((411.5,184.2), (397.6,222.25), (399.66,178.45), (288.28,137.59), (875.65,137.45)),
    ((353.7,55.5), (358,38.6), (342.16,63.21), (283.75,123.45), (809.25,62.5)),
    ((137.75,59.8), (84.4,80.35), (151.58,67.50), (264.1,123.4), (720.05,71.75)),
    ((66.0,209.7), (20.65,231.7), (78.0,202.75), (260.06,137.52), (659.35,210.15)),
    ((224.95,263.85), (200.05,300.25), (228.45,249.45), (271.00,146.89), (786.1,222.75)),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def glyph(parent, value, x, y, size, italic=False):
    element(parent, "text", x=x, y=y, font_size=size,
            font_style="italic" if italic else "normal").text = value


def node(parent, name, center, role):
    element(parent, "circle", id=name, cx=center[0], cy=center[1], r=LAYOUT["radius"],
            fill=PALETTE[role], stroke=PALETTE["outline"], stroke_width=LAYOUT["outline"])


def label(parent, name, symbol, pos, index, message=False):
    x, y = pos
    g = group(parent, name, fill=PALETTE["message" if message else "neighbor"])
    glyph(g, symbol, x + (0.6 if message else 0), y - (0.2 if message else 0), FONTS["variable"])
    if message:
        glyph(g, "i", x+16.7, y+12, FONTS["index"], True)
    j = x + (24.3 if message else 18.3)
    glyph(g, "j", j, y+12, FONTS["index"], True)
    glyph(g, "i", j+6.8, y+18.5, FONTS["nested"], True)
    glyph(g, str(index), j+13.4, y+18.5, FONTS["nested"], True)


def link(parent, name, start, tip, directed):
    x,y = start
    tx,ty = tip
    color = PALETTE["message" if directed else "edge"]
    angle = math.atan2(ty-y, tx-x)
    g = group(parent, name, transform=f"translate({x} {y}) rotate({math.degrees(angle)})")
    length = math.hypot(tx-x, ty-y)
    notch = 0.73 * LAYOUT["head_length"] if directed else 0
    element(g, "line", x1=0, y1=0, x2=length-notch, y2=0,
            stroke=color, stroke_width=LAYOUT["edge_width"])
    if directed:
        base = length - LAYOUT["head_length"]
        h = LAYOUT["head_half_width"]
        element(g, "polygon", points=f"{length},0 {base},{h} {length-notch},0 {base},{-h}", fill=color)


def panel(parent, directed):
    dx = LAYOUT["panel_dx"] if directed else 0
    g = group(parent, "messages" if directed else "neighborhood", transform=f"translate({dx} 0)")
    prefix = "output" if directed else "input"
    for i,(center, pos, start, tip, edge_pos) in enumerate(NEIGHBORS, 1):
        link(g, f"{prefix}-link-{i}", start, tip, directed)
        node(g, f"{prefix}-neighbor-{i}", center, "neighbor")
        x,y = pos
        if directed:
            x += LAYOUT["label_shift"][0]-dx
            y += LAYOUT["label_shift"][1]
            label(g, f"message-{i}", "e", (edge_pos[0]-dx,edge_pos[1]), i, True)
        label(g, f"{prefix}-embedding-{i}", "x", (x,y), i)
    role = "updated" if directed else "initial"
    node(g, f"{role}-center", LAYOUT["center"], role)
    text = group(g, f"{role}-embedding", fill=PALETTE[role])
    x,y = (271.6,176.5) if directed else (274.1,166.5)
    glyph(text,"x",x+0.9,y-0.2,36.4,True)
    glyph(text,"i",x+17.8,y+12,21,True)
    if directed:
        prime = group(text, "update-prime", transform=f"translate({x+19.8} {y-0.8}) rotate(19)")
        glyph(prime, "′", -5, 0, 27, True)


def build():
    w,h = LAYOUT["size"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "EdgeConv on a five-neighbor graph"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    fig = group(root, "edgeconv-figure", font_family=FONTS["serif"], font_weight="bold")
    # Gentle smoothing matches the soft antialiasing of the printed reference.
    defs = element(root, "defs")
    soft = element(defs, "filter", id="print-smoothing", filterUnits="userSpaceOnUse",
                   x=0, y=0, width=w, height=h, color_interpolation_filters="sRGB")
    element(soft, "feGaussianBlur", stdDeviation=0.45)
    fig.set("filter", "url(#print-smoothing)")
    panel(fig, False)
    op = group(fig, "operation", fill=PALETTE["operation"])
    glyph(op, "EdgeConv", 455.5, 93.8, 28.3, True)
    element(op, "path", d="M455.2 109.58 H562.3 L558.25 101 L583.5 111.65 L558.25 122.3 L562.3 113.55 H455.2 Z")
    panel(fig, True)
    ET.indent(root)
    return ET.ElementTree(root)


if __name__ == "__main__":
    build().write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
