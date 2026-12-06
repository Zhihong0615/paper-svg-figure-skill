"""Rebuild the patch-to-task Vision Transformer schematic with editable SVG objects."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "encoder": "#d5e8d4",
    "attention": "#ffe6cc", "mlp": "#fff2cc", "task": "#f8cecc",
    "coral": "#f66151", "red": "#ed333b", "crimson": "#e01b24",
    "tile_edge": "#be5550", "sky": "#99c1f1", "blue": "#62a0ea", "cobalt": "#3584e4",
    "mint": "#8ff0a4", "green": "#57e389", "emerald": "#33d17a",
}
FONTS = {"sans": "Liberation Sans", "math": "Liberation Serif"}
LAYOUT = {
    "canvas": (930, 545), "encoder": (175.15, 20.8, 735, 252, 38.7),
    "mlp": (213.9, 59.55, 657.9, 77.45, 11.6),
    "attention": (213.9, 175.7, 657.9, 77.55, 11.6),
    "projection": (213.9, 388.9, 657.9, 58.1, 8.7),
    "task": (20.45, 54.7, 116.1, 82.4, 0),
    "grid_origin": (20.45, 408.3), "cell": 38.7,
    "first_center": 233.15, "pitch": 77.38, "patch_y": 485.7, "token_y": 311.35,
}
GRID = (("coral", "red", "crimson"), ("sky", "blue", "cobalt"),
        ("mint", "green", "emerald"))
# The sixth sequence tile repeats the medium blue in the published figure.
SEQUENCE = ("coral", "red", "crimson", "sky", "blue", "blue", "mint", "green", "emerald")
LABELS = {
    "attention": "Multi-Head Attention", "mlp": "Multi-Layer Perceptron",
    "projection": "Linear Projection", "task": "CV Task",
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, r, color):
    return element(parent, "rect", x=x, y=y, width=w, height=h, rx=r, fill=PALETTE[color])


def label(parent, x, baseline, value, size=26, bold=True, family="sans", **attrs):
    scale_x = 0.968 if family == "sans" else 1.0
    element(parent, "text", x=0, y=baseline, transform=f"translate({x} 0) scale({scale_x} 1)", text_anchor="middle", font_family=FONTS[family],
            font_size=size, font_weight="bold" if bold else "normal", **attrs).text = value


def arrow(parent, start, tip, width=2.9, head=15.4):
    """A shaft and concave arrowhead in local coordinates with the tip at zero."""
    dx, dy = tip[0] - start[0], tip[1] - start[1]
    angle = math.degrees(math.atan2(dy, dx))
    local = element(parent, "g", transform=f"translate({tip[0]} {tip[1]}) rotate({angle})")
    element(local, "line", x1=-math.hypot(dx, dy), y1=0, x2=-head*.66, y2=0,
            stroke=PALETTE["ink"], stroke_width=width)
    element(local, "polygon", points=f"0,0 {-head},{head/2} {-head*.7},0 {-head},{-head/2}")


def draw_grid(svg):
    grid = group(svg, "input-image")
    x, y = LAYOUT["grid_origin"]
    s = LAYOUT["cell"]
    for row, colors in enumerate(GRID):
        for col, color in enumerate(colors):
            rect(grid, x+col*s, y+row*s, s, s, 0, color)
    for baseline, word in [(369.2, "Input"), (399, "Image")]:
        label(grid, x+1.5*s, baseline, word)


def draw_sequence(svg):
    seq = group(svg, "patch-sequence")
    s = LAYOUT["cell"]
    py, ty = LAYOUT["patch_y"], LAYOUT["token_y"]
    left, top, width, height, radius = LAYOUT["projection"]
    for index, color in enumerate(SEQUENCE, 1):
        tile = group(seq, f"patch-{index}")
        x = LAYOUT["first_center"] + (index-1)*LAYOUT["pitch"]
        patch = rect(tile, x-s/2, py, s, s, 0, color)
        arrow(tile, (x, py), (x, top+height+0.5))
        arrow(tile, (x, top), (x, ty+s+0.4))
        token = rect(tile, x-s/2, ty, s, s, 0, color)
        if index <= 2:
            for square in (patch, token):
                square.set("stroke", PALETTE["tile_edge"])
                square.set("stroke-width", "0.9")
        label(tile, x, ty+29.5, str(index), bold=False)
        arrow(tile, (x, ty), (x, LAYOUT["encoder"][1]+LAYOUT["encoder"][3]))
    layer = group(svg, "linear-projection")
    rect(layer, left, top, width, height, radius, "encoder")
    label(layer, left+width/2, 427.95, LABELS["projection"])


def draw_encoder(svg):
    enc = group(svg, "encoder-stack")
    rect(enc, *LAYOUT["encoder"], "encoder")
    label(enc, 247.5, 50.6, "Encoder")
    label(enc, 871, 49.6, "N ×", size=30, bold=False, family="math", font_style="italic")
    for key, baseline in [("attention", 224.8), ("mlp", 108.4)]:
        layer = group(enc, key)
        box = LAYOUT[key]
        rect(layer, *box, key)
        label(layer, box[0]+box[2]/2, baseline, LABELS[key])
    cx = LAYOUT["attention"][0]+LAYOUT["attention"][2]/2
    arrow(enc, (cx, LAYOUT["attention"][1]), (cx, LAYOUT["mlp"][1]+LAYOUT["mlp"][3]))


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "Vision Transformer Architecture"
    rect(svg, 0, 0, w, h, 0, "paper")
    draw_grid(svg)
    draw_sequence(svg)
    arrow(group(svg, "patch-extraction"), (136.55, 505.1), (213.85, 505.1))
    draw_encoder(svg)
    task = group(svg, "cv-task")
    rect(task, *LAYOUT["task"], "task")
    label(task, 78.5, 106.65, LABELS["task"])
    arrow(task, (213.9, 98.25), (136.55, 98.25), width=1.0, head=9)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
