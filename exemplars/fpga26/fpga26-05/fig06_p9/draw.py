"""Draw the CXL-SpecKV batch-size sensitivity chart as editable SVG."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#e7e7e7",
    "throughput": "#ffd700", "latency": "#f07f7f",
    "left_axis": "#1f77b4", "right_axis": "#d62728",
    "limit": "#ff7575", "legend_edge": "#cccccc",
}
FONTS = {"family": "DejaVu Sans", "tick": 17.6, "label": 21.15, "title": 24.65}
LAYOUT = {
    "width": 1017, "height": 631, "left": 105.16, "right": 933.85,
    "top": 49.02, "bottom": 557.4,
    "x_domain": (2, 134), "throughput_domain": (636.85, 1819.35),
    "latency_domain": (13.75, 74.02),
    "legend_left": (113.95, 57.75, 197.3, 57.1),
    "legend_right": (753.05, 57.75, 171.8, 31.3),
}

# Values reconstructed from marker centers, in tokens/s and milliseconds.
SAMPLES = [
    (8, 690.3, 16.48),
    (16, 1217.0, 18.24),
    (32, 1600.6, 19.45),
    (48, 1701.4, 24.82),
    (64, 1685.8, 31.49),
    (96, 1765.5, 48.66),
    (128, 1719.7, 71.27),
]
GPU_LIMIT = 16
TITLE = "Throughput and Latency vs. Batch Size (CXL-SpecKV)"
AXIS_LABELS = ("Batch Size", "Throughput (tokens/s)", "P99 Latency (ms)")


def element(parent, tag, **attrs):
    def fmt(value):
        return f"{value:.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): fmt(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, color, width, **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=PALETTE[color], stroke_width=width, **attrs)


def label(parent, x, y, string, size="tick", color="ink", anchor="middle", angle=0):
    attrs = {"transform": f"rotate({angle} {x} {y})"} if angle else {}
    element(parent, "text", x=x, y=y, text_anchor=anchor, font_size=FONTS[size],
            font_weight="normal" if size == "tick" else "bold",
            fill=PALETTE[color], **attrs).text = str(string)


def scale(value, domain, start, end):
    low, high = LAYOUT[domain]
    return start + (value - low) * (end - start) / (high - low)


def marker(parent, x, y, series):
    if series == "throughput":
        element(parent, "circle", cx=x, cy=y, r=9.65, fill=PALETTE[series])
    else:
        element(parent, "rect", x=x-7.9, y=y-7.9, width=15.8, height=15.8, fill=PALETTE[series])


def legend(svg, side, entries):
    panel = group(svg, f"legend-{side}")
    x, y, w, h = LAYOUT[f"legend_{side}"]
    element(panel, "rect", x=x, y=y, width=w, height=h, rx=3.5,
            fill=PALETTE["paper"], fill_opacity=.8, stroke=PALETTE["legend_edge"],
            stroke_opacity=.85, stroke_width=1.4)
    for i, (series, name) in enumerate(entries):
        cy = y + 14.35 + i * 25.9
        if series == "limit":
            line(panel, x+7, cy, x+43, cy, series, 2.5, stroke_dasharray="9 5")
        else:
            line(panel, x+5.8, cy, x+44.3, cy, series, 3.5)
            marker(panel, x+24.7, cy, series)
        label(panel, x+56.4, cy+6.05, name, anchor="start")


def draw():
    w, h = LAYOUT["width"], LAYOUT["height"]
    left, right, top, bottom = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["family"]})
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    grid = group(svg, "grid")
    ticks = group(svg, "ticks")
    def x_pos(batch):
        return scale(batch, "x_domain", left, right)
    def y_pos(value, series):
        return scale(value, f"{series}_domain", bottom, top)

    for batch, _, _ in SAMPLES:
        x = x_pos(batch)
        line(grid, x, top, x, bottom, "grid", 1.45)
        line(ticks, x, bottom, x, bottom+6.4, "ink", 1.45)
        label(ticks, x, bottom+25.55, batch)
    for side, values in [("throughput", range(800, 1801, 200)), ("latency", range(20, 71, 10))]:
        for value in values:
            y = y_pos(value, side)
            if side == "throughput":
                line(grid, left, y+0.13, right, y+0.13, "grid", 1.28)
                line(ticks, left-6.2, y, left, y, "ink", 1.45)
                label(ticks, left-12.1, y+6.55, value, color="left_axis", anchor="end")
            else:
                line(ticks, right, y, right+6.1, y, "ink", 1.45)
                label(ticks, right+12.3, y+6.5, value, color="right_axis", anchor="start")

    for col, series in enumerate(("throughput", "latency"), 1):
        g = group(svg, series)
        pts = [(x_pos(row[0]), y_pos(row[col], series)) for row in SAMPLES]
        element(g, "polyline", points=" ".join(f"{x:.3f},{y:.3f}" for x,y in pts),
                fill="none", stroke=PALETTE[series], stroke_width=3.5, stroke_linejoin="round")
        for x, y in pts:
            marker(g, x, y, series)
        if series == "throughput":
            x = x_pos(GPU_LIMIT)
            line(group(svg, "gpu-only-limit"), x, bottom, x, top, "limit", 2.7, stroke_dasharray="9.3 4.72")
    element(group(svg, "plot-frame"), "rect", x=left, y=top, width=right-left, height=bottom-top,
            fill="none", stroke=PALETTE["ink"], stroke_width=1.76)
    legend(svg, "left", [("throughput", "Throughput"), ("limit", "GPU-Only Limit")])
    legend(svg, "right", [("latency", "P99 Latency")])
    titles = group(svg, "titles")
    cx, cy = (left+right)/2, (top+bottom)/2
    label(titles, cx, 38.9, TITLE, "title")
    label(titles, cx, 610.1, AXIS_LABELS[0], "label")
    label(titles, 37.05, cy, AXIS_LABELS[1], "label", "left_axis", angle=-90)
    label(titles, 992.3, cy, AXIS_LABELS[2], "label", "right_axis", angle=-90)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
