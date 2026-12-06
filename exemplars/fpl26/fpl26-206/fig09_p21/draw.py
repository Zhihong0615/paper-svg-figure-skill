"""Draw the SkipOPU KV-cache bandwidth figure with editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#fcfcfc",
    "dense": "#ea5545", "interval": "#ef9b20", "token": "#87bc45",
    "skip": "#27aeef", "cap": "#a0b1ba", "sparse_cache": "#ff0000",
    "dense_cache": "#0000ff",
}
FONTS = {"serif": "Liberation Serif", "tick": 16, "category": 22.35, "axis": 28.75}
LAYOUT = {
    "width": 1821, "height": 687, "left": 259.03, "right": 1565.2,
    "top": 145.2, "bottom": 633.2, "first_center": 379.1, "pitch": 152.15,
    "bar_width": 30.43, "bandwidth_min": 200, "pixels_per_gbs": 1.8075,
    "cache_origin": 657.2, "pixels_per_mb": .9545,
}
# Bandwidth values read from the plotted heights. The last column gives the
# full SkipOPU height, including the gray upper segment.
CASES = [(a, b) for a in (128, 1024) for b in (128, 256, 512, 1024)]
BANDWIDTH = [
    (368, 257.5, 265.4, 302.2, 366.6), (378.6, 262, 282.5, 318.8, 388.2),
    (390.1, 264.5, 308.6, 340.5, 416.8), (400.3, 270.3, 330.3, 361.5, 440.4),
    (406, 272.4, 345.5, 375.5, 458.9), (406.7, 272.4, 350.6, 377.4, 460.8),
    (408, 273, 352.5, 379.3, 464.1), (409.2, 273.6, 360.2, 383.1, 467.9),
]
CACHE_MB = {"sparse_cache": [48, 72, 120, 217, 217, 241, 287, 384],
            "dense_cache": [64, 96, 160, 288, 288, 320, 384, 512]}
REFERENCE_GBS = 460.8


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def rect(parent, x, y, w, h, color, **attrs):
    return node(parent, "rect", x=x, y=y, width=w, height=h, fill=color, **attrs)


def line(parent, x1, y1, x2, y2, color, width=1, **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color,
                stroke_width=width, **attrs)


def label(parent, x, y, value, size, anchor="start", **attrs):
    node(parent, "text", x=x, y=y, font_size=size, text_anchor=anchor, **attrs).text = str(value)


def center(i):
    return LAYOUT["first_center"] + i * LAYOUT["pitch"]


def bandwidth_y(value):
    return LAYOUT["bottom"] - (value - LAYOUT["bandwidth_min"]) * LAYOUT["pixels_per_gbs"]


def cache_y(value):
    return LAYOUT["cache_origin"] - value * LAYOUT["pixels_per_mb"]


def triangle(parent, x, y, half_w, half_h, color, stroke_width):
    node(parent, "polygon", points=f"{x},{y-half_h} {x+half_w},{y+half_h} {x-half_w},{y+half_h}",
         fill="white", stroke=color, stroke_width=stroke_width)


def draw_chart(parent):
    left, right, top, bottom = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    grid = group(parent, "grid")
    bars = group(parent, "bandwidth-bars")
    axes = group(parent, "axes")
    for value in range(200, 451, 50):
        y = bandwidth_y(value)
        line(grid, left, y, right, y, PALETTE["grid"], 2)
        line(axes, left-6, y, left, y, "black")
        label(axes, left-12, y+6.4, value, FONTS["tick"], "end")
    for value in range(100, 501, 100):
        y = cache_y(value)
        line(axes, right, y, right+6, y, "black")
        label(axes, right+10.5, y+6.0, value, FONTS["tick"])
    w = LAYOUT["bar_width"]
    for i, ((a, b), values) in enumerate(zip(CASES, BANDWIDTH)):
        x = center(i)
        line(grid, x, top, x, bottom, PALETTE["grid"], 2)
        line(axes, x, bottom, x, bottom+6, "black")
        label(axes, x, bottom+29, f"[{a}, {b}]", FONTS["category"], "middle")
        case = group(bars, f"bandwidth-{a}-{b}")
        for j, key in enumerate(("dense", "interval", "token", "skip")):
            y = bandwidth_y(values[j])
            rect(case, x+(j-2)*w, y, w, bottom-y, PALETTE[key])
        rect(case, x+w, bandwidth_y(values[4]), w, bandwidth_y(values[3])-bandwidth_y(values[4]), PALETTE["cap"])
    rect(axes, left, top, right-left, bottom-top, "none", stroke="black", stroke_width=1.55)
    for x, y, s in [(209.9, 390, "Effective Bandwidth/(GB/s)"), (1625, 391, "KV Cache Size/(MB)")]:
        label(axes, 0, 0, s, FONTS["axis"], "middle", transform=f"translate({x} {y}) rotate(-90)")
    for key, values in CACHE_MB.items():
        series = group(parent, key.replace("_", "-"))
        pts = [(center(i)+w*.52, cache_y(v)) for i, v in enumerate(values)]
        # Each first-coordinate block is an independent configuration sweep.
        for first in dict.fromkeys(a for a, _ in CASES):
            sweep = [pt for pt, case in zip(pts, CASES) if case[0] == first]
            node(series, "polyline", points=" ".join(f"{x},{y-1.1}" for x, y in sweep),
                 fill="none", stroke=PALETTE[key], stroke_width=2.3)
        for x, y in pts:
            if key == "sparse_cache":
                node(series, "circle", cx=x, cy=y, r=4.8, fill="white", stroke=PALETTE[key], stroke_width=1.8)
            else:
                triangle(series, x, y, 4.6, 4.2, PALETTE[key], 1.6)


def draw_legend(parent):
    legend = group(parent, "legend")
    rect(legend, 263.7, 152.1, 459.5, 90.9, "white", stroke="black", stroke_width=1.2)
    for x, key, name in [(277.5, "dense", "Dense"), (361.3, "interval", "Sparse+Int."),
                         (480.7, "token", "Sparse+Token"), (618.6, "skip", "SkipOPU")]:
        rect(legend, x, 166.4, 28.6, 28.8, PALETTE[key], stroke="black", stroke_width=1.2)
        if key == "skip":
            node(legend, "polygon", points=f"{x},166.4 {x+28.6},166.4 {x},195.2",
                 fill=PALETTE["cap"], stroke="black", stroke_width=1.2)
        label(legend, x+35.6, 185.1, name, 16)
    node(legend, "circle", cx=330.8, cy=220.1, r=11.6, stroke=PALETTE["sparse_cache"], fill="white")
    label(legend, 350, 224.1, "Sparse Cache Size", 16)
    triangle(legend, 549.7, 218.8, 15.5, 11.5, PALETTE["dense_cache"], 1.2)
    label(legend, 566.3, 224.1, "Dense Cache Size", 16)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["serif"]})
    defs = node(svg, "defs")
    soften = node(defs, "filter", id="print-softness", x="-5%", y="-5%", width="110%", height="110%")
    node(soften, "feGaussianBlur", stdDeviation=".7")
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    header = group(svg, "running-header")
    label(header, 17.6, 46, "SkipOPU", 37)
    label(header, 1803.2, 46, "21", 34, "end")
    draw_chart(group(svg, "plot", filter="url(#print-softness)"))
    draw_legend(svg)
    ref = group(svg, "bandwidth-reference")
    y = bandwidth_y(REFERENCE_GBS) - 1.65
    line(ref, LAYOUT["left"], y, LAYOUT["right"], y, PALETTE["sparse_cache"], 1, stroke_dasharray="3.5 3.5")
    label(ref, 1560.5, y+13.3, f"{REFERENCE_GBS}GB/s", 14, "end", fill=PALETTE["sparse_cache"])
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
