"""Editable package cross-sections. All dimensions are in target-image pixels."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "die": "#ead1dc",
    "metal": "#4a86e8", "substrate": "#d9ead3", "interposer": "#cfe2f3",
    "solder": "#fff2cc", "bump": "#ffe599", "routing": "#efc440",
}
FONTS = {"diagram": "Liberation Sans", "caption": "Nimbus Roman"}
LAYOUT = {
    "canvas": (1044, 316),
    "planar_dies": [(41.3, 53.7, 212.7, 22.8), (261.5, 53.7, 212.8, 22.8)],
    "interposer": (41.3, 80.6, 433.2, 22.8),
    "planar_substrate": (26.05, 118.0, 476.75, 22.6),
    "stacked_dies": [(552.5, 24.8, 327.5, 34.9), (552.5, 66.5, 327.5, 35)],
    "stacked_substrate": (530.4, 124.4, 371.6, 34.7),
    "right_ball_centers": [551.4, 594.9, 636.1, 677.2, 718.4, 759.7, 800.9, 842.1, 881.1],
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, bounds, color, stroke):
    x, y, w, h = bounds
    return element(parent, "rect", x=x, y=y, width=w, height=h,
                   fill=PALETTE[color], stroke=PALETTE["ink"], stroke_width=stroke)


def label(parent, value, x, baseline, size, *, bold=False, font="diagram", anchor="middle"):
    node = element(parent, "text", x=x, y=baseline, text_anchor=anchor,
                   font_family=FONTS[font], font_size=size,
                   font_weight="bold" if bold else "normal")
    node.text = value


def caption(parent, name, words):
    caption_group = group(parent, name)
    for word, center in words:
        label(caption_group, word, center, 287.0, 37.4, font="caption")


def pitch(first, spacing, count):
    return [first + i * spacing for i in range(count)]


def ball_row(parent, name, centers, y, rx, ry, stroke, color="solder"):
    row = group(parent, name)
    for cx in centers:
        element(row, "ellipse", cx=round(cx, 3), cy=y, rx=rx, ry=ry,
                fill=PALETTE[color], stroke=PALETTE["ink"], stroke_width=stroke)


def die(parent, name, bounds, thickness, stroke, bottom=False):
    layer = group(parent, name)
    x, y, w, h = bounds
    box(layer, bounds, "die", stroke)
    box(layer, (x, y + h - thickness if bottom else y, w, thickness), "metal", stroke * .65)


def leader(parent, path):
    element(parent, "path", d=path, fill="none", stroke=PALETTE["ink"],
            stroke_width=1, stroke_dasharray="4 3", marker_end="url(#arrow-tip)")


def planar(root):
    panel = group(root, "planar-integration")
    ball_row(panel, "planar-package-balls", pitch(58, 41.23, 11), 158.65, 17.8, 17.9, 1.12)
    ball_row(panel, "planar-c4-bumps", pitch(55.2, 22.55, 19), 110.7, 7.55, 7.6, 1.1)
    box(group(panel, "planar-package-substrate"), LAYOUT["planar_substrate"], "substrate", 1.1)
    box(group(panel, "silicon-interposer"), LAYOUT["interposer"], "interposer", 1.12)
    for i, bounds in enumerate(LAYOUT["planar_dies"], 1):
        die(panel, f"planar-die-{i}", bounds, 2.15, 1.12)
    routes = group(panel, "interposer-wiring")
    for left, right, depth in [(233, 269.7, 91.6), (240.9, 277.3, 88.5), (248.6, 285, 85.5)]:
        element(routes, "path", d=f"M {left} 79 V {depth} H {right} V 79",
                fill="none", stroke=PALETTE["routing"], stroke_width=1)
    ball_row(panel, "planar-microbumps", [233, 240.8, 248.5, 269.7, 277.3, 285],
             78.65, 2.1, 2.35, .65, "bump")
    labels = group(panel, "planar-labels")
    label(labels, "FPGA Die #1", 147.72, 71.1, 16.82)
    label(labels, "FPGA Die #2", 367.87, 71.88, 19.35)
    label(labels, "Silicon Interposer", 125.42, 99.17, 19.35)
    label(labels, "Package Substrate", 264.65, 136.6, 19.35)
    label(labels, "C4 Bump", 39.49, 39.17, 12.58, bold=True, anchor="start")
    label(labels, "μBump", 264.12, 29.65, 12.58, bold=True, anchor="start")
    label(labels, "Metal Layer", 365.52, 36.46, 12.58, bold=True, anchor="start")
    leader(labels, "M47.5 110 C15 109 17 36 34.5 33.7")
    leader(labels, "M249 78.7 Q272 80 277.6 35.4")
    leader(labels, "M474.5 65 C493 64 502 39 438.6 34.5")
    caption(panel, "planar-caption", [("(a)", 128), ("2.5D", 198.72), ("Integration", 330.29)])


def stacked(root):
    panel = group(root, "stacked-integration")
    ball_row(panel, "stacked-package-balls", LAYOUT["right_ball_centers"], 176.8,
             17.65, 17.65, 1.15)
    ball_row(panel, "stacked-c4-bumps", pitch(577.6, 34.67, 9), 112.85, 11.6, 11.55, 1.65)
    box(group(panel, "stacked-package-substrate"), LAYOUT["stacked_substrate"], "substrate", 1.65)
    ball_row(panel, "stacked-microbumps", pitch(558.3, 11.70, 28), 63.15, 3.12, 3.85, .95, "bump")
    for i, bounds in enumerate(LAYOUT["stacked_dies"]):
        die(panel, f"stacked-die-{2-i}", bounds, 3.45, 1.65, bottom=bool(i))
    labels = group(panel, "stacked-labels")
    label(labels, "FPGA Die #2", 716.13, 48.4, 16.76)
    label(labels, "FPGA Die #1", 716.13, 89.77, 16.76)
    label(labels, "Package Substrate", 716.2, 147.68, 16.76)
    label(labels, "Silicon Layer", 954.25, 54.8, 19.35, bold=True)
    label(labels, "Package Ball", 972.3, 209.87, 16.76, bold=True)
    leader(labels, "M880.1 99.8 C912 99.2 954.8 83 954.8 56.1")
    leader(labels, "M893.7 190 C898.2 196.8 908.4 202.8 917.8 203.3")
    caption(panel, "stacked-caption", [("(b)", 658.72), ("3D", 716.17), ("Integration", 834.05)])


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    marker = element(element(root, "defs"), "marker", id="arrow-tip", refX=7, refY=3,
                     markerWidth=7, markerHeight=6, orient="auto", markerUnits="userSpaceOnUse")
    element(marker, "path", d="M0 0 L7 3 L0 6 L2.5 3 Z", fill=PALETTE["ink"])
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    planar(root)
    stacked(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
