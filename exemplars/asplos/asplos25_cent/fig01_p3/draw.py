"""Editable vector reconstruction of ASPLOS 2025 CENT, Figure 1."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "grid": "#D8D9D8",
    "memory": "#46B0E0", "throughput": "#E97031", "marker": "#C04F15",
}
FONTS = {"family": "Nimbus Roman", "label": 30.4, "title": 32.6}
LAYOUT = {
    "canvas": (1009, 465), "left": 146.2, "right": 870.75,
    "top": 77.45, "bottom": 290.55, "group_bottom": 371.85,
    "dividers": (328.35, 508.42, 690.7), "threshold_y": 205.85,
    "major_y": (290.55, 247.12, 203.8, 162.06, 118.76, 77.45),
}
# Each observation stores batch size, bar edges, top, and diamond centre.
# Ordinates reconstructed from the printed figure preserve its rounding.
SERIES = [
    ("4K", 160.5, [(32,159.09,176.44,234.2,168.4,181.15),
                    (64,204.65,222.0,212.5,214.1,126.9),
                    (128,250.2,267.56,171.0,259.5,92.0),
                    (256,295.73,313.27,84.25,302.7,85.27)]),
    ("8K", 342, [(16,341.35,358.71,234.2,349,235),
                    (32,386.73,404.27,212.5,394.3,209.6),
                    (64,432.47,447.67,171.0,439.5,202.5),
                    (128,475.73,493.27,84.05,485.3,200.3)]),
    ("16K", 515.5, [(8,521.44,538.8,234.2,529,259),
                      (16,567.00,584.35,212.5,576.4,250.55),
                      (32,612.56,629.91,171.0,619.6,248.52),
                      (64,658.12,675.47,86.25,665.3,248.59)]),
    ("32K", 697, [(4,703.68,721.28,234.2,711.5,274.5),
                      (8,747.09,764.44,212.5,756.4,270.48),
                      (16,792.65,810.0,171.0,801.9,270.15),
                      (32,838.2,855.56,86.25,847.6,268.24)]),
]


# Local glyph origins preserve the typesetting of the printed labels. New
# strings use normal font advances automatically. Each remains one text object.
GLYPH_ORIGINS = {
    "Memory Requirement (GB)": "0 28 43.5 67 82.5 93 110.5 117 138.5 151.5 169 184 193 204 219 243 258 273 282 290.5 299 323 344.5",
    "Throughput (Tokens/s)": "0 19.5 34.5 45.5 63 78 93.5 110.5 126 141 151.5 158.5 169.5 188.5 204 219 234.5 249.5 262.5 271 284",
    "Throughput (Tokens/s) (axis)": "0 19.5 35 45.5 63.5 78.5 94 111.5 126.5 142 153 159.5 170.5 190 205.5 221 236 251.5 264.5 273 286.5",
    "Memory Requirement (GB) (axis)": "0 28.5 44 68 83.5 94 111.5 118 140 153.5 171 186 195 205.5 221 245 260.5 275.5 284 293 302 326 348",
    "4K Contexts": "0 15 37.5 45.5 65 80.5 95.5 104 117 132.5 141",
    "8K Contexts": "0 15 37.5 45.5 65 80.5 95.5 104.5 117.5 133 141.5",
    "16K Contexts": "0 15.5 30.5 53 61 80.5 96 111 120 133 148.5 157",
    "32K Contexts": "0 15 30 52.5 60.5 80 95.5 110.5 119 132 147.5 156",
    "Batch Size": "0 22 35 44 59 75 83 100.5 109.5 124.5",
    "4x A100": "0 15 30.5 39 60.5 75.5 91",
    "80GB": "0 15.5 31 52.5",
    "320GB": "0 15.5 30.5 45.5 67.5",
    "Memory": "0 28 41 65 80 89",
}


# The printed line and symbol layers have slightly different ordinates.
TRACE_Y = {
    "4K": (181.3, 126.8, 92.0, 85.35),
    "8K": (235.2, 209.5, 202.5, 200.4),
    "16K": (261.75, 250.6, 248.2, 250.5),
    "32K": (274.35, 270.0, 272.1, 267.9),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, color="ink", width=2.15, **style):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=PALETTE[color], stroke_width=width, **style)


def text(parent, label, x, y, size=None, angle=0):
    node = element(parent, "text", transform=f"translate({x} {y}) rotate({angle})",
                   font_size=size or FONTS["label"])
    label = str(label)
    key = label + " (axis)" if angle and not label.isdigit() else label
    if key in GLYPH_ORIGINS:
        node.set("x", GLYPH_ORIGINS[key])
    elif label.isdigit() and len(label) <= 4:
        origins = [0, 15, 32.5, 48] if angle == 0 else [0, 15, 30.5, 46]
        if angle and len(label) == 3:
            origins[1] = 15.5
        node.set("x", " ".join(map(str, origins[:len(label)])))
    node.text = label


def bar(parent, left, right, top, base):
    element(parent, "rect", x=left, y=top, width=right-left, height=base-top,
            fill=PALETTE["memory"], stroke=PALETTE["ink"], stroke_width=1.45,
            stroke_linejoin="round")


def diamond(parent, x, y, radius=6.52):
    points = [(x-radius,y), (x,y-radius), (x+radius,y), (x,y+radius)]
    element(parent, "polygon", points=" ".join(f"{u},{v}" for u,v in points),
            fill=PALETTE["marker"])


def axes(svg):
    g = group(svg, "axes-and-batch-groups")
    l, r, b, t = (LAYOUT[k] for k in ("left", "right", "bottom", "top"))
    line(g,l,t,l,b)
    line(g,r,t,r,b)
    line(g,l,t,r,t,width=2.3)
    for x in LAYOUT["dividers"]:
        line(g,x,t,x,LAYOUT["group_bottom"])
    for i,y in enumerate(LAYOUT["major_y"]):
        line(g,l-8.75,y,l+8.75,y)
        if i in (0,2,4):
            line(g,r-8.75,y,r+8.75,y)
    line(g,l,b,r,b)
    minor = [86.1,94.9,103.55,110.05,127.45,136.15,144.8,153.5,
             170.7,179.45,188.1,196.8,212.0,220.7,229.4,238.1,
             255.8,264.45,273.1,281.8]
    for y in minor:
        line(g,l,y,l+6.5,y)
    for y in (86.1,103.55,136.15,153.5,170.7,188.1,220.7,238.1,255.8,273.1):
        line(g,r-8.7,y,r,y)
    for i,(x,y) in enumerate([(103.5,302),(71.5,259),(71.5,216),(71.5,173),
                              (71.5,130),(55.5,87)]):
        text(g,200*i,x,y,32.65)
    for value,y in [(0,302),(320,216),(640,130)]:
        text(g,value,899,y,32.65)
    text(g,"Throughput (Tokens/s)",42.5,380.5,32.65,-90)
    text(g,"Memory Requirement (GB)",981,413,32.65,-90)
    text(g,"Batch Size",445.5,444,32.65)


def draw():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    svg.set("font-family", FONTS["family"])
    element(svg,"title").text = "Llama2-70B inference on four A100 80GB GPUs"
    element(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    grid = group(svg,"grid")
    for y in LAYOUT["major_y"][1:-1]:
        line(grid,LAYOUT["left"],y,LAYOUT["right"],y,"grid")
    memory = group(svg,"memory-requirement")
    throughput = group(svg,"throughput")
    labels = group(svg,"batch-and-context-labels")
    for index,(context,label_x,rows) in enumerate(SERIES):
        bars = group(memory,"bars-"+context)
        trace = group(throughput,"trace-"+context)
        element(trace,"polyline",points=" ".join(f"{row[4]},{y}" for row,y in zip(rows, TRACE_Y[context])),
                fill="none",stroke=PALETTE["throughput"],stroke_width=4.4,
                stroke_linejoin="round")
        for j,(batch,left,right,top,x,y) in enumerate(rows):
            bar(bars,left,right,top,LAYOUT["bottom"])
            diamond(trace,x,y)
            baseline = round((180.37 + 45.34*(4*index+j))*2)/2
            text(labels,batch,baseline,round((310.2+len(str(batch))*15.25)*2)/2,30.4,-90)
        text(labels,context+" Contexts",label_x,405,30.4)
    capacity = group(svg,"memory-capacity")
    line(capacity,137.85,LAYOUT["threshold_y"],871,LAYOUT["threshold_y"],
         width=3.0,stroke_dasharray="11.6 8.7")
    # Throughput observations sit above the shared capacity reference.
    svg.remove(throughput)
    svg.append(throughput)
    for x,first,second,first_x,second_x,dy in [
            (401.0,"4x A100","80GB",348.5,364.5,0),
            (585.4,"320GB","Memory",539,531,-1)]:
        line(capacity,x,202.6,x,174,width=4.35)
        element(capacity,"polygon",points=f"{x-8.7},176.4 {x},159 {x+8.7},176.4")
        text(capacity,first,first_x,115+dy)
        text(capacity,second,second_x,150+dy)
    axes(svg)
    key = group(svg,"legend")
    bar(key,133.2,187.25,27.45,42.65)
    text(key,"Memory Requirement (GB)",194.5,44,32.65)
    line(key,577,35,630.6,35,"throughput",4.35,stroke_linecap="round")
    diamond(key,603,33)
    text(key,"Throughput (Tokens/s)",639.5,43,32.65)
    ET.indent(svg)
    return ET.ElementTree(svg)


if __name__ == "__main__":
    draw().write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)
