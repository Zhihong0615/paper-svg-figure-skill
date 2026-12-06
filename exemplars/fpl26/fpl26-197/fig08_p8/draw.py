"""Generate the two parameter sweeps in Figure 8 using editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "frame": "#323232", "grid": "#d7d7d7",
    "cache": "#2563eb", "bitmap": "#ef4444", "comet": "#0fb980",
    "single": "#fcd34d", "four": "#f59e0b", "eight": "#d97706",
}
FONTS = {"family": "Nimbus Roman", "tick": 32.62, "axis": 37.72, "panel": 34.5, "legend": 30.08}
LAYOUT = {
    "canvas": (2124, 518), "top": 63.74, "baseline": 306.06,
    "axes_width": 903.2, "first_center": 109.38, "group_step": 171.04,
    "bar_width": 22.805, "stroke": 2, "legend_frame": (248.05, 402.90, 1624.0, 94.0),
    "legend_columns": (260.12, 815.0, 1392.5), "legend_rows": ((414.8, 436.02), (457.1, 478.03)),
}
SERIES = {
    "cache": "COMET Cache (BJP-constrained)",
    "bitmap": "Bitmap (BDP-constrained)",
    "comet": "COMET Bitmap (BJP-constrained)",
    "single": "SDR-RDMA (Single 128 MiB msg)",
    "four": "SDR-RDMA (4 128 MiB msgs)",
    "eight": "SDR-RDMA (8 128 MiB msgs)",
}
# Capacities inferred from the plotted heights and tick spacing.
PANELS = [
    dict(id="a", x=146.17, title="Link Bandwidth", labels=["100G","200G","400G","800G","1.6T"],
         tick=390, tick_spacing=36.30, ylabel_x=46.2,
         capacities=[[2367,328,2061,769,192,96],[1198,164,1030,769,192,96],
                     [606,82,515,769,192,96],[307,41,257,769,192,96],[155,20,128,769,192,96]]),
    dict(id="b", x=1199.22, title="Round-Trip Time", labels=["5ms","10ms","15ms","20ms","25ms"],
         tick=130, tick_spacing=37.27, ylabel_x=1115.2,
         capacities=[[606,b,515,769,192,96] for b in (412,206,137,103,82)]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, width, height, fill, stroke="none", weight=2):
    return element(parent, "rect", x=x, y=y, width=width, height=height,
                   fill=PALETTE[fill], stroke=PALETTE.get(stroke, stroke), stroke_width=weight)


def line(parent, x, y, xx, yy, color="ink", **extra):
    return element(parent, "line", x1=x, y1=y, x2=xx, y2=yy,
                   stroke=PALETTE[color], stroke_width=LAYOUT["stroke"], **extra)


def label(parent, value, x, y, style, anchor="middle", **extra):
    element(parent, "text", x=x, y=y, font_size=FONTS[style],
            text_anchor=anchor, **extra).text = str(value)


def draw_panel(svg, p):
    panel = group(svg, "panel-" + p["id"])
    left, top, bottom = p["x"], LAYOUT["top"], LAYOUT["baseline"]
    right = left + LAYOUT["axes_width"]
    middle = (left + right) / 2
    axes = group(panel, "axes-" + p["id"])
    for i in range(7):
        y = bottom - i*p["tick_spacing"]
        if i:
            line(axes, left, y, right, y, "grid", stroke_dasharray="2,3.30")
        line(axes, left-8.75, y, left, y)
        label(axes, i*p["tick"], left-17.7, y+11.67, "tick", "end")
    bars = group(panel, "bars-" + p["id"])
    width = LAYOUT["bar_width"]
    for i, (category, values) in enumerate(zip(p["labels"], p["capacities"])):
        center = left + LAYOUT["first_center"] + i*LAYOUT["group_step"]
        cluster = group(bars, f'{p["id"]}-{category.replace(".","_")}')
        for j, (key, capacity) in enumerate(zip(SERIES, values)):
            height = capacity * p["tick_spacing"] / p["tick"]
            rect(cluster, center + (j - len(values)/2)*width, bottom-height, width, height, key, "ink")
        line(axes, center, bottom, center, bottom+8.8)
        label(axes, category, center+0.15, 345.92, "tick")
    frame = group(panel, "frame-" + p["id"])
    element(frame, "rect", x=left, y=top, width=right-left, height=bottom-top,
            fill="none", stroke=PALETTE["ink"], stroke_width=2.02)
    label(panel, f'({p["id"]})', middle, 44, "panel", font_weight="bold")
    label(panel, p["title"], middle, 389, "axis")
    label(panel, "Max Connections", 0, 0, "axis",
          transform=f'translate({p["ylabel_x"]} {(top+bottom)/2}) rotate(-90)')


def draw_legend(svg):
    legend = group(svg, "legend")
    rect(legend, *LAYOUT["legend_frame"], "paper", "frame", 2.22)
    for x, keys in zip(LAYOUT["legend_columns"], [("bitmap","cache"), ("comet","single"), ("four","eight")]):
        for (y, baseline), key in zip(LAYOUT["legend_rows"], keys):
            item = group(legend, "legend-" + key)
            rect(item, x, y, 60.2, 21.1, key, "ink")
            label(item, SERIES[key], x+84.3, baseline, "legend", "start")


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg", "width":str(w),
                             "height":str(h), "viewBox":f"0 0 {w} {h}", "font-family":FONTS["family"]})
    rect(svg, 0, 0, w, h, "paper")
    for panel in PANELS:
        draw_panel(svg, panel)
    draw_legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
