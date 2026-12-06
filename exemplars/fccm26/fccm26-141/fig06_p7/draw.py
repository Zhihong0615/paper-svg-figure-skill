"""Draw the visible crop of the Figure 6 latency chart in native SVG."""
from math import ceil, cos, log10, pi, sin
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000",
    "blue": "#166b9b", "ochre": "#c9941c", "orange": "#ba611a",
    "sky": "#68aed6", "yellow": "#dad157", "gray": "#999999",
    "green": "#1d6a37", "pale_blue": "#94c7e1", "brick": "#bb6155",
}
FONTS = {"serif": "Nimbus Roman", "annotation": 19.2, "title": 28.7, "math_title": 26.0, "tick": 18.0}
LAYOUT = dict(width=1026, height=356, top=20, left=81.5, right=1005.8,
              bottom=299.5, first_center=133.38, pitch=103.73, bar_width=83.0,
              decade=113.85, one_second_y=89.83, hatch_period=104/6)
# Top edges are measured in the supplied crop. Negative values indicate overflow.
# Each row specifies fill, texture, top edge, and the printed annotation.
BARS = [
    ("blue", "rising", -5, ""), ("ochre", "rising", -5, ""),
    ("orange", "rings", 60.15, "86.23×"), ("sky", "falling", 128.45, "21.66×"),
    ("yellow", "falling", 126.75, "22.42×"), ("gray", "falling", 89.0, "48.14×"),
    ("green", "stars", 280.95, "1.00×"), ("pale_blue", "", 276.23, "1.09×"),
    ("brick", "", 280.58, "0.021s"),
]


def node(parent, tag, **attrs):
    def fmt(v):
        return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): fmt(v) for k, v in attrs.items()})


def rect(g, x, y, w, h, **style):
    return node(g, "rect", x=x, y=y, width=w, height=h, **style)


def line(g, x, y, x2, y2, width=1, **style):
    return node(g, "line", x1=x, y1=y, x2=x2, y2=y2, stroke=PALETTE["ink"],
                stroke_width=width, **style)


def label(g, x, y, text, size, anchor="middle", **style):
    elem = node(g, "text", x=x, y=y, font_size=size, text_anchor=anchor, **style)
    elem.text = text
    return elem


def clipping(defs, name, x, y, w, h):
    rect(node(defs, "clipPath", id=name), x, y, w, h)
    return f"url(#{name})"


def texture(g, defs, kind, left, top, width, bottom, index):
    clip = clipping(defs, f"bar-clip-{index}", left, top, width, bottom-top)
    layer = node(g, "g", id=f"texture-{index}", clip_path=clip)
    period = LAYOUT["hatch_period"]
    if kind in ("rising", "falling"):
        direction = -1 if kind == "rising" else 1
        phase = 139.13 if direction == -1 else (277.98 + (1 if index == 5 else 0))
        for k in range(-30, 65):
            x = phase + k*period
            if max(x + direction*top, x + direction*bottom) >= left-2 and min(x + direction*top, x + direction*bottom) <= left+width+2:
                line(layer, x+direction*(top-2), top-2, x+direction*(bottom+2), bottom+2, 1.15)
    else:
        step = period/2
        for j in range(-1, ceil((bottom-69.1)/step)+1):
            y = 69.1 + j*step
            if y < top-3:
                continue
            origin = 303.95 + (j%2)*step/2
            for i in range(int((left-origin)/step)-1, ceil((left+width-origin)/step)+1):
                x = origin+i*step
                if kind == "rings":
                    node(layer, "circle", cx=x, cy=y, r=.92, fill="none", stroke="black", stroke_width=.98)
                else:
                    points = []
                    for n in range(10):
                        r = 3.1 if n%2 == 0 else 1.48
                        angle = n*pi/5 - pi/2
                        points.append(f"{x+r*cos(angle):.3f},{y+r*sin(angle):.3f}")
                    node(layer, "polygon", points=" ".join(points), fill="none", stroke="black", stroke_width=.8)
    # Subtle seams visible at the repeated hatch tile boundaries in the print.
    for x in range(104, 1006, 104):
        rect(layer, x, top, 1, bottom-top, fill="white", opacity=.16)
    for y in (86, 190, 294):
        rect(layer, left, y, width, 1, fill="white", opacity=.17)


def draw():
    p = LAYOUT
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(p["width"]),
                      height=str(p["height"]), viewBox=f'0 0 {p["width"]} {p["height"]}',
                      attrib={"font-family": FONTS["serif"]})
    defs = node(root, "defs")
    rect(root, 0, 0, p["width"], p["height"], fill=PALETTE["paper"])
    plot = node(root, "g", id="latency-bars", clip_path=clipping(defs, "plot-window", p["left"], p["top"], p["right"]-p["left"], p["bottom"]-p["top"]))
    axes = node(root, "g", id="axes-and-ticks")
    labels = node(root, "g", id="bar-annotations")
    bottom = p["bottom"]
    for i, (color, kind, top, caption) in enumerate(BARS):
        center = p["first_center"]+i*p["pitch"]
        w = p["bar_width"]
        left = center-w/2
        bar = node(plot, "g", id=f"bar-{i+1}-{color}")
        rect(bar, left, top, w, bottom-top, fill=PALETTE[color])
        if kind:
            texture(bar, defs, kind, left, top, w, bottom, i)
        rect(bar, left, top, w, bottom-top, fill="none", stroke="black", stroke_width=1.45)
        if i >= 6:
            node(bar, "circle", cx=center, cy=top, r=1.8, fill="#424242")
        line(axes, center, bottom, center, bottom+5, 1.1)
        if caption:
            label(labels, center-.25, top-4.95, caption, FONTS["annotation"])
    line(axes, p["left"], p["top"], p["left"], bottom+.5, 1.14)
    line(axes, p["left"], bottom, p["right"], bottom, 1.14)
    for decade in range(-2, 1):
        for n in range(1, 10):
            y = p["one_second_y"]-p["decade"]*(decade+log10(n))
            if p["top"] <= y < bottom:
                major = n == 1
                line(axes, p["left"]-(5.2 if major else 3), y, p["left"], y, 1.12 if major else .88)
                if major:
                    label(axes, 64.8 if decade==0 else 55.0, y+6.4, "10", FONTS["tick"], "end")
                    label(axes, 71, y+.4, str(decade).replace("-", "−"), 13.5, "end")
    titles = node(root, "g", id="axis-titles")
    # Prose and math runs have distinct spacing in the printed axis title.
    title_runs = [
        ("Registration", 390.3, "title"), ("Step", 536.4, "title"),
        ("(TX", 593.3, "math_title"), ("+", 642.5, "math_title"),
        ("MI)", 663.5, "math_title"),
    ]
    for word, x, style in title_runs:
        label(titles, x, 328.25, word, FONTS[style], "start")
    side = node(titles, "g", clip_path=clipping(defs, "left-title-window", 20, 20, 13, 207))
    label(side, 0, 0, "Execution Time", 27.9, "start", transform="translate(29.4 200.3) rotate(-90)")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
