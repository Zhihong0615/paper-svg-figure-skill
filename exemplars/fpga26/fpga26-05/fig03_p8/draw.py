"""Generate the editable per-token latency chart with the Python standard library."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(background="#FFFFFF", ink="#000000", compute="#87CEEB",
               memory="#F07F7F", grid="#B0B0B0", legend_edge="#D2D2D2")
FONTS = dict(family="DejaVu Sans", title=24.65, axis=21, normal=17.6)
LAYOUT = dict(width=1018, height=636, left=83.2, right=996.4, top=50.0,
              bottom=586.1, pixels_per_ms=21.735, category_margin=0.375,
              bar_fraction=0.5, legend_x=92, legend_y=58.5)
TITLE = "Per-Token Latency Breakdown"
AXIS_LABEL = "Latency (ms)"
SERIES = (("compute", "Compute Time"), ("memory", "Memory Access Time"))
# Segment durations inferred from the heights. Totals reproduce printed annotations.
SYSTEMS = (("GPU-Only", 16.93, 1.22, "18.1ms"),
           ("CXL-NoSpec", 14.94, 8.55, "23.5ms"),
           ("CXL-SpecKV", 17.97, 2.09, "20.1ms"))
TICKS = range(0, 25, 5)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v)
                                      for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, width, height, color, **attrs):
    return element(parent, "rect", x=x, y=y, width=width, height=height,
                   fill=color, **attrs)


def label(parent, x, y, content, size="normal", bold=False, anchor="middle", **attrs):
    node = element(parent, "text", x=x, y=y, font_size=FONTS[size],
                   font_weight="bold" if bold else "normal", text_anchor=anchor, **attrs)
    node.text = content


def line(parent, x1, y1, x2, y2, color, width, **attrs):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color,
            stroke_width=width, **attrs)


def draw():
    p, l = PALETTE, LAYOUT
    w, h = l["width"], l["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}",
                     attrib={"font-family": FONTS["family"]})
    rect(svg, 0, 0, w, h, p["background"])
    left, right, top, bottom = (l[k] for k in ("left", "right", "top", "bottom"))
    step = (right-left) / (len(SYSTEMS)-1 + 2*l["category_margin"])
    width = step * l["bar_fraction"]
    bars = group(svg, "latency-components")
    annotations = []
    for i, (system, compute, memory, total) in enumerate(SYSTEMS):
        x = left + (i+l["category_margin"])*step
        y = bottom
        bar = group(bars, system)
        for (key, _), duration in zip(SERIES, (compute, memory)):
            height = duration*l["pixels_per_ms"]
            y -= height
            rect(bar, x-width/2, y, width, height, p[key])
        annotations.append((x, y, total, system))

    grid = group(svg, "horizontal-grid")
    axes = group(svg, "axes-and-ticks")
    rect(axes, left, top, right-left, bottom-top, "none", stroke=p["ink"], stroke_width=1.4)
    for tick in TICKS:
        y = bottom - tick*l["pixels_per_ms"]
        if tick:
            line(grid, left, y, right, y, p["grid"], 1.4, stroke_opacity=0.3)
        line(axes, left-6, y, left, y, p["ink"], 1.4)
        label(axes, left-12.5, y+6.5, str(tick), anchor="end")
    totals = group(svg, "total-latencies")
    for x, y, total, system in annotations:
        line(axes, x, bottom, x, bottom+6, p["ink"], 1.4)
        label(axes, x, bottom+25.9, system)
        label(totals, x, y-14.25, total, bold=True)
    titles = group(svg, "chart-labels")
    label(titles, (left+right)/2, top-11, TITLE, "title", True)
    label(titles, 0, 0, AXIS_LABEL, "axis", True,
          transform=f"translate(37 {(top+bottom)/2}) rotate(-90)")

    legend = group(svg, "legend")
    lx, ly = l["legend_x"], l["legend_y"]
    rect(legend, lx, ly, 249.7, 57.1, p["background"], rx=3.6,
         stroke=p["legend_edge"], stroke_width=1.4)
    for i, (key, caption) in enumerate(SERIES):
        y = ly + 8.3 + i*25.8
        rect(legend, lx+7, y, 35.3, 12.5, p[key])
        label(legend, lx+56, y+12.3, caption, anchor="start")
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
