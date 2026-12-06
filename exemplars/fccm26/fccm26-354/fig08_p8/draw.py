"""Generate Figure 8 as native SVG shapes and editable text."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "manual": "#1f77b4", "sa": "#ff7e0e", "lsmo": "#2c9f2c",
    "paper": "#ffffff", "text": "#000000", "legend": "#fefefe",
    "border": "#dbdbdb", "grid": "#b0b0b0",
}
FONTS = {"family": "DejaVu Sans", "body": 21.06, "category": 15.15, "tick": 21.28}
LAYOUT = {
    "width": 993, "height": 504, "left": 120.36, "right": 971.81,
    "top": 61.5, "bottom": 404.86, "ymax": 1.6, "tick_step": .25,
    "first_center": 202.16, "pitch": 114.65, "bar_fraction": .25,
    "category_baseline": 422.1, "leading": 17.1,
    "legend_x": 220.55, "legend_y": 20.5, "legend_w": 651,
    "legend_h": 37.1, "swatches": (229.2, 524.5, 744.3),
}
SERIES = (("manual", "Manual Placement"), ("sa", "SA + BBCG"), ("lsmo", "LSMO"))
# Values are normalized to manual placement within each category.
CATEGORIES = (
    ("NPU Runtime", (1, 1.07, 1.1)),
    ("Total\nRoute Length", (1, .92, .93)),
    ("Num Net\nUsing\nShared Memory", (1, 1.08, 1.08)),
    ("Num Net\nUsing\nAXI Stream", (1, .94, .94)),
    ("Average\nAXI Stream\nRoute Length", (1, .96, 1.02)),
    ("Total\nBuffer Usage", (1, .99, .99)),
    ("Average\nBuffer Usage\nper Compute Tile", (1, 1, 1)),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): f"{value:.4f}" if isinstance(value, float) else str(value)
        for key, value in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, x, y, string, anchor="middle", size=None, bold=False, angle=0):
    attrs = {"transform": f"rotate({angle} {x} {y})"} if angle else {}
    element(parent, "text", x=x, y=y, text_anchor=anchor, font_size=size or FONTS["body"],
            font_weight="bold" if bold else "normal", **attrs).text = string


def rect(parent, x, y, width, height, fill, **attrs):
    return element(parent, "rect", x=x, y=y, width=width, height=height, fill=fill, **attrs)


def line(parent, x1, y1, x2, y2, color, width, **attrs):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
            stroke=color, stroke_width=width, **attrs)


def draw():
    l = LAYOUT
    w, h = l["width"], l["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    root.set("font-family", FONTS["family"])
    element(root, "title").text = "Placement quality normalized to manual placement"
    rect(root, 0, 0, w, h, PALETTE["paper"])
    bars = group(root, "metric-groups")
    left, right, top, bottom = (l[k] for k in ("left", "right", "top", "bottom"))

    def y_at(value):
        return bottom - value / l["ymax"] * (bottom - top)

    bw = l["pitch"] * l["bar_fraction"]
    for i, (category, values) in enumerate(CATEGORIES):
        center = l["first_center"] + i * l["pitch"]
        g = group(bars, f"metric-{i+1}")
        for j, ((key, _), value) in enumerate(zip(SERIES, values)):
            series = group(g, f"metric-{i+1}-{key}")
            x = center + (j - (len(SERIES)-1)/2) * bw
            y = y_at(value)
            rect(series, x-bw/2, y, bw, bottom-y, PALETTE[key])
            label(series, x+5.85, y-2.6, f"{value:g}", "start", angle=-90)
        line(g, center, bottom, center, bottom+3.3, PALETTE["text"], .67)
        for k, row in enumerate(category.splitlines()):
            label(g, center, l["category_baseline"] + k*l["leading"], row,
                  size=FONTS["category"])

    axes = group(root, "axes-and-grid")
    for k in range(int(l["ymax"] / l["tick_step"])+1):
        v = k * l["tick_step"]
        y = y_at(v)
        if k:
            line(axes, left, y, right, y, PALETTE["grid"], .68,
                 stroke_dasharray="2.46 1.05", opacity=.6)
        line(axes, left-3.3, y, left, y, PALETTE["text"], .67)
        label(axes, left-5.5, y+8.1, f"{v:.2f}", "end", size=FONTS["tick"])
    rect(axes, left, top, right-left, bottom-top, "none",
         stroke=PALETTE["text"], stroke_width=.68)
    titles = group(root, "axis-titles")
    label(titles, (left+right)/2, 478.7, "Benchmark Categories", bold=True)
    for x, row in ((36.15, "Metric Value"), (60.05, "(Normalized)")):
        label(titles, x, (top+bottom)/2, row, bold=True, angle=-90)
    legend = group(root, "method-legend")
    rect(legend, l["legend_x"], l["legend_y"], l["legend_w"], l["legend_h"],
         PALETTE["legend"], rx=4, stroke=PALETTE["border"], stroke_width=.9)
    for (key, name), x in zip(SERIES, l["swatches"]):
        rect(legend, x, 30.17, 42.1, 14.76, PALETTE[key])
        label(legend, x+58.75, 45.0, name, "start")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    draw()
