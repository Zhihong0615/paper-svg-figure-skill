"""Recreate FPL 2026 Fig. 7 with editable SVG geometry and live text."""
from pathlib import Path
from statistics import linear_regression
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#e3e3e3",
               green="#2ca02c", orange="#ff7f0e", blue="#1f77b4",
               legend_border="#cccccc")
FONTS = dict(family="DejaVu Serif", title=25.23, axis=21.05, small=19.4, tick=19.1)
LAYOUT = dict(width=1045, height=587, frame=(72.73, 109.89, 950.78, 399.63),
              first_x=116.04, x_scale=71.99, y_at_three=455.13, y_scale=88.42,
              legend=(82.6, 119.2, 201.0, 88.5), note=(575.45, 423.46, 425.0, 72.1))
CROSSINGS = (2, 4, 6, 8, 10, 12, 14)
# Latencies in microseconds reconstructed from the centers of the plotted markers.
SERIES = [
    (64, "green", "triangle", (4.54, 4.83, 5.195, 5.375, 5.81, 6.245, 6.70), 177),
    (48, "orange", "square", (3.56, 3.805, 4.09, 4.245, 4.575, 4.915, 5.265), 139),
    (32, "blue", "circle", (2.61, 2.795, 3.015, 3.14, 3.36, 3.595, 3.845), 101),
]
OVERHEAD_PERCENT = 3.9
TITLE = ("Latency Penalty of Crossing the PL-AIE Boundary",
         "(16 layers, batch=8, int8, VEK280)")


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def label(parent, x, y, value, size="small", anchor="middle", **attrs):
    node(parent, "text", x=x, y=y, font_size=FONTS[size], text_anchor=anchor, **attrs).text = value


def line(parent, x1, y1, x2, y2, **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def box(parent, bounds, **attrs):
    x, y, w, h = bounds
    return node(parent, "rect", x=x, y=y, width=w, height=h, **attrs)


def marker(parent, x, y, shape, color):
    radius = 7.15
    if shape == "circle":
        node(parent, "circle", cx=x, cy=y, r=radius, fill=color)
    elif shape == "square":
        box(parent, (x-radius, y-radius, 2*radius, 2*radius), fill=color)
    else:
        node(parent, "polygon", points=f"{x},{y-radius} {x+radius},{y+radius} {x-radius},{y+radius}", fill=color)


def px(crossings):
    return LAYOUT["first_x"]+(crossings-CROSSINGS[0])*LAYOUT["x_scale"]


def py(latency):
    return LAYOUT["y_at_three"]-(latency-3)*LAYOUT["y_scale"]


def axes(root):
    x, y, w, h = LAYOUT["frame"]
    grid = group(root, "grid")
    ticks = group(root, "axis-ticks")
    # Subpixel grid positions reflect snapping in the published raster.
    grid_dx = (0, .25, -.14)
    for index, count in enumerate(CROSSINGS):
        offset = grid_dx[index % len(grid_dx)]
        u = px(count)
        line(grid, u+offset, y, u+offset, y+h, stroke=PALETTE["grid"], stroke_width=1.15)
        line(ticks, u, y+h, u, y+h+5.7, stroke=PALETTE["ink"], stroke_width=1.35)
        label(ticks, u+0.5, 535.15, str(count), "tick")
    for value in range(3, 7):
        v = py(value)
        grid_y = v + {4: .09, 5: -.09}.get(value, 0)
        line(grid, x, grid_y, x+w, grid_y, stroke=PALETTE["grid"], stroke_width=1.15)
        line(ticks, x-5.7, v, x, v, stroke=PALETTE["ink"], stroke_width=1.35)
        label(ticks, 62.4, v+6.9, str(value), "tick", anchor="end")
    box(group(root, "axes-frame"), LAYOUT["frame"], fill="none", stroke=PALETTE["ink"], stroke_width=1.35)
    labels = group(root, "axis-labels")
    label(labels, x+w/2, 561.3, "Number of PL↔AIE Crossings", "axis")
    label(labels, 0, 0, "Latency (μs)", "axis", transform="translate(37.6 310.2) rotate(-90)")


def plot_series(root):
    for width, key, shape, values, _ in SERIES:
        g = group(root, f"latency-{width}")
        color = PALETTE[key]
        points = [(px(n), py(v)) for n, v in zip(CROSSINGS, values)]
        fit = linear_regression(CROSSINGS, values)
        ends = [(px(n), py(fit.slope*n+fit.intercept)) for n in (CROSSINGS[0], CROSSINGS[-1])]
        line(group(g, f"fit-{width}"), *ends[0], *ends[1], stroke=color, stroke_width=2.3, stroke_dasharray="9 4")
        node(g, "polyline", points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points),
             fill="none", stroke=color, stroke_width=4.05, stroke_linejoin="round")
        for x, y in points:
            marker(g, x, y, shape, color)


def annotations(root):
    legend = group(root, "legend")
    box(legend, LAYOUT["legend"], rx=3.6, fill=PALETTE["paper"], stroke=PALETTE["legend_border"], opacity=.8, stroke_width=1.5)
    note = group(root, "crossing-penalties")
    box(note, LAYOUT["note"], rx=5.2, fill=PALETTE["paper"], stroke=PALETTE["ink"], opacity=.8, stroke_width=1.6)
    for i, (width, key, shape, _, penalty) in enumerate(SERIES):
        color = PALETTE[key]
        y = 135.1+i*27.44
        line(legend, 88.9, y, 131.6, y, stroke=color, stroke_width=4.05)
        marker(legend, 110.25, y, shape, color)
        label(legend, 144.7, y+6.05, f"{width}×{width} layers", anchor="start")
        label(note, 581.25, 443.55+i*21.35, f"{width}×{width}:  {penalty} ns/crossing  ({OVERHEAD_PERCENT:g}% overhead)", anchor="start",
              **{"xml:space":"preserve"})


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}", attrib={"font-family":FONTS["family"]})
    box(root, (0, 0, w, h), fill=PALETTE["paper"])
    # Match the subpixel softness of the reference at its publication size.
    defs = node(root, "defs")
    smoothing = node(defs, "filter", id="print-antialias", color_interpolation_filters="sRGB")
    node(smoothing, "feGaussianBlur", stdDeviation=.35)
    chart = group(root, "chart")
    chart.set("filter", "url(#print-antialias)")
    title = group(chart, "title")
    for i, value in enumerate(TITLE):
        label(title, w/2+.25, 39.25+i*28.2, value, "title")
    axes(chart)
    plot_series(chart)
    annotations(chart)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
