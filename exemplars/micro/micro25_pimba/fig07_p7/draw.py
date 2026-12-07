"""Generate the editable Pimba overview, with coordinates in reference pixels."""

from math import cos, sin, pi, hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(
    ink="#000000",
    white="#ffffff",
    system="#e5eaf3",
    hardware="#ebf4e6",
    detail="#f0f0f0",
    gpu="#a0b0cd",
    pim="#c5dfb4",
    gpu_badge="#2a4575",
    pim_badge="#679548",
    bus="#666666",
    active="#b1001c",
    pointer="#ff0000",
    steel="#cccccc",
    darkgray="#757575",
    lightgray="#d1d1d1",
    divider="#aaaaaa",
    blue0="#48828f",
    blue1="#78adb7",
    blue2="#d3e4e7",
    blue3="#e3f1f4",
    green0="#488f48",
    green1="#78b778",
    green2="#a8d6a8",
    green3="#e3f4e3",
    bank_b0="#4c8794",
    bank_b1="#80b5bf",
    bank_b2="#ddeef2",
    bank_b3="#eefcff",
    bank_g0="#4c944c",
    bank_g1="#80bf80",
    bank_g2="#b3e0b3",
    bank_g3="#eeffee",
    product0="#2e7522",
    product1="#86b286",
    sum0="#21471a",
    sum1="#829980",
)
FONTS = {"body": "DejaVu Sans", "heading": "DejaVu Sans"}
LAYOUT = {
    "size": (2110, 468),
    "panels": [
        (20.5, 728.8, "system"),
        (747.8, 1287.3, "hardware"),
        (1320, 2089.5, "detail"),
    ],
    "phase_centers": (108.3, 297.1),
    "bank_columns": (787, 1054.7),
    "bank_width": 189.7,
    "grid": (1354.2, 104.4, 248, 246.8),
}
STROKE = 3.35


def element(parent, tag, **attrs):
    return ET.SubElement(
        parent,
        tag,
        {k.replace("_", "-"): str(PALETTE.get(v, v)) for k, v in attrs.items()},
    )


def group(parent, name):
    return element(parent, "g", id=name)


def rect(g, x, y, w, h, fill="white", stroke="ink", sw=STROKE, rx=0):
    return element(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=rx,
        fill=fill,
        stroke=stroke,
        stroke_width=sw,
    )


def path(g, d, stroke="ink", sw=STROKE, fill="none", **attrs):
    return element(g, "path", d=d, stroke=stroke, stroke_width=sw, fill=fill, **attrs)


def polygon(g, pts, fill="ink", stroke="none", sw=0):
    return element(
        g,
        "polygon",
        points=" ".join(f"{x},{y}" for x, y in pts),
        fill=fill,
        stroke=stroke,
        stroke_width=sw,
    )


def circle(g, x, y, r, fill="ink", stroke="none", sw=0):
    return element(
        g, "circle", cx=x, cy=y, r=r, fill=fill, stroke=stroke, stroke_width=sw
    )


# Optical adjustments for the reference's condensed typesetting.
# Keys distinguish the stage, grid and caption faces. Values give face, size,
# advance width and baseline-centering corrections in reference pixels.
TYPE_ADJUST = {
    ("Prefill", 26, True): ("DejaVu Sans", 1.0, 0.0, 0, 0),
    ("Hello, I am", 26, False): ("DejaVu Sans", 1.0, 0.0, 0, 0),
    ("QKV Gen", 26, False): ("Inter", 1.0, -1.5, 0, 0),
    ("State", 26, False): ("DejaVu Sans", 1.0, -1.5, 0, 0),
    ("Update", 26, False): ("DejaVu Sans", 1.0, -1.5, 0, 0),
    ("FFN", 26, False): ("DejaVu Sans", -1.0, -1.5, 0, -1),
    ("your", 26, False): ("Lato", 2.0, -1.5, 0, 0),
    ("Generation", 26, True): ("DejaVu Sans", 1.0, -3.0, 0, 0),
    ("assistant", 26, False): ("DejaVu Sans", 0.0, -3.0, 0, 0),
    ("Model Specification", 26, False): ("DejaVu Sans", 1.0, -3.0, 1, 0),
    ("Compiler", 26, False): ("DejaVu Sans", 0.0, -1.5, 0, -1),
    ("Runtime Engine", 26, False): ("DejaVu Sans", 1.0, -1.5, 0, 1),
    ("GPU kernel", 24, False): ("DejaVu Sans", 1.0, 0.0, 0, 0),
    ("PIM kernel", 24, False): ("Liberation Sans", 2.0, 0.0, 0, 0),
    ("PIM", 26, True): ("DejaVu Sans", 0.0, 1.5, 0, 0),
    ("Bank 0", 26, False): ("Inter", 1.0, 0.0, 0, 0),
    ("Row Buffer", 26, False): ("Lato", 2.0, -1.5, 0, 0),
    ("Bank 1", 26, False): ("DejaVu Sans", 1.0, -1.5, 0, 0),
    ("SPU", 26, False): ("DejaVu Sans", 0.0, -3.0, 0, 0),
    ("Bank 14", 26, False): ("DejaVu Sans", 1.0, 0.0, 0, 0),
    ("Bank 15", 26, False): ("DejaVu Sans", 1.0, 0.0, 0, 0),
    ("Chunk", 30, True): ("DejaVu Sans", 0.0, -1.5, 0, 0),
    ("1", 30, True): ("DejaVu Sans", -1.0, -1.5, 1, 0),
    ("2", 30, True): ("DejaVu Sans", 0.0, 0.0, 1, 0),
    ("3", 30, True): ("DejaVu Sans", -1.0, 0.0, 2, -1),
    ("dim", 29, False): ("Liberation Sans", 2.0, 0.0, 0, 0),
    ("state", 20, False): ("Inter", 0.0, 0.0, 0, 0),
    ("head", 19, False): ("DejaVu Sans", 1.0, 1.5, 0, 0),
    ("State", 26, True): ("DejaVu Sans", 1.0, -1.5, 1, 0),
    ("chunk", 26, False): ("Lato", 2.0, -1.5, 0, 0),
    ("group", 26, False): ("Inter", 1.0, 0.0, 0, 0),
    ("Current Iteration", 24, False): ("DejaVu Sans", 1.0, 0.0, 0, 0),
    ("k", 25, False): ("Liberation Sans", 1.0, -3.0, 0, 0),
    ("v", 24, False): ("Lato", 2.0, -1.5, -2, 0),
    ("1", 19, False): ("DejaVu Sans", -1.0, 1.5, 1, 1),
    ("2", 19, False): ("DejaVu Sans", 1.0, 0.0, 1, 1),
    ("Dot", 19, True): ("DejaVu Sans", 1.0, -1.5, 0, 0),
    ("Product", 19, True): ("DejaVu Sans", 1.0, -1.5, 0, 0),
    ("q", 25, False): ("DejaVu Sans", 0.0, 0.0, 1, 0),
    ("Computes over iterations", 26, True): ("DejaVu Sans", 1.0, -3.0, 1, 0),
    ("1", 22, True): ("DejaVu Sans", 0.0, 0.0, 0, 1),
    ("Pimba System", 26, True): ("DejaVu Sans", 0.0, -1.5, 0, 0),
    ("2", 22, True): ("Liberation Sans", 2.0, 0.0, 0, 0),
    ("PIM Architecture", 26, True): ("DejaVu Sans", 0.0, -3.0, 1, 0),
    ("3", 22, True): ("Inter", 1.0, 1.5, 0, 0),
    ("PIM banks with state data layout", 26, True): ("Inter", 1.0, -3.0, 0, 0),
}


def label(g, x, y, s, w, size=26, bold=False, color="ink"):
    face, ds, dw, dx, dy = TYPE_ADJUST.get(
        (s, size, bold), (FONTS["heading" if bold else "body"], 0, 0, 0, 0)
    )
    size, w, x, y = size + ds, w + dw, x + dx, y + dy
    node = element(
        g,
        "text",
        x=x,
        y=y,
        text_anchor="middle",
        font_size=size,
        font_family=face,
        font_weight="bold" if bold else "normal",
        fill=color,
        textLength=w,
        lengthAdjust="spacingAndGlyphs",
    )
    node.text = s
    return node


def arrow(g, start, end, head=13, half=5, sw=2.8, color="ink"):
    x, y = start
    u, v = end
    dx, dy = u - x, v - y
    length = hypot(dx, dy)
    dx, dy = dx / length, dy / length
    a, b = u - head * dx, v - head * dy
    path(g, f"M{x} {y} L{a} {b}", color, sw, stroke_linecap="butt")
    polygon(
        g,
        [(u, v), (a - dy * half, b + dx * half), (a + dy * half, b - dx * half)],
        color,
    )


def gear(g, x, y, r, solid):
    if solid:
        for tooth in range(8):
            rect(g, x - 4.1, y - r - 1.5, 8.2, 11, "ink", "none", rx=3.2).set(
                "transform", f"rotate({tooth * 45} {x} {y})"
            )
        circle(g, x, y, 11.4)
        circle(g, x, y, 8.6, "white")
        circle(g, x, y, 6.7)
        element(g, "ellipse", cx=x, cy=y, rx=3.3, ry=5.5, fill="white")
        element(g, "ellipse", cx=x + 0.5, cy=y, rx=1.5, ry=3.8, fill="ink")
    else:
        # Rounded notches alternate with flat external tooth faces.
        def point(angle, radius):
            return f"{x + radius * cos(angle):.2f} {y + radius * sin(angle):.2f}"

        angle = -pi / 16
        d = "M" + point(angle, r)
        for i in range(8):
            start = angle + i * pi / 4
            d += " L" + point(start + pi / 8, r)
            d += (
                " Q"
                + point(start + 3 * pi / 16, r * 0.66)
                + " "
                + point(start + pi / 4, r)
            )
        path(g, d + " Z", sw=2.5, fill="white")
        path(
            g,
            f"M{x - 5} {y - 3} l-3 3 3 3 M{x + 5} {y - 3} l3 3 -3 3 M{x + 2} {y - 4} l-4 8",
            "ink",
            2,
        )


def system(root):
    g = group(root, "pimba-system")
    for i, x in enumerate(LAYOUT["phase_centers"]):
        p = group(g, ["prefill", "generation"][i])
        label(p, x, 56, ["Prefill", "Generation"][i], [79, 150][i], 26, True)
        label(p, x, 92, ["Hello, I am", "your"][i], [130, 53][i])
        arrow(p, (x, 105.6), (x, 369))
        for y, h, lines, fill in [
            (120.3, 56.5, [("QKV Gen", 159, 106)], "gpu"),
            (195.7, 79, [("State", 230, 62), ("Update", 262, 85)], ["gpu", "pim"][i]),
            (293.9, 56.2, [("FFN", 333, 48)], "gpu"),
        ]:
            rect(p, x - 65.7, y, 131.4, h, fill, rx=17)
            for s, b, w in lines:
                label(p, x, b, s, w)
        label(p, x, 390, ["your", "assistant"][i], [53, 105][i])
    path(g, "M142.5 379.5 H202.9 V81.7 H250")
    arrow(g, (246, 81.7), (262.3, 81.7))
    p = group(g, "compiler-and-runtime")
    nodes = [(422, 55), (422, 75), (444, 47), (443, 82), (458, 65), (443, 65)]
    for a, b in [
        (0, 2),
        (0, 3),
        (0, 5),
        (1, 2),
        (1, 3),
        (1, 5),
        (2, 4),
        (3, 4),
        (5, 4),
    ]:
        x, y = nodes[a]
        u, v = nodes[b]
        distance = hypot(u - x, v - y)
        ex = u - (u - x) * 6.5 / distance
        ey = v - (v - y) * 6.5 / distance
        if (a, b) in [(0, 2), (1, 3), (2, 4), (3, 4)]:
            path(p, f"M{x} {y} L{ex} {ey}", sw=1.6)
            ux, uy = (u - x) / distance, (v - y) / distance
            path(
                p,
                f"M{ex - 4 * ux + 2 * uy} {ey - 4 * uy - 2 * ux} L{ex} {ey} L{ex - 4 * ux - 2 * uy} {ey - 4 * uy + 2 * ux}",
                sw=1.6,
            )
        else:
            path(p, f"M{x} {y} L{ex} {ey}", sw=1.6)
    for x, y in nodes:
        circle(p, x, y, 3.8, "system", "ink", 2)
    circle(p, 458, 65, 5.5, "system", "ink", 1.8)
    circle(p, 458, 65, 2.9)
    label(p, 583, 76, "Model Specification", 226)
    arrow(p, (558.3, 91), (558.3, 113), 12.5, 19, 16)
    path(p, "M558.3 161 V180 M496.3 229 V246 M624.4 229 V246")
    for y, s, x, w in [
        (112, "Compiler", 563.5, 105),
        (178.7, "Runtime Engine", 578, 185),
    ]:
        rect(p, 413.2, y, 290.2, 52.1)
        label(p, x, y + 36.5, s, w)
        gear(p, 456.5, y + 26.5, 15.5, y > 150)
    for x, s, c, badge, cx, bw in [
        (413.2, "GPU", "gpu", "gpu_badge", 478.3, 122),
        (558.3, "PIM", "pim", "pim_badge", 641.7, 117),
    ]:
        rect(p, x, 245.9, 145.1, 52.1, c)
        label(p, x + 72.5, 282, s + " kernel", bw, 24)
        arrow(p, (cx, 299), (cx, 319.6), 12.5, 19, 16)
        rect(p, cx - 46.3, 320.8, 92.6, 56.3, badge, "none")
        label(p, cx, 360, s, 57 if s == "GPU" else 54, 26, True, "white")
    for end in [525.5, 595]:
        arrow(p, (559.8, 348.8), (end, 348.8), 19, 16, 16, "bus")
    path(
        g,
        "M686.7 322.5 L692.7 300 M705.1 267 L773.5 42 M689 376.5 L773.5 384",
        "ink",
        3.3,
        stroke_dasharray="13 14",
    )


def bank_column(g, x, idx):
    w = LAYOUT["bank_width"]
    mid = x + w / 2
    p = group(g, f"bank-pair-{idx}")
    for bottom in [False, True]:
        y = 262.4 if bottom else 53.9
        by = 294.1 if bottom else y
        buf = y if bottom else 132.7
        rect(p, x, y, w, 110.5)
        if idx:
            prefix = "bank_g" if bottom else "bank_b"
            for row in range(2):
                for col in range(2):
                    rect(
                        p,
                        x + col * w / 2,
                        by + row * 39.65,
                        w / 2,
                        39.65,
                        prefix + str(row * 2 + col),
                        "none",
                    )
            rect(p, x, y, w, 110.5, "none")
        bank_label = label(
            p, mid, by + 50.1, "Bank " + str(14 * idx + int(bottom)), 96 if idx else 81
        )
        if idx:
            bank_label.set("opacity", "0.72")
        if idx:
            yy = by + 20
            path(
                p,
                f"M{x + 43.5} {yy} H{x + 145} L{x + 43.5} {yy + 39.3} H{x + 124}",
                "active",
            )
            arrow(
                p, (x + 116, yy + 39.3), (x + 145.5, yy + 39.3), 22, 8.5, 3.4, "active"
            )
        rect(p, x, buf, w, 31.7)
        label(p, mid, buf + 26.5, "Row Buffer", 130)
    for flip in [False, True]:
        a = x + w if flip else x
        sign = -1 if flip else 1

        def xx(n):
            return a + sign * n

        for start, joint, end in [(164.5, 178.1, 203.9), (262.4, 248.3, 222.7)]:
            path(p, f"M{xx(43.6)} {start} V{joint} H{xx(12.5)} V{end} H{xx(30)}")
        polygon(
            p,
            [(xx(29.4), 194.5), (xx(50), 202), (xx(50), 222.7), (xx(29.4), 230.1)],
            "steel",
            "ink",
            STROKE,
        )
    path(p, f"M{x + 50} 212.6 H{x + w - 50}")
    rect(p, mid - 33, 194.5, 66, 35.6)
    label(p, mid, 222.8, "SPU", 50)


def architecture(root):
    g = group(root, "pim-architecture")
    rect(g, 773.6, 42.3, 490.3, 342.5, "pim")
    for i, x in enumerate(LAYOUT["bank_columns"]):
        bank_column(g, x, i)
    for i in range(3):
        rect(g, 995.2 + 16.3 * i, 208.5, 8.6, 9.6, "ink", "none")
    for y, x in [(118.5, 1341.3), (320.1, 1338.8)]:
        arrow(g, (x, y), (x - 62, y), 32, 29, 24.5)


def state_grid(root):
    g = group(root, "state-chunk-layout")
    x, y, w, h = LAYOUT["grid"]
    for row, prefix in enumerate(["blue", "green"]):
        for col in range(4):
            rect(
                g,
                x + col * w / 4,
                y + row * h / 2,
                w / 4,
                h / 2,
                prefix + str(col),
                "none",
            )
    for i in (1, 3):
        path(g, f"M{x + i * w / 4} {y} v{h}", "divider", 2.4)
    rect(g, x, y, w, h, "none")
    path(g, f"M{x + w / 2} {y} v{h}", sw=4.2)
    rect(g, x, y + h / 2, w, h / 2, "none", "active")
    for idx in range(4):
        cx = x + w * (0.25 + 0.5 * (idx % 2))
        base = 160 + 123.4 * (idx // 2)
        label(g, cx, base, "Chunk", 97, 30, True)
        label(g, cx, base + 36, str(idx), 20, 30, True)
    path(
        g,
        "M1358 103 Q1358 96 1386 96 H1444 Q1465 96 1478 92 Q1481 83 1484 92 Q1499 96 1521 96 H1577 Q1602 96 1602 104",
        sw=3.2,
    )
    path(
        g,
        "M1604 104 Q1614 101 1614 134 V194 Q1615 225 1621 227 Q1615 228 1614 262 V316 Q1614 351 1605 351",
    )
    label(g, 1439.5, 74, "dim", 49, 29)
    label(g, 1485, 82, "state", 44, 20)
    label(g, 1653, 230, "dim", 50, 29)
    label(g, 1698.5, 238, "head", 42, 19)
    label(g, 1480, 389, "State", 73, 26, True)
    path(g, "M1630 301 Q1626 289 1644 286 C1655 282 1636 276 1615 278", sw=1.6)
    arrow(g, (1624, 278), (1603, 278), 15, 6, 1.6)
    label(g, 1674, 335, "chunk", 72)
    label(g, 1674, 366, "group", 69)


def iterations(root):
    g = group(root, "iteration-computation")
    path(g, "M1766.3 180 V105 H1782 M1918 264.8 H1778.4 V239", sw=2.4)
    arrow(g, (1778, 105), (1793, 105))
    arrow(g, (1778.4, 249), (1778.4, 229))
    rect(g, 1737.8, 180.4, 81.2, 46.3, "steel", sw=2.8)
    label(g, 1778.3, 213, "DRAM", 63, 23)
    label(g, 1849.7, 51, "Current Iteration", 184, 24)
    polygon(g, [(1843.8, 57.3), (1860.5, 57.3), (1852, 74.4)], "pointer")
    for x, y, c1, c2 in [
        (1794.3, 80.3, "green2", "green3"),
        (1856.7, 166.9, "product0", "product1"),
        (1977.8, 166.9, "darkgray", "lightgray"),
        (1918.3, 254.7, "sum0", "sum1"),
    ]:
        rect(g, x, y, 77.3, 77.8, c1)
        rect(g, x + 38.6, y, 38.7, 77.8, c2, "active")
    for x, s, c in [(1917.9, "d", "detail"), (1967.3, "k", "white")]:
        rect(g, x, 80.3, 20.4, 77.7, c, sw=2.8)
        label(g, x + 10.2, 129, s, 15, 25)
    for i, c in enumerate(["darkgray", "lightgray"]):
        y = 79.1 + 39.8 * i
        rect(g, 2046, y, 20.2, 39.3, c, "active" if i else "ink", 2.8)
        label(g, 2052.7, y + 25.3, "v", 13, 24)
        label(g, 2061, y + 32.9, str(i + 1), 11, 19)
    for x, y, s in [(1894.4, 119.4, "×"), (2015.7, 118.9, "×"), (1957.2, 205.8, "+")]:
        circle(g, x, y, 14.9)
        path(
            g,
            f"M{x - 7} {y} h14 M{x} {y - 7} v14",
            "white",
            4.7,
            transform=f"rotate({45 if s == '×' else 0} {x} {y})",
            stroke_linecap="square",
        )
        arrow(g, (x, y + 14), (x, y + 47))
    arrow(g, (1917, 295.7), (1890, 295.7))
    rect(g, 1805.6, 275.8, 84.3, 43.6, "ink", "none", rx=9)
    label(g, 1848, 293, "Dot", 37, 19, True, "white")
    label(g, 1848, 316, "Product", 79, 19, True, "white")
    arrow(g, (1849, 340), (1849, 320))
    rect(g, 1808.9, 340.5, 78, 20.3, sw=2.9)
    label(g, 1849, 357, "q", 15, 25)
    label(g, 1900.5, 389, "Computes over iterations", 338, 26, True)


def main():
    w, h = LAYOUT["size"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
        attrib={"stroke-linejoin": "round", "stroke-linecap": "round"},
    )
    rect(root, 0, 0, w, h, "white", "none")
    for a, b, c in LAYOUT["panels"]:
        rect(root, a, 20, b - a, 387.2, c, "none")
    system(root)
    architecture(root)
    state_grid(root)
    iterations(root)
    g = group(root, "panel-captions")
    for x, cx, s, width, i in [
        (280.5, 395.5, "Pimba System", 189, 1),
        (905.5, 1040, "PIM Architecture", 227, 2),
        (1484, 1726, "PIM banks with state data layout", 442, 3),
    ]:
        circle(g, x, 430.5, 11.9)
        element(
            g,
            "text",
            x=x,
            y=438.8,
            text_anchor="middle",
            font_family="Liberation Serif",
            font_size=24,
            font_weight="bold",
            fill="white",
        ).text = str(i)
        label(g, cx, 441.9, s, width, 26, True)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
