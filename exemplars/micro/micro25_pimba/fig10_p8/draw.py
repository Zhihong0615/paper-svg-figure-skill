"""Generate Pimba's editable KV-cache layout and attention dataflows."""

from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000",
    "paper": "#ffffff",
    "separator": "#a5a5a5",
    "unit": "#c4dfb4",
    "scan": "#b1001c",
    "key": ("#4c8794", "#80b5bf", "#d4f0f5", "#f2fcff"),
    "value": ("#4c944c", "#80bf80", "#b3e0b3", "#eeffee"),
    "key_bottom": ("#ddeef2", "#eefcff"),
}
FONTS = {"sans": "DejaVu Sans", "size": 30.21, "width_scale": 0.93}
LAYOUT = {
    "canvas": (1031, 480),
    "origin": (1, 0),
    "row_height": 32.05,
    "cache_rows": ((66.0, 98.22, 161.31, 193.63), (66.40, 98.55, 162.03, 194.19)),
    "score_rows": (65.60, 97.65, 161.76, 193.86),
    "cache_x": (100.42, 380.32),
    "cache_width": (178.71, 180.82),
    "buffers": ((95.01, 287.75), (378.56, 287.38)),
    "phase_spacing": 205.79,
}

# Advance in ems, then optical x/y offsets at the reference font size.
# Explicit positioning keeps each label editable as a single text object.
TYPE_METRICS = {
    "s": (0.446, -0.46, -0.0),
    "e": (0.526, -0.66, -0.2),
    "q": (0.553, -0.46, -0.0),
    "l": (0.229, -0.46, -0.0),
    "n": (0.558, -0.66, -0.0),
    "d": (0.553, -0.86, 0.2),
    "i": (0.229, -0.81, 0.6),
    "m": (0.84, -1.06, 0.4),
    "h": (0.558, -0.46, -0.0),
    " ": (0.313, -0.84, -0.0),
    "a": (0.525, -0.66, -0.0),
    "0": (0.546, -0.86, -0.0),
    "1": (0.546, -0.49, 0.4),
    "V": (0.597, -0.46, -0.2),
    "c": (0.461, -0.66, 0.2),
    "O": (0.708, -0.26, -0.4),
    "u": (0.558, -0.69, -0.2),
    "t": (0.334, -0.46, -0.0),
    "p": (0.553, -0.66, -0.4),
    "K": (0.588, -0.26, 0.2),
    "Q": (0.708, -0.26, -0.4),
    "r": (0.36, -1.06, 0.4),
    "y": (0.498, -0.89, -0.4),
    "R": (0.621, -0.44, 0.2),
    "o": (0.543, -0.86, -0.0),
    "w": (0.742, -0.49, 0.2),
    "B": (0.589, -0.86, -0.0),
    "f": (0.318, -1.06, -0.0),
    "(": (0.383, -0.69, 1.2),
    ")": (0.383, 1.09, 1.0),
    "b": (0.553, -0.26, 0.4),
    "A": (0.6, -0.66, -0.2),
    "M": (0.771, -0.64, -0.6),
    "D": (0.678, -0.46, -0.2),
}
BOLD_METRICS = {
    "A": (0.685, -0.46, -0.4),
    "c": (0.527, -0.26, -0.4),
    ".": (0.313, -0.66, -0.4),
}


def node(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def group(parent, name, transform=None):
    g = node(parent, "g", id=name)
    if transform:
        g.set("transform", transform)
    return g


def rect(g, x, y, w, h, fill="none", stroke="none", sw=0, radius=0):
    return node(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=radius,
        fill=fill,
        stroke=stroke,
        stroke_width=sw,
    )


def path(g, d, sw=1.89, color=PALETTE["ink"]):
    return node(g, "path", d=d, fill="none", stroke=color, stroke_width=sw)


def label(g, x, y, words, size=None, bold=False):
    size = size or FONTS["size"]
    factor = FONTS["width_scale"]
    metrics = BOLD_METRICS if bold else TYPE_METRICS
    baselines = []
    positions = []
    advance = 0
    for c in words:
        width, dx, dy = metrics.get(c, (0.55, 0, 0))
        positions.append(f"{(advance + dx * size / 30.21) / factor:.3f}")
        baselines.append(f"{dy * size / 30.21:.3f}")
        advance += width * size
    text = node(
        g,
        "text",
        transform=f"translate({x} {y}) scale({factor} 1)",
        x=" ".join(positions),
        y=" ".join(baselines),
        font_family=FONTS["sans"],
        font_size=size,
        font_weight="bold" if bold else "normal",
        fill=PALETTE["paper"] if bold else PALETTE["ink"],
    )
    text.text = words


def dots(g, x, y, count=3):
    for j in range(count):
        rect(g, x + j * 18.3, y - 5.8, 5, 5.8, PALETTE["ink"])


def arrow(g, points, sw=1.89, length=7.5, breadth=6.0, color=PALETTE["ink"]):
    """Orthogonal connector ending at the tip of a filled triangular head."""
    x, y = points[-1]
    dx, dy = x - points[-2][0], y - points[-2][1]
    norm = hypot(dx, dy)
    ux, uy = dx / norm, dy / norm
    bx, by = x - length * ux, y - length * uy
    route = [*points[:-1], (bx, by)]
    path(g, "M" + " L".join(f"{a},{b}" for a, b in route), sw, color)
    corners = [
        (x, y),
        (bx - uy * breadth / 2, by + ux * breadth / 2),
        (bx + uy * breadth / 2, by - ux * breadth / 2),
    ]
    node(g, "polygon", points=" ".join(f"{a},{b}" for a, b in corners), fill=color)


def brace(g, x, y, width, depth, rotate=False):
    transform = f"translate({x} {y}) " + ("rotate(90) " if rotate else "")
    b = node(g, "g", transform=transform + f"scale({width / 178} {depth / 11.3})")
    path(
        b,
        "M0 0 Q0 -5.65 20 -5.65 H56 Q78 -5.65 87 -8.3 L89 -11.3 L91 -8.3 Q100 -5.65 122 -5.65 H158 Q178 -5.65 178 0",
        2.36,
    )


def cache_bank(parent, v):
    name = ("key", "value")[v]
    g = group(parent, f"{name}-cache")
    x, w = LAYOUT["cache_x"][v], LAYOUT["cache_width"][v]
    s = (20.66, 302.83)[v]
    ox = (79.79, 360.95)[v]
    trunk = (64.52, 340.84)[v]
    h = LAYOUT["row_height"]
    colors = PALETTE[name]
    brace(g, (101.41, 382.59)[v], 65.49, w - 1.5, 11.27)
    dim = (154.48, 431.62)[v]
    label(g, dim, 42.59, "dim")
    label(g, dim + 48.99, 50.14, "head", 18.88)
    path(g, f"M{trunk} 66.14 V256.04 H{(99.54, 344)[v]}")
    for i, (index, cy, sy) in enumerate(
        zip("01mn", LAYOUT["cache_rows"][v], LAYOUT["score_rows"])
    ):
        row = group(g, f"{name}-row-{index}")
        rect(row, x, cy, w / 2, h, colors[i])
        rect(row, x + w / 2 - 1.4, cy, 2.8, h, PALETTE["separator"])
        cell_height = ((32.22, 32.26, 32.32, 32.25), (32.15, 32.06, 32.16, 32.13))[v][i]
        rect(row, x, cy, w, cell_height, stroke=PALETTE["ink"], sw=1.89)
        rect(row, s, sy, h, h, stroke=PALETTE["ink"], sw=1.89)
        sx = ((26.4, 26.4, 24.18, 26.31), (307.99, 307.99, 305.77, 307.91))[v][i]
        ty = (88.13, 119.18, 183.41, 215.53)[i]
        label(row, sx, ty, "s")
        label(row, sx + 13.48, ty + 7.55, index, 15.11)
        tx = ((124.96, 124.96, 120.52, 124.78), (405.78, 405.94, 401.33, 405.76))[v][i]
        by = ((94.30, 126.6, 189.57, 222.17), (94.8, 126.85, 190.39, 222.66))[v][i]
        label(row, tx, by, ("K", "V")[v] + " cache " + index)
        oy = (81.46, 113.52, 177.62, 209.68)[i]
        node(row, "circle", cx=ox, cy=oy, r=9.78, fill=PALETTE["ink"])
        arrow(row, [(x, oy), (ox + 9.9, oy)])
        if v:
            for slope in (1, -1):
                path(
                    row,
                    f"M{ox - 4.3} {oy - 4.3 * slope} l8.6 {8.6 * slope}",
                    2.8,
                    PALETTE["paper"],
                )
            arrow(row, [(s + h, oy), (ox - 10, oy)])
            arrow(row, [(ox, oy + 10), (ox, oy + 16.08), (trunk + 0.1, oy + 16.08)])
        else:
            node(row, "circle", cx=ox, cy=oy, r=2.86, fill=PALETTE["paper"])
            arrow(row, [(ox - 9.5, oy), (s + h + 1.2, oy)])
            arrow(row, [(trunk, oy + 19.5), (ox - 0.3, oy + 19.5), (ox - 0.3, oy + 10)])
    dots(g, s + 4.8, 150.2, 2)
    dots(g, (166.15, 447.3)[v], 150.2)
    result_x = x - 0.9
    rect(g, result_x, 240.11, w, h, stroke=PALETTE["ink"], sw=1.89)
    rect(g, result_x + w / 2 - 0.9, 241, 2.8, h - 1.8, PALETTE["separator"])
    label(g, (148.85, 423.8)[v], 268.41, ("Query", "Output")[v])
    if v:
        arrow(g, [(trunk, 256.04), (351, 256.04)])
        arrow(g, [(370, 256.04), (378.5, 256.04)])
        node(g, "circle", cx=361.09, cy=256.14, r=9.85)
        path(g, "M355 256.14 h12 M361.09 250.14 v12", 2.8, PALETTE["paper"])
        brace(g, 561.04, 66.14, 158.98, 15.12, True)
        label(g, 575.46, 137.22, "seq")
        label(g, 578.67, 173.10, "len")


def buffer(parent, v):
    name = ("key", "value")[v]
    x, y = LAYOUT["buffers"][v]
    g = group(parent, f"{name}-row-buffer", f"translate({x} {y})")
    colors = PALETTE[name]
    for i, c in enumerate(colors[:2]):
        rect(g, i * 96.19, 0, 96.19, 30.32, c)
    for i, c in enumerate(colors[2:] if v else PALETTE["key_bottom"]):
        rect(g, i * 96.19 - 1.63, 57.44, 96.19, 30.32, c)
    rect(g, 0, 0, 192.38, 87.76, stroke=PALETTE["ink"], sw=2.83)
    rect(g, 0, 87.76, 192.38, 32, stroke=PALETTE["ink"], sw=2.83)
    dots(g, 73.3, 49.16)
    arrow(
        g,
        [(40.19, 14.98), (143.54, 14.98), (41.72, 72.91), (145.1, 72.91)],
        3.78,
        25.3,
        19.2,
        PALETTE["scan"],
    )
    label(g, 22.79, 116.04, "Row Buffer")


def phase(parent, attend):
    offset = LAYOUT["phase_spacing"] * attend
    name = ("score", "attend")[attend]
    g = group(parent, name + "-dataflow", f"translate({offset} 0)")
    rect(g, 635.4, 59.71, 166.77, 32, stroke=PALETTE["ink"], sw=2.83)
    label(g, 645.38, 87.99, "Row Buffer")
    for x, y, ch, tx, ty in [
        (640.21, 112.92, "M", 649.66, 145.41),
        (757.11, 112.92, "M", 766.55, 145.41),
        (698.57, 164.63, "A", 709.73, 197.13),
        (698.57, 233.72, "D", 708.54, 266.22),
    ]:
        rect(g, x, y, 40.44, 40.44, PALETTE["unit"], PALETTE["ink"], 2.83, 0.7)
        label(g, tx, ty, ch)
    rect(g, 677.28, 295.16, 83.02, 32.05, PALETTE["ink"], PALETTE["ink"], 1.89, 9.2)
    label(g, 687.79, 323.46, "Acc.", bold=True)
    if attend:
        label(g, 714.44, 139.75, "s", 24.55)
        label(g, 724.83, 147.3, "t", 17)
        wires = [
            [(736.04, 134.44), (755.7, 134.44)],
            [(777.8, 91.71), (777.8, 112.2)],
            [(777.8, 153.36), (777.8, 184.55), (741.2, 184.55)],
            [
                (717.85, 205.6),
                (717.85, 217.63),
                (777.8, 217.63),
                (777.8, 310.24),
                (761.4, 310.24),
            ],
            [(677.28, 310.24), (659.88, 310.24), (659.88, 184.55), (697.9, 184.55)],
        ]
    else:
        label(g, 656.78, 260.55, "q", 24.55)
        label(g, 669.78, 268.11, "t", 17)
        wires = [
            [(676.03, 255.1), (695.9, 255.1)],
            [(717.84, 276.63), (717.84, 294.1)],
            [(805.09, 74.77), (814.81, 74.77), (814.81, 255.1), (740, 255.1)],
        ]
    for wire in wires:
        arrow(g, wire, 2.83, 13.2, 10.1)
    label(g, (680.85, 676.15)[attend], 365.26, name)
    label(g, (659.15, 661.85)[attend], 401.14, "dataflow")


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    node(svg, "title").text = "Pimba KV cache data layout and attention mode dataflow"
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    dx, dy = LAYOUT["origin"]
    diagram = group(svg, "figure-10", f"translate({dx} {dy})")
    diagram.set("stroke-linejoin", "round")
    diagram.set("stroke-linecap", "round")
    layout = group(diagram, "kv-layout")
    flow = group(diagram, "attention-mode")
    for v in range(2):
        cache_bank(layout, v)
        buffer(layout, v)
        phase(flow, v)
    dots(layout, 301.7, 345.18)
    label(layout, 149.4, 452.9, "(a) KV cache data layout")
    label(flow, 633.21, 452.67, "(b) Attention mode dataflow")
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
