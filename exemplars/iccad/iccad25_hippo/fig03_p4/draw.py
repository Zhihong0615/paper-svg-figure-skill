"""Draw HIPPO Fig. 3. All coordinates are in reference-image pixels."""

from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = dict(
    paper="#ffffff",
    ink="#000000",
    blue="#4472c3",
    navy="#162b50",
    red="#ff0000",
    pink="#f29191",
    coral="#ff3b3b",
    green="#548234",
    sage="#c4dfb3",
    gray="#a5a5a5",
    upper="#aeaeae",
    lower="#d8d8d8",
    callout="#3f3f3f",
)
FONTS = dict(
    liberation_serif="Liberation Serif",
    lato="Lato",
    nimbus_roman="Nimbus Roman",
    liberation_sans="Liberation Sans",
    serif="Liberation Serif",
    sans="Lato",
)
LAYOUT = dict(
    canvas=(1081, 591),
    frames=[(21.64, 22.24, 442.6, 253.85, 42.34), (609.38, 22.28, 449.43, 298.39, 49.8)],
    port_y=383.26,
    load_y=461.07,
    port_radius=19.23,
    load_radius=19.21,
    process=(487.9, 178.1, 112.8, 110.2, 18),
)
NETWORKS = {
    "unicast": ([83.7, 192.5, 301.3, 410.0], [165.5, 328.2], [(0, 0), (1, 1), (2, 0), (3, 1)]),
    "multicast": (
        [672.0, 780.7, 889.5, 998.2],
        [753.6, 916.1],
        [(port, load) for port in range(4) for load in range(2)],
    ),
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def box(parent, bounds, fill, stroke, width, dash=None):
    x, y, w, h, r = bounds
    if dash:
        # Start at the lower tangent on the left so the dash phase follows the frame.
        d = (
            f"M{x} {y + h - r} V{y + r} a{r} {r} 0 0 1 {r} {-r} H{x + w - r} "
            f"a{r} {r} 0 0 1 {r} {r} V{y + h - r} a{r} {r} 0 0 1 {-r} {r} "
            f"H{x + r} a{r} {r} 0 0 1 {-r} {-r} Z"
        )
        return node(
            parent,
            "path",
            d=d,
            fill=PALETTE[fill],
            stroke=PALETTE[stroke],
            stroke_width=width,
            stroke_dasharray=dash,
        )
    return node(
        parent,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        fill=PALETTE[fill],
        stroke=PALETTE[stroke],
        stroke_width=width,
    )


# Typesetting profiles: family, horizontal and vertical scale, measured glyph origins.
# A normal SVG text run is used for new strings without a reference profile.
# fmt: off
TYPE_PROFILES = {
    '# pragma HLS': ('nimbus_roman', 1.0027, 0.9517, -0.135, [1.15, 17.37, 25.416, 39.923, 48.887, 61.853, 75.943, 98.545, 112.24, 119.782, 141.688, 158.631]),
    'array_partition': ('nimbus_roman', 0.9861, 0.9479, -0.055, [-0.304, 13.952, 23.84, 33.163, 45.65, 59.886, 73.837, 88.437, 102.435, 112.125, 120.656, 128.432, 136.88, 144.968, 159.658]),
    'type=Cyclic factor=4 variable=x': ('liberation_serif', 0.9676, 0.9317, -0.250, [0.363, 8.505, 23.535, 37.767, 51.474, 69.596, 89.625, 102.833, 115.81, 123.743, 131.338, 144.87, 150.84, 160.01, 173.665, 186.383, 195.15, 210.63, 220.954, 238.109, 252.54, 260.651, 274.21, 288.4, 297.915, 305.73, 319.347, 333.317, 341.64, 355.815, 373.087]),
    '#pragma HLS': ('liberation_serif', 0.9939, 0.9204, -0.380, [1.378, 18.357, 33.233, 42.127, 55.206, 69.666, 91.937, 106.17, 114.066, 135.78, 152.89]),
    'unroll factor=2': ('liberation_serif', 0.9856, 0.9274, -0.315, [0.138, 15.192, 30.37, 39.77, 54.214, 61.574, 69.63, 76.414, 85.342, 98.318, 111.368, 119.712, 134.88, 145.541, 162.16]),
    'for': ('nimbus_roman', 1.0179, 0.9537, -0.060, [-0.388, 7.959, 22.744]),
    '(i = 0; i < N; i++){': ('liberation_serif', 1.0123, 0.9434, 0.190, [0.289, 9.11, 17.17, 24.16, 40.82, 48.201, 62.274, 70.67, 76.53, 86.0, 91.749, 109.64, 116.573, 138.053, 145.95, 152.6, 160.74, 178.851, 195.233, 205.216]),
    'x[': ('lato', 1.0399, 1.0497, 0.120, [-0.133, 12.673]),
    'i': ('lato', 1.0701, 1.0234, -0.125, [0.139]),
    '] = ...': ('lato', 1.0955, 1.0389, 0.460, [0.268, 7.63, 12.519, 26.407, 31.662, 37.172, 42.958]),
    '}': ('liberation_serif', 0.9430, 0.9966, 0.340, [0.973]),
    'unroll factor=1': ('liberation_serif', 0.9937, 0.9414, 0.090, [-0.004, 15.097, 30.306, 39.497, 53.707, 61.174, 69.27, 75.727, 84.49, 97.95, 110.4, 119.007, 133.966, 144.416, 161.157]),
    '(j = 0; j < N; j++){': ('liberation_serif', 1.0184, 0.9542, 0.180, [-0.251, 8.259, 16.17, 23.27, 39.62, 47.411, 60.619, 69.22, 74.539, 84.42, 90.04, 107.87, 114.392, 135.982, 143.87, 149.649, 157.79, 175.96, 192.332, 201.872]),
    '} }': ('liberation_serif', 0.8165, 0.9935, 0.180, [1.895, 16.681, 17.815]),
    'Array': ('lato', 0.9279, 1.0038, -0.070, [-0.32, 19.592, 31.442, 43.26, 58.16]),
    'Partition': ('lato', 0.9668, 0.9902, -0.180, [-0.354, 16.315, 31.135, 42.25, 53.15, 60.35, 71.25, 78.73, 95.785]),
    'Process': ('lato', 0.9545, 0.9995, -0.150, [0.076, 17.207, 28.296, 45.23, 58.504, 75.08, 87.65]),
    'x[m]': ('liberation_serif', 0.9649, 0.9298, -0.420, [0.336, 15.233, 24.177, 46.305]),
    'x[m+1]': ('liberation_serif', 0.9764, 0.9261, -0.320, [0.169, 14.906, 24.11, 48.098, 65.172, 78.481]),
    'x[m+2]': ('liberation_serif', 0.9695, 0.9261, -0.320, [0.425, 15.209, 24.068, 48.714, 65.386, 78.875]),
    'x[m+3]': ('liberation_serif', 0.9688, 0.9298, -0.345, [0.18, 15.01, 24.402, 48.542, 65.446, 79.25]),
    'x[n]': ('liberation_serif', 0.9885, 0.9298, -0.320, [0.0, 15.17, 23.66, 37.023]),
    'x[n+1]': ('liberation_serif', 0.9589, 0.9349, -0.190, [0.06, 15.044, 24.46, 40.65, 57.866, 71.618]),
    'Mem Port Node': ('lato', 1.0190, 1.0572, 0.200, [0.58, 20.882, 32.61, 49.67, 55.621, 67.908, 80.531, 88.151, 95.68, 100.93, 116.728, 129.079, 141.092]),
    'Load node': ('lato', 1.0409, 1.0578, -0.020, [0.01, 9.41, 21.55, 32.47, 44.52, 50.179, 62.02, 73.78, 86.03]),
    '(a) unicast': ('lato', 1.0273, 1.0173, -0.190, [1.33, 12.331, 31.671, 41.09, 51.12, 71.51, 92.131, 101.23, 116.971, 135.141, 149.629]),
    '(b) multicast': ('lato', 1.0314, 0.9939, -0.380, [0.85, 11.29, 32.69, 42.36, 52.9, 83.0, 103.56, 112.21, 125.79, 134.85, 150.46, 168.39, 183.47]),
    'm = 0, 4, 8, ...': ('liberation_sans', 1.0828, 1.0574, 0.590, [0.251, 16.437, 21.86, 33.002, 37.768, 48.852, 54.066, 58.997, 69.865, 75.13, 80.664, 91.564, 96.193, 102.118, 106.963, 111.808]),
    'n = 0, 2, 4 , ...': ('lato', 1.0224, 1.0557, -0.440, [1.251, 12.15, 17.91, 29.54, 34.81, 46.53, 51.66, 56.599, 69.03, 73.77, 79.44, 91.16, 97.069, 101.21, 108.189, 113.241, 118.3]),
    'n = 0, 1, 2 , ...': ('lato', 1.0334, 1.0399, -0.65, [1.08, 12.02, 17.32, 29.04, 34.05, 46.05, 50.69, 55.9, 68.3, 72.35, 78.1, 89.37, 95.72, 99.21, 106.88, 111.8, 116.832]),
}
# fmt: on


def label(parent, value, x, y, size=29.2, color="ink", font="serif", bold=False, sx=1, sy=1):
    font, sx, sy, dy, origins = TYPE_PROFILES.get(value, (font, sx, sy, 0, [0]))
    y += dy
    t = node(
        parent,
        "text",
        x=" ".join(map(str, origins)),
        transform=f"translate({x} {y}) scale({sx} {sy})",
        font_family=FONTS[font],
        font_size=size,
        font_weight=(800 if value in ("(a) unicast", "(b) multicast") else "bold")
        if bold
        else "normal",
        fill=PALETTE[color],
    )
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = value
    return t


def code_panel(parent, right=False):
    name = "multicast" if right else "unicast"
    g = group(parent, name + "-code")
    box(g, LAYOUT["frames"][int(right)], "paper", "ink", 2.92, "11.65 8.80")
    x, y = (639.4, 65.0) if right else (46.6, 68.1)
    label(g, "# pragma HLS", x, y)
    label(g, "array_partition", x + 181.7, y, color="blue")
    label(g, "type=Cyclic factor=4 variable=x", x + 28.2, y + 32.7, color="blue")
    y = 163.0 if right else 166.3

    def pragma(px, py, factor):
        label(g, "#pragma HLS", px, py)
        label(g, f"unroll factor={factor}", px + 174.9, py, color="red")

    def loop(px, py, index, limit):
        label(g, "for", px, py, color="green")
        label(g, f"({index} = 0; {index} < {limit}; {index}++){{", px + 39.4, py)

    pragma(x, y, 1 if right else 2)
    loop(x, y + 32.8, "i", "N")
    if right:
        pragma(668, 228.3, 2)
        loop(668, 261.1, "j", "N")
    ax, ay = (724.2, 293.1) if right else (71, 231.0)
    for value, dx, color in [("x[", 0, "ink"), ("i", 27.3, "red"), ("] = ...", 40.3, "ink")]:
        label(g, value, ax + dx, ay, 24, color, "sans", True)
    label(g, "} }" if right else "}", ax + (105 if right else 99), ay + 1.3)


def process(parent):
    g = group(parent, "array-partition-process")
    for mirrored in (False, True):
        curve = node(
            g, "g", transform="translate(1092.6 0) scale(-1 1)" if mirrored else "scale(1)"
        )
        for color, shape in [
            (
                "upper",
                "M456.6 112.8 C486 112.8 511.5 140.5 526.8 182 L520.8 182 C504 150 481 132 456.6 132 Z",
            ),
            (
                "lower",
                "M522.5 286 C511 311 494 329 475.5 338 L475.5 328.6 L456.6 350.7 L475.5 366.3 L475.5 356.3 C500 347.1 517.5 322.2 528.1 286 Z",
            ),
        ]:
            node(
                curve,
                "path",
                d=shape,
                fill=PALETTE[color],
                stroke=PALETTE["gray"],
                stroke_width=1.8,
            )
    box(g, LAYOUT["process"], "sage", "green", 1.9)
    for s, x, y in [
        ("Array", 510.8, 209.1),
        ("Partition", 490.3, 239.1),
        ("Process", 496.5, 269.1),
    ]:
        label(g, s, x, y, 28.6, font="sans")


def arrow(g, start, end, width):
    x, y = start
    a, b = end
    dist = math.hypot(a - x, b - y)
    u, v = (a - x) / dist, (b - y) / dist
    # PowerPoint-style connectors leave each circle at its diagonal or top anchor.
    bx, by = a - 12 * u, b - 12 * v
    node(g, "line", x1=x, y1=y, x2=bx + u, y2=by + v, stroke=PALETTE["ink"], stroke_width=width)
    node(
        g,
        "polygon",
        points=f"{a},{b} {bx - 5.7 * v},{by + 5.7 * u} {bx + 5.7 * v},{by - 5.7 * u}",
    )


def network(parent, name):
    ports, loads, edges = NETWORKS[name]
    g = group(parent, name + "-graph")
    py, ly = LAYOUT["port_y"], LAYOUT["load_y"]
    for i, j in edges:
        sign = 1 if ports[i] < loads[j] else -1
        start = (ports[i] + 13.7 * sign, py + 13.7)
        end = (loads[j] - 13.7 * sign, ly - 13.7)
        if name == "multicast" and (i, j) in ((1, 0), (2, 1)):
            end = (loads[j], ly - LAYOUT["load_radius"])
        arrow(g, start, end, 4.0 if name == "unicast" else 2.9)
    for kind, xs, y, fill, stroke in [
        ("port", ports, py, "blue", "navy"),
        ("load", loads, ly, "pink", "coral"),
    ]:
        for i, x in enumerate(xs):
            item = group(g, f"{name}-{kind}-{i}")
            node(
                item,
                "circle",
                cx=x,
                cy=y,
                r=LAYOUT[kind + "_radius"],
                fill=PALETTE[fill],
                stroke=PALETTE[stroke],
                stroke_width=2.42,
            )
            if kind == "port":
                label(
                    item,
                    "x[m]" if i == 0 else f"x[m+{i}]",
                    x - (27.5 if i == 0 else 43.6),
                    354.3,
                    color="blue",
                )
            else:
                shifted = name == "unicast" and i == 1
                label(
                    item,
                    "x[n+1]" if shifted else "x[n]",
                    x - (39.5 if shifted else 23.6),
                    504.2,
                    color="red",
                )
    if name == "unicast":
        label(g, "Mem Port Node", 176, 314, 20.6, "blue", "sans", True)
        label(g, "Load node", 198.8, 477.1, 20.6, "red", "sans", True)
    left = name == "unicast"
    label(
        g,
        "(a) unicast" if left else "(b) multicast",
        155.6 if left else 759.0,
        564.3,
        35.5,
        font="sans",
        bold=True,
    )


def build():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    node(svg, "title").text = "Memory access patterns: unicast and multicast"
    node(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    code_panel(svg)
    code_panel(svg, True)
    process(svg)
    for name in NETWORKS:
        network(svg, name)
    g = group(svg, "index-sequences")
    for x, y, s in [
        (471.4, 379.2, "m = 0, 4, 8, ..."),
        (380.5, 458.4, "n = 0, 2, 4 , ..."),
        (565.4, 458.4, "n = 0, 1, 2 , ..."),
    ]:
        box(g, (x + 0.22, y, 148.5, 32.6, 5.4), "paper", "callout", 3.95, "11.7 3.86")
        label(g, s, x + 11.4, y + 25.2, 20.0, font="sans")
    ET.indent(svg)
    return svg


if __name__ == "__main__":
    ET.ElementTree(build()).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )
