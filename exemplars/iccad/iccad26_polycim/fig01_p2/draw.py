"""Editable reconstruction of the Conv1D mapping example in PolyCIM, Fig. 1.

All measurements are in target-image pixels. Run with standard-library Python.
"""

from pathlib import Path
from math import atan2, degrees, hypot
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "frame": "#d0cdcd",
    "panel": "#f2f2f2",
    "navy": "#172b51",
    "mapping": "#2e5497",
    "graphite": "#3b3737",
    "cool": "#333e50",
    "muted": "#7e7e7e",
    "dash": "#afabab",
    "purple": "#7030a0",
    "orange": "#ec7320",
    "axis": "#ed7d31",
    "red": "#c00000",
    "green": "#008000",
    "pink": "#ffdddd",
    "mint": "#e7ffe7",
    "band": "#e7e6e6",
    "partition": "#ddeaf7",
    "leaf": "#a9d18e",
    "gold": "#ffd966",
    "sky": "#9dc3e6",
    "gray": "#c9c9c9",
    "peach": "#f3b183",
    "slate": "#8eaadc",
    "leaf_cell": "#e2f0d9",
    "gold_cell": "#fff2cc",
    "gray_cell": "#ededed",
    "peach_cell": "#fbe5d6",
    "slate_cell": "#dae3f3",
    "empty": "#fffdfb",
    "keyword": "#c45a11",
    "range": "#2e74b6",
    "tile": "#203764",
}
FONTS = {"sans": "Liberation Sans", "mono": "Liberation Mono", "math": "Liberation Serif"}
LAYOUT = {
    "width": 1040,
    "height": 1096,
    "matrix_width": 150.1,
    "matrix_height": 117.1,
    "cell": 29.1,
    "pitch_x": 35.13,
    "pitch_y": 36.42,
    "column_pitch": 75.8,
}
INPUTS = ("leaf", "gold", "sky", "gray", "peach", "slate")
CELL_COLORS = ("leaf_cell", "gold_cell", "partition", "gray_cell", "peach_cell", "slate_cell")
# Input index for each occupied weight cell. A missing index is an unused cell.
OCCUPANCY = {
    "im2col": (
        ((0, None, None, None), (1, None, None, None), (2, None, None, None)),
        ((1, None, None, None), (2, None, None, None), (3, None, None, None)),
    ),
    "polycim": (
        ((None, None, None, 0), (None, None, 1, 1), (None, 2, 2, 2)),
        ((3, 3, 3, None), (4, 4, None, None), (5, None, None, None)),
    ),
}


def element(parent, tag, **attrs):
    def value(v):
        return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)

    return ET.SubElement(
        parent,
        tag,
        {k.replace("_", "-"): value(PALETTE.get(v, v)) for k, v in attrs.items() if v is not None},
    )


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def rect(g, x, y, w, h, fill, stroke=None, sw=None, **attrs):
    return element(
        g, "rect", x=x, y=y, width=w, height=h, fill=fill, stroke=stroke, stroke_width=sw, **attrs
    )


def circle(g, x, y, r, fill, stroke=None, sw=None):
    return element(g, "circle", cx=x, cy=y, r=r, fill=fill, stroke=stroke, stroke_width=sw)


def polygon(g, points, fill, stroke=None, sw=None):
    element(
        g,
        "polygon",
        points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points),
        fill=fill,
        stroke=stroke,
        stroke_width=sw,
    )


def line(g, x, y, x2, y2, color, sw, dash=None):
    element(
        g, "line", x1=x, y1=y, x2=x2, y2=y2, stroke=color, stroke_width=sw, stroke_dasharray=dash
    )


def label(g, x, y, words, size=29.94, color="ink", bold=False, face="sans", **attrs):
    # Tracking in the publication varies with the original label style.
    if face == "sans":
        tracking = {
            26.2: -0.62 if bold else 0.66,
            29.94: 0.41 if bold else 0.27,
            33.68: -0.18,
            37.42: 0.75,
        }.get(size, 0)
        attrs.setdefault("letter_spacing", tracking)
    node = element(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS[face],
        font_size=size,
        fill=color,
        font_weight="bold" if bold else None,
        **attrs,
    )
    node.text = words
    return node


def arrow(g, start, end, color, width, head_length, head_width, dash=None):
    x, y = start
    dx, dy = end[0] - x, end[1] - y
    length = hypot(dx, dy)
    axis = element(g, "g", transform=f"translate({x} {y}) rotate({degrees(atan2(dy, dx)):.4f})")
    line(axis, 0, 0, length - head_length + 0.5, 0, color, width, dash)
    polygon(
        axis,
        [
            (length - head_length, -head_width / 2),
            (length, 0),
            (length - head_length, head_width / 2),
        ],
        color,
    )


def triangle(g, x, top, fill, width=18.8, height=16.2, stroke="graphite", sw=1.39):
    polygon(
        g,
        [(x, top), (x + width / 2, top + height), (x - width / 2, top + height)],
        fill,
        stroke,
        sw,
    )


def matrix(g, x, y, pattern=None, scale=1):
    a = element(g, "g", transform=f"translate({x} {y}) scale({scale})")
    rect(a, 0, 0, LAYOUT["matrix_width"], LAYOUT["matrix_height"], "paper", "navy", 2.78 / scale)
    for row in range(3):
        for col in range(4):
            index = pattern[row][col] if pattern else None
            empty = pattern is not None and index is None
            fill = CELL_COLORS[index] if index is not None else "empty" if empty else "paper"
            rect(
                a,
                8.05 + col * LAYOUT["pitch_x"],
                7.7 + row * LAYOUT["pitch_y"],
                LAYOUT["cell"],
                LAYOUT["cell"],
                fill,
                "dash" if empty else "navy",
                1.39 / scale,
                stroke_dasharray="11.1 4.16" if empty else None,
            )


def lattice(g, x, y, scale=1, origin_ring=False, muted_node=None):
    # Small offsets reproduce the three slightly staggered rows in the artwork.
    for row, heights in enumerate(
        ((0, -1.8, -1.85, -1.05), (-72.6, -74.35, -74.4, -74.65), (-147.6, -149.4, -150.45, -149.7))
    ):
        for col, dy in enumerate(heights):
            cx = x + scale * (col * LAYOUT["column_pitch"] - (0.8 if row == 2 else 0))
            cy = y + scale * dy
            highlighted = origin_ring and (row, col) == (0, 0)
            outline = "frame" if (row, col) == muted_node else "graphite"
            circle(
                g,
                cx,
                cy,
                10.71 * scale,
                INPUTS[row + col],
                "red" if highlighted else outline,
                2.78 if highlighted else 1.39,
            )


def vertical(g, x, y, words, size=29.94):
    label(g, 0, 0, words, size, "orange", True, transform=f"translate({x} {y}) rotate(-90)")


def math_label(g, x, y, s, color="ink", size=33.68, bold=True):
    label(g, x, y, s, size, color, bold, "math", font_style="italic")


def overview(root):
    code = group(root, "loopnest")
    rect(code, 41.1, 51.6, 351.7, 179.5, "panel")
    rect(code, 212.4, 180.2, 167.5, 29.9, "paper")

    def token(x, y, s, color="ink", bold=False):
        label(
            code, 0, 0, s, 24.4, color, bold, "mono", transform=f"translate({x} {y}) scale(.947 1)"
        )

    token(59.8, 93.73, "# MVM-based operators", "muted", True)
    for x, y, index, bound in [(59.8, 127.84, "j", 4), (87.54, 165.54, "k", 3)]:
        token(x, y, "for", "keyword", True)
        token(x + 55.48, y, index)
        token(x + 83.22, y, "in", "range", True)
        token(x + 124.83, y, f"[0,{bound}):")
    for x, s, bold in [
        (101.4, "O", True),
        (115.28, "[j] +=", False),
        (212.37, "I", True),
        (226.24, "[j+k]", False),
        (303.2, "*", False),
        (324.7, "W", True),
        (338.58, "[k]", False),
    ]:
        token(x, 202.35, s, bold=bold)
    rect(code, 207.1, 174.8, 178.3, 39.3, "none", "red", 2.78)
    arrow(code, (385.4, 214.1), (440.5, 214.1), "red", 2.78, 16.65, 16.65, "8.33 2.78")
    space = group(root, "iteration-space")
    arrow(space, (448.1, 212.1), (652.3, 212.1), "ink", 4.16, 16.65, 16.65)
    arrow(space, (448.1, 212.1), (448.1, 68), "ink", 4.16, 16.65, 16.65)
    lattice(space, 448.1, 213.3, 0.707, True)
    math_label(space, 464.79, 82.96, "k", size=26.2, bold=False)
    math_label(space, 643.06, 196.96, "j", size=26.2, bold=False)
    cim = group(root, "cim-macro-array")
    arrow(cim, (667, 147.05), (705.7, 147.05), "mapping", 24.05, 19.35, 48.1)
    matrix(cim, 813.4, 92.3, scale=0.9534)
    matrix(cim, 793.6, 112.3, scale=0.956)
    arrow(cim, (810.2, 81), (991.8, 81), "purple", 4.16, 16.65, 16.65)
    arrow(cim, (783.5, 114.5), (783.5, 242.1), "orange", 4.16, 16.65, 16.65)
    label(cim, 799.05, 64.11, "Input Broadcast", 26.2, "purple", True)
    vertical(cim, 738.31, 238.25, "Output", 26.2)
    vertical(cim, 768.19, 238.25, "Accumulation", 26.2)
    for g, x, s in [
        (code, 91.33, "Loopnest Description"),
        (space, 455.52, "Iteration Space"),
        (cim, 804.74, "CIM Macros"),
    ]:
        label(g, x, 263.39, s, 26.2, letter_spacing=0.85 if s == "CIM Macros" else 0.65)


def badge(g, x, y, n, color):
    circle(g, x, y, 16.5, color)
    label(g, x, y + 8.4, str(n), 24.7, "paper", False, "math", text_anchor="middle")


def iteration_panel(root, method):
    right = method == "polycim"
    g = group(root, method + "-iteration")
    title = "PolyCIM" if right else "Im2col"
    label(g, 696.76 if right else 188.82, 337.89, title, 37.42, "ink", True, letter_spacing=0.7)
    label(
        g,
        714.69 if right else 216.71,
        380.98,
        "Transformed Iteration" if right else "Axis-aligned Iteration",
    )
    if right:
        polygon(g, [(687.5, 411.3), (900.2, 411.3), (900.2, 617.8)], "partition")
        polygon(g, [(638.4, 390.3), (851.1, 595.8), (638.4, 595.8)], "partition")
        arrow(g, (653.1, 505.1), (723.8, 571.4), "purple", 6.24, 18.73, 18.73)
        arrow(g, (655.2, 517.7), (653.98, 374.1), "axis", 6.24, 18.73, 18.73)
        lattice(g, 655.2, 579.45, muted_node=(1, 1))
        for y, s in [(503.95, "Input"), (540.76, "Reuse")]:
            label(g, 696.28, y, s, 29.94, "purple", True)
        math_label(g, 684.46, 609.87, "j′", "purple")
    else:
        for x, w, h in [
            (117.3, 39, 200.3),
            (192.3, 37.9, 200),
            (267.7, 37.9, 201.7),
            (344.3, 36.5, 201.7),
        ]:
            rect(g, x, 395.7, w, h, "band")
        arrow(g, (135.1, 567.6), (440.4, 567.6), "ink", 6.24, 18.73, 18.73)
        arrow(g, (135.1, 567.6), (135.1, 363.8), "axis", 6.24, 18.73, 18.73)
        lattice(g, 135.1, 569.4)
        math_label(g, 443.01, 596.41, "j")
        label(g, 349.7, 548.83, "No Reuse", 29.94, "ink", True)
    math_label(g, 669.53 if right else 152.7, 387.26 if right else 380.98, "k", "axis")
    x, y = (582.56, 530.88) if right else (76.76, 574.87)
    vertical(g, x, y, "Output")
    vertical(g, x + 37.36, y, "Reuse")
    label(g, 589.14 if right else 70.39, 389.05, "tile", color="tile" if right else "ink")
    centers = (623, 924) if right else (102.5, 178.5, 253.7, 329.5)
    for n, x in enumerate(centers, 1):
        badge(g, x, 414, n, "mapping" if right else "graphite")
    x, y = (733.06, 630.52) if right else (209.03, 626.93)
    label(g, x, y, str(len(centers)), 33.68, "red", True)
    label(g, x + 28, y, "tiles", 33.68)


def mapping_panel(root, method):
    right = method == "polycim"
    g = group(root, method + "-mapping")
    x = 773.15 if right else 258.25
    arrow(g, (x, 636.1), (x, 685.3), "mapping", 30.55, 24.6, 61.1)
    label(
        g, 816.7 if right else 296.79, 669.12, "Mapping", 29.94, "mapping", True, letter_spacing=0.4
    )
    stream_x = 655.2 if right else 132.8
    packed_x = 751.3 if right else 231.85
    edge = "cool" if right else "muted"
    for i, y in enumerate((694.1, 822.9 if right else 742.6)):
        rect(
            g,
            stream_x - 19.05,
            y,
            37.55,
            117,
            "none",
            edge,
            2.78,
            stroke_dasharray="11.1 8.33",
            stroke_dashoffset=-37.55,
        )
        rect(
            g,
            stream_x - 16.9,
            y + 1.1,
            34,
            115,
            "partition" if right else "muted",
            opacity=1 if right else 0.177,
        )
    for index, y in enumerate((705.4, 745.2, 785.1, 832.3, 872.25, 912.1)):
        triangle(g, stream_x, y, INPUTS[index])
    for i, pattern in enumerate(OCCUPANCY[method]):
        tile = group(g, f"{method}-tile-{i + 1}")
        label(
            tile,
            558.9 if right else 36.84,
            (720.28, 853.13)[i],
            "tile",
            color="mapping" if right else "ink",
        )
        bx = (623, 621)[i] if right else (99.5, 98.5)[i]
        badge(tile, bx, (708.2, 841)[i], i + 1, "mapping" if right else "graphite")
        ay = (721.4, 843.9)[i]
        start = 675.6 if right else 152
        arrow(tile, (start, ay), (start + 55.1, ay), edge, 2.78, 16.65, 16.65, "11.1 8.33")
        y = (692.7, 821.3)[i] if right else (692.9, 821.5)[i]
        rect(tile, 733 if right else 213.8, y, 37.55, 116.5, "none", "navy", 2.78)
        seq = (0, 1, 2) if i == 0 else (3, 4, 5) if right else (1, 2, 3)
        tops = (705.4, 745.2, 785.1) if i == 0 else (835.2, 873.7, 912.1)
        for top, index in zip(tops, seq):
            triangle(tile, packed_x, top, INPUTS[index])
        my = (692.7, 820.7)[i] if right else (692.7, 820.9)[i]
        matrix(tile, 786 if right else 266.9, my, pattern)
    if not right:
        rect(g, 308.6, 699.7, 172.6, 233.6, "paper", opacity=0.7882)
        for x, y, s in [
            (340.68, 792.1, "Severe"),
            (343.1, 828.9, "under-"),
            (311.37, 870.19, "utilization!"),
        ]:
            label(g, x, y, s, 33.68, "red", True)


def conclusion(root, right):
    name = "polycim" if right else "im2col"
    g = group(root, name + "-conclusion")
    color = "green" if right else "red"
    rect(
        g,
        533.9 if right else 36.6,
        952.5,
        474.1 if right else 469.9,
        60.6,
        "mint" if right else "pink",
    )
    x, y = (567.2, 982.75) if right else (73, 983.8)
    element(g, "ellipse", cx=x, cy=y, rx=17.7 if right else 18.45, ry=18.25, fill=color)
    for dx in (-6.9, 6.9):
        circle(g, x + dx, y - 3.35, 2.65, "mint" if right else "pink")
    curve = "q 9 15 19 0 Z" if right else "q 9 -15 19 0 Z"
    element(
        g,
        "path",
        d=f"M {x - 9.5} {y + (7.2 if right else 9.7)} " + curve,
        fill="mint" if right else "pink",
    )
    label(
        g,
        595.84 if right else 108.24,
        997.65,
        "Exposed non-axial reuse" if right else "Axis-aligned reuse only",
        33.68,
        color,
        True,
    )


def draw():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    ET.SubElement(root, "title").text = "Conv1D mapping on CIM — Im2col and PolyCIM"
    rect(root, 0, 0, w, h, "paper")
    g = group(root, "panel-boundaries")
    element(
        g,
        "path",
        d="M22.5 50.2 A28.1 28.1 0 0 1 50.6 22.1 H989.9 A28.1 28.1 0 0 1 1018 50.2 V993.8 A28.1 28.1 0 0 1 989.9 1021.9 H50.6 A28.1 28.1 0 0 1 22.5 993.8 Z",
        fill="none",
        stroke="frame",
        stroke_width=3.47,
        stroke_dasharray="13.88 10.41",
    )
    line(g, 1011.5, 282.1, 29.9, 282.1, "frame", 3.47, "13.88 10.41")
    line(g, 523.9, 297.5, 519.9, 1021.9, "frame", 3.47, "13.88 10.41")
    overview(root)
    for method in OCCUPANCY:
        iteration_panel(root, method)
        mapping_panel(root, method)
        conclusion(root, method == "polycim")
    key = group(root, "legend")
    triangle(key, 412.3, 1049.6, "paper", 21.8, 18.9, "navy", 2.78)
    rect(key, 537.6, 1048.2, 21.7, 21.7, "paper", "navy", 2.78)
    circle(key, 713.1, 1059.05, 12.82, "paper", "ink", 2.78)
    for x, s in [(439.84, "Input"), (575.88, "Weight"), (742.55, "Statement instance")]:
        label(key, x, 1072.16, s)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    draw()
