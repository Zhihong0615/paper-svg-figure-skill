"""Generate the editable three-level Hummingbird+ architecture diagram."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000", "white": "#ffffff", "pcb": "#fcfcfc",
    "soc": "#f8f5f9", "architecture": "#f7fafc", "compute": "#dbedf3",
    "storage": "#f1dcda", "memory": "#edeaf1", "control": "#f1f2f1",
    "manager": "#fbebdd", "instruction": "#7e7f7e", "broadcast": "#4aacc5",
    "gather": "#7d639e", "legend_gather": "#ab9ac0", "muted": "#7e7e7e",
}
FONTS = {"label": "Inter", "caption": "Inter"}
LAYOUT = {
    "canvas": (2125, 459), "stroke": 3.16,
    "panels": [(20.1, 581.87, "pcb"), (620.78, 1169.74, "soc"),
               (1210.07, 2088.48, "architecture")],
    "processor_x": (1477.67, 1629.24, 1815.45),
    "ram_rows": (100.48, 154.19, 211.25, 268.32),
}
# Advance widths in em units, measured from the original typesetting.
# Keep the character origins stable when substituting the installed Inter face.
ADVANCE = {
    ' ': 0.22, '(': 0.322, ')': 0.322, ',': 0.239, '-': 0.346, '.': 0.237,
    '/': 0.369, '1': 0.548, '2': 0.568, '3': 0.555, '4': 0.557, '5': 0.545,
    '6': 0.57, '8': 0.548, ':': 0.24, 'A': 0.666, 'B': 0.602, 'C': 0.606,
    'D': 0.709, 'E': 0.544, 'F': 0.53, 'G': 0.689, 'H': 0.69, 'I': 0.28,
    'J': 0.417, 'K': 0.603, 'L': 0.5, 'M': 0.879, 'N': 0.698, 'O': 0.724,
    'P': 0.594, 'S': 0.539, 'T': 0.541, 'U': 0.683, 'V': 0.606, 'W': 0.935,
    'Z': 0.571, 'a': 0.542, 'b': 0.635, 'c': 0.481, 'd': 0.608, 'e': 0.543,
    'f': 0.332, 'g': 0.605, 'h': 0.601, 'i': 0.272, 'k': 0.524, 'l': 0.264,
    'm': 0.901, 'n': 0.605, 'o': 0.599, 'p': 0.617, 'q': 0.595, 'r': 0.364,
    's': 0.424, 't': 0.364, 'u': 0.603, 'v': 0.52, 'w': 0.8, 'x': 0.52,
    'y': 0.522, 'z': 0.477,
}
SLANTED = {
    "Hummingbird+", "LLM Accelerator", "Token Processor 0", "Processor 1",
    "Processor N-1", "Instructions", "Memory Controller", "Global", "Controller",
    "ActBroadcast", "ActGather", "Databus", "WKVBroadcast", "Mem", "Ctrl", "Bus",
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def box(g, x, y, w, h, color="white", outline=True, **attrs):
    return element(g, "rect", x=x, y=y, width=w, height=h, fill=PALETTE.get(color, color),
                   stroke = PALETTE["ink"] if outline else "none", **attrs)


def line(g, points, color="ink", width=None, **attrs):
    return element(g, "polyline", points=" ".join(f"{x}, {y}" for x, y in points),
                   fill = "none", stroke=PALETTE[color], stroke_width=width or LAYOUT["stroke"], **attrs)


def polygon(g, points, fill, outline=False, **attrs):
    return element(g, "polygon", points=" ".join(f"{x}, {y}" for x, y in points),
                   fill = PALETTE[fill], stroke="black" if outline else "none", **attrs)


def label(g, content, x, y, size, last_origin, angle=0, color="ink", role="label"):
    """Typeset from a baseline origin and the measured span to the last letter."""
    offsets = [0.]
    for char in content[:-1]:
        offsets.append(offsets[-1] + ADVANCE.get(char, .55) * size)
    tracking = last_origin / offsets[-1] if offsets[-1] else 1
    stretch = .95
    positions = " ".join(f"{v * tracking / stretch:.2f}" for v in offsets)
    transform = f"translate({x} {y}) rotate({angle}) scale({stretch} .98)"
    if content in SLANTED:
        transform += " skewX(-19)"
    element(g, "text", x=positions, y=0, transform=transform,
            font_family = FONTS[role], font_size=size, fill=PALETTE[color]).text = content


def panel(g, index):
    x, right, fill = LAYOUT["panels"][index]
    # The low-resolution source shadow has seven visible falloff bands.
    for spread, shade in [(19, 251), (16, 243), (13, 229), (10, 209), (7, 188), (4, 171), (1, 160)]:
        left = x + 6 - spread * .32
        top = 30 - spread * .32
        edge = round(right) + spread + (2 if index == 0 else 0)
        bottom = 378 + spread + (2 if index == 0 else 0)
        box(g, left, top, edge - left, bottom - top, f"#{shade:02x}{shade:02x}{shade:02x}", False,
            rx = 3+spread*.65)
    box(g, x, 21.55, right-x, 355.82, fill, False)


def zoom(g, x, top, bottom, end):
    pts = [(x, top), (end, 21.55), (end, 377.37), (x, bottom)]
    polygon(g, pts, "white", opacity=.498)
    for a, b in [(pts[0], pts[1]), (pts[2], pts[3])]:
        line(g, [a, b], width=2.1, stroke_dasharray="1.6 4.75")


def bus(g, x, y, w, h, double=True, fill="white", angle=0, head=None):
    """One or two arrowheads on a half-height bus body, centered at y."""
    d = h/4
    head = head or d
    pts = [(0, -d), (w-head, -d), (w-head, -h/2), (w, 0), (w-head, h/2), (w-head, d), (0, d)]
    if double:
        pts = [(head, -d)]+pts[1:-1]+[(head, d), (head, h/2), (0, 0), (head, -h/2)]
    polygon(g, pts, fill, True, transform=f"translate({x} {y}) rotate({angle})")


def pointer(g, points, angle, color="ink"):
    """Orthogonal wire terminating in a filled triangular arrowhead."""
    x, y=points[-1]
    # The shaft enters the base of the head. Stop before its tip so
    # the round line cap stays entirely within the triangle.
    px, py = points[-2]
    distance = ((x - px) ** 2 + (y - py) ** 2) ** .5
    shaft_end = (x + 7.38 * (px - x) / distance, y + 7.38 * (py - y) / distance)
    line(g, points[:-1] + [shaft_end], color)
    polygon(g, [(0, 0), (-9.22, -9.22), (-9.22, 9.22)], color,
            transform = f"translate({x} {y}) rotate({angle})")


def platform(root):
    g = group(root, "platform")
    panel(g, 0)
    for y in LAYOUT["ram_rows"]:
        box(g, 172.79, y, 74.78, 36.92, "memory")
    box(g, 417.89, 55.16, 128.15, 294.73, "memory")
    box(g, 51.48, 106.03, 96.43, 193.01, "storage")
    for x, y, w, h in [(78.52, 320.67, 263.79, 44.31), (31.77, 35.59, 104, 44.39),
                    (156.04, 29.22, 236.97, 44.31)]:
        box(g, x, y, w, h)
    zoom(g, 400.33, 139.08, 266.64, 623.85)
    box(g, 267.31, 139.08, 132.94, 127.56, "compute")
    for row in [
        ('16Gb', 184.13, 126.45, 21.22, 38.34),
        ('16Gb', 184.13, 182.23, 21.22, 38.34),
        ('16Gb', 184.13, 239.02, 21.22, 38.34),
        ('16Gb', 184.13, 296.51, 21.22, 38.34),
        ('Dp, Eth, JTAG, USB', 108.55, 352.79, 25.36, 195.90),
        ('M.2', 83.70, 182.03, 21.32, 23.24),
        ('128GB', 69.96, 207.39, 21.22, 49.97),
        ('NVME', 72.58, 232.65, 21.22, 46.45),
        ('SSD', 82.48, 257.91, 21.32, 22.71),
        ('Power', 45.10, 65.22, 25.26, 63.71),
        ('xczu2cg/', 281.95, 198.20, 25.26, 93.36),
        ('xczu3eg', 285.68, 228.51, 25.36, 80.19),
        ('8/16/32GB', 480.07, 247.40, 21.22, 89.33, -90),
        ('SODIMM', 505.34, 238.41, 21.22, 65.63, -90),
        ('GPIO', 245.87, 60.98, 25.26, 38.88),
    ]:
        label(g, *row)


def soc(root):
    g = group(root, "system-on-chip")
    panel(g, 1)
    box(g, 643.01, 52.96, 107.41, 294.3, "storage")
    box(g, 1057.58, 52.96, 85.19, 294.3, "storage")
    pointer(g, [(1057.6, 242.33), (1015.77, 242.33)], 180)
    pointer(g, [(1056.36, 313.49), (760.56, 313.49)], 180)
    pointer(g, [(1038.47, 313.49), (1038.47, 267.65), (1015.77, 267.65)], 180)
    bus(g, 1017.96, 120.29, 35.5, 49.46, head=8.9)
    zoom(g, 1008.62, 82.51, 291.77, 1212.22)
    box(g, 801.81, 82.51, 210.77, 209.26, "compute")
    for cy, h in [(108.68, 26.24), (141.92, 26.24), (178.31, 26.24), (213.42, 26.24), (262.69, 15.53)]:
        bus(g, 757.52, cy, 39.96, h)
    for row in [
        ('HP0', 703.72, 110.09, 21.22, 27.25),
        ('HP1', 703.72, 146.26, 21.22, 27.25),
        ('HP2', 703.72, 178.59, 21.32, 27.25),
        ('HP3', 703.72, 216.59, 21.22, 27.25),
        ('MP0', 701.87, 271.05, 21.22, 30.79),
        ('Zynq Ultrascale IP', 679.13, 273.57, 21.22, 158.06, -90),
        ('clk x1', 884.97, 337.33, 21.22, 41.93),
        ('clk x2', 1045.33, 233.66, 21.22, 41.93, -90, "muted"),
        ('64b', 817.48, 271.05, 21.22, 23.72),
        ('Hummingbird+', 833.56, 187.89, 21.32, 135.32),
        ('LLM Accelerator', 831.33, 213.25, 21.22, 145.95),
        ('1x512b', 931.66, 132.01, 21.32, 58.05),
        ('4x128b', 818.19, 132.01, 21.32, 58.05),
        ('Memory Interface', 1098.97, 284.59, 21.22, 158.00, -90),
        ('Generator IP', 1124.23, 259.63, 21.22, 107.03, -90),
    ]:
        label(g, *row)
    line(g, [(833.31, 189.3), (982.77, 189.3)], width=1.05)


def processor(parent, x, i, heading):
    g = group(parent, f"processor-{i}", transform=f"translate({x} 0)")
    box(g, 0, 51.75, 139.63, 258.72)
    label(g, *heading)
    for y, h, color in [(68.49, 59.25, "control"), (148.25, 61.66, "compute"),
                      (231.32, 61.66, "memory")]:
        box(g, 21.56, y, 86.91, h, color)
    for row in [
        ('Act', 51.07, 93.21, 16.67, 19.17),
        ('MMU', 43.15, 113.42, 16.67, 29.30),
        ('GEMV', 42.57, 174.65, 16.67, 35.33),
        ('Engine', 38.94, 194.86, 16.67, 43.86),
        ('Scalar', 42.57, 256.80, 16.67, 39.31),
        ('Engine', 38.94, 277.01, 16.67, 43.86),
    ]:
        label(g, *row)
    for y in (146.33, 228):
        pointer(g, [(61.43, y-17.38), (61.43, y)], 90)
    pointer(g, [(108.5, 262.83), (127.06, 262.83), (127.06, 96.81), (112.08, 96.81)], 180)


def architecture(root):
    g = group(root, "accelerator-architecture")
    panel(g, 2)
    headings = [
        ('Token Processor 0', 2.36, 44.81, 16.67, 128.19),
        ('Processor 1', 27.62, 44.81, 16.67, 77.73),
        ('Processor N-1', 15.92, 44.81, 16.67, 95.28),
    ]
    for i, (x, heading) in enumerate(zip(LAYOUT["processor_x"], headings)):
        processor(g, x, i, heading)
    for y in [111, 117.5, 124, 131, 137.5, 143.4, 232, 238.5, 245, 251.5, 258, 264.5]:
        element(g, "circle", cx=1791.5, cy=y, r=1.35)
    wires = group(g, "processor-buses")
    for x, y, w in [(1450, 177.19, 44.34), (1586.3, 179.61, 57.88), (1738, 179.61, 93.7)]:
        bus(wires, x, y, w, 21.5, False, "storage")
    for path, c in [([(1351.87, 331.65), (1351.87, 362.51), (1933.55, 362.51)], "instruction"),
                   ([(1569.54, 294), (1569.54, 331.58), (1913.25, 331.58)], "broadcast"),
                   ([(1434.39, 348.46), (1913.04, 348.46)], "gather")]:
        line(wires, path, c)
    for color, x, y0, y in [("instruction", 1601.79, 362.51, 313.49), ("instruction", 1749.86, 362.51, 313.49),
            ("instruction", 1933.55, 362.51, 315.17), ("broadcast", 1913.25, 331.58, 294.9),
            ("broadcast", 1721.69, 331.58, 296.06), ("gather", 1533.41, 348.46, 294.28),
            ("gather", 1434.39, 348.46, 238.88), ("gather", 1515.86, 294, 347.09),
            ("gather", 1688.89, 292.98, 347.09), ("gather", 1886.98, 292.98, 348.12)]:
        pointer(wires, [(x, y0), (x, y)], 90 if y>y0 else -90, color)
    g = group(g, "controllers-and-legend")
    box(g, 1277.14, 39.69, 173.05, 195.4)
    for y, h in [(71.05, 28.95), (114.47, 48.49), (176.95, 48.49)]:
        box(g, 1293.86, y, 139.63, h, "manager")
    box(g, 1277.14, 272.33, 139.63, 59.25, "control")
    bus(g, 1322.74, 238.71, 28.94, 21.34, angle=90)
    for top, h in [(83.5, 39.35), (133.19, 19.8), (156.62, 19.79), (180.74, 19.79),
                  (207.03, 19.79), (300.61, 19.79)]:
        bus(g, 1222.37, top+h/2, 44.62, h)
    for y, c in [(84.15, "instruction"), (119.13, "broadcast"), (176.74, "legend_gather")]:
        line(g, [(1970.81, y), (2044.78, y)], c)
    bus(g, 1966.72, 240.14, 84.71, 21.51, False, "storage")
    for row in [
        ('Instructions', 1966.85, 105.24, 16.67, 83.28),
        ('Memory Controller', 1294.70, 60.07, 16.67, 138.28),
        ('Global', 1319.96, 298.63, 16.67, 45.40),
        ('Controller', 1306.44, 318.84, 16.67, 70.62),
        ('Meta Data', 1324.63, 134.84, 16.67, 69.66),
        ('Manager', 1329.85, 155.05, 16.67, 62.10),
        ('ActOffload', 1322.78, 197.29, 16.67, 72.16),
        ('Manager', 1329.85, 217.49, 16.67, 62.10),
        ('WKV Fifo', 1329.68, 92.10, 16.77, 58.57),
        ('ActBroadcast', 1966.64, 145.55, 16.77, 94.89),
        ('Databus', 1966.64, 165.86, 16.67, 56.50),
        ('ActGather', 1966.64, 199.91, 16.67, 71.12),
        ('Databus', 1966.64, 220.22, 16.67, 56.50),
        ('Mem', 1223.67, 51.18, 16.67, 23.69),
        ('Bus', 1229.44, 71.39, 16.67, 20.17),
        ('Ctrl', 1230.83, 271.76, 16.67, 22.72),
        ('Bus', 1230.66, 291.96, 16.67, 20.17),
        ('WKVBroadcast', 1966.13, 273.98, 16.67, 105.47),
        ('Databus', 1966.13, 294.19, 16.77, 56.53),
    ]:
        label(g, *row)


def main():
    w, h=LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                    viewBox = f"0 0 {w} {h}", attrib={"stroke-width":str(LAYOUT["stroke"]),
                    "stroke-linejoin":"round", "stroke-linecap":"round"})
    box(root, 0, 0, w, h, outline=False)
    platform(root)
    soc(root)
    architecture(root)
    captions = group(root, "panel-captions")
    for row in [
        ('(A) Platform Level: PCB Overview', 94.61, 433.42, 25.26, 355.45),
        ('(B) SoC Level: FPGA System', 740.26, 433.42, 25.26, 287.37),
        ('(B) Accelerator Level: Architecture Organization', 1362.02, 433.42, 25.26, 528.08),
    ]:
        label(captions, *row, role="caption")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
