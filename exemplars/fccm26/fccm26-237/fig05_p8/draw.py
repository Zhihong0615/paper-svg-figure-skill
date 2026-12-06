"""Generate Figure 5 from editable chart data. All dimensions are in SVG pixels."""
from math import log10
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "baseline": "#4c72b0", "graphleap": "#dd8452",
    "fpga-baseline": "#55a868", "fpga-graphleap": "#c44e52",
    "ink": "#000000", "paper": "#ffffff", "grid": "#b0b0b0",
    "legend-border": "#cccccc",
}
FONTS = {"family": "DejaVu Sans", "title": 36.82, "axis": 30.12,
         "model": 23.31, "legend": 18.29, "tick": 16.8}
LAYOUT = {"width": 1933, "height": 962, "left": (97.68, 1052.52),
          "plot_width": 859.44, "top": 57.76, "bottom": 809.91,
          "bar_fraction": 0.2, "group_margin": 0.05}
MODELS = ("ViG-Ti", "ViG-S", "ViG-B", "ViG-Py-Ti", "ViG-Py-S", "ViG-Py-M", "ViG-Py-B")
SERIES = ("baseline", "graphleap", "fpga-baseline", "fpga-graphleap")
# Latencies in ms reconstructed from bar tops against the calibrated logarithmic ticks.
FPGA = ((2.88, 2.94, 4.16, 2.88, 4.68, 5.85, 6.66),
        (1.92, 1.96, 2.77, 1.92, 3.12, 3.90, 4.44))
PANELS = {
    "CPU": {"intercept": 863.124, "decade": 308.816,
            "values": ((59.25, 108.16, 265.16, 78.92, 113.22, 187.52, 314.16),
                       (51.73, 105.4, 215.52, 68.4, 102.05, 186.77, 280.21)) + FPGA},
    "GPU": {"intercept": 949.23, "decade": 612.38,
            "values": ((11.72, 16.63, 16.64, 13.23, 13.47, 23.15, 25.11),
                       (11.20, 16.42, 16.43, 13.13, 13.18, 23.05, 24.89)) + FPGA},
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def rect(parent, x, y, width, height, **style):
    return element(parent, "rect", x=x, y=y, width=width, height=height, **style)


def line(parent, x1, y1, x2, y2, **style):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **style)


def label(parent, x, y, value, role, anchor="start", angle=0):
    attrs = {"transform": f"rotate({angle} {x} {y})"} if angle else {}
    element(parent, "text", x=x, y=y, font_size=FONTS[role],
            text_anchor=anchor, **attrs).text = value


def legend(panel, name, x, y):
    g = group(panel, name + "-legend")
    rect(g, x, y, 221.4, 113.5, fill=PALETTE["paper"], fill_opacity=.8,
         stroke=PALETTE["legend-border"], stroke_opacity=.8, stroke_width=1.36, rx=3.6)
    for i, key in enumerate(SERIES):
        row = y + i * 26.98
        rect(g, x+7.4, row+8.4, 36.7, 12.9, fill=PALETTE[key],
             stroke=PALETTE["ink"], stroke_width=1.7)
        device = name if i < 2 else "FPGA"
        method = ("Baseline", "GraphLeap")[i % 2]
        label(g, x+59.5, row+21, f"{device} {method}", "legend")


def draw_panel(root, name, config, left):
    panel = group(root, name + "-comparison")
    top, bottom = LAYOUT["top"], LAYOUT["bottom"]
    width = LAYOUT["plot_width"]
    right, middle = left + width, left + width / 2
    n = len(MODELS)
    occupied = len(SERIES) * LAYOUT["bar_fraction"]
    step = width / ((n - 1 + occupied) * (1 + 2 * LAYOUT["group_margin"]))
    bar = step * LAYOUT["bar_fraction"]
    centers = [middle + (i - (n-1)/2) * step for i in range(n)]

    def y(ms):
        return config["intercept"] - config["decade"] * log10(ms)

    clip_id = name + "-plot-clip"
    clip = element(element(panel, "defs"), "clipPath", id=clip_id)
    rect(clip, left, top, width, bottom-top)
    bars = group(panel, name + "-bars", clip_path=f"url(#{clip_id})", stroke=PALETTE["ink"], stroke_width=1.7)
    for i, (key, values) in enumerate(zip(SERIES, config["values"])):
        series = group(bars, name + "-" + key, fill=PALETTE[key])
        for center, ms in zip(centers, values):
            rect(series, center + (i-2)*bar, y(ms), bar, bottom-y(ms))

    grid = group(panel, name + "-grid", stroke=PALETTE["grid"], stroke_opacity=.4,
                 stroke_width=1.36, stroke_dasharray="5.03 2.18")
    ticks = group(panel, name + "-ticks")
    for center, model in zip(centers, MODELS):
        line(grid, center, bottom, center, top)
        line(ticks, center, bottom, center, bottom+5.95, stroke="black", stroke_width=1.36)
        label(ticks, center-3.9, bottom+24.45, model, "model", "end", -45)
    for decade in range(-1, 4):
        for multiplier in range(1, 10):
            height = y(multiplier * 10**decade)
            if not top < height < bottom:
                continue
            line(grid, left, height, right, height)
            major = multiplier == 1
            line(ticks, left-(6 if major else 3.4), height, left, height,
                 stroke="black", stroke_width=1.36 if major else .95)
            if major:
                label(ticks, left-20.8, height+5.5, "10", "tick", "end")
                element(ticks, "text", x=left-20.8, y=height-1.7, font_size=12.4).text = str(decade)
    axes = group(panel, name + "-axes")
    rect(axes, left, top, width, bottom-top, fill="none", stroke="black", stroke_width=1.36)
    label(axes, middle-.15, 47.95, f"{name} vs FPGA Latency Comparison", "title", "middle")
    label(axes, middle, 940.95, "Vision GNN Models", "axis", "middle")
    label(axes, left-54.75, (top+bottom)/2, "Latency (ms) - Log Scale", "axis", "middle", -90)
    legend(panel, name, left+9.15, top+9.15)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(w),
                             "height": str(h), "viewBox": f"0 0 {w} {h}",
                             "font-family": FONTS["family"]})
    rect(root, 0, 0, w, h, fill=PALETTE["paper"])
    for (name, config), left in zip(PANELS.items(), LAYOUT["left"]):
        draw_panel(root, name, config, left)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
