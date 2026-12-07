"""Draw the Adana hardware overview using editable, pixel-space SVG primitives."""

from pathlib import Path
from contextlib import contextmanager
from xml.etree import ElementTree as ET
from math import hypot

PALETTE = dict(
    paper="#ffffff",
    ink="#000000",
    frame="#36393d",
    engine="#fffdf3",
    buffer="#eeeeee",
    decoder="#ebf0ff",
    multiplier="#eee6ff",
    tree="#fff2e8",
    dequant="#ffe8ed",
    stages="#f0fae0",
    scale="#d09c32",
    acc="#3c52de",
)
FONTS = dict(label="Lato", math="Liberation Sans")
LAYOUT = dict(
    width=2210,
    height=632,
    tile_origins=(320.89, 965.64),
    rows=(274.72, 369.07, 463.43, 557.78),
    pitch=94.35,
    cell=63.6,
    cell_bounds_y=((243.24, 306.61), (337.19, 400.57), (431.49, 495.64)),
    column_extents=(
        ((-31.95, 31.45), (-32.02, 32.18), None, (-31.92, 31.46)),
        ((-31.69, 31.72), (-31.82, 31.54), None, (-31.64, 31.72)),
    ),
)
P = PALETTE
svg = ET.Element(
    "svg",
    xmlns="http://www.w3.org/2000/svg",
    width=str(LAYOUT["width"]),
    height=str(LAYOUT["height"]),
    viewBox="0 0 {width} {height}".format(**LAYOUT),
)
parent = svg


def element(tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


@contextmanager
def group(name=None, **attrs):
    global parent
    previous = parent
    parent = element("g", **({"id": name} if name else {}), **attrs)
    try:
        yield
    finally:
        parent = previous


def rect(x, y, w, h, r=0, fill="paper", edge="ink", width=2.36, shadow=True, **attrs):
    props = {"filter": "url(#shadow)"} if shadow else {}
    element(
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        fill=P[fill],
        stroke=P[edge],
        stroke_width=width,
        **props,
        **attrs,
    )


def route(d, color="ink", end=False, start=False, dashed=False, width=2.36):
    attrs = {}
    if end:
        attrs["marker_end"] = f"url(#end-{color})"
    if start:
        attrs["marker_start"] = f"url(#start-{color})"
    if dashed:
        attrs["stroke_dasharray"] = "7.08 7.08"
    element("path", d=d, fill="none", stroke=P[color], stroke_width=width, **attrs)


def wire(x, y, X, Y, **attrs):
    length = hypot(X - x, Y - y)
    if length and attrs.get("end", True):
        ux, uy = (X - x) / length, (Y - y) / length
        X -= 2.3 * ux
        Y -= 2.3 * uy
        if attrs.get("start"):
            x += 2.3 * ux
            y += 2.3 * uy
    route(f"M{x} {y} L{X} {Y}", **{"end": True, **attrs})


def trace(points, color="ink", end=True, radius=7):
    """Round the orthogonal elbows, preserving the specified ports."""
    d = "M%g %g" % points[0]
    for a, b, c in zip(points, points[1:], points[2:]):
        u = (a[0] - b[0], a[1] - b[1])
        v = (c[0] - b[0], c[1] - b[1])
        lu, lv = hypot(*u), hypot(*v)
        r = min(radius, lu / 2, lv / 2)
        d += " L%g %g Q%g %g %g %g" % (
            b[0] + r * u[0] / lu,
            b[1] + r * u[1] / lu,
            *b,
            b[0] + r * v[0] / lv,
            b[1] + r * v[1] / lv,
        )
    X, Y = points[-1]
    if end:
        dx, dy = X - points[-2][0], Y - points[-2][1]
        length = hypot(dx, dy)
        X -= 2.3 * dx / length
        Y -= 2.3 * dy / length
    route(d + " L%g %g" % (X, Y), color, end)


# Optical alignment of the editable substitute lettering (offset and aspect).
LABEL_METRICS = {
    "PE": (-1.75, 1.45, 0.925, 1.105),
    "DEC": (-0.13, 2.04, 0.97, 1.06),
    "AT": (0.7, 0.3, 1.16, 0.945),
    "DQ": (-0.37, 1.44, 0.99, 1.03),
    "Buf": (-1.8, 0.26, 1.0, 1.015),
    "Quant": (-0.8, 1.04, 1.0, 1.005),
    "ACC": (0.75, 0.35, 1.0, 0.925),
    "DDR": (-0.28, 0.6, 0.93, 0.945),
    "Vector": (-1.3, 0.11, 1.06, 0.985),
    "Nonlinear": (-1.5, 0.0, 1.0, 0.975),
    "MM Engine": (0.11, 0.65, 1.03, 1.02),
    "QUANT": (0.35, -0.32, 1.08, 0.98),
    "Engine": (1.1, 0.0, 1.025, 1.025),
    "Stage 0": (2.4, 0.5, 1.105, 1.015),
    "Stage 1": (2.37, 0.35, 1.075, 0.985),
    "&": (0.35, 0.0, 0.925, 1.025),
    "min": (0.0, -0.35, 1.025, 1.025),
    "max": (-1.5, 0.0, 0.975, 1.025),
    "Z": (-0.35, 0.35, 1.075, 1.0),
    "1": (0.4, 0.0, 1.025, 1.025),
    "2": (0.4, -0.75, 1.075, 0.95),
    "16": (-1.15, 0.0, 0.95, 1.05),
}


def text(x, y, s, size=24, italic=False, color="ink", family="label"):
    dx, dy, sx, sy = LABEL_METRICS.get(s, (0, 0, 1, 1))
    el = element(
        "text",
        x=0,
        y=0,
        transform=f"translate({x + dx:g} {y + dy:g}) scale({sx} {sy})",
        font_family=FONTS[family],
        font_size=size,
        font_style="italic" if italic else "normal",
        fill=P[color],
        text_anchor="middle",
    )
    el.text = s


def dots(x, y, vertical=False):
    for t in (-15.7, 0, 15.7):
        element(
            "circle",
            cx=x + (0 if vertical else t),
            cy=y + (t if vertical else 0),
            r=2.7,
            fill=P["ink"],
        )


def block(x, y, w, h, label, fill="paper", edge="ink", r=4.3):
    top = y - h / 2
    if label in ("PE", "AT", "DQ", "ACC", "Quant") and y in LAYOUT["rows"][:3]:
        top, bottom = LAYOUT["cell_bounds_y"][LAYOUT["rows"].index(y)]
        h = bottom - top
    rect(x - w / 2, top, w, h, r, fill, edge)
    text(x, y + 9.4, label, 24, label == "ACC", "acc" if label == "ACC" else "ink")


def frame(x, y, w, h, color, r=12):
    rect(x, y, w, h, r, color, "frame")


def definitions():
    defs = ET.SubElement(svg, "defs")
    f = ET.SubElement(defs, "filter", id="shadow", x="-40%", y="-40%", width="190%", height="190%")
    ET.SubElement(
        f, "feGaussianBlur", attrib={"in": "SourceAlpha", "stdDeviation": "1.9", "result": "blur"}
    )
    ET.SubElement(
        f, "feOffset", attrib={"in": "blur", "dx": "1.55", "dy": "2.35", "result": "offset"}
    )
    ET.SubElement(f, "feComponentTransfer", attrib={"in": "offset", "result": "shade"}).append(
        ET.Element("feFuncA", type="linear", slope=".33")
    )
    m = ET.SubElement(f, "feMerge")
    for layer in ("shade", "SourceGraphic"):
        ET.SubElement(m, "feMergeNode", attrib={"in": layer})
    for color in ("ink", "acc", "scale"):
        for side in ("start", "end"):
            m = ET.SubElement(
                defs,
                "marker",
                id=f"{side}-{color}",
                refX="8.08",
                refY="5",
                markerWidth="10",
                markerHeight="10",
                markerUnits="userSpaceOnUse",
                orient="auto-start-reverse",
                viewBox="0 0 10 10",
                overflow="visible",
            )
            ET.SubElement(
                m,
                "path",
                d="M1 1.46 L8.08 5 L1 8.54",
                fill="none",
                stroke=P[color],
                attrib={"stroke-width": "2.36"},
            )


def tile(origin, index):
    cols = [origin + k * LAYOUT["pitch"] for k in range(4)]
    rows = LAYOUT["rows"]
    half = LAYOUT["cell"] / 2
    at = cols[-1] + 98.25
    dq = at + 62.65
    with group(f"tile-{index}"):
        block((cols[0] + cols[-1]) / 2, 54.43, 346.8, 64.26, "Buf", "buffer", "frame", 5.3)
        for i, x in enumerate(cols):
            if i != 2:
                left, right = LAYOUT["column_extents"][index - 1][i]
                box_x = x + (left + right) / 2
                box_width = right - left
                wire(x, 87, x, 131.8)
                block(box_x, 152.40, box_width, 40.22, "DEC")
                wire(x, 172.5, x, 242.9)
                text(x - (47 if i == 3 else 43), 320, "16" if i == 3 else str(i + 1), 24, True)
            else:
                wire(x, 87, x, 131.8)
                dots(x, 156.9)
                wire(x, 172.5, x, 242.9)
            for j, y in enumerate(rows):
                if j < 3:
                    wire(x, y + half, x, y + LAYOUT["pitch"] - half)
                if i == 2:
                    dots(x, y)
                elif j == 3:
                    dots(x, y, True)
                else:
                    block(box_x, y, box_width, 2 * half, "PE")
                X = cols[i + 1] - half if i < 3 else at - 20
                wire(x + half, y, X, y)
        for j, y in enumerate(rows):
            with group(opacity=1 if j == 0 else 0.20):
                if j < 3:
                    block(at, y, 40, 2 * half, "AT")
                    block(dq, y, 55.1, 2 * half, "DQ")
                    wire(at + 20, y, dq - 27.5, y)
                    if j:
                        wire(dq, y - LAYOUT["pitch"] + half, dq, y - half)
                    if index == 2:
                        wire(dq + 27.5, y, 1523, y, color="acc")
                        block(1555.4, y, 64.3, 2 * half, "ACC", edge="acc")
                else:
                    for x in [at, dq, 1555.4] if index == 2 else [at, dq]:
                        dots(x, y, True)


def scale_label(x, y, sub, bg):
    rect(x - 14, y - 18, 29, 24, 0, bg, bg, 0, False)
    text(x - 5, y + 4, "S", 23, True, "scale")
    text(x + 9, y + 10, sub, 19, True, "scale")


def main_array():
    frame(131.9, 109.15, 1486.95, 496.55, "engine", 15)
    with group("tile-interconnect"):
        trace(
            [
                (227, 274.72),
                (258, 274.72),
                (258, 196.08),
                (847.8, 196.08),
                (847.8, 274.72),
                (934, 274.72),
            ]
        )
        trace(
            [(792, 274.72), (879.2, 274.72), (879.2, 196.08), (1555.4, 196.08), (1555.4, 243)], "acc"
        )
        trace([(69.5, 243), (69.5, 219.71), (1396, 219.71), (1396, 243)], "scale")
        trace([(731, 219.71), (751, 219.71), (751, 243)], "scale")
        for dx in (0, 644.85):
            trace([(635.8 + dx, 54.5), (765.1 + dx, 54.5), (765.1 + dx, 243)], "scale")
            scale_label(679 + dx, 61, "T", "paper")
            scale_label(663 + dx, 225, "L", "engine")
    with group("input-buffer-and-row-decoders"):
        block(69.3, 416.4, 64.2, 346.2, "Buf", "buffer", "frame", 5.1)
        for j, y in enumerate(LAYOUT["rows"]):
            wire(101.5, y, 163, y)
            wire(227, y, 288.9, y)
            if j < 3:
                block(195.15, y, 63.8, 40.2, "DEC")
            else:
                dots(195.15, y, True)
    for i, x in enumerate(LAYOUT["tile_origins"], 1):
        tile(x, i)
    text(1512, 162.2, "MM Engine", 33, True)


def memory():
    with group("quant-engine-and-memory"):
        frame(1743, 219.25, 158.4, 386.5, "engine", 13)
        block(1681, 416.4, 64.2, 346.2, "Buf", "buffer", "frame", 5.1)
        for x, w, r, offset, labels in [
            (1932.25, 78.95, 7, 0.5, ["DDR"]),
            (2042, 126.85, 11, 0, ["Vector", "&", "Nonlinear"]),
        ]:
            rect(x, 243.15, w, 346.35, r, stroke_dashoffset=offset, stroke_dasharray="7.08 7.08")
            for i, s in enumerate(labels):
                text(x + w / 2, 426 + (i - (len(labels) - 1) / 2) * 28, s)
        for j, y in enumerate(LAYOUT["rows"]):
            wire(1587.5, y, 1649, y, start=True)
            wire(1767.3, y, 1713, y)
            wire(1878.5, y, 1932.4, y, start=True)
            if j < 3:
                block(1822.8, y, 111.1, 63.6, "Quant", r=5)
        wire(1713, 416.25, 1932.4, 416.25, start=True)
        wire(2011.1, 416.25, 2042, 416.25, start=True)
        text(1822.8, 544.9, "QUANT", 30, True)
        text(1822.8, 580, "Engine", 30, True)


def operator(x, y, s, r=15.7):
    element("circle", cx=x, cy=y, r=r, fill=P["paper"], stroke=P["ink"], stroke_width=2.4)
    if s in ("+", "-", "/"):
        wire(x - 11.7, y, x + 11.7, y, end=False)
        if s == "+":
            wire(x, y - 11.7, x, y + 11.7, end=False)
        if s == "/":
            for dy in (-7, 7):
                element("circle", cx=x, cy=y + dy, r=1.8)
    elif s == "x":
        for sign in (1, -1):
            wire(x - 7.8, y - sign * 7.8, x + 7.8, y + sign * 7.8, end=False)
    else:
        a = 1 if s == ">" else -1
        route(f"M{x - 7 * a} {y - 8} l{16 * a} 8 l{-16 * a} 8")


def register(x, y, w, h, horizontal=False, inlet=None):
    rect(x, y, w, h, 2.5)
    if horizontal:
        route(f"M{x + 8} {y + 1} l4 8 l4 -8")
    else:
        route(f"M{x + 1} {y + (h - 17 if inlet is None else inlet)} l8 4 l-8 4")


def mux(x, y, w, h, taper=0.2):
    element(
        "polygon",
        points=f"{x},{y} {x + w},{y + h * taper} {x + w},{y + h * (1 - taper)} {x},{y + h}",
        fill=P["paper"],
        stroke=P["ink"],
        stroke_width=2.4,
    )


def leaders(lines):
    for x, y, X, Y in lines:
        wire(x, y, X, Y, dashed=True, end=False)


def decode_detail():
    with group("decoder-detail"):
        leaders([(22, 157, 163, 255), (258.7, 157, 227, 255)])
        frame(22.18, 30.42, 236.49, 126.2, "decoder", 10)
        for points in [
            [(22, 54.5), (46.5, 54.5)],
            [(78, 54.5), (93.9, 54.5)],
            [(22, 86), (62.5, 86), (62.5, 70.2)],
            [(22, 86), (140.8, 86)],
            [(22, 117.6), (93.9, 117.6)],
            [(125.3, 117.6), (140.8, 117.6)],
            [(109.6, 157), (109.6, 133.3)],
            [(93.9, 49.6), (152.7, 49.6), (152.7, 69)],
            [(93.9, 61), (109.6, 61), (109.6, 101.7)],
            [(164.6, 101.6), (180.4, 101.6)],
            [(196.1, 157), (196.1, 117.6)],
            [(211.8, 101.6), (227.6, 101.6)],
            [(243.5, 101.6), (258.8, 101.6)],
        ]:
            trace(points)
        wire(94, 44.8, 94, 65, end=False)
        for x, y, s in [(62.5, 54.5, "-"), (109.6, 117.6, "+"), (196.1, 101.6, "-")]:
            operator(x, y, s)
        mux(141, 62, 23.6, 79)
        register(227.6, 77.5, 16, 48.4)
        text(119, 74, "d", 24, True)
        text(164, 50, "±", 20, True)
        text(181, 149.5, "Z", 25, True)
        for y, s in [(140, "1"), (154, "2")]:
            text(89.6, y, s, 13)
        wire(83.8, 143, 95.3, 143, end=False, width=1.5)


def multiplier_detail():
    with group("pe-multiplier-detail"):
        leaders([(741.2, 157, 934, 307), (867.6, 30.4, 932.8, 135), (956.2, 172.5, 997.4, 243)])
        frame(741.0, 30.42, 126.7, 126.2, "multiplier", 10)
        for pts in [
            [(765.15, 30.4), (765.15, 69.9)],
            [(765.15, 54.5), (780.3, 54.5)],
            [(828.8, 54.5), (867.6, 54.5)],
            [(804.5, 62.5), (804.5, 77.9)],
            [(773.4, 93.9), (788.6, 93.9)],
            [(765.15, 118), (765.15, 156.8)],
            [(804.5, 109.6), (804.5, 125.4), (835, 125.4)],
            [(851, 125.4), (867.6, 125.4)],
        ]:
            trace(pts)
        register(757.2, 70, 16.2, 48)
        register(780.3, 46.2, 48.5, 16.4, True)
        rect(835, 70, 16.1, 72, 2.6)
        route("M836 77 l8 4 -8 4")
        operator(804.5, 93.9, "x")


def tree_detail():
    with group("adder-tree-detail"):
        leaders([(682, 307, 705.6, 361), (722.5, 307, 904, 361)])
        frame(706, 361.1, 197.7, 204.5, "tree", 16)
        for k in range(4):
            y = 392.7 + 47.2 * k
            for offset in (-11, 11):
                wire(706, y + offset, 734, y + offset)
            Y = 416.3 + 47.2 * (k // 2) * 2
            trace([(761, y), (792.6, y), (792.6, Y + (15.7 if k % 2 else -15.7))], radius=2)
            operator(745.5, y, "+")
        for y in [416.3, 510.7]:
            trace([(808.3, y), (831.8, y), (831.8, 463.5 + (15.7 if y > 463 else -15.7))])
            operator(792.6, y, "+")
        wire(847.5, 463.5, 863, 463.5)
        wire(879, 463.5, 903.9, 463.5)
        operator(831.8, 463.5, "+")
        register(863.2, 431.6, 16.1, 64.3)


def dq_detail():
    with group("dequantization-detail"):
        leaders([(1382.3, 307, 1350.2, 368.4), (1437.8, 307, 1587.5, 368.4)])
        frame(1350.2, 368.5, 237.3, 189.4, "dequant", 16)
        for pts in [
            [(1445.2, 368.5), (1445.2, 396)],
            [(1445.2, 412.3), (1445.2, 557.6)],
            [(1413.8, 412.3), (1413.8, 443.5)],
            [(1350.2, 428), (1524, 428), (1524, 443.5)],
            [(1350.2, 459.5), (1365.8, 459.5)],
            [(1382, 459.5), (1398, 459.5)],
            [(1429.5, 459.5), (1461, 459.5), (1461, 491), (1476.2, 491)],
            [(1492.4, 491), (1524, 491), (1524, 475.3)],
            [(1539.7, 459.5), (1555, 459.5)],
            [(1571.3, 459.5), (1587.5, 459.5)],
        ]:
            trace(pts)
        for x, y, w, h in [
            (1366, 443.5, 16, 63.5),
            (1476.3, 451.5, 16.1, 79),
            (1555.1, 404.3, 16, 110.7),
        ]:
            register(x, y, w, h)
        register(1397.8, 396, 63.7, 16.4, True)
        for x in (1413.8, 1524):
            operator(x, 459.5, "x")
        for x, y, s in [(1374, 402, "T"), (1395, 524, "L")]:
            text(x, y, "S", 24, True)
            text(x + 13, y + 5.8, s, 19, True)


def bank(x, y, h):
    for i in range(4):
        register(x + i * 7.88, y + i * 7.88, 16.2, h, inlet=h - 16.3)


def quant_detail():
    with group("two-stage-quantizer-detail"):
        leaders([(1649, 197, 1767, 243), (2185, 197, 1878, 243)])
        frame(1648.9, 30.4, 535.9, 166.5, "stages", 13)
        route("M1814.75 31.5 V134 M1814.75 159 V195.5", dashed=True)
        paths = [
            [(1649, 74.1), (1665, 74.1)],
            [(1681, 62.4), (1720.2, 62.4)],
            [(1736.2, 78.1), (1736.2, 88), (1768, 88)],
            [(1768, 62.4), (1752, 62.4)],
            [(1705, 126), (1705, 141), (1720, 141)],
            [(1736.2, 156.7), (1736.2, 167), (1768, 167)],
            [(1768, 141), (1752, 141)],
            [(1705, 113.6), (1799.2, 113.6), (1799.2, 74.1), (1830, 74.1)],
            [(1848, 62.4), (1893, 62.4)],
            [(1948.5, 62.4), (1925, 62.4)],
            [(1909.1, 78.2), (1909.1, 93)],
            [(1909.1, 109.5), (1909.1, 125.4)],
            [(1870, 141), (1893, 141)],
            [(1925, 141), (1948.4, 141)],
            [(1964.7, 141), (1980, 141)],
            [(2020, 141), (2034.4, 141)],
            [(1995.5, 121.2), (1995.5, 98)],
            [(1995.5, 115), (1995.5, 109.5), (2042.7, 109.5)],
            [(1995.5, 73.6), (1995.5, 58.5), (2101.8, 58.5), (2101.8, 105)],
            [(2010, 58.5), (2019.3, 58.5), (2019.3, 86), (2004, 86)],
            [(2073.6, 117.5), (2089.4, 117.5)],
            [(2073.6, 149), (2089.4, 149)],
            [(2113.5, 133.2), (2129, 133.2)],
            [(2168.5, 145), (2184.6, 145)],
        ]
        for pts in paths:
            trace(pts)
        for x, y, h in [
            (1664.9, 46.2, 56.1),
            (1830.2, 46.2, 56.1),
            (2034.2, 70, 32.2),
            (2034.2, 125.4, 32),
            (2129.1, 105.5, 32.1),
        ]:
            bank(x, y, h)
        for y, s in [(62.4, ">"), (141, "<")]:
            operator(1736.2, y, s)
        for y in [46.2, 125.3]:
            register(1768.1, y, 16.1, 55.9, inlet=40.2)
        operator(1909.1, 62.4, "/")
        operator(1909.1, 141, "-")
        register(1885.1, 93, 48.5, 16.4, True)
        register(1948.4, 117.3, 16.2, 47.6, inlet=35.5)
        register(1987.3, 73.6, 16.3, 24.4)
        rect(1979.7, 121.2, 32.1, 32.1, 5.8)
        rect(1987.4, 128.7, 32.1, 32.1, 5.8)
        text(2003.5, 155.2, "R")
        mux(2089.9, 101.7, 23.6, 63.1, 0.125)
        for x, y, s in [
            (1694, 187.1, "Stage 0"),
            (1860.5, 187.1, "Stage 1"),
            (1742, 109, "min"),
            (1809, 152.6, "max"),
            (1961.5, 72.3, "S"),
            (1854, 150.8, "Z"),
            (2075.5, 82, "f1"),
            (2032, 187.1, "f0"),
        ]:
            text(x, y, s, 24, True)


def main():
    definitions()
    element("rect", width=LAYOUT["width"], height=LAYOUT["height"], fill=P["paper"])
    main_array()
    memory()
    decode_detail()
    multiplier_detail()
    tree_detail()
    dq_detail()
    quant_detail()
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
