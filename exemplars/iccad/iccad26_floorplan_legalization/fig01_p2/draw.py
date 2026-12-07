"""Draw the ariane133 macro legalization comparison using only the standard library.

Positions are macro centers in micrometers, recovered from the source figure.
SVG coordinates are crop pixels at 300 dpi. Run with python3 draw.py.
"""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

# Flat colors sampled from the reference, plus the layer inks used for compositing.
PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "outline": "#333332",
    "context": "#dfdfdf", "context_edge": "#ececec", "grid": "#b0b0b0",
    "A": "#4c72b0", "B": "#55a868", "C": "#c44e52",
    "D": "#8172b2", "E": "#ccb974", "arrow": "#d62728",
    "analytical": "#888888", "greedy": "#d62728", "lp": "#e07000", "ours": "#2ca02c",
    "hull_samples": ("#f5f5f5", "#fbeeee", "#fbf1e6", "#eaf5ea"),
}
FONTS = {"sans": "DejaVu Sans", "math": "DejaVu Sans"}
LAYOUT = {
    "canvas": (2146, 395), "left": 80.028, "top": 21.191,
    "width": 482.284, "height": 268.441, "pitch": 520.867,
    "scale": .454985, "xmin": 310, "ymax": 540,
    "context_size": (77.71, 40.6), "macro_size": (79.71, 42.6),
}
# (slug, heading, displacement, cyclic hull vertices, stroke alpha)
METHODS = (
    ("analytical", "(a) Analytical (RePlAce)", None, "EBCAD", .30),
    ("greedy", "(b) Greedy", 494, "ADBC", .40),
    ("lp", "(c) LP", 789, "AEBC", .50),
    ("ours", "(d) Ours", 431, "AEBC", .50),
)
PLACEMENTS = (
    (
        (528.05, 215.96), (976.07, 288.71), (812.63, 293.01), (628.34, 101.69), (672.85, 61.13),
    ),
    (
        (489.2, 319.66), (1041.22, 177.41), (844.78, 237.71), (705.48, 54.39), (756.0, 115.83),
    ),
    (
        (537.41, 335.3), (1221.38, 456.5), (928.25, 456.5), (732.83, 92.9), (732.83, 32.3),
    ),
    (
        (451.25, 334.25), (1030.29, 394.87), (779.13, 394.87), (655.65, 91.91), (655.65, 31.29),
    ),
)

BACKGROUND = (
    (
        (890.05, 314.34), (1116.93, 63.31), (954.1, 203.5), (349.78, 473.09), (548.49, 116.4),
        (243.38, 251.21), (877.64, 252.69), (1144.71, 454.9), (645.98, 150.16), (820.99, 384.32),
        (1200.1, 105.75), (836.28, 164.31), (338.87, 384.57), (389.69, 178.29), (310.33, 177.48),
        (1036.76, 245.84), (1127.04, 324.91), (722.12, 156.91), (797.17, 251.65), (1206.51, 152.35),
        (953.61, 162.17), (315.64, 343.02), (472.58, 116.44), (245.88, 208.0), (1174.84, 280.78),
        (704.95, 108.99), (894.23, 361.53), (1115.91, 186.8), (967.32, 82.0), (341.65, 426.88),
        (393.17, 137.59), (1048.49, 333.02), (1052.38, 385.46), (622.58, 285.91), (1120.81, 227.58),
        (1031.34, 163.09), (327.74, 219.99), (398.59, 81.33), (1049.87, 288.0), (1146.74, 366.52),
        (814.51, 339.42), (1131.38, 145.11), (1035.42, 204.58), (318.74, 95.41), (483.11, 75.02),
        (970.2, 374.44), (1139.81, 408.99), (595.91, 57.62), (1201.15, 206.61), (926.62, 121.97),
        (314.8, 136.27), (420.44, 40.68), (958.34, 245.86), (1205.06, 322.81), (554.73, 165.67),
        (676.61, 318.76), (1122.38, 103.98), (869.93, 209.34), (325.94, 269.32), (475.54, 161.9),
        (255.81, 381.3), (971.53, 332.03), (1223.36, 365.58),
    ),
    (
        (882.2, 359.03), (1078.08, 53.3), (981.24, 238.2), (400.93, 499.79), (647.64, 192.65),
        (264.53, 193.91), (882.79, 298.39), (1105.86, 483.6), (746.13, 176.86), (782.14, 420.02),
        (1274.25, 63.45), (844.42, 177.01), (354.02, 438.27), (451.83, 254.99), (312.47, 71.18),
        (1079.91, 299.53), (1177.18, 360.61), (746.27, 237.61), (784.32, 298.35), (1345.66, 133.35),
        (942.76, 176.87), (255.03, 377.33), (352.79, 376.72), (559.72, 132.03), (313.03, 132.7),
        (1274.99, 360.48), (804.09, 54.69), (880.37, 420.23), (1149.06, 115.5), (952.47, 115.7),
        (302.79, 499.58), (461.31, 136.29), (1078.64, 360.71), (1076.52, 422.16), (587.73, 319.61),
        (1177.95, 238.28), (1050.49, 116.79), (354.89, 315.69), (508.74, 61.02), (1149.02, 176.7),
        (1177.89, 299.22), (783.66, 359.12), (1247.52, 133.96), (1079.57, 238.28), (410.89, 75.11),
        (607.26, 54.72), (256.03, 254.95), (980.35, 361.14), (1174.96, 421.69), (658.06, 115.31),
        (1276.3, 194.61), (902.77, 54.66), (362.95, 193.97), (549.59, 197.38), (256.71, 316.11),
        (981.48, 299.55), (1276.21, 299.51), (647.87, 254.42), (685.76, 315.03), (1176.52, 54.68),
        (854.08, 116.04), (354.08, 255.02), (549.69, 258.6), (255.96, 437.99), (978.67, 422.73),
        (1273.51, 421.28),
    ),
    (
        (1025.96, 456.5), (1416.8, 32.3), (1123.67, 274.7), (635.12, 153.5), (244.28, 395.9),
        (1025.96, 395.9), (732.83, 214.1), (928.25, 577.7), (1025.96, 214.1), (341.99, 577.7),
        (439.7, 274.7), (341.99, 214.1), (1319.09, 335.3), (1416.8, 517.1), (830.54, 214.1),
        (928.25, 395.9), (1123.67, 214.1), (341.99, 517.1), (537.41, 153.5), (244.28, 274.7),
        (830.54, 153.5), (1025.96, 577.7), (1416.8, 274.7), (1221.38, 92.9), (439.7, 153.5),
        (244.28, 214.1), (1319.09, 517.1), (1319.09, 577.7), (732.83, 456.5), (1416.8, 335.3),
        (1319.09, 214.1), (341.99, 335.3), (439.7, 92.9), (244.28, 153.5), (1319.09, 456.5),
        (1416.8, 577.7), (928.25, 517.1), (1416.8, 214.1), (1319.09, 274.7), (341.99, 92.9),
        (537.41, 92.9), (244.28, 456.5), (1221.38, 577.7), (635.12, 32.3), (1123.67, 153.5),
        (341.99, 153.5), (439.7, 32.3), (244.28, 517.1), (1123.67, 335.3), (635.12, 214.1),
        (732.83, 517.1), (1416.8, 92.9), (1025.96, 274.7), (341.99, 395.9), (537.41, 214.1),
        (244.28, 577.7), (1221.38, 517.1),
    ),
    (
        (876.85, 394.87), (1109.81, 30.31), (950.77, 213.15), (512.57, 152.53), (270.09, 394.87),
        (926.69, 334.25), (1111.77, 578.69), (645.85, 152.53), (778.57, 517.09), (1207.53, 30.31),
        (853.05, 213.15), (389.09, 577.71), (451.25, 273.7), (270.09, 273.7), (1030.29, 273.7),
        (1226.57, 455.49), (753.37, 90.93), (797.33, 334.25), (1206.13, 151.55), (753.37, 152.53),
        (291.37, 517.09), (401.41, 152.53), (270.09, 334.25), (1145.93, 334.25), (753.37, 30.31),
        (876.29, 517.09), (1107.29, 151.55), (940.97, 31.29), (401.41, 213.15), (1128.85, 455.49),
        (974.01, 577.71), (601.33, 455.49), (1145.93, 273.7), (1009.85, 152.53), (368.93, 394.87),
        (403.65, 91.91), (1030.29, 334.25), (1209.49, 577.71), (876.85, 455.49), (1207.53, 90.93),
        (1107.29, 212.1), (305.93, 30.31), (501.37, 90.93), (270.09, 455.49), (974.01, 517.09),
        (1111.77, 518.07), (557.93, 30.31), (1206.13, 212.1), (940.97, 91.91), (303.69, 152.53),
        (403.65, 30.31), (932.57, 273.7), (1128.85, 394.87), (610.29, 213.15), (753.37, 455.49),
        (1109.81, 90.93), (829.25, 273.7), (368.93, 455.49), (501.37, 213.15), (246.57, 577.71),
        (1030.29, 455.49), (1209.49, 517.09),
    ),
)

ARROW_CURVES = (
    (),
    (
        ((519.54, 224.54), (498.08, 248.07), (487.67, 274.56), (488.34, 304.0)),
        ((985.94, 281.77), (1016.73, 258.47), (1034.59, 228.88), (1039.51, 193.0)),
        ((822.23, 285.67), (833.11, 275.95), (839.83, 265.13), (842.39, 253.21)),
        ((635.23, 91.77), (650.15, 72.52), (668.4, 60.83), (689.97, 56.71)),
        ((679.38, 71.3), (695.42, 93.87), (715.81, 107.81), (740.54, 113.11)),
    ),
    (
        ((533.89, 226.54), (549.69, 257.97), (552.6, 289.29), (542.62, 320.51)),
        ((988.03, 290.53), (1087.82, 307.25), (1162.98, 358.05), (1213.51, 442.93)),
        ((823.15, 298.94), (879.11, 332.2), (913.22, 379.58), (925.45, 441.07)),
        ((638.9, 95.85), (665.5, 82.68), (691.85, 80.02), (717.97, 87.87)),
        ((680.9, 52.11), (692.06, 41.31), (704.16, 35.07), (717.19, 33.41)),
    ),
    (
        ((517.84, 222.4), (482.16, 246.57), (460.75, 278.69), (453.61, 318.75)),
        ((985.53, 296.24), (1012.03, 319.09), (1026.66, 346.75), (1029.43, 379.21)),
        ((813.89, 305.04), (815.73, 335.53), (807.63, 361.57), (789.58, 383.18)),
        ((638.06, 94.51), (639.84, 93.67), (640.52, 93.3), (640.1, 93.4)),
        ((663.82, 53.12), (661.34, 50.11), (659.84, 47.9), (659.32, 46.5)),
    ),
)


def element(parent, tag, **attrs):
    """Add an SVG primitive. Keyword underscores represent attribute hyphens."""
    def fmt(value):
        return f"{value:.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): fmt(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def text(parent, x, y, value, size, anchor="middle", **style):
    node = element(parent, "text", x=x, y=y, font_size=size, text_anchor=anchor, **style)
    node.text = str(value)
    return node


def project(point):
    """Convert physical coordinates to screen coordinates relative to the plot corner."""
    x, y = point
    scale = LAYOUT["scale"]
    return ((x - LAYOUT["xmin"]) * scale, (LAYOUT["ymax"] - y) * scale)


def point_list(points):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in points)


def macro_box(parent, center, size, **attrs):
    x, y = project(center)
    w, h = (v * LAYOUT["scale"] for v in size)
    return element(parent, "rect", x=x-w/2, y=y-h/2, width=w, height=h, **attrs)


def draw_axes(panel, slug, first):
    w, h = LAYOUT["width"], LAYOUT["height"]
    axes = group(panel, slug + "-axes")
    grid = group(axes, slug + "-grid", stroke=PALETTE["grid"], stroke_opacity=.10, stroke_width=1.466)
    ticks = group(axes, slug + "-ticks", stroke=PALETTE["ink"], stroke_width=1.466)
    labels = group(axes, slug + "-axis-labels")
    for value in range(400, 1201, 200):
        x, _ = project((value, 0))
        element(grid, "line", x1=x, x2=x, y1=0, y2=h)
        element(ticks, "line", x1=x, x2=x, y1=h, y2=h+6.41)
        text(labels, x, h+22.56, value, 12.826)
    for value in range(0, 501, 100):
        _, y = project((0, value))
        element(grid, "line", x1=0, x2=w, y1=y, y2=y)
        element(ticks, "line", x1=-6.41, x2=0, y1=y, y2=y)
        if first:
            text(labels, -12.85, y+4.87, value, 12.826, "end")
    text(labels, w/2, h+43.69, "x (μm)", 14.66)
    if first:
        text(labels, 0, 0, "y (μm)", 14.66, transform=f"translate(-47.7 {h/2}) rotate(-90)")
    element(axes, "rect", x=0, y=0, width=w, height=h, fill="none",
            stroke=PALETTE["ink"], stroke_width=1.58)


def draw_caption(panel, slug, heading, total, index):
    caption = group(panel, slug + "-caption")
    center = LAYOUT["width"]/2
    if total is None:
        text(caption, center, 342.815, heading, 20.156, font_weight="bold")
        return
    # The equation has the same width in each panel. Align the whole line centrally.
    prefix_width = (0, 137.49, 81.23, 109.52)[index]
    x = center - (prefix_width + 135.75)/2 - .62
    y = 348.0
    text(caption, x, y, heading + " (", 20.156, "start", font_weight="bold")
    x += prefix_width
    text(caption, x-.68, y+.05, "∑", 29.1, "start", font_family=FONTS["math"])
    for offset, token in [(19.20, "‖"), (33.20, "⋅"), (43.54, "‖")]:
        text(caption, x+offset, y, token, 20.156, "start")
    text(caption, x+53.81, y+3.30, "2", 14.109, "start")
    text(caption, x+67.26, y, "=", 20.156, "start")
    text(caption, x+88.08, y, total, 20.156, "start")
    text(caption, x+126.55, y, ")", 20.156, "start", font_weight="bold")


def draw_arrow(parent, curve):
    start, a, b, tip = map(project, curve)
    direction = [tip[i] - b[i] for i in range(2)]
    # Very short moves can end inside the arrowhead after trimming.
    if hypot(*direction) < 1:
        direction = [b[i] - a[i] for i in range(2)]
    length = hypot(*direction)
    ux, uy = (v/length for v in direction)
    base = (tip[0]-7.33*ux, tip[1]-7.33*uy)
    corners = [(base[0]-3.665*uy, base[1]+3.665*ux), tip,
               (base[0]+3.665*uy, base[1]-3.665*ux)]
    element(parent, "path", d="M " + point_list([start]) + " C " + point_list([a,b,tip]), fill="none")
    element(parent, "polygon", points=point_list(corners))


def draw_panel(root, index):
    slug, heading, total, hull, edge_alpha = METHODS[index]
    left = LAYOUT["left"] + index*LAYOUT["pitch"]
    panel = group(root, slug, transform=f"translate({left} {LAYOUT['top']})")
    scene = group(panel, slug + "-floorplan", clip_path="url(#plot-clip)")
    centers = dict(zip("ABCDE", PLACEMENTS[index]))
    vertices = point_list(project(centers[c]) for c in hull)
    element(scene, "polygon", points=vertices, fill=PALETTE["hull_samples"][index])
    background = group(scene, slug + "-background-macros", fill=PALETTE["context"], fill_opacity=.4,
                       stroke=PALETTE["context_edge"], stroke_width=.55, stroke_opacity=.36)
    for center in BACKGROUND[index]:
        macro_box(background, center, LAYOUT["context_size"])
    element(scene, "polygon", points=vertices, fill="none", stroke=PALETTE[slug],
            stroke_width=3.665, stroke_opacity=edge_alpha)
    macros = group(scene, slug + "-cache-macros")
    for label, center in centers.items():
        macro_box(macros, center, LAYOUT["macro_size"], id=f"{slug}-macro-{label}",
                  rx=.455, fill=PALETTE[label], stroke=PALETTE["outline"],
                  opacity=.75, stroke_width=3.298)
    draw_axes(panel, slug, index==0)
    labels = group(panel, slug + "-macro-labels", fill=PALETTE["paper"], font_weight="bold")
    for label, center in centers.items():
        x, y = project(center)
        # Two live text layers keep the dark halo behind the white glyph.
        for style in [dict(stroke=PALETTE["outline"], stroke_width=3.665, stroke_linejoin="round"), {}]:
            text(labels, x, y+7.1, label, 25.65, **style)
    arrows = group(panel, slug + "-displacements", fill=PALETTE["arrow"], stroke=PALETTE["arrow"],
                   stroke_width=1.466, fill_opacity=.7, stroke_opacity=.7, stroke_linejoin="round",
                   stroke_linecap="round")
    for curve in ARROW_CURVES[index]:
        draw_arrow(arrows, curve)
    draw_caption(panel, slug, heading, total, index)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["sans"]})
    ET.SubElement(root, "title").text = "Five cache macro placements before and after floorplan legalization"
    clip = element(element(root, "defs"), "clipPath", id="plot-clip")
    element(clip, "rect", width=LAYOUT["width"], height=LAYOUT["height"])
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for index in range(len(METHODS)):
        draw_panel(root, index)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
