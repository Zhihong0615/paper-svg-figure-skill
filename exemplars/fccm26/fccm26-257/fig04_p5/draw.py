"""Editable, parameterized reconstruction of the ImageHD cluster merge unit."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff",
    "ink": "#000000",
    "navy": "#172c51",
    "class1": "#dae2f3",
    "class2": "#b4c6e7",
    "class3": "#8faadc",
    "class4": "#2e5496",
    "class5": "#deebf7",
    "class6": "#bcd6ed",
    "class7": "#9dc3e6",
    "class8": "#2d75b6",
    "bus": "#2e5496",
    "green": "#00af50",
    "leaf": "#6fac46",
    "lime": "#92d050",
    "grey": "#7b7b7b",
    "orange": "#c55a11",
    "gold": "#be9000",
    "ochre": "#7e5f00",
    "red": "#ff0000",
    "purple": "#6f2f9f",
    "brace": "#4471c4",
    "shift": "#538235",
}
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif", "math": "DejaVu Serif"}
LAYOUT = {
    "canvas": (1082, 492),
    "frame": (21.67, 21.45, 1039.6, 449.21),
    "classes": (43.69, 118.12, 257.84, 287),
    "centroid_starts": (319.26, 505.14, 691.23, 878.04),
    "local": (320.31, 109.74, 219.27, 167.8),
    "distance": (315.41, 101.1, 377.48, 185),
    "initialization": (720.42, 100.77, 246.85, 179.68),
    "lloyd": (720.67, 289.2, 322.46, 170.99),
}
ROWS = tuple(f"class{i}" for i in range(1, 9))
STROKE = 1.48


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def color(key):
    return PALETTE.get(key, key)


def box(g, x, y, w, h, edge="navy", fill="none", weight=STROKE, **attrs):
    return element(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        stroke=color(edge),
        fill=color(fill),
        stroke_width=weight,
        **attrs,
    )


def line(g, points, col="navy", **attrs):
    return element(
        g,
        "polyline",
        points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points),
        fill="none",
        stroke=color(col),
        stroke_width=STROKE,
        **attrs,
    )


def wire(g, points, col="bus"):
    line(g, points, col, marker_end=f"url(#tip-{col})")


def path(g, data, col):
    element(g, "path", d=data, fill="none", stroke=color(col), stroke_width=STROKE)


def text(g, x, y, label, size=13.31, col="ink", family="sans", bold=True, **attrs):
    node = element(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS[family],
        font_size=size,
        font_weight="bold" if bold else "normal",
        fill=color(col),
        **attrs,
    )
    node.text = label
    return node


def grid(g, x, y, w, h, columns, fills, edge="navy", offsets=None):
    """Build independently selectable cells. Optional offsets reproduce bank gaps."""
    dx, dy = w / columns, h / len(fills)
    for row, fill in enumerate(fills):
        for c in range(columns):
            left = x + (offsets[c] if offsets else c * dx)
            box(g, left, y + row * dy, dx, dy, edge=edge, fill=fill)


def bank(g, x, y, w, h, cols, rows, edge="navy"):
    grid(g, x, y, w, h, cols, ["none"] * rows, edge)


def operator(g, x, y, rx, ry, cross=False):
    element(
        g, "ellipse", cx=x, cy=y, rx=rx, ry=ry, stroke=color("navy"), stroke_width=STROKE, fill="none"
    )
    if cross:
        a, b = rx * 0.7071, ry * 0.7071
        for s in (-1, 1):
            line(g, [(x - a, y - s * b), (x + a, y + s * b)])
    else:
        line(g, [(x - rx, y), (x + rx, y)])
        line(g, [(x, y - ry), (x, y + ry)])


def min_comparator(g, x, y, w, h):
    for dy in [0, h * 0.14]:
        line(g, [(x, y + dy), (x + w * 0.96, y + dy)], "ink")
    for dy in [h * 0.37, h * 0.75]:
        line(g, [(x + w, y + dy), (x, y + dy + h * 0.125), (x + w, y + dy + h * 0.25)], "ink")


def inputs(root):
    g = group(root, "class-hypervectors")
    grid(g, *LAYOUT["classes"], 8, ROWS, offsets=(0, 32.27, 64.53, 96.79, 128.78, 160.88, 193.14, 225.58))
    bank(g, 272.52, 384.08, 26.02, 6.65, 4, 1)
    for x in (41.33, 169.9):
        box(g, x, 115.08, 133.89, 149.27, stroke_dasharray="4.435 1.478")
    path(
        g,
        "M301.83 261.62 q3.63 0 3.63 3.68 v64.68 q0 3.67 3.66 3.67 q-3.66 0 -3.66 3.68 v64 q0 3.68 -3.63 3.68",
        "brace",
    )
    path(
        g,
        "M172.72 405.98 q0 3.86 -3.88 3.86 H111.81 q-3.9 0 -3.9 3.87 q0 -3.87 -3.9 -3.87 H47.59 q-3.9 0 -3.9 -3.86",
        "brace",
    )
    g = group(root, "centroid-hypervectors")
    box(g, 313.21, 56.14, 731.59, 40.33)
    for x, fill in zip(LAYOUT["centroid_starts"], ROWS):
        grid(g, x, 63.95, 159.18, 25.85, 8, [fill])
    for x, y in [(316.97, 61.09), (395.4, 60.83)]:
        box(g, x, y, 85.86, 92.79 - y, stroke_dasharray="4.435 1.478")


def distance_engine(root):
    g = group(root, "distance-engine")
    box(g, *LAYOUT["distance"], "grey", weight=2.22)
    box(g, *LAYOUT["local"], "green", weight=2.22)
    box(g, 328.81, 117.61, 128.79, 143.64, "leaf")
    for y, cy in zip([127, 161.23, 197.96, 231.87], [137.78, 171.88, 208.38, 242.52]):
        for c in range(4):
            x = 335.21 + 32.20 * c
            box(g, x, y, 20.33, 20.62)
            operator(g, x + 10.3, cy, 5.29, 5.02, True)
    bank(g, 472.19, 117.18, 23.47, 107.61, 1, 3, "lime")
    box(g, 472.19, 224.79, 23.47, 36.83, "lime")
    for y in [137.28, 171.76, 207.86, 242.79]:
        operator(g, 483.98, y, 6.57, 6.57)
    for x, y, rows in [
        (510.38, 117.78, 4),
        (565.98, 118.12, 4),
        (614.84, 118.12, 4),
        (663.75, 118.12, 8),
    ]:
        bank(g, x, y, 22.25, 35.875 * rows, 1, rows, "lime" if x == 614.84 else "navy")
    for x, y in [(622.06, 127.62), (622.06, 164.32), (622.37, 200.38), (622.68, 236.13)]:
        min_comparator(g, x, y, 7.2, 18.1)
    box(g, 661.61, 115.72, 26.65, 148.32, stroke_dasharray="4.435 1.478")
    for start, end, y in [
        (301.53, 328.81, 190),
        (457.41, 472.17, 188.9),
        (495.98, 510.74, 189.23),
        (538.98, 566.26, 189.88),
        (588.26, 615.54, 189.88),
        (663.84, 636.56, 189.88),
    ]:
        wire(g, [(start, y), (end, y)])
    wire(g, [(359.18, 89.8), (359.18, 118.13)])
    wire(g, [(438.57, 90.14), (438.57, 105.13), (425.78, 105.13), (425.78, 118.13)])
    wire(g, [(626.25, 261.62), (626.25, 273.96), (676.01, 273.96), (676.01, 261.73)])


def fifo(g, x, y):
    bank(g, x, y, 81.81, 16.11, 4, 1, "orange")
    box(g, x + 102.65, y, 20.45, 16.11, "orange")
    wire(g, [(x + 81.81, y + 8.44), (x + 103.02, y + 8.44)])


def initialization(root):
    g = group(root, "kmeans-initialization")
    box(g, *LAYOUT["initialization"], "orange", weight=2.22)
    fifo(g, 732.25, 192.69)
    bank(g, 891.73, 126.14, 17.18, 149.36, 1, 5, "lime")
    for r in range(5):
        min_comparator(g, 897.43, 134.07 + 30.0 * r, 5.57, 15.15)
        y = 141.09 + r * 29.91
        wire(g, [(922.66, y), (908.91, y)])
    for x in [922.66, 997.57]:
        bank(g, x, 126.14, 17.18, 149.36, 1, 5)
        for r, s in enumerate("top-M"):
            text(g, x + 8.59, 145.07 + r * 29.91, s, 11.2, text_anchor="middle")
    for y in [141.09, 171, 260.55]:
        branch = (y + 200.67) / 2
        wire(g, [(877.69, 200.67), (877.69, branch), (891.73, branch), (891.73, y)])
    wire(g, [(877.69, 200.67), (877.69, 229.75), (892.04, 229.75)])
    wire(g, [(845.13, 192.69), (845.13, 106.6), (931.25, 106.6), (931.25, 126.14)])
    wire(g, [(854.92, 201.13), (877.35, 201.13)])
    wire(g, [(946.57, 139.36), (946.57, 265.18)], "shift")
    wire(g, [(968.01, 201.03), (997.57, 201.03)])
    wire(g, [(688.25, 189.88), (710.34, 189.88), (710.34, 200.67), (732.25, 200.67)])
    g = group(root, "random-selection")
    box(g, 75.96, 60.91, 193.13, 31.03, rx=5.4)
    wire(g, [(75.96, 76.43), (43.69, 76.43)], "red")
    wire(g, [(1042.66, 230.94), (1014.75, 230.94)], "red")
    wire(g, [(43.69, 171.95), (30.07, 171.95), (30.07, 29.43), (584.86, 29.43), (584.86, 64.65)], "red")


def lloyd(root):
    g = group(root, "lloyd-iteration")
    box(g, *LAYOUT["lloyd"], "gold", weight=2.22)
    fifo(g, 732.91, 307.58)
    wire(g, [(714.6, 200.7), (714.6, 315.95), (732.91, 315.95)])
    wire(g, [(856.35, 315.95), (875.15, 315.95)], "ochre")
    grid(g, 886.96, 303.19, 128.16, 66.06, 8, ROWS[:4])
    bank(g, 1020.72, 303.19, 16.03, 66.06, 1, 4)
    for x, y, w in [(741.87, 369.25, 127.49), (741.99, 418.27, 128.17)]:
        bank(g, x, y, w, 16.51, 8, 1)
    wire(g, [(43.69, 216.32), (30.07, 216.32), (30.07, 426.87), (741.99, 426.87)], "ochre")
    operator(g, 805.82, 401.96, 4.72, 4.72)
    wire(g, [(886.97, 341.96), (806.07, 341.96), (806.07, 369.25)], "ochre")
    wire(g, [(805.82, 385.4), (805.82, 397.91)])
    wire(g, [(805.82, 418.92), (805.82, 406.41)])
    wire(g, [(810.55, 401.96), (874.63, 401.96), (874.63, 347.95), (887.28, 347.95)], "ochre")
    grid(g, 918.07, 401.98, 82.14, 42.37, 8, ROWS[:4])
    box(g, 952.41, 380.01, 13.46, 10.62, "purple", rx=1.6)
    line(g, [(956.15, 387.82), (959.14, 387.82), (959.14, 382.62), (962.14, 382.62)], "purple")
    wire(g, [(959.17, 369.56), (959.17, 380.01)], "purple")
    wire(g, [(959.18, 390.73), (959.18, 402.07)], "purple")
    wire(g, [(1028.75, 369.25), (1028.75, 385.32), (965.87, 385.32)], "purple")
    wire(g, [(1000.21, 422.92), (1052.17, 422.92), (1052.17, 70.76), (1044.8, 70.76)], "purple")


def captions(root):
    g = group(root, "component-labels")
    for x, y, s, size in [
        (107.96, 111.36, "Current Class HVs", 13.34),
        (634.12, 51.49, "Centroid HVs (Merged Class HVs", 13.31),
        (858.59, 51.49, ")", 13.31),
        (333.93, 274.76, "Bitwise XOR Array", 13.31),
        (465.28, 274.64, "Adder", 13.31),
        (509.17, 274.79, "LDB", 12.6),
        (563.54, 276.06, "LDB", 13.34),
        (616.84, 113.77, "MC", 13.31),
        (661.4, 113.69, "GDB", 11.89),
        (757.49, 189.88, "FIFO", 13.31),
        (890.2, 120.58, "MC", 13.31),
        (786.17, 155.64, "Insertion", 13.31),
        (724.99, 275.6, "kMeans++ Initialization", 14.76),
        (758.95, 303.92, "FIFO", 13.31),
        (896.3, 301.68, "Next Centroid Acc", 12.6),
        (1017.58, 301.73, "Cnt", 12.6),
        (742.2, 365.02, "Class HV", 13.31),
        (741.21, 415.24, "Centroid", 13.34),
        (904.61, 457.71, "Next Centroid HV", 13.31),
        (725.34, 455.58, "Lloyd Iteration", 14.73),
        (315.18, 302.62, "LDB/GDB = Local/Global Distance Buffer, MC = Min Comp", 12.63),
        (247.52, 453.91, "Cluster Merge Unit", 20.76),
    ]:
        text(g, x, y, s, size)
    text(g, 0, 0, "LFSR RNG", 13.3, transform="translate(142.84 81.1) scale(.879 1)")
    text(g, 960.88, 220.17, "SHIFT", 12.6, transform="rotate(-90 960.88 220.17)")
    for x, y, s in [
        (228.42, 111.36, "C"),
        (846.34, 51.49, "C′"),
        (310.68, 337.63, "p"),
        (99.97, 419.99, "p"),
    ]:
        text(g, x, y, s, 13.31, family="serif", font_style="italic")
    for x, y, s in [(319.02, 340.29, "k"), (108.31, 422.65, "w")]:
        text(g, x, y, s, 9.76, family="serif", font_style="italic")
    for x, y, s, size in [
        (749.65, 221.36, "(dist, idx)", 12.6),
        (731.65, 335.11, "(dist, idx, center)", 12.6),
        (838.46, 199.81, "dist,", 5.85),
        (840.77, 206.91, "idx", 5.85),
        (841.1, 312.4, "dist,", 4.44),
        (841.63, 317.73, "idx,", 4.44),
        (839.32, 322.87, "center", 4.44),
    ]:
        text(g, x, y, s, size, family="serif", bold=False)


STEPS = [
    ("green", 549.47, 276.68, 339.42, 315.43),
    ("grey", 702.72, 285.82, 339.42, 339.28),
    ("orange", 977.53, 280.23, 339.42, 365.33),
    ("red", 63.52, 65.61, 339.3, 387.76),
    ("red", 1031.79, 220.18, 339.3, 402.58),
    ("red", 575.68, 39.45, 339.3, 417.59),
    ("ochre", 866.45, 327.56, 537.26, 330.91),
    ("ochre", 220.7, 417.23, 537.38, 346),
    ("ochre", 864.44, 351.93, 537.17, 361.71),
    ("purple", 941.9, 385.1, 538.37, 392.02),
]


def annotations(root):
    g = group(root, "numbered-dataflow")
    for i, (col, x, y, lx, ly) in enumerate(STEPS, 1):
        for cx, cy in [(x, y), (lx, ly)]:
            radius = 6.99 if i < 10 else (6.25 if cx == x else 7.29)
            element(g, "circle", cx=cx, cy=cy, r=radius, fill=color(col))
            size = 9.4 if i < 10 else radius * 1.2
            text(g, cx, cy + size * 0.35, str(i), size, "white", bold=False, text_anchor="middle")
    for x, y, col in [(346.94, 387.63, "red"), (546.53, 330.35, "ochre")]:
        path(
            g, f"M{x} {y} q3.1 0 3.1 2.8 v10 q0 2.8 3.05 2.8 q-3.05 0 -3.05 2.8 v10 q0 2.8 -3.1 2.8", col
        )
    # Word groups retain the original justification within each legend line.
    for baseline, col, runs in [
        (318.69, "green", [(349.54, "Distance"), (395.52, "to centroid"), (452.12, "for")]),
        (
            336.74,
            "grey",
            [
                (349.85, "Compute"),
                (397.57, "min"),
                (419.04, "dist"),
                (440.33, "to"),
                (453.11, "all"),
                (467.83, "centroids"),
            ],
        ),
        (
            349.20,
            "grey",
            [(349.85, "for"), (381.07, "class"), (409.99, "HVs (Lloyd"), (466.95, "Iteration)")],
        ),
        (
            363.85,
            "orange",
            [
                (349.29, "Compute"),
                (397.01, "current"),
                (435.54, "min"),
                (457.01, "dist"),
                (478.48, "of"),
                (491.25, "all"),
            ],
        ),
        (
            376.27,
            "orange",
            [(349.29, "class"), (378.03, "HVs, top-M"), (435.19, "sort"), (457.72, "(Initialization)")],
        ),
        (
            400.19,
            "red",
            [
                (355.81, "LFSR"),
                (385.66, "gen RNG to"),
                (445.45, "select"),
                (477.74, "next"),
                (502.05, "init"),
            ],
        ),
        (412.61, "red", [(355.81, "centroid"), (399.67, "via"), (417.06, "top-M"), (448.29, "sampling")]),
        (336.43, "ochre", [(555.98, "Class"), (586.5, "HV assigned")]),
        (348.85, "ochre", [(555.98, "to"), (568.76, "its"), (583.84, "cluster"), (620.95, "is acc")]),
        (361.27, "ochre", [(555.98, "to"), (568.76, "update"), (605.51, "centroid")]),
        (383.40, "purple", [(552.46, "Binarize"), (595.75, "centroids")]),
        (395.83, "purple", [(552.46, "after"), (578.01, "all"), (592.56, "class"), (621.48, "HVs")]),
        (408.28, "purple", [(552.46, "clustered,"), (604.45, "repeat")]),
    ]:
        node = text(g, runs[0][0], baseline, "", 10.29, col)
        for x, word in runs:
            element(node, "tspan", x=x).text = word + " "
    for x, y, c in [(468.97, 318.69, "green"), (366.7, 349.2, "grey")]:
        text(g, x, y, "p", 10.29, c, "serif", font_style="italic")
        text(g, x + 6.39, y + 2.16, "k", 7.63, c, "serif", font_style="italic")


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}"
    )
    element(root, "title").text = "ImageHD — Cluster Merge Unit"
    defs = element(root, "defs")
    for col in ["bus", "red", "ochre", "purple", "shift"]:
        marker = element(
            defs,
            "marker",
            id=f"tip-{col}",
            markerWidth=6,
            markerHeight=6,
            refX=5.92,
            refY=2.96,
            markerUnits="userSpaceOnUse",
            orient="auto",
            overflow="visible",
        )
        element(marker, "polygon", points="0,0 5.92,2.96 0,5.92", fill=color(col))
    box(root, 0, 0, w, h, "none", "white")
    box(root, *LAYOUT["frame"], rx=5.47)
    inputs(root)
    distance_engine(root)
    initialization(root)
    lloyd(root)
    captions(root)
    annotations(root)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
