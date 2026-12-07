"""Generate the editable PyTorchSim overview. Coordinates are in reference pixels."""

from math import atan2, degrees
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "shadow": "#858b93",
    "highlight": "#e1e4e5",
    "neck": "#899297",
    "wing_tip": "#131a23",
    "wing_light": "#454b55",
    "wing_dark": "#19202b",
    "tail": "#9ea6aa",
    "rib": "#a4acb0",
    "paper": "#ffffff",
    "ink": "#000000",
    "software": "#d1d1d1",
    "hardware": "#dceaf7",
    "runtime": "#f1f2f1",
    "graph": "#a6c9eb",
    "tile": "#f1aa84",
    "mlir": "#1b466c",
    "top": "#3775e0",
    "base": "#5ea8db",
}
FONTS = {"body": "Lato", "heading": "Lato"}
LAYOUT = {
    "canvas": (2094, 410),
    "software": (310.8, 65.04, 1208.66, 385.48),
    "hardware": (1327.74, 65.48, 2072.04, 385.44),
    "cache": (1239.02, 65.04, 1298.28, 384.98),
    "queues": (
        (45.2, 0.27, 58.65, 225.5),
        (89.7, -0.25, 107.5, 227.3),
        (172.7, -0.4, 188.6, 227.3),
    ),
    "memory_rows": (110.06, 189.56, 300.1),
}
OUT = Path(__file__).with_name("replica.svg")


def node(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def group(parent, name):
    return node(parent, "g", id=name)


def color(name):
    return PALETTE.get(name, name)


def box(g, x, y, right, bottom, fill="paper", stroke=1.9, radius=0):
    return node(
        g,
        "rect",
        x=x,
        y=y,
        width=round(right - x, 3),
        height=round(bottom - y, 3),
        rx=radius,
        fill=color(fill),
        stroke=color("ink"),
        stroke_width=stroke,
    )


def path(g, data, fill, **attrs):
    return node(g, "path", d=data, fill=color(fill), **attrs)


def line(g, points, width=2.85, dash=None):
    attrs = {"stroke_dasharray": dash} if dash else {}
    return node(
        g,
        "polyline",
        points=" ".join(f"{x},{y}" for x, y in points),
        fill="none",
        stroke=color("ink"),
        stroke_width=width,
        **attrs,
    )


def arrow(g, points, both=False, dash=None):
    """Route a polyline, shortening the shaft to the base of each filled tip."""
    shaft = list(points)
    for i, j in [(-1, -2), (0, 1)] if both else [(-1, -2)]:
        x, y = points[i]
        dx, dy = x - points[j][0], y - points[j][1]
        length = (dx * dx + dy * dy) ** 0.5
        shaft[i] = (x - 7 * dx / length, y - 7 * dy / length)
        path(
            g,
            "M0 0 L-8.8 -4.5 V4.5 Z",
            "ink",
            transform=f"translate({x} {y}) rotate({degrees(atan2(dy, dx))})",
        )
    line(g, shaft, dash=dash)


def label(g, value, x, baseline, width, size=23.1, bold=False, rotate=0, tracking=0):
    """Center an editable line on its baseline with a specified advance width."""
    t = node(
        g,
        "text",
        transform=f"translate({x} {baseline}) rotate({rotate})",
        text_anchor="middle",
        letter_spacing=tracking,
        font_family=FONTS["heading" if bold else "body"],
        font_size=size,
        font_weight=700 if bold else 400,
        textLength=width,
        lengthAdjust="spacingAndGlyphs",
    )
    t.text = value


def dots(g, x, y, count=3, spacing=7.6, vertical=True, radius=1.95):
    for i in range(count):
        node(
            g,
            "circle",
            cx=x + (0 if vertical else i * spacing),
            cy=y + (i * spacing if vertical else 0),
            r=radius,
        )


def request_stage(svg):
    g = group(svg, "request-generator-and-scheduler")
    label(g, "Request profile", 122.6, 38.1, 163, 23.65, bold=True)
    box(g, 21.84, 61.72, 224.34, 107.56, stroke=2.85)
    label(g, "Load generator", 122.42, 93.12, 159.35, 23.65)
    arrow(g, [(123.2, 43.7), (123.2, 61.7)])
    arrow(g, [(123.4, 108), (123.4, 125.1)])
    box(g, 22.16, 127.02, 224.98, 387.78, stroke=2.85)
    label(g, "Request queues", 123.12, 152.92, 166.95)
    for x, offset, dot_x, dot_y in LAYOUT["queues"]:
        box(g, x, 168.6, x + 30.5, 296.1)
        for y in [181.7, 195.1, 268.5, 282.2]:
            line(g, [(x, y + offset), (x + 30.5, y + offset)], 1.9)
        dots(g, dot_x, dot_y, spacing=6.4, radius=1.8)
        arrow(g, [(x + 15.9, 296), (x + 15.9, 318.5)])
    dots(g, 138.8, 222.1, spacing=6.1, vertical=False)
    box(g, 42.9, 318.68, 204.22, 377.72)
    label(g, "Request", 123.25, 341.92, 85)
    label(g, "scheduler", 122.9, 372.1, 101, 23.65, tracking=0.19)
    arrow(g, [(204.3, 347.1), (333.4, 347.1)])
    label(g, "Model/operation", 262.1, 231.28, 181, 23.65, rotate=-90)
    label(g, "launch", 289.43, 230.9, 69, 23.65, rotate=-90)


def compiler_marks(g):
    m = group(g, "mlir-mark")
    path(m, "M565.5 118.6 l30.1 14.9 v30.1 l-30.1 15 -30.1 -15 v-30.1 Z", "mlir")
    path(m, "M551 134 l14.5 -7.2 14.5 7.2 -7.3 3.7 -7.2 -3.5 -7 3.5 Z", "top")
    path(
        m,
        "M544 138 l21.5 10.7 21.5 -10.7 v21.3 l-7.6 -3.8 v-7 l-13.9 6.8 -13.9 -6.8 v7 l-7.6 3.8 Z",
        "paper",
    )
    path(m, "M551 162.5 l7.5 -3.7 7 3.5 7.2 -3.5 7.3 3.7 -14.5 7.3 Z", "base")
    d = group(g, "llvm-dragon")
    d.set("transform", "translate(651 124)")
    # Curved membrane panels, spars, neck and coiled tail of the dragon emblem.
    for wing in [
        "M37 31 Q27 32 22 20 Q19 16 19 11 Q11 4 4 8 Q3 17 9 33 Q10 27 13 23 Q20 29 27 32 Q31 27 37 35Z",
        "M44 32 Q56 23 58 9 Q58 3 66 1 Q76 0 73 13 L71 21 L69 15 Q66 27 60 31 Q58 25 53 29 L46 35Z",
    ]:
        path(d, wing, "url(#wing)")
    for rib in [
        "M9 32 Q11 16 20 11 Q15 5 10 2",
        "M59 29 Q61 19 59 9 Q66 12 70 21",
        "M27 31 Q26 24 25 23",
    ]:
        path(d, rib, "none", stroke=color("rib"), stroke_width=".9")
    path(
        d,
        "M31 21 Q29 15 34 11 C40 5 51 11 52 21 Q53 31 44 39 Q37 46 25 43 C9 39 14 51 27 44 Q35 39 39 34 C45 26 48 18 42 14 Q36 10 34 16 L38 21 L35 24 L33 20Z",
        "url(#silver)",
    )
    path(
        d,
        "M40 38 Q34 32 31 34 Q26 38 32 38 M40 39 Q49 39 48 43 M25 44 Q40 50 44 47",
        "none",
        stroke=color("tail"),
        stroke_width="1.2",
    )


def software_stage(svg):
    g = group(svg, "pytorch-runtime-and-simulators")
    box(g, *LAYOUT["software"], "software", 2.85)
    box(g, 333.28, 87.68, 398.84, 377.72, "runtime")
    label(g, "PyTorch runtime", 374.6, 232.7, 172.4, 23.65, rotate=-90)
    for value, y, w in [
        ("Loop", 121, 51.65),
        ("level IR", 149.1, 74.4),
        ("Aten IR", 221, 77.35),
    ]:
        label(g, value, 452.4, y, w, 23.65)
    for y in (156.77, 233.13):
        arrow(g, [(399, y), (508, y)])
    c = group(g, "custom-compiler-backend")
    box(c, 508.32, 88.1, 766.74, 250.08)
    label(c, "Custom compiler backend", 636.52, 112.02, 250.7, 21.15, bold=True)
    compiler_marks(c)
    label(c, "MLIR", 564.6, 205.88, 52.35, 22.55)
    label(c, "LLVM/Clang", 690.65, 206.1, 125.75, 23.65)
    line(c, [(508.5, 211.6), (766.5, 211.6)], 1.9, "1.9 1.9")
    label(c, "External ops.", 636.45, 239.92, 134.1, tracking=0.19)
    for value, x, w in [
        ("Mapping choice", 539.35, 169.05),
        ("NPU config.", 732.6, 124.4),
    ]:
        label(g, value, x, 41.92 if value == "Mapping choice" else 43.1, w, bold=True)
        pin = 539 if value == "Mapping choice" else 734
        arrow(g, [(pin, 51.4), (pin, 87)])
    for txt, y1, y2 in [("Timing", 150.6, 225.1), ("Functional", 241.58, 316.06)]:
        box(g, 851.8, y1, 990, y2)
        label(g, txt, 920.5, y1 + 30.5, 70.1 if txt == "Timing" else 109)
        label(g, "simulator", 921, y1 + 58.25, 99.4)
    arrow(g, [(767, 175.5), (852.7, 175.5)])
    arrow(g, [(829.9, 175.5), (829.9, 266.6), (852, 266.6)])
    label(g, "Machine", 789.65, 226.68, 81, 20.2, rotate=-90)
    label(g, "code", 817.25, 226.78, 45.35, 20.2, rotate=-90)
    arrow(g, [(399, 304.57), (852.2, 304.57)])
    label(g, "Input tensors", 514.85, 290.92, 138.4)
    arrow(g, [(990.3, 278.9), (1013, 278.9), (1013, 329.43), (399.8, 329.43)])
    label(g, "Output tensors", 514.13, 352.02, 159.75, 23.65)
    box(g, 1112.16, 98.84, 1178.84, 207.22, "graph", 1.9, 11)
    label(g, "TOG", 1145.75, 162.2, 44.7, tracking=0.38)
    for x, y in [(767, 134.9), (990.5, 176)]:
        arrow(g, [(x, y), (1110.8, y)])
    label(g, "Compute", 1047.47, 204.1, 96.3, 23.65, tracking=0.19)
    label(g, "latency", 1048.93, 230.82, 76.4)
    arrow(g, [(1179, 135), (1237.8, 135)])
    arrow(g, [(990.5, 258.2), (1238.7, 258.2)], dash="3 2.8")
    for value, x, y, w, tracking in [
        ("(Optional)", 1116.92, 285.82, 107.85, -0.57),
        ("Data-dependent", 1114.09, 312.92, 170.05, 0.19),
        ("attributes", 1116.2, 340.82, 102.35, 0),
    ]:
        label(g, value, x, y, w, tracking=tracking)
    arrow(g, [(399, 369.76), (1237.8, 369.76)])
    label(g, "TOG lookup", 816.9, 362, 121, tracking=0.19)
    cache = group(svg, "tog-cache")
    box(cache, *LAYOUT["cache"], stroke=2.85)
    label(cache, "TOG cache", 1275.95, 226.26, 111.7, 22.55, rotate=-90)
    for y, dash in [(135.1, None), (258.1, "3 2.8")]:
        arrow(cache, [(1298.5, y), (1328.2, y)], dash=dash)


def tile_strip(g, x, y, layers=1):
    for i in reversed(range(layers)):
        left, top = x + 4 * i, y - 5.2 * i
        box(g, left, top, left + 88.3, top + 27.5, "graph", 2, 4.3)
    for dx in (5.3, 41.2, 64.1):
        box(g, x + dx, y + 4.7, x + dx + 18.1, y + 22.9, "tile")
    dots(g, x + 27, y + 14.9, spacing=2.5, vertical=False, radius=0.75)


def dispatch(g, y):
    path(
        g,
        f"M1610.7 {y - 18.2} h21.4 v-16 l22.4 34.2 -22.4 34.2 v-16 h-21.4 Z",
        "paper",
        stroke=color("ink"),
        stroke_width=1.9,
    )
    box(g, 1621.8, y - 9.1, 1638.4, y + 9.1, "tile")


def hardware_stage(svg):
    g = group(svg, "togsim")
    box(g, *LAYOUT["hardware"], "hardware", 2.85)
    label(g, "TOGSim", 1381.8, 93.1, 84.35, 22.55, bold=True)
    p = group(g, "parser")
    box(p, 1342.14, 107.52, 1452.6, 366.62)
    label(p, "TOG", 1397.22, 141.2, 45.65)
    label(p, "parser", 1397.65, 171.82, 66.4)
    box(p, 1352.54, 187.84, 1443.34, 227.92, "graph", 1.9, 7)
    label(p, "TOG", 1398.2, 217.1, 45.7)
    arrow(p, [(1396.6, 228.5), (1396.6, 321.9)])
    label(p, "Create", 1418.42, 275.58, 61.3, 20.6, rotate=-90, tracking=0.19)
    label(p, "tiles", 1443.23, 272.6, 38.65, 21.15, rotate=-90)
    tile_strip(p, 1352.9, 322)
    s = group(g, "tile-scheduler")
    box(s, 1476.26, 107.52, 1604.7, 366.62)
    arrow(s, [(1453.4, 237.1), (1476.3, 237.1)])
    label(s, "Tile", 1539.9, 141.1, 37.65)
    label(s, "scheduler", 1539.9, 172.02, 101, 23.65, tracking=0.19)
    tile_strip(s, 1492.4, 214.7, 4)
    tile_strip(s, 1489.91, 320.0, 4)
    dots(s, 1539.5, 267.2)
    cores = group(g, "npu-cores")
    for y in [147.8, 331.4]:
        dispatch(cores, y if y < 200 else y + 1.4)
        box(cores, 1659.1, y - 38.2, 1730.2, y + 38.2)
        label(cores, "NPU", 1694.8, y - 6.7, 45.65, 22.55)
        label(cores, "core", 1694.6, y + 20.9, 45.85)
        arrow(cores, [(1730.4, y), (1768.8, y)], both=True)
    dots(cores, 1691.3, 229.9)
    bus = group(g, "interconnect-and-memory")
    box(bus, 1768.5, 109.7, 1812.54, 369.54)
    label(bus, "Interconnect", 1797.45, 239.4, 134.65, rotate=-90)
    for y in LAYOUT["memory_rows"]:
        for left, right in [(1846.44, 1935.4), (1970.84, 2058.08)]:
            box(bus, left, y, right, y + 69.6)
        label(bus, "Mem.", 1890.4, y + 28.1, 60.95, 23.65, tracking=0.19)
        label(bus, "ctrl.", 1890.3, y + 55.8, 39.7, 23.65, tracking=0.19)
        label(bus, "DRAM", 2013.55, y + 41.9, 66.7, 23.1, tracking=0.19)
        for left, right in [(1812.9, 1846.5), (1935.7, 1970.7)]:
            arrow(bus, [(left, y + 34.9), (right, y + 34.9)], both=True)
    for x in [1890.5, 2012.7]:
        dots(bus, x, 272.1)


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    node(svg, "title").text = "Overview of PyTorchSim framework"
    defs = node(svg, "defs")
    for name, colors in [
        ("wing", [color("wing_dark"), color("wing_light"), color("wing_tip")]),
        ("silver", [color("neck"), color("highlight"), color("shadow")]),
    ]:
        grad = node(defs, "linearGradient", id=name, x2="100%", y2="60%")
        for i, c in enumerate(colors):
            node(grad, "stop", offset=f"{50 * i}%", stop_color=c)
    node(svg, "rect", width=w, height=h, fill=color("paper"))
    software_stage(svg)
    request_stage(svg)
    hardware_stage(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(OUT, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
