"""Rebuild FCCM 2026 Figure 11 with editable SVG bars, axes, and labels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "a100-bf16": "#1f77b4", "a100-int8": "#17becf", "a100-int4": "#ff7f0e",
    "mi210-bf16": "#d62728", "mi210-int8": "#2ca02c", "lut-llm": "#bcbd22",
    "ink": "#000000", "paper": "#ffffff", "legend-border": "#d6d6d6",
}
FONTS = dict(family="DejaVu Sans", axis=18.7, summary=19.75, legend=16.86)
LAYOUT = dict(width=1061, height=566, first_center=141.8, group_step=117.99,
              bar_width=15.73, summary_width=18.32, summary_center=957.15,
              legend_columns=(85.2, 334.8, 592.1), legend_rows=(43.5, 68.2))
SERIES = {
    "a100-bf16": "A100 BF16 Baseline", "a100-int8": "A100 GPTQ INT8",
    "a100-int4": "A100 GPTQ INT4", "mi210-bf16": "MI210 BF16 Baseline",
    "mi210-int8": "MI210 GPTQ INT8", "lut-llm": "LUT-LLM",
}
CONFIGS = ["[32,16]", "[32,64]", "[32,256]", "[128,16]", "[128,64]", "[128,256]"]
# Speedups digitized from bar heights using each panel's tick interval.
END_TO_END = [
    (1, 2.513, 2.735, .902, .902, 2.282),
    (1, 2.312, 2.479, .829, .824, 2.665),
    (1, 2.317, 2.671, .902, .887, 2.925),
    (1, 2.518, 2.74, .912, .872, 1.138),
    (1, 2.312, 2.483, .829, .819, 2.041),
    (1, 2.317, 2.671, .902, .887, 2.704),
]
DECODING = [
    (1, 2.502, 2.731, .892, .926, 2.806),
    (1, 2.301, 2.469, .818, .823, 2.821),
    (1, 2.307, 2.659, .897, .888, 2.963),
    (1, 2.502, 2.731, .892, .926, 2.811),
    (1, 2.301, 2.474, .818, .823, 2.825),
    (1, 2.307, 2.664, .897, .888, 2.968),
]
# Panel bounds (left, top, right, bottom), vertical pixels per unit, and ticks.
PANELS = {
    "end-to-end": ((71.35, 21.84, 802.5, 271.47), 60.98, range(5), END_TO_END),
    "decoding": ((71.35, 289.46, 802.5, 489.02), 61.29, range(4), DECODING),
    "end-to-end-mean": ((874.93, 21.02, 1039.66, 263.97), 84.34,
                        (0, .5, 1, 1.5, 2, 2.5), [(1, 2.375, 2.621, .876, .865, 2.191)]),
    "decoding-mean": ((874.93, 291.65, 1039.66, 512.24), 70.13,
                      range(4), [(1, 2.366, 2.617, .870, .879, 2.865)]),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float)
                                      else str(v) for k, v in attrs.items()})


def label(parent, x, y, value, size, anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, text_anchor=anchor, font_size=size, **attrs).text = value


def rect(parent, x, y, w, h, fill, stroke="none", weight=0, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=fill,
                   stroke=stroke, stroke_width=weight, **attrs)


def tick(parent, x, y, dx, dy, weight):
    element(parent, "line", x1=x, y1=y, x2=x+dx, y2=y+dy,
            stroke=PALETTE["ink"], stroke_width=weight)


def draw_panel(root, name, bounds, scale, ticks, data):
    left, top, right, bottom = bounds
    summary = name.endswith("-mean")
    decoding = name.startswith("decoding")
    size = FONTS["summary" if summary else "axis"]
    width = LAYOUT["summary_width" if summary else "bar_width"]
    group = element(root, "g", id=name)
    bars = element(group, "g", id=name+"-bars")
    axes = element(group, "g", id=name+"-axes")
    weight = 1.7 if summary else 1.55
    for i, row in enumerate(data):
        cx = LAYOUT["summary_center"] if summary else LAYOUT["first_center"] + i*LAYOUT["group_step"]
        cluster = element(bars, "g", id=f"{name}-group-{i+1}")
        for j, (series, value) in enumerate(zip(SERIES, row)):
            h = value * scale
            bar = rect(cluster, cx+(j-len(row)/2)*width, bottom-h, width, h,
                       PALETTE[series], PALETTE["ink"], 1.88)
            element(bar, "title").text = f"{SERIES[series]} · {value:g}×"
        tick(axes, cx, bottom, 0, 7.05, weight)
        if decoding:
            label(axes, cx, bottom+27.4 if not summary else bottom+29,
                  "Geomean" if summary else CONFIGS[i], size)
    rect(axes, left, top, right-left, bottom-top, "none", PALETTE["ink"], weight)
    for val in ticks:
        y = bottom - val * scale
        tick(axes, left, y, -6.7, 0, weight)
        label(axes, left-(13.9 if summary else 13.4), y+size*(.393 if summary else .37), f"{val:.1f}" if summary and not decoding else str(val),
              size, "end")
    if not summary:
        mid = (bottom+top)/2
        label(axes, 0, 0, "Decoding Speedup" if decoding else "End-to-end Speedup",
              size, transform=f"translate(34.4 {mid}) rotate(-90)")
        if decoding:
            label(axes, (left+right)/2, 541.8, "Inference Config ([input len, output len])", size)


def draw_legend(root):
    g = element(root, "g", id="legend")
    rect(g, 78.9, 30.1, 715, 54.3, PALETTE["paper"], PALETTE["legend-border"], 1.7, rx=3.5)
    for index, (key, title) in enumerate(SERIES.items()):
        x = LAYOUT["legend_columns"][index//2]
        y = LAYOUT["legend_rows"][index%2]
        item = element(g, "g", id="legend-"+key)
        rect(item, x, y-6, 33.6, 12, PALETTE[key], PALETTE["ink"], 1.88)
        label(item, x+47.2, y+6.1, title, FONTS["legend"], "start")


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}",
                      attrib={"font-family": FONTS["family"]})
    rect(root, 0, 0, width, height, PALETTE["paper"])
    for name, panel in PANELS.items():
        draw_panel(root, name, *panel)
    draw_legend(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
