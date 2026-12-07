"""Rebuild MICRO 2025 Figure 5 as an editable SVG using the standard library."""
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "outline": "#172b51",
    "ordinary": "#4a98ca", "parent": "#1e5ba6", "child": "#abd0e5",
    "tile_child": "#d1e4ee", "tile": "#f8f8f8", "tile_border": "#5d6b85",
    "green": "#4ea72d", "green_num": "#3e9e1a", "orange": "#cd7441",
    "count": "#5d8a47", "pin": "#a7464b",
    "case_header": "#bdd7ed", "case_body": "#f2f2f2",
}
FONTS = {"regular": "Liberation Sans", "node": "Lato"}
LAYOUT = {
    "canvas": (1043, 620), "radius": 16.95, "outline": 1.12, "edge": 1.68,
    "tiles": [(744.49, 23.87), (886.13, 23.87)], "tile_size": (130.42, 330.87),
    "two_hop": (225.08, 406.58, 106.33, 120.92),
    "columns": [374.7, 428.46, 633.88, 802.17, 1021.25],
    "rows": [456.58, 496.38, 563.63],
}
PARENTS = {"A", "C", "E"}
# Vertex centers in canvas pixels. A trailing digit denotes a child index.
VERTICES = {
    'traversal': {
        'A': (396.49, 229.68),
        'A1': (564.52, 129.67),
        'A2': (673.51, 338.81),
        'B': (466.05, 61.35),
        'C': (396.18, 126.42),
        'C1': (495.17, 338.99),
        'D': (396.49, 338.04),
        'E': (495.17, 232.74),
        'E1': (673.51, 61.55),
        'F': (565.54, 236.86),
        'G': (565.58, 338.99),
        'H': (672.75, 235.62),
        'M': (567.25, 61.35),
        'N': (671.16, 130.57),
    },
    'tiles': {
        'A': (770.14, 184.87),
        'A1': (935.4, 319.44),
        'A2': (948.45, 155.59),
        'B': (839.87, 186.55),
        'C': (821.21, 247.46),
        'C1': (844.13, 318.62),
        'D': (775.1, 282.86),
        'E': (908.75, 239.83),
        'E1': (774.66, 110.42),
        'F': (943.58, 203.24),
        'G': (993.59, 252.09),
        'H': (992.86, 99.77),
        'M': (843.99, 69.92),
        'N': (923.48, 77.3),
    },
    'decomposed': {
        'A': (58.93, 432.78),
        'A1': (185.79, 369.29),
        'A2': (307.77, 432.78),
        'B': (101.72, 311.66),
        'C': (58.93, 369.29),
        'C1': (121.33, 505.64),
        'D': (58.93, 505.64),
        'E': (120.94, 432.78),
        'E1': (248.12, 311.36),
        'F': (248.29, 432.78),
        'G': (248.29, 505.64),
        'H': (307.77, 369.29),
        'M': (181.36, 311.66),
        'N': (308.48, 315.03),
    },
    'original': {
        'A': (180.21, 150.5),
        'B': (108.95, 44.15),
        'C': (235.5, 44.15),
        'D': (276.71, 150.53),
        'E': (149.88, 97.81),
        'F': (264.5, 212.69),
        'G': (175.74, 213.03),
        'H': (76.61, 150.41),
        'M': (76.05, 97.63),
        'N': (111.68, 210.43),
    },
}

# Endpoint ports use eighth-turns clockwise from the right of each vertex.
EDGES = {
    'traversal': [
        ('C1', 4, 'D', 0),
        ('C1', 6, 'E', 2),
        ('D', 6, 'A', 2),
        ('A2', 6, 'H', 2),
        ('F', 2, 'G', 6),
        ('E', 6, 'A1', 3),
        ('C', 7, 'B', 3),
        ('A2', 4, 'G', 0),
        ('F', 6, 'A1', 2),
        ('M', 4, 'B', 0),
        ('A', 6, 'C', 2),
        ('E1', 4, 'M', 0),
        ('H', 6, 'N', 2),
    ],
    'tiles': [
        ('C1', 4, 'D', 1),
        ('D', 6, 'A', 2),
        ('A1', 0, 'G', 2),
        ('F', 2, 'A1', 6),
        ('A1', 5, 'E', 2),
        ('B', 6, 'M', 2),
        ('H', 3, 'A2', 7),
        ('B', 5, 'E1', 1),
        ('C1', 7, 'E', 3),
        ('N', 0, 'H', 4),
        ('A2', 1, 'G', 5),
        ('C', 5, 'A', 1),
        ('C', 7, 'B', 2),
    ],
    'decomposed': [
        ('D', 6, 'A', 2),
        ('C1', 6, 'E', 2),
        ('A', 6, 'C', 2),
        ('A2', 6, 'H', 2),
        ('F', 2, 'G', 6),
        ('E', 6, 'A1', 3),
        ('C', 6, 'B', 3),
        ('A2', 2, 'G', 0),
        ('F', 6, 'A1', 1),
        ('M', 4, 'B', 0),
        ('D', 0, 'C1', 4),
        ('N', 2, 'H', 6),
        ('M', 0, 'E1', 4),
    ],
    'original': [
        ('F', 4, 'G', 0),
        ('F', 6, 'A', 1),
        ('C', 2, 'A', 7),
        ('C', 1, 'D', 6),
        ('A', 2, 'G', 6),
        ('A', 0, 'D', 4),
        ('C', 4, 'B', 0),
        ('A', 4, 'H', 0),
        ('E', 2, 'A', 5),
        ('E', 7, 'C', 3),
        ('N', 5, 'H', 2),
        ('E', 4, 'M', 0),
        ('M', 6, 'B', 3),
    ],
}

# Typeset runs retain the baseline changes of the subscripted expressions.
# Each row gives the text, baseline origin, point size in pixels, and style.
LABELS = {
    'original': [
        ('(a) Graph Representation', 32.6, 254.11, 24.66, 'regular', 'ink'),
        ('(', 135.86, 284.24, 24.66, 'regular', 'ink'),
        ('T', 144.13, 284.24, 24.66, 'italic', 'ink'),
        (' = 2)', 159.26, 284.24, 24.66, 'regular', 'ink'),
    ],
    'decomposed': [
        ('(b) Post-decomposition Graph', 21.54, 594.14, 24.66, 'regular', 'ink'),
        ('Parent Vertex', 53.2, 553.25, 22.42, 'regular', 'ink'),
        ('Child Vertex ', 233.01, 553.25, 22.42, 'regular', 'ink'),
        ('Two-hop', 136.86, 461.25, 22.42, 'regular', 'ink'),
        ('pathway', 138.14, 488.15, 22.42, 'regular', 'ink'),
    ],
    'traversal': [
        ('(c) Parallel Grouping', 597.4, 594.14, 24.66, 'regular', 'ink'),
        ('1', 367.51, 287.74, 22.42, 'node', 'green_num'),
        ('2', 463.02, 288.81, 22.42, 'node', 'orange'),
        ('2', 439.2, 316.25, 22.42, 'node', 'green_num'),
        ('4', 455.79, 168.03, 22.42, 'node', 'green_num'),
        ('5', 507.27, 35.4, 22.42, 'node', 'green_num'),
        ('1', 496.22, 170.45, 22.42, 'node', 'orange'),
        ('5', 615.79, 313.83, 22.42, 'node', 'orange'),
        ('3', 585.23, 193.31, 22.42, 'node', 'orange'),
        ('6', 609.86, 271.33, 22.42, 'node', 'orange'),
        ('Starting', 380.64, 409.06, 22.42, 'regular', 'ink'),
        ('Point', 393.67, 435.96, 22.42, 'regular', 'ink'),
        ('Traversal', 492.56, 409.06, 22.42, 'regular', 'ink'),
        ('Path', 515.83, 435.96, 22.42, 'regular', 'ink'),
        ('Backtrack', 629.37, 409.87, 22.42, 'regular', 'ink'),
        ('Path', 655.5, 436.77, 22.42, 'regular', 'ink'),
        ('3', 424.46, 162.91, 22.42, 'node', 'ink'),
        ('Traversal', 335.5, 49.93, 22.42, 'regular', 'ink'),
        ('step', 360.67, 74.68, 22.42, 'regular', 'ink'),
        ('1', 523.8, 292.04, 22.42, 'node', 'ink'),
        ('2', 612.93, 383.5, 22.42, 'node', 'ink'),
        ('4', 587.11, 290.69, 22.42, 'node', 'orange'),
        ('3', 363.91, 184.97, 22.42, 'node', 'green_num'),
        ('6', 613.41, 39.98, 22.42, 'node', 'green_num'),
        ('7', 638.14, 193.31, 22.42, 'node', 'orange'),
    ],
    'tiles': [
        ('Tile 0', 748.82, 50.74, 22.42, 'node', 'ink'),
        ('Tile 1', 890.0, 50.74, 22.42, 'node', 'ink'),
        ('Edge #: ', 761.16, 378.12, 22.42, 'regular', 'ink'),
        ('6', 844.52, 378.12, 22.42, 'bold', 'count'),
        ('Vertex #: ', 755.61, 407.18, 22.42, 'regular', 'ink'),
        ('5', 850.08, 407.18, 22.42, 'bold', 'count'),
        ('Edge #: ', 903.83, 379.74, 22.42, 'regular', 'ink'),
        ('6', 987.2, 379.74, 22.42, 'bold', 'count'),
        ('Vertex #: ', 898.28, 408.79, 22.42, 'regular', 'ink'),
        ('5', 992.75, 408.79, 22.42, 'bold', 'count'),
        ('(No Update on Child Vertex)', 744.16, 437.84, 22.42, 'regular', 'ink'),
    ],
    'conflicts': [
        ('Backtrack', 394.85, 559.17, 22.42, 'vertical', 'ink'),
        ('Cases', 421.75, 541.95, 22.42, 'vertical', 'ink'),
        ('Exclusivity Conflict', 438.27, 523.39, 22.42, 'regular', 'ink'),
        ('(', 458.49, 550.29, 22.42, 'regular', 'ink'),
        ('C', 465.92, 550.29, 22.42, 'bold', 'ink'),
        ('1', 482.17, 554.59, 14.57, 'bold', 'ink'),
        (' is in Tile 0) ', 490.44, 550.29, 22.42, 'regular', 'ink'),
        ('Sibling Conflict', 643.77, 523.39, 22.42, 'regular', 'ink'),
        ('(', 661.22, 550.29, 22.42, 'regular', 'ink'),
        ('A', 668.64, 550.29, 22.42, 'bold', 'ink'),
        ('1', 684.9, 554.59, 14.57, 'bold', 'ink'),
        (' and ', 693.16, 550.29, 22.42, 'regular', 'ink'),
        ('A', 742.9, 550.29, 22.42, 'bold', 'ink'),
        ('2', 759.15, 554.59, 14.57, 'bold', 'ink'),
        (')', 767.42, 550.29, 22.42, 'regular', 'ink'),
        ('Parent-child Conflict', 811.4, 523.39, 22.42, 'regular', 'ink'),
        ('(', 859.03, 550.29, 22.42, 'regular', 'ink'),
        ('C', 866.46, 550.29, 22.42, 'bold', 'ink'),
        (' and ', 882.71, 550.29, 22.42, 'regular', 'ink'),
        ('C', 932.45, 550.29, 22.42, 'bold', 'ink'),
        ('1', 948.7, 554.59, 14.57, 'bold', 'ink'),
        (')', 956.97, 550.29, 22.42, 'regular', 'ink'),
        ('2', 713.11, 483.31, 22.42, 'node', 'ink'),
        ('1', 521.31, 483.31, 22.42, 'node', 'ink'),
        ('3', 904.9, 483.31, 22.42, 'node', 'ink'),
    ],
}

# (tail, tip, signed bow of centerline in pixels, ink)
ROUTES = [
    ((391.8,250.3), (387.7,319.5), 6.5, "green"),
    ((411.1,328.5), (480.8,328.0), -7.7, "green"),
    ((385.1,212.7), (387.7,143.9), -6.0, "green"),
    ((419.8,217.1), (468.6,82.7), 9.9, "green"),
    ((480.2,50.5), (549.6,50.2), -7.3, "green"),
    ((586.9,54.6), (656.5,54.8), -7.6, "green"),
    ((537.7,149.6), (493.6,203.6), 6.0, "orange"),
    ((483.3,252.8), (489.2,317.7), 5.9, "orange"),
    ((571.8,151.2), (575.3,220.1), -6.4, "orange"),
    ((574.0,257.1), (577.0,324.5), -6.2, "orange"),
    ((583.5,326.9), (657.0,329.2), -6.6, "orange"),
    ((585.8,320.3), (658.9,245.2), -5.0, "orange"),
    ((662.3,219.6), (663.8,146.7), -6.0, "orange"),
    ((516.4,382.4), (566.3,382.5), -5.1, "ink"),
    ((239.5,450), (240.3,488.2), 4.0, "ink"),
    ((266.0,488.7), (295.6,456.0), -4.6, "ink"),
]
BACKTRACKS = [
    ("M410 143 Q424 178 405.1 211.8", "M405.7 198 L405.1 211.8 L413.2 201.6", "green"),
    ("M504 315.7 Q515.9 284.3 502.7 255.8", "M503.2 270.2 L502.7 255.8 L510.6 267", "orange"),
    ("M657.4 352 Q622 366.2 584.8 350.8", "M594.8 359.2 L584.8 350.8 L599.1 350.4", "orange"),
    ("M654 383.7 Q678 372.6 699.0 382.7", "M692.6 375.8 L699 382.7 L689.2 384.4", "ink"),
]


def element(parent, tag, **attrs):
    """SVG attributes use Python underscores for the SVG hyphen."""
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.3f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items() if v is not None
    })


def group(parent, name):
    return element(parent, "g", id=name)


def circle(parent, x, y, r, fill, stroke="none", width=0, dash=None):
    return element(parent, "circle", cx=x, cy=y, r=r, fill=PALETTE.get(fill, fill),
                   stroke=PALETTE.get(stroke, stroke), stroke_width=width, stroke_dasharray=dash)


def line(parent, x1, y1, x2, y2, width):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE["ink"], stroke_width=width)


def label(parent, text, x, y, size, style="regular", color="ink", anchor="start"):
    node_font = style == "node"
    el = element(parent, "text", x=x, y=y + (0.4 if node_font else 0), text_anchor=anchor, fill=PALETTE[color],
                 font_family=FONTS["node" if node_font else "regular"],
                 font_size=size * (0.88 if node_font else 1),
                 font_weight="bold" if style == "bold" else None,
                 font_style="italic" if style == "italic" else None,
                 transform=f"rotate(-90 {x} {y})" if style == "vertical" else None)
    el.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    el.text = text
    return el


def graph(parent, name):
    vertices = VERTICES[name]
    radius = LAYOUT["radius"]
    edges = group(parent, name + "-edges")
    def port(key, index):
        x, y = vertices[key]
        return x + radius*cos(index*pi/4), y + radius*sin(index*pi/4)
    for src, start, dst, end in EDGES[name]:
        line(edges, *port(src, start), *port(dst, end), LAYOUT["edge"])
    for key, (x, y) in vertices.items():
        child = len(key) > 1 or (name == "decomposed" and key == "D")
        muted = child and name == "tiles"
        fill = ("tile_child" if muted else "child") if child else (
            "parent" if key in PARENTS else "ordinary")
        node = group(parent, name + "-" + key)
        circle(node, x, y, radius, fill, "ink" if child else "outline",
               LAYOUT["outline"], "4.48 3.36" if muted else None)
        color = "paper" if fill == "parent" else "ink"
        if len(key) == 1:
            label(node, key, x, y+7.6, 22.42, "node", color, "middle")
        else:
            label(node, key[0], x-3.9, y+7.6, 22.42, "node", color, "middle")
            label(node, key[1:], x+6.3, y+12.0, 14.57, "node", color, "middle")


def arrow(parent, tail, tip, bow, color):
    """Taper a quadratic ribbon and orient the open head along its final tangent."""
    dx, dy = tip[0]-tail[0], tip[1]-tail[1]
    length = hypot(dx, dy)
    # Normalized brush arrow. The sweep, taper, and two wings form one outline.
    frame = element(parent, "g", transform=(
        f"translate({tail[0]} {tail[1]}) rotate({degrees(atan2(dy,dx)):.3f}) "
        f"scale({length/100:.5f} {-bow/7:.5f})"))
    element(frame, "path", fill=PALETTE[color], d=(
        "M0 0 Q0 -2 5 -3.5 C26 -11.9 51 -10.3 80 -4.5 "
        "Q68 -10.2 75 -10.3 Q82 -10.1 100 0 "
        "Q91 2.6 75 2.2 Q68 0.7 75 -1.4 L82 -2.1 "
        "C56 -7.5 29 -9.3 11 0 Q5 3.2 0 0Z"))



def pin(parent, x, y, scale=1):
    marker = element(parent, "g", transform=f"translate({x} {y}) scale({scale})")
    element(marker, "path", d="M0 20 C-1 20 -9.4 3 -9.4 0 A9.4 9.4 0 1 1 9.4 0 C9.4 3 1 20 0 20Z", fill=PALETTE["pin"])
    circle(marker, 0, 0, 3.5, "paper")


def traversal(parent):
    for route in ROUTES[:-2]:
        arrow(parent, *route)
    for body, head, color in BACKTRACKS:
        for path, dash in [(body, "11 3.2"), (head, None)]:
            element(parent, "path", d=path, fill="none", stroke=PALETTE[color],
                    stroke_width=3.5, stroke_linejoin="round", stroke_dasharray=dash)
    pin(parent, 369, 214.2)
    pin(parent, 536.1, 113.4)
    pin(parent, 418.9, 372.2, .8)
    for x,y in [(430.15,155.1), (529.48,284.13), (618.63,375.69)]:
        circle(parent, x, y, 12.1, "paper", "outline", 1.68)
    element(parent, "path", d="M376.4 79.6 L378.4 79.8 L370.9 152.7 L375.2 153.2 L369 163.7 L364.3 152 L368.9 152.5 Z")


def cases(parent):
    x0,x1,x2,x3,x4 = LAYOUT["columns"]
    y0,y1,y2 = LAYOUT["rows"]
    element(parent, "rect", x=x0, y=y0, width=x1-x0, height=y2-y0, fill=PALETTE["case_header"])
    element(parent, "rect", x=x1, y=y1, width=x4-x1, height=y2-y1, fill=PALETTE["case_body"])
    for x in LAYOUT["columns"]:
        line(parent, x, y0-.56, x, y2+.56, 1.12)
    for y in [y0, y2]:
        line(parent, x0, y, x4, y, 1.12)
    line(parent, x1, y1, x4, y1, 1.12)
    for x in [526.98, 718.77, 910.56]:
        circle(parent, x, 475.46, 13.31, "paper", "outline", 1.68)


def main():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Vertex decomposition and adaptive depth traversal"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for name in ["original", "decomposed", "traversal", "tiles", "conflicts"]:
        panel = group(root, name)
        if name == "tiles":
            for i,(x,y) in enumerate(LAYOUT["tiles"]):
                tw,th = LAYOUT["tile_size"]
                element(panel, "rect", id=f"tile-{i}", x=x, y=y, width=tw, height=th,
                        rx=10.6, fill=PALETTE["tile"], stroke=PALETTE["tile_border"],
                        stroke_width=1.4, stroke_dasharray="11.21 4.20")
        if name in VERTICES:
            graph(panel, name)
        if name == "decomposed":
            x,y,w,h = LAYOUT["two_hop"]
            element(panel, "rect", x=x, y=y, width=w, height=h, rx=17.7, fill="none",
                    stroke=PALETTE["outline"], stroke_width=1.4, stroke_dasharray="4.2 1.4")
            for route in ROUTES[-2:]:
                arrow(panel, *route)
            for x,fill in [(35.81, "parent"), (213.22, "child")]:
                circle(panel, x, 544.73, 14.52, fill, "ink", 1.12)
        if name == "traversal":
            traversal(group(panel, "traversal-paths"))
        if name == "conflicts":
            cases(panel)
        text_group = group(panel, name+"-annotations")
        for run in LABELS[name]:
            label(text_group, *run)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
