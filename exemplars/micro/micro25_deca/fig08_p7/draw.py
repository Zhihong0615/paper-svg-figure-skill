"""Rebuild the two CPU listings in the supplied paper crop using SVG text."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import ceil

PALETTE = {"paper": "#FFFFFF", "ink": "#000000", "store": "#FF0000", "tepl": "#0000FF"}
FONTS = {
    "serif": "Liberation Serif", "roman": "Nimbus Roman", "book": "DejaVu Serif",
    "math": "DejaVu Math TeX Gyre", "sans": "Liberation Sans", "lato": "Lato",
    "inter": "Inter", "dejavu": "DejaVu Sans", "mono": "DejaVu Sans Mono",
    "typewriter": "Liberation Mono",
}
LAYOUT = {
    "width": 899, "height": 489, "leading": 41.5, "pitch": 16.6,
    # Number origin, code origin, first baseline, right edge, upper/lower rule extents
    "memory-mapped": (32.5, 89.2, 70, 473.5, (26.40, 28), (468, 468.94)),
    "isa-extension": (480.1, 536.8, 64, 879, (20.40, 22.06), (379.06, 380.74)),
}
LISTINGS = {
    "memory-mapped": ["dots", "store1", "fence", "load-prev", "compute", "store2",
                      "fence", "load-current", "compute", "dots"],
    "isa-extension": ["dots", "tepl-prev", "compute", "tepl-current", "compute",
                      "tepl-next", "compute", "dots"],
}

# Optical metrics reproduce the source's typewriter pitch and math optical sizes.
# Each entry gives font key, x/y bearings, size, horizontal scale and stroke width.
GLYPHS = {
    "line": {
        "1": ('serif', -0.341, -0.125, 29.81, 1.07563, 0),
        "2": ('math', -0.059, -0.625, 27.285, 0.92128, 0),
        "3": ('roman', 0.286, -0.368, 29.584, 1.02919, 0.188),
        "4": ('math', 0.056, -0.625, 26.961, 0.95121, 0),
        "5": ('book', 0.4, -0.091, 27.184, 0.84448, 0.094),
        "6": ('roman', 0.504, -0.544, 28.696, 0.98061, 0.031),
        "7": ('math', -0.338, 0.25, 27.721, 0.87697, 0),
        "8": ('roman', -0.069, -1.109, 28.978, 1.0658, 0.062),
        "9": ('roman', 0.909, -0.839, 28.571, 1.01088, 0.094),
        "0": ('serif', 0.408, -0.523, 30.206, 0.96517, 0.125),
    },
    "code": {
        "D": ('lato', 0.142, 0.0, 28.826, 0.75151, 0),
        "E": ('sans', -0.077, 0.25, 30.593, 0.76111, 0.125),
        "C": ('dejavu', 0.058, -0.042, 28.095, 0.77278, 0),
        "A": ('inter', 0.612, -0.375, 25.949, 0.89582, 0),
        "S": ('lato', 0.979, 0.244, 29.061, 0.98892, 0),
        "T": ('sans', 0.293, -0.0, 30.182, 0.8586, 0),
        "M": ('mono', -0.035, -0.188, 25.999, 1.09089, 0),
        "F": ('mono', -0.171, 0.0, 28.464, 0.91207, 0),
        "e": ('mono', 0.003, -0.095, 28.074, 0.95967, 0),
        "n": ('inter', 0.32, 0.062, 28.072, 0.98185, 0),
        "c": ('lato', 1.049, 0.0, 30.0, 1.06061, 0),
        "R": ('typewriter', -0.219, -0.388, 30.83, 0.90489, 0),
        "g": ('lato', 0.526, 0.342, 30.777, 0.9351, 0),
        "L": ('sans', -0.472, -0.125, 29.434, 0.94303, 0),
        "o": ('inter', -0.2, -0.028, 27.988, 0.99272, 0),
        "a": ('inter', 0.208, 0.081, 28.332, 1.02203, 0),
        "d": ('dejavu', -0.446, -0.048, 27.855, 0.95836, 0),
        "m": ('sans', -0.368, 0.0, 29.089, 0.68893, 0.188),
        "p": ('inter', -0.508, 0.085, 28.156, 0.95618, 0),
        "P": ('typewriter', -0.737, -1.562, 29.241, 0.98104, 0),
    },
    "math": {
        "l": ('roman', 0.878, 0.118, 25.286, 1.10462, 0.237),
        "d": ('roman', 0.515, -0.065, 25.179, 1.1506, 0.062),
        "r": ('roman', 0.41, 0.062, 24.906, 1.12923, 0.088),
        "i": ('serif', -1.266, 0.062, 23.379, 1.29176, 0),
        "−": ('roman', 0.674, -1.734, 18.75, 1.27484, 0.125),
        "+": ('roman', 0.243, 0.25, 25.798, 0.98704, 0),
    },
    "index": {
        "1": ('serif', -0.444, -0.312, 22.07, 1.12503, 0),
        "2": ('book', -0.046, -0.125, 20.497, 0.90474, 0),
    },
    "caption": {
        "F": ('serif', 0.574, -0.075, 36.941, 0.96178, 0),
        "i": ('roman', 1.204, -0.125, 35.47, 1.02139, 0),
        "g": ('serif', 0.022, 0.353, 36.639, 1.0407, 0),
        "u": ('roman', -0.531, -0.246, 34.585, 1.16888, 0),
        "r": ('book', 0.482, 0.0, 30.434, 0.9602, 0),
        "e": ('roman', -0.684, -0.301, 34.103, 1.15236, 0.219),
        "9": ('roman', 1.431, 0.208, 33.539, 1.1123, 0),
        ":": ('serif', -0.494, -0.414, 33.827, 0.94283, 0),
        "C": ('roman', 0.487, -0.287, 34.889, 1.0553, 0),
        "P": ('roman', 0.54, 0.362, 36.368, 1.00578, 0),
        "U": ('serif', 0.156, 0.19, 37.333, 1.0846, 0),
        "p": ('serif', 1.098, 0.491, 35.903, 1.04881, 0),
        "s": ('book', 2.134, -0.014, 31.145, 0.76395, 0),
        "d": ('roman', 0.424, -0.091, 37.11, 1.02531, 0),
        "o": ('book', -0.274, -0.014, 31.145, 0.98974, 0),
        "c": ('roman', 0.026, -0.183, 34.464, 1.06229, 0.125),
    },
}


# Nominal styles for additional letters when adapting this listing.
DEFAULT_GLYPHS = {
    "code": ("mono", 0, 0, 28, 1, 0),
    "index": ("serif", 0, 0, 23, 1, 0),
    "math": ("roman", 0, 0, 25, 1, 0),
    "line": ("roman", 0, 0, 30, 1, 0),
    "caption": ("roman", 0, 0, 36, 1, 0),
}


def element(parent, tag, **attributes):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attributes.items()})


def word(parent, role, value, x, y, offsets=None, color="ink"):
    group = element(parent, "g", aria_label=value, fill=PALETTE[color])
    if offsets is None:
        offsets = [i * LAYOUT["pitch"] for i in range(len(value))]
    for ch, offset in zip(value, offsets):
        font, dx, dy, size, scale, stroke = GLYPHS[role].get(ch, DEFAULT_GLYPHS[role])
        transform = f"translate({x+dx+offset:.3f} {y+dy:.3f}) scale({scale} 1)"
        text = element(group, "text", font_family=FONTS[font], font_size=size, transform=transform)
        if stroke:
            text.set("stroke", PALETTE[color])
            text.set("stroke-width", str(stroke))
        if role == "math" and ch.isalpha():
            text.set("font-style", "italic")
        if role == "caption":
            text.set("font-weight", "bold")
        text.text = ch


def register(row, x, y, number):
    word(row, "code", "TReg", x, y)
    word(row, "index", number, x+66.8, y+5)


def indexed(row, symbol, which, x, y):
    word(row, "code", symbol, x, y)
    sub = x + 18.4
    word(row, "math", "i", sub, y+5)
    if which != "current":
        sign = "−" if which == "prev" else "+"
        gap = 10.2 if which == "prev" else 8.2
        word(row, "math", sign, sub+gap-.9, y+5)
        word(row, "index", "1", sub+gap+15.35, y+5)


def arrow(row, x, y):
    # The assignment glyph has a narrow, open head.
    element(row, "path", d=f"M{x+30} {y}h-28.5 m5.0 -6.1 l-6.0 6.1 6 6.1",
            fill="none", stroke=PALETTE["ink"], stroke_width=1.85)


def instruction(row, kind, x, y):
    if kind == "dots":
        for i in range(12):
            element(row, "circle", cx=x+8.15+i*LAYOUT["pitch"], cy=y-1.7, r=2.02)
    elif kind == "fence":
        word(row, "code", "Fence", x, y, color="store")
    elif kind.startswith("store"):
        word(row, "code", "DECA", x, y)
        word(row, "math", "ldr", x+66.8, y+5, [0, 10, 26])
        word(row, "index", kind[-1], x+106.7, y+5)
        arrow(row, x+145.6, y-8.55)
        word(row, "code", "ST", x+193.6, y, color="store")
        indexed(row, "M", "current" if kind=="store1" else "next", x+243.4, y)
    else:
        compute = kind == "compute"
        tepl = kind.startswith("tepl")
        register(row, x, y, "2" if compute else "1")
        arrow(row, x+98.85, y-8.55)
        opcode = "TComp" if compute else "TEPL" if tepl else "TLoad"
        word(row, "code", opcode, x+147.85, y, color="tepl" if tepl else "ink")
        operand = x+147.85+(len(opcode)+1)*LAYOUT["pitch"]
        if compute:
            register(row, operand-.55, y, "1")
        else:
            indexed(row, "M" if tepl else "T", kind.split("-")[1], operand-(.85 if tepl else 0), y)


def listing(svg, name):
    nx, x, first, right, top, bottom = LAYOUT[name]
    panel = element(svg, "g", id=name)
    for a,b in (top,bottom):
        element(panel, "rect", x=x, y=a, width=right-x, height=b-a)
    for i,kind in enumerate(LISTINGS[name]):
        y = first+i*LAYOUT["leading"]
        row = element(panel, "g", id=f"{name}-line-{i+1}-{kind}")
        number = str(i+1)
        word(row, "line", number, nx-(len(number)-1)*15, y,
             [15*j for j in range(len(number))])
        instruction(row, kind, x, ceil(y-0.5) if kind!="dots" else y)


def main():
    w,h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "CPU pseudocode for memory-mapped and ISA-based DECA invocation"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    for name in LISTINGS:
        listing(svg, name)
    caption = element(svg, "g", id="visible-figure-9-caption")
    for s,x,offsets in [("Figure",478,[0,21,33,54,76,93]),("9:",602,[0,21]),
                        ("CPU",645,[0,28,52]),("pseudoc",740,[0,22,39.75,57.75,80,102,123])]:
        word(caption, "caption", s, x, 449, offsets)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
