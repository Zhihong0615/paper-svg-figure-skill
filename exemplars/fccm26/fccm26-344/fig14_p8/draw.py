"""Draw the editable Figure 14 replica, using only the standard library."""
from math import log2
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#e7e7e7", vertical="#f7f7f7",
               border="#d2d2d2", ruiz="#4477a9", nepomuceno="#ee6677",
               tapa="#218733", fpga="#ccba44", simulation="#66ccee")
FONTS = dict(family="DejaVu Sans", label=17.8, tick=13.4)
LAYOUT = dict(width=995, height=501, left=61.38, right=974.39, top=21.21,
              bottom=437.93, first_x=147.38, column=247.02, unit_y=418.7,
              octave=126.65, mark_radius=7.42, legend=(70.45, 30.1, 292.6, 135.45))
CATEGORIES = (2, 3, 4, 8)
Y_TICKS = (1, 2, 3, 4, 8)
# Series offset is in categorical column units. Speedups are digitized estimates.
SERIES = [
    ("ruiz", "De Haro Ruiz et al.", "dash", -.30, {8: [8, 7.75, 7.14]}),
    ("nepomuceno", "Nepomuceno et al.", "dash", -.18,
     {2: [1.91, 1.88], 3: [2.91, 2.71], 4: [3.77, 3.49]}),
    ("tapa", "TAPA-CS", "dash", -.06,
     {2: [1.71, 1.67, 1.44, 1.36, 1.28], 3: [2.78, 2.23, 1.82, 1.83],
      4: [3.89, 3.26, 3.24, 2.58, 2.29]}),
    ("fpga", "Ours, NetCilk (FPGA)", "cross", .06, {2: [1.98, 1.97, 1.94]}),
    ("simulation", "Ours, NetCilk (simulation)", "cross", .18,
     {2: [1.95, 1.92, 1.90], 4: [3.93, 3.90, 3.70], 8: [7.84, 7.79, 7.49]})
]


def node(parent, tag, **attrs):
    def format_value(value):
        return f"{value:.5f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): format_value(v) for k, v in attrs.items()})


def line(parent, x1, y1, x2, y2, **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, x, y, content, size, anchor="middle", **attrs):
    node(parent, "text", x=x, y=y, font_size=size, text_anchor=anchor, **attrs).text = str(content)


def x_at(count, offset=0):
    return LAYOUT["first_x"] + LAYOUT["column"] * (CATEGORIES.index(count) + offset)


def y_at(speedup):
    return LAYOUT["unit_y"] - LAYOUT["octave"] * log2(speedup)


def axes(svg):
    l, r, t, b = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    grid = node(svg, "g", id="grid", stroke_width=1.09, stroke_dasharray="4.05 1.742")
    frame = node(svg, "g", id="axes")
    ticks = node(frame, "g", id="tick-marks", stroke=PALETTE["ink"], stroke_width=1.09)
    labels = node(frame, "g", id="tick-labels")
    for count in CATEGORIES:
        x = x_at(count)
        line(grid, x, b, x, t, stroke=PALETTE["vertical"])
        line(ticks, x, b, x, b+5)
        label(labels, x, 458.1, count, FONTS["tick"])
    for speedup in Y_TICKS:
        y = y_at(speedup)
        line(grid, l, y - (0.10 if speedup == 3 else 0), r, y - (0.10 if speedup == 3 else 0), stroke=PALETTE["grid"])
        line(ticks, l-5.3, y, l, y)
        label(labels, l-9.7, y+5.2, speedup, FONTS["tick"], "end")
    node(frame, "rect", x=l, y=t, width=r-l, height=b-t, fill="none",
         stroke=PALETTE["ink"], stroke_width=1.09)
    label(frame, (l+r)/2, 480.1, "Number of FPGAs", FONTS["label"])
    label(frame, 0, 0, "Speedup", FONTS["label"], transform=f"translate(34.1 {(b+t)/2}) rotate(-90)")


def marker(parent, x, y, shape, color):
    a = LAYOUT["mark_radius"]
    style = dict(stroke=PALETTE[color], stroke_width=1.4)
    if shape == "dash":
        line(parent, x-a, y, x+a, y, **style)
    else:
        for sign in (-1, 1):
            line(parent, x-a, y-sign*a, x+a, y+sign*a, **style)


def draw():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["family"]})
    node(svg, "title").text = "Multi-FPGA scalability comparison"
    node(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    axes(svg)
    data = node(svg, "g", id="speedup-measurements")
    legend = node(svg, "g", id="legend")
    x, y, width, height = LAYOUT["legend"]
    node(legend, "rect", x=x, y=y, width=width, height=height, rx=3.6,
         fill=PALETTE["paper"], fill_opacity=.8, stroke=PALETTE["border"], stroke_width=1)
    for i, (color, name, shape, offset, observations) in enumerate(SERIES):
        series = node(data, "g", id=f"series-{color}")
        for count, values in observations.items():
            for speedup in values:
                marker(series, x_at(count, offset), y_at(speedup), shape, color)
        row = node(legend, "g", id=f"legend-{color}")
        cy = y+15.9+i*26.06
        marker(row, x+24.74, cy, shape, color)
        label(row, x+56.62, cy+4.62, name, FONTS["label"], "start")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
