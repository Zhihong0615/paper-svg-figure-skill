"""Draw the spatial tiling latency benchmark with editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "increase": "#8b0000",
    "cells": [
        ["#24848d", "#46317e", "#46095c", "#471265"],
        ["#1f948b", "#404387", "#471669", "#440154"],
        ["#38b976", "#365a8c", "#472676", "#470f62"],
        ["#fde724", "#218d8c", "#3c4d8a", "#472575"],
    ],
    "scale": """#fde724 #eae51a #d5e21a #c0df25 #aadc32 #95d840 #81d34d
        #6ece58 #5cc863 #4cc26c #3ebc73 #32b67a #27ad81 #21a685 #1f9f88
        #1f988b #21908d #23898e #26828e #297a8e #2c728e #2f6b8e #33638d
        #375b8d #3b528b #3e4989 #424086 #453781 #472d7b #482374 #48186a
        #470d60 #440154""".split(),
}
FONTS = {"serif": "DejaVu Serif", "math": "DejaVu Sans",
         "title": 28, "label": 23.3, "percent": 18.6}
LAYOUT = {"canvas": (975, 788), "plot": (167.8, 54.9, 630.9, 638.3),
          "bar": (838, 32), "stroke": 1.85, "arrow_size": 54,
          "arrow_head": 14, "tick": 8.3}
TITLE = "Latency impact of spatial tiling across compute tiles, API=(4,8,8)"
LATENCY = [[.582, .376, .298, .314], [.624, .416, .322, .282],
           [.728, .469, .353, .309], [.946, .606, .439, .350]]
TILINGS = ["(1, 128)", "(2, 64)", "(4, 32)", "(8, 16)"]


# Published annotation for the transition whose rounded cell values give 11%.
UPWARD_LABELS = {(1, 3): 12}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(parent, x, y, value, size=None, anchor="middle", **attrs):
    node = element(parent, "text", x=x, y=y, font_size=size or FONTS["label"],
                   text_anchor=anchor, **attrs)
    node.text = value
    return node


def rect(parent, x, y, w, h, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, **attrs)


def frame(parent, x, y, w, h):
    rect(parent, x, y, w, h, fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])


def tick(parent, x1, y1, x2, y2):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE["ink"],
            stroke_width=LAYOUT["stroke"])


def arrow(parent, x, y, upward, old, new, reported=None):
    change = reported if reported is not None else round(100 * (new / old - 1))
    group = element(parent, "g", transform=f"translate({x} {y})")
    r, head = LAYOUT["arrow_size"] / 2, LAYOUT["arrow_head"]
    points = [(-r, -r), (r, -r), (r+head, 0), (r, r), (-r, r)]
    element(group, "polygon", points=" ".join(f"{a},{b}" for a,b in points),
            transform=f"rotate({-90 if upward else 0})", fill_opacity=".4",
            fill=PALETTE["increase" if change > 0 else "ink"])
    label(group, 0, 5.5, f"{change}%", FONTS["percent"], fill=PALETTE["paper"])


def axis_caption(parent, x, y, prefix, dimension, rotate=0):
    group = element(parent, "g", transform=f"translate({x} {y}) rotate({rotate})")
    label(group, 0, 0, prefix, anchor="start")
    # Position each math run so subscripts remain live text across SVG renderers.
    start = 330 if dimension == "K" else 346
    runs = [(0,"("), (9,"P"), (23,dimension), (35,","), (47,"Q"),
            (65,dimension), (81,"="), (104,"128"), (149,"/"), (157,"P"),
            (171,dimension), (183,")")]
    for dx, text in runs:
        sub = text == dimension
        label(group, start+dx, 4 if sub else 0, text, 16.3 if sub else FONTS["label"],
              anchor="start", font_family=FONTS["math"],
              font_style="italic" if text in ("P", "Q", dimension) else "normal")


def build():
    width, height = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}",
                      attrib={"font-family": FONTS["serif"]})
    rect(root, 0, 0, width, height, fill=PALETTE["paper"])
    x, y, w, h = LAYOUT["plot"]
    nr, nc = len(LATENCY), len(LATENCY[0])
    dx, dy = w/nc, h/nr
    cells = element(root, "g", id="latency-cells")
    values = element(root, "g", id="latency-values")
    changes = element(root, "g", id="neighbor-changes")
    axes = element(root, "g", id="axes")
    for i, row in enumerate(LATENCY):
        cy = y+(i+.5)*dy
        for j, value in enumerate(row):
            cx = x+(j+.5)*dx
            rect(cells, x+j*dx, y+i*dy, dx+.8, dy+.8, fill=PALETTE["cells"][i][j])
            label(values, cx, cy+6.95, f"{value:.3f}",
                  fill=PALETTE["ink" if value >= .58 else "paper"])
            if j:
                arrow(changes, cx-dx/2-7, cy, False, row[j-1], value)
            if i:
                arrow(changes, cx, cy-dy/2+7.5, True, value, LATENCY[i-1][j],
                      UPWARD_LABELS.get((i, j)))
        tick(axes, x-LAYOUT["tick"], cy, x, cy)
        label(axes, x-16.45, cy+9.7, TILINGS[nr-1-i], anchor="end")
    frame(axes, x, y, w, h)
    for j, name in enumerate(TILINGS):
        cx = x+(j+.5)*dx
        tick(axes, cx, y+h, cx, y+h+LAYOUT["tick"])
        label(axes, cx+.25, y+h+34.8, name)
    label(axes, x+w/2-.25, 42, TITLE, FONTS["title"])
    axis_caption(axes, 222.5, 762.7, "Tiling along input features:", "K")
    axis_caption(axes, 41.8, 646.2, "Tiling along output features:", "N", -90)
    bar = element(root, "g", id="latency-colorbar")
    gradient = element(element(root, "defs"), "linearGradient", id="latency-scale",
                       x1="0%", y1="0%", x2="0%", y2="100%")
    colors = PALETTE["scale"]
    for k, color in enumerate(colors):
        element(gradient, "stop", offset=k/(len(colors)-1), stop_color=color)
    bx, bw = LAYOUT["bar"]
    rect(bar, bx, y, bw, h, fill="url(#latency-scale)")
    frame(bar, bx, y, bw, h)
    lo, hi = min(map(min,LATENCY)), max(map(max,LATENCY))
    for n in range(3, 10):
        value = n/10
        ty = y + h*(hi-value)/(hi-lo)
        tick(bar, bx+bw, ty, bx+bw+LAYOUT["tick"], ty)
        label(bar, bx+bw+16.5, ty+9.25, f"{value:.1f}", anchor="start")
    label(bar, 0, 0, "Latency (us)", transform=f"translate(949.5 {y+h/2+1.5}) rotate(-90)")
    ET.indent(root)
    return ET.ElementTree(root)


if __name__ == "__main__":
    build().write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
