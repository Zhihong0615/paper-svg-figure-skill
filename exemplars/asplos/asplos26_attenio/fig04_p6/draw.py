"""Editable oblique projection of the tiled matrix-multiplication CDAG."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", resident="#FF0000",
               matrix_a="#548234", matrix_b="#4471C4", arrow_edge="#172B51")
FONTS = dict(sans="Liberation Sans", math="Liberation Serif", step="DejaVu Sans")
LAYOUT = dict(width=937, height=524, stroke=3.06, radius=16.4, label_size=48.75)
# Back upper-left corner, horizontal span, receding diagonal run, vertical span.
SOLIDS = {
    "matrix-a": ((77.35, 97.8), 43.56, 197.77, 199.53, "matrix_a"),
    "matrix-b": ((291.35, 61.42), 394.82, 18.98, 203.86, "matrix_b"),
    "matrix-c": ((325.03, 97.8), 392.11, 198.12, 198.69, "ink"),
    "previous-output": ((416.85, 355.8), 147.85, 106.46, 32.35, "ink"),
    "active-output": ((417.46, 284.11), 147.85, 106.28, 32.28, "resident"),
    "a-tile": ((167.59, 285.67), 37.49, 116.46, 25.10, "resident"),
    "b-tile": ((289.67, 175.8), 176.90, 22.4, 28.76, "resident"),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def path(parent, d, color="ink", width=None, fill="none"):
    return element(parent, "path", d=d, stroke=PALETTE[color],
                   stroke_width=LAYOUT["stroke"] if width is None else width,
                   fill=PALETTE.get(fill, fill))


def solid(parent, name):
    (x, y), w, s, h, color = SOLIDS[name]
    g = group(parent, name)
    # One silhouette and two internal edges describe the three visible faces.
    path(g, f"M{x}, {y} h{w} l{s}, {s} v{h} h{-w} l{-s}, {-s} Z "
            f"M{x}, {y} l{s}, {s} h{w} M{x+s}, {y+s} v{h}", color)


def circle(parent, x, y, r, fill, outline=True):
    return element(parent, "circle", cx=x, cy=y, r=r, fill=PALETTE[fill],
                   stroke=PALETTE["ink"] if outline else "none", stroke_width=3)


def text(parent, x, y, value, size=None, font="sans", fill="ink", **attrs):
    t = element(parent, "text", x=x, y=y, font_family=FONTS[font],
                font_size=size or LAYOUT["label_size"], fill=PALETTE[fill], **attrs)
    t.text = value
    return t


def pebble_rows(parent, name, origins, offsets, fill):
    g = group(parent, name)
    for x, y in origins:
        for dx, dy in offsets:
            circle(g, x+dx, y+dy, LAYOUT["radius"], fill)


def dependency(parent, start, end, head=17):
    x, y = start
    u, v = end
    length = hypot(u-x, v-y)
    dx, dy = (u-x)/length, (v-y)/length
    bx, by = u-head*dx, v-head*dy
    path(parent, f"M{x}, {y} L{bx}, {by}", width=5)
    element(parent, "polygon", points=f"{u}, {v} {bx-8*dy}, {by+8*dx} {bx+8*dy}, {by-8*dx}", fill=PALETTE["ink"])


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Tiled tall-and-skinny matrix multiplication"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    dependency(group(root, "a-to-output"), (205.2, 315.9), (441.7, 317.0))
    # The central A tile straddles the front vertical edge of the input slab.
    circle(group(root, "a-resident-back"), 289.1, 402.3, LAYOUT["radius"], "resident")
    for name in ("matrix-b", "matrix-c", "matrix-a"):
        solid(root, name)
    pebble_rows(root, "a-resident", [(205.3, 244.8), (246, 282.7), (289.1, 328.5),
                (205.2, 316.9), (245.9, 356.3),
                (204.8, 389.2), (245.5, 426.4), (288.7, 472.4)], [(0, 0)], "resident")
    pebble_rows(root, "b-resident", [(351.1, 148.3), (351.1, 201.85), (350.8, 256.85)],
                [(0, 0), (82, 0)], "resident")
    offsets = [(0, 0), (40.8, 37.9), (83.9, 83.75), (83.9, 0), (124.7, 37.9), (167.85, 83.75)]
    pebble_rows(root, "previous-output-resident", [(459.1, 387.9)], offsets, "resident")
    pebble_rows(root, "current-output-vertices", [(459.1, 317.0)], offsets, "paper")
    # Bring the near CDAG edge forward across the B pebbles.
    (x, y), _, run, _, _ = SOLIDS["matrix-c"]
    path(group(root, "c-near-edge"), f"M{x}, {y} l{run}, {run}")
    for name in ("active-output", "previous-output", "a-tile", "b-tile"):
        solid(root, name)
    arrows = group(root, "data-dependencies")
    for start, end in [((357, 215), (447.8, 311)), ((459, 372), (459, 333))]:
        dependency(arrows, start, end)
    draw_annotations(root)
    draw_schedule(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


def draw_annotations(root):
    dims = group(root, "dimension-brackets")
    path(dims, "M344,133 Q344.5,119.4 347,119.4 H388.7 Q391.3,119.4 391.3,105 Q391.3,119.4 394,119.4 H435 Q437.5,119.4 437.7,133")
    path(dims, "M178,396 Q168,405 169,407.3 L214.8,453 Q217,455 207,464 Q216,455 218,456 L263.8,502 Q266,504 276,493")
    path(dims, "M662,413.5 L716.5,387 M662.6,486.2 L717.4,459.6")
    labels = group(root, "matrix-and-tile-labels")
    for x, y, s in [(16.55, 92.12, "Matrix A"), (278, 55, "Matrix B"), (728.92, 337, "Matrix C"),
                  (43.7, 223.25, "d"), (710.6, 203.5, "d"), (83.72, 380.12, "N"), (485.8, 74.38, "N"),
                  (377.75, 103, "b"), (178.25, 483.38, "a"), (721, 389.12, "V"), (724.6, 472.38, "V")]:
        text(labels, x, y, s)
    for x, y, s in [(275, 207, "r"), (172.5, 359, "r"), (753.8, 400, "r"), (758.1, 482, "r-1")]:
        text(labels, x, y, s, 33)
    text(labels, 144.7, 349.88, "α", 48.88, "math")
    text(labels, 249.12, 198.12, "β", 49.12, "math")


def draw_schedule(root):
    steps = group(root, "schedule-order")
    for number, (cx, cy), shape in [
        (1, (684.6, 347.1), "M622,369 V320 H614 L630.2,303.6 L646.4,320 H638 V369 Z"),
        (2, (534.8, 162.8), "M506.3,197.1 H555.5 V188.9 L571.9,205.3 L555.5,221.5 V213.5 H506.3 Z"),
        (3, (150.7, 214.7), "M104.8,239.4 L128.3,238.4 L122.7,244.5 L159.2,277.7 L148,289.8 L111.6,256.5 L105.8,262.7 Z")]:
        g=group(steps, f"step-{number}")
        path(g, shape, "arrow_edge", fill="matrix_b")
        circle(g, cx, cy, 26.5, "ink", False)
        text(g, cx, cy+11.6, str(number), 32, "step", "paper", text_anchor="middle")


if __name__ == "__main__":
    main()
