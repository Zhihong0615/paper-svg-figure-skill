"""Draw the PolyCIM Conv1D computation mapping example in SVG user units."""

from pathlib import Path
import math
import re
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "navy": "#162c50",
    "plane": "#f2f2f2",
    "outline": "#383838",
    "flow": "#8396af",
    "B": "#8ea9dc",
    "O": "#f4b082",
    "G": "#c9c9c9",
    "L": "#9cc3e6",
    "Y": "#ffd965",
    "V": "#a8d18d",
    "R": "#ff0000",
    "A": "#ffbf00",
    "M": "#be8f00",
    "S": "#8396af",
    ".": "#ffffff",
    "cream": "#fff2cc",
    "ice": "#deebf7",
    "mint": "#e2f0d9",
    "slate": "#d6dce5",
    "peach": "#f8cbac",
    "ash": "#ededed",
}
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif", "math": "DejaVu Math TeX Gyre"}
LAYOUT = {
    "canvas": (1027, 783),
    "macro_x": (625.62, 825.29),
    "macro_y": (495.60, 638.83),
    "weight_pitch": (24.23, 25.12),
    "weight_size": 20.04,
}
# Plane bounds are independent of the node extent in the published projection.
# Front and rear frames are given as left, top, right, bottom.
PLANE_BOUNDS = {
    "slice-0": ((55.5, 98.5, 167.5, 276.4), (83.9, 70.1, 194.3, 243.5)),
    "slice-1": ((265.5, 98.0, 377.3, 276.25), (292.5, 70.4, 403.2, 244.5)),
    "coalesced": ((686.3, 118.4, 931.6, 281.5), (716.5, 91.1, 962.1, 253.5)),
    "tile-0": ((62.2, 477.5, 176.6, 547.4), (84.55, 454.5, 197.2, 523.5)),
    "tile-1": ((268.1, 477.1, 382.65, 547.8), (289.5, 454.1, 402.25, 522.5)),
    "tile-2": ((64.5, 631.05, 180.2, 700.55), (87.3, 606.8, 200.4, 675.5)),
    "tile-3": ((267.25, 628.5, 381.35, 698.25), (289.1, 604.5, 401.5, 673.5)),
}
# Columns and rows in the two j_o slices share the same active diagonal band.
BACK = ("...B", "..OO", ".GGG", "LLL.", "YY..", "V...")
FRONT = ("...R", "..AA", ".MMM", "SSS.", "BB..", "O...")


def tag(parent, name, **attrs):
    return ET.SubElement(parent, name, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, ident):
    return tag(parent, "g", id=ident)


def rect(parent, x, y, w, h, fill="paper", stroke="navy", sw=1, **kw):
    return tag(
        parent,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        fill=PALETTE[fill],
        stroke=PALETTE[stroke],
        stroke_width=sw,
        **kw,
    )


def poly(parent, points, color, **kw):
    return tag(
        parent,
        "polygon",
        points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points),
        fill=PALETTE[color],
        **kw,
    )


def arrow(parent, start, end, color="ink", width=1.1, head=12.8):
    x, y = start
    u, v = end
    length = math.hypot(u - x, v - y)
    dx, dy = (u - x) / length, (v - y) / length
    bx, by = u - head * dx, v - head * dy
    tag(parent, "line", x1=x, y1=y, x2=bx, y2=by, stroke=PALETTE[color], stroke_width=width)
    poly(
        parent,
        [
            (u, v),
            (bx - head * dy / 2, by + head * dx / 2),
            (bx + head * dy / 2, by - head * dx / 2),
        ],
        color,
    )


def label(parent, x, y, s, size=25.79, bold=False):
    tag(
        parent,
        "text",
        x=x,
        y=y,
        font_family=FONTS["sans"],
        font_size=size,
        font_weight="bold" if bold else "normal",
    ).text = s


# Measured typesetting stops for the five long schedule expressions.
# Each entry is the horizontal offset of a glyph (including lowered indices).
EQUATION_STOPS = {
    "{(i, j_o, j_i, p) → (j_o, p, q) |": (
        0,
        9,
        18,
        25,
        33,
        39.5,
        50,
        58,
        65,
        72,
        79.7,
        92.4,
        107,
        131,
        140,
        146.5,
        157,
        165,
        177.2,
        185,
        198,
        211.5,
    ),
    "q = 4 ∗ i + j_i}": (0, 18.3, 40.4, 57.1, 72.3, 84.5, 105.4, 112.3, 119.4),
    "{(j_o, p, q) → (j_o, p_o, q_o, p_i, q_i) |": (
        0,
        9,
        18,
        24.2,
        34.7,
        42.5,
        54.9,
        62.8,
        75,
        90,
        114,
        123,
        129.3,
        139.8,
        147.7,
        158.9,
        169.4,
        177.3,
        188.5,
        198.8,
        206.7,
        218,
        225.1,
        232.9,
        244.1,
        251,
        264,
    ),
    "q_o = ⌊q/4⌋, q_i = q%4,": (
        0,
        11.2,
        27.5,
        49.6,
        57.1,
        69.4,
        80,
        91,
        99.4,
        110.2,
        121.4,
        129.9,
        152,
        163.7,
        182.8,
        194.8,
    ),
    "p_o = ⌊p/3⌋, p_i = p%3}": (
        0,
        11,
        21.6,
        43.6,
        51.3,
        63.6,
        74.2,
        85.9,
        93.7,
        101.4,
        112.7,
        125.7,
        147.8,
        159.7,
        178.9,
        190.8,
    ),
}


def formula(parent, x, y, expr, size=22, angle=0):
    """Typeset a variable or a schedule, retaining searchable Unicode glyphs."""
    g = tag(
        parent,
        "text",
        font_family=FONTS["serif"],
        font_size=size,
        transform=f"translate({x} {y}) rotate({angle})",
    )
    pieces = re.findall(r"_.|[^_ ]", expr)
    stops = EQUATION_STOPS.get(expr)
    if expr in ("j_o = 0", "j_o = 1"):
        stops = (0, 6.4, 22.9, 45)
    elif expr.startswith(("q_o =", "p_o =")) and len(pieces) == 4:
        stops = (0, 11.2, 27.6, 49.7)
    elif "→" in expr and len(pieces) == 5:
        stops = (0, 11.2, 24.1, 46, 55.2)
    pos = 0
    for i, token in enumerate(pieces):
        sub = token.startswith("_")
        ch = token[-1]
        attrs = {
            "x": stops[i] if stops else pos,
            "y": size * 0.205 if sub else 0,
            "font_size": size * 0.733 if sub else size,
            "font_style": "italic" if ch.isalpha() else "normal",
        }
        tag(g, "tspan", **attrs).text = ch
        pos += size * {"j": 0.30, "T": 0.49}.get(ch, 0.51)


def lattice_plane(parent, x, y, w, h, rows, radius, bounds, front):
    cols = len(rows[0])
    left, top, right, bottom = bounds
    rect(
        parent,
        left,
        top,
        right - left,
        bottom - top,
        "plane",
        "navy",
        0.55,
        opacity=0.90 if front else 1,
    )
    for i, row in enumerate(rows):
        for j, key in enumerate(row):
            attr = {"stroke_dasharray": "0.85 1.35"} if key == "." else {}
            fraction = j / (cols - 1)
            if cols == 8:
                # A slightly larger gap divides the two joined four-column slices.
                fraction = (j * 34.5 + (2.8 if j >= 4 else 0)) / 244.3
            tag(
                parent,
                "circle",
                cx=x + fraction * w,
                cy=y + i * h / (len(rows) - 1),
                r=radius,
                fill=PALETTE[key],
                stroke=PALETTE["outline"],
                stroke_width=0.94 if key == "." else 1.1,
                **attr,
            )


def lattice(parent, name, front, back, rows, rear, axes, radii):
    """Two parallel iteration planes and the three projected coordinate axes."""
    g = group(parent, name)
    x, y, w, h = back
    top, right, diag = axes

    origin = (x, y + h)
    arrow(g, origin, top)
    arrow(g, origin, right)
    arrow(g, origin, diag)
    lattice_plane(group(g, name + "-rear"), *back, rear, radii[1], PLANE_BOUNDS[name][1], False)
    lattice_plane(group(g, name + "-front"), *front, rows, radii[0], PLANE_BOUNDS[name][0], True)


def macro(parent, col, row):
    x, y = LAYOUT["macro_x"][col], LAYOUT["macro_y"][row]
    g = group(parent, f"macro-{row}-{col}")
    for slot, offset in enumerate((0, 37.22)):
        rect(g, x + offset, y, 32.62, 80.57, sw=2.154)
        colors = (FRONT, BACK)[slot]
        for k in range(3):
            color = colors[3 * row + k].strip(".")[0]
            cx, cy = x + offset + 16.28, y + 14.30 + 25.12 * k
            poly(
                g,
                [(cx, cy - 6.34), (cx - 7.35, cy + 6.34), (cx + 7.35, cy + 6.34)],
                color,
                stroke=PALETTE["navy"],
                stroke_width=1.15,
            )
        shift = (4.95, 1.45)[row] + slot * 1.8 if col == 0 else 10.7 - slot * 3.92
        formula(g, x + offset + shift, y - 9.45, f"T_{row * 4 + col * 2 + 1 - slot}", 30.21)
    rect(g, x + 76.4, y, 103.4, 80.57, sw=2.154)
    label(g, x + 87.25, y - 6.38, "macro", 30.21)
    colors = (("cream", "ice", "mint"), ("slate", "peach", "ash"))[col]
    dx, dy = LAYOUT["weight_pitch"]
    for i in range(3):
        for j in range(4):
            band = i + j + 3 * row - 3
            color = colors[band] if 0 <= band < 3 else "paper"
            rect(
                g,
                x + 81.93 + j * dx,
                y + 5.31 + i * dy,
                LAYOUT["weight_size"],
                20.04,
                color,
                sw=1.06,
            )


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    rect(svg, 0, 0, w, h, sw=0)
    g = group(svg, "legend")
    poly(
        g,
        [(463.5, 21.9), (451.5, 42.7), (475.5, 42.7)],
        "paper",
        stroke=PALETTE["navy"],
        stroke_width=2.2,
    )
    rect(g, 592.5, 21.6, 21.5, 21.5, sw=2.15)
    tag(g, "circle", cx=752.45, cy=32.35, r=11.15, fill="white", stroke="black", stroke_width=2.2)
    for x, s in [(490.7, "Input"), (628.8, "Weight"), (778.8, "Statement instance")]:
        label(g, x, 41.59, s, 25.79)
    a = group(svg, "original-iteration-space")
    for k, (fx, fy, bx, by) in enumerate(
        [(54.95, 98.85, 83.9, 69.6), (265.9, 100.1, 292.45, 70.55)]
    ):
        rows = (BACK, FRONT)[k]
        lattice(
            a,
            f"slice-{k}",
            (fx, fy, 110.6, 174.95),
            (bx, by, 110.65, 175),
            rows,
            rows,
            ((bx, by - 24), (bx + 146, by + 174), ((33.3, 241.2)[k], (298.6, 300.8)[k])),
            (6.95, 6.3),
        )
        formula(a, bx - 4.3, by - 33.6, "p")
        formula(a, (130.1, 339.9)[k], (48.2, 49.4)[k], f"j_o = {k}")
        formula(a, (18.7, 226.9)[k], (292.5, 295.5)[k], "i")
        formula(a, (217.9, 427.4)[k], (267.0, 268.2)[k], "j_i")
    b = group(svg, "coalesced-iteration-space")
    lattice(
        b,
        "coalesced",
        (685.9, 118.55, 244.3, 164.2),
        (716.4, 90.0, 243.8, 163.4),
        tuple(s * 2 for s in FRONT),
        tuple(s * 2 for s in BACK),
        ((716.4, 67.6), (985.8, 253.35), (667.9, 304.0)),
        (6.0, 5.95),
    )
    for x, y, s in [(712.8, 61, "p"), (992.5, 259, "q"), (657.1, 318.6, "j_o")]:
        formula(b, x, y, s)
    c = group(svg, "tiled-iteration-space")
    for k, (fx, fy, bx, by, dx, dy) in enumerate(
        [
            (62.9, 476.75, 84.55, 453.85, 112.9, 72),
            (268.1, 476.55, 289, 453.1, 112.6, 72),
            (66.3, 630, 87.3, 604.85, 112.4, 71.25),
            (268.3, 628.05, 289.1, 603.05, 112.55, 70.9),
        ]
    ):
        start = 3 * (k // 2)
        lattice(
            c,
            f"tile-{k}",
            (fx, fy, dx, dy),
            (bx, by, dx, dy - 0.8),
            FRONT[start : start + 3],
            BACK[start : start + 3],
            ((bx, by - 24.1), (bx + dx + 28.4, by + dy - 2.5), (fx - 18.1, fy + dy + 19.3)),
            (7.05, 6.35),
        )
        formula(c, *[(95.6, 434.3), (298.6, 432.7), (99.0, 587.3), (300.8, 585.2)][k], "p_i")
        formula(c, *[(215.4, 510.3), (420.1, 510.2), (220.2, 662.7), (422.1, 660.6)][k], "q_i")
        formula(c, *[(36.9, 548.1), (237.5, 548.4), (37.5, 700.9), (239.5, 699.0)][k], "j_o")
    for x, s in [(97, "q_o = 0"), (302, "q_o = 1")]:
        formula(c, x, 731, s)
    for y, s in [(527.3, "p_o = 1"), (675.1, "p_o = 0")]:
        formula(c, 35.9, y, s, 22, -90)
    d = group(svg, "bound-macros")
    for row in range(2):
        for col in range(2):
            macro(d, col, row)
    g = group(svg, "schedules")
    for x, y, s in [
        (450.56, 125.88, "Coalescing"),
        (465.59, 161.10, "schedule"),
        (379.39, 355.32, "Post-tiling schedule"),
        (488.87, 579.74, "Bind"),
    ]:
        label(g, x, y, s, 30.21, True)
    arrow(g, (437, 178), (638.3, 178), "flow", 6.35, 19.5)
    tag(
        g,
        "polyline",
        points="795.8,341.2 795.8,374.9 246.3,374.9 246.3,414",
        fill="none",
        stroke=PALETTE["flow"],
        stroke_width=6.45,
    )
    poly(g, [(236.5, 413.1), (256.1, 413.1), (246.3, 432.85)], "flow")
    arrow(g, (460.35, 595.35), (599.9, 595.35), "flow", 6.4, 19.6)
    for x, y, s in [
        (432.6, 214.9, "{(i, j_o, j_i, p) → (j_o, p, q) |"),
        (480.3, 240.5, "q = 4 ∗ i + j_i}"),
        (392, 409.8, "{(j_o, p, q) → (j_o, p_o, q_o, p_i, q_i) |"),
        (428.5, 435.9, "q_o = ⌊q/4⌋, q_i = q%4,"),
        (433.2, 461.1, "p_o = ⌊p/3⌋, p_i = p%3}"),
        (494, 630, "q_i → c_i"),
        (492, 655.5, "p_i → r_i"),
    ]:
        formula(g, x, y, s)
    for x, y, s in [
        (207.7, 324.3, "(a)"),
        (804.5, 324.3, "(b)"),
        (207.7, 757.4, "(c)"),
        (804.5, 757.4, "(d)"),
    ]:
        label(svg, x, y, s)
    ET.indent(svg)
    # Whitespace inside text nodes is significant for the math expressions.
    for node in svg.iter("text"):
        if len(node):
            node.text = None
            for span in node:
                span.tail = None
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    draw()
