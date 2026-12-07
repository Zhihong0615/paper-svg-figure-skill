"""Draw TensorPrism Figure 2 with editable SVG geometry. Run with python3 draw.py."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff",
    "black": "#000000",
    "box": "#f2f2f2",
    "lightbox": "#f4f4f4",
    "edge": "#032433",
    "P": "#f2e0eb",
    "E": "#ffebdf",
    "R": "#ebc4bd",
    ".": "#ffffff",
    "B": "#ffa3a5",
    "C": "#fff2cc",
    "green": "#00b050",
    "red": "#bf0000",
    "gray_side": "#cccccc",
    "peach_side": "#ccb8ac",
    "rose_side": "#be9e98",
    "purple_side": "#c3b4be",
    "purple_top": "#f4e6f0",
    "rose_top": "#f0d0ca",
    "pink_side": "#cc8385",
    "pink_top": "#ffb4b7",
    "gold_top": "#fff4d7",
    "gold_side": "#ccc3a5",
}
FONTS = {"sans": "Liberation Sans", "math": "DejaVu Serif"}
LAYOUT = {
    "canvas": (993, 702),
    "cell": 20.466,
    "grid_stroke": 1.42,
    "font_size": 17.055,
    "tensor_origins": (67.3, 217.85, 399.68),  # x of the front-left corner
    "left_A": [(154.15, 307.59), (155.90, 506.33)],
    "left_B": [(418.71, 305.19), (422.57, 503.92)],
    "tile_A": [(603.29, 79.51, 189.07), (605.64, 369.89, 478.85)],
    "tile_B": [(736.82, 94.12, 217.31), (726.75, 383.41, 494.03)],
    "tile_C": [(847.81, 79.05, 189.90), (838.07, 369.32, 480.16)],
}
# A fiber is the three K coordinates at a single (i,j), stored in J-major order.
FIBERS = ("P..", "..P", "PP.", ".E.", "..E", "..E", "..R", ".RR", ".R.")
ORDERS = (tuple(range(9)), (0, 3, 6, 1, 4, 7, 2, 5, 8))


def node(parent, tag, **attrs):
    def value(v):
        return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)

    return ET.SubElement(parent, tag, {k.replace("_", "-"): value(v) for k, v in attrs.items()})


def group(p, name):
    return node(p, "g", id=name)


def rect(p, x, y, w, h, color, **attrs):
    return node(p, "rect", x=x, y=y, width=w, height=h, fill=PALETTE.get(color, color), **attrs)


def path(p, d, color="black", width=1.42, **attrs):
    return node(p, "path", d=d, fill="none", stroke=PALETTE[color], stroke_width=width, **attrs)


def label(p, x, y, content, size=None, bold=False, italic=False, color="black", angle=0):
    style = {}
    if bold:
        style["font_weight"] = "bold"
    if italic:
        style["font_style"] = "italic"
    if angle:
        style["transform"] = f"rotate({angle} {x} {y})"
    t = node(p, "text", x=x, y=y, font_size=size or LAYOUT["font_size"], fill=PALETTE[color], **style)
    t.text = content
    return t


def grid(p, name, x, y, rows, transposed=False):
    g = group(p, name)
    cell = LAYOUT["cell"]
    # Small overlap at butt joints reproduces the shared borders of the tiles.
    track_offsets = (0, 0, 0.156, 0.312, 0.312, 0.468, 0.468, 0.468, 0.624)
    for i, row in enumerate(rows):
        for j, color in enumerate(row):
            dx = 0 if transposed else track_offsets[min(j, len(track_offsets) - 1)]
            dy = (track_offsets[i] if len(rows) == 5 else 0.156 * (i >= 3)) if transposed else 0
            rect(
                g,
                x + j * cell - dx,
                y + i * cell - dy,
                cell,
                cell,
                color,
                stroke=PALETTE["black"],
                stroke_width=LAYOUT["grid_stroke"],
            )


def polygon(p, pts, fill, **style):
    node(p, "polygon", points=" ".join(f"{x:.3f},{y:.3f}" for x, y in pts), fill=PALETTE[fill], **style)


def tensor(p, name, x, fronts, tops, sides):
    """Project three visible tiled faces with a 45-degree receding axis."""
    g = group(p, "tensor-" + name)
    # B is a single sheet. Its original front face is slightly shorter than A and C.
    if name == "B":
        edges_x = (0, 23.40, 46.96, 71.14)
        edges_y = (98.54, 122.51, 145.62, 169.79)
    else:
        edges_x = (0, 23.95, 47.83, 72.00)
        edges_y = (98.25, 122.00, 145.95, 170.12)
    depth = 8.03
    pen = dict(stroke=PALETTE["edge"], stroke_width=2.13, stroke_linejoin="round")
    for r, row in enumerate(fronts):
        for c, color in enumerate(row):
            rect(
                g,
                x + edges_x[c],
                edges_y[r],
                edges_x[c + 1] - edges_x[c],
                edges_y[r + 1] - edges_y[r],
                color,
                **pen,
            )
    for d, row in enumerate(tops):
        for c, color in enumerate(row):
            u, v = x + edges_x[c] + d * depth, edges_y[0] - d * depth
            step = edges_x[c + 1] - edges_x[c]
            polygon(
                g,
                [(u, v), (u + step, v), (u + step + depth, v - depth), (u + depth, v - depth)],
                color,
                **pen,
            )
    for r, row in enumerate(sides):
        for d, color in enumerate(row):
            u, v = x + edges_x[-1] + d * depth, edges_y[r] - d * depth
            height = edges_y[r + 1] - edges_y[r]
            polygon(
                g,
                [(u, v), (u + depth, v - depth), (u + depth, v + height - depth), (u, v + height)],
                color,
                **pen,
            )


def brace(p, x, y, length, height, angle=0):
    """A shallow curly dimension brace, in local axis coordinates."""
    g = node(p, "g", transform=f"translate({x} {y}) rotate({angle})")
    m, r = length / 2, abs(height) / 6
    path(
        g,
        f"M0 0 Q0 {height} {r} {height} H{m - r} "
        f"Q{m} {height} {m} {2 * height} Q{m} {height} {m + r} {height} "
        f"H{length - r} Q{length} {height} {length} 0",
    )


def cross(p, x, y):
    g = node(p, "g", transform=f"translate({x} {y})")
    arm = [(0, -3.94), (4, -8.18), (7.92, -4.48), (3.70, 0)]
    outline = arm + [(u, -v) for u, v in reversed(arm[:-1])]
    outline += [(-u, v) for u, v in reversed(outline[1:-1])]
    polygon(g, outline, "black", stroke=PALETTE["black"], stroke_width=2.13)


def equals(p, x, y):
    for dy in [0, 10.1]:
        rect(p, x, y + dy, 23.16, 8.85, "black")


def banner(p, x, y, w, h, light=True):
    rect(p, x, y, w, h, "lightbox" if light else "box", stroke=PALETTE["box"], stroke_width=2.13)


def equation(p, x, y, matrix=False):
    parts = [
        ("C", 0, False),
        ("M,L" if matrix else "I,J,L", 12.26, True),
        ("=A", 31.8 if matrix else 35.17, False),
        ("M,K" if matrix else "I,J,K", 54.01 if matrix else 57.38, True),
        ("×", 74.79 if matrix else 81.54, False),
        ("B", 87.05 if matrix else 93.8, False),
        ("K,L", 99.31 if matrix else 106.06, True),
    ]
    for s, dx, sub in parts:
        label(p, x + dx, y + (2.73 if sub else 0), s, 11.37 if sub else 17.055, bold=s != "×")


def contraction(p):
    g = group(p, "tensor-contraction")
    banner(g, 178.68, 32.01, 212.42, 38.33)
    equation(g, 218.63, 57.79)
    a, b, c = LAYOUT["tensor_origins"]
    tensor(
        g,
        "A",
        a,
        ["P..", "..P", "PP."],
        [["purple_top", ".", "."], [".", "E", "."], [".", ".", "rose_top"]],
        [
            ["gray_side", "gray_side", "rose_side"],
            ["purple_side", "peach_side", "gray_side"],
            ["gray_side", "peach_side", "gray_side"],
        ],
    )
    tensor(g, "B", b, ["BBB"] * 3, [["pink_top"] * 3], [["pink_side"]] * 3)
    tensor(g, "C", c, ["CCC"] * 3, [["gold_top"] * 3] * 3, [["gold_side"] * 3] * 3)
    cross(g, 195.65, 127.23)
    equals(g, 336.54, 124.47)
    for x, y, l, h, ang in [
        (66.5, 95.8, 75.4, 9.06, 90),
        (68.35, 173, 65.05, 4.15, 0),
        (140.34, 171.56, 36.93, 6.25, -44.58),
        (297.8, 90.34, 75.42, -9.06, 90),
        (219.12, 173.98, 65.06, 4.15, 0),
        (397.43, 95.08, 75.42, 9.06, 90),
        (400.67, 172.69, 65.05, 4.15, 0),
        (472.71, 171.56, 36.93, 6.25, -44.58),
    ]:
        brace(g, x, y, l, h, ang)
    for x, y, s in [
        (32.72, 136.58, "I"),
        (94.55, 200.02, "K"),
        (168.48, 172.05, "J"),
        (318.84, 134.53, "K"),
        (247.81, 204.12, "L"),
        (365.09, 136.58, "I"),
        (429.69, 197.98, "L"),
        (499.48, 173.42, "J"),
    ]:
        label(g, x, y, s, italic=True)
    for x, y, s in [
        (75, 239.59, "Tensor A"),
        (216.93, 240.27, "Tensor B"),
        (401.76, 236.52, "Tensor C"),
    ]:
        label(g, x, y, s)


def ij(p, x, y, fiber, vertical=False):
    g = node(p, "g", transform=f"translate({x} {y}) rotate({-90 if vertical else 0})")
    for dx, dy, s in [
        (0, 0, "I"),
        (4.8, 2.8, str(fiber % 3)),
        (11.19, 0, "J"),
        (19.72, 2.8, str(fiber // 3)),
    ]:
        label(g, dx, dy, s, 11.37 if dy else 17.055)


def k_labels(p, x, baselines, start=0):
    for i, y in enumerate(baselines, start):
        label(p, x, y, "K")
        label(p, x + 11.37, y + 2.85, str(i), 11.37)


def unfold(p, mode):
    g = group(p, f"unfolding-{mode + 1}")
    order = ORDERS[mode]
    grid(
        g,
        "fibers-by-column-" + str(mode),
        *LAYOUT["left_A"][mode],
        list(zip(*(FIBERS[n] for n in order))),
    )
    bx, by = LAYOUT["left_B"][mode]
    grid(g, "dense-operand-" + str(mode), bx, by, ["BBB"] * 3)
    brace(g, bx - 0.36, by - 3.62, 58.55, -9.03)
    label(g, 445.77 if mode else 441.97, 477.68 if mode else 269.95, "L", 19.90, italic=True)
    for i, x in enumerate([170.27, 190.51, 211.6, 231.82, 252.05, 273.14, 291.73, 311.96, 333.05]):
        ij(g, x, 501.7 if mode else 300.31, order[i], True)
    k_labels(
        g, 137.60 if mode else 130.30, [517.25, 541.12, 563.64] if mode else [319.07, 342.95, 365.46]
    )
    k_labels(g, 403.12 if mode else 396.93, [514.52, 538.4, 560.57] if mode else [316, 339.88, 362.39])
    cross(g, 377.36 if mode else 375.62, 534.62 if mode else 335.88)
    label(g, 239.38, 463.7 if mode else 265.52, "M=IJ" if mode else "M=JI", bold=True)
    banner(g, 151.27, 587.06 if mode else 392.53, 348.94, 36.25, False)
    einsum = "IJK,KL->IJL" if mode else "JIK,KL->JIL"
    label(g, 201.53, 610.71 if mode else 415.60, f"Unfolding {mode + 1}: Einsum: {einsum}")


def tiles(p, mode):
    g = group(p, f"matrix-partition-{mode + 1}")
    a, b, c = (LAYOUT["tile_" + key][mode] for key in "ABC")
    fibers = [FIBERS[n] for n in ORDERS[mode]]
    for j in range(2):
        grid(
            g,
            f"sparse-{mode}-{j}",
            a[0],
            a[j + 1],
            fibers[:5] if j == 0 else fibers[5:],
            transposed=True,
        )
        grid(
            g,
            f"operand-{mode}-{j}",
            b[0] + (0.32 if mode and j else 0),
            b[j + 1],
            ["BBB"] * (2 if j and not mode else 3),
        )
        grid(g, f"output-{mode}-{j}", c[0], c[j + 1], ["CCC"] * (5 - j), transposed=True)
    baselines = (
        [382.85, 402.98, 424.13, 444.25, 464.38, 487.91, 510.77, 532.26, 554.09]
        if mode
        else [93.6, 113.73, 134.87, 155, 175.12, 203.09, 221.51, 243, 264.83]
    )
    for y, fiber in zip(baselines, ORDERS[mode]):
        ij(g, 574.11 if mode else 569.19, y, fiber)
    for i, dx in enumerate([0, 22.11, 43.72]):
        k_labels(g, (608.90 if mode else 605.57) + dx, [578.30 if mode else 287.35], i)
    if mode:
        k_labels(g, 707, [395.48, 419.01, 441.52])
        k_labels(g, 707.32, [505.99, 529.87, 552.04])
    else:
        k_labels(g, 718.23, [106.22, 130.10, 152.61])
        k_labels(g, 718.03, [231.41, 253.92], 1)
    for x, y in [(692.81, 425.35), (693.98, 522.20)] if mode else [(692.44, 135.09), (693.60, 231.93)]:
        cross(g, x, y)
    for x, y in [(802.05, 412.27), (801.74, 515.13)] if mode else [(811.79, 122), (811.48, 224.86)]:
        equals(g, x, y)
    path(
        g,
        "M905.02 474.26 L581.97 476.5" if mode else "M922.17 185.21 H574.77",
        stroke_dasharray="11.37 4.26 1.42 4.26",
    )
    label(g, 699.85 if mode else 703.84, 605.25 if mode else 307.13, f"Unfolding {mode + 1}", 19.9)


def annotations(p):
    g = group(p, "reuse-and-size-annotations")
    for x, y, w, h, light in [
        (66.65, 303.98, 30.23, 243.44, True),
        (644.22, 42.15, 73.25, 27.04, True),
        (687.50, 328.49, 102.69, 32.18, True),
        (943.38, 240.98, 28.62, 170.74, False),
    ]:
        banner(g, x, y, w, h, light)
    for x, y, s, c, angle in [
        (87.17, 531.57, "Different sparsity patterns", "red", -90),
        (656.64, 59.49, "Reuse", "green", 0),
        (695.9, 349.43, "Lost reuse", "red", 0),
        (952.29, 266.88, "Size explosion", "red", 90),
    ]:
        label(g, x, y, s, bold=True, color=c, angle=angle)
    for x, y, c in [
        (603.29, 79.51, "green"),
        (603.29, 120.13, "green"),
        (607.88, 369.89, "red"),
        (605.64, 498.90, "red"),
    ]:
        rect(g, x, y, 20.47, 20.47, "none", stroke=PALETTE[c], stroke_width=4.26)
    # Arrow tips are in user-space units, independent of the shaft width.
    for d, c, both in [
        ("M120 337.6 C108.3 337.6 97.2 369 96.35 406.8", "red", False),
        ("M127.28 535.96 C111.8 535.96 99.1 498.2 98.05 451.5", "red", False),
        ("M909.17 170.65 C933.5 170.65 955.7 200.6 957.55 240.98", "red", False),
        ("M899.43 490.5 C928.3 490.5 955 454.9 957.58 411.72", "red", False),
        ("M624.8 89.74 C640.6 98.8 640.6 120.9 624.8 130.52", "green", True),
        ("M643.69 89.74 L683.45 67.29", "green", False),
        ("M629.05 380.12 C643.7 400.1 646.1 489.1 626.11 509.56", "red", True),
        ("M635.55 390.5 L678.96 344.02", "red", False),
    ]:
        opts = {"marker_end": f"url(#{c}-tip)"}
        if both:
            opts["marker_start"] = opts["marker_end"]
        path(g, d, c, 2.13, **opts)


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
        attrib={"font-family": FONTS["sans"]},
    )
    node(svg, "title").text = "Effects of matrix tiling on two sparse tensor unfoldings"
    defs = node(svg, "defs")
    for color in ["green", "red"]:
        m = node(
            defs,
            "marker",
            id=color + "-tip",
            markerWidth=9,
            markerHeight=9,
            refX=8.5,
            refY=4.25,
            orient="auto-start-reverse",
            markerUnits="userSpaceOnUse",
        )
        polygon(m, [(0, 0), (8.5, 4.25), (0, 8.5)], color)
    rect(svg, 0, 0, w, h, "white")
    left = group(svg, "panel-a")
    contraction(left)
    right = group(svg, "panel-b")
    banner(right, 745.25, 30.65, 212.42, 38.32)
    equation(right, 788.57, 56.42, True)
    for mode in range(2):
        unfold(left, mode)
        tiles(right, mode)
    annotations(svg)
    path(svg, "M523.9 20.95 V681.75", width=2.13, stroke_dasharray="8.53 6.40")
    label(left, 19.18, 663.92, "(a) Two matrices across different unfolding modes", 22.74)
    label(right, 575.35, 643.45, "(b) Traditional matrix partition in", 22.74)
    label(right, 597.76, 670.74, "two different unfolding ways", 22.74)
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
