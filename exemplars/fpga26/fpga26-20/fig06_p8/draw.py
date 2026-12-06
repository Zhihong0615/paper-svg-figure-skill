"""Rebuild Figure 6 from editable SVG geometry. Run with Python 3."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "mask": "#ffcc99",
    "gray": "#f5f5f5",
    "blue": "#d9e7fb",
    "purple": "#e1d5e7",
    "red": "#f7cdcc",
    "yellow": "#fff1cc",
    "peach": "#ffe6cc",
    "green": "#60a817",
    "cyan": "#1ba1e2",
    "pink": "#d80073",
    "direction": "#d5e7d4",
    "iteration": "#b9c7d3",
    "cross": "#e41300",
}
FONTS = {
    "sans": "Liberation Sans",
    "serif": "Liberation Serif",
    "math": "DejaVu Serif",
    "display": "Nimbus Roman",
}
LAYOUT = {
    "width": 2141,
    "height": 619,
    "maps": (54.5, 425.9),
    "grid_top": 199.72,
    "pitch": 35.71,
    "grid_n": 8,
    "lanes": 4,
    "naive_x": 819.85,
    "reverse_x": (1390.4, 1389.98),
    "naive_y": (223, 309.45, 399.8, 499.2),
    "reverse_y": (221.48, 391.84),
    "cell_w": 90.32,
    "cell_h": 36.15,
}
LANES = ("blue", "purple", "yellow", "red")
BORDERS = dict(
    gray="#666666",
    blue="#6b8ebe",
    purple="#9673a6",
    red="#b85450",
    yellow="#d6b656",
    peach="#d79b00",
    green="#357905",
    cyan="#006eaf",
    pink="#a50050",
    direction="#82b366",
    iteration="#314f65",
    paper="#101010",
)


def node(g, tag, **attrs):
    return ET.SubElement(
        g, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def group(g, name, **attrs):
    return node(g, "g", id=name, **attrs)


def line(g, x1, y1, x2, y2, stroke="#000000", width=1):
    return node(
        g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke, stroke_width=width
    )


def box(g, x, y, w, h, color, border="none", width=0.94):
    return node(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        fill=PALETTE[color],
        stroke=border,
        stroke_width=width,
    )


def label(
    g, x, y, content="", size=19, font="sans", bold=False, anchor="middle", **attrs
):
    t = node(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS[font],
        font_size=size,
        font_weight="bold" if bold else "normal",
        text_anchor=anchor,
        **attrs,
    )
    t.text = content
    return t


def span(t, s, **attrs):
    node(t, "tspan", **attrs).text = s


def symbols(g, x, y, terms, size=14.0, color="#000000"):
    """Vector symbols with smaller, lowered indices, grouped in one text object."""
    t = label(
        g,
        0,
        0,
        size=size,
        font="serif",
        fill=color,
        transform=f"translate({x - 0.45} {y + 0.1}) scale({1.18 if any('N' in k for _, k in terms) else 1.08} 1)",
    )
    shift = size * 0.17
    for i, (symbol, index) in enumerate(terms):
        span(t, symbol, font_weight="bold", dy=-shift if i else 0)
        span(
            t,
            index,
            font_size=size * 0.72,
            dy=shift,
            font_style="italic" if "N" in index else "normal",
        )


def arrow(g, x, y, length, angle, color, double=False):
    """Rotate a horizontal arrow about its tail, including compact diamond arrows."""
    tip, head, shaft = min(17, length / 2), 14, 4.55
    p = [(0, 0), (tip, -head), (tip, -shaft)] if double else [(0, -shaft)]
    p += [
        (length - tip, -shaft),
        (length - tip, -head),
        (length, 0),
        (length - tip, head),
        (length - tip, shaft),
    ]
    p += [(tip, shaft), (tip, head)] if double else [(0, shaft)]
    node(
        g,
        "polygon",
        points=" ".join(f"{a},{b}" for a, b in p),
        transform=f"translate({x} {y}) rotate({angle})",
        fill=PALETTE[color],
        stroke=BORDERS[color],
        stroke_width=0.92,
    )


def score_maps(root):
    panel = group(root, "attention-score-maps")
    top, s, n = (LAYOUT[k] for k in ("grid_top", "pitch", "grid_n"))
    for reverse, x in enumerate(LAYOUT["maps"]):
        g = group(panel, ("naive-map", "reverse-map")[reverse])
        center = (191.4, 584)[reverse]
        for y, title in zip(
            (151, 171),
            (
                ("Attention map for naive", "attention scheduling"),
                ("Attention map for reverse", "reordering and kernel fusion"),
            )[reverse],
        ):
            label(
                g,
                center - (3.0 if not reverse and y == 151 else 0),
                y,
                title,
                16.97,
                bold=True,
            )
        arrow(
            g,
            715.6 if reverse else x + 0.3,
            181.85,
            284.8,
            180 if reverse else 0,
            "direction",
        )
        for row in range(n - 1):
            box(g, x + (row + 1) * s, top + row * s, (n - row - 1) * s, s, "mask")
        for i in range(n + 1):
            line(g, x + i * s, top, x + i * s, top + n * s, width=1.04)
            line(g, x, top + i * s, x + n * s, top + i * s, width=1.04)
        for i in range(n):
            qy = (217.8 if i == 0 else 222.1 + i * s) + 4.55 * reverse
            symbols(g, x - 18, qy, [("q", str(i + 1))], 17)
            # In the source the reverse-map labels are staggered at the first two columns.
            cx = x + (i + 0.5) * s + ((12 if i == 0 else 0) if reverse else 0)
            symbols(g, cx, 511.5, [("k", str(i + 1))], 17)
            if reverse:
                symbols(g, cx, 531.6, [("v", str(i + 1))], 17)
                cy = top + i * s
                end = top + (4 if i < 4 else 8) * s
                arrow(
                    g,
                    x + (i + 0.5) * s,
                    cy + 0.5,
                    end - cy - 1,
                    90,
                    "blue" if i < 4 else "gray",
                    True,
                )
                if i < 4:
                    arrow(
                        g,
                        x + (i + 0.5) * s,
                        top + 4 * s + 0.5,
                        4 * s - 1,
                        90,
                        "gray",
                        True,
                    )
            else:
                colors = (
                    "gray",
                    "blue",
                    "peach",
                    "red",
                    "purple",
                    "green",
                    "cyan",
                    "pink",
                )
                cy = (217.65, 252.95, 288.85, 324.35, 360.3, 396, 431.65, 465.95)[i]
                for half in (0, 4):
                    arrow(g, x + half * s + 0.35, cy, 4 * s - 0.75, 0, colors[i], True)
        arrow(
            g,
            734 if reverse else 366.93,
            485.15 if reverse else 200.05,
            285,
            -90 if reverse else 90,
            "iteration",
        )


def cross(g, x, y):
    for sign in (-1, 1):
        line(g, x - 8, y - sign * 8, x + 8, y + sign * 8, PALETTE["cross"], 3.6)


def cell(g, x, y, color, terms, w=None, h=None):
    w = w or LAYOUT["cell_w"]
    h = h or LAYOUT["cell_h"]
    box(g, x, y, w, h, color, BORDERS[color])
    symbols(
        g,
        x + w / 2,
        y + h / 2 + 3.6,
        terms,
        color="#333333" if color == "gray" else "#000000",
    )


def fraction(g, x, y, num, den, width, suffix=""):
    label(g, x, y - 6, num, 16.5, "serif")
    line(g, x - width / 2, y, x + width / 2, y, width=0.9)
    label(g, x, y + 15.5, den, 16.5, "serif")
    if suffix:
        label(g, x + width / 2 + 5, y + 4.5, suffix, 16.5, "serif", anchor="start")


def naive_schedule(root):
    g = group(root, "naive-attention-schedule")
    x, w, h = LAYOUT["naive_x"], LAYOUT["cell_w"], LAYOUT["cell_h"]
    label(g, 793, 212, "Iter", bold=True)
    for i, s in enumerate(["Load"] * 2 + ["Compute"] * 4):
        label(g, (865, 960, 1050, 1141, 1231, 1321)[i], 212, s, bold=True)
    for block, y in enumerate(LAYOUT["naive_y"]):
        row = group(g, f"naive-block-{block + 1}")
        if block == 0:
            for j in range(2):
                label(row, 793, y + 22 + j * h, str(j + 1), bold=True)
        elif block < 3:
            fraction(row, 777, y + 20, "𝑁", ("4", "2")[block - 1], 18, "+ 1")
        else:
            fraction(row, 876, y + 21, "𝑁²", "4", 25)
        for j in range(1 if block == 3 else 2):
            yy = y + j * h
            if block < 3 and j == 0:
                cell(row, x, yy, "red" if block else "blue", [("q", str(block + 1))])
            cell(
                row,
                x + w,
                yy,
                "gray",
                [("k", "N−3…N" if block == 3 else ("1…4", "5…8")[j])],
            )
            for i in range(LAYOUT["lanes"]):
                k = 4 * j + i + 1
                qi = ("1", "1", "2", "N")[block]
                ki = ("N−3", "N−2", "N−1", "N")[i] if block == 3 else str(k)
                cell(row, x + (2 + i) * w, yy, LANES[i], [("q", qi), ("k", ki)])
                if block < 3 and k > block + 1:
                    cross(row, (1075.15, 1165.6, 1254.25, 1346.2)[i], yy + h / 2)
    label(g, 1141, 492, "⋮", 19, "serif")


def reverse_schedule(root):
    g = group(root, "reverse-attention-schedule")
    w = LAYOUT["cell_w"] + 0.23
    for i, s in enumerate(["Load"] * 3 + ["Compute"] * 4):
        label(g, (1431, 1526, 1612, 1707, 1798, 1888, 1979)[i], 215, s, bold=True)
    for block, y in enumerate(LAYOUT["reverse_y"]):
        h = (36.24, 36.27)[block]
        x = LAYOUT["reverse_x"][block]
        idx = ("4", "3", "2", "1") if block else ("N", "N−1", "N−2", "N−3")
        for r, key in enumerate(idx):
            row = group(g, f"reverse-block-{block + 1}-row-{r + 1}")
            yy = y + r * h
            for i, (symbol, color) in enumerate(
                zip("qkv", (LANES[r], "gray", "paper"))
            ):
                cell(row, x + i * w, yy, color, [(symbol, key)], w, h)
            for i in range(r + 1):
                cell(
                    row,
                    x + (3 + i) * w,
                    yy,
                    LANES[i],
                    [("q", idx[i]), ("k", key), ("v", key)],
                    w,
                    h,
                )
            edge = x + (4 + r) * w
            if block:
                fraction(
                    row,
                    (1796, 1886, 1986, 2081)[r],
                    (405.3, 447.9, 484.0, 520.3)[r],
                    "𝑁(4 + 𝑁)",
                    "8",
                    71,
                    "− " + str(3 - r) if r < 3 else "",
                )
            else:
                cy = yy + h / 2
                line(row, edge + 1, cy, edge + (23 if r < 3 else 16), cy)
                node(row, "path", d=f"M {edge} {cy} l 9 -4 -3 4 3 4 Z")
                label(row, edge + (42 if r < 3 else 23), cy + 6, str(r + 1), bold=True)
    label(g, 1720, 385, "⋮", 19, "serif")


def word_line(g, baseline, font_size, words, bold=False):
    """Typeset a display line using the measured starts and widths of its words."""
    for word, left, horizontal_em in words:
        label(
            g,
            0,
            0,
            word,
            font_size,
            "display",
            bold,
            "start",
            transform=f"translate({left} {baseline}) scale({horizontal_em / font_size} 1)",
        )


def annotations(root):
    g = group(root, "page-and-panel-annotations")
    label(g, 19, 24, ",", 23, "serif")
    label(g, 19, 57, ",", 23, "serif")
    word_line(
        g,
        89,
        27.5,
        [
            ("Ye", 1318.03, 27.43),
            ("Qiao,", 1355.22, 29.38),
            ("Zhiheng", 1426.11, 30.55),
            ("Chen,", 1534.63, 30.3),
            ("Yifan", 1609.7, 28.83),
            ("Zhang,", 1682.4, 31.2),
            ("Yian", 1772.03, 28.8),
            ("Wang,", 1835.07, 31.18),
            ("and", 1920.16, 31.11),
            ("Sitao", 1970.72, 30.43),
            ("Huang", 2039.13, 30.96),
        ],
    )
    for y in (144.5, 173.8):
        cross(g, 819.45, y)
    # Absolute run starts retain the original spacing between emphasized phrases.
    runs = [
        (840, 151, "Some of the computed", False),
        (1036, 151, "values are invalid", True),
        (1200, 151, "due to casual masks", False),
        (841, 183, "No data resuse", True),
        (982, 183, "for the", False),
        (1068, 183, "vectors", False),
        (1468, 157, "vectors are", False),
        (1567, 157, "fully reused", True),
        (1434, 187, "Avoid", False),
        (1486, 187, "invalid masked computation", True),
        (1748, 187, "and relevant", False),
        (1858, 187, "data transfer", True),
    ]
    for x, y, t, b in runs:
        label(g, x, y, t, 19.0, bold=b, anchor="start")
    for x, y, t in ((1040, 183, "K"), (1434, 158, "kv")):
        label(g, x, y, t, 23, "serif", bold=True, anchor="start")
    for y in (140.5, 166.9):
        node(
            g,
            "path",
            d="M1 16 Q4 12 8 17 L9 19 Q17 2 24 0 Q31 -1 27 4 Q17 15 12 25 Q8 27 5 23 Z",
            transform=f"translate(1389 {y})",
            fill=PALETTE["green"],
            stroke=BORDERS["green"],
            stroke_width=0.85,
        )
    word_line(
        g,
        588,
        27.2,
        [
            ("(a)", 69.35, 28.15),
            ("Schedule", 107.53, 31.18),
            ("on", 234.74, 31.65),
            ("the", 275.77, 31.71),
            ("Attention", 325.3, 31.74),
            ("Score", 459.47, 30.15),
            ("Map", 538.09, 28.83),
        ],
        bold=True,
    )
    word_line(
        g,
        588,
        27.2,
        [
            ("(b)", 813.59, 27.96),
            ("Naive", 853.3, 32.09),
            ("Attention", 937.06, 31.8),
            ("Scheduling", 1069.86, 31.58),
        ],
        bold=True,
    )
    word_line(
        g,
        588,
        27.2,
        [
            ("(c)", 1483.88, 28.32),
            ("Reverse", 1521.44, 31.69),
            ("Attention", 1632.72, 31.74),
            ("Scheduling", 1765.48, 31.55),
        ],
        bold=True,
    )
    for math_x in (603, 1226, 1921):
        label(g, math_x, 588, "(", 29, "serif", anchor="start")
        label(g, math_x + 10, 588, "N", 30, "math", anchor="start", font_style="italic")
        label(g, math_x + 32, 593.5, "pe", 23, "display", True, "start")
        label(g, math_x + 59.5, 588, "=4)", 29, "serif", anchor="start")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    node(root, "title").text = "Attention Schedules Comparison"
    box(root, 0, 0, w, h, "paper")
    score_maps(root)
    naive_schedule(root)
    reverse_schedule(root)
    annotations(root)

    # Only containers can be indented: whitespace between tspans is visible.
    def indent_groups(element, depth=0):
        if element.tag not in ("g", "svg") or not len(element):
            return
        element.text = "\n" + "  " * (depth + 1)
        for child in element:
            indent_groups(child, depth + 1)
            child.tail = element.text
        element[-1].tail = "\n" + "  " * depth

    indent_groups(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
