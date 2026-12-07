"""Rebuild Figure 4 using editable graph, table, and typesetting primitives."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "arrow": "#FFC000",
    "outline": "#172C51",
    "change": "#C00000",
    "A": "#C07992",
    "B": "#585958",
    "C": "#778ABD",
    "D": "#FFC000",
    "E": "#EC7C30",
    "F": "#528FAB",
    "G": "#E66154",
    "panel1": "#EDF0F6",
    "panel2": "#FEF8F0",
    "panel3": "#F8ECEC",
    "panel4": "#F3F8F0",
}
FONTS = {"sans": "Lato", "words": "Liberation Sans", "node": "Lato", "math": "Liberation Serif"}
LAYOUT = {
    "canvas": (1049, 301),
    "graph_stroke": 2.44,
    "grid_stroke": 1.63,
    "workload": (
        [354.19, 383.68, 419.72, 455.23, 491.47, 527.72, 618.59],
        [45.99, 76.22, 105.03, 133.83, 162.63, 191.44, 220.24, 249.04, 277.84],
    ),
    "ranking": (
        [649.94, 713.44, 805.76],
        [47.21, 77.1, 105.86, 134.63, 163.4, 192.17, 220.94, 249.71, 278.48],
    ),
    "groups": ([835.06, 920.74, 1004.48], [50.19, 92.27, 133.35, 181.51, 229.68, 277.84]),
}
# Each vertex stores its four snapshot workloads. Missing vertices have empty cells.
WORKLOADS = dict(
    A=(7, 8, 9, 8),
    B=(3, 6, 7, 3),
    C=(7, 10, 10, 7),
    D=(4, 4, 4, 4),
    E=(5, 7, 7, 5),
    F=(4, 4, 6, 6),
    G=(None, None, 3, 3),
)
GROUPS = [("1,2", "A,B,F"), ("3,4", "A,B,F,G"), ("1,2", "C,E,D"), ("3,4", "C,E,D")]
# Node data in A..G order: center x/y, vertical radius, label baseline.
SNAPSHOTS = [
    (
        (56.03, 38.07, 120.66, 115.80),
        (104.17, 61.95),
        [
            (120.62, 80.73, 9.76, 88.24),
            (93.81, 109.99, 9.75, 117.77),
            (120.62, 140.46, 9.75, 147.83),
            (69.44, 80.12, 10.37, 87.38),
            (69.44, 140.46, 9.75, 147.83),
            (165.72, 80.12, 10.37, 87.79),
        ],
    ),
    (
        (185.22, 39.29, 120.65, 115.79),
        (235.27, 63.50),
        [
            (249.81, 77.68, 10.37, 85.30),
            (223, 107.55, 9.75, 114.85),
            (249.81, 137.41, 10.36, 144.91),
            (198.62, 77.07, 9.76, 84.46),
            (198.62, 137.41, 10.36, 144.91),
            (294.91, 77.68, 10.37, 84.82),
        ],
    ),
    (
        (56.03, 163.62, 120.66, 114.57),
        (104.50, 188.13),
        [
            (119.41, 202.01, 10.36, 210.15),
            (92.59, 231.88, 9.75, 239.73),
            (119.41, 261.74, 10.36, 269.79),
            (68.22, 201.40, 9.75, 209.34),
            (68.22, 261.74, 10.36, 269.79),
            (163.28, 201.40, 9.75, 209.71),
            (163.89, 262.35, 10.36, 269.79),
        ],
    ),
    (
        (185.22, 163.62, 120.65, 115.79),
        (236.08, 188.42),
        [
            (248.59, 203.23, 10.36, 211.09),
            (221.78, 232.49, 10.36, 240.62),
            (248.59, 262.35, 9.75, 270.72),
            (197.41, 202.62, 9.75, 210.27),
            (197.41, 262.35, 9.75, 270.72),
            (293.69, 202.62, 9.75, 210.64),
            (293.69, 262.35, 9.75, 270.72),
        ],
    ),
]


def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return el(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, width, color="ink"):
    el(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE[color], stroke_width=width)


# Measured type advances at figure scale. Explicit positions keep table notation
# aligned when the installed typeface has different side bearings.
ADVANCES = dict(
    zip(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        [
            13.45,
            13.4,
            12.2,
            14.65,
            10.96,
            10.96,
            14.65,
            14,
            7,
            9,
            13,
            9.75,
            20,
            15,
            15.82,
            13,
            16,
            14,
            12,
            12,
            15,
            13.74,
            19.54,
            13,
            12,
            11,
        ],
    )
)
ADVANCES.update(
    dict(
        zip(
            "abcdefghijklmnopqrstuv",
            [
                10.97,
                12.18,
                9.72,
                12.18,
                10.97,
                7.34,
                12,
                12,
                5.68,
                5.6,
                11,
                6.05,
                18,
                12.18,
                12.18,
                12.18,
                12,
                8.5,
                9.28,
                8.5,
                12.18,
                11,
            ],
        )
    )
)
ADVANCES.update({" ": 4.9, "-": 6.90, "[": 7.33, "]": 7.33})
KERN = {"Or": 0, "rd": -1.18, "ro": -1.16, "Ve": -1.56}
MATH_ADVANCES = {
    "A": 11.02,
    "B": 12.03,
    "C": 10.35,
    "D": 12.55,
    "E": 10.97,
    "F": 10.61,
    "G": 11.5,
    ",": 3.46,
    "1": 9.99,
    "3": 9.99,
}


# Optical metrics: weight, horizontal and vertical scale, x/y bearing, outline.
# Each role has a fallback, so new vertex IDs, workloads and headings also render.
TYPE_STYLES = {
    "dg": (800, 0.895, 1, 0.188, 0.325, 0),
    "digits": (900, 0.97, 1, 0, 0.163, 0),
    "math-body": (700, 1, 0.988, 0, -0.163, 0),
    "math-script": (700, 0.91, 0.975, 0.562, -0.325, 0),
    "math-script-num": (700, 0.97, 1.025, 0.75, -0.163, 0),
    "node": (400, 0.91, 1.025, 0.375, 0.163, 0),
    "vertex": (800, 0.91, 0.988, 0.188, 0, 0),
    "words": (900, 0.97, 1.012, 0.375, 0, 0),
}
OPTICAL_METRICS = {
    "dg:DG": (900, 0.895, 0.99, 0.188, 0.225, 0),
    "digits:1": (900, 0.973, 0.988, -0.125, -0.263, 0),
    "digits:10": (900, 0.938, 1, 0.625, -0.1, 0),
    "digits:16": (800, 1.03, 1, -0.188, -0.163, 0),
    "digits:19": (900, 0.925, 0.988, 0.75, -0.163, 0),
    "digits:2": (900, 0.94, 0.988, -0.375, 0.0, 0),
    "digits:20": (800, 0.925, 0.99, 0.75, 0.062, 0.15),
    "digits:24": (900, 0.97, 0.985, 0.188, 0.0, 0),
    "digits:3": (800, 1.015, 1, -0.75, 0.163, 0),
    "digits:32": (900, 0.97, 1.012, 0, 0.0, 0),
    "digits:34": (900, 0.985, 1, 0, 0.163, 0),
    "digits:4": (900, 0.988, 1.005, -0.375, 0.325, 0),
    "digits:5": (900, 0.985, 0.975, -0.375, 0.325, 0),
    "digits:6": (900, 0.853, 0.97, 0, 0.062, 0),
    "digits:7": (900, 0.938, 1, 0, 0.163, 0),
    "digits:8": (900, 0.955, 1.015, 0, 0.062, 0),
    "digits:9": (900, 1.0, 1, 0, 0.163, 0),
    "math-body:BDW": (700, 1, 0.988, 0, -0.163, 0),
    "math-body:G": (700, 0.87, 0.998, 0.375, -0.163, 0.15),
    "math-body:L": (700, 1.045, 1.022, 0, -0.487, 0),
    "math-body:V": (700, 0.973, 1.025, -1.5, -0.163, 0.15),
    "math-script-num:1": (700, 1.045, 0.978, 0.75, -0.163, 0),
    "math-script-num:1,2": (700, 1.008, 0.975, 0.75, -0.163, 0),
    "math-script-num:2": (700, 0.97, 1.05, 0.75, -0.163, 0),
    "math-script-num:3": (700, 1.015, 1.012, 0.75, 0.0, 0.15),
    "math-script-num:3,4": (700, 1.0, 0.978, 0.375, -0.425, 0),
    "math-script-num:4": (700, 1.015, 1.015, 0.25, -0.463, 0),
    "math-script:A,B,F": (700, 0.955, 0.975, 0.375, -0.163, 0),
    "math-script:A,B,F,G": (700, 0.895, 0.975, 0.562, -0.325, 0.15),
    "math-script:C,E,D": (700, 0.91, 0.985, 0.438, -0.225, 0),
    "math-script:i": (700, 0.765, 0.963, 1.125, -0.487, 0.15),
    "math-script:t": (700, 0.895, 1.062, 0.938, -0.163, 0.15),
    "node:A": (400, 0.97, 1.015, 0.375, -0.163, 0),
    "node:B": (400, 0.912, 1.025, 0.75, 0.263, 0),
    "node:C": (400, 0.925, 1.025, 0.625, 0.163, 0),
    "node:D": (400, 0.882, 1.012, 0.75, -0.388, 0.15),
    "node:E": (400, 0.88, 1.025, 0.562, 0.163, 0),
    "node:F": (400, 0.922, 1.038, 0.375, 0.325, 0),
    "node:G": (400, 0.94, 1.025, -0.188, 0.163, 0.15),
    "vertex:A": (900, 0.925, 0.988, 0.062, -0.225, 0),
    "vertex:B": (800, 0.892, 0.975, 0.0, -0.325, 0.15),
    "vertex:C": (900, 0.88, 1.0, 0.188, 0, 0),
    "vertex:D": (900, 0.895, 0.988, 0.188, 0, 0),
    "vertex:E": (800, 0.88, 0.975, 0.0, 0, 0),
    "vertex:F": (900, 0.85, 0.963, 0.188, -0.263, 0),
    "vertex:G": (800, 0.955, 0.988, 0.188, 0.163, 0),
    "vertex:i": (800, 1.03, 0.988, -0.188, -0.225, 0),
    "words:Group": (900, 0.97, 1.012, 0.062, 0, 0),
    "words:Load-balanced Groups": (900, 0.955, 1.0, 0.375, -0.388, 0.15),
    "words:Order": (900, 0.955, 1.025, 0.188, 0, 0),
    "words:Workload Order": (900, 0.998, 1.012, 0.0, 0.588, 0),
    "words:Workload of Vertices": (900, 0.985, 1.0, 0.188, 0.1, 0.15),
    "words:vload[A]": (900, 0.93, 1.012, 0.5, 0, 0.15),
    "words:vload[B]": (900, 0.938, 1.018, 1.0, 0.325, 0.15),
    "words:vload[C]": (900, 0.985, 1.022, 0.562, -0.163, 0),
    "words:vload[D]": (900, 0.998, 1.002, 0.562, 0.225, 0),
    "words:vload[E]": (900, 0.97, 1.012, 0.375, 0, 0),
    "words:vload[F]": (900, 0.925, 1.025, 1.125, 0.163, 0.15),
    "words:vload[G]": (900, 0.978, 1.028, 0.75, 0.487, 0),
    "words:vload[i]": (900, 0.955, 0.993, 0.562, -0.163, 0.15),
}


# Side-bearing adjustments for multi-character labels (figure pixels).
BEARINGS = {
    "math": {"B": 0.375, "D": 0.125, "W": -0.875},
    "digits": {"0": 0.125, "1": -0.125, "2": -0.125, "3": -0.125, "4": 0.125, "6": 0.125},
    "words": {
        "-": 0.25,
        "A": -0.375,
        "B": -0.5,
        "C": -0.25,
        "D": -0.375,
        "F": -0.25,
        "G": -0.125,
        "W": 0.625,
        "[": 0.25,
        "]": -0.25,
        "a": 0.125,
        "b": -0.125,
        "c": -0.75,
        "f": -0.125,
        "i": -0.25,
        "k": -0.125,
        "n": -0.125,
        "s": -1.375,
        "t": 0.375,
        "u": 0.375,
        "v": -0.125,
    },
    "script": {
        ",": -0.5,
        "1": 0.125,
        "2": -0.25,
        "3": 0.375,
        "4": -0.25,
        "A": 0.75,
        "E": 0.25,
        "F": -0.125,
        "G": -0.25,
    },
}


def label(parent, value, x, y, style="sans", size=None, anchor="middle"):
    value = str(value)
    size = size or {"sans": 20.8, "node": 20, "math": 23.24}[style]
    positions = [0]
    for i, char in enumerate(value):
        if style == "math":
            advance = ({"B": 17.03, "D": 17.06, "W": 22.85} if size > 20 else MATH_ADVANCES).get(
                char, 10
            )
        else:
            advance = ADVANCES.get(char, 12.23) + KERN.get(value[i : i + 2], 0)
        positions.append(positions[-1] + advance)
    if len(value) > 1:
        if anchor == "middle":
            x -= positions[-1] / 2
        anchor = "start"
    if style == "math":
        role = "math-body" if size > 20 else "math-script"
        if value[0].isdigit():
            role += "-num"
    elif style == "node":
        role = "node"
    elif value == "DG":
        role = "dg"
    elif value.isdigit():
        role = "digits"
    elif len(value) == 1:
        role = "vertex"
    else:
        role = "words"
    weight, sx, sy, dx, dy, sw = OPTICAL_METRICS.get(role + ":" + value, TYPE_STYLES[role])
    family = FONTS["words" if role == "words" else style]
    if len(value) > 1:
        spacing_role = ("math" if size > 20 else "script") if style == "math" else role
        bearings = BEARINGS.get(spacing_role, {})
        positions = [pos + bearings.get(char, 0) for pos, char in zip(positions, value)] + [
            positions[-1]
        ]
    color = PALETTE["paper" if style == "node" else "ink"]
    el(
        parent,
        "text",
        transform=f"translate({x + dx:.3f} {y + dy:.3f}) scale({sx / sy:.5f} 1)",
        x=" ".join(f"{pos * sy / sx:.3f}" for pos in positions[:-1]),
        y=0,
        text_anchor=anchor,
        font_family=family,
        font_size=size * sy,
        font_weight=weight,
        font_style="italic" if style == "math" and not value[0].isdigit() else "normal",
        stroke=color if sw else "none",
        stroke_width=sw,
        fill=color,
    ).text = value


def mathlabel(p, s, x, y, size=23.24):
    label(p, s, x, y, "math", size, "start")


def draw_graphs(root):
    g = group(root, "dynamic-graph")
    for side, transform in [("left", ""), ("right", "translate(365.56 0) scale(-1 1)")]:
        el(
            g,
            "path",
            id=side + "-brace",
            transform=transform,
            fill="none",
            stroke=PALETTE["ink"],
            stroke_width=LAYOUT["graph_stroke"],
            d="M58.49 278.19 C52.43 278.19 47.51 273.28 47.51 267.21 V169.11 C47.51 163.05 42.60 158.13 36.53 158.13 C42.60 158.13 47.51 153.21 47.51 147.15 V49.05 C47.51 42.99 52.43 38.06 58.49 38.06",
        )
    label(el(g, "g", transform="translate(35.47 171.92) rotate(-90)"), "DG", 0, 0, anchor="start")
    for n, (box, title, nodes) in enumerate(SNAPSHOTS, 1):
        panel = group(g, f"snapshot-{n}")
        x, y, w, h = box
        el(
            panel,
            "rect",
            transform="translate(-0.03 -0.03)",
            x=x,
            y=y,
            width=w,
            height=h,
            fill=PALETTE[f"panel{n}"],
            stroke=PALETTE["ink"],
            stroke_width=LAYOUT["graph_stroke"],
        )
        links = ["DA", "AF", "AC", "BE", "EC"]
        if n in (2, 3):
            links.append("BC")
        if n >= 3:
            links.append("FG")
        edges = group(panel, f"edges-{n}")
        for pair in links:
            a, b = [nodes[ord(k) - 65] for k in pair]
            if pair in ("DA", "AF", "EC"):
                edge_y = a[1] - a[2] + 9.75
                if pair == "AF" and n == 1:
                    edge_y = 80.74
                endpoints = (a[0] + 9.75, edge_y, b[0] - 10.03, edge_y)
            elif pair in ("AC", "FG"):
                endpoints = (
                    a[0],
                    a[1] + a[2],
                    a[0],
                    a[1] + a[2] + (39.34 if pair == "AC" else 39.8),
                )
            elif pair == "BE":
                top = a[1] + (7.31 if n != 4 else 6.70)
                endpoints = (b[0] + 7.31, top + 15.79, b[0] + 17.86, top)
            else:
                endpoints = (a[0] + 7.31, a[1] + 7.31, a[0] + 20.02, a[1] + 23.10)
            line(
                edges,
                *endpoints,
                LAYOUT["graph_stroke"],
                "change" if (n, pair) in [(2, "BC"), (3, "FG")] else "ink",
            )
        for i, (cx, cy, ry, baseline) in enumerate(nodes):
            name = chr(65 + i)
            node = group(panel, f"snapshot-{n}-{name}")
            el(
                node,
                "ellipse",
                cx=cx,
                cy=cy,
                rx=9.75,
                ry=ry,
                fill=PALETTE[name],
                stroke=PALETTE["change"] if n == 3 and name == "G" else "none",
                stroke_width=1.63,
            )
            label(node, name, cx, baseline, "node")
        x, y = title
        mathlabel(panel, "G", x, y)
        mathlabel(panel, n, x + 15.28, y - 8.37, 17.14)


def grid(root, key):
    p = group(root, key)
    xx, yy = LAYOUT[key]
    sw = LAYOUT["grid_stroke"]
    rules = el(p, "g", transform="translate(-0.03 -0.03)")
    for x in xx:
        line(rules, x, yy[0] - sw / 2, x, yy[-1] + sw / 2, sw)
    for y in yy:
        line(rules, xx[0] - sw / 2, y, xx[-1] + sw / 2, y, sw)
    return p


def draw_tables(root):
    totals = {v: sum(w for w in row if w is not None) for v, row in WORKLOADS.items()}
    p = grid(root, "workload")
    label(p, "Workload of Vertices", 388.02, 36, anchor="start")
    label(p, "i", 369.4, 66.99)
    for j, x in enumerate([387.74, 423.57, 459.47, 495.80], 1):
        mathlabel(p, "L", x, 69.43)
        mathlabel(p, "i", x + 12.82, 74.9, 17.14)
        mathlabel(p, j, x + 12.82, 60.25, 17.14)
    label(p, "vload[i]", 573.5, 66.99)
    for i, (v, row) in enumerate(WORKLOADS.items()):
        r = group(p, "workload-" + v)
        for x, value in zip([369.4, 402.24, 438.09, 473.98, 510.3, 574.0], (v, *row, totals[v])):
            if value is not None:
                label(r, value, x, 97.34 + i * 28.93)
    p = grid(root, "ranking")
    label(p, "Workload Order", 650.59, 37.53, anchor="start")
    label(p, "Order", 654.97, 68.21, anchor="start")
    label(p, "vload[i]", 760.2, 68.21)
    for i, v in enumerate(sorted(totals, key=totals.get, reverse=True)):
        y = 98.19 + i * 28.90
        label(p, i + 1, 682.6, y)
        label(p, f"vload[{v}]", 760.2, y)
    p = grid(root, "groups")
    label(p, "Load-balanced Groups", 818.72, 37.45, anchor="start")
    label(p, "Group", 849.49, 77.06, anchor="start")
    mathlabel(p, "V", 949.86, 78.28)
    mathlabel(p, "t", 964.73, 69.02, 17.14)
    mathlabel(p, "i", 964.73, 83.86, 17.14)
    for i, ((snapshots, vertices), y, vy) in enumerate(
        zip(GROUPS, [120.58, 161.81, 210.19, 258.58], [118.39, 165.51, 213.89, 262.27]), 1
    ):
        r = group(p, f"bdw-{i}")
        mathlabel(r, "BDW", 842.99, y)
        mathlabel(r, i, 898.92, y + 4.67, 17.10)
        x = 933.00 - 3.635 * max(0, len(vertices) - 5)
        mathlabel(r, "V", x, vy)
        mathlabel(r, snapshots, x + 14.85, vy - 10.81, 17.14)
        mathlabel(r, vertices, x + 14.85, vy + 6.58, 17.14)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    el(root, "title").text = "An example of workload balance optimization"
    el(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    draw_graphs(root)
    draw_tables(root)
    p = group(root, "flow-arrows")
    for x, y, w in [(333.29, 159.96, 20.72), (623.35, 162.40, 20.72), (811.04, 159.96, 19.51)]:
        neck = w - 9.14
        el(
            p,
            "path",
            transform=f"translate({x} {y})",
            d=f"M0 -4.57 H{neck} V-9.14 L{w} 0 {neck} 9.14 V4.57 H0 Z",
            fill=PALETTE["arrow"],
            stroke=PALETTE["outline"],
            stroke_width=1.63,
        )
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
