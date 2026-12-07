"""Rebuild HPCA 2025 MVE Fig. 3. All coordinates are in target-image pixels."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "blue": ("#8EAADC", "#2E5497", "#203764"),
    "orange": ("#F3B183", "#C45A11", "#843B0B"),
    "green": ("#A9D18E", "#548234", "#375722"),
    "outline": "#002060", "brown": "#602B04", "ink": "#000000", "paper": "#FFFFFF",
}
FONTS = {"family": "Liberation Sans", "title": 33.07, "cell": 33.07, "note": 29.84}
LAYOUT = {
    "canvas": (971, 558), "tile": 53.92, "lane": 51.41,
    "stroke": 1.65, "memory": (88.90, 81.06),
    "planes": ((557.30, 162.30), (602.24, 119.17), (649.33, 72.43)),
    "lane_blocks": (21.31, 175.89, 331.55, 485.41, 640.34, 794.92),
    "lane_top": 412.86, "brace": (47.9, 926.8, 477.50, 12.6),
}
ROWS = ("blue", "orange", "green")
LENGTHS = (3, 2, 3)
STRIDES = (1, 0, 3)


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def label(parent, x, y, value, style="note", bold=False, italic=False, color="ink"):
    # Optical compensation for the installed metrically compatible sans face.
    if style == "cell":
        sx, sy = 1.0, 0.989
        y -= 0.35
    elif bold:
        sx, sy = 0.996, 1.028 if style == "note" else 0.996
        y -= 0.2
    elif italic:
        sx, sy = 0.995, 0.992
        x += 0.45
    else:
        sx, sy = 0.997, 0.990 if style == "title" else 1.026
        x -= 0.3
    placement = f"translate({x:.2f} {y:.2f}) scale({sx} {sy})"
    node(parent, "text", transform=placement, font_size=FONTS[style], fill=PALETTE[color],
         font_weight="bold" if bold else "normal",
         font_style="italic" if italic else "normal").text = value


def heading(parent, letter, title, tag_origin, title_origin):
    label(parent, *tag_origin, f"({letter})", "title", bold=True)
    label(parent, *title_origin, title, "title")


def cell(parent, index, x, y, width, height, tx, ty, border="outline"):
    """Paint one indexed value, retaining its color in all three representations."""
    row, column = divmod(index, 3)
    tile = group(parent, f"{parent.get('id')}-value-{index}")
    node(tile, "rect", x=x, y=y, width=width, height=height,
         fill=PALETTE[ROWS[row]][column], stroke=PALETTE[border],
         stroke_width=1.24 if border == "ink" else LAYOUT["stroke"])
    label(tile, tx, ty, f"[{index}]", "cell", color="paper")


def memory(root):
    panel = group(root, "memory-layout")
    heading(panel, "a", "2D Memory Layout", (24.20, 46.16), (73.61, 46.16))
    x, y = LAYOUT["memory"]
    tile = LAYOUT["tile"]
    # Typesetting offsets within the three source rows.
    text_x = ((9.38, 8.83, 8.50), (9.59, 8.70, 11.50), (9.15, 8.69, 8.77))
    text_y = ((37.72, 38.44, 37.72), (37.00, 37.72, 36.64), (35.21, 37.36, 37.00))
    # Fractional offsets retain the source's slightly staggered tile outlines.
    inset_x = ((0, 0, 0), (.36, .36, .36), (.36, 0, .36))
    inset_y = ((0, 0, .36), (-.71, 0, -.36), (-1.07, -.71, -1.07))
    widths = ((tile, 53.56, tile), (53.56, 53.20, 53.56), (53.56, 53.56, 53.56))
    heights = ((tile, tile, 53.56), (tile, 53.56, 53.56), (53.56, 53.56, tile))
    for row in reversed(range(3)):
        for col in range(3):
            left, top = x + col * tile, y + row * tile
            cell(panel, row * 3 + col, left + inset_x[row][col], top + inset_y[row][col],
                 widths[row][col], heights[row][col], left + text_x[row][col],
                 top + text_y[row][col], "ink" if (row, col) == (1, 1) else "outline")



def turn_arrow(parent, name, d):
    node(group(parent, name), "path", d=d, fill=PALETTE["ink"],
         stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])


def logical(root):
    panel = group(root, "logical-register")
    heading(panel, "b", "3D logical register representation", (381.81, 45.08), (432.89, 45.08))
    label(panel, 413.82, 96.13, "Dimension", italic=True)
    label(panel, 419.18, 131.72, f"Count = {len(LENGTHS)}", italic=True)
    tile = LAYOUT["tile"]
    # Per-plane baselines preserve the small offsets in the published labels.
    dx = ((9.92, 9.37, 9.04), (10.53, 10.18, 9.34), (8.64, 8.18, 8.26))
    dy = ((38.80, 39.52, 38.80), (35.20, 35.20, 35.91), (36.28, 38.08, 37.72))
    for level in reversed(range(3)):
        x, y = LAYOUT["planes"][level]
        for row in reversed(range(LENGTHS[1])):
            g = group(panel, f"plane-{level}-row-{row}")
            for col in range(3):
                # Only the outside tile of a rear plane's lower row is exposed.
                if row and level and col < 2:
                    continue
                left = x + col * tile - (0.36 if row and level == 0 else 0)
                top = y + row * tile
                baseline = top + dy[level][col]
                if row and level == 0:
                    baseline -= (1.44, 1.08, 1.08)[col]
                tx = left + dx[level][col]
                if level == 0 and row:
                    tx += 0.62
                elif level == 1 and row:
                    tx -= 1.05
                # Bottom and side edges coincide at the joins of adjacent planes.
                if level == 2 and col:
                    left -= 0.72 if col == 1 else 0.36
                if level == 1 and col:
                    left -= 0.36 if col == 1 or row else 0
                if level == 2 and row:
                    top -= 0.36
                width = 53.56 if level == 1 or (level == 2 and col == 0) else tile
                height = 53.56 if level == 2 or row else tile
                cell(g, 3 * level + col, left, top, width, height, tx, baseline,
                     "brown" if level == 1 else "outline")

    turn_arrow(panel, "dim1-turn",
               "M556.6 176.7 C537 176.7 521 191.2 521 209.2 V218.1 "
               "C521 232.9 532 245.9 547.7 249.6 V254 L556.6 246.2 547.7 236.2 V240.7 "
               "C533.5 237.3 523.1 226.5 521.3 213.6 C523.8 197.6 538.8 185.6 556.6 185.6 Z")
    turn_arrow(panel, "dim0-turn",
               "M627.4 270.1 C627.4 289.6 642.1 305.4 660.2 305.4 H669 "
               "C683.9 305.4 696.9 294.5 700.7 279 H705.1 L697.3 270.1 687.5 279 H691.9 "
               "C688.6 292.9 678 303.3 664.6 305.1 C648.3 302.7 636.2 287.8 636.2 270.1 Z")
    turn_arrow(panel, "dim2-turn",
               "M808.9 221.6 C800.4 228.6 784.9 227.1 771.8 218 L767.1 224.7 "
               "C782 235.2 799.9 235.5 807 225.3 L811.8 218.5 "
               "C817.6 210.2 814.4 197 803.9 186.6 L806.3 183.2 795.2 184.6 796.8 196.7 799.2 193.3 "
               "C808 202.1 811.7 213 808.9 221.6 Z")
    label(panel, 475.28, 340.94, "DIM0:", bold=True)
    label(panel, 564.25, 340.94, f"Length = {LENGTHS[0]}, Stride = {STRIDES[0]}", italic=True)
    for dim, x, y in [(1, 394.42, 188.16), (2, 832.44, 219.43)]:
        label(panel, x, y, f"DIM{dim}:", bold=True)
        label(panel, x - 30.07, y + 35.59, f"Length = {LENGTHS[dim]}", italic=True)
        label(panel, x - 23.48, y + 71.17, f"Stride = {STRIDES[dim]}", italic=True)


def physical(root):
    panel = group(root, "physical-register")
    heading(panel, "c", "Physical register data layout", (23.74, 385.15), (77.37, 386.59))
    size, top = LAYOUT["lane"], LAYOUT["lane_top"]
    offsets = ((8.59, 8.27, 8.16), (7.97, 7.58, 10.20), (7.55, 7.24, 7.53))
    baselines = ((35.56, 36.28, 35.56), (34.48, 34.12, 34.48), (33.76, 35.92, 35.56))
    for block, x in enumerate(LAYOUT["lane_blocks"]):
        g = group(panel, f"lanes-block-{block}")
        level = block // LENGTHS[1]
        for col in range(3):
            left = x + col * size
            y = top + (0.72 if level == 2 else 0)
            baseline = top + baselines[level][col]
            if level == 1 and col == 1:
                y -= 0.36 if block == 2 else 0.72
                baseline -= 0.72 if block == 3 else 0
            tx = left + offsets[level][col]
            if level == 2 and col == 1:
                left -= 0.36
            elif col == 2:
                left += 0.36
            if level == 1 and col == 1:
                left += 0.36
            width = size - 0.72 if level == 1 and col == 1 else size
            height = size - 0.36 if level == 1 and col == 1 else size
            cell(g, 3 * level + col, left, y, width, height, tx, baseline,
                 "ink" if level == 1 and col == 1 else "outline")
    x, end, y, h = LAYOUT["brace"]
    mid = (x + end) / 2
    d = (f"M{x} {y} q0 {h} 2 {h} H{mid-2} q2 0 2 {h} q0 -{h} 2 -{h} "
         f"H{end-2} q2 0 2 -{h}")
    node(panel, "path", d=d, fill="none", stroke=PALETTE["ink"], stroke_width=2.47)
    label(panel, 388.94, 537.21, f"{len(LAYOUT['lane_blocks']) * LENGTHS[0]} SIMD lanes")


def main():
    width, height = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    root.set("font-family", FONTS["family"])
    node(root, "title").text = "Strided load from 2D memory into 18 physical SIMD lanes"
    node(root, "rect", width=width, height=height, fill=PALETTE["paper"])
    memory(root)
    logical(root)
    physical(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
