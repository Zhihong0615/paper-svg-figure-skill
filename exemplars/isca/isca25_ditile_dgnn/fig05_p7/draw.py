"""Parametric redrawing of the four levels of the DiTile-DGNN accelerator."""

from contextlib import contextmanager
from pathlib import Path
import math
import itertools
import xml.etree.ElementTree as ET

PALETTE = dict(
    black="#000000",
    white="#ffffff",
    overview="#f7f7f7",
    array="#f9f9f9",
    cream="#faf2e7",
    tile="#93b8a8",
    signal="#e66151",
    pe="#efd6b0",
    unit="#f9eed2",
    generator="#ededed",
    navy="#1f466c",
    bankgroup="#d8d9d8",
    factors="#e4e8ec",
    instruction="#7a90a6",
    ppu="#e9c285",
    enclosure="#ececec",
    gray="#7e7f7e",
    host="#8daebe",
    workload="#ebebe1",
    vertex="#d5dce4",
    memory="#528fab",
    adjust="#e7e6e6",
    bank="#a5a6a5",
    stage="#f7efee",
    crossbar="#d0cece",
    reservoir="#c5879d",
    scheduler="#eed8b5",
    relink="#6f2f9f",
    edge="#172c51",
    control="#f8d37e",
)
FONTS = dict(sans="Lato", serif="Liberation Serif", math="DejaVu Serif")
LAYOUT = dict(
    size=(2154, 683),
    overview=(81.91, 77.96, 918.91, 633.1),
    array=(951.92, 25.44, 1520.42, 630.1),
    tile=(1570.66, 24.68, 2131.66, 293.26),
    pe=(1573.66, 330.77, 2128.66, 627.85),
    tile_x=(987.90, 1122.92, 1257.92, 1392.92),
    tile_y=(83.96, 223.50, 363.04, 502.57),
    routers_x=(1055.42, 1190.42, 1325.42, 1461.92),
    routers_y=(136.46, 276.75, 416.29, 556.58),
    pe_x=(1836.92, 1917.92, 1998.92, 2075.42),
    pe_y=(44.95, 107.95, 170.97, 232.49),
)
# Reference typesetting. Each run records the Linux face, weight, em and width
# scales, reference em size, and individual advances at that size. Keeping
# advances separate from outlines preserves both the spacing and editable text.
# fmt: off
TYPE_RUNS = {
    ('Controller', 23, 0, False): ('DejaVu Sans', 700, 0.85, 0.86, 22.6, [11.95, 12.05, 12.0, 7.5, 7.51, 12.0, 4.49, 5.97, 10.51, 8.02]),
    ('Controller', 33, 0, False): ('Lato', 800, 0.9, 1.02, 33.1, [16.48, 17.98, 16.48, 11.98, 10.49, 17.98, 7.51, 7.51, 16.49, 11.75]),
    ('PE', 23, 0, False): ('DejaVu Sans', 700, 0.85, 0.86, 22.55, [12.0, 11.0]),
    ('PE', 24, 0, True): ('Lato', 800, 0.9, 1.02, 24.05, [13.5, 11.74]),
    ('Tile', 24, -90, False): ('DejaVu Sans', 700, 0.85, 0.86, 24.0, [12.02, 6.02, 6.03, 12.07]),
    ('Tile', 24, -90, True): ('Inter', 700, 0.9, 0.94, 24.0, [11.97, 5.98, 5.97, 11.79]),
    '(RDTA)': ('DejaVu Sans', 700, 0.85, 0.86, 24.05, [7.5, 13.54, 14.96, 10.51, 13.49, 7.51]),
    '(a)': ('Inter', 700, 0.9, 0.94, 28.55, [8.96, 13.51, 8.91]),
    '(b)': ('DejaVu Sans', 700, 0.85, 0.86, 28.55, [8.96, 14.99, 8.91]),
    '(c)': ('DejaVu Sans', 700, 0.85, 0.86, 28.6, [9.0, 12.03, 8.92]),
    '(d)': ('Inter', 700, 0.95, 0.86, 28.55, [8.96, 14.99, 8.91]),
    'Accelerator': ('Inter', 700, 0.9, 0.94, 24.05, [14.98, 9.0, 10.48, 11.98, 5.96, 10.51, 8.97, 13.47, 7.51, 12.0, 8.46]),
    'Array': ('DejaVu Sans', 700, 0.85, 0.86, 21.05, [13.47, 7.47, 7.48, 9.05, 9.98]),
    'Balanced and Dynamic': ('Inter', 700, 0.9, 0.94, 28.6, [16.47, 13.5, 6.01, 14.95, 14.99, 10.5, 14.96, 15.35, 5.61, 13.5, 14.98, 15.36, 6.2, 18.02, 13.55, 14.93, 13.5, 22.51, 7.46, 11.96]),
    'Bias': ('DejaVu Sans', 700, 0.85, 0.86, 22.55, [11.99, 5.98, 10.51, 9.0]),
    'Buffer Bank': ('Inter', 700, 0.85, 1.02, 21.0, [11.97, 10.5, 7.48, 6.01, 10.5, 7.45, 5.49, 12.04, 10.52, 10.54, 10.08]),
    'Buffer Controller': ('Lato', 800, 0.9, 1.02, 28.6, [16.47, 14.99, 7.49, 9.04, 13.47, 10.15, 6.43, 15.13, 14.96, 15.04, 9.04, 10.52, 15.05, 6.06, 7.52, 13.56, 10.15]),
    'Computation Unit': ('Inter', 700, 0.85, 1.02, 24.05, [13.47, 12.0, 19.55, 13.42, 13.47, 7.5, 11.98, 7.5, 5.97, 13.46, 12.92, 5.4, 16.52, 12.05, 6.04, 8.34]),
    'Control Signal': ('Lato', 800, 0.9, 1.02, 22.55, [11.97, 12.0, 12.0, 7.5, 7.51, 12.0, 5.55, 4.51, 10.55, 5.98, 10.55, 12.11, 10.49, 5.54]),
    'Crossbar': ('Lato', 800, 0.9, 1.02, 28.55, [14.99, 8.99, 14.99, 11.96, 10.51, 14.99, 13.5, 10.14]),
    'Data': ('Inter', 700, 0.85, 1.02, 22.55, [13.55, 10.55, 9.02, 11.15]),
    'Data Dispatcher': ('Inter', 700, 0.9, 0.94, 24.05, [15.01, 11.97, 7.51, 11.88, 5.73, 15.01, 5.96, 10.49, 12.0, 11.97, 7.51, 10.48, 12.0, 12.0, 8.54]),
    'DiTile-DGNN': ('Inter', 700, 0.9, 0.94, 24.05, [15.05, 6.04, 12.03, 6.03, 6.04, 11.86, 7.25, 15.05, 15.06, 16.52, 15.78]),
    'Dispatcher': ('DejaVu Sans', 700, 0.9, 0.86, 28.6, [18.02, 7.46, 10.5, 14.98, 13.5, 10.47, 10.5, 16.47, 13.5, 10.15]),
    'Distributed Buffer': ('DejaVu Sans', 700, 0.85, 0.86, 24.0, [15.12, 5.95, 9.05, 9.02, 7.56, 6.02, 13.54, 13.54, 7.56, 12.07, 12.89, 5.74, 13.53, 13.54, 7.58, 5.98, 12.07, 8.52]),
    'Distributed Tile Array': ('DejaVu Sans', 700, 0.85, 0.86, 24.05, [15.01, 5.96, 8.99, 8.98, 7.5, 5.96, 13.47, 13.47, 7.5, 12.0, 12.92, 5.98, 12.02, 5.97, 5.96, 12.1, 5.51, 14.98, 7.51, 8.97, 10.51, 11.4]),
    'Factors': ('Lato', 700, 0.9, 1.02, 19.55, [8.97, 10.5, 7.51, 7.48, 10.52, 7.47, 7.8]),
    'Host Interface': ('DejaVu Sans', 700, 0.85, 0.86, 36.0, [22.53, 19.51, 13.54, 12.49, 8.77, 9.0, 19.51, 11.99, 18.1, 11.96, 11.95, 18.0, 15.05, 18.11]),
    'Instruction Buffer': ('Lato', 800, 0.9, 1.02, 28.5, [7.61, 14.99, 10.54, 10.52, 9.06, 15.05, 12.03, 10.51, 6.05, 15.04, 15.05, 7.53, 15.04, 15.05, 9.01, 7.58, 15.02, 10.12]),
    'Instruction Queue': ('Inter', 700, 0.9, 0.94, 22.55, [6.02, 11.97, 9.0, 7.51, 7.51, 12.0, 8.99, 7.51, 5.98, 11.99, 12.11, 4.01, 14.99, 12.0, 10.51, 12.0, 11.34]),
    'Local Buffer': ('Inter', 700, 0.9, 0.94, 24.05, [10.53, 13.52, 9.04, 12.03, 5.91, 5.43, 13.49, 13.49, 7.51, 5.98, 12.01, 8.53]),
    'Memory': ('Lato', 800, 0.9, 1.02, 33.0, [28.54, 16.6, 25.51, 18.02, 10.49, 15.65]),
    'Multiplier': ('Lato', 700, 0.95, 1.02, 21.05, [18.0, 11.97, 4.51, 7.47, 5.98, 10.5, 5.98, 4.51, 10.5, 7.47]),
    'Off-chip': ('Inter', 700, 0.9, 0.94, 22.55, [14.99, 7.49, 6.58, 6.74, 9.0, 11.99, 5.98, 12.11]),
    'Off-chip DRAM': ('Inter', 700, 0.9, 0.94, 33.1, [22.51, 9.0, 10.79, 10.0, 13.5, 17.98, 7.51, 17.77, 6.54, 21.02, 18.0, 19.5, 28.93]),
    'On-chip Data': ('Inter', 700, 0.9, 0.94, 22.55, [15.05, 11.79, 6.74, 9.04, 12.11, 5.91, 12.11, 4.25, 13.5, 10.51, 8.98, 11.14]),
    'Optimal': ('Inter', 700, 0.85, 1.02, 19.55, [13.53, 10.5, 7.58, 4.56, 16.54, 10.53, 4.81]),
    'Parallel': ('DejaVu Sans', 700, 0.85, 0.86, 19.55, [10.54, 10.53, 6.04, 10.54, 4.56, 6.02, 9.05, 4.81]),
    'Parallelization': ('DejaVu Sans', 700, 0.85, 0.86, 24.1, [12.0, 11.98, 7.49, 11.98, 5.93, 6.05, 12.0, 5.93, 6.05, 8.99, 11.97, 7.5, 5.93, 13.54, 12.95]),
    'Pooling': ('Lato', 800, 0.9, 1.02, 22.55, [11.99, 12.0, 12.0, 4.51, 5.97, 12.0, 10.69]),
    'Post': ('DejaVu Sans', 700, 0.85, 0.86, 22.55, [11.99, 12.14, 8.99, 7.83]),
    'Processing': ('Lato', 800, 0.95, 0.94, 22.55, [11.99, 7.6, 12.05, 9.04, 10.55, 9.0, 9.09, 5.97, 12.11, 10.69]),
    'RDTA': ('Lato', 900, 0.9, 1.02, 24.1, [13.57, 14.94, 10.51, 14.6]),
    'ReLu': ('DejaVu Sans', 700, 0.85, 0.86, 22.55, [12.04, 12.02, 9.04, 12.11]),
    'Reconfigurable': ('Lato', 900, 0.95, 0.94, 24.05, [13.54, 12.1, 8.97, 13.51, 13.52, 7.5, 5.97, 10.51, 13.51, 7.51, 12.02, 13.52, 5.96, 12.1]),
    'Reconfiguration Unit': ('Lato', 700, 0.9, 1.02, 24.05, [13.54, 12.1, 9.01, 13.52, 13.52, 7.6, 5.96, 10.56, 13.51, 7.56, 12.02, 7.55, 6.04, 13.52, 12.91, 5.38, 16.47, 12.0, 5.97, 8.35]),
    'Redundancy-free Unit': ('Lato', 800, 0.9, 1.02, 24.1, [13.57, 11.93, 12.0, 13.47, 13.47, 12.0, 11.98, 13.47, 10.49, 10.88, 7.24, 7.61, 7.5, 12.05, 12.12, 6.02, 16.48, 12.0, 5.93, 8.37]),
    'Request': ('Lato', 800, 0.9, 1.02, 28.55, [14.99, 14.96, 14.99, 14.98, 14.96, 10.51, 9.91]),
    'Reservoir': ('Lato', 800, 0.95, 0.94, 28.6, [14.98, 14.96, 10.5, 13.5, 10.47, 13.52, 14.99, 7.46, 10.16]),
    'Reuse-FIFO': ('Lato', 800, 0.9, 0.94, 24.0, [13.51, 12.07, 12.07, 10.49, 11.66, 7.3, 10.51, 7.49, 10.51, 16.23]),
    'Router Interface': ('Lato', 800, 0.9, 1.02, 28.5, [15.04, 15.05, 15.05, 9.06, 15.02, 10.12, 5.88, 7.49, 14.99, 9.01, 13.51, 10.46, 9.0, 13.48, 11.97, 14.34]),
    'Scheduler': ('Lato', 800, 0.9, 1.02, 28.55, [13.5, 11.94, 15.07, 13.5, 14.99, 14.99, 7.48, 13.51, 10.13]),
    'Strategy Adjuster': ('DejaVu Sans', 700, 0.85, 0.86, 24.05, [11.98, 7.5, 7.5, 11.98, 7.5, 12.0, 11.98, 11.4, 5.4, 14.98, 12.0, 7.48, 12.0, 9.0, 8.97, 12.0, 8.54]),
    'Trunc': ('DejaVu Sans', 700, 0.85, 0.86, 22.55, [10.55, 9.02, 10.56, 12.1, 9.43]),
    'Unit (PPU)': ('Inter', 700, 0.9, 0.94, 22.55, [14.97, 10.51, 5.98, 7.82, 5.04, 7.48, 10.51, 12.0, 14.97, 7.04]),
    'Vertex': ('DejaVu Sans', 700, 0.85, 0.94, 22.55, [11.99, 11.98, 7.51, 7.55, 10.44, 9.77]),
    'Vertex Workload': ('Inter', 700, 0.85, 1.02, 19.55, [12.02, 10.54, 6.04, 7.53, 10.53, 8.98, 3.91, 18.02, 10.52, 7.57, 9.05, 5.98, 10.52, 9.09, 10.5]),
    'Workload': ('Lato', 800, 0.95, 0.94, 24.05, [20.99, 13.47, 7.51, 11.97, 5.97, 13.46, 10.51, 12.92]),
    'Workload Generator': ('Inter', 700, 0.85, 1.02, 28.6, [23.99, 14.99, 10.47, 13.5, 7.46, 14.99, 13.5, 15.36, 5.74, 17.99, 13.5, 14.98, 14.96, 9.01, 13.5, 9.01, 14.98, 10.16]),
    'vload': ('Lato', 700, 0.95, 0.94, 22.55, [10.48, 4.51, 11.98, 10.51, 11.84]),
}

# fmt: on
W, H = LAYOUT["size"]
root = ET.Element(
    "svg", xmlns="http://www.w3.org/2000/svg", width=str(W), height=str(H), viewBox=f"0 0 {W} {H}"
)
parent = root


def element(tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None}
    )


@contextmanager
def group(name):
    global parent
    old = parent
    parent = element("g", id=name)
    try:
        yield
    finally:
        parent = old


def color(c):
    return PALETTE.get(c, c)


def box(x, y, r, b, fill, stroke="black", sw=2, rx=None, dash=None):
    return element(
        "rect",
        x=x,
        y=y,
        width=round(r - x, 3),
        height=round(b - y, 3),
        fill=color(fill),
        stroke=color(stroke),
        stroke_width=sw,
        rx=rx,
        stroke_dasharray=dash,
    )


def line(points, c="black", sw=2, dash=None):
    element(
        "polyline",
        points=" ".join(f"{x},{y}" for x, y in points),
        fill="none",
        stroke=color(c),
        stroke_width=sw,
        stroke_dasharray=dash,
    )


def polygon(points, fill, stroke="none", sw=2):
    element(
        "polygon",
        points=" ".join(f"{x},{y}" for x, y in points),
        fill=color(fill),
        stroke=color(stroke),
        stroke_width=sw,
    )


def ellipse(x, y, rx, ry, fill, stroke="black", sw=2):
    element("ellipse", cx=x, cy=y, rx=rx, ry=ry, fill=color(fill), stroke=color(stroke), stroke_width=sw)


def arrow(points, c="signal", sw=5, head=15, half=7.5):
    x, y = points[-1]
    x0, y0 = points[-2]
    length = math.hypot(x - x0, y - y0)
    dx, dy = (x - x0) / length, (y - y0) / length
    bx, by = x - head * dx, y - head * dy
    line([*points[:-1], (bx, by)], c, sw)
    polygon([(x, y), (bx + half * dy, by - half * dx), (bx - half * dy, by + half * dx)], c)


def label(x, y, s, size, width=None, fill="black", angle=0, italic=False, bold=True, family="sans"):
    """Centered label positioned by baseline. Width is its measured advance."""
    key = (s, round(size / 0.9), angle, italic) if s in ("Controller", "PE", "Tile") else s
    metrics = TYPE_RUNS.get(key)
    tf = f"translate({x} {y}) rotate({angle})"
    attrs = dict(
        font_family=FONTS[family],
        font_size=size,
        font_weight=700 if bold else 400,
        fill=color(fill),
        font_style="italic" if italic else None,
    )
    if metrics and family == "sans":
        face, weight, em_scale, width_scale, em, advances = metrics
        reference_width = sum(advances)
        scale = size / (0.9 * em)
        width = width or reference_width * scale
        stretch = width / reference_width
        positions = itertools.accumulate([0, *advances[:-1]])
        attrs.update(font_family=face, font_weight=weight if bold else 400, font_size=em * em_scale * scale)
        t = element(
            "text",
            transform=f"{tf} translate({-width / 2} 0) scale({width_scale * stretch / scale} 1)",
            x=" ".join(f"{p * scale / width_scale:.3f}" for p in positions),
            **attrs,
        )
    else:
        t = element(
            "text",
            transform=tf,
            text_anchor="middle",
            textLength=width,
            lengthAdjust="spacingAndGlyphs" if width else None,
            **attrs,
        )
    t.text = s


def badge(x, y, num):
    radius = {6: 12.75, 7: 13.5}.get(num, 14.25)
    ellipse(x, y, radius, 14.25 if num == 7 else radius, "none", "black", 3.5)
    label(x + 0.3, y + 9.6, str(num), 25.71, 14.48)


def bevel(x, y, r, b, vertical=False):
    box(
        x,
        y,
        r,
        b,
        "url(#metal-vertical)" if vertical else ("url(#metal-tall)" if b - y > 40 else "url(#metal)"),
        "edge",
        1.1,
        5,
    )
    # The long flat face is bounded by narrow, sloping side highlights.
    edge = min(10, (r - x) / 4)
    for left, gradient in [(x, "metal-left"), (r - edge, "metal-right")]:
        box(left, y + 1.5, left + edge, b - 1.5, f"url(#{gradient})", "none", rx=4)


def gradients():
    defs = ET.SubElement(root, "defs")
    for name, horizontal in [
        ("metal", False),
        ("metal-vertical", True),
        ("metal-tall", False),
        ("metal-left", True),
        ("metal-right", True),
    ]:
        g = ET.SubElement(
            defs,
            "linearGradient",
            id=name,
            x2="100%" if horizontal else "0%",
            y2="0%" if horizontal else "100%",
        )
        if name in ("metal-left", "metal-right"):
            stops = [(0, "#364153", 0.98), (0.28, "#9aa5b5", 0.95), (0.6, "#a7b2c1", 0.6), (1, "#b1bed0", 0)]
            if name == "metal-right":
                stops = [(1 - p, c, a) for p, c, a in reversed(stops)]
        else:
            height = 68 if name == "metal-tall" else 34
            stops = [
                (p / height, c, 1)
                for p, c in [
                    (0, "#374766"),
                    (1.5, "#425270"),
                    (3.5, "#d8e0ec"),
                    (6, "#ffffff"),
                    (10, "#ffffff"),
                    (13.5, "#e3eaf3"),
                    (height - 13, "#e3eaf3"),
                    (height - 9, "#ccd1d8"),
                    (height - 6, "#a5a9af"),
                    (height - 3, "#737a87"),
                    (height, "#424d61"),
                ]
            ]
        for p, c, a in stops:
            ET.SubElement(g, "stop", offset=str(p), **{"stop-color": c, "stop-opacity": str(a)})


def overview():
    box(*LAYOUT["overview"], "overview")
    with group("memory-and-host"):
        polygon(
            [(21.8, 23.9), (235.4, 23.9), (189.7, 65.3), (64.3, 65.3), (64.3, 178.8), (21.8, 217.4)],
            "memory",
            "black",
        )
        label(126.34, 52.92, "Controller", 29.79, 134.65)
        label(52.56, 116.78, "Memory", 29.7, 114.81, angle=-90)
        box(21.91, 226.48, 63.91, 634.6, "host", rx=7)
        label(53.66, 431.22, "Host Interface", 32.4, 210.51, angle=-90)
        for x, y in [(306.90, 22.44), (294.92, 26.94), (279.90, 32.94)]:
            box(x, y, x + 406.5, y + 39, "navy", rx=6)
        label(483.48, 62.48, "Off-chip DRAM", 29.79, 203.05, "white")
        for x, tip in [(245, 217.4), (245, 273.8)]:
            arrow([(x, 45.7), (tip, 45.7)], head=18, half=9)
        arrow([(713, 35.2), (824.8, 35.2), (824.8, 131.8)], "memory", 6, 18, 9)
        label(872.44, 49.48, "Off-chip", 20.3, 74.88, "memory")
        label(872.64, 75.02, "Data", 20.3, 44.27, "memory")
    with group("workload-generator"):
        bevel(92, 89.5, 234, 157.3)
        label(163.32, 119.48, "DiTile-DGNN", 21.64, 126.71, italic=True)
        label(162.77, 148.08, "Accelerator", 21.64, 113.32, italic=True)
        box(254.3, 105.5, 562.4, 201.6, "none")
        line([(288.6, 105.5), (288.6, 201.6)])
        for y in [129.5, 153.4, 177.4]:
            line([(254.3, y), (562.4, y)])
        for y, s in [(124, "Tile"), (148, "1"), (173, "⋯"), (196, "16")]:
            label(271.54, y, s, 17.6, bold=False)
        label(425.5, 124, "Balanced and Dynamic Workload", 18, 268, bold=False)
        for x, y, sub, sub_width in [(397.42, 149.38, "1", 7.85), (393.16, 197.48, "16", 16.84)]:
            label(x + 22.8, y, "BDW", 19.55, 45.59, italic=True, bold=False, family="serif")
            label(x + 42.9 + sub_width / 2, y + 4.05, sub, 13.55, sub_width, bold=False, family="serif")
        label(425.5, 173, "⋯", 18, bold=False)
        box(101.41, 224.98, 540.91, 309.0, "generator", dash="6 2")
        box(110.41, 233.98, 255.92, 295.5, "reservoir", rx=31)
        label(182.73, 273.48, "Reservoir", 25.74, 110.54)
        label(398.28, 257.42, "Balanced and Dynamic", 25.74, 264.31)
        label(397.9, 292.02, "Workload Generator", 25.74, 238.09)
        arrow([(145.9, 225), (145.9, 181.6), (251.6, 181.6)])
        arrow([(563, 154.7), (593.3, 154.7)])
        badge(167.5, 202.6, 5)
        badge(578.7, 132, 6)
    with group("workload-computation"):
        box(102.91, 346.52, 323.42, 510.07, "vertex", dash="6 2")
        box(116.41, 441.05, 309.91, 498.06, "workload")
        label(212.21, 463.23, "Workload", 21.64, 96.8)
        label(212.56, 491.78, "Computation Unit", 21.64, 179.59)
        label(194.06, 364.88, "Vertex Workload", 17.6, 140.8)
        box(117.4, 374.1, 271.1, 429.9, "workload")
        line([(117.4, 402.1), (271.1, 402.1)])
        edges = [117.4, 177.63, 202.10, 222.08, 248.28, 271.06]
        for x in edges[1:-1]:
            line([(x, 374.1), (x, 429.9)])
        for i, (top, bot) in enumerate(zip(["Vertex", "1", "2", "⋯", "N"], ["vload", "2", "7", "⋯", "9"])):
            x = (edges[i] + edges[i + 1]) / 2
            label(x + 0.2, 396.28, top, 20.3, bold=False)
            label(x + 0.2, 424.14, bot, 20.3, bold=False)
        arrow([(284.6, 441), (284.6, 345.1)], "black", 4, 13, 6.5)
        badge(304.5, 363.1, 2)
        arrow([(211, 345.5), (211, 309.1)])
        badge(233.5, 326, 4)
    with group("parallelization-strategy"):
        box(345.9, 346.52, 566.4, 513.07, "factors", dash="6 2")
        box(359.4, 442.55, 554.4, 501.06, "adjust")
        label(451.46, 463.98, "Parallelization", 21.69, 140.29)
        label(451.96, 492.58, "Strategy Adjuster", 21.64, 172.21)
        for i, s in enumerate(["Optimal", "Parallel", "Factors"]):
            label(406, 379 + i * 24 - 0.4, s, 17.6, [68, 62, 62][i])
        box(448.5, 367.8, 510.2, 420.8, "adjust")
        line([(479.6, 367.8), (479.6, 420.8)])
        line([(448.5, 394.6), (510.2, 394.6)])
        for x, y, sub, value in [(452.82, 389.78, "s", "4"), (452.1, 416.22, "v", "50")]:
            label(x + 7, y, "P", 22.55, 14, italic=True, bold=False, family="serif")
            label(x + 13.6, y + 4.5, sub, 16.55, 8.5, italic=True, bold=False, family="serif")
            label(495.4, y, value, 20.3, bold=False)
        arrow([(524.5, 443), (524.5, 345.1)], "black", 4, 13, 6.5)
        badge(545.4, 366.1, 3)
        arrow([(458.42, 346), (458.42, 307.5)])
        arrow([(458.42, 334.08), (555.66, 334.08), (555.66, 202.48)])
        badge(435.4, 325.9, 4)
    with group("request-and-instruction-control"):
        ellipse(193.6, 573.8, 90.9, 47.4, "gray")
        label(193.26, 567.23, "Request", 25.7, 95.3, "white")
        label(193.18, 600.28, "Dispatcher", 25.74, 125.55, "white")
        arrow([(64, 568.5), (101, 568.5)])
        badge(97.2, 535.6, 1)
        arrow([(285, 567.2), (305.4, 567.2), (305.4, 511.3)])
        arrow([(305, 567.2), (351.5, 567.2), (351.5, 513.1)])
        for x, y, r, b, s, w in [
            (377.4, 522.07, 548.42, 550.58, "Scheduler", 115),
            (351.9, 591.09, 573.9, 619.6, "Buffer Controller", 197),
        ]:
            box(x, y, r, b, "scheduler", rx=15)
            label((r + x) / 2 - 0.5, b - 4.8, s, 25.72, w)
        arrow([(463.2, 570), (463.2, 550.7)])
        arrow([(463.2, 569), (463.2, 591.1)])
        arrow([(463, 570), (593.2, 570)])
        box(594.92, 104.96, 630.92, 621.1, "instruction", "edge")
        label(621.26, 363.13, "Instruction Buffer", 25.65, 205.8, "white", angle=-90)
        box(651.92, 136.47, 900.92, 176.98, "crossbar")
        for pts in [
            [(665.4, 144.2), (665.4, 150), (896.5, 168.7), (896.5, 173.2)],
            [(665.4, 173.2), (665.4, 168), (896.5, 148.6), (896.5, 145)],
        ]:
            line(pts, "#85817b", 3.5)
            line(pts, "#40382e", 1.2)
        label(778.09, 153.72, "Crossbar", 25.7, 100.07)
        label(693.25, 100.28, "Control Signal", 20.3, 128.26, "signal")
        arrow([(703.4, 112.3), (631, 112.3)])
        arrow([(703.4, 111), (703.4, 132.5)])
        box(653.42, 200.98, 903.92, 429.04, "enclosure", dash="6 2")
        box(661.66, 272.25, 894.16, 416.28, "tile", sw=3)
        for y, s, w in [
            (324.38, "Reconfigurable", 150.24),
            (352.92, "Distributed Tile Array", 212.67),
            (381.52, "(RDTA)", 67.51),
        ]:
            label(778.4, y, s, 21.64, w)
        badge(869.5, 391.5, 9)
        arrow([(670.9, 222), (670.9, 175)], "black", 6, 16, 9)
        arrow([(670.9, 221), (670.9, 269.8)], "black", 6, 18, 9)
        label(649.62, 228.16, "On-chip Data", 20.3, 121.13, angle=-90)
        label(798.58, 221.48, "Instruction Queue", 20.3, 165.44)
        box(680.4, 230.98, 779.4, 259.5, "control", rx=5)
        label(729.42, 252.64, "Controller", 20.34, 92.0)
        box(814, 234, 865, 255, "crossbar", "edge")
        for x in [824.3, 834.4, 844.5, 854.6]:
            line([(x, 234), (x, 255)], "edge")
        arrow([(814, 246), (782.3, 246)])
        arrow([(887.7, 244), (865, 244)])
        arrow([(887.7, 246), (887.7, 177.2)])
        for x, y, r, b, s, w, tx, ty in [
            (653.42, 454.55, 897.92, 511.57, "Reconfiguration Unit", 207.09, 776.005, 491.53),
            (654.92, 559.58, 900.92, 616.6, "Redundancy-free Unit", 218.58, 779.59, 599.03),
        ]:
            box(x, y, r, b, "unit", "edge" if y < 500 else "black")
            label(tx, ty, s, 21.67, w)
        arrow([(654, 481.5), (628.3, 481.5)])
        arrow([(777.2, 546.4), (632.2, 546.4)])
        arrow([(777.2, 559), (777.2, 507)])
        arrow([(630.4, 589.7), (655.5, 589.7)])
        badge(649.5, 612.4, 7)
        badge(797.8, 529.8, 8)


def tile_array():
    box(*LAYOUT["array"], "array")
    bevel(961.4, 32.4, 1508.5, 65.7)
    label(1235.57, 55.28, "RDTA", 21.69, 53.62, italic=True)
    xs, ys = LAYOUT["tile_x"], LAYOUT["tile_y"]
    routers_x, routers_y = LAYOUT["routers_x"], LAYOUT["routers_y"]
    for row, y in enumerate(ys):
        for col, x in enumerate(xs):
            with group(f"tile-{row + 1}-{col + 1}"):
                box(x, y, [1080.9, 1216, 1352.3, 1487.4][col], [181.6, 322.6, 462.1, 601.6][row], "tile")
                label(
                    x + [18.7, 19.1, 19.5, 19.9][col] + [0, -0.2, 0.8, -0.2][row],
                    y + [20.9, 17.3, 19.3, 21.9][row],
                    "Tile",
                    21.61,
                    36,
                    angle=-90,
                )
    for col, (x, router) in enumerate(zip(xs, routers_x)):
        with group(f"vertical-ring-{col + 1}"):
            left = [1020.92, 1157.42, 1292.42, 1427.42][col]
            right = [1059.92, 1194.92, 1329.92, 1466.42][col]
            line(
                [
                    (router - 2, 136),
                    (router - 2, 97.1),
                    (left, 97.1),
                    (left, 587.09),
                    (router + 0.3, 587.09),
                    (router + 0.3, 556),
                ],
                sw=4,
            )
            line([(right, 136), (right, 556)], sw=4)
            for row, ry in enumerate(routers_y):
                for direction in [-1, 1]:
                    if (row == 0 and direction == -1) or (row == 3 and direction == 1):
                        continue
                    by = ([0, 244.50, 384.02, 523.57] if direction < 0 else [169.46, 309, 448.54, 0])[row]
                    line(
                        [(left + 2, by), (router - 5.1, by), (router - 5.1, ry + direction * 17)], "relink", 4
                    )
                    # Compact switch symbol adjacent to the bypass.
                    sy = by - (6 if direction < 0 else 4.5)
                    line([(left + 6, sy - 15), (left + 6, sy), (left + 20, sy)], "white", 1.8)
                    ellipse(left + 13, sy - 5.6, 3.3, 3.5, "none", "white", 1.8)
    for row, y in enumerate(routers_y):
        with group(f"horizontal-ring-{row + 1}"):
            left, right = (1005.32, 1498.28) if row == 1 else (1006.82, 1499.78)
            low = [194.70, 335.74, 475.29, 614.83][row]
            wire_y = [136.46, 277.50, 417.04, 556.58][row]
            line(
                [
                    (1055, wire_y + 2),
                    (left, wire_y + 2),
                    (left, low),
                    (right, low),
                    (right, wire_y),
                    (1055, wire_y),
                ],
                sw=4,
            )
            for x in routers_x:
                ellipse(x, y, 21, 19.5 if row in (0, 3) else 20.25, "signal", "white", 2)
                label(x + 0.4, y + 8.8, "R", 25.74, 16.1)


def tile_detail():
    box(*LAYOUT["tile"], "overview", sw=3)
    bevel(1576.7, 39.8, 1610.1, 280.6, True)
    label(1602.86, 161.62, "Tile", 21.6, 35.71, angle=-90, italic=True)
    box(1619.42, 43.44, 1665.92, 282.0, "signal")
    label(1651.66, 162.4, "Router Interface", 25.65, 189.47, "white", angle=-90)
    box(1688.42, 98.95, 1722.92, 232.48, "gray")
    label(1714.32, 165.66, "Reuse-FIFO", 21.6, 111.84, angle=-90)
    for y, sgn in [(66, 1), (268.4, -1)]:
        polygon([(1683.6, y), (1729, y), (1723.9, y + sgn * 12), (1688.8, y + sgn * 12)], "tile", "black")
    for x, y in [(1697.5, 51.5), (1712.4, 44.1)]:
        arrow([(1666, y), (x, y), (x, 66)], "black", 3, 12, 6)
    arrow([(1703.8, 78.5), (1703.8, 97.5)], "black", 3, 16, 8)
    arrow([(1704, 85.1), (1738.9, 85.1), (1738.9, 162.2), (1762.1, 162.2)], "black", 3, 12, 6)
    arrow([(1705.5, 232.5), (1705.5, 254)], "black", 3, 16, 9)
    for x, y in [(1697.5, 272.7), (1712.7, 279.8)]:
        arrow([(x, 266.3), (x, y), (1665.5, y)], "black", 3, 12, 6)
    box(1763.42, 46.44, 1805.42, 280.5, "navy")
    label(1793.02, 162.94, "Distributed Buffer", 21.6, 179.28, "white", angle=-90)
    for x in [1858, 1938.7, 2020, 2096.4]:
        line([(x, 68), (x, 256)])
    for row, y in enumerate([67.44, 133.46, 196.48, 256.5]):
        line([(1805.42, y), (1834.62 if row == 1 else 1836.06, y)])
        line([(1880.42, y), (1917.98, y)])
        middle_y = y + (1.5 if row < 2 else 0)
        line([(1961.42, middle_y), (1998.70, middle_y)])
        line([(2042.42, y), (2075.12, y)])
    for row, y in enumerate(LAYOUT["pe_y"]):
        for col, x in enumerate(LAYOUT["pe_x"]):
            with group(f"tile-pe-{row + 1}-{col + 1}"):
                yy = y + 1.5 * int((row == 0 and col == 2) or (row == 3 and col in (1, 2)))
                bottom = [
                    [91.46] * 4,
                    [152.96, 154.46, 154.46, 152.96],
                    [215.98, 217.48, 217.48, 215.98],
                    [279, 279, 280.50, 279],
                ][row][col]
                box(x, yy, x + (42 if col == 2 else 43.5), bottom, "pe")
                label(x + 22.1, yy + 30.5, "PE", 20.3, 23.02)


def pe_detail():
    box(*LAYOUT["pe"], "cream", sw=3)
    box(1592.42, 336.01, 1956.92, 373.52, "tile")
    label(1775.2, 363.08, "Local Buffer", 21.64, 117.47)
    bevel(1974.6, 338.8, 2111.7, 370.5)
    label(2044.24, 362.18, "PE", 21.64, 25.24, italic=True)
    box(1592.42, 400.54, 1956.92, 432.04, "signal")
    label(1775.09, 424.32, "Data Dispatcher", 21.64, 158.06)

    def link(a, b):
        arrow([a, b], "black", 2.7, 11, 6)

    for x, top, bot in [(1775, 373.7, 400), (1840.6, 432.2, 457.1)]:
        link((x, bot - 7), (x, top))
        link((x, top + 7), (x, bot))
    link((1657.6, 433), (1657.6, 461.1))
    link((1974.5, 417.5), (1956.2, 417.5))
    link((1716.8, 541.7), (1735.2, 541.7))
    link((1931.4, 540.8), (1975, 540.8))
    with group("multiplier-array"):
        box(1598.42, 460.55, 1716.92, 574.58, "bankgroup")
        for col, x in enumerate([1623.92, 1692.92]):
            for row, y in enumerate(([483.06, 546.82], [482.31, 544.58])[col]):
                ellipse(x, y, 18, 18 if row == col else 17.25, "white")
                cross_x = x - (1.5 if col or row else 0)
                cross_y = [(482.45, 482.45), (546.95, 543.95)][row][col]
                for sign in [-1, 1]:
                    line([(cross_x - 12, cross_y + sign * 12.8), (cross_x + 12, cross_y - sign * 12.8)])
        for x, y, s in [(1656, 492, "⋯"), (1659, 560.4, "⋯"), (1618.4, 527, "⋮"), (1686.6, 529, "⋮")]:
            label(x, y, s, 19, bold=False)
        label(1656.9, 594.38, "Multiplier", 18.94, 86.89)
        label(1656.68, 619.93, "Array", 18.94, 47.45)
    with group("accumulation-banks"):
        box(1736.42, 459.05, 1931.42, 624.1, "bankgroup")
        for x in [1769.42, 1832.42, 1895.42]:
            ellipse(x, 483.1, 18, 16.6, "white")
            line([(x - 18, 483.1), (x + 18, 483.1)])
            line([(x, 466.6), (x, 499.5)])
            box(x - 18, 502.56, x + (18 if x > 1890 else 19.5), 618.10, "bank")
            label(x - 6.1, 560.47, "Buffer Bank", 18.9, 102.58, angle=90)
        for x in [1801.4, 1864.8]:
            label(x, 558.7, "⋮", 19, bold=False)
    with group("post-processing-unit"):
        box(1976.42, 396.04, 2114.42, 619.6, "ppu")
        for y, s, w in [
            (416.84, "Post", 40.95),
            (442.38, "Processing", 98.09),
            (469.48, "Unit (PPU)", 96.32),
        ]:
            label(2047.9, y, s, 20.3, w)
        for y, s, w, baseline in [
            (483.06, "ReLu", 45.21, 502.63),
            (517.57, "Pooling", 69.16, 538.08),
            (553.58, "Trunc", 51.66, 573.58),
            (588.09, "Bias", 37.48, 609.03),
        ]:
            box(1983.92, y, 2108.42, y + (22.51 if s == "ReLu" else 24.01), "stage")
            label(2046.3, baseline, s, 20.3, w)


def build():
    del root[:]  # Allow repeated regeneration in the same Python process.
    gradients()
    box(0, 0, W, H, "white", "none")
    for name, draw in [
        ("accelerator-overview", overview),
        ("distributed-tile-array", tile_array),
        ("tile-microarchitecture", tile_detail),
        ("pe-microarchitecture", pe_detail),
    ]:
        with group(name):
            draw()
    with group("detail-callouts"):
        for a, b in [
            ((886.66, 271.80), (949.74, 23.18)),
            ((894.16, 390.78), (950.8, 633.72)),
            ((1486.66, 84.46), (1570.42, 21.68)),
            ((1486.66, 180.72), (1570.42, 289.48)),
            ((1578.16, 325.20), (1834.44, 276.76)),
            ((1879.66, 278.26), (2129.60, 329.78)),
        ]:
            line([a, b], sw=3, dash="3 2.6")
    with group("panel-letters"):
        for x, y, s in [
            (462.4, 658.8, "(a)"),
            (1244.6, 656.8, "(b)"),
            (1858.4, 319.2, "(c)"),
            (1857.9, 653.8, "(d)"),
        ]:
            label(x, y + 0.3, s, 25.71, 31)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    build()
