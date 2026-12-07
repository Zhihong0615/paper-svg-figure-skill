"""Draw TensorPrism Fig. 7 with editable SVG geometry. Run with python3 draw.py."""

import math
import xml.etree.ElementTree as ET
from pathlib import Path

PALETTE = {
    "w": "#ffffff",
    "ink": "#000000",
    "outline": "#032433",
    "panel": "#f4f4f4",
    "p": "#f2e0eb",
    "e": "#ffebdf",
    "c": "#ecc4bd",
    "r": "#ffa3a4",
    "red": "#bf0000",
    "blue": "#145f81",
    "green": "#00b050",
    "purple": "#9f2b92",
    "ghost": "#c3c3c3",
    "inactive": "#ffecec",
    "inactiveJ": "#fcf8fb",
    "top_p": "#f4e6f0",
    "top_e": "#ffebdf",
    "top_c": "#f1d0ca",
    "top_r": "#ffb4b7",
    "side_w": "#cccccc",
    "side_p": "#c3b4be",
    "side_e": "#ccb8ac",
    "side_c": "#bf9e98",
    "side_r": "#cc8385",
    "dense": "#ffa3a5",
    "top_o": "#fff0e5",
    "top_y": "#fff4d7",
    "side_y": "#ccc3a5",
}
FONTS = {"sans": "Liberation Sans", "math": "DejaVu Math TeX Gyre"}
LAYOUT = {
    "canvas": (1004, 1090),
    "cell": 26.21,
    "node_radius": 19.66,
    "columns": (485.29, 685.79, 890.16),
    "matrix_tops": [
        (395.68, 393.26, 389.13),
        (574.96, 574.96, 570.84),
        (761.18, 765.56, 761.44),
        (957.49, 959.32, 955.19),
    ],
}
SLICES = [("pww", "wwp", "ppw"), ("wew", "wwe", "wwe"), ("wwc", "wcc", "wcw")]
INTER_SLICE = ("wwp", "wwe", "wcc")


def elem(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def group(parent, name=None, transform=None):
    attrs = {}
    if name:
        attrs["id"] = name
    if transform:
        attrs["transform"] = transform
    return elem(parent, "g", **attrs)


def color(key):
    return PALETTE.get(key, key)


def style(fill, stroke, width, dash=None):
    attrs = dict(fill=color(fill), stroke=color(stroke), stroke_width=width)
    if dash:
        attrs["stroke_dasharray"] = dash
    return attrs


def rect(g, x, y, w, h, fill, stroke="none", width=0, dash=None):
    return elem(
        g, "rect", x=x, y=y, width=w, height=h, **style(fill, stroke, width, dash)
    )


def line(g, x, y, X, Y, stroke="ink", width=1.82, dash=None):
    elem(g, "line", x1=x, y1=y, x2=X, y2=Y, **style("none", stroke, width, dash))


def poly(g, points, fill, stroke="none", width=0):
    elem(
        g,
        "polygon",
        points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points),
        **style(fill, stroke, width),
    )


def label(g, x, y, value, size=18.2, fill="ink", bold=False, italic=False, angle=0):
    attrs = dict(x=x, y=y, fill=color(fill), font_size=size, font_family=FONTS["sans"])
    if bold:
        attrs["font_weight"] = "bold"
    if italic:
        attrs["font_style"] = "italic"
    if angle:
        attrs["transform"] = f"rotate({angle} {x} {y})"
    elem(g, "text", **attrs).text = value


def index(g, x, y, s, fill="ink"):
    """Typeset dimension letters with explicit, editable lowered indices."""
    for dim, i in zip(s[::2], s[1::2]):
        label(g, x, y, dim, 21.84, fill)
        x += {"I": 6.16, "J": 10.92, "K": 14.56, "L": 12.14}[dim]
        label(g, x, y + 3.6, i, 14.56, fill)
        x += 8.14


def arrow(g, x, y, X, Y, stroke="ink", width=1.82, head=10.92):
    angle = math.atan2(Y - y, X - x)
    u, v = math.cos(angle), math.sin(angle)
    bx, by = X - head * u, Y - head * v
    line(g, x, y, bx + u, by + v, stroke, width)
    poly(
        g,
        [
            (X, Y),
            (bx - v * head / 2, by + u * head / 2),
            (bx + v * head / 2, by - u * head / 2),
        ],
        stroke,
    )


def brace(g, x, y, length, depth, turn=0, sw=1.82):
    """Left brace with flattened shoulders, rotated for the other dimensions."""
    a = depth / 2
    b = a / 6
    mid = length / 2
    layer = group(g, transform=f"translate({x} {y}) rotate({turn})")
    d = (
        f"M {depth} 0 Q {a} 0 {a} {b} V {mid - b} Q {a} {mid} 0 {mid} "
        f"Q {a} {mid} {a} {mid + b} V {length - b} Q {a} {length} {depth} {length}"
    )
    elem(layer, "path", d=d, **style("none", "ink", sw))


def operator(g, kind, x, y):
    layer = group(g, transform=f"translate({x} {y})")
    if kind == "=":
        for dy in (-10.75, 2.15):
            rect(layer, -13.465, dy, 26.93, 8.6, "ink", "ink", 2.73)
    elif kind == "×":
        poly(
            layer,
            [
                (-10.15, -5.74),
                (-5.11, -10.48),
                (0, -5.04),
                (5.11, -10.48),
                (10.15, -5.74),
                (4.74, 0),
                (10.15, 5.74),
                (5.11, 10.48),
                (0, 5.04),
                (-5.11, 10.48),
                (-10.15, 5.74),
                (-4.74, 0),
            ],
            "ink",
            "ink",
            2.73,
        )
    else:
        poly(
            layer,
            [
                (-17.96, 0),
                (-7.08, -10.88),
                (-7.08, -5.44),
                (7.08, -5.44),
                (7.08, -10.88),
                (17.96, 0),
                (7.08, 10.88),
                (7.08, 5.44),
                (-7.08, 5.44),
                (-7.08, 10.88),
            ],
            "ink",
            "ink",
            2.73,
        )


def matrix(g, name, x, y, rows, rowlabels, col, labels_x=None, labels_y=None):
    layer = group(g, name)
    s = LAYOUT["cell"]
    for i, row in enumerate(rows):
        dy = i * s - (0.2 if i == 2 else 0)
        for j in reversed(range(len(row))):
            key = row[j]
            rect(layer, x + j * s, y + dy, s, s, key, "ink", 1.82)
    lx = (
        x - (38.2 if len(rowlabels[0]) == 4 else 32.8) if labels_x is None else labels_x
    )
    ly = y + 19.1 if labels_y is None else labels_y
    for i, member in enumerate(rowlabels):
        index(layer, lx + (0, 0.14, 1.1)[i], ly + (0, 24.9, 53.3)[i], member)
    # The original spaces the three column headings separately.
    for j, dx in enumerate((0, 31.8, 59.9)):
        index(layer, x + (1.2 if col == "K" else 2.4) + dx, y + 100.96, col + str(j))


def cube(g, name, x, y, profile, front, top, side):
    layer = group(g, name)

    def face(rows, point, shade):
        for i, row in enumerate(rows):
            for j, k in enumerate(row):
                key = shade + k if shade + k in PALETTE else k
                poly(
                    layer,
                    [
                        point(j, i),
                        point(j + 1, i),
                        point(j + 1, i + 1),
                        point(j, i + 1),
                    ],
                    key,
                    "outline",
                    2.73,
                )

    # Slightly different column pitches and layer offsets preserve the
    # perspective of the source illustration's individually placed voxels.
    if profile == "sparse":
        cols = (0, 30.68, 61.24, 92.20)
        levels = (0, 30.42, 61.13, 92.02)
        layers = (0, 10.23, 20.98, 31.35)
    else:
        cols = (0, 28.54, 57.66, 87.15)
        levels = (0, 29.53, 59.48, 88.97)
        layers = (0, 9.83, 19.31, 28.87)

    def upper(j, i):
        return (x + cols[j] + layers[i], y - layers[i])

    def right(j, i):
        return (x + cols[-1] + layers[j], y + levels[i] - layers[j])

    face(top, upper, "top_")
    face(side, right, "side_")
    if name == "dense-operand-B":
        front = [["dense"] * len(row) for row in front]
    face(front, lambda j, i: (x + cols[j], y + levels[i]), "")


def overview(root):
    g = group(root, "contraction-overview")
    rect(g, 44, 25.2, 271.8, 50.5, "panel")
    for x, y, s, size in [
        (103.7, 57.2, "C", 21.84),
        (119.4, 61.2, "I,J,L", 14.56),
        (147.2, 57.2, "=A", 21.84),
        (174.5, 61.2, "I,J,K", 14.56),
        (203.6, 57.2, "×", 21.84),
        (219.5, 57.2, "B", 21.84),
        (234.1, 61.2, "K,L", 14.56),
    ]:
        label(g, x, y, s, size)
    for name, x, y in [("sequence", 134.8, 134.7), ("sparse-tensor-A", 381.78, 68.0)]:
        cube(
            g,
            name,
            x,
            y,
            "sparse",
            SLICES[0],
            ("pww", "wew", "wwc"),
            ("wwc", "pec", "wew"),
        )
    cube(g, "dense-operand-B", 620.2, 45.9, "dense", ("rrr",) * 3, ("rrr",), ("r",) * 3)
    cube(
        g,
        "output-tensor-C",
        821.6,
        59.5,
        "dense",
        ("ppp",) * 3,
        ("ppp", "ooy", "ccc"),
        ("pyc", "pec", "pec"),
    )
    for kind, x, y in [("×", 547.69, 87), ("=", 753.08, 94.9)]:
        operator(g, kind, x, y)
    for args in [
        (357.47, 64.8, 96.59, 23.2),
        (383.03, 173.97, 83.31, 10.63, -90),
        (486.55, 173.31, 47.28, 16.02, -134.58),
        (592.21, 47.54, 87.28, 28.15),
        (619.35, 162.2, 91.87, 24.05, -90),
        (794.61, 58.16, 91.92, 22.38),
        (819.33, 170.4, 89.12, 19.03, -90),
        (928.25, 165.63, 44.20, 25.58, -134.58),
    ]:
        brace(g, *args)
    for x, y, s, fs in [
        (342.6, 118.8, "I", 21.84),
        (416.6, 198.3, "K", 21.84),
        (511.3, 162.9, "J", 21.84),
        (779.3, 111, "I", 25.5),
        (855.9, 197, "L", 25.5),
        (940.6, 162.1, "J", 25.5),
        (575.5, 100, "K", 25.5),
        (658.9, 192.2, "L", 25.5),
    ]:
        label(g, x, y, s, fs, italic=True)
    for args in [
        (150.6, 134.8, 150.6, 226.8, "purple"),
        (135.16, 211.3, 227.36, 211.3, "blue"),
        (211.5, 134.74, 211.5, 226.77, "red"),
        (227, 180.6, 258, 150.1, "green"),
    ]:
        arrow(g, *args, width=2.73)
    for i, (x, y, c) in enumerate(
        [
            (115, 250.3, "purple"),
            (59.2, 216.7, "blue"),
            (186.5, 249.4, "red"),
            (267.5, 159, "green"),
        ]
    ):
        label(g, x, y, f"Stage {i + 1}", fill=c, bold=True)
    label(g, 102.2, 292.7, "Dataflow Sequence")
    for coords in [
        (354.94, 53.58, 314.5, 20.1),
        (375.32, 181.98, 334.55, 307.33),
        (393.28, 210.17, 982.02, 210.17),
    ]:
        line(g, *coords, dash="7.28 5.46")
    for j, x in enumerate((455.25, 622.32, 770.23)):
        matrix(
            g,
            f"sparse-slice-J{j}",
            x,
            226.53,
            SLICES[j],
            [f"I{i}J{j}" for i in range(3)],
            "K",
        )
    label(g, 889.6, 268.6, "NNZ of")
    label(g, 884.7, 290.5, "tensor A")
    line(g, 20.27, 334.92, 984.41, 334.92, width=2.73, dash="10.92 8.19")


# Node positions are shared by the three intra-mode stages.
NODES = {
    "J0": (229.64, 495.7),
    "I0": (249.30, 412.37),
    "I2": (140.28, 429.9),
    "I1": (312.02, 412.37),
    "K1": (137.22, 496.64),
    "K0": (197.45, 396.63),
    "K2": (320.28, 489.85),
}
EDGES = [
    ("I0", "J0"),
    ("I2", "J0"),
    ("K1", "J0"),
    ("I1", "J0"),
    ("K2", "J0"),
    ("K0", "J0"),
    ("K0", "I0"),
    ("K1", "I2"),
    ("K0", "I2"),
    ("K2", "I1"),
]
STAGES = [
    ("K0", ("I2", "I0"), (0, 0)),
    ("K1", ("I2",), (-8.93, 180.34)),
    ("K2", ("I1",), (-31.05, 343.48)),
    ("K2", ("J1", "J2"), (0, 0)),
]
INTER_NODES = {
    "J0": (306.36, 975.36),
    "J1": (244.07, 972.97),
    "J2": (132.59, 980.63),
    "I1": (223.12, 1046.66),
    "K1": (129.53, 1047.37),
    "K2": (164.85, 913.86),
}
INTER_EDGES = [
    ("K1", "I1"),
    ("J1", "I1"),
    ("K2", "J0"),
    ("K2", "J2"),
    ("K2", "J1"),
    ("J2", "K1"),
    ("K2", "I1"),
    ("J2", "I1"),
    ("J0", "I1"),
]

# Perimeter ports, in eighth turns clockwise from the right-hand side.
PORTS = [(2, 6), (1, 5), (0, 4), (4, 7), (4, 0), (2, 6), (0, 5), (6, 2), (4, 7), (6, 2)]
INTER_PORTS = [(0, 4), (2, 7), (0, 6), (3, 6), (1, 5), (2, 6), (2, 5), (1, 4), (2, 7)]
# Tangency points and axial radii of the dashed target-pair capsules.
BANDS = [
    [
        (157.03, 407.79, 245.05, 480.89, 25.39, 27.2),
        (281.25, 418.21, 256.27, 510.29, 28.52, 22.62),
    ],
    [(199.93, 692.3, 115.6, 629.23, 25.93, 26.26)],
    [(181.86, 823.88, 260.77, 740.12, 24.56, 25.6)],
    [
        (205.54, 1063.22, 116.61, 991.11, 24.51, 27.15),
        (271.72, 974.87, 246.2, 1055.86, 26.03, 20.13),
    ],
]


def port(center, direction):
    angle = direction * math.pi / 4
    r = LAYOUT["node_radius"]
    return center[0] + r * math.cos(angle), center[1] + r * math.sin(angle)


def capsule(g, x, y, X, Y, r, end_radius):
    span = math.hypot(X - x, Y - y)
    angle = math.degrees(math.atan2(Y - y, X - x))
    frame = group(g, transform=f"translate({x} {y}) rotate({angle})")
    d = (
        f"M0 0 H{span} a{end_radius} {r} 0 0 1 0 {2 * r} H0 "
        f"a{end_radius} {r} 0 0 1 0 {-2 * r} Z"
    )
    elem(frame, "path", d=d, **style("none", "ink", 1.82, "7.28 5.46"))


def graph(g, n):
    source, targets, (dx, dy) = STAGES[n]
    layer = group(g, f"traversal-{n + 1}", f"translate({dx} {dy})")
    inter = n == 3
    nodes = INTER_NODES if inter else NODES
    sink = "I1" if inter else "J0"
    active = {source, sink, *targets}
    radius = LAYOUT["node_radius"]
    for j, ((a, b), (ap, bp)) in enumerate(
        zip(INTER_EDGES if inter else EDGES, INTER_PORTS if inter else PORTS)
    ):
        if n == 0 and j == 1:
            bp = 4
        if n == 0 and j == 5:
            bp = 5
        x, y = port(nodes[a], ap)
        X, Y = port(nodes[b], bp)
        if n == 0 and j == 5:
            x, y = 202.82, 417.86
        live = a in active and b in active
        c, w = "ink" if live else "ghost", 1.82
        if a == "K0" and b == "J0":
            w = 2.73
        if live and a == source and b == sink and n in (0, 3):
            c, w = ("red", 2.73) if n == 0 else ("green", 4.1)
        if live and a == source:
            arrow(layer, x, y, X, Y, c, w)
        else:
            line(layer, x, y, X, Y, c, w)
    for k, (x, y) in nodes.items():
        live = k in active
        fill = (
            {"J0": "p", "J1": "e", "J2": "c"}.get(k, "r")
            if live
            else ("inactiveJ" if k == "J0" else "inactive")
        )
        elem(
            layer,
            "circle",
            cx=x,
            cy=y,
            r=radius,
            **style(fill, "ink" if live else "ghost", 1.82),
        )
        index(
            layer,
            x - ({"I": 7.2, "K": 11.4, "J": 9.5}[k[0]]),
            y + 7.1,
            k,
            "ink" if live else "ghost",
        )
    for x, y, X, Y, r, cap in BANDS[n]:
        capsule(layer, x - dx, y - dy, X - dx, Y - dy, r, cap)


def stage(root, n):
    g = group(root, f"stage-{n + 1}")
    graph(g, n)
    titles = [
        (212.5, 366.1, "1. Push Stage", "purple"),
        (217, 552.1, "2. Pull Stage", "blue"),
        (216.2, 719.9, "3. Push Stage", "red"),
        (228.2, 894.6, "4. Inter mode", "green"),
    ]
    x, y, s, c = titles[n]
    label(g, x, y, s, fill=c, bold=True)
    if n == 3:
        label(g, 235.3, 916.4, "Push Stage", fill=c, bold=True)
    annotations = [
        [
            (143.2, 370, "Source", 0),
            (83.5, 439.9, "Target", 42.37),
            (264.6, 387.5, "Target", 0),
        ],
        [(97.2, 567.9, "Target", 0), (81.1, 711.6, "Source", 0)],
        [(305.9, 860.5, "Source", 0), (309.6, 762.2, "Target", 0)],
        [(132.4, 886.3, "Source", 0), (255.3, 1057.1, "Target", 0)],
    ]
    for x, y, s, turn in annotations[n]:
        label(g, x, y, s, angle=turn)
    labels = [f"I1J{i}" if n == 3 else f"I{i}J0" for i in range(3)]
    x, b, c = LAYOUT["columns"]
    ay, by, cy = LAYOUT["matrix_tops"][n]
    matrix(
        g, f"input-{n + 1}", x, ay, INTER_SLICE if n == 3 else SLICES[0], labels, "K"
    )
    matrix(g, f"operand-{n + 1}", b, by, ("rrr",) * 3, ["K0", "K1", "K2"], "L")
    matrix(
        g,
        f"output-{n + 1}",
        c,
        cy,
        ("ppp", "eee", "ccc") if n == 3 else ("ppp",) * 3,
        labels,
        "L",
        [848.4, 846.7, 849.4, 848.4][n],
        [408, 591.9, 780.6, 974.5][n],
    )
    selections = [
        [(485.49, 396.59, 26.31, 26.31), (485.49, 446.78, 26.31, 26.31)],
        [(512.66, 626.81, 26.31, 26.31)],
        [(538.31, 787.55, 26.31, 26.31)],
        [(537.49, 985.45, 27.31, 51.79)],
    ]
    for box in selections[n]:
        rect(g, *box, "none", "outline", 2.73)
    arrow(
        g,
        *[
            (498.64, 412.19, 498.64, 463.78),
            (498.65, 640.28, 555.41, 640.28),
            (551.81, 778.58, 551.81, 830.17),
            (551.1, 968.47, 551.1, 1035.92),
        ][n],
    )
    bands = [
        [(680.36, 391.18), (883.06, 385.99), (883.06, 438.85)],
        [(676.51, 598.78), (880.53, 620.54)],
        [(677.44, 814.38), (884.61, 786.19)],
        [(679.12, 1008.13), (884.61, 978.65)],
    ]
    for x, y in bands[n]:
        rect(
            g,
            x,
            y,
            91.68,
            57.24 if n == 3 and x > 800 else 31.2,
            "none",
            "ink",
            1.82,
            "7.28 5.46",
        )
    for k, ox, ys in [
        ("↔", 393.28, [443.56, 617.34, 803.11, 986.47]),
        ("×", 609.1, [436.15, 617.85, 804.85, 998.61]),
        ("=", 814.62, [436.15, 617.85, 808.46, 1002.21]),
    ]:
        operator(g, k, ox, ys[n])


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    elem(
        root, "title"
    ).text = "Co-occurrence graph-based dataflow for multidimensional tensor reuse"
    rect(root, 0, 0, w, h, "w")
    overview(root)
    g = group(root, "dataflow-legend")
    for i, (x, y, c, sw) in enumerate(
        [
            (343.69, 355.87, "ink", 1.82),
            (470.15, 353.98, "red", 2.73),
            (606.24, 353.7, "green", 4.1),
        ]
    ):
        line(g, x, y, x + 38.1, y, c, sw)
        label(g, x + 43, y + 5.35, f"Weight={i + 1}")
    for x, y, l, lx, ly, s in [
        (47.2, 373.35, 489.98, 41.1, 710.7, "Intra-mode dataflow"),
        (46.98, 891.9, 167.37, 37.4, 1061.9, "Inter-mode dataflow"),
    ]:
        brace(g, x, y, l, 29.91, sw=2.73)
        label(g, lx, ly, s, 21.84, angle=-90)
    for n in range(4):
        stage(root, n)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
