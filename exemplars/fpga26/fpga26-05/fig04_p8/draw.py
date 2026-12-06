"""Generate an editable cost–throughput plot with Python's standard library."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "grid": "#B0B0B0",
    "guide": "#808080", "legend_border": "#CECECE",
    "gpu_fill": "#87CEEB", "gpu_edge": "#0000FF",
    "cxl_fill": "#FFD700", "cxl_edge": "#FFA500",
}
FONTS = {"family": "DejaVu Sans", "title": 24.7, "axis": 21.1,
         "tick": 17.65, "legend": 19.4}
LAYOUT = {"width": 1015, "height": 758, "left": 116.48, "right": 984.94,
          "top": 49.57, "bottom": 684.56, "xmax": 12, "ymax": 12000,
          "x_step": 2, "y_step": 2000, "marker_radius": 10.65,
          "legend": (126.2, 59.2, 186.9, 62.6)}
LABELS = {"title": "Cost-Performance Trade-off", "x": "Normalized Infrastructure Cost",
          "y": "Throughput (tokens/s)"}
# Coordinates recovered from the centers of the plotted symbols.
SERIES = [
    ("gpu", "GPU-Only", "circle", [(1, 490), (2, 980), (4, 1820), (8, 3500)]),
    ("cxl", "CXL-SpecKV", "square", [(1.37, 1520), (2.74, 3030),
                                     (5.48, 6000), (10.96, 11475)]),
]
GUIDE_SLOPES = (500, 1000, 1500)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): f"{v:.5f}".rstrip("0").rstrip(".") if isinstance(v, float)
        else str(v) for key, v in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, start, end, color, width, **style):
    return element(parent, "line", x1=start[0], y1=start[1], x2=end[0], y2=end[1],
                   stroke=color, stroke_width=width, **style)


def project(cost, throughput):
    l = LAYOUT
    return (l["left"] + (l["right"] - l["left"]) * cost / l["xmax"],
            l["bottom"] - (l["bottom"] - l["top"]) * throughput / l["ymax"])


def label(parent, value, x, y, role, anchor="middle", **style):
    node = element(parent, "text", x=x, y=y, text_anchor=anchor, font_size=FONTS[role],
                   font_weight="bold" if role in ("title", "axis") else "normal", **style)
    node.text = str(value)


def marker(parent, key, shape, x, y):
    r = LAYOUT["marker_radius"]
    style = dict(fill=PALETTE[key + "_fill"], stroke=PALETTE[key + "_edge"],
                 stroke_width=3.53, stroke_linejoin="round")
    if shape == "circle":
        element(parent, "circle", cx=x, cy=y, r=r, **style)
    else:
        element(parent, "rect", x=x-r, y=y-r, width=2*r, height=2*r, **style)


def draw_plot(svg):
    l = LAYOUT
    marks = group(svg, "configuration-markers")
    for key, _, shape, data in SERIES:
        series_group = group(marks, key + "-points")
        for cost, rate in data:
            marker(series_group, key, shape, *project(cost, rate))

    grid = group(svg, "grid")
    for n in range(l["x_step"], l["xmax"], l["x_step"]):
        line(grid, project(n, 0), project(n, l["ymax"]), PALETTE["grid"], 1.41, opacity=.3)
    for n in range(l["y_step"], l["ymax"], l["y_step"]):
        line(grid, project(0, n), project(l["xmax"], n), PALETTE["grid"], 1.41, opacity=.3)

    guides = group(svg, "constant-throughput-per-cost")
    for slope in GUIDE_SLOPES:
        end = min(11, l["ymax"]/slope)
        line(guides, project(.5, .5*slope), project(end, end*slope),
             PALETTE["guide"], 1.76, opacity=.3, stroke_dasharray="1.76 2.906")
    trends = group(svg, "configuration-trends")
    for key, _, _, data in SERIES:
        points = " ".join(f"{x:.3f},{y:.3f}" for x, y in (project(*p) for p in data))
        element(trends, "polyline", id=key + "-trend", points=points, fill="none",
                stroke=PALETTE[key+"_edge"], opacity=.5, stroke_width=2.65,
                stroke_dasharray="9.78 4.217")


def draw_axes(svg):
    l = LAYOUT
    axes = group(svg, "axes-and-ticks")
    x0, y0 = project(0, 0)
    x1, y1 = project(l["xmax"], l["ymax"])
    element(axes, "rect", x=x0, y=y1, width=x1-x0, height=y0-y1, fill="none",
            stroke=PALETTE["ink"], stroke_width=1.41)
    for n in range(0, l["xmax"]+1, l["x_step"]):
        x, y = project(n, 0)
        line(axes, (x,y), (x,y+6.2), PALETTE["ink"], 1.41)
        label(axes, n, x, y+25.4, "tick")
    for n in range(0, l["ymax"]+1, l["y_step"]):
        x, y = project(0, n)
        line(axes, (x,y), (x-6.2,y), PALETTE["ink"], 1.41)
        label(axes, n, x-12.3, y+6.4, "tick", "end")
    titles = group(svg, "titles")
    label(titles, LABELS["title"], (x0+x1)/2, y1-10.6, "title")
    label(titles, LABELS["x"], (x0+x1)/2, y0+52.37, "axis")
    label(titles, LABELS["y"], 0, 0, "axis",
          transform=f"translate(37.1 {(y0+y1)/2}) rotate(-90)")


def draw_legend(svg):
    legend = group(svg, "legend")
    x, y, w, h = LAYOUT["legend"]
    element(legend, "rect", x=x, y=y, width=w, height=h, rx=4, fill=PALETTE["paper"],
            fill_opacity=.8, stroke=PALETTE["legend_border"], stroke_width=1.35)
    for i, (key, name, shape, _) in enumerate(SERIES):
        cy = y+17.55+i*28.25
        marker(legend, key, shape, x+27.1, cy)
        label(legend, name, x+61.8, cy+5.30, "legend", "start")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["family"]})
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    draw_plot(svg)
    draw_axes(svg)
    draw_legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
