"""Draw the SPIMOE architecture as grouped, editable SVG primitives."""

import math
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "sram": "#fff9eb",
    "gold": "#be9000",
    "noc": "#f3f8fb",
    "navy": "#2e5496",
    "hbm": "#f4f8f0",
    "olive": "#638357",
    "compute": "#fbe1c9",
    "alu": "#f4b083",
    "scheduler": "#d6d6d6",
    "register": "#e0e6ff",
    "unit": "#deebf7",
    "cell": "#ffffcd",
    "adder": "#f9a77b",
    "plane1": "#71a2bd",
    "plane2": "#a8d4ba",
    "plane3": "#d8d9d8",
    "ring_text": "#2a5a8b",
    "wire": "#7e7f7e",
    "router": "#a1a1a1",
    "route": "#3673b1",
    "bus": "#5b9bd4",
    "stack": "#44536a",
    "die": "#ececec",
    "front": "#e9e9e9",
    "side": "#bababa",
    "channel0": "#ebffff",
    "channel1": "#dddfff",
    "face0": "#e6ffff",
    "face1": "#d4d9ff",
    "edge": "#abadcd",
    "buffer": "#a1d2b5",
    "group": "#dceee4",
    "ba": "#b8dec9",
    "mac": "#b7cddf",
    "array": "#d1e7b8",
    "detail": "#f2f3f2",
    "result": "#f8caac",
}
FONTS = {
    "serif": "Liberation Serif",
    "sizes": {13: 12.8, 15: 15.3, 18: 18.0, 20: 20.45, 26: 25.65},
}
LAYOUT = {
    "canvas": (941, 560),
    "panels": [
        (22.4, 21.93, 309.54, 516.18, 20, "sram", "gold"),
        (376.6, 21.93, 186.74, 516.34, 10, "noc", "navy"),
        (609.24, 21.93, 309.4, 516.34, 16, "hbm", "olive"),
    ],
    "mesh_x": [396.5, 445, 493.45, 541.95],
    "mesh_y": [119.66 + 48.345 * i for i in range(8)],
    "banks": [(232.66, 237.7, 0), (270.9, 276.8, 1), (325.35, 330.95, 7)],
}


def node(g, tag, **attrs):
    return ET.SubElement(
        g, tag, {k.replace("_", "-"): str(PALETTE.get(v, v)) for k, v in attrs.items()}
    )


def group(g, name):
    return node(g, "g", id=name)


def box(g, x, y, w, h, fill, r=0, stroke="ink", sw=2.9, **attrs):
    return node(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        fill=fill,
        stroke=stroke,
        stroke_width=sw,
        **attrs,
    )


def line(g, x, y, u, v, color="ink", sw=2.9, **attrs):
    node(g, "line", x1=x, y1=y, x2=u, y2=v, stroke=color, stroke_width=sw, **attrs)


def circle(g, x, y, r, fill, sw=2.9):
    node(g, "circle", cx=x, cy=y, r=r, fill=fill, stroke="ink", stroke_width=sw)


def poly(g, pts, fill, stroke="none", sw=0):
    node(
        g,
        "polygon",
        points=" ".join(f"{x:.3f},{y:.3f}" for x, y in pts),
        fill=fill,
        stroke=stroke,
        stroke_width=sw,
        stroke_linejoin="bevel",
    )


def label(g, x, y, s, size=20, bold=False, color="ink"):
    node(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS["serif"],
        font_size=FONTS["sizes"].get(size, size),
        font_weight="bold" if bold else "normal",
        text_anchor="middle",
        fill=color,
    ).text = s


def arrow(g, x, y, u, v, sw=2.9, color="ink", head=8, half=4.4, notch=0):
    angle = math.atan2(v - y, u - x)
    dx, dy = math.cos(angle), math.sin(angle)
    bx, by = u - head * dx, v - head * dy
    line(g, x, y, bx + (notch + 0.2) * dx, by + (notch + 0.2) * dy, color, sw)
    poly(
        g,
        [
            (u, v),
            (bx - half * dy, by + half * dx),
            (bx + notch * dx, by + notch * dy),
            (bx + half * dy, by - half * dx),
        ],
        color,
    )


def grid(g, x, y, w, h, cols, rows, fill, row_offsets=None):
    box(g, x, y, w, h, fill)
    for i in range(1, cols):
        line(g, x + w * i / cols, y, x + w * i / cols, y + h)
    offsets = (
        row_offsets
        if row_offsets is not None
        else [h * i / rows for i in range(1, rows)]
    )
    for offset in offsets:
        line(g, x, y + offset, x + w, y + offset)


def planes(g, x, y, w, h, offsets, cols):
    for (dx, dy), fill in zip(offsets, ["plane1", "plane2", "plane3"]):
        grid(g, x + dx, y + dy, w, h, cols, 1, fill)


def multiply_lanes(g, xs, top, bus_y, op_y, end_y):
    for x in xs:
        arrow(g, x, top, x, op_y - 5, 2, head=5, half=3.7)
        line(g, x - 4, top + 7, x + 4, top + 3, sw=2)
        arrow(g, x - 12, bus_y, x - 3, op_y - 4, 1.9, head=5, half=3.3)
        circle(g, x, op_y, 4.8, "paper", 1.5)
        for sign in (-1, 1):
            line(g, x - 3.2, op_y + sign * 3.2, x + 3.2, op_y - sign * 3.2, sw=1.4)
        arrow(g, x, op_y + 5, x, end_y, 1.8, head=5.5, half=3.8)
    label(g, (xs[1] + xs[2]) / 2 + 3, op_y + (5 if len(xs) == 4 else 4), "...", 16)


def sram(g):
    scheduler = group(g, "instruction-scheduler")
    box(scheduler, 39.06, 76.14, 272.52, 44.66, "scheduler", 6.8)
    label(scheduler, 175.4, 106, "Instruction Scheduler")
    simd = group(g, "simd")
    box(simd, 39.06, 135.21, 272.52, 99.13, "compute", 14.5)
    label(simd, 175.4, 162, "SIMD")
    for x, name in [(45.18, "Vector Unit"), (180.76, "Scalar Unit")]:
        box(simd, x, 175.27, 119.35, 39.94, "alu", 6)
        label(simd, x + 59.75, 203, name)
    units = group(g, "attention-units")
    box(units, 33.85, 256.38, 91.21, 73.29, "register", 11)
    label(units, 79.45, 275, "Buffer", 18)
    planes(units, 57.64, 282.85, 28, 28, [(0, 0), (6.3, 6.3), (15.24, 14.08)], 1)
    for x, w, name in [(148.2, 73.4, "Trans."), (239.15, 76.35, "Reduce")]:
        box(units, x, 256.8, w, 73, "unit", 11.5)
        label(units, x + w / 2, 289, name)
        label(units, x + w / 2, 313, "Unit")
    for x, name in [(78.85, "V"), (188.8, "K")]:
        arrow(units, x, 330, x, 354)
        label(units, x + (16.5 if name == "V" else 15), 347.5, name, 18)
    pim = group(g, "sram-pim-unit")
    box(pim, 33.85, 353.86, 199.09, 164.03, "compute", 23.5)
    label(pim, 133.4, 378, "PIM Unit")
    grid(
        pim,
        79.15,
        386.31,
        112.33,
        58.28,
        7,
        4,
        "cell",
        row_offsets=[14.69, 28.79, 43.47],
    )
    arrow(pim, 55.85, 457.5, 193.3, 457.5)
    label(pim, 65, 451, "16", 10)
    multiply_lanes(pim, [79.8, 111.5, 143.8, 176], 444.5, 457.5, 472.5, 489)
    box(pim, 65.06, 489.59, 135.58, 18.34, "adder")
    label(pim, 133, 504, "Adder Tree", 15)
    reg = group(g, "register-file")
    box(reg, 245.55, 353.85, 76.6, 164.2, "register", 11.5)
    label(reg, 283.85, 377, "Register", 18)
    label(reg, 283.85, 398, "File", 18)
    edges = [407.86, 429.89, 453.34, 477.6, 502.14]
    for y, bottom, word, base in zip(
        edges, edges[1:], ["Seg 0", "Seg 1", "⋮", "Seg k"], [426, 448, 470, 496]
    ):
        box(reg, 255.88, y, 55.7, bottom - y, "unit")
        label(reg, 283.9, base, word, 15)


def network(g):
    xs, ys = LAYOUT["mesh_x"], LAYOUT["mesh_y"]
    label(g, 455, 100, "Ring AllGather", 20.3, True, "ring_text")
    for x in xs:
        line(g, x, ys[0], x, ys[-1], "wire")
    for y in ys:
        line(g, xs[0], y, xs[-1], y, "wire")
    routes = [
        (0, 0, 1, 0),
        (1, 0, 2, 0),
        (2, 0, 3, 0),
        (2, 1, 1, 1),
        (3, 3, 2, 3),
        (1, 3, 0, 3),
    ]
    for i, start, end in [(0, 3, 0), (1, 1, 3), (2, 3, 1), (3, 0, 3)]:
        step = 1 if end > start else -1
        routes.extend((i, j, i, j + step) for j in range(start, end, step))
    for a, b, c, d in routes:
        dx, dy = c - a, d - b
        arrow(
            g, xs[a], ys[b], xs[c] - 8 * dx, ys[d] - 8 * dy, 2.9, "route", 14, 7.4, 4.8
        )
    for x in xs:
        for y in ys:
            circle(g, x, y, 7.25, "router")


def hbm_stack(g):
    label(g, 660, 76, "Weight", 18)
    planes(g, 632.3, 83.76, 54.14, 54.2, [(0, 0), (4.3, 6.9), (10.16, 14.83)], 4)
    arrow(g, 700, 122, 733.5, 106.4)
    label(g, 720.7, 101, "TP", 18, True)
    x = 736.1

    def lid(x, y, w, c, border):
        poly(
            g,
            [(x, y), (x + 20, y - 19.8), (x + w + 20, y - 19.8), (x + w, y)],
            c,
            border,
            2.9,
        )

    lid(x, 160, 145, "stack", "ink")
    for y in [138.7, 120.1]:
        lid(x, y, 145, "die", "stack")
        box(g, x, y, 145, 9.2, "front", stroke="stack")
        poly(
            g,
            [
                (x + 145, y),
                (x + 165, y - 19.8),
                (x + 165, y - 10.6),
                (x + 145, y + 9.2),
            ],
            "side",
            "stack",
            2.9,
        )
    x, y = 737, 101.86
    front_edges = [737, 773.42, 809.52, 845.78, 883.39]
    for i, (u, v) in enumerate(zip(front_edges, front_edges[1:])):
        lid(u, y, v - u, "channel" + str(i // 2), "stack")
        box(g, u, y, v - u, 9.1, "face" + str(i // 2), stroke="stack")
    poly(
        g,
        [(x + 146, y), (x + 166, y - 19.8), (x + 166, y - 10.7), (x + 146, y + 9.1)],
        "edge",
        "stack",
        2.9,
    )
    for x, y, s in [
        (795.5, 77, "Ch0"),
        (865.4, 77, "Ch1"),
        (765.4, 97, "Pch0"),
        (803, 97, "Pch1"),
    ]:
        label(g, x, y, s, 15)


def bank_groups(g):
    box(g, 653, 183.85, 215.25, 30.45, "buffer", 4.3)
    label(g, 760.6, 206, "Global Buffer", 18)
    for x in (741, 816.6):
        arrow(g, x, 214.3, x, 232.1)
    line(g, 868.4, 199.15, 909.85, 199.15)
    line(g, 909.85, 197.65, 909.85, 342.1)
    for y in (286.4, 340.75):
        arrow(g, 910, y, 886.65, y)
    for y, cell_y, num in LAYOUT["banks"]:
        row = group(g, f"bank-group-{num}")
        box(row, 626.97, y, 260, 30.4, "group", 4.5)
        label(row, 680.6, cell_y + 16.35, f"Bank Group{num}", 18)
        for x in (733.18, 816.72):
            box(row, x, cell_y, 28.7, 19.72, "ba")
            box(row, x + 28.7, cell_y, 33.3, 19.72, "mac")
            label(row, x + 14.3, cell_y + 14.4, "BA", 13)
            label(row, x + 45.5, cell_y + 14.4, "MAC", 13)
        label(row, 805, y + 18, "...", 20)
    for x in (754.3, 804.7, 829.4):
        for y in (306.75, 312.5, 318.2):
            circle(g, x, y, 1.2, "ink", 0)


def bank_detail(g):
    grid(
        g,
        639.66,
        383.52,
        127.49,
        66.89,
        7,
        4,
        "array",
        row_offsets=[16.88, 33.13, 49.93],
    )
    for x, y, w, h, fill, s, base in [
        (639.52, 459.14, 127.63, 18.14, "buffer", "Row Buffer", 474),
        (639.6, 485.45, 127.6, 18.05, "unit", "DeMux", 500),
        (639.97, 511, 70.43, 18.05, "unit", "Decoder", 526),
        (720.48, 511, 46.52, 18.07, "buffer", "PU", 526),
    ]:
        box(g, x, y, w, h, fill)
        label(g, x + w / 2, base, s, 15)
    arrow(g, 602, 519.8, 566.55, 519.35)
    arrow(g, 602, 519.8, 639.8, 520)
    label(g, 597.4, 505, "Read/Write", 18)
    detail = group(g, "processing-unit-detail")
    for x, y, u, v in [(767.3, 510.7, 799.5, 385), (767.3, 527.3, 799.4, 518.6)]:
        line(detail, x, y, u, v, sw=2, stroke_dasharray="5.7 2")
    box(
        detail,
        796.53,
        380.64,
        111.71,
        148.43,
        "detail",
        12,
        sw=2,
        stroke_dasharray="5.7 2",
    )
    for y, txt in [(391.33, "MUX"), (456.87, "Adder Tree")]:
        box(detail, 809.5, y, 87.65, 18.96, "unit", sw=2)
        label(detail, 853.4, y + 14.7, txt, 15)
    arrow(detail, 799.8, 422.8, 906.5, 422.8, 2, head=7.6, half=3.9)
    multiply_lanes(detail, [821.45, 852.9, 885.2], 410.8, 422.8, 438.9, 456.4)
    line(detail, 853, 476.6, 853, 480.6, sw=2)
    circle(detail, 853, 485, 4.15, "paper", 1.5)
    line(detail, 848.8, 485, 857.2, 485, sw=1.2)
    line(detail, 853, 480.8, 853, 489.2, sw=1.2)
    arrow(detail, 853, 489.2, 853, 497.3, 1.9, head=5.2, half=3.8)
    box(detail, 818.15, 497.5, 70.1, 18.95, "result", sw=2)
    label(detail, 853.2, 512.75, "Results", 15)
    line(detail, 888.3, 506.5, 898.4, 506.5, sw=2)
    line(detail, 898.4, 507.5, 898.4, 484.1, sw=2)
    arrow(detail, 899.4, 485, 857.6, 485, 2, head=7.3, half=3.8)


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    node(svg, "title").text = "Overall architecture of SPIMOE"
    node(
        svg, "desc"
    ).text = "SRAM-PIM attention cores and HBM-PIM bank groups communicate through a network on chip."
    box(svg, 0, 0, w, h, "paper", stroke="none")
    panels = group(svg, "architecture-panels")
    for (x, y, w, h, r, fill, stroke), title in zip(
        LAYOUT["panels"], ["SRAM-PIM", "NoC", "HBM-PIM"]
    ):
        box(panels, x, y, w, h, fill, r, stroke)
        label(panels, x + w / 2, 58, title, 26, True)
    sram(group(svg, "sram-pim"))
    network(group(svg, "network-on-chip"))
    hbm = group(svg, "hbm-pim")
    hbm_stack(group(hbm, "weight-placement"))
    for y in (174.1, 367.58):
        line(hbm, 629.75, y, 897.3, y, "wire", 2.9, stroke_dasharray="11.6 8.8")
    bank_groups(group(hbm, "hbm-bank-groups"))
    bank_detail(group(hbm, "hbm-bank-detail"))
    links = group(svg, "interconnects")
    for x in (332, 565.1):
        poly(
            links,
            [
                (x, 266.8),
                (x + 11, 255),
                (x + 11, 260.8),
                (x + 29.6, 260.8),
                (x + 29.6, 255),
                (x + 40.8, 266.8),
                (x + 29.6, 278.6),
                (x + 29.6, 272.8),
                (x + 11, 272.8),
                (x + 11, 278.6),
            ],
            "bus",
            "route",
            2.9,
        )
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    draw()
