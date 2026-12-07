"""Rebuild the BAT item-cache placement comparison using editable SVG primitives."""
from math import ceil, floor
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", replicate="#FFFF00",
               hash="#D84E4E", bat="#76B6C4", grid="#999999")
FONTS = dict(family="Liberation Sans", title=28.2, axis=28.2, tick=26.0, legend=24)
LAYOUT = dict(width=1144, height=387, top=54, bottom=297.5, plot_width=442.4,
              centers=(100.15, 342.5), bar_width=53.3, hatch_pitch=52.333,
              title_y=40.9, tick_y=332, xlabel_y=366)
SERIES = (("replicate", "BAT-Replicate"), ("hash", "BAT-Hash"), ("bat", "BAT"))
BANDWIDTHS = ("10Gbps", "100Gbps")
PANELS = (
    dict(id="throughput", title="QPS", ylabel="QPS", left=114.15, visible=442.4,
         limits=(75, 140), ticks=(80, 100, 120, 140), values=((110, 86, 121), (110, 128, 128))),
    dict(id="cache-hit-rate", title="Cache Hit Rate", ylabel="Hit Rate (%)", left=689.3,
         visible=434.7, limits=(40, 60), ticks=(40, 45, 50, 55, 60),
         values=((46, 53, 51), (46, 53, 53))),
)


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, width, color=None, **style):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                stroke=color or PALETTE["ink"], stroke_width=width, **style)


def label(parent, x, y, value, role, anchor="middle", **style):
    node(parent, "text", x=x, y=y, text_anchor=anchor, font_size=FONTS[role],
         font_family=FONTS["family"], **style).text = str(value)


def lattice(start, end, origin, step):
    """Yield the section of a periodic grid intersecting an interval."""
    for i in range(ceil((start-origin)/step), floor((end-origin)/step)+1):
        yield origin + i*step


def swatch(parent, x, y, width, height, key):
    name = f"{parent.get('id')}-{key}"
    g = group(parent, name)
    shape = dict(x=x, y=y, width=width, height=height)
    node(g, "rect", **shape, fill=PALETTE[key])
    clip = node(node(g, "defs"), "clipPath", id=name+"-clip")
    node(clip, "rect", **shape)
    h = node(g, "g", clip_path=f"url(#{name}-clip)")
    pitch = LAYOUT["hatch_pitch"]
    right, bottom = x+width, y+height
    if key == "replicate":
        for yy in lattice(y-2, bottom+2, 189.0, pitch/2):
            line(h, x, yy, right, yy, 2.18)
        for delta in lattice(x-bottom-2, right-y+2, 0, pitch):
            line(h, delta+y, y, delta+bottom, bottom, 2.18)
    elif key == "bat":
        for total in lattice(x+y-2, right+bottom+2, 404.30, pitch):
            line(h, total-y, y, total-bottom, bottom, 2.18)
    else:
        for row in range(ceil((y-4-123.65)/(pitch/2)), floor((bottom+4-123.65)/(pitch/2))+1):
            cy = 123.65 + row*pitch/2
            origin = 437.7 + (row % 2)*pitch/4
            for cx in lattice(x-4, right+4, origin, pitch/2):
                node(h, "circle", cx=cx, cy=cy, r=2.62, fill="none",
                     stroke=PALETTE["ink"], stroke_width=2.08)
    node(g, "rect", **shape, fill="none", stroke=PALETTE["ink"], stroke_width=1.75)


def panel(root, cfg):
    g = group(root, cfg["id"])
    left = cfg["left"]
    right = left + cfg["visible"]
    top, bottom = LAYOUT["top"], LAYOUT["bottom"]
    midpoint = left + LAYOUT["plot_width"]/2
    lo, hi = cfg["limits"]

    def y(value):
        return bottom - (bottom-top)*(value-lo)/(hi-lo)

    bars = group(g, cfg["id"]+"-bars")
    width = LAYOUT["bar_width"]
    for bx, bandwidth, values in zip(LAYOUT["centers"], BANDWIDTHS, cfg["values"]):
        cohort = group(bars, cfg["id"]+"-"+bandwidth)
        for j, ((key, _), value) in enumerate(zip(SERIES, values)):
            swatch(cohort, left+bx+(j-1.5)*width, y(value), width, bottom-y(value), key)

    axes = group(g, cfg["id"]+"-axes")
    for tick in cfg["ticks"]:
        yy = y(tick)
        line(axes, left, yy, right, yy, 1.3, PALETTE["grid"], stroke_dasharray="5 2", opacity=.30)
        line(axes, left-7.65, yy, left, yy, 1.75)
        label(axes, left-15.1, yy+8.85, tick, "tick", "end")
    for yy in (top, bottom):
        line(axes, left-1.3, yy, right+(1.3 if cfg["visible"]==LAYOUT["plot_width"] else 0),
             yy, 2.65)
    line(axes, left, top, left, bottom, 2.65)
    if cfg["visible"] == LAYOUT["plot_width"]:
        line(axes, right, top, right, bottom, 2.65)
    for bx, bandwidth in zip(LAYOUT["centers"], BANDWIDTHS):
        line(axes, left+bx, bottom, left+bx, bottom+7.65, 1.75)
        label(axes, left+bx, LAYOUT["tick_y"], bandwidth, "tick")
    label(g, midpoint, LAYOUT["title_y"], cfg["title"], "title")
    label(g, midpoint, LAYOUT["xlabel_y"], "Network Bandwidth", "axis")
    axis_x = left-(73.15 if cfg["id"]=="throughput" else 59.25)
    label(g, 0, 0, cfg["ylabel"], "axis", transform=f"translate({axis_x} {(top+bottom)/2}) rotate(-90)")


def draw(path):
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}")
    node(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for cfg in PANELS:
        panel(root, cfg)
    legend = group(root, "placement-legend")
    for index, (key, name) in enumerate(SERIES):
        yy = 68.6+index*33.9
        swatch(legend, 128.5, yy, 29.0, 16.85, key)
        label(legend, 176.2, yy+17.3-index*0.45, name, "legend", "start")
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw(Path(__file__).with_name("replica.svg"))
