"""Rebuild DGNNFlow Figure 6 with editable text and data-space polylines."""
from math import log
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "cpu-opt": "#E45756", "gpu-opt": "#1F9E89",
    "cpu-base": "#F58518", "gpu-base": "#4C78A8", "fpga": "#54A24B",
    "grid": "#B0B0B0", "ink": "#000000", "paper": "#FFFFFF",
}
FONTS = {"family": "DejaVu Sans", "tick": 13.904, "axis": 15.89, "title": 19.068}
LAYOUT = {
    "width": 1058, "height": 480, "top": 117.897, "bottom": 409.002,
    "panel_width": 450.987, "one_ms_y": 199.888, "pixels_per_ln": 145.59,
    "axis_stroke": 1.589, "grid_stroke": 1.192,
}
# Panel geometry and linear abscissae (pixel positions of two adjacent ticks).
PANELS = {
    "nodes": ("N", "Nodes", 114.861, 151.438, 80.390, 10, range(20, 71, 10)),
    "edges": ("E", "Edges", 576.773, 627.937, 56.785, 100, range(100, 801, 100)),
}
# Legend samples give the starting point of each horizontal swatch.
METHODS = {
    "cpu-opt": ("CPU (Optimized SW)", 296.89, 26.14),
    "gpu-opt": ("GPU (Optimized SW)", 296.89, 46.53),
    "cpu-base": ("CPU (Baseline SW)", 498.05, 26.14),
    "gpu-base": ("GPU (Baseline SW)", 498.05, 46.53),
    "fpga": ("FPGA", 687.00, 26.14),
}
# Graph sizes and per-graph latencies (ms) recovered from the published
# figure's vector vertices. Each method has one p50 and one mean sequence.
SAMPLES = {
    "nodes": (18, 22, 25, 28, 31, 34, 36, 39, 43, 48, 55, 69),
    "edges": (46, 76, 98, 120, 144, 170, 200, 236, 284, 350, 460, 768),
}
LATENCIES = {
    "nodes": {
        "cpu-opt": (
            (0.726556, 0.73889, 0.74823, 0.763674, 0.80548, 0.815061, 0.827321, 0.841142, 0.85736, 0.872888, 0.900073, 0.970789),
            (0.731428, 0.748118, 0.758962, 0.777376, 0.800004, 0.816429, 0.827304, 0.84353, 0.86288, 0.87914, 0.908183, 0.989239),
        ),
        "gpu-opt": (
            (0.942399, 0.939488, 0.939775, 0.939263, 0.939392, 0.939455, 0.940127, 0.940159, 0.941215, 0.941184, 0.942191, 0.945375),
            (0.943288, 0.940929, 0.940845, 0.940152, 0.940323, 0.940803, 0.941167, 0.942154, 0.94291, 0.944789, 0.944387, 0.946771),
        ),
        "cpu-base": (
            (1.179191, 1.19023, 1.197768, 1.214398, 1.243403, 1.252691, 1.26265, 1.275316, 1.29415, 1.314156, 1.350531, 1.479812),
            (1.18973, 1.203845, 1.212337, 1.231664, 1.245388, 1.262237, 1.269171, 1.282014, 1.307295, 1.32865, 1.372533, 1.496035),
        ),
        "gpu-base": (
            (1.582886, 1.580134, 1.58007, 1.580038, 1.57991, 1.58015, 1.580326, 1.580837, 1.580645, 1.581094, 1.582374, 1.58791),
            (1.584095, 1.581377, 1.580336, 1.580072, 1.580654, 1.581139, 1.580319, 1.580969, 1.580854, 1.581703, 1.582842, 1.603189),
        ),
        "fpga": (
            (0.261621, 0.278696, 0.289938, 0.301664, 0.315304, 0.32693, 0.337006, 0.350993, 0.373522, 0.402089, 0.442848, 0.562819),
            (0.270756, 0.282634, 0.293753, 0.305907, 0.319071, 0.330959, 0.340328, 0.355323, 0.377929, 0.405189, 0.451947, 0.594393),
        ),
    },
    "edges": {
        "cpu-opt": (
            (0.725813, 0.737198, 0.745459, 0.759132, 0.806984, 0.81787, 0.83042, 0.845348, 0.861303, 0.879988, 0.908336, 0.983564),
            (0.72943, 0.741938, 0.747369, 0.768347, 0.809958, 0.822744, 0.832759, 0.848046, 0.866507, 0.884979, 0.91176, 1.001989),
        ),
        "gpu-opt": (
            (0.940639, 0.941055, 0.940191, 0.938975, 0.938783, 0.939743, 0.940351, 0.940191, 0.940928, 0.941055, 0.942559, 0.944848),
            (0.941887, 0.942729, 0.940819, 0.940066, 0.940178, 0.942041, 0.941303, 0.94138, 0.942773, 0.944125, 0.945249, 0.946297),
        ),
        "cpu-base": (
            (1.177574, 1.187843, 1.196006, 1.209953, 1.244621, 1.254904, 1.265327, 1.279137, 1.297752, 1.323425, 1.362428, 1.493628),
            (1.18464, 1.198436, 1.207256, 1.222605, 1.257276, 1.264856, 1.271655, 1.284468, 1.308089, 1.334016, 1.373713, 1.517104),
        ),
        "gpu-base": (
            (1.581238, 1.58279, 1.580198, 1.579078, 1.579814, 1.579814, 1.580326, 1.580182, 1.58087, 1.581669, 1.582533, 1.587558),
            (1.581569, 1.584257, 1.581434, 1.579885, 1.57976, 1.580202, 1.581084, 1.580412, 1.580982, 1.581856, 1.582886, 1.603661),
        ),
        "fpga": (
            (0.260419, 0.276538, 0.288004, 0.299158, 0.314897, 0.323153, 0.33658, 0.348779, 0.37104, 0.405717, 0.45389, 0.579),
            (0.26876, 0.281699, 0.2934, 0.306076, 0.319472, 0.328572, 0.341288, 0.356352, 0.37779, 0.407775, 0.457814, 0.614193),
        ),
    },
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, x, y, content, style="tick", anchor="start", **attrs):
    element(parent, "text", x=x, y=y, font_size=attrs.pop("font_size", FONTS[style]),
            text_anchor=anchor, **attrs).text = content


def line(parent, x1, y1, x2, y2, width, color="ink", **attrs):
    return element(parent, "line", x1=x1, x2=x2, y1=y1, y2=y2,
                   stroke=PALETTE[color], stroke_width=width, **attrs)


def latency_y(ms):
    return LAYOUT["one_ms_y"] - LAYOUT["pixels_per_ln"] * log(ms)


def y_label(parent, left, ms):
    # Math-text uses narrower spaces around the multiplication sign.
    baseline = latency_y(ms) + (4.90 if ms == 1 else 4.77)
    if ms == 1:
        label(parent, left-39.72, baseline, "10")
        label(parent, left-21.90, baseline-5.32, "0", font_size=9.73)
    else:
        for dx, part in [(-70.31, str(round(ms*10))), (-58.76, "×"), (-44.40, "10")]:
            label(parent, left+dx, baseline, part)
        label(parent, left-26.57, baseline-5.32, "−1", font_size=9.73)


def panel(root, key):
    symbol, noun, left, first_x, pitch, step, ticks = PANELS[key]
    top, bottom = LAYOUT["top"], LAYOUT["bottom"]
    right = left + LAYOUT["panel_width"]
    center = (left + right) / 2
    def x(value):
        return first_x + (value - ticks[0]) * pitch / step

    g = group(root, "panel-" + key)
    axes = group(g, key + "-axes")
    grid = {"stroke_dasharray": "1.192 1.966"}
    for tick in ticks:
        line(axes, x(tick), bottom, x(tick), top, LAYOUT["grid_stroke"], "grid", **grid)
        line(axes, x(tick), bottom, x(tick), bottom+6.95, LAYOUT["axis_stroke"])
        label(axes, x(tick), 432.96, str(tick), anchor="middle")
    for decile in range(3, 11):
        ms = decile / 10
        y = latency_y(ms)
        major = ms == 1
        if major:
            line(axes, left, y, right, y, LAYOUT["grid_stroke"], "grid", **grid)
        line(axes, left-(6.95 if major else 3.97), y, left, y,
             LAYOUT["axis_stroke"] if major else LAYOUT["grid_stroke"])
        if key == "nodes" and decile in (3, 4, 6, 10):
            y_label(axes, left, ms)
    lines = group(g, key + "-latency-series")
    for method, pair in LATENCIES[key].items():
        width = 3.774 if method == "fpga" else 3.377
        for statistic, values in zip(("p50", "mean"), pair):
            points = " ".join(f"{x(v):.3f},{latency_y(ms):.3f}"
                              for v, ms in zip(SAMPLES[key], values, strict=True))
            dash = statistic == "mean"
            attrs = {"stroke_dasharray": f"{3.7*width:.3f} {1.6*width:.3f}"} if dash else {}
            element(lines, "polyline", id=f"{key}-{method}-{statistic}",
                    points=points, fill="none", stroke=PALETTE[method], stroke_width=width,
                    stroke_linecap="butt" if dash else "square", stroke_linejoin="round", **attrs)
    element(g, "rect", x=left, y=top, width=right-left, height=bottom-top,
            fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["axis_stroke"])
    label(g, center-0.25, 102.01, f"Latency vs {symbol} (Batch=1)", "title", "middle")
    label(g, center, 456.11, f"{noun} per graph ({symbol})", "axis", "middle")


def legend(root):
    g = group(root, "implementation-legend")
    for key, (caption, x, y) in METHODS.items():
        line(g, x, y, x+30.59, y, 3.774, key, stroke_linecap="square")
        label(g, x+41.71, y+4.615, caption, stroke=PALETTE["ink"], stroke_width=0.28)
    g = group(root, "statistic-legend")
    for x, stat in [(449.50, "p50"), (534.40, "mean")]:
        attrs = {"stroke_dasharray": "12.49 5.40"} if stat == "mean" else {"stroke_linecap": "square"}
        line(g, x, 71.61, x+27.81, 71.61, 3.377, **attrs)
        label(g, x+38.93, 75.98, stat)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "End-to-end inference latency by graph size, batch size 1"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    body = element(root, "g", id="latency-chart", font_family=FONTS["family"])
    for key in PANELS:
        panel(body, key)
    label(body, 0, 0, "E2E latency (ms / graph)", "axis",
          transform="translate(33.03 361.94) rotate(-90)")
    legend(body)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
