"""Draw the Agilex-5 throughput comparison as an editable, self-contained SVG."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#cccccc",
    "baseline": "#ffe2ff", "optimized": "#e66a86", "packed": "#16627d",
    "vector": "#d9cfbd", "tensor": "#cc94e3",
}
FONTS = {"family": "Liberation Sans", "labels": 23.2, "title": 27.8}
LAYOUT = {
    "width": 809, "height": 350, "left": 88.56, "right": 788.42,
    "top": 20.96, "bottom": 294.42, "unit_height": 20.98,
    "category_inset": 0.60, "bar_fraction": 0.18, "outline": 1.18,
    "legend_box": (96.45, 24.45, 443.0, 114.35),
    "legend_columns": (112.35, 308.52), "legend_row": 33.78,
}
SERIES = (("baseline", "Baseline SL"), ("optimized", "Optimized SL"),
          ("packed", "Packed DSPs"), ("vector", "FP16 Vector Mode"),
          ("tensor", "Tensor Mode"))
# Peak TFLOPS estimated from the plotted bar tops. None denotes an absent bar.
DATA = {
    "E5M2": (0.167, 1.665, 2.135, 1.550, None),
    "E4M3": (0.240, 2.328, 3.365, 1.530, None),
    "E3M2": (0.564, 5.131, 6.535, 1.540, None),
    "E2M3": (0.700, 5.910, 5.674, 1.503, 12.355),
    "E2M1": (1.605, 11.450, 12.305, 1.550, 12.355),
}


def node(parent, tag, **attributes):
    attrs = {k.replace("_", "-"): format(v, ".5f").rstrip("0").rstrip(".")
             if isinstance(v, float) else str(v) for k, v in attributes.items()}
    return ET.SubElement(parent, tag, attrs)


def group(parent, name):
    return node(parent, "g", id=name)


def rect(parent, x, y, w, h, fill, **style):
    return node(parent, "rect", x=x, y=y, width=w, height=h, fill=fill, **style)


def line(parent, x, y, x2, y2, **style):
    return node(parent, "line", x1=x, y1=y, x2=x2, y2=y2,
                stroke=PALETTE["ink"], **style)


def label(parent, x, y, value, anchor="start", **style):
    node(parent, "text", x=x, y=y, text_anchor=anchor, **style).text = str(value)


def draw_plot(svg):
    left, right, top, bottom = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    inset = LAYOUT["category_inset"]
    step = (right - left - 2*inset) / len(DATA)
    width = step * LAYOUT["bar_fraction"]
    grids = group(svg, "horizontal-grid")
    bars = group(svg, "performance-bars")
    axes = group(svg, "axes")
    outline = dict(stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])
    rect(axes, left, top, right-left, bottom+0.23-top, "none", **outline)
    for tick in range(0, 13, 2):
        y = bottom - tick * LAYOUT["unit_height"]
        if tick:
            node(grids, "line", x1=left, y1=y, x2=right, y2=y,
                 stroke=PALETTE["grid"], stroke_width=1.13, stroke_dasharray="3.5 3.5")
        line(axes, left-6.4, y, left, y, stroke_width=0.75)
        label(axes, left-11.2, y+8.2, tick, "end")
    for i, (fmt, values) in enumerate(DATA.items()):
        center = left + inset + step * (i + 0.5)
        cluster = group(bars, fmt)
        for j, ((key, _), value) in enumerate(zip(SERIES, values)):
            if value is None:
                continue
            h = value * LAYOUT["unit_height"]
            rect(cluster, center + (j-len(SERIES)/2)*width, bottom-h,
                 width, h, PALETTE[key], id=f"{fmt}-{key}", **outline)
        line(axes, center, bottom, center, bottom+6.5, stroke_width=0.85)
        label(axes, center, bottom+34.65, fmt, "middle")
    label(axes, 0, 0, "TFLOPS", "middle", transform="translate(40.15 157.9) rotate(-90)",
          font_size=FONTS["title"])


def draw_legend(svg):
    legend = group(svg, "legend")
    rect(legend, *LAYOUT["legend_box"], PALETTE["paper"], stroke=PALETTE["grid"],
         stroke_width=0.7)
    for i, (key, title) in enumerate(SERIES):
        entry = group(legend, f"legend-{key}")
        col, row = divmod(i, 3)
        x = LAYOUT["legend_columns"][col]
        y = 41.16 + row*LAYOUT["legend_row"]
        rect(entry, x, y, 13.9, 13.9, PALETTE[key], stroke=PALETTE["ink"],
             stroke_width=LAYOUT["outline"])
        label(entry, x+30.35, y+15.95, title)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(w),
                     "height": str(h), "viewBox": f"0 0 {w} {h}",
                     "font-family": FONTS["family"], "font-size": str(FONTS["labels"])})
    node(svg, "title").text = "Peak Agilex-5 throughput by MXFP format"
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    draw_plot(svg)
    draw_legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
