"""Draw Figure 4 at the reference pixel scale using editable SVG primitives."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "stage": "#F5F5F5",
    "stage_edge": "#666666", "stage_label": "#333333",
    "unit": "#FFF1CC", "unit_edge": "#D5B556",
}
FONTS = {"sans": "Liberation Sans", "math": "DejaVu Serif",
         "serif": "Liberation Serif", "math_italic": "DejaVu Math TeX Gyre"}
LAYOUT = {
    "canvas": (1006, 384), "pre": (102.0, 142.1, 140.6, 80.3),
    "post": (744.3, 142.1, 160.7, 80.3),
    "unit_x": 327.4, "unit_y": (21.7, 222.3), "unit_size": (336.2, 120.5),
    "head_length": 21.4, "head_width": 14.3, "wire_width": 3.0,
    "bypass": "M206.2 221.4 C220.3 342.6 377.1 361.9 504 361.9 C596.5 360.05 781.6 356.24 783.6 240",
}
# Offsets from the left edge of each Horner block. All terms stay live text.
FORMULA = [
    [(13, "P", "var"), (30.5, "(", ""), (40, "x", "var"), (53, ")", ""),
     (68, "=", ""), (93.5, "a", "var"), (107.2, "0", "sub"),
     (120.5, "+", ""), (145, "x", "var"), (158.5, "(", ""), (168, "a", "var"),
     (181, "1", "sub"), (195.5, "+", ""), (219.5, "x", "var"),
     (232.5, "(", ""), (242, "a", "var"), (255.5, "2", "sub"), (269, "+", ""),
     (294, "·", "dot"), (304.5, "·", "dot"), (315, "·", "dot")],
    [(85.5, "+", ""), (104, "x", "var"), (117, "(", ""), (127, "a", "var"),
     (140, "n", "subvar"), (150, "−", "sub"), (163.5, "1", "sub"),
     (177, "+", ""), (201, "x", "var"), (214.5, "a", "var"), (228, "n", "subvar"),
     (238.5, ")", ""), (247.5, ")", ""), (256.5, ")", "")]
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def label(parent, x, y, value, *, size=26.05, bold=False, family="sans",
          anchor="middle", fill="ink", italic=False):
    node = element(parent, "text", x=x, y=y, font_family=FONTS[family],
                   font_size=size, text_anchor=anchor, fill=PALETTE[fill],
                   font_weight="bold" if bold else "normal",
                   font_style="italic" if italic else "normal")
    node.text = value


def box(parent, bounds, radius, color):
    x, y, w, h = bounds
    element(parent, "rect", x=x, y=y, width=w, height=h, rx=radius,
            fill=PALETTE[color], stroke=PALETTE[color+"_edge"], stroke_width=2)


def arrow(parent, name, start, tip, curve=None):
    g = group(parent, name)
    x, y = tip
    dx, dy = x-start[0], y-start[1]
    length = hypot(dx, dy)
    ux, uy = dx/length, dy/length
    bx, by = x-ux*LAYOUT["head_length"], y-uy*LAYOUT["head_length"]
    half = LAYOUT["head_width"]/2
    element(g, "path", d=curve or f"M{start[0]} {start[1]} L{bx+ux} {by+uy}",
            fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["wire_width"])
    element(g, "polygon", points=f"{x},{y} {bx-uy*half},{by+ux*half} {bx+uy*half},{by-ux*half}")


def horner(parent, index, y):
    x = LAYOUT["unit_x"]
    w, h = LAYOUT["unit_size"]
    g = group(parent, f"horner-{index}", transform=f"translate({x} {y})")
    box(g, (0, 0, w, h), 17.8, "unit")
    label(g, w/2-1, 39.4, "Horner Unit (II=1)", bold=True)
    formula = group(g, f"polynomial-{index}")
    for row, baseline in zip(FORMULA, (71.2, 101.6)):
        for left, token, role in row:
            sub = role.startswith("sub")
            italic = role.endswith("var")
            family = "serif" if italic else "math"
            size = 15.5 if sub else 23.5
            dx, dy = (-0.7, 3) if sub else (0, 0)
            if token == "P":
                token, family, italic, size, dx = "𝑃", "math_italic", False, 23, -1
            elif token == "x":
                dx = 1
            elif token in "()":
                family, size = "serif", 26.5
            elif role == "dot":
                dx, dy = -0.6, 6
            elif token in "+=":
                family, size, dy = "math", 23.5, 0.7
            label(formula, left+dx, baseline+dy, token, anchor="start",
                  size=size, family=family, italic=italic)


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    g = group(svg, "polynomial-streams")
    for name, start, tip in [
        ("upper-input", (242,160.9), (327.2,79.9)),
        ("middle-input", (242,181.2), (323.2,181.2)),
        ("lower-input", (242,201.1), (327.2,282.1)),
        ("upper-result", (663.3,81.1), (744.3,162.0)),
        ("middle-result", (663.1,181.2), (744.4,181.2)),
        ("lower-result", (663.4,281.3), (744.3,200.4))]:
        arrow(g, name, start, tip)
    for name, value in [("pre", "Pre-Calc"), ("post", "Post-Calc")]:
        stage = group(svg, name+"-calculation")
        bounds = LAYOUT[name]
        box(stage, bounds, 12.1, "stage")
        label(stage, bounds[0]+bounds[2]/2-.6, 191.1, value, bold=True, fill="stage_label")
    for i, y in enumerate(LAYOUT["unit_y"]):
        horner(svg, i+1, y)
    repeat = group(svg, "omitted-units")
    for y in (165.2, 181.3, 197.4):
        element(repeat, "rect", x=480.4, y=y, width=4.1, height=4.1)
    ports = group(svg, "external-and-bypass-signals")
    arrow(ports, "input", (20.7,181.2), (102.3,181.2))
    arrow(ports, "output", (904.1,180.8), (985.7,181.2))
    arrow(ports, "input-forwarding", (783.6,241.4), (783.6,220), LAYOUT["bypass"])
    captions = group(svg, "signal-labels")
    for x, y, lines in [(60.8,159.1,("x & μ",)), (221.2,322,("x & μ",)),
                        (235.5,75,("x & coefficient","index")),
                        (733.3,65.1,("polynomial","results")),
                        (913.9,95.1,("Rys roots &","weights"))]:
        for i, line in enumerate(lines):
            label(captions, x, y+i*32.1, line)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
