"""Draw KANELÉ Figure 6 with editable SVG geometry. Run with python3 draw.py."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#cecfce",
               legend_edge="#cccccc", LUT="#1f77b4", FF="#ff7f0e")
FONTS = dict(family="DejaVu Serif", tick=19.614, legend=24.517,
             label=29.421, resource=34.324)
LAYOUT = dict(width=2108, height=517, left=135.095, top=57.423,
              plot_width=406.1805, plot_height=359.1753, panel_step=514.9794,
              margin=0.05, tick_length=8.581, axis_stroke=1.9614,
              data_stroke=3.4324, marker_radius=6.865)

@dataclass(frozen=True)
class Panel:
    label: str
    x: tuple
    lut: tuple
    ff: tuple
    xticks: tuple
    yticks: range
    legend_right: bool = False
    reverse: bool = False

PANELS = (
    Panel("Accuracy (%)", (69.60, 73.13, 74.53, 75.27, 76.00),
          (166, 403, 625, 709, 1232), (135, 342, 517, 652, 900),
          (70, 72, 74, 76), range(200, 1201, 200)),
    Panel("Pruning Percentage (%)", (0, 26.19, 52.38, 66.07, 85.12, 95.83),
          (1570, 1263, 930, 668, 220, 48), (1248, 1075, 827, 604, 296, 72),
          (0, 20, 40, 60, 80, 100), range(0, 1601, 200), True),
    Panel("Hidden Layer Width", (1, 2, 4, 8, 16, 32, 64),
          (158, 377, 821, 1629, 3044, 6210, 12455),
          (178, 319, 640, 1284, 2417, 4941, 9464),
          (0, 20, 40, 60), range(0, 12001, 2000)),
    Panel("Model Bitwidth", (12, 10, 8, 6, 4, 2), (61297, 14403, 4025, 1496, 859, 338),
          (2930, 2018, 1567, 1191, 720, 378), (12, 10, 8, 6, 4, 2),
          range(0, 60001, 10000), True, True),
)

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })

def line(g, x1, y1, x2, y2, **style):
    return element(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, **style)

def label(g, x, y, value, role, anchor="middle", **style):
    element(g, "text", x=x, y=y, font_size=FONTS[role], text_anchor=anchor,
            fill=PALETTE["ink"], stroke="none", **style).text = str(value)

def scale(values, start, end):
    low, high = min(values), max(values)
    pad = (high - low) * LAYOUT["margin"]
    return lambda value: start + (end - start) * (value - low + pad) / (high - low + 2 * pad)

def point_list(points):
    return " ".join(f"{x:.4f},{y:.4f}" for x, y in points)

def marker(g, x, y, series):
    r = LAYOUT["marker_radius"]
    if series == "LUT":
        element(g, "circle", cx=x, cy=y, r=r, fill=PALETTE[series])
    else:
        element(g, "polygon", points=point_list([(x,y-r), (x+r,y+r), (x-r,y+r)]),
                fill=PALETTE[series])

def series_line(g, points, series):
    style = dict(stroke_linecap="square") if series == "LUT" else dict(stroke_dasharray="12.6998 5.4918")
    element(g, "polyline", points=point_list(points), fill="none", stroke=PALETTE[series],
            stroke_width=LAYOUT["data_stroke"], stroke_linejoin="round", **style)

def legend(g, x, y, key):
    group = element(g, "g", id=key+"-legend")
    element(group, "rect", x=x, y=y, width=140.32, height=79.3, rx=4.9,
            fill=PALETTE["paper"], fill_opacity=.8, stroke=PALETTE["legend_edge"],
            stroke_width=.588, stroke_opacity=.8)
    for i, name in enumerate(("LUT", "FF")):
        cy = y + 19.84 + i * 35.971
        series_line(group, [(x+9.807,cy), (x+58.84,cy)], name)
        marker(group, x+34.324, cy, name)
        label(group, x+78.455, cy+8.581, name, "legend", "start")

def draw_panel(svg, index, panel):
    letter = chr(ord("a")+index)
    key = f"panel-{letter}"
    g = element(svg, "g", id=key)
    left = LAYOUT["left"] + index*LAYOUT["panel_step"]
    top = LAYOUT["top"]
    right, bottom = left+LAYOUT["plot_width"], top+LAYOUT["plot_height"]
    sx = scale(panel.x, right, left) if panel.reverse else scale(panel.x, left, right)
    sy = scale(panel.lut+panel.ff, bottom, top)
    grid = element(g, "g", id=key+"-grid", stroke=PALETTE["grid"],
                   stroke_width=LAYOUT["axis_stroke"], stroke_dasharray="7.2571 3.1382")
    axes = element(g, "g", id=key+"-axes", stroke=PALETTE["ink"],
                   stroke_width=LAYOUT["axis_stroke"])
    for value in panel.xticks:
        x = sx(value)
        line(grid, x, bottom, x, top)
        line(axes, x, bottom, x, bottom+LAYOUT["tick_length"])
        label(axes, x, bottom+37.462, value, "tick")
    for value in panel.yticks:
        y = sy(value)
        line(grid, left, y, right, y)
        line(axes, left-LAYOUT["tick_length"], y, left, y)
        tick = f"{value//1000} k" if panel.yticks.step >= 1000 and value else str(value)
        label(axes, left-22.315, y+7.451, tick, "tick", "end")
    element(axes, "rect", x=left, y=top, width=right-left, height=bottom-top, fill="none")
    center = (left+right)/2
    label(g, center, top-14.46, f"({letter})", "label")
    label(g, center, bottom+73.49, panel.label, "label")
    if index == 0:
        label(g, 0, 0, "Resource Count", "resource",
              transform=f"translate({left-89.196} {(bottom+top)/2}) rotate(-90)")
    for name, values in [("LUT", panel.lut), ("FF", panel.ff)]:
        data = element(g, "g", id=f"{key}-{name}")
        points = [(sx(x), sy(y)) for x, y in zip(panel.x, values)]
        series_line(data, points, name)
        for x, y in points:
            marker(data, x, y, name)
    legend(g, right-152.58 if panel.legend_right else left+12.259, top+12.259, key)

def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["family"]})
    element(svg, "title").text = "KANELÉ FPGA resource ablation study on JSC OpenML"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    for index, panel in enumerate(PANELS):
        draw_panel(svg, index, panel)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)

if __name__ == "__main__":
    main()
