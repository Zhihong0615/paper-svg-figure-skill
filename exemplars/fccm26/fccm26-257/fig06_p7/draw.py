"""Draw the ImageHD execution-time comparison as an editable SVG."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "spectral": "#5579B4",
    "gpu": "#C6565A", "fpga": "#5DAC6F", "grid_on_white": "#E3E3E3",
}
FONTS = {"family": "DejaVu Sans", "axis": 22.9, "tick": 19.7, "value": 17.85}
LAYOUT = {
    "width": 855, "height": 451, "left": 85.59, "right": 833.65,
    "top": 45, "bottom": 404.07, "ymax": 35, "ticks": (10, 20, 30),
    "bar_width": 61.84, "first_center": 212.35, "group_step": 247.30,
    "min_bar_px": 6.14, "legend_y": 20.8, "legend_baseline": 34.95,
}
# Legend starts are in canvas pixels, ordered to match the bars in each group.
SERIES = (("spectral", "Spectral", 145.12), ("gpu", "K-means (GPU)", 320.55),
          ("fpga", "K-means (FPGA)", 561.8))
DATA = (("CIFAR-10", (29.2, 3.4, 0.2)), ("CIFAR-100", (31.7, 3.8, 0.2)),
        ("CORe50", (32.3, 3.6, 0.2)))


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, color, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=color, **attrs)


def label(parent, x, y, content, size="tick", anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, font_size=FONTS[size], text_anchor=anchor,
            **attrs).text = str(content)


def line(parent, x1, y1, x2, y2, width=1, **attrs):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke_width=width, **attrs)


def draw():
    p = LAYOUT
    w, h = p["width"], p["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["family"]})
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    left, right, top, bottom = (p[k] for k in ("left", "right", "top", "bottom"))
    scale = (bottom - top) / p["ymax"]
    bars = group(svg, "bars")
    values = group(svg, "value-labels")
    ticks = group(svg, "dataset-labels")
    for i, (dataset, times) in enumerate(DATA):
        center = p["first_center"] + i * p["group_step"]
        cluster = group(bars, dataset)
        for j, ((key, _, _), seconds) in enumerate(zip(SERIES, times)):
            x = center + (j - (len(times) - 1) / 2) * p["bar_width"]
            # The source gives even the shortest bars a visible footprint.
            height = max(seconds * scale, p["min_bar_px"]) if seconds else 0
            rect(cluster, x - p["bar_width"] / 2, bottom - height, p["bar_width"],
                 height, PALETTE[key], id=f"{dataset}-{key}")
            gap = 13.8 if height > seconds * scale else 10.15
            label(values, x, bottom - height - gap, f"{seconds:.1f}", "value")
        line(ticks, center, bottom, center, bottom + 5.9, stroke=PALETTE["ink"])
        label(ticks, center, bottom + 25.9, dataset)
    grid = group(svg, "grid")
    axis = group(svg, "time-axis")
    # Recover the gray stroke from its sampled composite on white.
    gray = round(255 + (int(PALETTE["grid_on_white"][1:3], 16) - 255) / .36)
    grid_color = f"#{gray:02x}{gray:02x}{gray:02x}"
    for value in p["ticks"]:
        y = bottom - value * scale
        # A translucent gray grid passes over the filled columns.
        line(grid, left, y, right, y, 1.35, stroke=grid_color, stroke_opacity=".36",
             stroke_dasharray="4.94 2.00")
        line(axis, left - 5.8, y, left, y, stroke=PALETTE["ink"])
        label(axis, left - 10.9, y + 7.6, value, anchor="end")
    rect(axis, left, top, right-left, bottom-top, "none", stroke=PALETTE["ink"], stroke_width=1.34)
    label(axis, 0, 0, "Execution Time (s)", "axis",
          transform=f"translate(38.2 {(bottom+top)/2}) rotate(-90)")
    legend = group(svg, "legend")
    for key, title, x in SERIES:
        item = group(legend, f"legend-{key}")
        rect(item, x, p["legend_y"], 39.4, 13.85, PALETTE[key])
        label(item, x + 54.95, p["legend_baseline"], title, anchor="start")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    draw()
