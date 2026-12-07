"""Parametric reconstruction of HAP Fig. 6. All dimensions are in reference pixels."""

from contextlib import contextmanager
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "register": "#2D75B6",
    "address": "#9DC3E6",
    "page": "#DEEBF7",
    "edge": "#2D75B6",
    "event": "#FFD966",
    "encoder": "#A9D18E",
    "counter": "#8FAADC",
    "transfer": "#4471C4",
    "transfer_edge": "#172C51",
    "divider": "#767070",
    "detail": "#3A3838",
    "selected": "#FF0000",
    "none": "none",
}
FONTS = {"sans": "Lato", "math": "Liberation Serif"}
LAYOUT = {
    "width": 1808,
    "height": 810,
    "stroke": 1.47,
    "page_y": (72.0, 267.9),
    "global_lanes": (863.8, 960.3, 1056.8, 1153.3, 1249.8),
    "match_lanes": (1090, 1179.8, 1270.7, 1360.5),
    "exception_lanes": (1431.9, 1528.5, 1625),
}
PAGES = [
    [
        ("T", "1", "0x09", "0x82"),
        ("T", "2", "0x0a", "0x83"),
        ("T", "2", "0x0e", "0x85"),
        ("F", "3", "0x11", "0x87"),
    ],
    [
        ("T", "3", "0x43", "0xc1"),
        ("F", "1", "0x46", "0xc5"),
        ("T", "1", "0x87", "0xc7"),
        ("T", "2", "0x4e", "0xcc"),
    ],
]
root = ET.Element(
    "svg",
    xmlns="http://www.w3.org/2000/svg",
    width="1808",
    height="810",
    viewBox="0 0 1808 810",
)
layers = [root]


def element(tag, **attrs):
    return ET.SubElement(
        layers[-1], tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


@contextmanager
def group(name):
    layers.append(element("g", id=name))
    try:
        yield
    finally:
        layers.pop()


def box(x, y, w, h, fill, stroke="none", r=0, sw=1.47, **extra):
    return element(
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        fill=PALETTE[fill],
        stroke=PALETTE[stroke],
        stroke_width=sw,
        **extra,
    )


def path(d, fill="none", stroke="ink", sw=1.47, **attrs):
    return element(
        "path",
        d=d,
        fill=PALETTE[fill],
        stroke=PALETTE[stroke],
        stroke_width=sw,
        **attrs,
    )


def wire(*points, arrow=True):
    if arrow:
        # Keep the line cap inside the arrowhead.
        start, tip = points[-2:]
        dx, dy = tip[0] - start[0], tip[1] - start[1]
        length = hypot(dx, dy)
        points = (
            *points[:-1],
            (tip[0] - 7.35 * dx / length, tip[1] - 7.35 * dy / length),
        )
    coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    opts = {"marker_end": "url(#arrow)"} if arrow else {}
    element(
        "polyline",
        points=coords,
        fill="none",
        stroke=PALETTE["ink"],
        stroke_width=LAYOUT["stroke"],
        **opts,
    )


def down(x, top, bottom):
    wire((x, top), (x, bottom))


def tick(x, y):
    wire((x, y), (x + 8.8, y + 8.8), arrow=False)


def dot(x, y, r=2.8, color="ink"):
    element("circle", cx=x, cy=y, r=r, fill=PALETTE[color])


def polygon(points, fill, stroke="ink"):
    path("M" + " L".join(f"{x},{y}" for x, y in points) + " Z", fill, stroke)


def gate(x, y, fill="address", kind="and"):
    # 29.2-pixel logic symbol, inputs on its top edge.
    d = f"M{x - 14.6},{y} "
    if kind == "or":
        d += "q14.6,12 29.2,0 "
    else:
        d += "h29.2 "
    path(d + "v14.6 a14.6,14.6 0 0 1 -29.2,0 Z", fill)


def or_right(x, y):
    path(
        f"M{x},{y} h16 q24,0 25.7,16.7 q-1.7,16.7 -25.7,16.7 h-16 c12,-7 12,-26 0,-33.4 Z",
        "address",
    )


def block(x, y, w, h, fill="event", outline=False):
    box(x, y, w, h, fill, "ink" if outline else "none", min(w, h) / 6)


def stack(x, y, w, h, colors):
    for i, fill in enumerate(colors):
        box(x, y + i * h, w, h, fill, "paper")


# Reference advances in em units keep densely spaced signal names aligned
# with their pins when rendered in the installed substitute typeface.
SANS_ADVANCES = {
    " ": 0.226,
    "(": 0.312,
    ")": 0.312,
    ".": 0.267,
    "/": 0.43,
    "=": 0.498,
    "A": 0.606,
    "B": 0.561,
    "C": 0.529,
    "D": 0.63,
    "E": 0.488,
    "F": 0.459,
    "G": 0.637,
    "I": 0.267,
    "L": 0.423,
    "M": 0.874,
    "O": 0.676,
    "P": 0.532,
    "R": 0.563,
    "S": 0.473,
    "T": 0.495,
    "V": 0.591,
    "W": 0.906,
    "_": 0.498,
    "a": 0.494,
    "b": 0.537,
    "c": 0.418,
    "d": 0.537,
    "e": 0.503,
    "f": 0.316,
    "g": 0.474,
    "h": 0.537,
    "i": 0.246,
    "k": 0.48,
    "l": 0.246,
    "m": 0.813,
    "n": 0.537,
    "o": 0.538,
    "p": 0.537,
    "r": 0.355,
    "s": 0.399,
    "t": 0.347,
    "u": 0.537,
    "v": 0.473,
    "w": 0.745,
    "x": 0.459,
    "y": 0.474,
    "“": 0.435,
    "”": 0.435,
}


def label(
    x,
    y,
    content,
    size,
    width=0,
    *,
    family="sans",
    italic=False,
    rotate=0,
    fill="ink",
    center=False,
):
    attrs = {
        "x": 0,
        "y": 0,
        "transform": f"translate({x} {y}) rotate({rotate})",
        "font_family": FONTS[family],
        "font_size": size,
        "font_weight": "bold",
        "fill": PALETTE[fill],
        "text_anchor": "middle" if center else "start",
    }
    if width:
        if family == "sans":
            steps = [SANS_ADVANCES.get(char, 0.507) for char in content]
            factor = width / sum(steps)
            cursor = 0
            positions = []
            for step in steps:
                positions.append(f"{cursor:.3f}")
                cursor += step * factor
            attrs["x"] = " ".join(positions)
            attrs["xml:space"] = "preserve"
            attrs["font_weight"] = 800
        else:
            attrs.update(textLength=width, lengthAdjust="spacingAndGlyphs")
    if italic:
        attrs["font_style"] = "italic"
    element("text", **attrs).text = content


def overview():
    for i, (y, columns) in enumerate(zip(LAYOUT["page_y"], PAGES)):
        with group(f"register-page-{i + 1}"):
            box(339.46, y, 340.34 + 0.30 * i, 153.2, "page", "edge", 25.5, 3.3)
            top = (85.68, 280.97)[i]
            for j, cells in enumerate(columns):
                x = 361.03 + 76.46 * j - 0.25 * i
                stack(x, top, 70.6, 31.92, ["register"] * 2 + ["address"] * 2)
                for row, value in enumerate(cells):
                    label(
                        x
                        + 35.3
                        - sum(SANS_ADVANCES.get(c, 0.507) for c in value) * 8.82,
                        top + 22.25 + 31.92 * row,
                        value,
                        16.05,
                        sum(SANS_ADVANCES.get(c, 0.507) for c in value) * 17.64,
                        fill="paper",
                    )
            box(
                511.5 if i == 0 else 587.4,
                top - 3.3,
                75.5,
                133.7,
                "none",
                "selected",
                sw=3.3,
                stroke_dasharray="13.23 9.92",
            )
            block(292.7, top, 35.7, 127.7, "address", True)
            cy = (146.6, 338.9)[i]
            polygon(
                [
                    (682.6, cy),
                    (692.9, cy - 10.4),
                    (692.9, cy - 5.3),
                    (705.4, cy - 5.3),
                    (705.4, cy - 10.4),
                    (716, cy),
                    (705.4, cy + 10.4),
                    (705.4, cy + 5.3),
                    (692.9, cy + 5.3),
                    (692.9, cy + 10.4),
                ],
                "transfer",
                "transfer_edge",
            )
    block(718, 72.2, 50, 349.1, "event", True)
    block(36.14, 288.43, 42.76, 95.72, "encoder", True)
    for dx, dy in [(0, 0), (18.1, 153.6)]:
        with group("weight-counter" if dx == 0 else "activation-counter"):
            layers[-1].set("transform", f"translate({dx} {dy})")
            wire((59.4, 156.7), (82.4, 156.7))
            wire((152.3, 156.7), (119.2, 156.7))
            wire((199, 156.3), (233, 156.3))
            for a, b in [(62.4, 152.3), (134.5, 152.3), (208.5, 152)]:
                tick(a, b)
            wire((101.1, 173.5), (101.1, 229), (162.3, 229), (162.3, 207))
            wire((191, 229), (191, 207))
            wire((124.4, 197.2), (147.2, 197.2))
            wire((175.7, 191), (175.7, 169.7))
            for a, b in [(158.9, 218.6), (187.2, 218.4), (171.8, 179.3)]:
                tick(a, b)
            polygon([(138.6, 207), (153, 191.2), (199, 191.2), (213.2, 207)], "counter")
            box(152.3, 143, 46.6, 26.6, "counter", "ink")
            path("M199 158 L188.8 162.4 L199 166.9")
            element(
                "circle",
                cx=101.1,
                cy=156.3,
                r=17.36,
                fill=PALETTE["counter"],
                stroke="black",
                stroke_width=1.47,
            )
            box(98.8, 144.8, 4.6, 23, "ink")
            box(89.6, 154, 23, 4.6, "ink")
    path(
        "M292.6 149.5 L168.1 94.7 M292.6 149.5 L247.2 375.6",
        stroke="detail",
        sw=2.21,
        stroke_dasharray="8.82 6.62",
    )


def global_check():
    for i, x in enumerate(LAYOUT["global_lanes"]):
        with group(f"global-check-lane-{i + 1}"):
            for y in (68.4, 122.8, 229):
                block(x - 42.55, y - 0.3 * (i == 4), 85.1, 40.65)
            for a, b, c in [
                (x + 8.2, 109, 122.8),
                (x + 8.2, 163.4, 182.5),
                (x - 7.6, 163.4, 182.5),
                (x, 211.7, 229),
                (x, 269.7, 287.2),
            ]:
                if b == 109:
                    wire((a, b), (a, c), arrow=False)
                else:
                    down(a, b, c)
            gate(x - 0.6 * (i == 4), (182.97, 182.33, 182.61, 181.98, 181.98)[i])
    down(1312.7, 269, 287.2)
    block(821.3, 287.1, 278.1, 35.85, "encoder", True)
    block(1110.66, 287.05, 224, 35.85, "encoder", True)
    down(917.6, 323, 358)
    wire((1162, 323), (1162, 339.7), (994.2, 339.7), (994.2, 358))
    wire((1023.4, 323), (1023.4, 334.2), (1187.8, 334.2), (1187.8, 357.8))
    down(1249.1, 323, 357.8)
    tick(1183.5, 338)
    tick(1244.7, 336.7)
    block(876.98, 357.91, 166.7, 35.8, "encoder", True)
    polygon(
        [(1138.4, 357.8), (1305, 357.8), (1271.9, 393.6), (1171.8, 393.6)], "encoder"
    )
    wire((1043.7, 375.9), (1154.8, 375.9))
    down(960.3, 394, 418.5)
    down(1222.1, 393.6, 418.3)
    tick(1217.7, 398.4)


def exception_logic():
    for x in LAYOUT["exception_lanes"]:
        for y in (60, 192.9, 247.4, 346.5):
            block(x - 42.55, y, 85.1, 40.65)
        down(x, 100.6, 118.4)
        wire((x + 5.6, 233.6), (x + 5.6, 247.4), arrow=False)
        down(x - 7.2, 288, 306.8)
        down(x + 5.6, 288, 306.8)
        gate(x - 0.6, 300 - (x - 1431.9) * 0.00515, kind="or")
        down(x - 0.6, 329, 346.5)
        down(x - 0.6, 387.1, 404.5)
    for x, y in [(1389.75, 118.13), (1389.13, 404.29)]:
        block(x, y, 278.1, 35.9, "encoder", True)
        wire((x + 278, y + 17.8), (x + 324, y + 17.8))
        tick(1681.2, y + 13.3)


def event_generation():
    stack(40.6, 523.1, 83.3, 30, ["register"])
    stack(40.5, 554.6, 83.3, 30, ["register"])
    block(147.5, 521.9, 145.7, 35.6, "address")
    wire((124.2, 539.7), (147.5, 539.7))
    tick(128, 535)
    wire((124, 563.3), (281.9, 564.6), arrow=False)
    for x in (167.3, 220.8, 274.2):
        down(x - 7.7, 557.5, 581.2)
        down(x + 7, 564, 581.2)
        gate(x, 581)
        down(x, 610.2, 622.7)
    for x in [174.1, 228]:
        dot(x, 564.3)
    for x1, y in [(30.4, 636.9), (31.1, 738.1)]:
        block(x1, y, 62.5, 45.9, "address")
    for pts in [
        [(92.9, 651.6), (197.8, 651.6)],
        [(93, 659.6), (145.5, 659.6), (145.5, 702.5), (197.5, 702.5)],
        [(93, 667.5), (134.2, 667.5), (134.2, 751.9), (197.4, 751.9)],
        [(93.5, 751.9), (117.3, 751.9), (117.3, 671.4), (196.5, 671.4)],
        [(93.5, 761), (145.6, 761), (145.6, 719.3), (198, 719.3)],
        [(93.5, 770), (197, 770)],
    ]:
        wire(*pts)
    for y in [644.4, 694.1, 744.2]:
        or_right(191.1, y)
        wire((232.8, y + 16.7), (255.2, y + 16.7))
        block(255.3, y - 6.3, 49, 45.9)
    for ya, yb in [(659.6, 678.1), (710.9, 692.6), (710.9, 728.8), (761, 742.2)]:
        wire((304.3, ya), (310.1, ya), (310.1, yb), (344.5, yb))
    box(321, 634.2, 144.2, 153.2, "none", "edge", 24.1, 3.3)
    for y in [669.4, 719.4]:
        or_right(336.1, y)
        wire((377.8, y + 16.7), (398.4, y + 16.7))
        block(398.3, y - 6.4, 53.5, 45.9)
    path(
        "M21.17 557.82 L61.38 636.64 M324.92 579.59 L61.38 636.64",
        stroke="detail",
        sw=2.21,
        stroke_dasharray="8.82 6.62",
    )


def page_precision():
    polygon([(527.3, 547.4), (712.1, 547.4), (675.3, 571), (564.3, 571)], "encoder")
    for x in [559.8, 620.1, 674.9]:
        down(x, 532.6, 547.4)
    wire((725.7, 563.2), (692.6, 563.2))
    for j in range(3):
        x = 543.3 + 76.25 * j
        wire((619.6, 571), (619.6, 578.4), (x, 578.4), (x, 592.8))
        block(x - 31.2, 592.8, 62.5, 33.4)
        block(x + 5.7, 638.9, 62.5, 33.4)
        down(x, 626.2, 696.1)
        wire((x + 38.8, 672.2), (x + 38.8, 680.1), (x + 15.6, 680.1), (x + 15.6, 696.2))
        gate(x + 8.1, 697)
        down(x + 8.1, 726.2, 744.4)
    block(512.1, 744.4, 252, 35.9, "encoder", True)


def associative_match():
    wire((764, 762.3), (855.4, 762.3), (855.4, 575.9), (985.4, 575.9))
    tick(784.1, 757.7)
    wire((934.1, 628.5), (985.4, 628.5))
    wire((1009.8, 682.7), (1009.8, 655.1))
    polygon([(985.3, 539.3), (1027.1, 565.4), (1027.1, 644), (985.3, 670.1)], "event")
    for i, x in enumerate(LAYOUT["match_lanes"]):
        with group(f"associative-register-{i + 1}"):
            stack(x - 25, 526.3, 50, 31.75, ["register", "register"])
            down(x, 589.8, 625.9)
            tick(x - 4.4, 607.2)
            wire(
                (x - 25, 542.8),
                (x - 39.5, 542.8),
                (x - 39.5, 670),
                (x - 6.8, 670),
                (x - 6.8, 690.4),
            )
            wire((x - 49.7, 604.7), (x - 49.7, 644.2), (x - 25, 644.2))
            dot(x - 49.7, 604.7)
            block(x - 25, 626.1, 50, 36.1, "event", True)
            down(x + 6.6, 662.2, 690.4)
            gate(x, 690.6, "event")
            down(x, 719.8, 740.1)
    wire((1027.1, 604.8), (1432.2, 604.8))
    tick(1397.5, 600.3)
    block(1075.4, 740.5, 299.7, 37.5, "event", True)


def page_address():
    wire((1375.1, 759.2), (1465.5, 759.2), (1465.5, 642.2), (1556.4, 642.2))
    tick(1419.1, 754.7)
    for x in [1558.7, 1617.6, 1676.5, 1734]:
        stack(x - 25, 538.8, 50, 31.9, ["address", "address"])
        down(x, 602.6, 627.7)
        tick(x - 4.4, 605.9)
    polygon(
        [(1533.7, 627.7), (1758.9, 627.7), (1713.8, 656.9), (1578.8, 656.9)], "event"
    )
    wire((1646.5, 656.9), (1646.5, 678.8), arrow=False)
    for x in (1592.9, 1700.9):
        wire((1646.5, 678.8), (x, 678.8), (x, 703.5))
    for x, y in [(1642.2, 663.2), (1612.9, 675.1), (1671.9, 675.1)]:
        tick(x, y)


def dividers():
    for x, y, a, b in [
        (24.83, 460.19, 1787.72, 460.19),
        (792.2, 20.7, 792.2, 436.4),
        (1359.1, 25.4, 1359.1, 441.1),
        (478.8, 485.92, 478.8, 786.96),
        (829.47, 489.65, 829.47, 790.69),
        (1481.18, 489.65, 1481.18, 790.69),
    ]:
        path(
            f"M{x} {y} L{a} {b}",
            stroke="divider",
            sw=3.31,
            stroke_dasharray="13.23 9.92",
        )


# Label origin, baseline, text, source em size, fitted advance and style.
LABELS = {
    "a": [
        (351.58, 61.27, "Register Page of Submatrix 1", 26.47, 313.37, "sans"),
        (350.92, 254.36, "Register Page of Submatrix  2", 26.47, 318.88, "sans"),
        (735.08, 152.53, "Reorder Dispatcher", 23.47, 188.01, "vertical"),
        (34.18, 43.73, "(a) Reorder Engine Overview", 23.47, 279.34, "sans"),
        (62.12, 303.03, "Precision", 17.64, 66.57, "vertical"),
        (40.95, 313.62, "Buffer", 17.64, 45.41, "vertical"),
        (204.12, 402.11, "Activation", 16.23, 69.26, "sans"),
        (201.83, 421.52, "Start Addr.", 16.23, 73.67, "sans"),
        (202.74, 235.87, "Weight", 16.23, 48.97, "sans"),
        (190.39, 255.27, "Start Addr.", 16.23, 73.67, "sans"),
        (43.03, 161.03, "1", 16.23, 8.23, "sans"),
        (304.44, 114.66, "Addr Gen", 17.64, 69.62, "vertical"),
        (149.99, 136.96, "Weight Addr.", 16.23, 89.9, "sans"),
        (140.88, 287.36, "Activation Addr.", 16.27, 109.85, "sans"),
        (304.4, 309.97, "Addr Gen", 17.68, 69.74, "vertical"),
    ],
    "b": [
        (28.78, 504.72, "(b) Page Event Generation", 23.47, 253.36, "sans"),
        (355.56, 548.55, "Precision", 20.64, 78.03, "sans"),
        (356.8, 573.25, "Blending", 20.68, 75.41, "sans"),
        (342.86, 597.98, "(ws_max=2)", 20.64, 103.53, "sans"),
        (51.82, 655.12, "R0", 17.64, 18.93, "sans"),
        (47.59, 676.29, "Dec", 17.64, 27.37, "sans"),
        (189.36, 545.66, "Decoder", 17.68, 61.49, "sans"),
        (51.4, 543.57, "Precision", 16.23, 61.39, "white"),
        (64.95, 575.15, "Valid", 16.23, 34.27, "white"),
        (52.56, 756.32, "R3", 17.64, 18.93, "sans"),
        (48.33, 777.49, "Dec", 17.68, 27.33, "sans"),
        (52.67, 718.88, "···", 23.47, 16.95, "sans"),
        (169.54, 667.29, "···", 23.47, 16.95, "sans"),
        (169.54, 717.01, "···", 23.47, 16.95, "sans"),
        (170.17, 766.24, "···", 23.47, 16.95, "sans"),
    ],
    "c": [
        (860.49, 311.91, "Priority Encoder (ws=1)", 20.64, 199.5, "sans"),
        (1123.0, 311.91, "Priority Encoder (ws=2)", 20.64, 199.53, "sans"),
        (891.12, 382.78, "Priority Encoder", 20.64, 138.29, "sans"),
        (1182.91, 378.47, "1", 17.68, 8.96, "sans"),
        (1244.74, 378.07, "0", 17.68, 8.96, "sans"),
        (1308.21, 260.89, "0", 17.64, 8.95, "sans"),
        (845.99, 348.23, "Valid", 20.64, 42.61, "sans"),
        (1123.35, 438.53, "Global Match Precision", 20.64, 196.93, "sans"),
        (1264.6, 347.49, "Precision", 20.64, 77.91, "sans"),
        (879.37, 437.58, "Global Match Valid", 20.64, 161.63, "sans"),
        (823.09, 40.02, "(c) Global Check", 23.47, 156.31, "sans"),
    ],
    "d": [
        (568.92, 769.17, "Priority Encoder", 20.64, 138.14, "sans"),
        (747.72, 545.3, "Global", 20.64, 56.09, "sans"),
        (748.25, 570.01, "Match", 20.64, 54.68, "sans"),
        (736.6, 594.71, "Precision", 20.64, 77.91, "sans"),
        (499.78, 502.22, "(d) Page Precision Retrieving", 23.5, 277.17, "sans"),
        (538.92, 531.04, "“110”", 17.64, 42.34, "sans"),
        (596.37, 531.04, "“011”", 17.64, 42.34, "sans"),
        (654.09, 531.34, "“001”", 17.64, 42.34, "sans"),
        (615.28, 563.58, "1", 16.23, 8.23, "sans"),
        (670.97, 563.58, "0", 16.23, 8.23, "sans"),
        (559.21, 564.11, "2", 16.23, 8.23, "sans"),
    ],
    "e": [
        (1704.23, 71.75, "Page", 20.64, 40.85, "sans"),
        (1682.71, 96.45, "Exception", 20.64, 83.87, "sans"),
        (1685.71, 121.15, "Precision", 20.64, 77.91, "sans"),
        (1459.03, 429.18, "Priority Encoder", 20.64, 138.14, "sans"),
        (1692.76, 345.4, "Global", 20.64, 56.0, "sans"),
        (1678.83, 370.1, "Exception", 20.64, 83.87, "sans"),
        (1681.83, 394.81, "Precision", 20.64, 77.91, "sans"),
        (1459.66, 142.96, "Priority Encoder", 20.64, 138.14, "sans"),
        (1384.89, 39.82, "(e) Page/Global Exception Logic", 23.47, 306.51, "sans"),
    ],
    "f": [
        (
            858.09,
            504.37,
            "(f) Page Register Associative Matching",
            23.47,
            369.73,
            "sans",
        ),
        (885.9, 633.24, "Page", 20.64, 40.73, "sans"),
        (864.37, 657.94, "Exception", 20.64, 83.87, "sans"),
        (867.37, 682.64, "Precision", 20.64, 77.91, "sans"),
        (867.73, 569.09, "Page Match", 20.64, 99.93, "sans"),
        (878.66, 593.79, "Precision", 20.68, 77.94, "sans"),
        (980.32, 708.75, "Global", 20.64, 56.0, "sans"),
        (957.38, 733.45, "Match Valid", 20.64, 101.71, "sans"),
        (994.33, 582.53, "1", 20.64, 10.47, "sans"),
        (994.33, 632.54, "0", 20.64, 10.47, "sans"),
        (1084.77, 651.06, "=", 20.64, 10.28, "sans"),
        (1174.58, 651.06, "=", 20.64, 10.28, "sans"),
        (1265.51, 651.06, "=", 20.64, 10.28, "sans"),
        (1355.29, 651.06, "=", 20.64, 10.28, "sans"),
        (1155.95, 766.02, "Priority Encoder", 20.68, 138.19, "sans"),
        (1411.82, 542.55, "Page", 20.64, 40.73, "sans"),
        (1395.06, 567.26, "Dispatch", 20.64, 74.29, "sans"),
        (1393.12, 591.96, "Precision", 20.64, 77.91, "sans"),
        (1398.94, 688.22, "Page", 20.64, 40.73, "sans"),
        (1384.47, 712.92, "Register", 20.64, 69.4, "sans"),
        (1395.59, 737.62, "Index", 20.68, 47.25, "sans"),
    ],
    "g": [
        (1501.66, 505.22, "(g) Page Address Retrieving", 23.47, 265.63, "sans"),
        (1562.0, 730.6, "Weight", 20.64, 61.31, "sans"),
        (1558.12, 755.3, "Address", 20.64, 68.89, "sans"),
        (1657.1, 729.54, "Activation", 20.68, 87.45, "sans"),
        (1666.45, 754.27, "Address", 20.64, 68.89, "sans"),
    ],
}

# Event identifier, lower precision/window index, upper page index.
FORMULAS = {
    "b": [
        (267.67, 667.89, "E", "3", "l"),
        (267.67, 717.82, "E", "2", "l"),
        (267.67, 768.04, "E", "1", "l"),
        (407.55, 692.31, "E", "3,2", "l"),
        (407.55, 742.28, "E", "2,2", "l"),
    ],
    "c": [
        (851.77, 95.37, "E", "3", "2"),
        (948.28, 95.42, "E", "2", "2"),
        (1044.79, 95.42, "E", "1", "2"),
        (1136.16, 94.9, "E", "3,2", "2"),
        (1232.67, 94.62, "E", "2,2", "2"),
        (851.77, 149.77, "E", "3", "1"),
        (948.28, 149.84, "E", "2", "1"),
        (1044.79, 149.84, "E", "1", "1"),
        (1136.16, 149.31, "E", "3,2", "1"),
        (1232.67, 149.0, "E", "2,2", "1"),
        (851.77, 255.22, "E", "3", ""),
        (948.28, 255.22, "E", "2", ""),
        (1044.79, 255.22, "E", "1", ""),
        (1136.16, 254.92, "E", "3,2", ""),
        (1232.67, 254.64, "E", "2,2", ""),
    ],
    "d": [
        (568.21, 662.46, "E", "3", "l"),
        (644.46, 662.32, "E", "2", "l"),
        (720.73, 662.32, "E", "1", "l"),
        (513.62, 616.33, "Mask", "3", "l"),
        (589.87, 616.2, "Mask", "2", "l"),
        (666.13, 616.2, "Mask", "1", "l"),
    ],
    "e": [
        (1419.79, 219.93, "E", "3", "0"),
        (1516.27, 219.78, "E", "2", "0"),
        (1612.78, 219.78, "E", "1", "0"),
        (1419.79, 274.33, "E", "3", "1"),
        (1516.27, 274.37, "E", "2", "1"),
        (1612.78, 274.37, "E", "1", "1"),
        (1407.79, 372.82, "EXC", "3", ""),
        (1504.63, 372.47, "EXC", "2", ""),
        (1601.44, 372.82, "EXC", "1", ""),
        (1420.39, 87.25, "E", "3", "l"),
        (1516.9, 87.13, "E", "2", "l"),
        (1612.88, 87.13, "E", "1", "l"),
    ],
}


def formula(x, y, base, sub, sup):
    advance = {"E": 11.6, "EXC": 34.93, "Mask": 46.64}[base]
    label(x, y, base, 18, advance, family="math", italic=True)
    x += advance + 0.05
    label(
        x,
        y + (4.24 if sup else 3.53),
        sub,
        13.15,
        7.7 if len(sub) == 1 else 18.11,
        family="math",
    )
    if sup:
        label(
            x,
            y - (7.23 if sup == "l" else 7.06),
            sup,
            13.15,
            4.77 if sup == "l" else 7.7,
            family="math",
            italic=sup == "l",
        )


def annotations(panel):
    for x, y, content, em, advance, style in LABELS[panel]:
        label(
            x,
            y,
            content,
            em * 0.91,
            advance,
            rotate=90 if style == "vertical" else 0,
            fill="paper" if style == "white" else "ink",
        )
    for fields in FORMULAS.get(panel, []):
        formula(*fields)


def main():
    root.clear()
    root.set("xmlns", "http://www.w3.org/2000/svg")
    w, h = LAYOUT["width"], LAYOUT["height"]
    root.set("width", str(w))
    root.set("height", str(h))
    root.set("viewBox", f"0 0 {w} {h}")
    element("title").text = "HAP reorder engine datapath"
    defs = element("defs")
    marker = ET.SubElement(
        defs,
        "marker",
        id="arrow",
        markerUnits="userSpaceOnUse",
        markerWidth="9",
        markerHeight="9",
        refX="1.47",
        refY="4.41",
        orient="auto",
    )
    ET.SubElement(marker, "path", d="M0 0 L8.82 4.41 L0 8.82 Z", fill=PALETTE["ink"])
    box(0, 0, w, h, "paper")
    with group("panel-dividers"):
        dividers()
    for panel, draw in zip(
        "abcdefg",
        (
            overview,
            event_generation,
            global_check,
            page_precision,
            exception_logic,
            associative_match,
            page_address,
        ),
    ):
        with group(f"panel-{panel}-{draw.__name__.replace('_', '-')}"):
            draw()
            with group(f"labels-{panel}"):
                annotations(panel)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
