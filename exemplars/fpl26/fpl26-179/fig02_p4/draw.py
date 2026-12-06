"""Draw Fig. 2 from a categorical matrix of MNIST feature loading cycles."""
from itertools import groupby
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#323232", "outline": "#000000",
    "tick_tip": "#9a9a9a", "minor_tick": "#b3b3b3",
    "cells": ("#1f77b4", "#ff7f0e", "#4c4c4c", "#6b6b6b", "#898989", "#a8a8a8", "#c6c6c6"),
    "legend": ("#1f77b4", "#ff7f0e", "#4d4d4d", "#6b6b6b", "#8a8a8a", "#a8a8a8", "#c7c7c7"),
}
FONTS = {"family": "Liberation Sans", "size": 24}
LAYOUT = {
    "canvas": (951, 785),
    # Bin edges in display coordinates, including the source's rounding.
    "x_edges": (95,117,140,164,186,208,231,253,275,300,322,344,366,388,411,435,457,479,502,524,548,571,593,615,637,659,684,706,728),
    "y_edges": (67,89,111,136,158,180,202,225,247,271,293,316,338,360,382,407,429,451,474,496,520,542,565,587,609,631,656,678,700),
    "legend_edges": (20,124,227,331,436,538,643,747),
    "legend_x": (768,804),
    "x_ticks": (107,221,334,447,560,672),
    "y_ticks": (79,192,306,419,530,644),
    "legend_ticks": (72,177,281,383.5,488,592.5,695),
    "x_tick_labels": (108.5,222.5,332,444,558,671),
    "y_tick_labels": ((80,86.5),(80,199.5),(76.5,313),(76.5,426.5),(78.5,540),(78.5,654)),
    "legend_baselines": (82,184.5,288.5,393,495.5,600.5,704.5),
    "x_title": (412,765), "y_title": (37,388), "legend_title": (926,387),
}

# One digit per feature. Rows are in image order, with row zero at the top.
CYCLE_MAP = """
6444444444444444444444444444
4444444333333333334444444444
3333444444443433434444444444
4444444455332222222253354444
4444444422211124234243344444
4444444222311200121124333444
4444323212211000111303123344
4333334224010000000013223355
6666332611310000000132222366
6666632332100000000011222366
6666626121010000000011122366
6666321111000000000011121666
6666232210000000001011222666
6666322110000000102232223665
6666622110100011011016233666
6666622211000101110211223666
6666321210000000010036222366
6666632210000011101131263366
6663221110000101101361233666
6666323311000001033626222666
6666361121110011101606226666
6666336131311110326163235555
5555523551323321251312235555
5555533253112111111135555555
5555552235352313555525555555
5555552322222332232255555555
5555555555333323323355556655
5555555555555555555555555565
""".split()


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def box(parent, x, y, w, h, color, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=color, **attrs)


def label(parent, x, y, value, anchor="middle", vertical=False):
    node = element(parent, "text", x=x, y=y, text_anchor=anchor)
    if vertical:
        node.set("transform", f"rotate(-90 {x} {y})")
    node.text = str(value)


def frame(parent, left, top, right, bottom, side_width, top_height, right_width, bottom_height):
    # The dark top/left spines blend with the data underneath.
    for x,y,w,h in [(left,top,side_width,bottom-top), (left,top,right-left,top_height)]:
        box(parent,x,y,w,h,PALETTE["outline"],opacity=".8")
    box(parent,right,top,right_width,bottom-top+bottom_height,PALETTE["ink"])
    box(parent,left,bottom,right-left,bottom_height,PALETTE["ink"])


def heatmap(svg):
    xs, ys = LAYOUT["x_edges"], LAYOUT["y_edges"]
    assert len(CYCLE_MAP) == len(ys)-1
    grid = element(svg, "g", id="feature-cycles")
    for r, row in enumerate(CYCLE_MAP):
        assert len(row) == len(xs)-1
        layer = element(grid,"g",id=f"row-{r:02d}")
        col = 0
        for cycle, cells in groupby(row):
            end = col + sum(1 for _ in cells)
            box(layer,xs[col],ys[r],xs[end]-xs[col],ys[r+1]-ys[r],PALETTE["cells"][int(cycle)])
            col = end
    axes = element(svg,"g",id="spatial-axes")
    frame(axes,xs[0],ys[0],xs[-1],ys[-1],2,2,3,3)
    for i,(x,y) in enumerate(zip(LAYOUT["x_ticks"], LAYOUT["y_ticks"])):
        box(axes,x-1,703,2,6,PALETTE["ink"])
        box(axes,x-1,709,2,2,PALETTE["tick_tip"])
        box(axes,88,y-1,3,2,PALETTE["tick_tip"])
        box(axes,91,y-1,4,2,PALETTE["ink"])
        label(axes,LAYOUT["x_tick_labels"][i],733.5,i*5)
        label(axes,*LAYOUT["y_tick_labels"][i],i*5,"end")
    label(axes,*LAYOUT["x_title"],"Column")
    label(axes,*LAYOUT["y_title"],"Row",vertical=True)


def colorbar(svg):
    group = element(svg,"g",id="cycle-colorbar")
    left,right = LAYOUT["legend_x"]
    edges = LAYOUT["legend_edges"]
    for i,(y,end) in enumerate(zip(edges,edges[1:])):
        cycle = len(edges)-2-i
        band = element(group,"g",id=f"cycle-{cycle}")
        box(band,left,y,right-left,end-y,PALETTE["legend"][cycle])
        tick = LAYOUT["legend_ticks"][i]
        box(band,right+2,tick-1,7,2,PALETTE["ink"])
        box(band,right+9,tick-1,2,2,PALETTE["tick_tip"])
        label(band,right+15,LAYOUT["legend_baselines"][i],f"Cycle {cycle}","start")
    for y in edges:
        box(group,right+2,y,5,2,PALETTE["minor_tick"])
    frame(group,left,edges[0],right,edges[-1],3,2,2,2)
    label(group,*LAYOUT["legend_title"],"Cycle",vertical=True)


def main():
    width,height = LAYOUT["canvas"]
    svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(width),height=str(height),
                     viewBox=f"0 0 {width} {height}",attrib={"font-family":FONTS["family"],
                     "font-size":str(FONTS["size"]), "fill":PALETTE["ink"]})
    element(svg,"title").text = "MNIST feature loading order by cycle"
    box(svg,0,0,width,height,PALETTE["paper"])
    heatmap(svg)
    colorbar(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
