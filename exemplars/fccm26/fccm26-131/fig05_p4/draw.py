"""Rebuild Figure 5 as editable SVG. Latencies are in milliseconds."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "background": "#FFFFFF", "ink": "#000000", "grid": "#A6A6A6",
    "activation": "#9EAFC4", "matmul": "#4A98A0", "dequant": "#3E5E7E",
}
FONTS = {"normal": "DejaVu Sans", "italic": "Lato", "size": 19.6}
LAYOUT = {
    "width": 660, "height": 272, "plot": (132.24, 64.50, 495, 123.87),
    "legend": (132.24, 21.23, 495.53, 31.54), "stroke": 2.47,
    "axis_max": 0.3, "tick_step": 0.1, "bar_height": 28.26,
    "tick_y": 223, "axis_label": (351, 248), "axis_title": "Component Latency (ms)",
}
# Segment shares are estimated from bar widths; totals are printed in the source.
ROWS = [
    ("Quantized", (("activation", .14620), ("matmul", .05277), ("dequant", .03115)),
     95.25, 12.4, 103),
    ("FP16", (("matmul", .06315),), 157.21, 8.6, 163),
]
LEGEND = [
    ("activation", "Dynamic Act. Quant.", 147.70, 164.15, 19.8, .899, 43.54),
    ("matmul", "MatMul", 363.0, 380.30, 19.16, 1.048, 43.3),
    ("dequant", "Dequantization", 467.0, 484.16, 19.18, .934, 43.20),
]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def box(parent, x, y, width, height, color="none", outlined=True):
    return node(parent, "rect", x=x, y=y, width=width, height=height,
                fill=PALETTE.get(color, color), stroke=PALETTE["ink"] if outlined else "none",
                stroke_width=LAYOUT["stroke"], stroke_linejoin="round")


def label(parent, value, x, y, anchor="start", style="normal", stretch=.916, size=None):
    element = node(parent, "text", transform=f"translate({x} {y}) scale({stretch} 1)",
                   text_anchor=anchor, font_family=FONTS[style],
                   font_style=style, font_size=size or FONTS["size"], fill=PALETTE["ink"])
    element.text = value


def legend(root):
    group = node(root, "g", id="component-legend")
    box(group, *LAYOUT["legend"])
    for key, name, swatch_x, text_x, size, stretch, baseline in LEGEND:
        item = node(group, "g", id=f"legend-{key}")
        box(item, swatch_x, 30.93, 11.85, 12.1, key)
        label(item, name, text_x, baseline, stretch=stretch, size=size)


def chart(root):
    x, y, width, height = LAYOUT["plot"]
    scale = width / LAYOUT["axis_max"]
    axes = node(root, "g", id="latency-axis")
    ticks = round(LAYOUT["axis_max"] / LAYOUT["tick_step"])
    for i in range(ticks + 1):
        value = i * LAYOUT["tick_step"]
        tx = x + scale * value
        if 0 < i < ticks:
            node(axes, "line", x1=tx+.03, x2=tx+.03, y1=y, y2=y+height,
                 stroke=PALETTE["grid"], stroke_width=1.83, stroke_dasharray="1.92 2.03")
        label(axes, f"{value:g}", tx-.45, LAYOUT["tick_y"], "middle", stretch=.95, size=19.2)
    box(axes, x, y, width, height)
    label(axes, LAYOUT["axis_title"], *LAYOUT["axis_label"], "middle", "italic", 1.103)
    bars = node(root, "g", id="latency-breakdown")
    for name, segments, cy, gap, baseline in ROWS:
        group = node(bars, "g", id=f"row-{name.lower()}")
        label(group, name, x-20.3, cy+6.0, "end")
        cursor = x
        for key, duration in segments:
            span = duration * scale
            bar = box(group, cursor, cy-LAYOUT["bar_height"]/2, span, LAYOUT["bar_height"], key)
            bar.set("id", f"{name.lower()}-{key}")
            cursor += span
        total = sum(duration for _, duration in segments)
        label(group, f"{total:.3f}", cursor+gap, baseline, style="italic", stretch=1.0)


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    node(root, "title").text = "Component latency of quantized and FP16 linear layers"
    box(root, 0, 0, width, height, "background", outlined=False)
    legend(root)
    chart(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
