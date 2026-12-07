"""Draw HIPPO's adaptive coarsening diagram in reference-image pixel units."""

from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "code_green": "#548234",
    "blue": "#4472C3",
    "graph_blue": "#2D75B6",
    "red": "#FF0000",
    "orange": "#ED7C31",
    "peach": "#F4B183",
    "steel": "#B3C6E6",
    "sage": "#C4DFB3",
    "green": "#70AC46",
    "gray": "#595959",
    "divider": "#3F3F3F",
}
FONTS = {"code": "Liberation Serif", "sans": "Lato", "caption": "Nimbus Roman"}
# Optical size and width corrections for the installed substitutes.
FONT_FIT = {
    "code": (FONTS["code"], 1.06, 1, -0.4),
    "code-bold": (FONTS["code"], 1, 0.95, 0),
    "sans": ("DejaVu Sans", 0.94, 0.95, 0),
    "sans-bold": (FONTS["sans"], 1, 0.95, 0),
    "sans-italic": (FONTS["sans"], 1.06, 1.05, 0),
}
LAYOUT = {
    "size": (1075, 479),
    "model": (534.13, 149.71, 89.11, 187.67),
    "outer_graph": (847.72, 122.63, 206.07, 267.06),
    "divider_x": 635.19,
    "power_centers": [(705.38, 143.52), (705.38, 349.74)],
    "features": [(853.24, 211.21), (923.94, 245.12)],
    "stages": [
        (28.66, 507.84, 66.64, 93.98, 36.7, "ink"),
        (514.94, 841.67, 66.64, 93.72, 20.8, "orange"),
        (848.5, 1053.01, 69.01, 93.72, 21.55, "ink"),
    ],
}


def element(parent, tag, **attrs):
    values = {k.replace("_", "-"): str(PALETTE.get(v, v)) for k, v in attrs.items()}
    return ET.SubElement(parent, tag, values)


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def path(g, d, color="ink", width=2.37, fill="none", **attrs):
    return element(g, "path", d=d, stroke=color, stroke_width=width, fill=fill, **attrs)


def box(g, x, y, w, h, r=0, color="ink", width=1, fill="none", **attrs):
    return element(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        stroke=color,
        stroke_width=width,
        fill=fill,
        **attrs,
    )


def oval(g, x, y, rx, ry, color="ink", width=2.37, **attrs):
    return element(
        g,
        "ellipse",
        cx=x,
        cy=y,
        rx=rx,
        ry=ry,
        stroke=color,
        stroke_width=width,
        fill="none",
        **attrs,
    )


def polygon(g, points, color):
    coords = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
    element(g, "polygon", points=coords, fill=color)


def arrow(g, start, end, color="ink", shaft=2.37, head=11.56, spread=11.56):
    x, y = start
    dx, dy = end[0] - x, end[1] - y
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length

    def point(distance, offset):
        return (x + distance * ux - offset * uy, y + distance * uy + offset * ux)

    neck = length - head
    polygon(
        g,
        [
            point(0, -shaft / 2),
            point(neck, -shaft / 2),
            point(neck, -spread / 2),
            end,
            point(neck, spread / 2),
            point(neck, shaft / 2),
            point(0, shaft / 2),
        ],
        color,
    )


# Nominal glyph advances (em) retain the spacing of the typeset source.
# fmt: off
ADVANCES = {
    "code": {
        " ": 0.26, "#": 0.67, "(": 0.32, ")": 0.32, "+": 0.67, "0": 0.5, ";": 0.285, "<": 0.67,
        "=": 0.67, "A": 0.77, "H": 0.81, "L": 0.66, "N": 0.81, "S": 0.56, "[": 0.32,
        "]": 0.325, "a": 0.485, "f": 0.3, "g": 0.49, "i": 0.29, "j": 0.27, "m": 0.84,
        "o": 0.54, "p": 0.53, "r": 0.36, "x": 0.52, "…": 1.0,
    },
    "code-bold": {
        " ": 0.21, "=": 0.67, "a": 0.51, "c": 0.44, "f": 0.35, "l": 0.305, "n": 0.58,
        "o": 0.545, "r": 0.395, "t": 0.36, "u": 0.55,
    },
    "sans": {
        " ": 0.2, ".": 0.245, "G": 0.63, "I": 0.25, "M": 0.85, "N": 0.645, "P": 0.495,
        "T": 0.49, "d": 0.53, "e": 0.5, "h": 0.52, "l": 0.23, "n": 0.53, "o": 0.52, "r": 0.35,
        "s": 0.39, "w": 0.71,
    },
    "sans-bold": {
        " ": 0.24, "<": 0.5, ">": 0.5, "A": 0.6, "C": 0.54, "G": 0.64, "S": 0.48, "T": 0.5,
        "a": 0.49, "b": 0.54, "c": 0.42, "d": 0.54, "e": 0.5, "g": 0.47, "h": 0.53, "i": 0.25,
        "n": 0.53, "o": 0.53, "p": 0.54, "r": 0.34, "s": 0.39, "t": 0.35, "u": 0.54, "v": 0.47,
    },
    "sans-italic": {
        " ": 0.235, "I": 0.25, "L": 0.42, "N": 0.64, "d": 0.51, "e": 0.48, "n": 0.51,
        "o": 0.51, "p": 0.515, "r": 0.34, "s": 0.38, "t": 0.33, "v": 0.44,
    },
}
# fmt: on


def label(
    g,
    x,
    y,
    value,
    size,
    font="sans",
    color="ink",
    bold=False,
    italic=False,
    scale=1,
    angle=0,
):
    face = font + ("-bold" if bold else "-italic" if italic else "")
    family, sx, sy, shift = FONT_FIT.get(face, (FONTS[font], 1, 1, 0))
    text = element(
        g,
        "text",
        x=0,
        y=0,
        font_family=family,
        font_size=size,
        font_weight="bold" if bold else "normal",
        fill=color,
        font_style="italic" if italic else "normal",
        transform=f"translate({x + shift} {y}) rotate({angle}) scale({scale * sx} {sy})",
    )
    if face in ADVANCES and not angle and all(c in ADVANCES[face] for c in value[:-1]):
        em = size * (1.112 if font == "sans" else 1)
        offsets = [0.0]
        for char in value[:-1]:
            offsets.append(offsets[-1] + ADVANCES[face][char] * em)
        text.set("x", " ".join(f"{n / sx:.2f}" for n in offsets))
    text.text = value


def brace(g, x, end, top, bottom, r, color):
    c = (x + end) / 2
    y = (top + bottom) / 2
    v = (bottom - top) / 2 * 0.5523
    u = r * 0.5523
    path(
        g,
        f"M{x} {bottom} C{x} {bottom - v} {x + r - u} {y} {x + r} {y} H{c - r} "
        f"C{c - r + u} {y} {c} {top + v} {c} {top} C{c} {top + v} {c + r - u} {y} {c + r} {y} "
        f"H{end - r} C{end - r + u} {y} {end} {bottom - v} {end} {bottom}",
        color,
        2.37 if end < 510 else 2.89,
    )


def stage_headers(svg):
    g = group(svg, "stages")
    for params in LAYOUT["stages"]:
        brace(g, *params)
    for x, title, color in [
        (160.09, "Subgraph Construction", "ink"),
        (579.34, "Adaptive Coarsening", "orange"),
        (854.56, "Graph Construction", "ink"),
    ]:
        label(g, x, 59.55, title, 20.8, color=color, bold=True)


def loop_listing(svg):
    g = group(svg, "nested-loop-code")
    for y, h, c, r in [(167.98, 101.98, "blue", 17), (290.46, 79.13, "red", 13)]:
        # Start the dash cycle at the lower left corner's vertical tangent.
        left, right = 41.41, 305.85
        bottom = y + h
        outline = (
            f"M{left} {bottom - r} V{y + r} A{r} {r} 0 0 1 {left + r} {y} H{right - r} "
            f"A{r} {r} 0 0 1 {right} {y + r} V{bottom - r} A{r} {r} 0 0 1 {right - r} {bottom} "
            f"H{left + r} A{r} {r} 0 0 1 {left} {bottom - r} Z"
        )
        path(g, outline, c, 2.89, stroke_dasharray="11.55 8.62")
    label(g, 19.99, 128.42, "for", 26.81, "code", "code_green")
    label(g, 59.42, 128.42, "(i = 0; i < N; i++){", 26.81, "code")
    label(g, 47.85, 160.75, "# pragma HLS", 23.13, "code")
    label(g, 200.57, 160.75, "unroll factor=2", 23.13, "code", "blue", True)
    for x, y, s in [
        (47.85, 193.08, "for (j = 0; j < N; j++){"),
        (75.72, 225.42, "x[i] = …"),
        (75.72, 257.48, "A[i][j] = … }"),
        (47.85, 322.15, "for (j = 0; j < N; j++){"),
        (75.72, 354.21, "x[i] = … }"),
        (19.99, 386.55, "}"),
    ]:
        label(g, x, y, s, 26.81, "code")


# Explicit ports preserve the directional dependencies visible in the paper.
UPPER_NODES = [
    (373.53, 175.6),
    (444.23, 189.66),
    (427.94, 156.01),
    (447.26, 223.57),
    (411.64, 200.44),
    (481.82, 183.35),
    (401.65, 231.19),
]
UPPER_EDGES = [
    ((405.2, 207.01), (401.65, 221.99)),
    ((472.75, 183.22), (453.43, 189.66)),
    ((444.23, 180.59), (427.94, 165.21)),
    ((421.5, 162.45), (382.73, 175.47)),
    ((380.1, 182.04), (405.07, 193.87)),
    ((420.84, 200.31), (440.82, 217)),
]
LOWER_NODES = [(402.97, 310.05), (424.39, 273.64), (434.77, 333.44), (453.7, 298.48)]
LOWER_EDGES = [
    ((441.34, 327), (453.7, 307.68)),
    ((409.41, 303.35), (444.5, 298.48)),
    ((417.82, 280.22), (402.97, 300.85)),
    ((425.7, 333.44), (409.27, 316.36)),
]


def dependency_graph(g, nodes, edges):
    for start, end in edges:
        arrow(g, start, end)
    for x, y in nodes:
        oval(g, x, y, 9.2, 9.2)


def subgraphs(svg):
    g = group(svg, "inner-loop-subgraphs")
    for name, nodes, edges, bounds, color in [
        (
            "inner-one",
            UPPER_NODES,
            UPPER_EDGES,
            (425.305, 193.47, 81.485, 55.86),
            "graph_blue",
        ),
        ("inner-two", LOWER_NODES, LOWER_EDGES, (427.94, 303.74, 58.88, 44.95), "red"),
    ]:
        h = group(g, name)
        dependency_graph(h, nodes, edges)
        oval(h, *bounds, color, 3.42)
        x, y, rx, _ = bounds
        arrow(h, (313.33, y), (x - rx, y), color, 3.68)
        arrow(h, (x + rx, y), (534.13, y), color, 3.68)


def double_arrow(g, x, y, color):
    w, s = 16.43, 8.94
    points = [
        (0, 0),
        (w, 15.51),
        (s, 15.51),
        (s, 36.28),
        (w, 36.28),
        (0, 51.52),
        (-w, 36.28),
        (-s, 36.28),
        (-s, 15.51),
        (-w, 15.51),
    ]
    polygon(g, [(x + a, y + b) for a, b in points], color)


def power_model(svg):
    g = group(svg, "inner-gnn-model")
    path(g, "M624.4 181.77 Q625 152 652 145.5", "blue", 3.8)
    arrow(g, (649, 146.3), (661.88, 143.66), "blue", 3.8)
    path(g, "M623.8 303.48 Q625 338 652 347.4", "red", 3.8)
    arrow(g, (649.2, 346.8), (661.88, 349.74), "red", 3.8)
    box(g, *LAYOUT["model"], 14.85, "green", 2.89, "sage")
    for x, y, s in [
        (549.65, 210.43, "Inner"),
        (552.8, 236.19, "GNN"),
        (543.86, 261.95, "Power"),
        (543.34, 287.71, "Model"),
    ]:
        label(g, x, y, s, 24.1)
    h = group(svg, "power-threshold-decision")
    for i, ((x, y), color) in enumerate(
        zip(LAYOUT["power_centers"], ["blue", "red"]), 1
    ):
        oval(h, x, y, 43.5, 40.81, color, 4.73)
        label(h, 672.14, y - 0.64, f"Inner {i}", 20.8)
        label(h, 675.55, y + 21.43, "Power", 20.8)
    path(
        h,
        "M744.15 277.19 L746.78 265.89 758.08 263.26 744.15 277.19 H653.2 V223.83 H758.08 V263.26",
        "orange",
        2.89,
    )
    label(h, 658.73, 247.49, "Threshold", 20.8)
    label(h, 675.55, 269.57, "Power", 20.8)
    double_arrow(h, 706.1, 172.57, "steel")
    double_arrow(h, 706.65, 270.36, "peach")
    path(h, "M715.6 296.1 Q768 297 788.5 316.9", "peach", 3.15)
    arrow(h, (786.5, 312.9), (794.09, 326.08), "peach", 3.15)
    for symbol, y, py in [(">", 208.05, 203.6), ("<", 308.21, 304.53)]:
        label(h, 723.39, y, symbol, 30, bold=True)
        label(h, 742.84, py, "P", 20.8, bold=True)
        label(h, 755.18, py + 5.51, "TH", 13.7, bold=True)
    arrow(h, (757.69, 145.76), (835.62, 175.2), "blue", 9.55, 20.7, 18.67)
    arrow(h, (756.90, 349.21), (839.57, 337.38), "red", 8.5, 21.55, 17.1)
    path(h, "M780.3 330.94 L810 354.6 M806.45 327.53 L783.98 358.28", "ink", 5.7)
    label(h, 749.8, 123.05, "Aggregate", 20.5, color="blue", bold=True, angle=20.6)


def nested_graph(svg):
    g = group(svg, "nested-loop-dataflow")
    box(g, *LAYOUT["outer_graph"], 7.9, "ink", 1.84)
    for start, end in [
        ((943.52, 148.52), (885.04, 190.71)),
        ((956.67, 148.92), (1006.22, 217.79)),
        ((878.60, 206.35), (935.77, 296.64)),
        ((1006.22, 236.18), (948.65, 296.64)),
    ]:
        arrow(g, start, end)
    for x, y, color in [
        (950.23, 142.35, "ink"),
        (878.6, 197.28, "blue"),
        (1006.22, 226.98, "blue"),
    ]:
        oval(g, x, y, 9.2, 9.2, color)
    for i, (x, y) in enumerate(LAYOUT["features"]):
        h = group(g, f"supernode-features-{i + 1}")
        for offset, w, s, tx in [
            (0, 47.31, "Pwr.", 5.53),
            (47.05, 43.5, "...", 61.25),
            (90.42, 26.81, "…", 96.73),
        ]:
            box(h, x + offset, y, w, 25.37, 0, "blue", 0.53, "steel")
            label(h, x + tx, y + (22.35 if offset == 0 else 23.2), s, 18.22)
    h = group(g, "preserved-subgraph", transform="translate(517.82 29.44)")
    dependency_graph(h, LOWER_NODES, LOWER_EDGES)
    oval(
        h,
        427.94,
        303.74,
        58.88,
        44.95,
        "red",
        3.42,
        stroke_dasharray="13.8 9.6",
        stroke_dashoffset=4,
    )
    h = group(svg, "preserve-dependency-route")
    path(
        h,
        "M428.07 348.69 C427.4 375.3 537.6 405.7 666.08 405.86 C768.1 406.3 877.4 390 898.28 372.58",
        "red",
        2.89,
    )
    arrow(h, (895.1, 376.05), (904.23, 364.98), "red", 2.89)
    label(h, 513.65, 380.45, "Preserve", 20.5, color="red", bold=True, angle=8.3)


def levels(svg):
    g = group(svg, "hierarchy-levels")
    x = LAYOUT["divider_x"]
    path(g, f"M{x} 93.72 V458.56", "divider", 2.89, stroke_dasharray="23.1 8.6")
    for start, end, y, w, head, spread in [
        (25.51, 628.23, 420.31, 7.09, 7.88, 16.56),
        (644.27, 1053.79, 420.05, 6.57, 7.36, 15.78),
    ]:
        for offset, thickness in [(0, 0.52), (1.05, 1.05)]:
            box(g, start + offset, y - w / 2, thickness, w, 0, "none", 0, "gray")
        arrow(g, (start + 2.62, y), (end, y), "gray", w, head, spread)
    label(g, 228.96, 451.46, "Inner Loop Level", 27.68, italic=True)
    label(g, 746.85, 451.46, "Nested Loop Level", 27.68, italic=True)


def main():
    w, h = LAYOUT["size"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    element(svg, "title").text = "Adaptive dataflow coarsening strategy in HIPPO"
    box(svg, 0, 0, w, h, 0, "none", 0, "paper")
    # Small descenders of the preceding caption are visible at the crop boundary.
    clip = element(element(svg, "defs"), "clipPath", id="caption-crop")
    box(clip, 20, 20, 1035, 9, fill="paper")
    g = group(svg, "caption-fragment", clip_path="url(#caption-crop)")
    for x, s in [
        (14.91, "(b)"),
        (77.84, "design"),
        (342.8, "average"),
        (484.94, "power"),
    ]:
        label(g, x, 18.35, s, 41.51, "caption")
    stage_headers(svg)
    loop_listing(svg)
    subgraphs(svg)
    power_model(svg)
    nested_graph(svg)
    levels(svg)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
