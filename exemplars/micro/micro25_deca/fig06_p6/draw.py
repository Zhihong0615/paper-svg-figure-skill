"""Generate the editable DECA near-core placement figure (paper Figure 6)."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {"ink": "#000000", "paper": "#FFFFFF"}
FONTS = {"family": "Liberation Sans", "block": 25.6, "cache": 26.0, "stacked": 26.2, "heading": 23.0,
         "register": 21.8, "note": 20.5}
# Rectangles use (left, top, right, bottom) on their stroke centerlines.
LAYOUT = {
    "canvas": (882, 439), "stroke": 2.88, "arrow_length": 14.4,
    "accelerator": (22.26, 141.84, 219.85, 259.52), "divider": 206.84,
    "l2": (359.28, 85.90, 577.85, 167.70),
    "l1": (359.28, 215.96, 577.85, 259.96),
    "core": (359.28, 302.30, 577.85, 417.52),
    "llc": (809.26, 85.90, 860.56, 417.52),
    "router": (706.33, 126.88, 41.65, 36.85), "uplink_top": 64.8,
    "read_elbow": 289.60, "read_y": 200.65,
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, bounds):
    x, y, right, bottom = bounds
    element(parent, "rect", x=x, y=y, width=right-x, height=bottom-y,
            fill=PALETTE["paper"], stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])


def route(parent, *points, start=False, end=False):
    """Orthogonal wire with optional inward-facing arrow tips at its endpoints."""
    attrs = {}
    if start:
        attrs["marker_start"] = "url(#arrow-start)"
    if end:
        attrs["marker_end"] = "url(#arrow-end)"
    element(parent, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
            fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"], **attrs)


def label(parent, x, baseline, content, style):
    element(parent, "text", x=x, y=baseline, text_anchor="middle",
            font_family=FONTS["family"], font_size=FONTS[style]).text = content


def lines(parent, x, baseline, content, step, style):
    for i, line in enumerate(content):
        if line.strip():
            label(parent, x, baseline + step*i, line, style)


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "DECA placement next to a core"
    defs = element(svg, "defs")
    length = LAYOUT["arrow_length"]
    for name, sign in (("start", 1), ("end", -1)):
        tail = length * sign
        marker = element(defs, "marker", id=f"arrow-{name}", markerUnits="userSpaceOnUse",
                         orient="auto", refX=0, refY=0, markerWidth=length,
                         markerHeight=length, overflow="visible")
        element(marker, "polygon", points=f"0,0 {tail},{-length/2} {tail},{length/2}")
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    ax, ay, ar, ab = LAYOUT["accelerator"]
    ac = (ax + ar)/2
    rx, ry, rw, rh = LAYOUT["router"]
    cx = sum(LAYOUT["core"][::2])/2
    cy = sum(LAYOUT["core"][1::2])/2

    wires = group(svg, "connections")
    route(wires, (cx, LAYOUT["l2"][3]), (cx, LAYOUT["core"][1]))
    route(wires, (LAYOUT["l2"][2], ry), (LAYOUT["llc"][0], ry))
    route(wires, (rx, LAYOUT["uplink_top"]), (rx, ry))
    elbow, yread = LAYOUT["read_elbow"], LAYOUT["read_y"]
    route(wires, (LAYOUT["l2"][0], ry), (elbow, ry), (elbow, yread), (ar, yread), end=True)
    route(wires, (ac, ab), (ac, cy), (LAYOUT["core"][0], cy), start=True, end=True)

    acc = group(svg, "deca-accelerator")
    box(acc, LAYOUT["accelerator"])
    split = LAYOUT["divider"]
    route(acc, (ax, split), (ar, split))
    route(acc, (ac, split), (ac, ab))
    label(acc, 119.6, 104.7, "DECA", "heading")
    label(acc, 119.0, 132.5, "ACCELERATOR", "heading")
    label(acc, ac, 179.6, "DECA PE", "block")
    for x, title in (((ax+ac)/2, "Ctr"), ((ar+ac)/2, "TOut")):
        lines(acc, x + 0.3, 227.8, [title, "Regs"], 26.2, "register")

    for name, title, baseline in (("l2", "L2", 136), ("l1", "L1", 248),
                                  ("core", "CPU Core", 370)):
        block = group(svg, name)
        box(block, LAYOUT[name])
        label(block, cx, baseline, title, "block" if name == "core" else "cache")

    router = group(svg, "noc-router")
    element(router, "ellipse", cx=rx, cy=ry, rx=rw, ry=rh, fill=PALETTE["paper"],
            stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])
    lines(router, rx, 122, ["NoC", "Router"], 24, "note")
    llc = group(svg, "llc-slice")
    box(llc, LAYOUT["llc"])
    lines(llc, sum(LAYOUT["llc"][::2])/2 + 0.15, 138.9, "LLC SLICE", 30.62, "stacked")

    notes = group(svg, "interface-labels")
    lines(notes, 298.1, 91, ["DECA reads", "memory"], 25.15, "note")
    lines(notes, 238.4, 326, ["Core reads/writes DECA", "registers"], 25, "note")
    lines(notes, rx, 35, ["to other NoC tiles", "and memory"], 25.15, "note")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
