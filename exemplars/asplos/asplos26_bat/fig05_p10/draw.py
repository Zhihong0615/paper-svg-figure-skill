"""Generate the editable Figure 5 replica with Python's standard library."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import floor, ceil

PALETTE = dict(RE="#EBDE9C", UP="#97D897", IP="#E07B7B", BAT="#76B6C4",
               ink="#000000", paper="#FFFFFF", grid="#DDDDDD")
FONTS = dict(family="Liberation Sans", title=35.82, tick=28.45, label=32.2, legend=32.04)
LAYOUT = dict(width=1907, height=448, left=117.5, panel_step=601.60,
              panel_width=564.6, top=111.05, baseline=357.67, px_per_qps=1.319,
              first_group=75.25, group_step=137.85, bar_width=24.81,
              hatch_step=21.40, ticks=(0, 50, 100, 150))
METHODS = ("RE", "UP", "IP", "BAT")
DATASETS = ("Games", "Beauty", "Books", "Industry")
# QPS read from bar heights on the shared linear scale.
MODELS = {
    "Qwen2-1.5B": [(52,89,68,103), (42,56,80,88), (62,83,103,128), (76,85,120,125)],
    "Qwen2-7B": [(13,24,20,30), (12,16,24,32), (17,24,30,34), (22,24,30,30)],
    "Llama3-1B": [(78,132,93,158), (60,80,120,128), (88,121,146,168), (105,120,165,167)],
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def rect(parent, x, y, w, h, **style):
    return node(parent, "rect", x=x, y=y, width=w, height=h, **style)


def line(parent, x1, y1, x2, y2, **style):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **style)


def label(parent, x, y, string, role, anchor="middle", **style):
    if role in ("title", "legend"):
        style["transform"] = f"translate({x} {y}) scale(1 1.025)"
        x, y = 0, 0
    node(parent, "text", x=x, y=y, text_anchor=anchor, font_size=FONTS[role],
         **style).text = str(string)


def hatch_indices(lo, hi, origin, pitch):
    """Lattice indices that can intersect the interval, including its edges."""
    return range(floor((lo-origin)/pitch), ceil((hi-origin)/pitch)+1)


def swatch(parent, x, y, w, h, method):
    step = LAYOUT["hatch_step"]
    right, bottom = x+w, y+h
    name = f"{parent.get('id')}-{method}"
    block = group(parent, name)
    rect(block, x, y, w, h, fill=PALETTE[method])
    clip = node(block, "clipPath", id=name+"-clip")
    rect(clip, x, y, w, h)
    ink = node(block, "g", clip_path=f"url(#{name}-clip)", fill="none",
               stroke=PALETTE["ink"], stroke_width=1.78)
    if method in ("RE", "IP"):
        radius = 4.2 if method == "RE" else 2.05
        for row in hatch_indices(y-radius, bottom+radius, 16.35, step):
            cy = 16.35 + row*step
            origin = 8.2 + ((row+1)%2)*step/2
            for col in hatch_indices(x-radius, right+radius, origin, step):
                cx = origin+col*step
                if x-radius-1 < cx < right+radius+1 and y-radius-1 < cy < bottom+radius+1:
                    node(ink, "circle", cx=cx, cy=cy, r=radius,
                         stroke_width=2.2 if method=="RE" else 1.78)
    elif method == "UP":
        for i in hatch_indices(x, right, 18.8, step):
            cx = 18.8+i*step
            line(ink, cx, y, cx, bottom)
        for i in hatch_indices(y, bottom, 5.7, step):
            cy = 5.7+i*step
            line(ink, x, cy, right, cy)
    else:
        for i in hatch_indices(x+y, right+bottom, 2.45, 2*step):
            intercept = 2.45+i*2*step
            line(ink, x-1, intercept-x+1, right+1, intercept-right-1)
    rect(block, x, y, w, h, fill="none", stroke=PALETTE["ink"], stroke_width=1.78)


def draw_panel(root, index, name, rows):
    l = LAYOUT
    x = l["left"]+index*l["panel_step"]
    y0, top, w = l["baseline"], l["top"], l["panel_width"]
    center = x+w/2
    panel = group(root, f"panel-{index+1}")
    label(panel, center, 93, name, "title")
    axes = group(panel, f"grid-{index+1}")
    for tick in l["ticks"]:
        y = y0-tick*l["px_per_qps"]
        if tick:
            line(axes,x,y,x+w,y,stroke=PALETTE["grid"],stroke_width=1.1,stroke_dasharray="5.45 2.12")
        line(axes,x-6.25,y,x,y,stroke=PALETTE["ink"],stroke_width=1.42)
        if index==0:
            label(axes,x-12.8,y+10.2,tick,"tick","end")
    for j, (dataset, values) in enumerate(zip(DATASETS, rows)):
        bars = group(panel, f"model-{index+1}-{dataset.lower()}")
        cx = x+l["first_group"]+l["group_step"]*j
        for k,(method,value) in enumerate(zip(METHODS,values)):
            h=value*l["px_per_qps"]
            swatch(bars,cx+(k-2)*l["bar_width"],y0-h,l["bar_width"],h,method)
        line(bars,cx,y0,cx,y0+6.2,stroke=PALETTE["ink"],stroke_width=1.42)
        label(bars,cx,391,dataset,"tick")
    rect(panel,x,top,w,y0-top,fill="none",stroke=PALETTE["ink"],stroke_width=2.14)
    label(panel,center,427.3,"Dataset","label")


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",dict(xmlns="http://www.w3.org/2000/svg", width=str(w),
                               height=str(h), viewBox=f"0 0 {w} {h}",
                               **{"font-family":FONTS["family"]}))
    node(root,"title").text="System QPS Comparison across Datasets for Different Models"
    rect(root,0,0,w,h,fill=PALETTE["paper"])
    legend=group(root,"legend")
    for x,method in zip((586.85,785.55,984.25,1168.65),METHODS):
        swatch(legend,x,21.2,64.2,22.4,method)
        label(legend,x+90,43.7,method,"legend","start")
    for i,(name,rows) in enumerate(MODELS.items()):
        draw_panel(root,i,name,rows)
    label(root,0,0,"QPS","label",transform="translate(44 234.4) rotate(-90)")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
