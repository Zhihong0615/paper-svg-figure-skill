"""Generate Figure 9 with editable SVG text, bars, axes and hatch strokes."""
from math import ceil, floor, log10
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000", "grid": "#DDDDDD",
           "CPU": "#9D9E9D", "GPU": "#F28E2B", "ExSpike": "#4E79A7"}
FONTS = {"family": "DejaVu Sans", "category": 26.67, "number": 23.33,
         "title": 30, "panel": 26.67, "exponent": 16.4}
LAYOUT = {"width": 969, "height": 688, "left": 151.4, "right": 892,
          "bar_height": 54.35, "row_gap": 59.23, "hatch_period": 80/3,
          "axis_width": 2.4, "outline": 1.4}
SERIES = ("CPU", "GPU", "ExSpike")
PANELS = (
    dict(key="latency", tag="(a)", title="Latency Speedup", top=40.6, bottom=256.2,
         row=89.75, scale="linear", unit=1.970, values=(1, 318.1, 30),
         labels=("1.00×", "318.1×", "30.0×"), tick_y=297.1, title_y=335.0),
    dict(key="energy", tag="(b)", title="Energy Efficiency Improvement", top=362.2,
         bottom=577.8, row=411.36, scale="log", unit=185.88, values=(1, 210, 7046),
         labels=("1.0×", "210×", "7046×"), tick_y=621.0, title_y=661.1),
)


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): f"{v:.5f}" if isinstance(v, float)
                                       else str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, width, color="ink", **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE[color],
                stroke_width=width, **attrs)


def label(parent, x, y, value, role, anchor="start", bold=False):
    node(parent, "text", x=x, y=y, font_size=FONTS[role], text_anchor=anchor,
         font_weight="bold" if bold else "normal").text = str(value)


def swatch(parent, defs, name, series, x, y, w, h):
    """Clip a regular family of diagonal lines to the colored bar."""
    g = group(parent, name)
    bounds = dict(x=x, y=y, width=w, height=h)
    node(g, "rect", **bounds, fill=PALETTE[series])
    if series != "CPU":
        clip = node(defs, "clipPath", id=f"clip-{name}")
        node(clip, "rect", **bounds)
        hatch = node(g, "g", clip_path=f"url(#clip-{name})")
        period = LAYOUT["hatch_period"]
        direction = 1 if series == "GPU" else -1
        phase = 8.0 if direction == 1 else 7.5
        start = phase + direction*y
        for i in range(floor((x-start-h)/period), ceil((x+w-start+h)/period)+1):
            a = start+i*period
            line(hatch, a, y, a+direction*h, y+h, 1.40)
    node(g, "rect", **bounds, fill="none", stroke=PALETTE["ink"],
         stroke_width=LAYOUT["outline"])


def draw_panel(root, defs, p):
    g = group(root, p["key"])
    left, right = LAYOUT["left"], LAYOUT["right"]
    bottom, top = p["bottom"], p["top"]
    log_axis = p["scale"] == "log"

    def project(value):
        return left + p["unit"]*(log10(value) if log_axis else value)

    axes = group(g, p["key"]+"-axes")
    ticks = [10**k for k in range(4)] if log_axis else range(0, 351, 50)
    for k, value in enumerate(ticks):
        x = project(value)
        if k:
            line(axes, x, bottom, x, top, 1, "grid", stroke_dasharray="4.8 2.1")
        line(axes, x, bottom, x, bottom+11.7, LAYOUT["axis_width"])
        if log_axis:
            label(axes, x-7.0, p["tick_y"], "10", "number", "middle")
            label(axes, x+8.3, p["tick_y"]-9.4, k, "exponent")
            for m in range(2, 10):
                minor = project(value*m)
                if minor < right:
                    line(axes, minor, bottom, minor, bottom+6.7, 1.9)
        else:
            label(axes, x, p["tick_y"], value, "number", "middle")
    line(axes, left, top, left, bottom, LAYOUT["axis_width"])
    line(axes, left, bottom, right, bottom, LAYOUT["axis_width"])
    bars = group(g, p["key"]+"-bars")
    for i, (series, value, annotation) in enumerate(zip(SERIES, p["values"], p["labels"])):
        mid = p["row"]+i*LAYOUT["row_gap"]
        end = project(value)
        line(axes, left-11.7, mid, left, mid, LAYOUT["axis_width"])
        label(axes, left-23, mid+10, series, "category", "end")
        if end > left:
            h = LAYOUT["bar_height"]
            swatch(bars, defs, p["key"]+"-"+series, series, left, mid-h/2, end-left, h)
        label(bars, end+(5.8 if log_axis else 7.5), mid+6.5, annotation, "number")
    label(g, (left+right)/2, p["title_y"], p["title"], "title", "middle")
    label(g, 18.4, top+0.25, p["tag"], "panel", bold=True)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    root.set("font-family", FONTS["family"])
    defs = node(root, "defs")
    node(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for panel in PANELS:
        draw_panel(root, defs, panel)
    legend = group(root, "legend")
    for series, x in zip(SERIES, (333.2, 459.5, 587.8)):
        swatch(legend, defs, "legend-"+series, series, x, 22.8, 34.5, 18.65)
        label(legend, x+45.2, 42, series, "category")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
