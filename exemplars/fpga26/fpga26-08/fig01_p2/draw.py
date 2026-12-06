"""Draw the four stages of the memory-dependency example in figure coordinates."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", keyword="#0000FF", comment="#218C21",
               queue="#44E6CA", controller="#808080", extra="#FF0000")
FONTS = {'mono': 'Liberation Mono', 'dejavu_mono': 'DejaVu Sans Mono', 'serif': 'Liberation Serif', 'roman': 'Nimbus Roman', 'dejavu_serif': 'DejaVu Serif', 'sans': 'DejaVu Sans'}
LAYOUT = dict(width=2090, height=511, code_x=18.9, pitch=17.435, code_y=39.73,
              leading=45.662, rx=45.28, ry=25.03, graph_offset=(487.74, 99.22),
              caption_baseline=483.07)
CODE = [
    "a = 0, mid = N / 2;",
    "b = x[0];            // load  1",
    "for (i = 2; i < mid; i++) {",
    "  x[i - 1] = 5;      // store 1",
    "  a = x[i + 1];      // load  2",
    "  x[i - 2] = a + b;} // store 2",
    "for (j = mid; j < N - 1; j++) {",
    "  c = x[j - 1];      // load  3",
    "  x[j] = a + c;}     // store 3",
]
NODES = {"store 1": (794.05, 60.09), "store 2": (929.05, 60.09),
         "load 2": (710.86, 141.09), "load 1": (1012.91, 141.09),
         "store 3": (794.05, 222.09), "load 3": (929.05, 222.09)}
# Endpoints are trimmed to the ellipse rims. The third field marks
# dependences satisfied automatically by dataflow in panel (c).
EDGES = [
    ((727,115.23), (761.42,80.67), False),
    ((839.4,60.1), (879.89,60.1), False),
    ((839.4,222.1), (879.89,222.1), False),
    ((727,165.85), (761.42,200.39), True),
    ((757.41,142.95), (913.58,87.1), True),
    ((994.64,115.22), (960.06,80.68), True),
]
EXTRA_EDGES = [
    ((1905.62,317.0), (1859.49,317.0)),
    ((1792.9,331.62), (1756.1,367.4)),
    ((1777.15,385.62), (1924.45,331.2)),
    ((1943.65,334.04), (1777.22,395.04)),
]
CAPTIONS = [
    ("(a) Example code", 176.65),
    ("(b) Initial", 790.27),
    ("(c) Advanced analysis", 1193.53),
    ("(d) Edges considered by LSQ 1", 1626.89),
]

# Cubic control points for the three advanced-analysis components and
# the enlarged queue. Each boundary is an independently editable path.
LSQ1 = (
    "M 1293.62 110.32"
    " C 1330.23 107.58 1391.52 107.58 1425.78 111.19"
    " C 1460.04 114.81 1471.77 126.54 1475.39 138.3"
    " C 1479 150.06 1479 166.35 1475.42 177.63"
    " C 1471.83 188.91 1460.21 199.09 1437.16 199.63"
    " C 1414.1 200.17 1375.16 194.98 1349.99 194.84"
    " C 1324.81 194.69 1306.32 202.66 1293.54 214.9"
    " C 1280.77 227.16 1266.62 246.75 1253.86 258.86"
    " C 1241.1 270.97 1222.69 278.47 1204.04 278.52"
    " C 1185.4 278.58 1159.48 274.07 1145.31 268.45"
    " C 1131.14 262.83 1127.22 251.92 1142.83 228.94"
    " C 1158.44 205.95 1192.07 166.7 1214.86 144.34"
    " C 1237.65 121.97 1257.01 113.07 1293.62 110.32"
    " Z"
)
LSQ2 = (
    "M 1389.94 360.7"
    " C 1342.13 362.58 1267.13 364.45 1237.13 346.7"
    " C 1207.13 328.94 1222.13 291.55 1244 281.24"
    " C 1265.88 270.93 1294.63 287.69 1335.88 288.63"
    " C 1377.13 289.56 1430.88 274.67 1456.82 283.12"
    " C 1482.75 291.55 1480.88 323.31 1469.63 340.14"
    " C 1458.38 356.95 1437.75 358.83 1389.94 360.7"
    " Z"
)
MC = (
    "M 1449 234.51"
    " C 1454.63 222.33 1469.63 211.08 1491.19 205.45"
    " C 1512.75 199.83 1540.88 199.83 1556.82 203.58"
    " C 1572.75 207.33 1576.5 214.83 1574.63 227.01"
    " C 1572.75 239.2 1565.25 256.08 1543.69 264.51"
    " C 1522.13 272.95 1486.5 272.95 1466.82 266.39"
    " C 1447.13 259.83 1443.38 246.7 1449 234.51"
    " Z"
)
DETAIL = (
    "M 1823.14 256.91"
    " C 1861.63 254.17 1926.67 254.17 1962.43 257.76"
    " C 1998.19 261.36 2008.7 273.02 2010.93 286.23"
    " C 2013.16 299.44 2011.15 318.65 2006.16 332.08"
    " C 2001.17 345.51 1988.24 357.9 1970.5 362.58"
    " C 1952.77 367.25 1925.29 368.96 1904.78 371.82"
    " C 1884.28 374.68 1862.36 381.17 1844.84 389.27"
    " C 1827.32 397.35 1805.8 409.52 1788.33 416.74"
    " C 1770.86 423.96 1749.11 427.63 1729.98 426.51"
    " C 1710.86 425.38 1686.01 420.87 1672.39 415.22"
    " C 1658.76 409.56 1654.86 398.57 1670.47 375.55"
    " C 1686.08 352.53 1719.72 313.29 1742.5 290.93"
    " C 1765.3 268.56 1784.66 259.66 1823.14 256.91"
    " Z"
)


# Optical bearings and scales for matching the printed type with installed fonts.
# Each tuple gives family, horizontal offset, baseline offset, x scale, y scale.
TYPE_METRICS = {
    'code': {
        '(': ('mono', 0.0, -1.454, 1.0, 0.868),
        ')': ('mono', -2.843, -1.05, 1.163, 0.885),
        '+': ('dejavu_mono', 1.158, -1.917, 0.894, 0.899),
        ',': ('dejavu_mono', -0.89, 1.325, 1.038, 0.981),
        '-': ('mono', -3.505, -2.525, 1.481, 0.942),
        '/': ('mono', -0.05, 0.808, 0.889, 1.034),
        '0': ('mono', 0.754, -0.262, 0.897, 1.026),
        '1': ('dejavu_mono', 2.795, 0.084, 0.594, 0.954),
        '2': ('dejavu_mono', 0.79, -0.046, 0.923, 0.94),
        '3': ('dejavu_mono', 1.422, -0.404, 0.79, 0.928),
        '5': ('mono', 0.947, 0.275, 0.89, 1.058),
        ';': ('dejavu_mono', 0.49, 1.028, 0.885, 1.01),
        '<': ('mono', 1.138, 0.746, 0.897, 1.137),
        '=': ('mono', 0.28, -0.95, 0.923, 0.923),
        'N': ('mono', -0.602, -0.25, 1.019, 1.0),
        '[': ('mono', -0.985, -2.712, 0.983, 0.894),
        ']': ('mono', -0.325, -2.712, 1.096, 0.894),
        'a': ('dejavu_mono', 0.308, 0.062, 0.935, 0.911),
        'b': ('dejavu_mono', -0.625, -0.362, 0.985, 0.933),
        'c': ('dejavu_mono', -0.383, -0.435, 0.928, 0.904),
        'd': ('dejavu_mono', -0.873, 0.05, 0.999, 0.923),
        'e': ('dejavu_mono', -0.545, -0.097, 0.903, 0.921),
        'f': ('mono', 0.5, 0.608, 1.0, 1.012),
        'i': ('mono', 1.464, -0.093, 0.741, 0.977),
        'j': ('mono', 0.91, 0.063, 0.923, 0.952),
        'l': ('mono', 0.909, -0.042, 0.916, 1.05),
        'm': ('mono', 0.685, 0.03, 0.978, 0.962),
        'o': ('mono', -0.002, -0.169, 0.971, 0.94),
        'r': ('dejavu_mono', -2.145, 0.204, 1.017, 0.94),
        's': ('mono', 1.244, 0.03, 0.935, 0.976),
        't': ('dejavu_mono', 0.908, 0.074, 0.894, 0.939),
        'x': ('dejavu_mono', 0.33, -0.278, 0.889, 0.942),
        '{': ('mono', -1.315, -0.588, 0.978, 0.935),
        '}': ('mono', 0.461, -0.676, 0.975, 0.94),
    },
    'caption': {
        '(': ('roman', -0.167, 1.022, 1.026, 1.088),
        ')': ('roman', -1.4, 1.137, 1.118, 1.098),
        '1': ('dejavu_serif', 1.185, -0.025, 0.742, 0.803),
        'A': ('serif', 1.778, -0.181, 0.917, 0.974),
        'E': ('serif', 0.425, 0.0, 0.892, 1.0),
        'I': ('serif', -0.415, 0.0, 1.015, 1.0),
        'L': ('roman', 0.49, -0.19, 0.943, 0.957),
        'Q': ('roman', 0.2, 0.62, 0.941, 0.989),
        'S': ('roman', 0.203, -0.408, 0.873, 0.932),
        'a': ('roman', 0.595, -0.233, 0.928, 0.915),
        'b': ('serif', 0.375, -0.187, 0.955, 0.962),
        'c': ('roman', 0.515, -0.255, 0.953, 0.924),
        'd': ('serif', 0.19, -0.29, 0.972, 0.958),
        'e': ('roman', 0.275, -0.409, 1.044, 0.911),
        'g': ('serif', -0.25, 0.322, 1.0, 0.985),
        'i': ('serif', 0.63, -0.145, 1.034, 0.955),
        'l': ('serif', 0.84, -0.175, 1.004, 0.985),
        'm': ('roman', 0.61, -0.181, 1.059, 0.931),
        'n': ('dejavu_serif', 0.15, 0.048, 0.848, 0.826),
        'o': ('roman', 0.235, -0.255, 1.076, 0.924),
        'p': ('roman', 0.46, 0.642, 1.004, 0.991),
        'r': ('roman', 0.33, -0.429, 0.97, 0.898),
        's': ('dejavu_serif', 1.34, -0.199, 0.636, 0.826),
        't': ('roman', 0.37, 0.063, 0.966, 0.962),
        'v': ('serif', 0.72, -0.067, 0.939, 0.951),
        'x': ('serif', 0.489, -0.004, 1.082, 0.956),
        'y': ('serif', 0.3, 0.487, 1.064, 0.988),
    },
    'node': {
        '1': ('dejavu_mono', -0.626, -0.19, 1.08, 0.913),
        '2': ('dejavu_mono', 0.307, -0.329, 0.944, 0.943),
        '3': ('dejavu_mono', 0.375, -0.1, 0.909, 0.939),
        'a': ('dejavu_mono', 0.185, -0.259, 0.966, 0.965),
        'd': ('dejavu_mono', 0.12, -0.554, 1.0, 0.947),
        'e': ('dejavu_mono', 0.065, 0.009, 0.977, 0.958),
        'l': ('mono', -0.221, -0.142, 1.041, 1.041),
        'o': ('dejavu_mono', -0.273, -0.308, 1.072, 0.947),
        'r': ('dejavu_mono', -1.371, 0.062, 1.046, 0.947),
        's': ('dejavu_mono', 0.0, 0.117, 1.0, 0.977),
        't': ('dejavu_mono', -0.867, 0.103, 1.113, 0.985),
    },
    'region': {
        '1': ('sans', 0.62, -0.236, 0.896, 0.924),
        '2': ('sans', 0.167, 0.25, 1.014, 1.0),
        'C': ('sans', 0.12, 0.018, 1.0, 0.993),
        'L': ('sans', 0.0, 0.0, 1.0, 1.0),
        'M': ('sans', 0.118, -0.534, 0.958, 0.955),
        'Q': ('sans', -0.06, 0.154, 1.0, 1.024),
        'S': ('sans', -0.055, 0.0, 1.083, 1.0),
    },
}

PRINTED_OFFSETS = {
    '(a) Example code': (0.0, 10.06, 26.86, 37.32, 45.62, 65.85, 84.48, 101.28, 131.33, 150.63, 161.42, 177.66, 185.96, 201.11, 219.64, 238.27),
    '(b) Initial': (0.0, 10.86, 28.86, 39.32, 47.63, 59.81, 80.27, 90.96, 102.85, 113.54, 130.35),
    '(c) Advanced analysis': (0.0, 9.9, 25.04, 35.5, 43.8, 67.98, 86.61, 104.17, 120.98, 141.43, 156.58, 173.05, 191.68, 199.98, 216.78, 237.24, 254.04, 264.84, 283.37, 297.55, 308.24),
    '(d) Edges considered by LSQ 1': (0.0, 9.89, 28.52, 38.98, 47.29, 67.51, 86.14, 103.44, 119.68, 133.86, 142.16, 157.31, 175.6, 196.06, 210.24, 220.93, 239.56, 255.8, 269.75, 286.22, 304.85, 313.15, 331.15, 349.68, 357.98, 377.14, 393.88, 418.12, 426.43),
    'MC': (0.0, 15.18),
    'LSQ 1': (0.0, 10.03, 22.34, 36.51, 42.84),
    'LSQ 2': (0.0, 10.02, 22.34, 36.5, 42.84),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def label(parent, value, x, y, family, size, **attrs):
    default_font = {"code": "mono", "node": "dejavu_mono", "region": "sans", "caption": "serif"}[family]
    offsets = PRINTED_OFFSETS.get(value)
    if offsets is None and family in ("region", "caption"):
        text = element(parent, "text", x=x, y=y, font_family=FONTS[default_font], font_size=size, **attrs)
        text.text = value
        return text
    if offsets is None:
        offsets = [i * 9.9 for i in range(len(value))]

    run = element(parent, "g", **{"aria-label": value})
    for char, advance in zip(value, offsets):
        if char.isspace():
            continue
        font, dx, dy, sx, sy = TYPE_METRICS[family].get(char, (default_font, 0, 0, 1, 1))
        glyph = element(run, "text", transform=f"translate({x+advance+dx:.2f} {y+dy:.2f}) scale({sx} {sy})",
                        font_family=FONTS[font], font_size=size, **attrs)
        glyph.text = char
    return run


def arrow(parent, start, end, color="ink", dashed=False):
    stroke = PALETTE[color]
    element(parent, "line", x1=start[0], y1=start[1], x2=end[0], y2=end[1],
            stroke=stroke, stroke_width=.85, marker_end=f"url(#tip-{color})",
            **({"stroke_dasharray": "3.4 3.4"} if dashed else {}))


def nodes(parent, names):
    for name in names:
        cx, cy = NODES[name]
        node = element(parent, "g", **{"aria-label": name})
        element(node, "ellipse", cx=cx, cy=cy, rx=LAYOUT["rx"], ry=LAYOUT["ry"],
                fill=PALETTE["paper"], stroke=PALETTE["ink"], stroke_width=.85)
        x = cx - (34.88 if name.startswith("store") else 29.9)
        y = cy + (5.74 if name.startswith("store") else 6.13)
        label(node, name, x, y, "node", 16.5)


def outline(parent, name, curve, color="queue"):
    element(parent, "path", id=name, d=curve, fill="none", stroke=PALETTE[color],
            stroke_width=4.25 if color == "queue" else 2.125)


def code_panel(root):
    panel = group(root, "example-code")
    for row, line in enumerate(CODE):
        row_group = group(panel, f"line-{row+1}", **{"aria-label": line.strip()})
        comment_col = line.find("//")
        for col, char in enumerate(line):
            if char == " ":
                continue
            color = "comment" if 0 <= comment_col <= col else "ink"
            if line.startswith("for") and col < 3:
                color = "keyword"
            label(row_group, char, LAYOUT["code_x"] + col*LAYOUT["pitch"],
                  LAYOUT["code_y"] + row*LAYOUT["leading"], "code", 26, fill=PALETTE[color])


def draw():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "Memory Dependency Graphs"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    defs = element(svg, "defs")
    for color in ("ink", "extra"):
        marker = element(defs, "marker", id=f"tip-{color}", refX=0, refY=0,
                         markerUnits="userSpaceOnUse", markerWidth=12, markerHeight=10,
                         viewBox="-11 -5 12 10", orient="auto")
        element(marker, "path", d="M -10.2 -3.75 L 0 0 L -10.2 3.75 Q -7.6 0 -10.2 -3.75 Z",
                fill=PALETTE[color], stroke=PALETTE[color], stroke_width=.5)
    code_panel(svg)
    for advanced in (False, True):
        panel = group(svg, "advanced-analysis" if advanced else "initial-analysis")
        if advanced:
            for name, curve, color in [("lsq-1", LSQ1, "queue"), ("lsq-2", LSQ2, "queue"),
                                       ("memory-controller", MC, "controller")]:
                outline(panel, name, curve, color)
            for name, x, y in [("LSQ 1",1322.2,130.33), ("LSQ 2",1321.85,350.7), ("MC",1539.5,224.92)]:
                label(panel, name, x, y, "region", 18)
        dx, dy = LAYOUT["graph_offset"] if advanced else (0,0)
        graph = element(panel, "g", transform=f"translate({dx} {dy})")
        for start, end, removable in EDGES:
            if advanced and start == EDGES[4][0]:
                start, end = (757.81, 143.7), (913.98, 87.35)
            arrow(graph, start, end, dashed=advanced and removable)
        nodes(graph, NODES)
    detail = group(svg, "lsq-1-checks")
    outline(detail, "lsq-1-detail", DETAIL)
    label(detail, "LSQ 1", 1855.5, 281.24, "region", 18)
    graph = element(detail, "g", transform="translate(1021.01 249.01)")
    for start, end, _ in EDGES[:2]:
        arrow(graph, start, end)
    nodes(graph, ("load 2", "store 1", "store 2"))
    for start, end in EXTRA_EDGES:
        arrow(detail, start, end, "extra")
    captions = group(svg, "panel-captions")
    for caption, x in CAPTIONS:
        label(captions, caption, x, LAYOUT["caption_baseline"], "caption", 33,
              font_weight="bold")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
