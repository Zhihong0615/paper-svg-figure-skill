"""Draw Figure 2, linear projection with vector-quantized weights, in SVG."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff", "ink": "#000000", "weights": "#dae8fc",
    "weight_edge": "#6c8ebf", "decoded": "#b1ddf0", "decoded_edge": "#10739e",
    "book": "#fff2cc", "book_edge": "#d6b656", "indices": "#d5e8d4",
    "index_edge": "#82b366", "activation": "#f8cecc", "flow": "#b85450",
    "output": "#e1d5e7", "output_edge": "#9673a6", "divider": "#d79b00",
    "blue_light": "#2293fd", "blue_dark": "#015ad4",
    "red_light": "#fa5770", "red_dark": "#ae0c0d", "gray": "#666666", "arrow_fill": "#f2f2f2",
}
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif"}
LAYOUT = {
    "canvas": (980, 684), "cell": 20.22, "group_size": 4,
    "original": (223.1, 61.7, 424.8, 141.6),
    "reconstructed": (223.1, 440.6, 424.8, 141.6),
    "codebooks": (223.1, 258.4, 242.8, 142.0),
    "indices": (506.1, 287.0, 315.6, 93.1),
    "activation": (775.0, 617.6, 181.6, 45.4),
    "output": (223.1, 617.6, 424.8, 45.4),
}
INDEX_ROWS = (("0110", None, "1100"), ("0100", "1011", "0111"))
CELL = LAYOUT["cell"]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): str(PALETTE.get(v, v)) for k, v in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, coords, fill, edge="none", pen=2):
    x, y, w, h = coords
    return element(g, "rect", x=x, y=y, width=w, height=h, fill=fill,
                   stroke=edge, stroke_width=pen)


def path(g, d, color="ink", pen=2, fill="none", **attrs):
    return element(g, "path", d=d, fill=fill, stroke=color, stroke_width=pen, **attrs)


def label(g, x, y, content, size=28.3, font="sans", **attrs):
    t = element(g, "text", x=x, y=y, font_size=size, font_family=FONTS[font], **attrs)
    t.text = content
    return t


def math_label(g, x, y, content, size=31):
    return label(g, x, y, content, size, "serif", font_style="italic")


def grid(g, x, y, cols, height, edge, fill="none", digits=""):
    box(g, (x, y, cols*CELL, height), fill, edge)
    for i in range(1, cols):
        xx = x + i*CELL
        path(g, f"M {xx} {y} v {height}", edge)
    for i, digit in enumerate(digits):
        label(g, x+(i+0.5)*CELL, y+17.0, digit, 20.2, text_anchor="middle")


def vertical_value(g, x, y, value):
    label(g, 0, 0, value, 16.2, text_anchor="middle",
          transform=f"translate({x} {y}) rotate(-90)")


def matrix(svg, name, fill, edge, value):
    g = group(svg, name+"-matrix")
    x, y, w, h = LAYOUT[name]
    box(g, (x, y, w, h), fill, edge)
    for r, columns in enumerate(((1, 16), (1, 6, 16))):
        for c in columns:
            grid(g, x+c*CELL, y+(1+3*r)*CELL, LAYOUT["group_size"], 2*CELL, edge)
    vertical_value(g, x+1.91*CELL, y+2*CELL, value)
    dots = ((201.0,42.4),(50,68.8),(353.4,72.7),(252,103.0))
    if name == "reconstructed":
        dots = ((201.0,47.5),(50,77.6),(353.4,77.6),(258,104.0))
    for dx, dy in dots:
        label(g, x+dx, y+dy, "...", 24.3)


def brace(g, x, y, span, depth, rotation=0):
    # Local axis runs from left to right. The central cusp points upward.
    b = min(span*.12, 20)
    m = span/2
    half_depth = depth/2
    d = (f"M0 {depth} V{half_depth} Q0 0 {b} 0 H{m-b} "
         f"Q{m} 0 {m} {-half_depth} V{-depth} V{-half_depth} "
         f"Q{m} 0 {m+b} 0 H{span-b} Q{span} 0 {span} {half_depth} V{depth}")
    path(g, d, transform=f"translate({x} {y}) rotate({rotation})")


def arrow(g, points, color, dash=False, head=25, half=12.5):
    x,y = points[-1]
    px,py = points[-2]
    angle = math.degrees(math.atan2(y-py, x-px))
    length = math.hypot(x-px,y-py)
    shaft = points[:-1]+[(x-(x-px)/length*head*.68, y-(y-py)/length*head*.68)]
    path(g, "M"+" L".join(f"{a} {b}" for a,b in shaft), color, 4.05,
         **({"stroke_dasharray": "12.14 12.14"} if dash else {}))
    path(g, f"M0 0 L{-head} {-half} L{-head*.78} 0 L{-head} {half} Z",
         "none", 0, color, transform=f"translate({x} {y}) rotate({angle})")


def codebooks(svg):
    g = group(svg, "centroid-codebooks")
    box(g, LAYOUT["codebooks"], "book", "book_edge")
    for row, y in enumerate((258.4,339.5)):
        for x in ((243.3,405.1) if row==0 else (243.3,304.0,405.1)):
            grid(g,x,y,2,2*CELL,"book_edge")
            grid(g,x,y+2*CELL,2,CELL,"ink","white","01")
    for x in (243.3,263.5):
        vertical_value(g,x+17.2,278.2,"2, 3" if x==243.3 else "3, 5")
    for x,y in ((253,330.8),(415,330.8),(364,371)):
        label(g,x,y,"...",24.3)
    brace(g,240.3,247.6,42.5,10)
    math_label(g,258,236,"c",27)
    math_label(g,271,240.5,"w",18)
    brace(g,213.3,299.4,40.4,9.5,-90)
    math_label(g,175.5,287,"v",28)


def indices(svg):
    g = group(svg, "weight-centroid-indices")
    box(g,LAYOUT["indices"],"indices","index_edge")
    for y, row in zip((297.2,347.8), INDEX_ROWS):
        for x, value in zip((516.4,607.4,728.7),row):
            if value:
                grid(g,x,y,len(value),CELL,"index_edge",digits=value)
    for x,y in ((646.5,314.7),(545.8,341.3),(758,334.5),(696.7,364.9)):
        label(g,x,y,"...",24.3)


def badge(g,x,y,n):
    tone = "blue" if n<3 else "red"
    element(g,"circle",cx=x,cy=y,r=20.25,fill=f"url(#{tone})")
    label(g,x,y+11.2,str(n),32.4,text_anchor="middle",font_weight="bold",fill="white")


# Label positions are baseline coordinates in reference-image pixels.
LABELS = [
    ("Original",82.4,120.1,28.3),("Weight Matrix",45.0,154.4,28.3),
    ("Preprocessing",29.8,237.4,26.3),("Centroids in",45.5,328.2,28.3),
    ("Codebooks",49.4,362.6,28.3),("Weight",845.4,308.0,28.3),
    ("centroid",838.9,342.3,28.3),("indices",845.2,376.7,28.3),
    ("c_w-means Clustering",390.4,239.3,28.3),
    ("Find closest centroid and encode",534.0,275.6,28.3),
    ("Expand based on the encoding",521.6,417.4,30.3),
    ("Dequantized",36.0,504.3,30.3),("Weight Matrix",28.7,540.7,30.3),
    ("Inference",38.0,593.0,28.3),("Output",122.1,645.7,30.3),
    ("Compute",722.6,492.2,30.3),("Activation",732.6,560.8,30.3),
    ("Matrix",757.1,597.2,30.3),
]


def build():
    w,h=LAYOUT["canvas"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),
                   height=str(h),viewBox=f"0 0 {w} {h}")
    defs=element(svg,"defs")
    for tone in ("blue","red"):
        grad=element(defs,"linearGradient",id=tone)
        for offset,shade in ((0,"light"),(1,"dark")):
            element(grad,"stop",offset=offset,stop_color=tone+"_"+shade)
    box(svg,(0,0,w,h),"white")
    matrix(svg,"original","weights","weight_edge","1, 3")
    dims=group(svg,"weight-dimensions")
    brace(dims,225.3,54.3,419.7,9.9)
    math_label(dims,420.1,41.4,"M")
    brace(dims,724.5,61.7,145.5,10,90)
    math_label(dims,743.2,146.2,"D")
    brace(dims,658.3,81.7,40.2,9.7,90)
    math_label(dims,669.4,111.1,"v")
    brace(dims,546.7,193.2,80.9,-9.5)
    math_label(dims,594.1,220,"G")
    codebooks(svg)
    badge(group(svg,"encoding-step"),496.2,269.1,2)
    indices(svg)
    matrix(svg,"reconstructed","decoded","decoded_edge","2, 3")
    outputs=group(svg,"linear-projection")
    box(outputs,LAYOUT["activation"],"activation","flow")
    box(outputs,LAYOUT["output"],"output","output_edge")
    brace(outputs,773.1,609.7,185.4,9.5)
    math_label(outputs,854.4,597.0,"D")
    flow=group(svg,"encoding-and-decoding")
    path(flow,"M253.5 125.4 V257.5","weight_edge",4.05,stroke_dasharray="12.14 12.14")
    path(flow,"M299 231.9 H308.7 V218.2 H319.8 V231.9 H329 L314.2 252.8 Z",
         "gray",2,"arrow_fill")
    arrow(flow,[(263.5,309.4),(516.4,307.1)],"weight_edge",True)
    arrow(flow,[(516.4,312.4),(263.5,319.4)],"flow",True)
    path(flow,"M21.1 420.4 H950.7","divider",4.05,stroke_dasharray="12.14 12.14")
    arrow(flow,[(253.5,319.5),(253.5,460.8)],"flow",True)
    arrow(outputs,[(648,546.8),(708.4,546.8),(708.4,620.3)],"flow")
    arrow(outputs,[(775,640.3),(728.6,640.3)],"flow")
    arrow(outputs,[(688.3,640.3),(648,640.3)],"flow")
    element(outputs,"circle",cx=708.4,cy=640.3,r=20.2,fill="white",stroke="ink",stroke_width=2)
    path(outputs,"M694.1 626 L722.7 654.6 M722.7 626 L694.1 654.6")
    captions=group(svg,"stage-labels")
    for s,x,y,size in LABELS:
        label(captions,x,y,s,size,font_weight="bold" if s in ("Preprocessing","Inference") else "normal")
    for n,x,y in ((1,354.6,233.6),(3,491,394.3),(4,688.8,481.2)):
        badge(captions,x,y,n)
    return svg


if __name__ == "__main__":
    document=build()
    ET.indent(document)
    ET.ElementTree(document).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)
