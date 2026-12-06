"""Generate the editable dual-axis performance chart with Python's standard library."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "decode": "#57a178",
    "prefill": "#6585e5", "decode_axis": "#2e8b57", "prefill_axis": "#4069e1",
    "grid": "#eeeeee", "shadow": "#c2c2c2", "edge": "#898989",
}
FONTS = {"family": "DejaVu Serif", "legend": 23.14, "axis": 18.1,
         "tick": 14.02, "category": 14.1, "value": 12.06}
LAYOUT = {"width": 1026, "height": 566, "left": 68.35, "right": 968.18,
          "top": 41.05, "bottom": 446.75, "first": 138.9, "step": 84.35,
          "bar": 29.52, "legend_x": 224.4, "legend_y": 20.7}
# Prompt tokens, generated tokens, decoding tokens/s, prefill seconds.
DATA = [(64,128,24.6,.45), (128,128,23.3,.96), (128,256,21.0,.96),
        (128,512,17.6,.96), (256,256,19.1,2.25), (256,512,16.2,2.25),
        (256,1024,12.4,2.25), (512,512,14.1,5.89), (512,768,12.4,5.89),
        (512,1024,11.2,5.89)]
SCALES = {"decode": 26, "prefill": 7}
LABELS = {"decode": "Decoding Throughput", "prefill": "Prefill Time",
          "x": "Configuration [Prompt Length, Generation Length]"}


def element(parent, tag, **attrs):
    values = {key.replace("_", "-"): (f"{v:.4f}" if isinstance(v, float) else str(v))
              for key, v in attrs.items()}
    return ET.SubElement(parent, tag, values)


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, color, **style):
    return element(parent, "rect", x=x, y=y, width=w, height=h,
                   fill=PALETTE[color], **style)


def line(parent, x, y, x2, y2, width=1, color="ink", **style):
    element(parent, "line", x1=x, y1=y, x2=x2, y2=y2, stroke_width=width,
            stroke=PALETTE[color], **style)


def label(parent, x, y, value, role, color="ink", anchor="middle", angle=0):
    style = {"transform": f"rotate({angle} {x} {y})"} if angle else {}
    node = element(parent, "text", x=x, y=y, fill=PALETTE[color],
                   font_family=FONTS["family"], font_size=FONTS[role],
                   font_weight="normal" if role == "legend" else "bold",
                   text_anchor=anchor, **style)
    node.text = value


def ordinate(value, series):
    return LAYOUT["bottom"] - (LAYOUT["bottom"]-LAYOUT["top"])*value/SCALES[series]


def draw_series(svg):
    base, width = LAYOUT["bottom"], LAYOUT["bar"]
    grid = group(svg, "throughput-grid")
    for value in range(5, SCALES["decode"]+1, 5):
        y = ordinate(value, "decode")
        line(grid, LAYOUT["left"], y, LAYOUT["right"], y, 1.6, "grid",
             stroke_dasharray="3.25 1.28")
    bars = group(svg, "configuration-pairs")
    for i, (prompt, gen, decode, prefill) in enumerate(DATA):
        x = LAYOUT["first"] + i*LAYOUT["step"]
        pair = group(bars, f"config-{prompt}-{gen}")
        for series, value, left, fmt in [("prefill", prefill, x-width, ".2f"),
                                         ("decode", decode, x, ".1f")]:
            top = ordinate(value, series)
            rect(pair, left, top, width, base-top, series,
                 stroke=PALETTE["edge"], stroke_width=.34)
            label(pair, left+width/2, top-5.1, format(value, fmt), "value")
        line(pair, x, base, x, base+3.5, .9)
        label(pair, x-2.08, base+14.52, f"[{prompt},{gen}]", "category", anchor="end", angle=-45)


def draw_axes(svg):
    x0, x1, base, top = (LAYOUT[k] for k in ("left","right","bottom","top"))
    axes = group(svg, "axes")
    line(axes, x0, base, x1, base, 1.45)
    for series, x, sign, step in [("decode", x0, -1, 5), ("prefill", x1, 1, 1)]:
        g = group(axes, series+"-axis")
        line(g, x, top, x, base+.7, 1.45)
        color = series+"_axis"
        for v in range(0, SCALES[series]+1, step):
            y = ordinate(v, series)
            line(g, x, y, x+sign*3.7, y, .8)
            label(g, x+sign*7.1, y+5.3, str(v), "tick", color,
                  "end" if sign<0 else "start")
        unit = "tokens/s" if series == "decode" else "s"
        label(g, x+sign*34.6+.2, (base+top)/2+.3, f"{LABELS[series]} ({unit})",
              "axis", color, angle=-90)
    label(axes, (x0+x1)/2+.7, 542.0, LABELS["x"], "axis")


def draw_legend(svg):
    g = group(svg, "legend")
    x, y = LAYOUT["legend_x"], LAYOUT["legend_y"]
    rect(g, x+2.2, y+2.4, 588, 41.3, "shadow", rx=4)
    rect(g, x, y, 588, 41.3, "paper", rx=4, stroke=PALETTE["ink"], stroke_width=1)
    for series, offset in [("decode",9.0), ("prefill",377.0)]:
        rect(g, x+offset, y+10.6, 46.4, 16.3, series)
        label(g, x+offset+64.8, y+27.32, LABELS[series], "legend", anchor="start")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "TeLLMe LLM Inference Performance"
    rect(svg, 0, 0, w, h, "paper")
    draw_series(svg)
    draw_axes(svg)
    draw_legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
