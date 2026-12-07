"""Draw the three tilings of a common sparse matrix, in target-image pixels."""

from math import cos, radians, sin
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "black": "#000000",
    "outline": "#042433",
    "input": "#c4daed",
    "badge": "#c3daed",
    "dense": "#fc9966",
    "output": "#3a779d",
    "panel": "#f2f2f2",
    "rose": "#da96a4",
    "gold": "#f7dfaa",
    "gold_node": "#f8dfa9",
    "edge": "#156082",
    "cost": "#ff0000",
    "benefit": "#3b7d22",
}
FONTS = {"label": "Liberation Sans", "index": "Liberation Sans"}
LAYOUT = {
    "width": 2055,
    "height": 419,
    "step": 25.92,
    "rule": 1.347,
    "panel_cuts": (544.67, 1060.36),
    "label_size": 21.544,
}
# Nonzero column IDs in each row of A.
NEIGHBORS = ((2, 4), (3, 5), (0, 4), (1, 4), (0, 2, 3), (1,))
PARTITIONS = ((1, 3, 4, 5), (0, 2, 4))


def element(parent, tag, **attrs):
    def fmt(value):
        if isinstance(value, float):
            return f"{value:.3f}".rstrip("0").rstrip(".")
        return str(PALETTE.get(value, value))

    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): fmt(v) for k, v in attrs.items()}
    )


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, x, y, w, h, fill, stroke="outline", sw=1.347, **style):
    return element(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        fill=fill,
        stroke=stroke,
        stroke_width=sw,
        **style,
    )


def line(g, x1, y1, x2, y2, color="black", width=1.795, **style):
    return element(
        g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=width, **style
    )


def circle(g, x, y, r, fill, stroke="outline", sw=1.347):
    return element(
        g, "circle", cx=x, cy=y, r=r, fill=fill, stroke=stroke, stroke_width=sw
    )


def path(g, data, fill="none", stroke="none", sw=0):
    return element(g, "path", d=data, fill=fill, stroke=stroke, stroke_width=sw)


def label(g, x, y, value, size=None, color="black", bold=False, vertical=False):
    numeric = str(value).isdigit()
    if not numeric and not vertical:
        y += 0.3
    t = element(
        g,
        "text",
        x=x,
        y=y,
        fill=color,
        font_family=FONTS["index" if numeric else "label"],
        font_size=size or (19.5 if numeric else LAYOUT["label_size"]),
        font_weight="bold" if bold else "normal",
    )
    if vertical:
        t.set("transform", f"rotate(-90 {x} {y})")
    t.text = str(value)


def matrix(
    g,
    name,
    x,
    y,
    rows,
    cols,
    color,
    step=None,
    sparse=False,
    heavy=(),
    column_offsets=None,
):
    """Rows and cols are original IDs, even in a non-contiguous tile."""
    layer = group(g, name)
    pitch = step or LAYOUT["step"]
    for i, row in enumerate(rows):
        for j, col in enumerate(cols):
            paint = color
            if sparse:
                if col not in NEIGHBORS[row]:
                    paint = "paper"
                elif color == "partition":
                    paint = (
                        "rose"
                        if row in PARTITIONS[0] and col in PARTITIONS[0]
                        else "gold"
                    )
            offset = (column_offsets or {}).get(j, 0) if i >= 2 else 0
            box(layer, x + j * pitch, y + i * pitch + offset, pitch, pitch, paint)
    for i, j in heavy:
        sw = 4.04 if sparse else 3.82 if color == "output" else 3.59
        box(layer, x + j * pitch, y + i * pitch, pitch, pitch, "none", sw=sw)


def indexed_block(
    g, name, x, y, ids, color, badge_x, first_baseline, stride, step=None, heavy_rows=()
):
    matrix(
        g,
        name,
        x,
        y,
        ids,
        range(4),
        color,
        step,
        heavy=[(i, j) for i in heavy_rows for j in range(4)],
    )
    badges = group(g, name + "-indices")
    for i, value in enumerate(ids):
        cy = first_baseline + i * stride - 7.12
        circle(badges, badge_x, cy, 10.64, "badge")
        label(badges, badge_x - 5.51, cy + 7.12, value)


def dotted_link(g, x1, y1, x2, y2):
    line(g, x1, y1, x2, y2)
    for x, y in ((x1, y1), (x2, y2)):
        circle(g, x, y, 3.03, "black", "none", 0)


def times(g, x, y, size=15.5):
    line(g, x, y, x + size, y + size)
    line(g, x, y + size, x + size, y)


def equals(g, x, y, w=16, gap=8.5):
    for dy in (0, gap):
        line(g, x, y + dy, x + w, y + dy)


def indices(g, xs, y, ids):
    for x, value in zip(xs, ids):
        label(g, x, y, value)


def row_indices(g, xs, ys, ids):
    for x, y, value in zip(xs, ys, ids):
        label(g, x, y, value)


def row_wise(root):
    g = group(root, "row-wise")
    for k, y in enumerate((111.3, 204.14)):
        matrix(
            g,
            f"row-A-{k}",
            57.98,
            y,
            range(3 * k, 3 * k + 3),
            range(6),
            "input",
            sparse=True,
            heavy=[(2 - k, 0)],
        )
    indices(g, [65.01 + 26.15 * j for j in range(6)], 107.24, range(6))
    row_indices(
        g,
        [43.73, 42.64, 42.62, 43.67, 43.64, 44.15],
        [132.31, 157.38, 184.01, 225.34, 250.41, 277.04],
        range(6),
    )
    for k, (y, ids, by, cy, cb) in enumerate(
        [
            (56.36, (0, 2, 3, 4, 5), 76.68, 82.12, 100.38),
            (211.68, (0, 1, 2, 3, 4), 231.8, 238.61, 258.63),
        ]
    ):
        indexed_block(
            g, f"row-B-{k}", 268.81, y, ids, "dense", 247.85, by, 26.24, heavy_rows=[0]
        )
        indexed_block(
            g,
            f"row-C-{k}",
            428.14,
            cy,
            range(k * 3, k * 3 + 3),
            "output",
            414.32,
            cb,
            26.24,
        )
    line(
        g,
        532.12,
        197.48,
        40.15,
        197.48,
        width=2.244,
        stroke_dasharray="17.95 6.73 2.24 6.73",
    )
    for x, y1, y2 in [
        (122.71, 124.52, 246.03),
        (148.17, 150.77, 243.84),
        (173.82, 175.84, 216.55),
        (173.63, 125.50, 175.91),
        (71.2, 177.01, 243.58),
    ]:
        dotted_link(g, x, y1, x, y2)
    dotted_link(g, 110.17, 296.68, 167.88, 296.68)
    times(g, 217.01, 117.67)
    times(g, 217.01, 261.42)
    equals(g, 379.18, 116.45)
    equals(g, 378.98, 273.14)
    box(g, 257.65, 120.60, 119.47, 32.52, "paper", "none", 0, opacity=0.80)
    path(
        g,
        "M332.58 81.69 L315.2 111.19 311.58 107.63 310.63 121.39 322.21 113.89 317.33 112.45 334.71 82.94 Z",
        "black",
    )
    path(
        g,
        "M318.83 207.15 L311.15 158.7 306.47 160.69 310.63 147.53 318.66 158.76 313.59 158.31 321.27 206.76 Z",
        "black",
    )
    return g


def column_wise(root):
    g = group(root, "column-wise")
    for k, x in enumerate((568.96, 659.05)):
        matrix(
            g,
            f"column-A-{k}",
            x,
            121.88,
            range(6),
            range(k * 3, k * 3 + 3),
            "input",
            sparse=True,
            heavy=[(2, k)],
        )
    line(
        g,
        653.37,
        107.97,
        653.37,
        291.21,
        width=2.244,
        stroke_dasharray="17.95 6.73 2.24 6.73",
    )
    indices(g, [575.85, 602, 628.15, 666.03, 692.18, 718.33], 116.44, range(6))
    row_indices(
        g,
        [554.96, 553.87, 553.85, 553.71, 553.68, 554.19],
        [143.28, 168.34, 194.98, 220.64, 245.90, 272.34],
        range(6),
    )
    for k, (x, y, bx, by, cy, cb) in enumerate(
        [
            (770.5, 108.76, 756.15, 127.61, 30.81, 49.46),
            (771.28, 214.13, 756.74, 234.54, 214.71, 233.56),
        ]
    ):
        indexed_block(
            g, f"column-B-{k}", x, y, range(3 * k, 3 * k + 3), "dense", bx, by, 26.24
        )
        indexed_block(
            g,
            f"column-C-{k}",
            927.77,
            cy,
            range(6),
            "output",
            912.74 - 0.47 * k,
            cb,
            26.27,
            heavy_rows=range(6),
        )
    for x1, x2, y in [
        (633.30, 696.14, 134.9),
        (607.25, 697.02, 213.05),
        (582.18, 634.25, 238.90),
        (634.28, 671.98, 238.90),
        (624.09, 681.8, 311.76),
        (581.4, 697.2, 188.18),
    ]:
        dotted_link(g, x1, y, x2, y)
    path(
        g,
        "M607.54 97.49 C643.59 85.42 679.63 73.36 715.17 73.5 S785.78 86.01 820.83 98.38",
        stroke="outline",
        sw=1.795,
    )
    path(
        g,
        "M702.53 301.28 C723.86 310.58 745.19 319.89 765.66 319.89 S805.73 310.58 825.33 301.28",
        stroke="outline",
        sw=1.795,
    )
    times(g, 708.5, 53.13)
    times(g, 757.08, 323.5)
    equals(g, 877.63, 141.12)
    equals(g, 877.63, 248.06)
    return g


def graph(g, name, nodes, edges, rose_ids, split=False):
    layer = group(g, name)

    def port(node, degrees):
        """Angle measured clockwise from the right edge of the node."""
        x, y = nodes[node]
        r = 10.97 if split and node == 4 else 11.62
        angle = radians(degrees)
        return x + r * cos(angle), y + r * sin(angle)

    for a, angle_a, b, angle_b in edges:
        line(layer, *port(a, angle_a), *port(b, angle_b), "edge")
    for value, (x, y) in nodes.items():
        radius = 10.97 if split and value == 4 else 11.62
        circle(layer, x, y, radius, "rose" if value in rose_ids else "gold_node")
        if split and value == 4:
            path(
                layer,
                f"M{x} {y - radius} a{radius} {radius} 0 0 1 0 {2 * radius} Z",
                "gold_node",
            )
            circle(layer, x, y, radius, "none")
        label(layer, x - 5.51, y + 7.17, value)


def non_contiguous(root):
    g = group(root, "non-contiguous")
    for x, y, w, h in [
        (1071.13, 113.26, 337.46, 202.12),
        (1462.64, 59.79, 226.22, 145.52),
        (1462.64, 246.05, 226.22, 120.25),
    ]:
        box(g, x, y, w, h, "panel", "black", stroke_dasharray="5.386 4.04")
    graph(
        g,
        "source-graph",
        {
            0: (1095.72, 289.62),
            1: (1138.71, 137.26),
            2: (1182.86, 289.62),
            3: (1091.01, 179.86),
            4: (1115.30, 233.22),
            5: (1185.22, 174.27),
        },
        [
            (0, 0, 2, 180),
            (4, 45, 2, 225),
            (0, 270, 4, 135),
            (3, 45, 4, 270),
            (3, 315, 1, 180),
            (1, 0, 5, 225),
        ],
        PARTITIONS[0],
        split=True,
    )
    graph(
        g,
        "tile-0-graph",
        {
            1: (1507.20, 96.42),
            3: (1478.11, 138.14),
            4: (1509.94, 177.60),
            5: (1536.78, 137.45),
        },
        [(3, 45, 4, 225), (3, 315, 1, 135), (1, 45, 5, 225)],
        PARTITIONS[0],
    )
    graph(
        g,
        "tile-1-graph",
        {0: (1489.38, 341.92), 2: (1556.16, 341.92), 4: (1523.06, 280.52)},
        [(0, 0, 2, 180), (4, 45, 2, 225), (0, 315, 4, 135)],
        (),
    )
    path(
        g,
        "M1417.12 142.33 L1443.59 126.14 1441.56 122.83 1452.23 125.4 1449.66 136.07 1447.64 132.76 1421.17 148.95 Z",
        "black",
        "outline",
        1.347,
    )
    path(
        g,
        "M1416.93 297.17 L1443.4 313.36 1441.37 316.66 1452.04 314.1 1449.47 303.43 1447.44 306.74 1420.98 290.55 Z",
        "black",
        "outline",
        1.347,
    )
    path(
        g,
        "M1141 210 L1142.26 211.21 1134.04 220.2 1137.3 221.96 1127.93 225.55 1130.67 215.9 1132.72 218.99 Z",
        "black",
    )
    matrix(
        g,
        "source-adjacency",
        1246.81,
        141.66,
        range(6),
        range(6),
        "partition",
        26.24,
        sparse=True,
        column_offsets={5: 16.45},
    )
    indices(g, [1255.89 + 26.15 * j for j in range(6)], 136.42, range(6))
    row_indices(
        g,
        [1233.99, 1232.90, 1232.88, 1232.74, 1232.72, 1233.23],
        [165.01, 190.08, 216.72, 242.38, 267.64, 294.08],
        range(6),
    )
    for x, y1, y2 in [
        (1338.38, 180.93, 259.24),
        (1259.84, 208.54, 260.88),
        (1312.33, 154.68, 259.14),
        (1365.60, 154.49, 206.83),
        (1285.69, 234.4, 286.73),
    ]:
        dotted_link(g, x, y1, x, y2)
    dotted_link(g, 1206.76, 77.52, 1281.78, 77.52)
    for k, ids in enumerate(PARTITIONS):
        x, y, pitch, top, left, baseline = [
            (1572.72, 88.58, 27.15, 82.76, 1583.96, [110.37, 137.99, 163.64, 191.85]),
            (1587.01, 274.25, 27.57, 268.82, 1598.42, [296.24, 322.87, 351.08]),
        ][k]
        matrix(
            g,
            f"tile-{k}-adjacency",
            x,
            y,
            ids,
            ids,
            "gold" if k else "rose",
            pitch,
            sparse=True,
        )
        indices(g, [left + j * 26.15 for j in range(len(ids))], top, ids)
        row_indices(
            g,
            ([1559.19, 1559.70, 1559.19, 1559.94] if k == 0 else [1573.95] * 3),
            baseline,
            ids,
        )
        y, bbase, cbase = (
            (85.95, 106.26, 107.04) if k == 0 else (261.72, 282.33, 282.92)
        )
        indexed_block(
            g, f"tile-{k}-B", 1749.18, y, ids, "dense", 1734.59, bbase, 27.18, 26.93
        )
        indexed_block(
            g,
            f"tile-{k}-C",
            1916.24 if k == 0 else 1915.66,
            85.38 if k == 0 else 262.11,
            ids,
            "output",
            1896.16,
            cbase,
            27.18,
            26.93,
            heavy_rows=[2],
        )
    times(g, 1698, 131.77, 16.1)
    times(g, 1698.1, 293.55, 16.1)
    equals(g, 1863.1, 136.8, 16.6, 8.8)
    equals(g, 1863.1, 297, 16.6, 8.7)
    for tip, end, direction in [(173.68, 206, 1), (305.3, 253.59, -1)]:
        x = 1968.83
        base = tip + direction * 13.47
        line(g, x, base, x, end, width=2.69)
        path(g, f"M{x} {tip} L{x - 6.73} {base} H{x + 6.73} Z", "black")
    return g


def annotations(a, b, c):
    label(c, 1428.17, 247.08, "Vertex", vertical=True)
    label(c, 1451.48, 288.01, "Decomposition", vertical=True)
    label(c, 1111.72, 204.77, "High-degree")
    label(c, 1141.79, 230.63, "vertex")
    label(c, 1729.23, 232.98, "High reuse (B)", color="benefit", bold=True)
    label(c, 1904.34, 222.6, "Small output", color="benefit", bold=True)
    label(c, 1933.52, 248.45, "storage", color="benefit", bold=True)
    label(a, 106.59, 76.68, "Mat A")
    label(a, 295.51, 48.48, "Mat B")
    label(b, 839.16, 206.54, "Large output storage", color="cost", bold=True)
    label(a, 453.64, 73.94, "Mat C")
    label(a, 230.1, 392.6, "(a) Row-wise", size=23.307)
    label(b, 715.81, 392.6, "(b) Column-wise", size=23.307)
    label(c, 1512.04, 392.6, "(c) Non-contiguous", size=23.307)
    label(a, 261.16, 143.86, "Poor reuse", color="cost", bold=True)
    label(a, 35.79, 175.98, "Tile 0", vertical=True)
    label(a, 35.79, 266.66, "Tile 1", vertical=True)
    label(b, 589.27, 297.8, "Tile 0")
    label(b, 679.04, 297.8, "Tile 1")
    label(a, 52.19, 321.31, "same column idx")
    label(a, 72.19, 347.16, "different tiles")
    label(c, 1163.41, 339.91, "SpMM-as-Graph")
    label(c, 1080.46, 64.54, "same row/col idx map to the same tile")
    label(c, 1550.88, 48.87, "Tile 0")
    label(c, 1552.47, 236.31, "Tile 1")
    label(b, 587.75, 337.56, "same row idx")
    label(b, 590.35, 363.42, "different tiles")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    ET.SubElement(root, "title").text = "The impacts of matrix tiling on SpMM"
    box(root, 0, 0, w, h, "paper", "none", 0)
    annotations(row_wise(root), column_wise(root), non_contiguous(root))
    for x in LAYOUT["panel_cuts"]:
        line(root, x, 20.03, x, 394.9, stroke_dasharray="7.18 5.386")
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
