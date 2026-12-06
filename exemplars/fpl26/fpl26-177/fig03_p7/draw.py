"""Draw the FlexViT FPGA utilization chart using editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000", "bar": "#00008B", "grid": "#BFBFBF"}
FONTS = {"family": "DejaVu Sans", "tick": 23.3, "axis": 25.8}
LAYOUT = {
    "width": 978, "height": 301,
    "left": 134.0, "right": 954.5, "top": 28.9, "bottom": 189.3,
    "side_padding": 7.4, "bar_fraction": 0.7, "axis_stroke": 3.6,
    "tick_length": 15.7, "x_tick_baseline": 238.5, "y_tick_right": 104.1,
    "x_title_baseline": 276.0, "y_title_baseline": 40.5,
    "maximum": 100, "step": 25,
}
# The source paragraph reports BRAM, LUT and DSP. FF is read from the plot.
RESOURCES = [("BRAM", 83.9), ("FF", 37.7), ("LUT", 69.3), ("DSP", 71.8)]
AXIS_TITLES = ("Resource Type", "Utilization (%)")


def element(parent, tag, **attrs):
    def serialize(value):
        return f"{value:.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): serialize(v) for k, v in attrs.items()})


def line(parent, x1, y1, x2, y2, **style):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **style)


def label(parent, value, x, y, size, anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, font_size=FONTS[size],
            text_anchor=anchor, **attrs).text = str(value)


def build_chart():
    p = LAYOUT
    w, h = p["width"], p["height"]
    left, right, top, base = (p[k] for k in ("left", "right", "top", "bottom"))
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "FlexViT resource utilization on the PYNQ-Z2 board"
    element(root, "rect", id="background", width=w, height=h, fill=PALETTE["paper"])
    defs = element(root, "defs")
    soften = element(defs, "filter", id="print-edge", color_interpolation_filters="sRGB")
    element(soften, "feGaussianBlur", stdDeviation="0.55")
    grid = element(root, "g", id="grid", stroke=PALETTE["grid"], stroke_width=2.1,
                   stroke_dasharray="7.9 3.51", stroke_dashoffset=0.7, filter="url(#print-edge)")
    bars = element(root, "g", id="resource-bars", fill=PALETTE["bar"])
    axes = element(root, "g", id="axes", filter="url(#print-edge)", stroke=PALETTE["ink"],
                   stroke_width=p["axis_stroke"], fill="none")
    ticks = element(root, "g", id="tick-labels", filter="url(#print-edge)", font_family=FONTS["family"])
    titles = element(root, "g", id="axis-titles", filter="url(#print-edge)", font_family=FONTS["family"])
    element(axes, "rect", x=left, y=top, width=right-left, height=base-top)

    def y_at(value):
        return base - value / p["maximum"] * (base - top)

    for value in range(0, p["maximum"] + 1, p["step"]):
        y = y_at(value)
        if 0 < value < p["maximum"]:
            grid_y = y + {25: -0.8, 50: 0.0, 75: -0.2}.get(value, 0)
            line(grid, left, grid_y, right, grid_y)
        line(axes, left-p["tick_length"], y, left, y)
        label(ticks, value, p["y_tick_right"], y+8.8+1.35*(1-value/p["maximum"]), "tick", "end")

    pitch = (right-left-2*p["side_padding"]) / len(RESOURCES)
    width = pitch * p["bar_fraction"]
    for index, (name, value) in enumerate(RESOURCES):
        center = left + p["side_padding"] + (index+0.5)*pitch
        y = y_at(value)
        element(bars, "rect", id=f"bar-{name.lower()}", x=center-width/2-0.5,
                y=y, width=width, height=base-y)
        line(axes, center, base, center, base+p["tick_length"])
        label(ticks, name, center-0.5, p["x_tick_baseline"], "tick")

    label(titles, AXIS_TITLES[0], (left+right)/2-0.8, p["x_title_baseline"], "axis")
    label(titles, AXIS_TITLES[1], 0, 0, "axis",
          transform=f'translate({p["y_title_baseline"]} {(top+base)/2+1}) rotate(-90)')
    ET.indent(root, space="  ")
    return ET.ElementTree(root)


if __name__ == "__main__":
    build_chart().write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
