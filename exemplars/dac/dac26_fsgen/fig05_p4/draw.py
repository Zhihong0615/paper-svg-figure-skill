"""Draw FSGen's 14 sparse network configurations. Coordinates are target pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "text": "#000000", "edge": "#3A3838",
    "pe": "#DAE2F5", "route": "#FDD960", "port": "#ACD68E",
}
FONTS = {"serif": "Liberation Serif", "sans": "Liberation Sans"}
LAYOUT = {
    "width": 1847, "height": 1004, "outline": 1.97,
    "row_rules": (370.76, 684.42), "rule_start": 39.69, "rule_end": 1826.74,
}
STYLES = {
    "label": (21.77, "normal", "normal"),
    "switch": (32.61, "normal", "normal"),
    "condition": (27.68, "italic", "normal"),
    "title": (29.06, "normal", "bold"),
}


# Character advances in em units preserve the typesetting of the panel headers.
ADVANCES = {'condition': {' ': 0.2491,
               '1': 0.4982,
               ':': 0.331,
               ';': 0.331,
               '=': 0.6726,
               '>': 0.6726,
               'a': 0.4982,
               'c': 0.4413,
               'g': 0.4982,
               'i': 0.2776,
               'l': 0.2776,
               'm': 0.7189,
               'n': 0.4982,
               'o': 0.4982,
               'p': 0.4982,
               'r': 0.3488,
               's': 0.3879,
               't': 0.2776,
               'u': 0.4982,
               'y': 0.4413},
 'title': {' ': 0.2508,
           '(': 0.3322,
           ')': 0.3322,
           '-': 0.3322,
           '1': 0.4983,
           '2': 0.4983,
           '3': 0.5017,
           'C': 0.7186,
           'G': 0.7763,
           'M': 0.939,
           'N': 0.7186,
           'S': 0.5597,
           'U': 0.7186,
           'a': 0.4983,
           'b': 0.5559,
           'c': 0.4407,
           'd': 0.5559,
           'e': 0.4407,
           'f': 0.3322,
           'g': 0.4983,
           'i': 0.278,
           'l': 0.2799,
           'n': 0.5559,
           'o': 0.4983,
           'p': 0.5559,
           'r': 0.4203,
           's': 0.3864,
           't': 0.3322,
           'u': 0.5559,
           'w': 0.7186,
           'y': 0.5017}}
KERNING = {'condition': {},
 'title': {'r-': -0.0169, 'ra': 0.0204, 'rk': 0.0204, 'rs': 0.0204}}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): str(round(v, 3) if isinstance(v, float) else v)
        for k, v in attrs.items()
    })


class Panel:
    def __init__(self, root, name):
        self.name = name
        self.group = element(root, "g", id=name)
        self.switch_count = 0

    def box(self, x, y, w, h, color, radius=0, parent=None):
        element(self.group if parent is None else parent, "rect", x=x, y=y,
                width=w, height=h, rx=radius, fill=PALETTE[color],
                stroke=PALETTE["edge"], stroke_width=LAYOUT["outline"])

    def label(self, x, y, content, style, anchor="start", parent=None, font_size=None):
        size, italic, weight = STYLES[style]
        size = font_size or size
        if style in ("condition", "switch"):
            y += 0.4
        text = element(self.group if parent is None else parent, "text",
                       x=x, y=y, font_family=FONTS["serif"], font_size=size,
                       font_style=italic, font_weight=weight, fill=PALETTE["text"],
                       text_anchor=anchor)
        if content == "×":
            text.set("font-family", FONTS["sans"])
        if style in ADVANCES and all(ch in ADVANCES[style] for ch in content[:-1]):
            positions = [x]
            for left, right in zip(content, content[1:]):
                step = ADVANCES[style][left] + KERNING[style].get(left + right, 0)
                positions.append(positions[-1] + STYLES[style][0] * step)
            text.set("x", " ".join(f"{pos:.2f}" for pos in positions))
        text.text = content

    def pe(self, x, y, w, h, address, name_baseline, address_baseline):
        row, col = address.strip("()").split(",")
        group = element(self.group, "g", id=f"{self.name}-pe-{row}-{col}")
        self.box(x, y, w, h, "pe", min(w,h)/6, group)
        center = x + w/2
        self.label(center, y+name_baseline-0.4, "PE", "label", "middle", group)
        self.label(center, y+address_baseline, address, "label", "middle", group)

    def crossbar(self, x, y, w, h, symbol, dx, dy):
        self.switch_count += 1
        group = element(self.group, "g", id=f"{self.name}-crossbar-{self.switch_count}")
        self.box(x, y, w, h, "paper", min(w,h)/6, group)
        if symbol == "×":
            # The compact switch mark sits on the optical center of the box.
            self.label(x+w/2-0.42, y+h/2+8.65, symbol, "switch", "middle", group)
        else:
            self.label(x+dx, y+dy, symbol, "switch", parent=group)

    def port(self, x, y, w, h):
        self.box(x, y, w, h, "port")

    def route(self, points, direction="right"):
        if direction == "down":
            points = [(v,u) for u,v in points]
        element(self.group, "polygon", points=" ".join(f"{x:.2f},{y:.2f}" for x,y in points),
                fill=PALETTE["route"], stroke=PALETTE["edge"], stroke_width=LAYOUT["outline"])

    def arrow(self, x, y, w, h, direction):
        if direction == "down":
            x,y,w,h = y,x,h,w
        mid = y+h/2
        neck = x+w-h/2
        self.route([(x,mid-h/4), (neck,mid-h/4), (neck,y), (x+w,mid),
                    (neck,y+h), (neck,mid+h/4), (x,mid+h/4)], direction)

    def elbow(self, direction, start, tip, stem_width, head_length, head_half, shaft_half):
        """Coordinates in a frame with the tip pointing right. Signed widths
        allow the incoming stem to approach from either side."""
        x,y = start
        u,v = tip
        neck = u-head_length
        self.route([(x,y), (x,v-shaft_half), (neck,v-shaft_half), (neck,v-head_half),
                    (u,v), (neck,v+head_half), (neck,v+shaft_half),
                    (x-stem_width,v+shaft_half), (x-stem_width,y)], direction)

    def corner(self, x, y, w, h, thickness, inside_height):
        self.route([(x,y), (x+thickness,y), (x+thickness,y+inside_height),
                    (x+w,y+inside_height), (x+w,y+h), (x,y+h)])


def draw_panel_1a(panel):
    panel.pe(115.59, 132.29, 71.49, 71.44, '(0,0)', 30.21, 56.21)
    panel.pe(214.49, 131.82, 71.42, 71.42, '(0,1)', 30.18, 56.19)
    panel.pe(109.06, 249.25, 70.27, 70.3, '(1,0)', 29.53, 55.54)
    panel.pe(213.56, 248.36, 71.47, 71.42, '(1,1)', 30.19, 56.19)
    panel.elbow('down', (101.08, 105.75), (127.56, 252.1), 10.4, 9.22, 9.22, 5.2)
    panel.elbow('down', (118.58, 105.75), (129.93, 150.43), 11.11, 5.68, 9.22, 5.68)
    panel.elbow('down', (219.06, 105.75), (245.31, 250.92), 10.4, 9.22, 9.22, 5.2)
    panel.elbow('down', (236.32, 105.51), (247.67, 149.49), 11.11, 5.44, 9.22, 5.55)
    panel.port(83.99, 90.68, 21.75, 10.88)
    panel.port(83.99, 107.47, 21.75, 10.88)
    panel.port(83.99, 208.66, 21.75, 10.64)
    panel.port(83.99, 225.68, 21.75, 10.88)
    panel.label(81.74, 354.66, '(1a) Unicast', 'title')
    panel.label(35.99, 40.79, 'c=1; g=1; i=o; m=1;', 'condition')


def draw_panel_1b(panel):
    panel.crossbar(432.26, 76.45, 26.08, 185.01, '×', 0.97, 103.43)
    panel.pe(515.39, 133.39, 71.5, 71.48, '(0,0)', 30.19, 56.2)
    panel.pe(615.97, 133.39, 71.52, 71.48, '(0,1)', 30.19, 56.2)
    panel.pe(516.43, 247.67, 70.28, 70.46, '(1,0)', 29.63, 55.64)
    panel.pe(615.97, 245.31, 71.52, 71.64, '(1,1)', 30.28, 56.29)
    panel.elbow('down', (102.26, 458.51), (128.74, 651.91), 10.4, 9.22, 9.22, 5.2)
    panel.elbow('down', (119.76, 458.51), (131.11, 550.24), 11.35, 5.68, 9.23, 5.67)
    panel.elbow('down', (219.06, 458.51), (245.31, 658.29), 10.4, 9.22, 9.22, 5.2)
    panel.elbow('down', (236.56, 458.27), (247.67, 556.86), 11.35, 5.44, 9.23, 5.55)
    panel.arrow(404.84, 52.85, 25.77, 23.64, 'right')
    panel.arrow(404.84, 80.51, 25.77, 23.64, 'right')
    panel.arrow(404.84, 106.05, 25.77, 23.64, 'right')
    panel.arrow(404.84, 134.18, 25.77, 23.64, 'right')
    panel.arrow(404.84, 172.72, 25.77, 23.64, 'right')
    panel.arrow(404.84, 200.62, 25.77, 23.64, 'right')
    panel.arrow(404.84, 226.16, 25.77, 23.64, 'right')
    panel.arrow(404.84, 254.29, 25.77, 23.64, 'right')
    panel.port(381.9, 59.23, 21.75, 10.64)
    panel.port(381.9, 88.08, 21.75, 10.88)
    panel.port(381.9, 112.43, 21.75, 10.88)
    panel.port(381.9, 141.28, 21.75, 10.88)
    panel.port(381.9, 179.34, 21.75, 10.88)
    panel.port(381.9, 208.19, 21.75, 10.88)
    panel.port(381.9, 232.54, 21.75, 10.88)
    panel.port(381.9, 261.38, 21.75, 10.88)
    panel.label(396.19, 354.66, '(1b) Cbar-UCast', 'title')
    panel.label(410.57, 40.79, 'c=1; g=1; i>o; m=1;', 'condition')


def draw_panel_1c(panel):
    panel.crossbar(798.64, 55.21, 26.2, 227.73, '×', 0.99, 124.78)
    panel.pe(886.12, 135.96, 71.5, 71.52, '(0,0)', 30.18, 56.19)
    panel.pe(986.7, 135.96, 71.64, 71.52, '(0,1)', 30.18, 56.19)
    panel.pe(887.16, 250.27, 70.28, 70.3, '(1,0)', 29.6, 55.6)
    panel.pe(987.3, 250.43, 71.52, 71.48, '(1,1)', 30.18, 56.19)
    panel.elbow('down', (104.86, 829.24), (131.35, 1022.64), 10.4, 9.23, 9.22, 5.2)
    panel.elbow('down', (122.36, 829.24), (133.71, 920.97), 11.35, 5.68, 9.23, 5.68)
    panel.elbow('down', (221.43, 829.24), (247.91, 1029.02), 10.41, 9.22, 9.23, 5.2)
    panel.elbow('down', (238.92, 829.0), (250.27, 927.59), 11.11, 5.67, 9.23, 5.56)
    panel.elbow('right', (767.76, 293.3), (794.01, 115.74), 10.4, 9.22, -9.22, -5.2)
    panel.port(757.36, 293.3, 10.64, 21.52)
    panel.elbow('right', (767.76, 292.59), (794.01, 214.1), 10.4, 9.22, -9.22, -5.2)
    panel.elbow('right', (759.73, 285.26), (786.21, 107.94), 10.41, 9.22, -9.22, -5.2)
    panel.port(749.32, 285.26, 10.88, 21.75)
    panel.elbow('right', (759.73, 284.79), (786.21, 206.29), 10.41, 9.22, -9.23, -5.2)
    panel.elbow('right', (753.11, 274.86), (779.59, 97.53), 10.41, 9.22, -9.23, -5.2)
    panel.port(742.7, 274.86, 10.88, 21.75)
    panel.elbow('right', (753.11, 274.39), (779.59, 195.89), 10.41, 9.22, -9.22, -5.2)
    panel.elbow('right', (745.54, 267.3), (772.02, 89.73), 10.4, 9.22, -9.22, -5.2)
    panel.port(735.14, 267.3, 10.88, 21.52)
    panel.elbow('right', (745.54, 266.59), (772.02, 188.09), 10.4, 9.22, -9.22, -5.2)
    panel.label(737.46, 354.66, '(1c) MCast-Cbar-UCast', 'title')
    panel.label(770.6, 40.79, 'c>1; g=1; i>o; m=1;', 'condition')


def draw_panel_1d(panel):
    panel.crossbar(1186.69, 53.79, 26.52, 104.13, '×', 1.08, 62.96)
    panel.crossbar(1186.69, 172.9, 26.28, 103.14, '×', 0.98, 62.45)
    panel.pe(1233.68, 133.39, 71.5, 71.48, '(0,0)', 30.19, 56.2)
    panel.pe(1327.64, 132.9, 71.44, 71.5, '(0,1)', 30.19, 56.19)
    panel.pe(1234.72, 247.67, 70.28, 70.46, '(1,0)', 29.63, 55.64)
    panel.pe(1333.79, 246.88, 71.5, 71.48, '(1,1)', 30.19, 56.2)
    panel.elbow('down', (102.26, 1213.21), (128.74, 1370.2), 10.4, 9.22, 9.22, 5.2)
    panel.elbow('down', (119.76, 1213.21), (131.11, 1268.53), 11.35, 5.68, 9.22, 5.68)
    panel.elbow('down', (219.06, 1213.21), (245.31, 1376.58), 10.4, 9.22, 9.23, 5.2)
    panel.elbow('down', (236.56, 1213.21), (247.67, 1275.15), 11.35, 5.44, 9.22, 5.67)
    panel.arrow(1159.3, 52.85, 25.77, 23.64, 'right')
    panel.arrow(1159.3, 80.51, 25.77, 23.64, 'right')
    panel.arrow(1159.3, 106.05, 25.77, 23.64, 'right')
    panel.arrow(1159.3, 134.18, 25.77, 23.64, 'right')
    panel.arrow(1159.3, 172.72, 25.77, 23.64, 'right')
    panel.arrow(1159.3, 200.62, 25.77, 23.64, 'right')
    panel.arrow(1159.3, 226.16, 25.77, 23.64, 'right')
    panel.arrow(1159.3, 254.29, 25.77, 23.64, 'right')
    panel.port(1132.35, 59.23, 21.75, 10.64)
    panel.port(1132.35, 88.08, 21.75, 10.88)
    panel.port(1132.35, 112.43, 21.75, 10.88)
    panel.port(1132.35, 141.28, 21.75, 10.88)
    panel.port(1132.35, 179.34, 21.75, 10.88)
    panel.port(1132.35, 208.19, 21.75, 10.88)
    panel.port(1132.35, 232.54, 21.75, 10.88)
    panel.port(1132.35, 261.38, 21.75, 10.88)
    panel.label(1120.49, 354.66, '(1d) Group-Cbar-UCast', 'title')
    panel.label(1120.54, 39.15, 'c=1; g>1; i>o; m=1;', 'condition')


def draw_panel_2a(panel):
    panel.pe(106.35, 464.48, 72.46, 59.11, '(0,0)', 23.97, 49.98)
    panel.pe(203.58, 464.48, 69.8, 59.11, '(0,1)', 23.97, 49.98)
    panel.pe(107.83, 577.97, 70.98, 58.91, '(1,0)', 23.86, 49.87)
    panel.pe(205.52, 577.97, 69.04, 62.26, '(1,1)', 25.59, 51.6)
    panel.elbow('down', (433.27, 89.91), (459.75, 239.33), 10.4, 9.22, 9.22, 5.2)
    panel.port(81.63, 423.11, 21.75, 10.64)
    panel.elbow('down', (550.07, 104.33), (576.32, 239.1), 10.4, 9.23, 9.22, 5.21)
    panel.port(82.81, 539.67, 21.52, 10.64)
    panel.elbow('down', (433.51, 104.33), (459.75, 140.5), 10.4, 9.22, 9.11, 5.32)
    panel.elbow('down', (550.07, 104.56), (576.32, 141.45), 10.4, 9.23, 9.22, 5.2)
    panel.label(79.95, 670.4, '(2a) Multicast', 'title')
    panel.label(44.01, 401.14, 'c=1; g=1; i=o; m>1;', 'condition')


def draw_panel_2b(panel):
    panel.pe(479.73, 470.31, 68.66, 52.61, '(0,0)', 20.7, 46.71)
    panel.pe(576.47, 469.45, 71.42, 52.49, '(0,1)', 20.76, 46.77)
    panel.pe(486.64, 570.6, 70.22, 51.82, '(1,0)', 20.36, 46.37)
    panel.pe(581.89, 569.7, 72.9, 53.22, '(1,1)', 21.03, 47.04)
    panel.elbow('down', (442.97, 434.86), (469.45, 612.19), 10.41, 9.22, 9.22, 5.2)
    panel.elbow('down', (541.8, 434.86), (568.28, 618.81), 10.41, 9.22, 9.22, 5.2)
    panel.elbow('down', (443.2, 458.51), (469.45, 513.36), 10.4, 9.22, 9.22, 5.2)
    panel.elbow('down', (541.8, 458.51), (568.28, 519.74), 10.41, 9.22, 9.23, 5.21)
    panel.crossbar(434.86, 426.18, 26.24, 150.85, 'X', 1.32, 86.49)
    panel.arrow(409.09, 437.06, 25.77, 23.64, 'right')
    panel.arrow(409.09, 464.95, 25.77, 23.64, 'right')
    panel.arrow(409.09, 490.49, 25.77, 23.64, 'right')
    panel.arrow(409.09, 518.63, 25.77, 23.64, 'right')
    panel.port(381.9, 443.68, 21.75, 10.88)
    panel.port(381.9, 472.52, 21.75, 10.88)
    panel.port(381.9, 496.87, 21.75, 10.88)
    panel.port(381.9, 525.72, 21.75, 10.88)
    panel.label(396.19, 670.4, '(2b) Cbar-MCast', 'title')
    panel.label(396.19, 401.14, 'c=1; g=1; i>o; m>1;', 'condition')


def draw_panel_2c(panel):
    panel.elbow('right', (943.2, 488.36), (976.3, 626.91), 5.44, 9.69, 9.69, 2.71)
    panel.elbow('right', (959.75, 488.36), (976.3, 533.99), 7.33, 5.91, 9.82, 3.78)
    panel.elbow('right', (828.29, 488.36), (861.39, 626.91), 5.2, 9.69, 9.69, 2.71)
    panel.elbow('right', (843.19, 488.36), (861.39, 533.99), 5.68, 5.91, 9.82, 2.96)
    panel.elbow('down', (442.73, 784.08), (459.04, 936.82), 6.38, 5.67, 5.8, 3.19)
    panel.port(766.35, 435.87, 18.44, 7.09)
    panel.elbow('down', (442.97, 784.08), (459.28, 852.88), 6.39, 5.67, 5.79, 3.19)
    panel.elbow('down', (434.93, 776.04), (451.24, 929.01), 6.62, 5.67, 5.8, 3.19)
    panel.port(757.83, 427.36, 18.44, 7.09)
    panel.elbow('down', (434.93, 776.04), (451.48, 844.84), 6.39, 5.68, 5.68, 3.19)
    panel.elbow('down', (426.65, 769.66), (442.97, 922.39), 6.62, 5.68, 5.68, 3.31)
    panel.port(751.45, 418.61, 18.44, 7.09)
    panel.elbow('down', (426.42, 769.42), (442.97, 838.22), 6.39, 5.91, 5.68, 3.19)
    panel.elbow('down', (418.14, 761.85), (434.69, 914.83), 6.38, 5.91, 5.79, 3.19)
    panel.port(743.18, 410.57, 18.44, 7.09)
    panel.elbow('down', (417.43, 761.85), (433.98, 830.66), 6.38, 5.67, 5.68, 3.19)
    panel.crossbar(783.57, 462.12, 103.14, 26.32, '×', 40.69, 1.1)
    panel.crossbar(904.84, 462.12, 103.14, 26.32, '×', 40.69, 1.1)
    panel.pe(862.53, 506.33, 71.45, 63.36, '(0,0)', 26.13, 52.13)
    panel.pe(978.18, 505.39, 71.42, 62.89, '(0,1)', 25.86, 51.87)
    panel.pe(863.52, 578.43, 70.33, 63.62, '(1,0)', 26.25, 52.26)
    panel.pe(979.14, 577.97, 71.45, 66.95, '(1,1)', 27.96, 53.97)
    panel.label(737.46, 670.4, '(2c) MCast-Cbar', 'title')
    panel.label(777.82, 401.14, 'c>1; g>1; i>o; m>1;', 'condition')


def draw_panel_2d(panel):
    panel.pe(1208.68, 471.81, 68.36, 56.04, '(0,0)', 22.51, 48.52)
    panel.pe(1306.36, 471.34, 68.12, 55.56, '(0,1)', 22.27, 48.28)
    panel.pe(1209.19, 587.19, 70.33, 54.38, '(1,0)', 21.63, 47.63)
    panel.pe(1308.87, 586.36, 70.08, 54.08, '(1,1)', 21.46, 47.47)
    panel.elbow('down', (441.78, 1162.37), (468.26, 1339.7), 10.4, 9.22, 9.22, 5.2)
    panel.elbow('down', (558.35, 1162.37), (584.83, 1346.32), 10.41, 9.22, 9.22, 5.2)
    panel.elbow('down', (442.02, 1162.37), (468.26, 1240.63), 10.4, 9.22, 9.1, 5.32)
    panel.elbow('down', (558.35, 1162.37), (584.83, 1247.25), 10.41, 9.22, 9.23, 5.21)
    panel.crossbar(1146.92, 411.52, 26.2, 71.9, 'X', 1.28, 47.07)
    panel.arrow(1120.29, 417.9, 25.77, 23.64, 'right')
    panel.arrow(1120.29, 445.8, 25.77, 23.64, 'right')
    panel.arrow(1121.0, 514.13, 26.01, 23.64, 'right')
    panel.arrow(1121.0, 542.27, 26.01, 23.64, 'right')
    panel.port(1097.35, 423.82, 21.75, 10.88)
    panel.port(1097.35, 452.42, 21.75, 10.88)
    panel.port(1098.3, 520.04, 21.52, 10.88)
    panel.port(1098.3, 548.42, 21.52, 10.88)
    panel.crossbar(1148.1, 506.47, 26.2, 71.82, 'X', 1.28, 46.99)
    panel.label(1112.44, 670.4, '(2d) Group-Cbar-MCast', 'title')
    panel.label(1112.44, 401.14, 'c=1; g>1; i>o; m>1;', 'condition')


def draw_panel_2e(panel):
    panel.elbow('right', (1669.05, 487.89), (1702.16, 594.52), 5.43, 9.7, 9.69, 2.72)
    panel.elbow('right', (1551.07, 487.89), (1583.94, 594.52), 5.43, 9.46, 9.69, 2.72)
    panel.elbow('down', (445.8, 1510.88), (461.17, 1613.73), 5.91, 5.2, 5.44, 3.07)
    panel.port(1498.35, 436.35, 12.77, 10.88)
    panel.elbow('down', (447.22, 1510.88), (461.41, 1556.28), 7.09, 5.2, 5.32, 3.54)
    panel.elbow('down', (438.71, 1513.95), (448.88, 1613.26), 8.98, 4.73, 4.85, 4.5)
    panel.port(1498.58, 429.25, 12.77, 10.64)
    panel.elbow('down', (438.0, 1511.83), (450.3, 1555.8), 8.27, 5.21, 5.2, 4.14)
    panel.crossbar(1512.53, 461.64, 53.91, 26.25, '×', 15.98, 1.04)
    panel.crossbar(1576.37, 462.29, 54.0, 26.31, '×', 16.08, 0.98)
    panel.crossbar(1640.62, 460.12, 53.97, 26.2, '×', 15.96, 0.98)
    panel.crossbar(1704.45, 460.7, 53.97, 26.31, '×', 15.97, 1.09)
    panel.elbow('down', (445.33, 1648.48), (460.46, 1751.33), 6.15, 5.2, 5.32, 3.08)
    panel.port(1637.14, 433.98, 12.53, 11.82)
    panel.elbow('down', (445.33, 1648.48), (460.7, 1693.88), 5.91, 5.2, 5.32, 3.07)
    panel.elbow('down', (437.53, 1658.41), (448.88, 1752.04), 7.57, 4.73, 4.73, 3.9)
    panel.port(1637.37, 429.25, 13.0, 8.98)
    panel.elbow('down', (437.76, 1650.61), (450.77, 1691.99), 8.03, 5.2, 5.32, 4.02)
    panel.arrow(1719.65, 489.07, 23.64, 25.77, 'down')
    panel.arrow(1595.52, 490.49, 23.64, 25.77, 'down')
    panel.pe(1584.81, 517.92, 71.48, 50.22, '(0,0)', 19.57, 45.57)
    panel.pe(1704.41, 517.92, 71.52, 52.49, '(0,1)', 20.76, 46.77)
    panel.pe(1585.83, 578.21, 70.3, 47.29, '(1,0)', 18.14, 44.15)
    panel.pe(1704.41, 578.21, 71.52, 49.65, '(1,1)', 19.24, 45.25)
    panel.label(1503.83, 670.4, '(2e) MCast-Group-Cbar', 'title')
    panel.label(1503.81, 401.16, 'c>1; g>1; i>o; m=1;', 'condition')


def draw_panel_3a(panel):
    panel.port(21.81, 793.84, 21.52, 10.88)
    panel.port(21.81, 856.02, 21.52, 10.88)
    panel.arrow(160.13, 791.94, 25.77, 23.64, 'right')
    panel.arrow(160.36, 851.05, 26.01, 23.64, 'right')
    panel.arrow(47.11, 788.4, 25.77, 23.64, 'right')
    panel.arrow(47.11, 849.63, 25.77, 23.64, 'right')
    panel.pe(76.19, 778.63, 82.28, 52.56, '(0,0)', 20.69, 46.7)
    panel.pe(187.45, 778.63, 83.64, 52.9, '(0,1)', 20.91, 46.92)
    panel.pe(76.19, 836.63, 80.62, 55.33, '(1,0)', 22.13, 48.14)
    panel.pe(189.42, 837.05, 80.98, 55.46, '(1,1)', 22.21, 48.22)
    panel.label(79.95, 976.71, '(3a) Systolic', 'title', font_size=28.86)
    panel.label(35.94, 715.42, 'c=1; g=1; i=o; m>1;s=1;', 'condition')


def draw_panel_3b(panel):
    panel.crossbar(435.81, 770.19, 25.89, 131.46, 'X', 1.16, 76.82)
    panel.arrow(408.86, 778.23, 25.77, 23.64, 'right')
    panel.arrow(408.86, 806.13, 25.77, 23.64, 'right')
    panel.arrow(408.86, 831.67, 25.77, 23.64, 'right')
    panel.arrow(408.86, 859.8, 25.77, 23.64, 'right')
    panel.port(381.9, 784.61, 21.75, 10.88)
    panel.port(381.9, 813.7, 21.75, 10.88)
    panel.port(381.9, 838.05, 21.75, 10.88)
    panel.port(381.9, 866.89, 21.75, 10.88)
    panel.arrow(570.58, 800.69, 25.77, 23.64, 'right')
    panel.arrow(570.58, 861.93, 25.77, 23.64, 'right')
    panel.arrow(467.73, 800.69, 25.77, 23.64, 'right')
    panel.arrow(467.73, 861.93, 25.77, 23.64, 'right')
    panel.pe(496.81, 776.79, 71.18, 60.09, '(0,0)', 24.51, 50.52)
    panel.pe(598.71, 776.99, 73.53, 60.88, '(0,1)', 24.84, 50.85)
    panel.pe(496.81, 842.07, 71.18, 61.24, '(1,0)', 24.99, 51.0)
    panel.pe(598.71, 843.96, 73.31, 61.49, '(1,1)', 25.19, 51.19)
    panel.label(396.19, 976.71, '(3b) Cbar-Systolic', 'title', font_size=28.86)
    panel.label(396.19, 711.67, 'c=1; g=1; i>o; m>1;s=1;', 'condition')


def draw_panel_3c(panel):
    panel.elbow('right', (943.67, 801.4), (976.77, 922.22), 5.44, 9.69, 9.69, 2.72)
    panel.elbow('right', (960.22, 801.17), (976.77, 846.8), 7.56, 6.14, 9.81, 3.79)
    panel.elbow('right', (829.0, 801.4), (861.87, 922.22), 5.44, 9.7, 9.69, 2.72)
    panel.elbow('right', (843.66, 801.17), (861.87, 846.8), 5.67, 5.92, 9.81, 2.83)
    panel.port(761.14, 741.58, 20.1, 9.22)
    panel.elbow('down', (750.33, 782.42), (772.79, 855.95), 8.75, 7.8, 7.81, 4.38)
    panel.port(753.34, 733.78, 20.1, 9.22)
    panel.elbow('down', (742.53, 774.62), (764.75, 847.92), 8.75, 7.56, 7.81, 4.38)
    panel.elbow('down', (732.13, 768.0), (754.59, 841.3), 8.75, 7.8, 7.69, 4.38)
    panel.elbow('down', (724.32, 760.2), (746.79, 833.73), 8.74, 7.81, 7.8, 4.49)
    panel.crossbar(784.01, 775.06, 103.15, 26.2, '×', 40.69, 0.98)
    panel.crossbar(919.76, 774.37, 103.14, 26.2, '×', 40.69, 0.98)
    panel.arrow(890.47, 776.1, 25.77, 23.64, 'right')
    panel.pe(862.57, 821.71, 70.24, 53.46, '(0,0)', 21.12, 47.13)
    panel.pe(980.32, 821.71, 69.98, 54.41, '(0,1)', 21.66, 47.67)
    panel.pe(862.77, 899.43, 69.16, 53.79, '(1,0)', 21.35, 47.35)
    panel.pe(980.32, 895.98, 68.33, 54.14, '(1,1)', 21.46, 47.47)
    panel.port(747.19, 722.91, 20.1, 9.22)
    panel.port(743.65, 715.34, 20.1, 9.22)
    panel.label(737.46, 976.68, '(3c) Mcast-Systolic-Cbar', 'title')
    panel.label(778.58, 707.64, 'c>1; g>1; i>o; m>1;s=1;', 'condition')


def draw_panel_3d(panel):
    panel.pe(1209.42, 780.6, 70.22, 53.01, '(0,0)', 21.01, 47.02)
    panel.pe(1310.15, 780.6, 69.28, 54.68, '(0,1)', 21.78, 47.79)
    panel.pe(1210.61, 894.98, 68.33, 54.68, '(1,0)', 21.78, 47.79)
    panel.pe(1310.15, 892.61, 69.98, 57.04, '(1,1)', 22.98, 48.99)
    panel.elbow('down', (749.62, 1168.52), (776.1, 1247.02), 10.4, 9.22, 9.22, 5.2)
    panel.elbow('down', (865.24, 1160.01), (891.72, 1244.89), 10.4, 9.22, 9.22, 5.2)
    panel.crossbar(1153.15, 719.33, 26.24, 71.91, 'X', 1.3, 46.99)
    panel.arrow(1128.56, 725.74, 25.77, 23.64, 'right')
    panel.arrow(1128.56, 753.41, 25.77, 23.64, 'right')
    panel.arrow(1127.38, 821.74, 25.77, 23.64, 'right')
    panel.arrow(1127.38, 850.11, 25.77, 23.64, 'right')
    panel.port(1106.34, 732.13, 21.52, 10.64)
    panel.port(1105.63, 760.03, 21.75, 10.64)
    panel.port(1104.45, 828.36, 21.75, 10.88)
    panel.port(1104.45, 857.2, 21.75, 10.88)
    panel.crossbar(1154.34, 814.17, 26.24, 71.88, 'X', 1.29, 47.02)
    panel.arrow(1282.01, 795.73, 26.01, 23.64, 'right')
    panel.arrow(1281.77, 911.82, 25.77, 23.64, 'right')
    panel.label(1112.44, 976.71, '(3d) Group-Cbar-Systolic', 'title', font_size=28.86)
    panel.label(1112.41, 712.07, 'c=1; g>1; i>o; m>1;s=1;', 'condition')


def draw_panel_3e(panel):
    panel.elbow('right', (1698.14, 792.89), (1731.0, 899.52), 5.44, 9.46, 9.57, 2.71)
    panel.elbow('right', (1569.52, 792.89), (1613.73, 902.83), 7.1, 13.01, 12.77, 3.55)
    panel.port(1512.77, 739.93, 12.77, 10.88)
    panel.elbow('down', (750.33, 1525.54), (765.23, 1570.22), 9.22, 6.15, 6.03, 4.73)
    panel.port(1504.97, 730.23, 12.77, 11.82)
    panel.elbow('down', (741.82, 1517.5), (758.84, 1561.24), 11.59, 7.09, 7.09, 5.79)
    panel.crossbar(1529.08, 766.88, 53.98, 26.25, '×', 16.05, 0.98)
    panel.crossbar(1605.22, 767.27, 54.0, 26.2, '×', 16.07, 0.99)
    panel.crossbar(1669.46, 764.99, 53.98, 26.32, '×', 15.96, 1.1)
    panel.crossbar(1746.5, 766.09, 53.89, 26.2, '×', 15.96, 0.99)
    panel.port(1634.53, 736.38, 12.77, 10.88)
    panel.elbow('down', (747.02, 1649.43), (763.34, 1693.41), 10.64, 6.62, 6.86, 5.2)
    panel.port(1628.15, 728.82, 12.53, 10.88)
    panel.elbow('down', (739.93, 1641.39), (755.53, 1685.61), 10.88, 6.62, 6.62, 5.43)
    panel.arrow(1627.68, 797.62, 15.37, 21.28, 'down')
    panel.pe(1613.65, 822.92, 69.12, 53.67, '(0,0)', 21.2, 47.2)
    panel.pe(1733.25, 822.1, 71.52, 52.41, '(0,1)', 20.68, 46.69)
    panel.pe(1614.67, 883.21, 69.04, 51.78, '(1,0)', 20.32, 46.32)
    panel.pe(1733.25, 882.39, 72.01, 54.49, '(1,1)', 21.67, 47.68)
    panel.arrow(1585.36, 772.79, 17.73, 16.79, 'right')
    panel.arrow(1762.92, 795.49, 15.37, 21.28, 'down')
    panel.arrow(1726.04, 770.67, 17.73, 17.02, 'right')
    panel.label(1503.83, 976.71, '(3e) Systolic-Group-Cbar', 'title', font_size=28.86)
    panel.label(1503.81, 712.07, 'c>1; g>1; i>o; m=1;s=1;', 'condition')


def draw_legend(panel):
    panel.elbow('down', (104.39, 1679.46), (130.16, 1752.28), 9.93, 8.98, 8.87, 5.09)
    panel.elbow('down', (104.39, 1614.44), (130.16, 1699.55), 9.93, 8.98, 8.99, 5.09)
    panel.elbow('down', (216.93, 1679.46), (243.42, 1752.04), 10.4, 9.23, 9.22, 5.2)
    panel.elbow('down', (216.93, 1614.44), (243.42, 1699.32), 10.4, 9.23, 9.22, 5.2)
    panel.crossbar(1613.26, 63.94, 26.48, 71.9, 'X', 1.38, 47.0)
    panel.arrow(1586.07, 183.36, 25.77, 23.64, 'right')
    panel.arrow(1586.07, 211.73, 25.77, 23.64, 'right')
    panel.crossbar(1614.2, 176.25, 26.24, 71.9, 'X', 1.32, 46.99)
    panel.corner(1576.84, 78.15, 22.22, 45.63, 11.12, 34.52)
    panel.arrow(1566.44, 68.22, 44.21, 23.64, 'right')
    panel.arrow(1576.61, 106.28, 35.23, 23.64, 'right')
    panel.label(1564.79, 321.26, 'Sparse Network', 'title')
    panel.label(1570.7, 355.94, 'Configurations', 'title')
    panel.label(1649.12, 278.51, 'multicast m', 'condition')
    panel.label(1595.59, 41.63, 'groups g', 'condition')
    panel.label(1545.77, 165.61, 'input i:output o', 'condition')
    panel.label(1490.31, 84.43, 'copy c', 'condition')


PANELS = (
    draw_panel_1a, draw_panel_1b, draw_panel_1c, draw_panel_1d, draw_legend,
    draw_panel_2a, draw_panel_2b, draw_panel_2c, draw_panel_2d, draw_panel_2e,
    draw_panel_3a, draw_panel_3b, draw_panel_3c, draw_panel_3d, draw_panel_3e,
)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    ET.SubElement(root, "title").text = "Design space of sparse networks with a 2×2 PE array"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for draw in PANELS:
        draw(Panel(root, draw.__name__.removeprefix("draw_").replace("_", "-")))
    rules = element(root, "g", id="row-dividers")
    for y in LAYOUT["row_rules"]:
        element(rules, "line", x1=LAYOUT["rule_start"], x2=LAYOUT["rule_end"],
                y1=y, y2=y, stroke=PALETTE["edge"], stroke_width=LAYOUT["outline"],
                stroke_dasharray="7.88 5.91")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
