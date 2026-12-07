"""Editable reconstruction of the Morpha Core pipeline, in reference-image pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff", "ink": "#000000", "pink": "#ff8cff",
    "yellow": "#fffb78", "blue": "#9ee1ff", "green": "#80c680",
    "navy": "#011892",
}
FONTS = {"regular": "DejaVu Sans", "bold": "Lato", "heading": "Inter"}
LAYOUT = {
    "width": 1786, "height": 726, "stroke": 1.065,
    "stage_offsets": (0, 279.495, 755.681),
    "stage_names": ("1", "2", "N"),
    "queue_colors": ("pink", "yellow", "blue", "green"),
    "queue_length": 11, "vector_length": 16,
    "queue_x": (878.33, 1161.14, 1407.82, 1617.57),
    "queue_second_y": (75.67, 74.63, 78.82, 79.62),
    "vector_x": (860.4, 1141.73, 1387.51, 1584.2),
}

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})

def group(parent, name, dx=0, dy=0):
    return element(parent, "g", id=name, transform=f"translate({dx} {dy})")

def box(g, x, y, w, h, color="white", sw=None):
    return element(g, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[color],
                   stroke_width=LAYOUT["stroke"] if sw is None else sw)

def wire(g, points, sw=None, dash=None):
    attrs = {"points": points, "fill": "none"}
    if sw is not None:
        attrs["stroke_width"] = sw
    if dash:
        attrs["stroke_dasharray"] = dash
    return element(g, "polyline", **attrs)

def polygon(g, points, color="white", sw=None):
    return element(g, "polygon", points=points, fill=PALETTE[color],
                   stroke_width=LAYOUT["stroke"] if sw is None else sw)

def oval(g, x, y, rx, ry, color="white", sw=None):
    return element(g, "ellipse", cx=x, cy=y, rx=rx, ry=ry, fill=PALETTE[color],
                   stroke_width=LAYOUT["stroke"] if sw is None else sw)

def curve(g, d, color="none", sw=None):
    return element(g, "path", d=d, fill=PALETTE.get(color, color),
                   stroke_width=LAYOUT["stroke"] if sw is None else sw)

# Measured character advances in em preserve the compact label alignment.
ADVANCE = {
    False: {
        ' ': 0.226, '-': 0.306, '0': 0.506, '1': 0.507, '2': 0.506, '3': 0.507,
        '=': 0.498, 'A': 0.579, 'B': 0.544, 'C': 0.533, 'D': 0.615, 'H': 0.623,
        'I': 0.252, 'M': 0.855, 'O': 0.662, 'P': 0.495, 'Q': 0.673, 'R': 0.543,
        'S': 0.459, 'T': 0.409, '_': 0.498, 'a': 0.479, 'b': 0.525, 'c': 0.423,
        'd': 0.525, 'e': 0.498, 'g': 0.471, 'h': 0.525, 'i': 0.229, 'k': 0.455,
        'l': 0.229, 'n': 0.525, 'o': 0.527, 'p': 0.525, 'r': 0.342, 's': 0.391,
        't': 0.325, 'u': 0.525,
    },
    True: {
        ' ': 0.226, '(': 0.312, ')': 0.312, '-': 0.306, 'A': 0.606, 'B': 0.561,
        'C': 0.529, 'D': 0.630, 'E': 0.488, 'F': 0.444, 'G': 0.637, 'I': 0.267,
        'L': 0.423, 'M': 0.874, 'O': 0.676, 'P': 0.513, 'Q': 0.686, 'S': 0.473,
        'U': 0.653, 'V': 0.540, 'a': 0.494, 'b': 0.537, 'c': 0.418, 'd': 0.537,
        'e': 0.503, 'g': 0.464, 'h': 0.537, 'i': 0.246, 'l': 0.246, 'm': 0.813,
        'n': 0.537, 'o': 0.538, 'p': 0.537, 'r': 0.344, 's': 0.399, 't': 0.337,
        'u': 0.537, 'w': 0.745, 'x': 0.436, 'y': 0.474,
    },
}

def label(g, x, y, text, size=16.98, bold=False, navy=False, rotate=False):
    if bold and text.startswith("("):
        style, scale = "heading", 0.88
    elif bold:
        style, scale = "bold", 0.90
    else:
        style, scale = "regular", 0.845
    layer = element(g, "g", transform=f"translate({x} {y}) rotate({90 if rotate else 0})")
    pen = 0.0
    positions = []
    for char in text:
        positions.append(f"{pen:.3f}")
        pen += size * ADVANCE[bold].get(char, 0.506)
    node = element(layer, "text", x=" ".join(positions), y=0, font_family=FONTS[style],
                   font_size=size * scale, font_weight=700 if bold else 400,
                   fill=PALETTE["navy" if navy else "ink"], stroke="none")
    node.text = text

def queue_row(g, x, y, values, colors, pitch, pointers=False, head_offset=-52, tail_gap=19):
    """Label the FIFO ends outside the row, with arrows directed into the cells."""
    values = list(values)
    for i, value in enumerate(values):
        left = x + pitch * i
        if pointers and len(colors) > 1:
            # Small gaps separate interleaves in the source queue.
            left = x + 28.595 * i - 0.985 * (max(0, i - 1) // 4)
        box(g, left, y, 28.03, 29.58, colors[i % len(colors)])
        label(g, left + 14.02 - len(str(value)) * 4.3, y + 20.65, str(value))
    if pointers and values:
        right = left + 28.03
        for edge, direction in [(x, 1), (right, -1)]:
            mid = y + 14.8
            tip = edge - direction * 2.5
            base = tip - direction * 5
            wire(g, f"{edge - direction * 14},{mid} {base},{mid}")
            polygon(g, f"{tip},{mid} {base},{mid-1.9} {base},{mid+1.9}", "ink")
        label(g, x + head_offset, y + 21.3, "Head")
        label(g, right + tail_gap, y + 21.3, "Tail")

def data_examples(root):
    colors = LAYOUT["queue_colors"]
    n = len(colors)
    parent = group(root, "input-queue")
    queue_row(parent, 208.48, 56.32, range(LAYOUT["queue_length"]), colors, 28.4, True, -54.07)
    for bank, x in enumerate(LAYOUT["queue_x"]):
        g = group(root, f"sub-queue-{bank}")
        values = range(bank, LAYOUT["queue_length"], n)
        for update, y in enumerate((21.92, LAYOUT["queue_second_y"][bank])):
            queue_row(g, x, y, (v + update for v in values), (colors[bank],), 28.45,
                      True, -51.9, 19.8 if bank == 0 else 17.3)
    vectors = group(root, "vector-execution")
    queue_row(vectors, 140.26, 639.10, range(LAYOUT["vector_length"]), ("green",), 28.028)
    for bank, x in enumerate(LAYOUT["vector_x"]):
        queue_row(vectors, x, 639.1, range(bank, LAYOUT["vector_length"], n), ("green",), 28.0)


def instruction_memory(g):
    box(g, 37.01, 374.27, 90.71, 66.04)

def register_boundaries(g):
    box(g, 775.13, 199.2, 11.3, 218.74)
    polygon(g, "777.08,417.94 780.78,384.93 784.47,417.94 777.08,417.94")
    wire(g, "780.95,14.02 780.59,739.96", dash="4.26 4.26")
    box(g, 1055.75, 190.94, 11.3, 218.74)
    polygon(g, "1057.7,409.68 1061.4,376.68 1065.1,409.68 1057.7,409.68")
    wire(g, "1059.8,16.24 1064.42,748.84", dash="4.26 4.26")
    box(g, 1335.57, 190.69, 11.3, 218.74)
    polygon(g, "1337.52,409.43 1341.22,376.42 1344.92,409.43 1337.52,409.43")
    wire(g, "1340.68,14.58 1339.51,725.17", dash="4.26 4.26")

def control_logic(g):
    box(g, 180.01, 272.72, 106.13, 44.13)

def static_addressing(g):
    box(g, 390.96, 455.37, 261.41, 86.03, 'green')
    box(g, 445.28, 486.06, 121.59, 39.5)
    box(g, 434.61, 491.66, 121.59, 39.5)
    box(g, 424.52, 496.45, 121.59, 39.5)
    box(g, 584.71, 486.06, 34.09, 47.29)
    oval(g, 601.75, 494.95, 13.62, 6.69)
    box(g, 595.57, 487.04, 12.36, 14.83, 'white', 0)
    oval(g, 601.75, 509.79, 13.62, 6.69)
    box(g, 595.57, 501.88, 12.36, 14.83, 'white', 0)
    oval(g, 601.75, 524.62, 13.62, 6.69)
    box(g, 595.57, 516.71, 12.36, 14.83, 'white', 0)

def front_end(g):
    box(g, 301.46, 199.2, 11.3, 218.74)
    polygon(g, "303.41,417.94 307.11,384.93 310.81,417.94 303.41,417.94")
    wire(g, "307.63,183.82 307.28,607.3", dash="4.26 4.26")
    box(g, 151.16, 199.2, 11.3, 218.74)
    polygon(g, "153.11,417.94 156.81,384.93 160.51,417.94 153.11,417.94")
    wire(g, "157.44,186.04 156.27,605.27", dash="4.26 4.26")
    polygon(g, "88.09,499.63 120.14,485.66 120.14,471.7 88.09,457.73 88.09,471.7 102.34,478.68 88.09,485.66 88.09,499.63")
    wire(g, "88.09,495.64 63.64,495.69")
    wire(g, "52.12,462.62 27.83,463.21 28.18,346.6 74.42,346.89")
    polygon(g, "89.07,363.55 89.07,330.32 74.95,336.97 74.95,356.9 89.07,363.55")
    box(g, 79.35, 335.57, 7.79, 22.73, 'white', 0)
    wire(g, "120.14,478.68 138.13,478.33 138.01,352.4 87.97,352.4")
    polygon(g, "214.21,349.4 251.95,349.4 280.25,376.67 280.25,413.04 251.95,440.31 214.21,440.31 185.9,413.04 185.9,376.67 214.21,349.4")
    wire(g, "88.09,462.42 67.3,462.43")
    box(g, 52.66, 443.72, 14.12, 37.43)
    box(g, 25.89, 269.55, 112.24, 49.89)
    wire(g, "82.01,319.97 82.01,333.06")
    wire(g, "138.66,294.79 179.48,294.79")
    wire(g, "233.08,317.38 233.08,348.87")
    wire(g, "185.37,394.85 127.72,394.85")
    wire(g, "286.68,294.79 346.45,294.79")
    wire(g, "390.42,498.39 325.83,498.39 325.83,296.38")
    oval(g, 325.55, 294.92, 1.7, 1.7, 'ink')

def buddy_tree(parent, levels, heights):
    """A binary buddy allocator with one pair of children per internal node."""
    g = group(parent, "buddy-allocation-tree")
    for row, children in enumerate(levels[1:], start=1):
        for col, child in enumerate(children):
            parent_x = levels[row - 1][col // 2]
            wire(g, f"{parent_x},{heights[row - 1]} {child},{heights[row]}")
    for height, level in zip(heights, levels):
        for x in level:
            oval(g, x, height, 3.54, 3.24)


def dynamic_addressing(g):
    box(g, 346.45, 270.29, 352.79, 170.02, 'blue')
    box(g, 355.44, 347.05, 172.36, 32.28)
    box(g, 355.44, 388.14, 172.36, 44.23)
    for col in range(10):
        box(g, 367.14 + col * 14.79, 409.34, 14.79, 18.92)
    box(g, 531.9, 341.56, 162.32, 92.03)
    box(g, 576.69, 366.36, 93.7, 40.27)
    box(g, 571.9, 372.09, 93.7, 40.27)
    box(g, 566.82, 377.54, 93.7, 40.27)
    box(g, 561.35, 382.65, 93.7, 40.27)
    box(g, 555.72, 387.58, 93.7, 40.27)
    buddy_tree(g, ((602.79,), (580.92, 624.04), (570.53, 592.04, 613.54, 635.05),
                   (564.42, 576.64, 585.92, 598.15, 607.43, 619.65, 628.94, 641.16)),
              (394.46, 400.62, 409.52, 419.25))
    box(g, 357.63, 311.21, 333.09, 23.24)

def control_routes(g):
    wire(g, "87.75,341.93 169.88,341.56 169.88,309.21 180.01,309.06")
    wire(g, "280.79,394.85 295.8,394.85 295.8,280.4 286.14,280.4")
    wire(g, "521.66,454.84 521.66,448.9 338.13,448.9 338.13,322.83 357.1,322.83")
    wire(g, "531.29,410.71 528.33,410.69")
    wire(g, "441.62,387.61 441.62,379.86")
    wire(g, "694.75,387.57 708.26,387.57 708.26,229.15 1642.58,229.15")
    box(g, 950, 172.66, 471.1, 38.21)
    wire(g, "1421.63,190.64 1450.34,190.51")
    oval(g, 1451.83, 190.5, 1.64, 1.64, 'ink')

def input_multiplexers(g):
    polygon(g, "751.46,356.95 751.46,420.57 765.58,407.84 765.58,369.68 751.46,356.95")
    wire(g, "766.11,388.48 775.13,388.16")
    wire(g, "758.57,316.38 758.54,362.61")
    polygon(g, "1031.24,362.27 1031.24,420.57 1045.36,408.91 1045.36,373.93 1031.24,362.27")
    wire(g, "1045.89,391.71 1055.75,392.1")
    wire(g, "1039.53,316.38 1038.69,367.73")

def operand_buses(g):
    wire(g, "1088.73,469.66 1665.7,469.83")
    wire(g, "1088.73,476.09 1681.63,476.66")
    wire(g, "1088.73,482.53 1698.14,483.21")
    wire(g, "1088.73,488.97 1714.65,489.77")
    wire(g, "1088.73,469.66 727.23,469.66 727.23,365.21 751.46,365.21")
    wire(g, "1088.73,476.09 731.91,476.09 731.91,377.85 751.46,377.85")
    wire(g, "1088.73,482.53 737.3,482.53 737.3,388.69 751.46,388.69")
    wire(g, "1088.73,488.97 746.77,488.97 746.77,412.16 751.46,412.16")
    wire(g, "1030.37,370.63 1001.48,370.63 1001.48,468.61")
    oval(g, 1001.41, 470.1, 1.66, 1.66, 'ink')
    wire(g, "1030.53,382.67 1006.15,382.67 1006.15,454.06 1006.23,474.89")
    oval(g, 1006.24, 476.38, 1.64, 1.64, 'ink')
    wire(g, "1011.45,481.61 1011.54,443.82 1011.54,392.9 1031.02,392.9")
    oval(g, 1011.45, 483.1, 1.64, 1.64, 'ink')
    wire(g, "1017.22,487.67 1017.29,461.89 1017.29,401.93 1031.24,401.93")
    oval(g, 1017.22, 489.16, 1.64, 1.64, 'ink')
    wire(g, "874.4,462.86 874.72,487.48")
    oval(g, 874.74, 488.97, 1.64, 1.64, 'ink')

def execution_stage(root, index):
    stage = group(root, f"execution-stage-{LAYOUT['stage_names'][index]}", LAYOUT["stage_offsets"][index])
    g = group(stage, f"scratchpad-{index}")
    if index == 1:
        wire(g, "947.09,410.52 981.40,410.52 981.40,520.73")
        wire(g, "945.31,419.09 974.54,419.09 974.54,512.64 948.39,512.64 948.39,520.15")
    else:
        wire(g, "947.09,410.52 979.82,410.52 979.82,521.3")
        wire(g, "936.95,420.15 940.68,420.15 974.93,420.16 974.93,513.22 946.81,513.22 946.81,520.73")
    wire(g, "882.24,363.32 882.24,384.4")
    box(g, 834.15, 373.63, 112.41, 73.78)
    box(g, 829.24, 378.4, 112.41, 73.78)
    box(g, 824.01, 383.26, 112.41, 73.78)
    box(g, 817.92, 388.54, 112.01, 73.78)
    polygon(g, "919.73,349.19 844.75,349.19 859.74,362.79 904.73,362.79 919.73,349.19")
    g = group(stage, f"queue-manager-{index}")
    box(g, 820.53, 240.81, 133.32, 80.73, 'blue')
    for row in range(3):
        for col in range(5):
            box(g, 826.06 + col * 13.13, 270.29 + row * 14.80, 13.13, 14.80)
    box(g, 909.23, 270.29, 39.72, 38.27, 'white', 0.77)
    box(g, 906.45, 272.97, 39.72, 38.27, 'white', 0.77)
    box(g, 903.89, 275.71, 39.72, 38.27, 'white', 0.77)
    curve(g, "M923.74,294.85 L917.48,279.92 C921.59,278.32 926.19,278.36 930.27,280.03 L923.74,294.85 Z", 'white', 0.77)
    curve(g, "M923.74,294.85 L929.29,280.67 C933.05,282.14 936.07,285.05 937.69,288.74 L923.74,294.85 Z", 'white', 0.77)
    curve(g, "M923.74,294.85 L939.24,288.82 C940.89,292.78 940.85,297.21 939.12,301.14 L923.74,294.85 Z", 'white', 0.77)
    curve(g, "M923.74,294.85 L937.58,301.19 C935.9,304.86 932.82,307.71 929.04,309.12 L923.74,294.85 Z", 'white', 0.77)
    curve(g, "M923.74,294.85 L930,309.78 C925.89,311.38 921.29,311.34 917.21,309.67 L923.74,294.85 Z", 'white', 0.77)
    curve(g, "M923.74,294.85 L916.63,310.36 C912.51,308.48 909.31,305.03 907.74,300.79 L923.74,294.85 Z", 'white', 0.77)
    curve(g, "M923.74,294.85 L908.25,300.88 C906.59,296.92 906.63,292.49 908.36,288.56 L923.74,294.85 Z", 'white', 0.77)
    curve(g, "M923.74,294.85 L909.91,288.5 C911.59,284.83 914.66,281.98 918.45,280.58 L923.74,294.85 Z", 'white', 0.77)
    oval(g, 923.74, 294.85, 10.17, 9.8, 'white', 0.77)
    g = group(stage, f"operand-selection-and-alu-{index}")
    wire(g, "847.33,357.74 854.09,357.74")
    wire(g, "882.51,348.86 882.51,321.55")
    wire(g, "882.57,348.92 882.57,321.61")
    wire(g, "909.29,348.85 909.29,344.79 972.91,344.79 972.91,387.17")
    polygon(g, "956.23,521.3 927.18,521.3 932.99,529.62 950.42,529.62 956.23,521.3")
    polygon(g, "991.12,521.4 962.07,521.4 967.88,529.72 985.31,529.72 991.12,521.4")
    wire(g, "941.7,530.16 941.7,537.34")
    wire(g, "976.59,530.25 976.59,537.34")
    polygon(g, "934.47,537.86 952,548.95 969.52,548.95 987.05,537.86 969.52,537.86 960.76,542.79 952,537.86 934.47,537.86", 'white', 1.15)
    wire(g, "875.71,498.46 863.66,498.46")
    wire(g, "874.73,507.98 851.93,508.09")
    polygon(g, "866.56,495.78 791.58,495.78 806.57,509.42 851.56,509.42 866.56,495.78")
    wire(g, "853.89,495.78 853.89,490.97")
    oval(g, 853.89, 489.48, 1.64, 1.64, 'ink')
    wire(g, "837.38,495.78 837.38,484.31")
    oval(g, 837.38, 482.82, 1.64, 1.64, 'ink')
    wire(g, "820.87,478.15 820.87,495.78")
    oval(g, 820.87, 476.66, 1.64, 1.64, 'ink')
    wire(g, "804.94,471.23 804.94,495.78")
    oval(g, 804.94, 469.74, 1.64, 1.64, 'ink')
    polygon(g, "971.64,495.78 896.66,495.78 911.66,509.42 956.65,509.42 971.64,495.78")
    wire(g, "958.97,495.78 958.97,490.97")
    oval(g, 958.97, 489.48, 1.64, 1.64, 'ink')
    wire(g, "942.46,495.78 942.46,484.31")
    oval(g, 942.46, 482.82, 1.64, 1.64, 'ink')
    wire(g, "925.95,478.15 925.95,495.78")
    oval(g, 925.95, 476.66, 1.64, 1.64, 'ink')
    wire(g, "910.02,471.23 910.02,495.78")
    oval(g, 910.02, 469.74, 1.64, 1.64, 'ink')
    wire(g, "934.28,509.95 934.47,520.5")
    wire(g, "968.71,520.73 968.71,516.95 935.33,516.95")
    oval(g, 933.94, 517.49, 1.7, 1.7, 'ink')

def first_stage_feedback(g):
    wire(g, "960.76,549.53 960.76,554.19 741.7,554.19 741.7,398.32 751.46,398.32")
    wire(g, "829.1,509.95 829.27,552.7")
    oval(g, 829.28, 554.19, 1.64, 1.64, 'ink')

def allocation_route(g):
    wire(g, "441.53,346.51 441.51,341.56 523.92,341.56 524.01,334.98")

def second_stage_feedback(g):
    wire(g, "1240.25,549.53 1240.25,554.19 1023.09,554.19 1023.09,410.36 1029.77,410.36")
    wire(g, "1108.65,509.95 1109.15,552.7")
    oval(g, 1109.17, 554.19, 1.64, 1.64, 'ink')

def remaining_input_ports(g):
    polygon(g, "1309.17,361.91 1309.17,418.71 1323.28,407.35 1323.28,373.27 1309.17,361.91")
    wire(g, "1323.81,390.24 1335.57,390.13")
    wire(g, "1316.38,316.38 1316.27,366.95")
    wire(g, "1306.81,366.38 1279.4,366.38 1279.4,466.75")
    oval(g, 1279.33, 468.24, 1.66, 1.66, 'ink')
    wire(g, "1307.24,378.22 1284.07,378.22 1284.07,452.21 1284.15,473.03")
    oval(g, 1284.16, 474.52, 1.64, 1.64, 'ink')
    wire(g, "1289.37,479.75 1289.46,441.96 1289.46,388.54 1308.5,388.54")
    oval(g, 1289.37, 481.24, 1.64, 1.64, 'ink')
    wire(g, "1295.14,485.81 1295.21,460.03 1295.21,399.64 1308.47,399.64")
    oval(g, 1295.14, 487.3, 1.64, 1.64, 'ink')
    box(g, 1540.34, 190.69, 11.3, 218.74)
    polygon(g, "1542.29,409.43 1545.99,376.42 1549.69,409.43 1542.29,409.43")
    wire(g, "1546.16,13.47 1546.51,726.65", dash="4.26 4.26")
    polygon(g, "1513.94,364.4 1513.94,418.71 1528.05,407.85 1528.05,375.26 1513.94,364.4")
    wire(g, "1528.59,391 1540.34,390.13")
    wire(g, "1521.13,316.38 1521.04,369.19")
    wire(g, "1512.01,372.02 1484.17,372.02 1484.17,466.75")
    oval(g, 1484.1, 468.24, 1.66, 1.66, 'ink')
    wire(g, "1512.01,381.04 1488.85,381.04 1488.85,452.21 1488.93,473.03")
    oval(g, 1488.93, 474.52, 1.64, 1.64, 'ink')
    wire(g, "1494.15,479.75 1494.23,441.96 1494.23,391.18 1513.24,391.18")
    oval(g, 1494.14, 481.24, 1.64, 1.64, 'ink')
    wire(g, "1499.92,485.81 1499.98,460.03 1499.98,400.77 1513.55,400.77")
    oval(g, 1499.91, 487.3, 1.64, 1.64, 'ink')

def last_stage_feedback(g):
    wire(g, "1716.44,549.53 1716.44,554.19 1504.29,554.19 1504.29,409.78 1513.24,409.78")
    wire(g, "1584.92,509.95 1585.91,552.7")
    oval(g, 1585.95, 554.19, 1.65, 1.65, 'ink')

def global_control_buses(g):
    wire(g, "1642.59,230.65 1642.64,240.28")
    oval(g, 1642.58, 229.15, 1.64, 1.64, 'ink')
    wire(g, "1166.57,230.65 1166.59,240.28")
    oval(g, 1166.56, 229.15, 1.64, 1.64, 'ink')
    wire(g, "886.79,230.65 886.87,240.28")
    oval(g, 886.78, 229.15, 1.64, 1.64, 'ink')
    curve(g, "M691.25,322.83 L705.6,322.83 C705.6,320.17 710.92,320.17 710.92,322.83 L724.15,322.83 L724.15,231.82 C721.49,231.82 721.49,226.49 724.15,226.49 L724.15,195.07 L724.41,195.07 L724.41,191.76 L778.2,191.76 C778.2,189.1 783.52,189.1 783.52,191.76 L949.47,191.76", 'none')
    curve(g, "M1609.89,346.91 L1609.5,328.68 L1548.98,328.8 C1548.98,326.14 1543.65,326.15 1543.65,328.81 L1523.77,328.85 C1523.77,326.18 1518.44,326.19 1518.45,328.86 L1342.82,329.2 C1342.82,326.53 1337.49,326.54 1337.5,329.21 L1319.02,329.24 C1319.01,326.58 1313.69,326.59 1313.69,329.25 L1164.73,329.54 C1164.72,326.88 1159.33,326.89 1159.34,329.55 L1064.44,329.73 C1064.43,327.07 1059.11,327.08 1059.11,329.74 L1041.98,329.78 C1041.97,327.11 1036.64,327.12 1036.65,329.79 L885.23,330.08 C885.23,327.41 879.84,327.42 879.84,330.09 L800.88,330.24 L801.83,230.65", 'none')
    oval(g, 801.84, 229.15, 1.64, 1.64, 'ink')
    oval(g, 1609.92, 348.4, 1.65, 1.65, 'ink')
    wire(g, "1378.4,548.95 1378.4,554.65 1302.51,554.65 1302.51,409.83 1309.18,409.83")
    curve(g, "M654.39,498.39 L716.42,498.39 L716.42,336.49 L755.89,336.49 C755.89,333.83 761.22,333.83 761.22,336.49 L778.12,336.49 C778.12,333.83 783.45,333.83 783.45,336.49 L879.84,336.49 C879.84,333.83 885.23,333.83 885.23,336.49 L1036.54,336.49 C1036.54,333.83 1041.87,333.83 1041.87,336.49 L1059.15,336.49 C1059.15,333.83 1064.48,333.83 1064.48,336.49 L1159.34,336.49 C1159.34,333.83 1164.73,333.83 1164.73,336.49 L1313.67,336.49 C1313.67,333.83 1319,333.83 1319,336.49 L1337.49,336.49 C1337.49,333.83 1342.81,333.83 1342.81,336.49 L1518.43,336.49 C1518.43,333.83 1523.76,333.83 1523.76,336.49 L1543.66,336.49 C1543.66,333.83 1548.98,333.83 1548.98,336.49 L1607.01,336.49 C1607.01,333.83 1612.33,333.83 1612.33,336.49 L1623.82,336.49 L1623.82,347.37", 'none')
    oval(g, 1623.82, 348.86, 1.64, 1.64, 'ink')
    oval(g, 652.9, 498.39, 1.64, 1.64, 'ink')
    wire(g, "870.97,337.98 871.14,349.17")
    oval(g, 870.95, 336.49, 1.64, 1.64, 'ink')
    wire(g, "861.34,331.61 861.23,349.17")
    oval(g, 861.35, 330.12, 1.64, 1.64, 'ink')
    wire(g, "1149.43,337.67 1149.41,348.86")
    oval(g, 1149.43, 336.18, 1.64, 1.64, 'ink')
    wire(g, "1139.4,331.73 1139.5,348.86")
    oval(g, 1139.4, 330.24, 1.64, 1.64, 'ink')
    wire(g, "1153.7,462.86 1153.83,481.11")
    oval(g, 1153.84, 482.61, 1.64, 1.64, 'ink')
    wire(g, "1630.11,462.86 1630.19,468.33")
    oval(g, 1630.21, 469.82, 1.64, 1.64, 'ink')

def captions(g):
    label(g, 296.44, 122.68, 'Queue Q_ID=0', 22.73)
    label(g, 860.27, 133.71, 'Sub-Queue 0', 21.31)
    label(g, 1141.61, 133.71, 'Sub-Queue 1', 21.31)
    label(g, 1584.07, 136.85, 'Sub-Queue 3', 21.31)
    label(g, 1387.38, 136.86, 'Sub-Queue 2', 21.31)
    label(g, 879.16, 159.64, 'Q_ID = 0', 21.31)
    label(g, 1160.5, 159.64, 'Q_ID = 0', 21.31)
    label(g, 1406.28, 162.78, 'Q_ID = 0', 21.31)
    label(g, 1602.96, 162.78, 'Q_ID = 0', 21.31)
    label(g, 18.27, 171.97, '(a) Sub-Queue Parallelism and Queue-Based SIMD Execution', 29.12, True)
    label(g, 1033.01, 200.99, 'Global Interconnect Switch', 27.34, True)
    label(g, 63.22, 289.53, 'Loop', 18.47, True)
    label(g, 752.11, 300.31, 'sel', 12.78, False, False, True)
    label(g, 1033.22, 300.31, 'sel', 12.78, False, False, True)
    label(g, 1309.94, 300.31, 'sel', 12.78, False, False, True)
    label(g, 1514.69, 300.31, 'sel', 12.78, False, False, True)
    label(g, 380.29, 300.83, 'Dynamic Addressing Unit', 27.34, True)
    label(g, 183.29, 301.18, 'Control Logic', 18.47, True)
    label(g, 30.71, 312.25, 'Management', 18.47, True)
    label(g, 451.24, 329.58, 'Packet Transcoder', 19.89)
    label(g, 81.27, 344.8, '0', 7.81, True)
    label(g, 81.27, 354.39, '1', 7.81, True)
    label(g, 534.46, 360.73, 'On-Chip Slice Allocators', 16.34)
    label(g, 357.65, 368.34, 'Queue DRAM Backing Store', 14.92)
    label(g, 191.46, 389.88, 'Instruction', 18.47, True)
    label(g, 40.74, 402.32, 'Instruction', 18.47, True)
    label(g, 372.3, 404.83, 'DRAM Block Allocator', 15.63)
    label(g, 204.22, 412.61, 'Decode', 18.47, True)
    for col, bit in enumerate("0110011101"):
        label(g, 371.30 + 14.79 * col, 423.06, bit, 12.78)
    label(g, 49.47, 425.05, 'Memory', 18.47, True)
    label(g, 1378.21, 426.97, '…', 31.96, True)
    label(g, 54.78, 460.8, 'P', 18.47)
    label(g, 54.64, 476.28, 'C', 18.47)
    label(g, 414.87, 479.52, 'Static Addressing Unit', 23.44, True)
    label(g, 104.89, 484.38, '+', 21.31)
    label(g, 598.72, 498.76, '+', 12.19, True)
    label(g, 55.93, 500.85, '4', 14.92)
    label(g, 598.72, 513.59, '+', 12.19, True)
    label(g, 431.23, 522.95, 'Iterator Table', 19.89)
    label(g, 598.72, 528.43, '+', 12.19, True)
    label(g, 28.01, 548.78, 'Instruction', 25.57, True, True)
    label(g, 175.44, 548.78, 'Instruction', 25.57, True, True)
    label(g, 57.14, 580.03, 'Fetch', 25.57, True, True)
    label(g, 193.11, 580.03, 'Decode', 25.57, True, True)
    label(g, 388.92, 580.97, 'Memory Allocation Stage', 25.57, True, True)
    label(g, 18.27, 619.44, '(b) Morpha Core Microarchitecture', 29.12, True)
    label(g, 18.27, 703.25, '(c) Vector Execution on Morpha Core', 29.12, True)

def stage_labels(root, index):
    g = group(root, f"local-labels-{index}", LAYOUT["stage_offsets"][index])
    label(g, 842.83, 409.1, 'On-Chip', 18.47, True)
    label(g, 831.77, 431.83, 'Scratchpad', 18.47, True)
    label(g, 837.7, 454.56, 'Sub-Bank', 18.47, True)
    label(g, 825.21, 263.19, 'Queue Manager', 18.47, True)
    label(g, 856.81, 280.71, 'T', 8.52)
    label(g, 843.1, 280.71, 'H', 8.52)
    label(g, 868.37, 280.71, 'M', 8.52)
    label(g, 883.19, 280.71, 'S', 8.52)
    label(g, 828.93, 280.71, 'ID', 8.52)
    label(g, 799.61, 361.03, 'Addr_sel', 12.78)
    label(g, 877.48, 502.72, 'sel', 12.78)
    label(g, 876.50, 511.66, 'en', 12.78)
    title_x = (827.78, 1108.98, 1577.25)[index] - LAYOUT["stage_offsets"][index]
    label(g, title_x, 585.28, "Execution Stage " + LAYOUT["stage_names"][index], 25.57, True, True)

def build():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}", stroke=PALETTE["ink"],
                      attrib={"stroke-width": str(LAYOUT["stroke"]), "stroke-linejoin": "round"})
    element(root, "title").text = "Queue-centric SIMD and vector execution on Morpha Core"
    box(root, 0, 0, w, h, sw=0)
    defs = element(root, "defs")
    clip = element(defs, "clipPath", id="figure-crop")
    element(clip, "rect", x=0, y=20, width=w, height=686)
    panel = element(root, "g", clip_path="url(#figure-crop)")
    for component in (instruction_memory, register_boundaries, control_logic, static_addressing,
                      front_end, dynamic_addressing, control_routes, input_multiplexers,
                      operand_buses, allocation_route, remaining_input_ports):
        component(group(panel, component.__name__.replace("_", "-")))
    for index in range(len(LAYOUT["stage_offsets"])):
        execution_stage(panel, index)
        stage_labels(panel, index)
    for component in (first_stage_feedback, second_stage_feedback, last_stage_feedback, global_control_buses):
        component(group(panel, component.__name__.replace("_", "-")))
    data_examples(root)
    headings = group(root, "panel-headings-and-labels")
    box(headings, 18.27, 144.27, 741.66, 35.51, sw=0)
    box(headings, 18.27, 591.74, 451, 35.51, sw=0)
    captions(headings)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)

if __name__ == "__main__":
    build()

