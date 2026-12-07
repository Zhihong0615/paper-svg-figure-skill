"""Draw the four representations of the Figure 8 sparse graph in pixel units."""

from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "frame": "#404040",
    "outline": "#042433",
    "nonzero": "#c4daed",
    "vertex": "#f2f2f2",
    "band": "#f7dfaa",
    "graph_edge": "#156082",
    "pull": "#099b4b",
}
FONTS = {"label": "Liberation Sans", "index": "Liberation Sans"}
LAYOUT = {
    "size": (1039, 510),
    # Left, top, right, bottom, corner radius
    "panels": {
        "graph": (21.70, 22.42, 319.30, 296.39, 6.15),
        "matrix": (323.79, 22, 525.69, 295.97, 4.4),
        "traditional": (21.31, 302.57, 525.38, 488.38, 3.6),
        "bidirectional": (530.73, 22.07, 1017.5, 488.38, 4.5),
    },
    "tile": (347.27, 64.48, 40.84),
    "fiber_radius": 19.345,
    "graph_radius": 21.01,
}
MATRIX = ((0, 1, 1, 0), (1, 0, 1, 1), (0, 1, 0, 0), (0, 1, 1, 0))

# Each rank stores (index, center x, center y) in traversal order.
TRADITIONAL = [
    [(0, 175.64, 355.82), (1, 294.12, 356.44), (2, 390.54, 357.20), (3, 473.35, 357.21)],
    [
        (1, 150.04, 417.8),
        (2, 198.01, 419.26),
        (0, 249.60, 419.66),
        (2, 293.72, 419.17),
        (3, 338.64, 419.66),
        (1, 389.56, 419.17),
        (1, 448.45, 420),
        (2, 492.93, 419.66),
    ],
]
BFT = [
    [(0, 711.72, 118.40), (1, 805.29, 118.40)],
    [(1, 681.36, 211.65), (0, 760.77, 211.65), (2, 804.90, 211.15), (3, 849.81, 211.65)],
    [(2, 652.46, 305.49), (3, 711.72, 303.60), (2, 761.06, 302.44), (2, 850.65, 301.55)],
]


def element(parent, tag, **attrs):
    props = {
        k.replace("_", "-"): str(round(v, 3) if isinstance(v, float) else v)
        for k, v in attrs.items()
        if v is not None
    }
    return ET.SubElement(parent, tag, props)


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, left, top, right, bottom, radius=0, fill="none", stroke="none", dash=None):
    return element(
        g,
        "rect",
        x=left,
        y=top,
        width=right - left,
        height=bottom - top,
        rx=radius,
        fill=PALETTE.get(fill, fill),
        stroke=PALETTE.get(stroke, stroke),
        stroke_width=2.015,
        stroke_dasharray=dash,
    )


def text(g, x, y, content, size=24.18, width=None, role="label", anchor="start", tracking=None):
    if content == "*":
        x += 1
        y += 0.25
    if role == "index" and content in (0, 1, 2, 3):
        # Optical offsets align the substituted font's tabular numerals.
        x += (0.05, 0.20, -0.25, -0.68)[int(content)]
        size += (0.45, 0.35, -0.05, 0.2)[int(content)]
    t = element(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS[role],
        font_size=size,
        text_anchor=anchor,
        textLength=width,
        letter_spacing=tracking,
        lengthAdjust="spacingAndGlyphs" if width else None,
    )
    t.text = str(content)


def dot(g, x, y, r, color, border=None):
    element(
        g,
        "circle",
        cx=x,
        cy=y,
        r=r,
        fill=PALETTE[color],
        stroke=PALETTE.get(border),
        stroke_width=2.015 if border else None,
    )


def arrow(
    g, start, end, color="ink", width=2.35, head=13.43, both=False, dashed=False, origin=False
):
    """Explicit triangular heads keep tip and shaft sizes independent."""
    x, y = start
    u, v = end
    length = hypot(u - x, v - y)
    dx, dy = (u - x) / length, (v - y) / length
    inset = head * 0.9
    element(
        g,
        "line",
        x1=x + (dx * inset if both else 0),
        y1=y + (dy * inset if both else 0),
        x2=u - dx * inset,
        y2=v - dy * inset,
        stroke=PALETTE[color],
        stroke_width=width,
        stroke_dasharray="5.37 4.03" if dashed else None,
    )
    heads = [(u, v, dx, dy)]
    if both:
        heads.append((x, y, -dx, -dy))
    for tx, ty, hx, hy in heads:
        bx, by = tx - head * hx, ty - head * hy
        points = [
            (tx, ty),
            (bx - head * hy / 2, by + head * hx / 2),
            (bx + head * hy / 2, by - head * hx / 2),
        ]
        element(
            g,
            "polygon",
            points=" ".join(f"{a:.3f},{b:.3f}" for a, b in points),
            fill=PALETTE[color],
        )
    if origin:
        dot(g, x, y, 4.03, color)


def highlight(g, bounds, radius=8, double=False):
    template = "5.4 5.4" if double else "2.015 2.015"
    x, y, u, v = bounds
    for k in (0, 4) if double else (0,):
        box(g, x + k, y + k, u - k, v - k, max(1, radius - k), stroke="ink", dash=template)


def nodes(g, ranks, graph=False):
    radius = LAYOUT["graph_radius" if graph else "fiber_radius"]
    for i, rank in enumerate(ranks):
        row = group(g, f"{g.get('id')}-rank-{i + 1}")
        for value, x, y in rank:
            dot(row, x, y, radius, "nonzero" if graph else "vertex", "outline")
            text(
                row,
                x,
                y + (9.55 if graph else 8.65),
                value,
                24.4 if graph else 23.1,
                role="index",
                anchor="middle",
            )


def graph(g):
    h = group(g, "graph-highlights")
    highlight(h, (71.43, 158.48, 142.06, 215.52), 12.5)
    highlight(h, (190.6, 54.12, 258.52, 218.8), 11, True)
    nodes(
        g,
        [[(0, 103.67, 83.25), (2, 225.9, 82.55)], [(1, 103.67, 191.36), (3, 225.19, 191.46)]],
        True,
    )
    e = group(g, "graph-arcs")
    for start, end, both in [
        ((204.89, 82.54), (124.68, 83.25), False),
        ((103.67, 104.26), (103.67, 170.36), True),
        ((118.52, 176.51), (211.05, 97.4), True),
        ((124.68, 191.36), (204.18, 191.46), True),
        ((225.9, 103.55), (225.19, 170.45), False),
    ]:
        arrow(e, start, end, "graph_edge", 3.36, 10.08, both)
    text(g, 62.6, 173, "*", 42)


def matrix(g):
    grid = group(g, "matrix-cells")
    x, y, s = LAYOUT["tile"]
    for i, row in enumerate(MATRIX):
        for j, nz in enumerate(row):
            left = x + j * s + (0.60 if (i, j) == (3, 0) else 0)
            top = y + i * s
            box(
                grid,
                left,
                top,
                left + s,
                top + s,
                fill="nonzero" if nz else "paper",
                stroke="outline",
            )
    for i, (cx, by) in enumerate(
        zip([367.45, 410.4, 452.61, 493.01], [58.99, 58.99, 58.34, 58.99])
    ):
        text(g, cx, by, i, 26.8, role="index", anchor="middle")
    for i, y in enumerate([96.06, 135.39, 176.98, 218.24]):
        text(g, 335.95, y, i, 26.8, role="index", anchor="middle")
    highlight(g, (383.50, 56.55, 432.93, 237.1))
    highlight(g, (418.27, 94.55, 521.62, 155.33), 9, True)
    for start, end, color in [
        ((407.36, 85.79), (407.36, 215.48), "ink"),
        ((415.14, 85.59), (458.35, 85.59), "pull"),
        ((415.14, 170.07), (489.68, 170.07), "pull"),
    ]:
        arrow(g, start, end, color, origin=True)
    text(g, 370.9, 263.9, "*", 42)


def connect(g, ranks, level, edges):
    """Each edge specifies parent, child, and the attachment angle on the parent."""
    r = LAYOUT["fiber_radius"]
    for parent, child, offset in edges:
        _, x, y = ranks[level][parent]
        _, cx, cy = ranks[level + 1][child]
        arrow(
            g,
            (x + r * offset, y + r * (1 - offset**2) ** 0.5),
            (cx, cy - r),
            "pull" if level else "ink",
        )


def traditional(g):
    for y in [330.06, 393.24]:
        box(g, 26.45, y, 519.92, y + 55.9, 9.32, "band")
    nodes(g, TRADITIONAL)
    connect(
        g,
        TRADITIONAL,
        0,
        [
            (0, 0, -0.707),
            (0, 1, 0.707),
            (1, 2, -0.707),
            (1, 3, 0),
            (1, 4, 0.707),
            (2, 5, 0),
            (3, 6, -0.707),
            (3, 7, 0.707),
        ],
    )
    for x, y in [(128.88, 393.31), (367.97, 395.05), (426.02, 395.05)]:
        highlight(g, (x, y, x + 43.43, y + 47.56), 8)
    for start, end in [
        ((144.6, 392.04), (136.36, 332.39)),
        ((365.7, 392.05), (338.4, 330.06)),
        ((432.06, 391.78), (415.05, 327.12)),
    ]:
        arrow(g, start, end, width=1.34, dashed=True)
    for x in [119.35, 356.2, 412.66]:
        text(g, x, 468.3, "*", 42)


def bidirectional(g):
    for x, y, w in [(534.92, 86.96, 338.93), (534.9, 176.87, 339.25), (534.09, 270.36, 339.25)]:
        box(g, x, y, x + w, y + 67.70, 11.28, "band")
    nodes(g, BFT)
    connect(g, BFT, 0, [(0, 0, -0.707), (1, 1, -0.707), (1, 2, 0), (1, 3, 0.707)])
    connect(g, BFT, 1, [(0, 0, 0), (0, 1, 0), (1, 2, 0), (3, 3, 0)])
    highlight(g, (737.94, 187.43, 873.36, 234.46))
    highlight(g, (626.91, 278.44, 736.66, 328.85), 10, True)
    arrow(g, (581.95, 156.44), (582.02, 177.45), origin=True)
    arrow(g, (582.02, 242.55), (581.99, 270.45), "pull", origin=True)
    for start, end in [
        ((757.24, 188.34), (747.88, 70.72)),
        ((681.8, 327.15), (711.72, 362.22)),
        ((556.36, 333.88), (620.2, 408.02)),
    ]:
        arrow(g, start, end, width=1.34, dashed=True, origin=start[0] < 600)
    element(
        g,
        "path",
        d="M872.2 164 Q880 170 878.7 223 Q878 242 875.1 248",
        stroke=PALETTE["graph_edge"],
        stroke_width=2,
        fill="none",
    )
    arrow(g, (875.2, 248.1), (871.43, 254.46), "graph_edge", 2, 8)
    text(g, 719.03, 221.7, "*", 42)


# Labels use measured baseline and available width in the original layout.
LABELS = {
    "graph": [(25.88, 284.18, 25.62, 290.38, "(a) Graph Representation")],
    "matrix": [(336.28, 287.08, 25.42, 169.38, "(b) Tiled Matrix")],
    "traditional": [
        (47.60, 323.18, 24.28, 451.34, "scattered none-zeros on the same column"),
        (41.43, 350.09, 24.18, 67.17, "rank 1"),
        (25.31, 378.14, 24.38, 98.89, "(row_idx)"),
        (41.43, 414.07, 24.23, 67.17, "rank 2"),
        (29.24, 442.29, 24.68, 91.23, "(col_idx)"),
        (83.47, 480.23, 25.72, 367.20, "(c) Traditional Sparse Fiber Tree"),
    ],
    "bidirectional": [
        (534.46, 57.08, 24.18, 474.18, "rank-2 fibers exhibit concentrated reuse of B"),
        (548.37, 115.73, 24.18, 67.17, "rank 1"),
        (536.18, 144.10, 24.68, 91.23, "(col_idx)"),
        (548.44, 205.17, 24.23, 67.17, "rank 2"),
        (537.87, 229.89, 21.09, 88.15, "(row_idx)"),
        (548.40, 298.04, 24.18, 67.07, "rank 3"),
        (541.44, 324.06, 21.34, 81.03, "(col_idx)"),
        (881.31, 205.00, 24.28, 131.54, "Push-to-Pull"),
        (898.10, 233.15, 24.18, 98.07, "transition"),
        (733.97, 363.01, 23.93, 210.89, "rank-3 fibers exhibit"),
        (713.87, 391.08, 24.08, 257.90, "concentrated reuse of C"),
        (540.12, 433.12, 24.08, None, "rank transition changes row/col-wise traversal", -0.77),
        (586.71, 479.88, 25.37, 374.13, "(d) Bidirectional Fiber Tree (BFT)"),
    ],
}


def main():
    w, h = LAYOUT["size"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    box(root, 0, 0, w, h, fill="paper")
    for draw_panel in (graph, matrix, traditional, bidirectional):
        name = draw_panel.__name__
        panel = group(root, name)
        box(panel, *LAYOUT["panels"][name], stroke="frame")
        draw_panel(panel)
        labels = group(panel, f"{name}-labels")
        for x, y, size, width, content, *tracking in LABELS[name]:
            text(labels, x, y, content, size, width, tracking=tracking[0] if tracking else None)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
