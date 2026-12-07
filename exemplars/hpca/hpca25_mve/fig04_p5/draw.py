"""Draw the row-pointer, logical-register, and flattened SIMD views of h2v2."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000",
    # Pointer, outline, source pixel 0, logical pixel 0, pixel 1.
    "blue": ("#192b4e", "#002060", "#b4c7e7", "#dae3f3", "#8eaadc"),
    "gold": ("#5a4405", "#7e6000", "#ffe699", "#fff2cc", "#ffd966"),
    "green": ("#283e1a", "#375722", "#c4e0b4", "#c4e0b4", "#a9d18e"),
}
FONTS = {"sans": "Liberation Sans", "cell": 28, "label": 25.3}
LAYOUT = {
    "canvas": (1045, 460), "cell": 45.9, "source_x": 222.35,
    "pointer_x": 132.9, "pointer_width": 54.4,
    "lane_start": 20.9, "lane_width": 41.81, "lane_height": 41.64,
    "annotation_crop_y": 20,
}
# Family, source top, rear plane origin, front plane origin.
ROWS = [
    ("blue", 39.1, (651.2, 132.1), (611.9, 172.45)),
    ("gold", 94.1, (790.5, 131.95), (750.75, 172.2)),
    ("green", 148, (928.05, 132.6), (888.65, 172.55)),
]
LANE_PATTERN = (0, 0, 1, 1) * 2


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): str(round(v, 4) if isinstance(v, float) else v)
        for k, v in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, fill, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=fill, **attrs)


def path(parent, d, **attrs):
    return element(parent, "path", d=d, **attrs)


def label(parent, x, baseline, value, size=None, anchor="middle", **style):
    node = element(parent, "text", x=x, y=baseline, font_family=FONTS["sans"],
                   font_size=size or FONTS["label"], text_anchor=anchor, **style)
    node.text = value


def cell(parent, x, y, w, h, value, fill, outline, dx=0, dy=0, size=None):
    rect(parent, x, y, w, h, fill, stroke=outline, stroke_width=1.5)
    label(parent, x+w/2+dx, y+h/2+9.5+dy, f"[{value}]", size or FONTS["cell"])


def source_rows(root):
    g = group(root, "source-rows")
    for row, (family, y, _, _) in enumerate(ROWS):
        pointer, outline, first, _, second = PALETTE[family]
        part = group(g, f"source-row-{row}")
        w = LAYOUT["cell"]
        x = LAYOUT["pointer_x"]
        rect(part, x, y-.5, LAYOUT["pointer_width"], w+1.3, pointer)
        label(part, 160.15, y+(31.75 if row == 2 else 32.5), f"P[{row}]", 25.5, fill=PALETTE["paper"])
        cy = y+w/2
        path(part, f"M187.4 {cy} h28", stroke="black", stroke_width=1.5,
             stroke_dasharray="4.2 1.6")
        path(part, f"M214 {cy-4.3} l8.4 4.3 -8.4 4.3 Z")
        for col, fill in enumerate((first, second)):
            cell(part, LAYOUT["source_x"]+col*w, y, w, w, 2*row+col, fill, outline,
                 dx=(-.85, .25)[col], dy=-.75, size=27.8)
    for x, side in [(118.7, 1), (329.4, -1)]:
        path(g, f"M{x+side*8} 40 Q{x} 40 {x} 41 V193 Q{x} 194 {x+side*8} 194",
             fill="none", stroke="black", stroke_width=2)
    label(g, 0, 0, "Row Pointers", transform="translate(107 116) rotate(-90)")
    label(g, 367.6, 127, "Rows")


def dimension_arrows(parent):
    # Filled, tapered circular arrows with broad triangular heads.
    path(parent, "M0 32 C0 13 12 0 28 0 C43 -1 53 10 56 22.5 "
             "L61 22.5 52 32 42 22.5 47 22.5 C43 8 35 2 28 1.5 "
             "C18 3 9 15 9 32 Z",
             transform="translate(664.8 101)")
    path(parent, "M854.3 132 C855.3 114 876 102 905 102 C930 102 947 110 955 124.5 "
         "H960.3 L952.3 132.8 942 124.5 H947.5 C939.5 110.5 919 103.4 905 103.3 "
         "C885 104 865 115 862.7 132 Z")
    path(parent, "M612 190 C594 190 580 202 580.4 219 C580 234 589 245 603 248 "
         "L603 253 613 243 603 233.5 603 238.5 C590 235 582 227 582 219 "
         "C584 208 596 199 612 199 Z")
    path(parent, "M681 267 C695 282 717 282 729 269 C739 257 739 241 731 228 "
         "L735 224 723 223 723.5 236 726.5 232 C734 247 734 259 726 267 "
         "C716 277 698 273 687 262 Z")


def logical_register(root):
    g = group(root, "logical-register")
    dimension_arrows(group(g, "dimension-arrows"))
    w = LAYOUT["cell"]
    for row, (family, _, rear, front) in enumerate(ROWS):
        _, outline, _, first, second = PALETTE[family]
        for name, (x, y) in [("rear", rear), ("front", front)]:
            plane = group(g, f"{family}-{name}-plane")
            for r, fill in enumerate((first, second)):
                for c in range(2):
                    cell(plane, x+c*w, y+r*w, w, w, 2*row+r, fill, outline,
                         dx=(-.65, .75)[r], dy=(.2-c if r == 0 else -.75)
                         - (.4 if row == 2 else 0), size=28.25)
    notes = group(g, "dimension-labels")
    notes.set("clip-path", "url(#visible-annotations)")
    for x, y, lines in [
        (538, 84, ("Dimension", "Count = 4")),
        (695, 28.2, ("DIM0:", "Length = 2", "Stride = 0")),
        (510, 191, ("DIM1:", "Length = 2", "Stride = 1")),
        (910.5, 30.5, ("DIM3:", "Length = 3", "Random Stride")),
    ]:
        for i, value in enumerate(lines):
            style = {"font_weight":"bold"} if value.startswith("DIM") else {"font_style":"italic"}
            label(notes, x-.2, y+30.4*i, value, **style)
    label(notes, 557, 306, "DIM2:", anchor="start", font_weight="bold")
    label(notes, 632.8, 306, "Length = 2, Stride = 0", anchor="start", font_style="italic")


def physical_register(root):
    g = group(root, "physical-register")
    label(g, 48.4, 320.1, "(c)", 28, "start", font_weight="bold")
    label(g, 91.3, 320.1, "Physical register data layout", 28, "start")
    x = LAYOUT["lane_start"]
    w = LAYOUT["lane_width"]
    for row, (family, *_) in enumerate(ROWS):
        _, outline, _, light, dark = PALETTE[family]
        part = group(g, f"{family}-lanes")
        for i, offset in enumerate(LANE_PATTERN):
            y = 336.69
            index = row * len(LANE_PATTERN) + i
            if index < 3:
                y = 337.01
            elif 11 <= index <= 17:
                y = 336.42
            cell(part, x, y, w, LAYOUT["lane_height"], 2*row+offset,
                 (light, dark)[offset], outline, dx=(-.45, .65)[offset],
                 dy=(.5 if index == 0 else -.2), size=28.2)
            x += w
    path(g, "M44 388.5 Q44 396.3 45.4 396.3 H523.7 Q525 396.3 525 404 "
         "Q525 396.3 526.3 396.3 H1005 Q1006.3 396.3 1006.3 388.5",
         stroke="black", stroke_width=2, fill="none")
    label(g, 523.9, 439, f"{len(ROWS) * len(LANE_PATTERN)} SIMD lanes")


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    defs = element(svg, "defs")
    clip = element(defs, "clipPath", id="visible-annotations")
    rect(clip, 0, LAYOUT["annotation_crop_y"], w, h, "white")
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    source_rows(svg)
    logical_register(svg)
    physical_register(svg)
    ET.indent(svg, "  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
