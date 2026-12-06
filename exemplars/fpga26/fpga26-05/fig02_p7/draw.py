"""Generate the editable SVG for the prediction-horizon experiment."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#e7e7e7",
    "legend_edge": "#d5d6d5", "blue": "#1f77b4", "orange": "#ff7f0e",
    "green": "#2ca02c", "red": "#d62728",
}
FONTS = {"family": "DejaVu Sans", "title": 24.64, "axis": 21.12, "tick": 17.6}
LAYOUT = {
    "width": 1017, "height": 633, "plot": (94.06, 49.65, 996.12, 557.78),
    "range": (75, 100), "tick_step": 5, "x_margin": 0.05,
    "legend": (102.85, 440.48, 212.27, 108.58), "row": 25.77,
    "marker_radius": 7.92, "line_width": 3.52,
}
HORIZONS = [1, 2, 4, 8, 16]
TITLE = "Token Prediction Accuracy vs. Prediction Horizon"
X_LABEL = "Prediction Horizon (k)"
Y_LABEL = "Top-k Accuracy (%)"
# Percentages estimated from the positions of the plotted observations.
SERIES = [
    ("Chatbot", "blue", "circle", [98.49, 96.375, 96.735, 90.405, 84.345]),
    ("Summarization", "orange", "square", [96.09, 95.34, 95.47, 90.70, 82.83]),
    ("Code Generation", "green", "triangle", [96.09, 94.515, 92.115, 87.27, 77.94]),
    ("QA", "red", "diamond", [98.93, 97.165, 94.45, 92.035, 84.84]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, color, width):
    element(parent, "line", x1=x1, x2=x2, y1=y1, y2=y2,
            stroke=PALETTE[color], stroke_width=width)


def label(parent, x, y, value, role="tick", anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, font_family=FONTS["family"],
            font_size=FONTS[role], font_weight="normal" if role == "tick" else "bold",
            text_anchor=anchor, **attrs).text = str(value)


def marker(parent, shape, x, y, color):
    r = LAYOUT["marker_radius"]
    style = {"fill": PALETTE[color]}
    if shape == "circle":
        element(parent, "circle", cx=x, cy=y, r=r, **style)
    elif shape == "square":
        element(parent, "rect", x=x-r, y=y-r, width=2*r, height=2*r, **style)
    else:
        points = ([(0, -1.12), (1.06, 1.02), (-1.06, 1.02)] if shape == "triangle"
                  else [(0, -1.49), (.88, 0), (0, 1.49), (-.88, 0)])
        element(parent, "polygon", points=" ".join(
            f"{x+dx*r:.3f},{y+dy*r:.3f}" for dx, dy in points), **style)


def draw():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = TITLE
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    left, top, right, bottom = LAYOUT["plot"]
    low, high = LAYOUT["range"]
    margin = LAYOUT["x_margin"]
    xs = [left + (right-left)*(margin+i/(len(HORIZONS)-1))/(1+2*margin)
          for i in range(len(HORIZONS))]

    def y_at(value):
        return bottom - (value-low)/(high-low)*(bottom-top)

    grid = group(root, "grid")
    axes = group(root, "axes")
    for x, k in zip(xs, HORIZONS):
        line(grid, x, top, x, bottom, "grid", 1.41)
        line(axes, x, bottom, x, bottom+6.15, "ink", 1.41)
        label(axes, x, bottom+26.25, k)
    for value in range(low, high+1, LAYOUT["tick_step"]):
        y = y_at(value)
        line(grid, left, y, right, y, "grid", 1.41)
        line(axes, left-6.15, y, left, y, "ink", 1.41)
        label(axes, left-12.35, y+6.73, value, anchor="end")
    element(axes, "rect", x=left, y=top, width=right-left, height=bottom-top,
            fill="none", stroke=PALETTE["ink"], stroke_width=1.42)

    titles = group(root, "titles")
    label(titles, (left+right)/2, 39, TITLE, "title")
    label(titles, (left+right)/2, 610.05, X_LABEL, "axis")
    label(titles, 0, 0, Y_LABEL, "axis",
          transform=f"translate(37 {(top+bottom)/2}) rotate(-90)")

    data = group(root, "workloads")
    for name, color, shape, values in SERIES:
        series = group(data, name.lower().replace(" ", "-"))
        points = list(zip(xs, map(y_at, values)))
        element(series, "polyline", points=" ".join(f"{x:.3f},{y:.3f}" for x,y in points),
                fill="none", stroke=PALETTE[color], stroke_width=LAYOUT["line_width"],
                stroke_linejoin="round")
        for x, y in points:
            marker(series, shape, x, y, color)

    legend = group(root, "legend")
    x, y, width, height = LAYOUT["legend"]
    element(legend, "rect", x=x, y=y, width=width, height=height, rx=3.5,
            fill=PALETTE["paper"], fill_opacity=.8, stroke=PALETTE["legend_edge"],
            stroke_width=1.41)
    for i, (name, color, shape, _) in enumerate(SERIES):
        cy = y+14.18+i*LAYOUT["row"]
        line(legend, x+5.35, cy, x+44.1, cy, color, LAYOUT["line_width"])
        marker(legend, shape, x+24.72, cy, color)
        label(legend, x+56.35, cy+6.07, name, anchor="start")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    draw()
