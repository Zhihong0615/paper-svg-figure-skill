"""Generate an editable SVG of the normalized parameter sweep plot."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#bfbfbf", "tick": "#878787",
    "teal": "#1a9e77", "orange": "#d85f01", "purple": "#7470b3",
    "pink": "#e6288a", "green": "#66a61e",
}
FONTS = {
    "axis": "Nimbus Roman",
    "x_tick": "DejaVu Serif",
    "y_tick": "Liberation Serif",
    "legend": "Liberation Mono",
}
LAYOUT = {
    "width": 977, "height": 812, "left": 146.17, "right": 955.65,
    "top": 21.5, "bottom": 693.97, "xmin": -0.05, "xmax": 1.05,
    "ymin": 105, "ymax": 195, "frame_width": 1.67, "series_width": 3.33,
    "legend_bounds": (403.88, 422.37, 930.53, 672.97),
    "legend_first_y": 453.95, "legend_spacing": 46.84,
}


@dataclass(frozen=True)
class Series:
    name: str
    color: str
    symbol: str
    values: tuple


SERIES = (
    Series("stop_iter_lambda", "teal", "cross", (109,147,163,161,185,183,161,155,151,162)),
    Series("prob_sequential_port", "orange", "bar", (192,178,187,175,183)),
    Series("prob_sequential_module", "purple", "triangle", (184,188,187,186,191)),
    Series("start_input_lambda", "pink", "square", (167,173,168,167,157)),
    Series("start_undriven_lambda", "green", "circle", (178,166,172,174,159)),
)


def node(parent, tag, **attrs):
    """Make an SVG element using Python-friendly attribute names."""
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })


def line(parent, x1, y1, x2, y2, **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def frame(parent, bounds, **attrs):
    x, y, right, bottom = bounds
    return node(parent, "rect", x=x, y=y, width=right-x, height=bottom-y,
                stroke=PALETTE["ink"], stroke_width=LAYOUT["frame_width"], **attrs)


def label(parent, x, y, content, size, family="axis", anchor="middle", **attrs):
    node(parent, "text", x=x, y=y, font_family=FONTS[family], font_size=size,
         text_anchor=anchor, **attrs).text = content


def map_value(value, low, high, start, end):
    return start + (end-start) * (value-low) / (high-low)


def xcoord(x):
    return map_value(x, LAYOUT["xmin"], LAYOUT["xmax"], LAYOUT["left"], LAYOUT["right"])


def ycoord(y):
    return map_value(y, LAYOUT["ymin"], LAYOUT["ymax"], LAYOUT["bottom"], LAYOUT["top"])


def scaled_label(parent, x, y, content, size, stretch, rotation=0, **attrs):
    transform = f"translate({x:.4f} {y:.4f}) rotate({rotation}) scale({stretch} 1)"
    label(parent, 0, 0, content, size, transform=transform, **attrs)


def draw_axes(root):
    axes = node(root, "g", id="axes")
    grid = node(axes, "g", id="horizontal-grid", stroke=PALETTE["grid"], stroke_width=1.67)
    ticks = node(axes, "g", id="tick-marks", stroke=PALETTE["tick"], stroke_width=0.86)
    numbers = node(axes, "g", id="tick-labels")
    left, right, top, bottom = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    for value in range(120, 181, 20):
        y = ycoord(value)
        line(grid, left, y, right, y)
        line(ticks, left, y, left+18, y)
        line(ticks, right-18, y, right, y)
        scaled_label(numbers, left-13.7, y+11.35, str(value), 33.76, 1.002, family="y_tick", anchor="end")
    for i in range(6):
        x = xcoord(i/5)
        line(ticks, x, top, x, top+18)
        line(ticks, x, bottom-18, x, bottom)
        scaled_label(numbers, x, 730, f"{i/5:g}", 30.56, .9294, family="x_tick")
    frame(axes, (left, top, right, bottom), fill="none")
    titles = node(axes, "g", id="axis-titles")
    scaled_label(titles, xcoord(.5), 783, "Normalised sweep position (0=lowest, 1=highest)", 35.81, 1.0611)
    scaled_label(titles, 46, 358.34, "Unique optimisation combinations", 35.78, 1.072, rotation=-90)


def draw_symbol(parent, symbol, x, y, radius=8.33):
    mark = node(parent, "g", transform=f"translate({x:.4f} {y:.4f})")
    r = radius
    if symbol == "cross":
        d = r * 0.7071
        line(mark, -d, -d, d, d)
        line(mark, -d, d, d, -d)
    elif symbol == "bar":
        line(mark, 0, -r, 0, r)
    elif symbol == "triangle":
        node(mark, "polygon", points=f"0,{-r} {r*.866},{r/2} {-r*.866},{r/2}")
    elif symbol == "square":
        node(mark, "rect", x=-r, y=-r, width=2*r, height=2*r)
    elif symbol == "circle":
        node(mark, "circle", cx=0, cy=0, r=r)


def series_group(parent, data, prefix):
    return node(parent, "g", id=prefix+data.name, fill="none",
                stroke=PALETTE[data.color], stroke_width=LAYOUT["series_width"])


def draw_series(root):
    plots = node(root, "g", id="sweep-series")
    for data in SERIES:
        group = series_group(plots, data, "series-")
        points = [(xcoord(i/(len(data.values)-1)), ycoord(v)) for i, v in enumerate(data.values)]
        node(group, "polyline", points=" ".join(f"{x:.4f},{y:.4f}" for x, y in points))
        for x, y in points:
            draw_symbol(group, data.symbol, x, y)


def draw_legend(root):
    legend = node(root, "g", id="legend")
    frame(legend, LAYOUT["legend_bounds"], fill=PALETTE["paper"])
    for i, data in enumerate(SERIES):
        y = LAYOUT["legend_first_y"] + i * LAYOUT["legend_spacing"]
        group = series_group(legend, data, "key-")
        line(group, 418, y, 488.8, y)
        draw_symbol(group, data.symbol, 453.4, y)
        scaled_label(legend, 704.21, y+9.48, data.name, 32.79, .9498, family="legend")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    node(root, "title").text = "Unique optimisation combinations by normalised sweep position"
    node(root, "rect", id="background", width=w, height=h, fill=PALETTE["paper"])
    draw_axes(root)
    draw_series(root)
    draw_legend(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
