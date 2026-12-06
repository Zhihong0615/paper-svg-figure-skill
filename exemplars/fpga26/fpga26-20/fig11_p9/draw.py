"""Draw TeLLMe's normalized latency breakdown with editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "Attention": "#5B9BD4", "Linear": "#EC7C30", "RMSNorm": "#A4A4A4",
    "Weight Loading": "#FFC000", "grid": "#D8D9D8",
    "paper": "#FFFFFF", "text": "#000000",
}
FONTS = {"family": "Liberation Serif", "phase": 22.1, "percent": 22.5,
         "tick": 16.7, "legend": 20.6}
LAYOUT = {
    "width": 1041, "height": 275, "origin": 95.18, "plot_width": 906.86,
    "grid_top": 20, "grid_bottom": 189.85, "grid_stroke": 1.46,
    "tick_step": 10, "tick_baseline": 214.7, "bar_height": 36.46, "value_dx": -0.5,
    "legend_x": (225.55, 408.2, 566.85, 763.05), "legend_top": 238.33,
    "swatch": 10.3, "legend_gap": 4.35, "legend_baseline": 250,
}
COMPONENTS = ("Attention", "Linear", "RMSNorm", "Weight Loading")
# Each row carries bar top, category label anchor, value baseline, and shares.
ROWS = (
    ("Prefill", 35.33, (85.3, 59.05), 62.15, (18, 70, 9, 3)),
    ("Decode", 126.26, (87.5, 151.05), 152.25, (31, 9, 1, 59)),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v)
                                       for k, v in attrs.items()})


def label(parent, x, y, value, role, anchor="start", bold=False):
    node = element(parent, "text", x=x, y=y, font_size=FONTS[role],
                   text_anchor=anchor, font_weight="bold" if bold else "normal",
                   fill=PALETTE["paper" if bold else "text"])
    node.text = value


def position(percent):
    return LAYOUT["origin"] + percent * LAYOUT["plot_width"] / 100


def draw_axis(svg):
    grid = element(svg, "g", id="grid")
    ticks = element(svg, "g", id="axis-labels")
    for value in range(0, 101, LAYOUT["tick_step"]):
        x = position(value)
        element(grid, "line", x1=x, x2=x, y1=LAYOUT["grid_top"],
                y2=LAYOUT["grid_bottom"], stroke=PALETTE["grid"],
                stroke_width=LAYOUT["grid_stroke"])
        label(ticks, x, LAYOUT["tick_baseline"], f"{value}%", "tick", "middle")


def draw_row(svg, phase, top, anchor, baseline, shares):
    if len(shares) != len(COMPONENTS) or sum(shares) != 100:
        raise ValueError(f"{phase} needs one share per component totaling 100")
    row = element(svg, "g", id=phase.lower())
    bars = element(row, "g", id=f"{phase.lower()}-segments")
    labels = element(row, "g", id=f"{phase.lower()}-labels")
    label(labels, *anchor, phase, "phase", "end")
    start = 0
    for component, share in zip(COMPONENTS, shares):
        element(bars, "rect", x=position(start), y=top,
                width=position(start + share) - position(start),
                height=LAYOUT["bar_height"], fill=PALETTE[component])
        label(labels, position(start + share / 2) + LAYOUT["value_dx"], baseline, f"{share}%",
              "percent", "middle", bold=True)
        start += share


def draw_legend(svg):
    legend = element(svg, "g", id="legend")
    size = LAYOUT["swatch"]
    for component, x in zip(COMPONENTS, LAYOUT["legend_x"]):
        entry = element(legend, "g", id="key-" + component.lower().replace(" ", "-"))
        element(entry, "rect", x=x, y=LAYOUT["legend_top"], width=size,
                height=size, fill=PALETTE[component])
        label(entry, x + size + LAYOUT["legend_gap"], LAYOUT["legend_baseline"],
              component, "legend")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg",
                     "width": str(w), "height": str(h), "viewBox": f"0 0 {w} {h}",
                     "font-family": FONTS["family"]})
    element(svg, "title").text = "TeLLMe LLM inference latency breakdown (length = 128)"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    draw_axis(svg)
    for row in ROWS:
        draw_row(svg, *row)
    draw_legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
