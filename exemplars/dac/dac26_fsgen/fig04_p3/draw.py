"""Rebuild FSGen Fig. 4 from stage geometry, cache states and typeset labels."""

from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "operator": "#FFF1C9",
    "cached": "#E7E6E6",
    "tile_x": "#DAE2F5",
    "tile_y": "#F8CDAC",
    "outline": "#3B3838",
    "stall": "#C00000",
    "gap": "#EE939E",
    "x": "#75BC42",
    "wk": "#F5B7BE",
    "wq": "#A9E9E3",
    "hit": "#808080",
}
FONTS = {"serif": "Liberation Serif", "sans": "Liberation Sans"}
LAYOUT = {
    "width": 1020,
    "height": 599,
    "stage_widths": (65.5, 64.73, 65.81, 106.28),
    "stage_heights": (33.67, 33.58, 32.75, 38.15),
    "stroke": 1.04,
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def label(g, x, y, value, size, style="", color="ink", family="serif"):
    node = element(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS[family],
        font_size=size,
        font_weight="bold" if "b" in style else "normal",
        font_style="italic" if "i" in style else "normal",
        fill=PALETTE[color],
    )
    node.text = value
    return node


def box(g, x, y, w, h, fill, edge="ink"):
    element(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=h / 6,
        fill=PALETTE[fill],
        stroke=PALETTE[edge],
        stroke_width=LAYOUT["stroke"],
    )


def arrow(g, start, tip, color="ink", thin=False, dashed=False):
    """Open chevron ending in a sharp tip, with a rounded shaft."""
    x, y = start
    X, Y = tip
    length = hypot(X - x, Y - y)
    u, v = (X - x) / length, (Y - y) / length
    head, spread, stroke = (6.7, 3.6, 1.05) if thin else (10.41, 4.56, 2.61)
    back = 0.9 if thin else 2.59
    attrs = dict(stroke=PALETTE[color], stroke_width=stroke, stroke_linecap="round")
    element(
        g,
        "line",
        x1=x,
        y1=y,
        x2=X - back * u,
        y2=Y - back * v,
        **({"stroke_dasharray": "4 3"} if dashed else {}),
        **attrs,
    )
    X, Y = X - back * u, Y - back * v
    head -= back
    element(
        g,
        "path",
        d=f"M {X - head * u - spread * v} {Y - head * v + spread * u} L {X} {Y} L {X - head * u + spread * v} {Y - head * v - spread * u}",
        fill="none",
        stroke_linejoin="miter",
        **attrs,
    )


# Relative stage positions retain the slight asymmetries of the source.
# name, input origin, merge y, softmax y, output tip, cached stages,
# external input colours, caption origin and caption.
CACHE_CASES = [
    (
        "no-hit",
        505.38,
        67.25,
        125.38,
        178.10,
        (572.38, 234.60),
        0,
        ("wk", "x", "wq", "x"),
        (513.03, 252.87),
        "No hit, wait all",
    ),
    (
        "wk-hit",
        657.18,
        63.96,
        122.05,
        176.48,
        (725.66, 233.43),
        0,
        ("hit", "x", "wq", "x"),
        (650.47, 252.75),
        "Wk hit, wait Wq, x",
    ),
    (
        "x-hit",
        801.32,
        63.86,
        121.99,
        175.97,
        (870.07, 232.79),
        0,
        ("wk", "hit", "wq", "hit"),
        (829.81, 253.35),
        "X hit, wait Wq, Wk",
    ),
    ("k-hit", 509.29, 308.35, 366.5, 418.71, (576.35, 475.97), 1, (), (526.23, 491.45), "K hit, wait Q"),
    (
        "kq-hit",
        677.42,
        308.35,
        366.5,
        418.71,
        (744.74, 476.55),
        2,
        (),
        (679.11, 491.98),
        "KQ hit, skip K,Q",
    ),
    (
        "sm-hit",
        833.93,
        308.35,
        366.5,
        418.84,
        (903.48, 477.01),
        4,
        (),
        (837.42, 491.66),
        "SM hit, skip all",
    ),
]


def cache_case(parent, name, x, y, merge_y, soft_y, output, cached, inputs, cap_pos, caption):
    g = group(parent, name)
    cx = x + 67
    locations = [(x, y), (x + 72.88, y + 0.1), (x + 34.08, merge_y), (x + 13.87, soft_y)]
    for i, ((left, top), w, h) in enumerate(
        zip(locations, LAYOUT["stage_widths"], LAYOUT["stage_heights"])
    ):
        box(g, left, top, w, h, "cached" if i < cached else "operator")
        label(
            g,
            left + (10.73 if i == 3 else (10.45, 10.12, 10.64)[i]),
            top + (27.84 if i == 3 else (25.37, 25.31, 24.91)[i]),
            "Softmax" if i == 3 else "MM",
            25.02,
        )
    branch_offsets = {
        "no-hit": (32.74, 103.64),
        "wk-hit": (33.86, 104.1),
        "x-hit": (35.32, 105.84),
        "k-hit": (35.76, 103.83),
        "kq-hit": (35.15, 101.73),
        "sm-hit": (34.91, 105.68),
    }
    for offset in branch_offsets[name]:
        arrow(g, (x + offset, y + 35.65), (cx, merge_y))
    arrow(g, (cx, merge_y + 34.6), (cx, soft_y))
    arrow(g, (output[0], soft_y + 39.1), output)
    input_offsets = (18.53, 43.83, 89.64, 117.34) if name == "x-hit" else (18.53, 44.9, 89.64, 116.02)
    for dx, color in zip(input_offsets, inputs):
        arrow(g, (x + dx, y - 18.62), (x + dx, y - 0.26), color, dashed=color == "hit")
    if cached:
        q_offset = 105.48 if name == "sm-hit" else 102.77
        for dx, s in [(20.32, "K"), (q_offset, "Q")]:
            label(g, x + dx, 362.07, s, 18.77, family="sans")
    if cached == 4:
        label(g, 912.23, 475.30, "SM", 18.77, family="sans")
    label(g, *cap_pos, caption, 18.77)


def timing(parent, optimized):
    g = group(parent, "matched-schedule" if optimized else "stalled-schedule")
    dx, dy = (1.14, 259.55) if optimized else (0, 0)
    for x, y in [(126.27, 190.87), (212.38, 189.83), (254.92, 189.83), (331.36, 189.83)]:
        box(g, x + dx, y + dy, 43.07, 19.42, "tile_x", "outline")
    for x in [212.38, 254.91, 331.36] if optimized else [212.38, 331.36]:
        box(
            g,
            x + dx,
            217.39 + dy,
            42.16 if optimized else 43.07,
            9.31 if optimized else 19.42,
            "tile_y",
            "outline",
        )
    if optimized:
        ellipse = (295.14, 482.38, 98.14, 11.83)
        label(g, 309.05, 482.86, "...", 18.77)
    else:
        ellipse = (293.13, 227.59, 107.26, 16.75)
        element(
            g,
            "polygon",
            points="267.31,226.03 274.1,219.27 274.1,222.65 316.85,222.65 316.85,219.27 323.61,226.03 316.85,232.78 316.85,229.4 274.1,229.4 274.1,232.78",
            fill=PALETTE["gap"],
            stroke=PALETTE["ink"],
        )
    cx, cy, rx, ry = ellipse
    accent = "x" if optimized else "stall"
    element(g, "ellipse", cx=cx, cy=cy, rx=rx, ry=ry, fill="none", stroke=PALETTE[accent])
    label(
        g,
        190.66 if optimized else 225.34,
        515.13 if optimized else 263.83,
        "Better Utilized MM2" if optimized else "Stalled MM2",
        25.02,
        color=accent,
    )
    for row, name in enumerate("xyz"):
        label(g, 95.56 + dx, 208.81 + dy + 25.025 * row, name, 20.91, "i")
    for x, y in [(178.71, 205.26), (308.89, 203.70)]:
        label(g, x + dx, y + dy, "...", 18.77)
    x, y = (83.47, 441.62) if optimized else (91.39, 182.79)
    label(g, x, y, "Cycles: I/T", 18.77, "i")
    label(g, x + 82.89, y + 3.76, "I", 12.25, "i")


def pipeline(parent, optimized):
    g = group(parent, "heterogeneous-tiles" if optimized else "uniform-tiles")
    y = 300.85 if optimized else 50.36
    x1, x2 = (94.10, 278.57) if optimized else (91.77, 276.31)
    for x, w, name in [(x1, 87.26, "MM1"), (x2, 85.59, "MM2")]:
        box(g, x, y, w, 33.67, "operator")
        label(g, x + (10.4 if name == "MM1" else 9.52), y + 26.81, name, 29.14)
    for start, end in [
        (25.33 if optimized else 21.43, x1),
        (x1 + 88.56, x2),
        (x2 + 86.0, 457.64 if optimized else 430.94),
    ]:
        arrow(g, (start, y + 16.85), (end, y + 16.85))
    for x in [137.71 if optimized else 134.58, 323.65]:
        arrow(g, (x, y + 54.3), (x, y + 33.67), thin=True)
    for x, s in zip((57.3, 223, 404.4) if optimized else (46.92, 223.1, 388.9), "xyz"):
        label(g, x, 310.29 if optimized else 58.0, s, 20.91, "i")
    for x, y, runs in EQUATIONS[optimized]:
        formula = group(g, f"formula-{int(x)}-{int(y)}")
        for offset, style, value in runs:
            sub = "s" in style
            label(
                formula,
                x + offset,
                y + (4.17 if sub else 0),
                value,
                13.5 if sub else 20.91,
                style,
                "x" if "g" in style else "ink",
            )
    timing(g, optimized)


# Formula runs use baseline-relative offsets. b/i = bold/italic, s = subscript, g = green.
EQUATIONS = (
    [
        (
            20.33,
            87.43,
            [
                (0.0, "", "("),
                (6.94, "i", "T"),
                (18.51, "is", "B"),
                (26.8, "", ","),
                (32.01, "i", "T"),
                (43.59, "is", "I"),
                (51.51, "i", ")"),
            ],
        ),
        (
            193.37,
            86.95,
            [
                (0.0, "", "("),
                (6.94, "i", "T"),
                (18.51, "is", "B"),
                (26.8, "", ","),
                (32.01, "i", "T"),
                (43.59, "is", "N"),
                (52.61, "i", ")"),
            ],
        ),
        (
            364.14,
            85.62,
            [
                (0.0, "", "("),
                (6.94, "i", "T"),
                (18.51, "is", "B"),
                (26.8, "", ","),
                (32.01, "i", "T"),
                (43.59, "is", "o"),
                (50.36, "i", ")"),
            ],
        ),
        (
            95.56,
            121.44,
            [
                (0.0, "i", "W"),
                (17.36, "is", "1"),
                (27.53, "", "("),
                (34.46, "i", "T"),
                (46.04, "is", "N"),
                (55.05, "", ","),
                (60.27, "i", "T"),
                (71.84, "is", "I"),
                (79.77, "i", ")"),
            ],
        ),
        (
            283.81,
            121.63,
            [
                (0.0, "i", "W"),
                (17.36, "is", "2"),
                (27.52, "", "("),
                (34.46, "i", "T"),
                (46.03, "is", "O"),
                (55.83, "", ","),
                (61.05, "i", "T"),
                (72.62, "is", "N"),
                (85.03, "i", ")"),
            ],
        ),
        (
            69.64,
            144.72,
            [
                (0.0, "bi", "MM1: T"),
                (72.41, "bis", "B"),
                (81.43, "b", ","),
                (86.64, "bi", "T"),
                (99.36, "bis", "I,"),
                (111.41, "bi", "T"),
                (124.13, "bis", "N"),
            ],
        ),
        (
            258.54,
            144.38,
            [
                (0.0, "bi", "MM2: T"),
                (72.41, "bis", "B"),
                (81.43, "b", ","),
                (86.65, "bi", "T"),
                (99.37, "bis", "O,"),
                (115.95, "bi", "T"),
                (128.67, "bis", "N"),
            ],
        ),
    ],
    [
        (
            23.11,
            338.16,
            [
                (0.0, "", "("),
                (6.93, "i", "T"),
                (18.5, "is", "B"),
                (26.79, "", ","),
                (32.01, "i", "T"),
                (43.58, "is", "I"),
                (51.5, "i", ")"),
            ],
        ),
        (
            193.37,
            338.16,
            [
                (0.0, "", "("),
                (6.94, "i", "T"),
                (18.51, "is", "B"),
                (26.8, "", ","),
                (32.01, "i", "T"),
                (43.59, "is", "N"),
                (52.61, "i", ")"),
            ],
        ),
        (
            366.64,
            337.34,
            [
                (0.0, "", "("),
                (6.93, "big", "T"),
                (19.65, "bisg", "B"),
                (32.06, "big", "/β"),
                (48.53, "", ","),
                (53.75, "i", "T"),
                (65.32, "is", "o"),
                (72.1, "i", ")"),
            ],
        ),
        (
            86.26,
            371.75,
            [
                (0.0, "i", "W"),
                (17.36, "is", "1"),
                (30.91, "", "("),
                (37.84, "i", "T"),
                (49.42, "is", "N"),
                (58.44, "", ","),
                (63.65, "i", "T"),
                (75.22, "is", "I"),
                (83.15, "i", ")"),
            ],
        ),
        (
            261.15,
            372.03,
            [
                (0.0, "i", "W"),
                (17.36, "is", "2"),
                (34.31, "", "("),
                (41.24, "i", "T"),
                (52.81, "is", "O"),
                (62.61, "", ","),
                (73.04, "big", "TN /α"),
                (123.35, "i", ")"),
            ],
        ),
        (
            60.84,
            397.25,
            [
                (0.0, "bi", "MM1: T"),
                (72.41, "bis", "B"),
                (81.43, "b", ","),
                (86.65, "bi", "T"),
                (99.37, "bis", "I,"),
                (111.41, "bi", "T"),
                (124.13, "bis", "N"),
            ],
        ),
        (
            248.76,
            398.52,
            [
                (0.0, "bi", "MM2:"),
                (59.69, "big", "TB /β"),
                (108.02, "b", ","),
                (113.23, "bi", "T"),
                (125.95, "bis", "O,"),
                (142.53, "big", "TN /α"),
            ],
        ),
    ],
)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element(
        "svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}"
    )
    element(root, "title").text = "Fused operator dataflow optimizations"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for start, end in [((496.24, 578.76), (489.85, 20.69)), ((480.57, 282.29), (23.88, 281.6))]:
        element(
            root,
            "line",
            x1=start[0],
            y1=start[1],
            x2=end[0],
            y2=end[1],
            stroke=PALETTE["outline"],
            stroke_width=1.04,
            stroke_dasharray="4.17 3.12",
        )
    left = group(root, "tiling")
    for optimized in (False, True):
        pipeline(left, optimized)
    label(left, 80.07, 559.02, "(a) Hetereogenous Tiling", 33.42, "b")
    right = group(root, "cache-strategy")
    for case in CACHE_CASES:
        cache_case(right, *case)
    legend = group(right, "input-legend")
    for y, baseline, value, color in [
        (57.29, 73.4, "Wk", "wk"),
        (80.86, 95.92, "x", "x"),
        (102.34, 118.44, "Wq", "wq"),
    ]:
        arrow(legend, (956.77, y + 1.3), (956.77, y + 19.66), color)
        label(legend, 975, baseline, value, 18.77, "i")
    label(right, 616.87, 553.98, "(b) Cache Strategy", 33.42, "b")
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
