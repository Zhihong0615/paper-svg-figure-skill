"""Generate the two-axis multi-GPU scaling chart with editable SVG text."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", gold="#ffd700", sky="#87ceeb",
               ideal="#7f807f", orange="#ffa500", pale="#add8e6",
               throughput="#1f77b4", efficiency="#d62728", grid="#e7e7e7",
               border="#cccccc")
FONTS = dict(family="DejaVu Sans", title=24.63, axis=21.14, tick=17.65,
             legend=17.65, small_legend=15.84)
LAYOUT = dict(width=1017, height=632, left=116.9, right=922.95, top=50.02,
              bottom=558.38, zero_y=554.22, throughput_step=77.67,
              gpus=(1, 2, 4, 8), first_x=153.5, gpu_step=104.67,
              efficiency_max=110)
# Throughput in tokens/s and parallel efficiency in percent, read from the chart.
SERIES = [
    ("spec-throughput", "CXL-SpecKV", "gold", "circle", (1515, 3020, 5970, 10840)),
    ("gpu-throughput", "GPU-Only", "sky", "square", (490, 965, 1810, 3580)),
    ("ideal", "Ideal", "ideal", None, (1550, 3100, 6200, 12400)),
    ("spec-efficiency", "CXL-SpecKV Eff.", "orange", "up", (97.9, 97.4, 96.4, 87.5)),
    ("gpu-efficiency", "GPU-Only Eff.", "pale", "down", (100.4, 99.3, 92.9, 92)),
]
LABELS = ("Multi-GPU Scaling (LLaMA-2 70B)", "Number of GPUs",
          "Throughput (tokens/s)", "Parallel Efficiency (%)")


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def line(g, x1, y1, x2, y2, color, width):
    element(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE[color],
            stroke_width=width)


def label(g, x, y, value, size, color="ink", anchor="middle", bold=False, angle=0):
    t = element(g, "text", x=x, y=y, font_size=FONTS[size], fill=PALETTE[color],
                text_anchor=anchor, font_weight="bold" if bold else "normal")
    if angle:
        t.set("transform", f"rotate({angle} {x} {y})")
    t.text = str(value)


def gpu_x(count):
    return LAYOUT["first_x"] + (count - 1) * LAYOUT["gpu_step"]


def throughput_y(value):
    return LAYOUT["zero_y"] - value / 2000 * LAYOUT["throughput_step"]


def efficiency_y(value):
    return LAYOUT["bottom"] - value / LAYOUT["efficiency_max"] * (LAYOUT["bottom"] - LAYOUT["top"])


def marker(g, kind, x, y, r, color):
    style = dict(fill=PALETTE[color])
    if kind == "circle":
        element(g, "circle", cx=x, cy=y, r=r, **style)
    elif kind == "square":
        element(g, "rect", x=x-r, y=y-r, width=2*r, height=2*r, **style)
    elif kind:
        sign = 1 if kind == "up" else -1
        points = [(x, y-sign*r), (x+r, y+sign*r), (x-r, y+sign*r)]
        element(g, "polygon", points=coordinates(points), **style)


def coordinates(points):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in points)


def series(g, record, points, marker_points=None):
    """Draw a line sample or data series, with independently placed markers."""
    name, _, color, kind, _ = record
    efficiency = name.endswith("efficiency")
    style = dict(fill="none", stroke=PALETTE[color], stroke_width=2.63 if efficiency else 3.52)
    if efficiency:
        style["stroke_dasharray"] = "9.77 4.23"
    elif name == "ideal":
        style["stroke_dasharray"] = "3.52 5.81"
    stroke = element(g, "polyline", points=coordinates(points), **style)
    if efficiency:
        stroke.set("opacity", ".7")
    if kind is None:
        return
    if marker_points is None:
        marker_points = points
    for x, y in marker_points:
        marks = element(g, "g", opacity=".7" if efficiency else "1")
        marker(marks, kind, x, y, 8.35 if efficiency else 9.7, color)


def axes(svg):
    a, b, t, h = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    grid = group(svg, "grid")
    ticks = group(svg, "ticks")
    for n in LAYOUT["gpus"]:
        x = gpu_x(n)
        line(grid, x, t, x, h, "grid", 1.43)
        line(ticks, x, h, x, h+6.2, "ink", 1.48)
        label(ticks, x, h+25.6, n, "tick")
    for n in range(0, 12001, 2000):
        y = throughput_y(n)
        line(grid, a, y+0.1, b, y+0.1, "grid", 1.35)
        line(ticks, a-6.2, y, a, y, "ink", 1.48)
        label(ticks, a-12.2, y+6.6, n, "tick", "throughput", "end")
    for n in range(0, 101, 20):
        y = efficiency_y(n)
        line(ticks, b, y, b+6.2, y, "ink", 1.48)
        label(ticks, b+12.2, y+6.6, n, "tick", "efficiency", "start")
    element(group(svg, "frame"), "rect", x=a, y=t, width=b-a, height=h-t,
            fill="none", stroke=PALETTE["ink"], stroke_width=1.8)
    titles = group(svg, "titles")
    label(titles, (a+b)/2, 39, LABELS[0], "title", bold=True)
    label(titles, (a+b)/2, 611, LABELS[1], "axis", bold=True)
    label(titles, 37, (h+t)/2, LABELS[2], "axis", "throughput", bold=True, angle=-90)
    label(titles, 992, (h+t)/2, LABELS[3], "axis", "efficiency", bold=True, angle=-90)


def legend(svg, efficiency=False):
    g = group(svg, "efficiency-legend" if efficiency else "throughput-legend")
    x, y, w, h = (731.5,57.9,183.4,51.4) if efficiency else (125.7,58.8,170,82.8)
    element(g, "rect", x=x, y=y, width=w, height=h, rx=3.4, fill="white",
            fill_opacity=.8, stroke=PALETTE["border"], stroke_opacity=.8, stroke_width=1.4)
    for i, s in enumerate(SERIES[3:] if efficiency else SERIES[:3]):
        cy = y+(12.6+i*23.5 if efficiency else 14.6+i*25.8)
        left, right = (738,769.5) if efficiency else (131,169.3)
        # Legend samples use one central marker on a short line.
        sample = group(g, s[0]+"-key")
        series(sample, s, [(left, cy), (right, cy)], [((left+right)/2, cy)])
        label(g, 782 if efficiency else 181.7, cy+(5.7 if efficiency else 5.9),
              s[1], "small_legend" if efficiency else "legend", anchor="start")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["family"]})
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    axes(svg)
    for i, s in enumerate(SERIES):
        if i == 3:
            legend(svg)
        scale = efficiency_y if i >= 3 else throughput_y
        points = [(gpu_x(n), scale(v)) for n, v in zip(LAYOUT["gpus"], s[4], strict=True)]
        series(group(svg, s[0]), s, points)
    legend(svg, True)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
