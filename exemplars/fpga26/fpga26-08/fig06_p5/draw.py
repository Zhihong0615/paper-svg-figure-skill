"""Render the behavior and dataflow implementation of the Figure 6 delay generator."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "panel": "#F2F2F2",
    "token": "#68EAD3", "empty": "#CCCCCC", "fork": "#E69087", "init": "#66E8D1",
}
FONTS = {"labels": "DejaVu Sans", "titles": "Nimbus Roman", "init": "DejaVu Serif"}
LAYOUT = {
    "canvas": (1015, 433), "generator": (100.6, 100.2, 191.9, 90.3, 6.4),
    "circuit": (448.5, 143.2, 545.6, 155.9, 5.2),
    "input_tokens": (32.43, 32.9), "output_tokens": (118.25, 209.4),
    "row_pitch": 36.54, "column_pitch": 59.04, "output_end": 351.3,
    "stage_pairs": [(479.27, 558.02), (617.75, 696.47), (844.48, 923.24)],
    "block_width": 27.55, "block_top": 160.0, "block_height": 123.67,
}
INPUT = (3, 2, 1, 0)
HISTORIES = [(3, 2, 1, 0), (2, 1, 0, "X"), (1, 0, "X", "X")]


def add(parent, tag, **properties):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): str(v) for k, v in properties.items()
    })


def group(parent, name):
    return add(parent, "g", id=name)


def label(parent, value, x, y, size, family="labels", **style):
    add(parent, "text", x=x, y=y, font_size=size, font_family=FONTS[family],
        text_anchor="middle", **style).text = str(value)


def enclosure(parent, bounds):
    x, y, w, h, r = bounds
    add(parent, "rect", x=x, y=y, width=w, height=h, rx=r, fill=PALETTE["panel"],
        stroke=PALETTE["ink"], stroke_width=1.15, stroke_dasharray="1.5 1")


def arrow(parent, points, weight=2.6, length=9, half=3.65):
    """Use a recessed arrowhead on the final horizontal or vertical segment."""
    x, y = points[-1]
    dx, dy = x-points[-2][0], y-points[-2][1]
    dist = (dx*dx + dy*dy)**0.5
    ux, uy = dx/dist, dy/dist

    def at(back, side):
        return x-back*ux-side*uy, y-back*uy+side*ux

    def coords(vertices):
        return " ".join(f"{a:.3f},{b:.3f}" for a, b in vertices)

    add(parent, "polyline", points=coords([*points[:-1], at(length*.80, 0)]),
        fill="none", stroke=PALETTE["ink"], stroke_width=weight)
    add(parent, "polygon", points=coords([(x,y), at(length, half),
                                         at(length*.84, 0), at(length, -half)]))


def token_column(parent, name, x, y, sequence):
    column = group(parent, name)
    for i, value in enumerate(sequence):
        cy = y+i*LAYOUT["row_pitch"]
        empty = value == "X"
        add(column, "ellipse", cx=x, cy=cy, rx=11.8, ry=11.45,
            fill=PALETTE["empty" if empty else "token"], stroke=PALETTE["ink"],
            stroke_width=1.22)
        label(column, value, x, cy+(8.2 if empty else 6.65), 23 if empty else 18.3)


def behavior(root):
    panel = group(root, "behavior")
    token_column(panel, "incoming-tokens", *LAYOUT["input_tokens"], INPUT)
    arrow(panel, [(53.25,22.6), (53.25,140.9), (97.5,140.9)], 2.95, 10.5, 4.1)
    x, y = LAYOUT["output_tokens"]
    for i, seq in enumerate(HISTORIES):
        cx = x+i*LAYOUT["column_pitch"]
        token_column(panel, f"history-{i}", cx, y, seq)
        arrow(panel, [(cx+26.58,190.4), (cx+26.58,LAYOUT["output_end"])], 3.0, 10.5, 4.1)
    enclosure(panel, LAYOUT["generator"])
    italic_label(panel, "Delay", 157.86, 138.77, 24.6, 24.19)
    italic_label(panel, "Generator", 130.09, 169.77, 24.83, 24.22)
    caption(panel, "(a)", "Behavior", 65.56, 109.75)


def italic_label(parent, value, x, y, width_size, size):
    # An explicit shear keeps the lettering stable on systems with only the
    # upright DejaVu Sans face. Both dimensions are in canvas pixels per em.
    add(parent, "text", x=0, y=0, font_family=FONTS["labels"], font_size=size,
        transform=f"translate({x} {y}) skewX(-12.5) scale({width_size/size} 1)").text = value


def caption(parent, prefix, title, left, word_left):
    caption_group = group(parent, "caption-" + title.lower())
    for s, x, y, size, scale in [(prefix, left, 405.7, 34.3, .92),
                                  (title, word_left, 404.8, 30.6, 1.179)]:
        add(caption_group, "text", x=0, y=0, font_family=FONTS["titles"],
            font_size=size, font_weight="bold",
            transform=f"translate({x} {y}) scale({scale} 1)").text = s


def implementation(root):
    panel = group(root, "implementation")
    enclosure(panel, LAYOUT["circuit"])
    stages = LAYOUT["stage_pairs"]
    italic_label(panel, "Input", 357.55, 229.0, 22.36, 21.96)
    arrow(panel, [(424.3,221.9), (478.35,221.9)])
    w = LAYOUT["block_width"]
    for i, (fork, init) in enumerate(stages):
        stage = group(panel, f"delay-stage-{i+1}")
        arrow(stage, [(fork+w,195.9), (init-1.9,195.9)])
        tap = fork+w+26.0
        arrow(stage, [(fork+w,248.38), (tap,248.38), (tap,320.0)])
        if i == len(stages)-1:
            tap = init+w+25.35
            arrow(stage, [(init+w,219.8), (tap,219.8), (tap,320.0)])
        else:
            dest = 755.3 if i == len(stages)-2 else stages[i+1][0]-.8
            arrow(stage, [(init+w,221.9), (dest,221.9)])
        for value, x in [("FORK",fork), ("INIT",init)]:
            block = group(stage, f"{value.lower()}-{i+1}")
            add(block, "rect", x=x, y=LAYOUT["block_top"], width=w,
                height=LAYOUT["block_height"], fill=PALETTE[value.lower()],
                stroke=PALETTE["ink"], stroke_width=2.55, stroke_linejoin="round")
            label(block, value, 0, 6.65, 18.25, "init" if value=="INIT" else "labels",
                  transform=f"translate({x+w/2} 222.4) rotate(-90)")
    label(panel, "...", 782.7, 223.1, 24)
    arrow(panel, [(813.6,221.9), (843.55,221.9)])
    italic_label(panel, "Delayed tokens at the output", 597.73, 346.75, 22.1, 21.41)
    caption(panel, "(b)", "Implementation", 528.83, 575.39)


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    add(svg, "title").text = "Delay generator behavior and implementation"
    add(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    behavior(svg)
    implementation(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
