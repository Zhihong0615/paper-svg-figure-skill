"""Draw the two area–delay sweeps of TransDot Fig. 6 using only stdlib."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#d7d7d7",
    "border": "#d5d5d5", "blue": "#1f77b4", "orange": "#ff7f0e",
    "peach": "#ffbb78", "green": "#2ca02c", "mint": "#98df8a",
}
FONTS = {"plot": "DejaVu Sans", "caption": "Nimbus Roman"}


@dataclass(frozen=True)
class Panel:
    frame: tuple  # left, top, right, bottom (pixels)
    xlim: tuple
    ylim: tuple
    xticks: tuple
    yticks: tuple
    legend: tuple  # x, y, width, height
    size: float  # plot font in pixels
    line_width: float
    y_title: str
    title_origin: tuple  # start of rotated area label
    caption: str
    caption_x: float

    def x(self, delay):
        left, _, right, _ = self.frame
        return left + (right-left) * (delay-self.xlim[0]) / (self.xlim[1]-self.xlim[0])

    def y(self, area):
        _, top, _, bottom = self.frame
        return bottom - (bottom-top) * (area-self.ylim[0]) / (self.ylim[1]-self.ylim[0])


LAYOUT = {
    "canvas": (1062, 579),
    "shifters": Panel(
        (123.722, 134.779, 492.836, 424.443), (181.05, 619.95), (0, 1000),
        (200, 300, 400, 500, 600), tuple(range(0, 1001, 200)),
        (21.16, 20.73, 460.73, 103.09), 21.9055, 2.738,
        "Area", (42.06, 340.76), "(a) Reconfigurable shifters.", 74.53),
    "multipliers": Panel(
        (691.398, 182.495, 1019.211, 427.441), (804.68, 2056.92), (1000, 3100),
        (1000, 1500, 2000), tuple(range(1000, 3001, 500)),
        (564.60, 42.07, 476.875, 129.90), 21.0375, 3.156,
        "Cell Area", (612.97, 386.49), "(b) Multi-mode array multipliers.", 576.69),
}

# id, printed legend label, color key, symbol, samples (delay in ps, area in µm²).
SERIES = {
    "shifters": [
        ("single", "Base shifter (synthesized with >>)", "blue", "circle", [
            (201, 586.57), (250, 279.13), (300, 223.17), (350, 168.42),
            (400, 163.66), (450, 169.99), (500, 175.19), (550, 178.62),
            (600, 178.54),
        ]),
        ("multi-lane", "Base Multi-Lane shifter", "orange", "circle", [
            (229, 942), (250, 704.23), (300, 450.05), (350, 368.2),
            (400, 298.49), (450, 288.41), (500, 291.35), (550, 300.3),
            (600, 304.01),
        ]),
        ("barrel", "Reconfigurable Barrel shifter", "green", "circle", [
            (289, 504), (300, 450.09), (350, 293.41), (400, 219.74),
            (450, 188.13), (500, 182.08), (550, 179.63), (600, 181.96),
        ]),
    ],
    "multipliers": [
        ("separated", "Mutiplier+DP path", "orange", "circle", [
            (1501, 2510.93), (1600, 2091.12), (1700, 1899.19), (1800, 1566.92),
            (1900, 1267.94), (2000, 1272.74),
        ]),
        ("separated-piped", "Mutiplier+DP path (Piped)", "peach", "triangle", [
            (882.2, 3034), (900, 2364.77), (1000, 2163.37), (1100, 1692.76),
            (1200, 1509.06), (1300, 1680.74), (1399.9, 1299.55), (1500, 1371.81),
            (1600, 1435.19), (1700, 1458.98), (1799.9, 1270), (1900, 1329.27),
            (2000, 1232.74),
        ]),
        ("array", "Transdot Multi-mode Multiplier", "green", "circle", [
            (1381.5, 2681.64), (1500, 2125.75), (1600, 1770.13), (1700, 1612.03),
            (1800, 1502.89), (1900, 1361.2), (2000, 1203.11),
        ]),
        ("array-piped", "Transdot Multi-mode Multiplier (Piped)", "mint", "triangle", [
            (861.6, 2721.84), (900, 2390.45), (1000, 1820.81), (1100, 1801.98),
            (1200, 1588.85), (1300, 1484.7), (1399.9, 1395.35), (1500, 1324.87),
            (1600, 1318.02), (1700, 1233.59), (1800, 1220), (1900, 1198.11),
            (2000, 1176.54),
        ]),
    ],
}


def node(parent, tag, **attrs):
    values = {k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
              for k, v in attrs.items()}
    return ET.SubElement(parent, tag, values)


def line(parent, x1, y1, x2, y2, **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, x, y, value, **attrs):
    node(parent, "text", x=x, y=y, **attrs).text = value


def marker(parent, x, y, radius, symbol, color):
    if symbol == "circle":
        node(parent, "circle", cx=x, cy=y, r=radius*7/6, fill=color)
    else:
        points = [(x, y-radius), (x-radius, y+radius), (x+radius, y+radius)]
        node(parent, "polygon", points=point_list(points), fill=color,
             stroke=color, stroke_width=radius/3, stroke_linejoin="miter")


def point_list(points):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in points)


def axes(parent, name, panel):
    left, top, right, bottom = panel.frame
    size = panel.size
    grid = node(parent, "g", id=name+"-grid", stroke=PALETTE["grid"],
                stroke_width=size/15, stroke_dasharray=f"{size*.246667} {size*.106667}")
    ticks = node(parent, "g", id=name+"-ticks")
    tick_style = dict(stroke=PALETTE["ink"], stroke_width=size/15)
    for value in panel.xticks:
        x = panel.x(value)
        line(grid, x, bottom, x, top)
        line(ticks, x, bottom, x, bottom+size*7/24, **tick_style)
        label(ticks, x, bottom+size*1.34375+(0.25 if name == "multipliers" else 0), str(value), text_anchor="middle")
    for value in panel.yticks:
        y = panel.y(value)
        line(grid, left, y, right, y)
        line(ticks, left, y, left-size*7/24, y, **tick_style)
        label(ticks, left-size*7/12, y+size*.3802, str(value), text_anchor="end")

    node(parent, "rect", x=left, y=top, width=right-left, height=bottom-top,
         fill="none", **tick_style)
    labels = node(parent, "g", id=name+"-axis-labels")
    label(labels, (left+right)/2, bottom+size*2.646-(0.5 if name == "shifters" else 0), "Delay (ps)", text_anchor="middle")
    x, y = panel.title_origin
    vertical = node(labels, "g", transform=f"translate({x} {y}) rotate(-90)")
    label(vertical, 0, 0, panel.y_title + " (")
    unit_x = size*(3.031 if name == "shifters" else 5.218)
    # Shear the unit in its local coordinate system for math italic.
    unit = node(vertical, "g", transform=f"translate({unit_x} 0) skewX(-11)")
    label(unit, 0, 0, "μm")
    label(vertical, unit_x+size*1.657, -size*.383, "2", font_size=size*.7)
    label(vertical, unit_x+size*2.13, 0, ")")


def draw_panel(root, name):
    p = LAYOUT[name]
    panel = node(root, "g", id=name, font_family=FONTS["plot"], font_size=p.size)
    axes(panel, name, p)
    lx, ly, width, height = p.legend
    legend = node(panel, "g", id=name+"-legend")
    node(legend, "rect", x=lx, y=ly, width=width, height=height,
         rx=p.size*.2, fill=PALETTE["paper"], stroke=PALETTE["border"], stroke_width=p.size/12)
    for row, (key, text, color, symbol, samples) in enumerate(SERIES[name]):
        color = PALETTE[color]
        series = node(panel, "g", id=name+"-"+key)
        points = [(p.x(delay), p.y(area)) for delay, area in samples]
        node(series, "polyline", points=point_list(points), fill="none", stroke=color,
             stroke_width=p.line_width, stroke_linejoin="round")
        for x,y in points:
            marker(series, x, y, p.size/4, symbol, color)
        y = ly+p.size*(.8104+row*1.46875)
        line(legend, lx+p.size*.4, y, lx+p.size*2.4, y, stroke=color,
             stroke_width=p.line_width, stroke_linecap="square")
        marker(legend, lx+p.size*1.4, y, p.size/4, symbol, color)
        label(legend, lx+p.size*3.2, y+p.size*.35-.25, text)
    label(panel, p.caption_x+(.5 if name == "shifters" else -.25), 550.917, p.caption, id=name+"-caption",
          font_family=FONTS["caption"], font_size=33.209, word_spacing=3.32)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    node(root, "title").text = "Area–delay trade-offs of TransDot reconfigurable datapath components"
    node(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for name in SERIES:
        draw_panel(root, name)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
