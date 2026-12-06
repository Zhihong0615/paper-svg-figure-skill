"""Draw the layer-overlapped GraphLeap schedule with editable SVG elements."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000",
    "memory": ("#d5e7d4", "#84b56a"),
    "boundary": ("#e6d0de", "#c18cae"),
    "graph": ("#ffe6cc", "#dba51d"),
    "feature": ("#d9e7fb", "#7394c2"),
}
FONTS = {"sans": "Liberation Sans", "math": "DejaVu Math TeX Gyre",
         "variable": "Liberation Serif"}
LAYOUT = {
    "width": 1014, "height": 436, "radius": 12.6,
    "rows": [(103.35, 84.35), (209.8, 84.4), (314.45, 84.45)],
    "separators": [215.65, 413.05, 615.4, 836.15],
    # Left edge, memory width, compute width, heading start.
    "columns": [(26.2, 173.9, 173.9, 65.8), (236.7, 162, 157.7, 274),
                (433.95, 162, 157.9, 449.2), (636.35, 181.6, 181.6, 651.2),
                (855.4, 124, 124, 842)],
}


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(g, x, y, value, size=16.0, family="sans", italic=False, center=False):
    node = add(g, "text", x=x, y=y, font_family=FONTS[family], font_size=size,
               text_anchor="middle" if center else "start")
    if italic:
        node.set("font-style", "italic")
    node.text = value
    return node


def formula(g, x, y, symbol, offset=0):
    """Typeset a variable with a layer argument and optional look-ahead."""
    scale = {"W": 1.1, "X": 1.14, "G": 1.05, "b": 0.87}[symbol]
    variable = add(g, "g", transform=f"translate({x} {y}) scale({scale} 1)")
    label(variable, 0, 0, symbol, 20.6, "variable", italic=True)
    arg = x + {"W": 19.3, "b": 7.4, "G": 14.7, "X": 14.8}[symbol]
    opening = arg + (1.7 if symbol == "W" else 0.8)
    label(g, opening, y, "(", 20.6, "variable")
    script_l(g, arg + 6.3, y, 18.8)
    if offset:
        plus(g, arg + 28.1, y - 5.3, 12.2)
        label(g, arg + 39.7, y, str(offset), 20.6, "variable")
    label(g, arg + (49.3 if offset else 16.1), y, ")", 20.6, "variable")


def script_l(g, x, y, size):
    glyph = add(g, "g", transform=f"translate({x} {y}) skewX(-12)")
    label(glyph, 0, 0, "ℓ", size, "math")


def plus(g, cx, cy, width):
    h = width / 2
    add(g, "path", d=f"M{cx-h} {cy}h{width} M{cx} {cy-h}v{width}",
        stroke=PALETTE["ink"], stroke_width=0.85)


def update_arrow(g, x, y):
    add(g, "path", d=f"M{x} {y}h16 M{x+12} {y-4}q1 3 4 4q-3 1 -4 4",
        fill="none", stroke=PALETTE["ink"], stroke_width=0.85)


def box(stage, name, role, left, width, row):
    y, h = LAYOUT["rows"][row]
    g = add(stage, "g", id=name)
    fill, edge = PALETTE[role]
    add(g, "rect", x=left, y=y, width=width, height=h, rx=LAYOUT["radius"],
        fill=fill, stroke=edge, stroke_width=1)
    return g


def draw_stage(root, i, col):
    left, wide, narrow, title = col
    c = left + wide / 2
    stage = add(root, "g", id=["initial", "layer", "layer-plus-one", "layer-plus-two", "output"][i])
    heading = ["Initial Setup", "Stage", "Stage", "Stage", "Output Stage"][i]
    label(stage, title, 74, heading, 18.1)
    if 0 < i < 4:
        script_l(stage, title+50.8, 74, 20.4)
        if i > 1:
            plus(stage, title+74.3, 68.2, 14.3)
            label(stage, title+87, 74, str(i-1), 21.5, "variable")
    mem = box(stage, f"memory-{i}", "memory", left, wide, 0)
    compute = box(stage, f"compute-{i}", "boundary" if i in (0,4) else "graph", left, narrow, 1)
    if i == 0:
        label(mem, c, 141, "Image Fetch and", center=True)
        formula(mem, 41, 160.4, "W")
        label(mem, 82, 160.2, ",", 16.0)
        formula(mem, 87.5, 160.4, "b")
        label(mem, 125, 160.2, "Prefetch")
        label(compute, c, 246.2, "Conv Stem, BN and", 17.0, center=True)
        label(compute, c, 268.2, "GELU", 17.0, center=True)
    elif i == 4:
        for g, y, value in [(mem,141,"Write back"), (mem,160.5,"output logits"),
                            (compute,247,"Global Average"), (compute,268,"Pooling")]:
            label(g, c if g is mem else c-2, y, value, center=True)
    else:
        start = c - 73
        label(mem, start, 141, "Prefetch")
        formula(mem, start+63.2, 140.6, "W", i)
        label(mem, start+140.5, 141, ",")
        formula(mem, c-32.5, 160.4, "b", i)
        build_x = [255.5,457.7,650.8][i-1]
        label(compute, build_x, 247, "Build")
        formula(compute, build_x+39.7, 246.7, "G", i-1)
        if i == 2:
            label(compute, 477.2, 267.8, "from")
        else:
            label(compute, [338,0,767][i-1], 247, "from")
        formula(compute, [296.4,514.5,691.8][i-1], 267.1, "X", max(0, i-2))
        if i > 1:
            upd = box(stage, f"update-{i}", "feature", left, narrow, 2)
            label(upd, left+narrow/2, 352.1, "Update", center=True)
            x = 443 if i == 2 else 643
            formula(upd, x, 371.4, "X", i-2)
            update_arrow(upd, 488 if i == 2 else 721, 366.4)
            formula(upd, 512 if i == 2 else 745, 371.4, "X", i-1)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}", fill=PALETTE["ink"])
    add(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    time = add(root, "g", id="time-axis")
    label(time, 20.4, 34, "Time (t)", 18.1)
    add(time, "line", x1=104, y1=25.63, x2=989, y2=25.63, stroke=PALETTE["ink"])
    for x, direction in [(99.4,1),(993.6,-1)]:
        add(time, "path", transform=f"translate({x} 25.63) scale({direction} 1)",
            d="M0 0 L10 -4.7 L7.2 0 L10 4.7 Z")
    borders = add(root, "g", id="stage-dividers")
    for x in LAYOUT["separators"]:
        add(borders, "line", x1=x, x2=x, y1=101.2, y2=415.2, stroke=PALETTE["ink"], stroke_width=2)
    for i, col in enumerate(LAYOUT["columns"]):
        draw_stage(root, i, col)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
