"""Draw NetCilk Figure 12 with editable SVG text and parametric chart geometry."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#a5a6a5",
    "legend_edge": "#d6d6d6", "blue": "#1f77b3", "orange": "#ff7e0e",
    "green": "#2c9f2c", "red": "#d62728",
}
FONTS = {"family": "DejaVu Sans", "label": 18.6433, "title": 22.372}
LAYOUT = {
    "width": 2030, "height": 1074, "left": 94.723, "top": 49.355,
    "plot_width": 393.250, "plot_height": 262.600,
    "column_pitch": 498.347, "row_pitch": 342.810,
    "axis_weight": 1.4915, "line_weight": 2.7965, "marker_radius": 5.593,
}
DELAYS = (16, 32, 64, 128, 256, 512)
POLICIES = (16, 32, 64, 128)
SERIES = ((1, "blue", "circle"), (2, "orange", "square"),
          (4, "green", "triangle"), (8, "red", "cross"))
ROW_MINIMA = (20, 20, 15)
# Efficiencies digitized from the published vector polylines. Each panel has
# one tuple per FPGA configuration, ordered by increasing task delay.
EFFICIENCIES = (
    (
        (60.141, 82.27, 95.468, 99.288, 99.728, 99.795),
        (49.329, 60.145, 67.69, 79.044, 89.289, 98.049),
        (37.831, 46.294, 62.387, 75.816, 93.318, 99.195),
        (30.626, 42.7, 62.371, 82.837, 96.028, 99.313),
    ),
    (
        (60.141, 82.27, 95.468, 99.288, 99.728, 99.795),
        (56.842, 67.851, 81.393, 88.899, 97.728, 99.773),
        (46.928, 58.806, 75.247, 92.243, 99.187, 99.604),
        (45.691, 70.018, 86.686, 95.792, 98.849, 99.476),
    ),
    (
        (60.141, 82.27, 95.468, 99.288, 99.728, 99.795),
        (62.025, 76.333, 88.864, 97.202, 99.611, 99.778),
        (57.558, 73.403, 91.514, 98.205, 99.477, 99.771),
        (65.845, 81.989, 92.504, 98.38, 98.964, 99.458),
    ),
    (
        (60.141, 82.27, 95.468, 99.288, 99.728, 99.795),
        (69.492, 85.102, 95.729, 99.282, 99.711, 99.827),
        (79.487, 86.661, 96.681, 99.166, 99.624, 99.822),
        (76.28, 91.028, 96.523, 98.362, 99.274, 98.311),
    ),
    (
        (42.712, 64.774, 89.851, 99.037, 99.907, 99.926),
        (34.108, 56.708, 69.792, 81.246, 84.878, 94.952),
        (34.374, 52.441, 54.474, 68.677, 86.988, 98.002),
        (27.015, 40.545, 54.568, 77.641, 92.899, 99.107),
    ),
    (
        (42.712, 64.774, 89.851, 99.037, 99.907, 99.926),
        (35.938, 63.038, 76.667, 85.457, 95.888, 99.589),
        (42.905, 62.233, 69.575, 87.018, 97.253, 99.82),
        (47.915, 61.041, 83.813, 93.946, 98.776, 99.783),
    ),
    (
        (42.712, 64.774, 89.851, 99.037, 99.907, 99.926),
        (40.292, 72.257, 85.423, 95.382, 99.491, 99.914),
        (57.038, 75.362, 86.794, 96.474, 99.774, 99.907),
        (56.429, 82.306, 93.352, 97.934, 99.772, 99.831),
    ),
    (
        (42.712, 64.774, 89.851, 99.037, 99.907, 99.926),
        (45.192, 81.149, 92.973, 99.057, 99.868, 99.895),
        (52.805, 85.453, 95.488, 99.321, 99.844, 99.907),
        (59.775, 88.447, 97.026, 98.953, 99.686, 99.884),
    ),
    (
        (22.337, 44.482, 87.784, 96.249, 96.729, 97.22),
        (18.876, 38.756, 83.845, 94.871, 95.336, 95.885),
        (19.822, 36.231, 86.894, 94.41, 95.477, 95.729),
        (16.635, 36.967, 85.118, 93.773, 96.028, 95.98),
    ),
    (
        (22.337, 44.482, 87.784, 96.249, 96.729, 97.22),
        (20.594, 43.189, 92.817, 94.747, 95.9, 96.21),
        (19.005, 38.736, 91.191, 94.655, 95.618, 94.77),
        (19.165, 39.707, 87.943, 94.963, 95.997, 96.408),
    ),
    (
        (22.337, 44.482, 87.784, 96.249, 96.729, 97.22),
        (21.181, 44.211, 93.113, 95.305, 94.995, 96.385),
        (18.484, 37.752, 93.172, 93.893, 94.763, 94.832),
        (18.975, 39.685, 91.076, 95.057, 96.265, 95.775),
    ),
    (
        (22.337, 44.482, 87.784, 96.249, 96.729, 97.22),
        (22.133, 44.265, 93.773, 95.838, 95.399, 96.083),
        (18.731, 40.122, 91.133, 94.074, 95.838, 95.957),
        (17.449, 42.019, 93.352, 94.166, 95.697, 96.497),
    ),
)


def element(parent, tag, **attrs):
    """Translate Python attribute names to SVG and keep coordinates readable."""
    props = {key.replace("_", "-"): (f"{value:.4f}" if isinstance(value, float)
                                     else str(value)) for key, value in attrs.items()}
    return ET.SubElement(parent, tag, props)


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def line(parent, x1, y1, x2, y2, **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, x, y, value, anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, text_anchor=anchor, **attrs).text = str(value)


def marker(parent, x, y, kind, color):
    r = LAYOUT["marker_radius"]
    style = dict(fill=color, stroke=color, stroke_width=1.8643, stroke_linejoin="miter")
    if kind == "circle":
        element(parent, "circle", cx=x, cy=y, r=r, **style)
    elif kind == "square":
        element(parent, "rect", x=x-r, y=y-r, width=2*r, height=2*r, **style)
    elif kind == "triangle":
        element(parent, "polygon", points=f"{x},{y-r} {x-r},{y+r} {x+r},{y+r}",
                **style)
    else:
        element(parent, "path", d=f"M{x-r},{y+r}l{2*r},{-2*r} M{x-r},{y-r}l{2*r},{2*r}",
                stroke=color, stroke_width=1.8643)


def legend(panel, key, right, bottom):
    layer = group(panel, key+"-legend", transform=f"translate({right-143.405} {bottom-124.327})")
    element(layer, "rect", width=134.087, height=115.005, rx=3.729,
            fill=PALETTE["paper"], fill_opacity=0.8, stroke=PALETTE["legend_edge"],
            stroke_width=1.46)
    for i, (count, hue, shape) in enumerate(SERIES):
        y = 15.087 + 27.354*i
        color = PALETTE[hue]
        line(layer, 7.453, y, 44.744, y, stroke=color,
             stroke_width=LAYOUT["line_weight"], stroke_linecap="square")
        marker(layer, 26.10, y, shape, color)
        label(layer, 59.658, y+6.525, f"{count} FPGA", "start")


def draw_panel(root, defs, index, values):
    row, col = divmod(index, len(POLICIES))
    letter = chr(ord("a") + index)
    key = f"panel-{letter}"
    x = LAYOUT["left"] + col*LAYOUT["column_pitch"]
    y = LAYOUT["top"] + row*LAYOUT["row_pitch"]
    w, h = LAYOUT["plot_width"], LAYOUT["plot_height"]
    bottom = y+h
    panel = group(root, key)
    clip = element(defs, "clipPath", id=key+"-clip")
    element(clip, "rect", x=x, y=y, width=w, height=h)

    def delay_x(delay):
        return x + w*delay/max(DELAYS)

    def efficiency_y(percent):
        return bottom - h*(percent-ROW_MINIMA[row])/(101-ROW_MINIMA[row])

    grid = group(panel, key+"-grid", stroke=PALETTE["grid"], stroke_width=1.8643,
                 stroke_dasharray="6.898 2.983")
    axes = group(panel, key+"-axes")
    tick = dict(stroke=PALETTE["ink"], stroke_width=LAYOUT["axis_weight"])
    for delay in range(0, max(DELAYS)+1, 100):
        px = delay_x(delay)
        line(grid, px, bottom, px, y)
        line(axes, px, bottom, px, bottom+6.525, **tick)
        if row == len(ROW_MINIMA)-1:
            label(axes, px, bottom+27.204, delay)
    for percent in range(20, 101, 20):
        py = efficiency_y(percent)
        line(grid, x, py, x+w, py)
        line(axes, x, py, x-6.525, py, **tick)
        label(axes, x-13.055, py+7.08, percent, "end")

    label(axes, x+w/2, bottom+(52.694 if row == len(ROW_MINIMA)-1 else 28.141),
          "Task Delay (Cycles)")
    label(axes, 0, 0, "Efficiency (%)", transform=f"translate({x-59.80} {y+h/2}) rotate(-90)")
    label(panel, x+w/2, y-11.185 + (row-1)*0.15,
          f"({letter}) Benchmark {row+1}, {POLICIES[col]} tasks per request",
          font_size=FONTS["title"])
    curves = group(panel, key+"-curves", clip_path=f"url(#{key}-clip)")
    for (count, hue, shape), samples in zip(SERIES, values, strict=True):
        series = group(curves, f"{key}-{count}-fpga")
        pts = [(delay_x(t), efficiency_y(v)) for t,v in zip(DELAYS,samples,strict=True)]
        element(series, "polyline", points=" ".join(f"{a:.4f},{b:.4f}" for a,b in pts),
                fill="none", stroke=PALETTE[hue], stroke_width=LAYOUT["line_weight"],
                stroke_linejoin="round", stroke_linecap="square")
        for px,py in pts:
            marker(series, px, py, shape, PALETTE[hue])
    element(panel, "rect", x=x, y=y, width=w, height=h, fill="none", **tick)
    legend(panel, key, x+w, bottom)


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    root.set("font-family", FONTS["family"])
    root.set("font-size", str(FONTS["label"]))
    element(root, "title").text = "NetCilk scheduler efficiency across stealing policies"
    defs = element(root, "defs")
    element(root, "rect", width=width, height=height, fill=PALETTE["paper"])
    for index, values in enumerate(EFFICIENCIES):
        draw_panel(root, defs, index, values)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
