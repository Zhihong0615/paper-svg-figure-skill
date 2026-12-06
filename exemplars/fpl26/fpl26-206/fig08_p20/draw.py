"""Generate the editable vector artwork for SkipOPU Figure 8 (standard library)."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "baseline": "#ea5545", "partialskip": "#ef9b20", "reuse": "#87bc45",
    "optimized": "#27aeef", "paper": "#ffffff", "ink": "#000000",
    "grid": "#fcfcfc", "frame": "#626262", "legend_edge": "#161616",
    "break_edge": "#acacac",
}
FONTS = {"page": "Liberation Serif", "chart": "Liberation Serif"}
LAYOUT = {
    "canvas": (1822, 640), "plot": (191.95, 152.1, 1668.97, 589.1),
    "unit_y": 516.04, "tick_step": 72.85, "category_baseline": 615.75,
    "legend": (1194.1, 151.8, 462.1, 62.1),
}
SERIES = [
    ("baseline", ["Baseline"], 1205.6, 1258.4),
    ("partialskip", ["PartialSkip", "Attention"], 1293.9, 1362.1),
    ("reuse", ["KV reuse"], 1419.4, 1480.0),
    ("optimized", ["KV reuse + OPT"], 1515.6, 1597.5),
]
# Each row stores the two workload dimensions, five shared bar boundaries,
# and measured top ordinates. Labels preserve the paper's rounded speedups.
ROWS = [
    (128,1, [258.19,275.79,293.23,310.76,327.27], [420.61,298.71,271.35], ["1.13","1.30","1.33"]),
    (128,512, [374.39,391.88,408.26,425.87,443.40], [307.50,216.41,205.45], ["1.29","1.41","1.43"]),
    (128,1024, [489.40,506.90,524.46,542.01,559.50], [300.87,229.58,220.85], ["1.29","1.39","1.40"]),
    (256,1, [605.50,623.13,640.60,658.11,674.54], [421.69,314.12,263.67], ["1.13","1.28","1.35"]),
    (256,512, [721.72,739.24,755.63,773.15,790.77], [314.12,230.66,214.23], ["1.28","1.39","1.41"]),
    (256,1024, [836.78,854.27,871.74,889.39,906.86], [305.34,240.61,230.66], ["1.28","1.38","1.39"]),
    (512,1, [952.87,970.38,987.98,1005.49,1021.88], [410.77,302.07,248.29], ["1.14","1.29","1.37"]),
    (512,512, [1069.00,1086.60,1102.97,1120.49,1138.07], [325.12,249.41,230.66], ["1.26","1.37","1.39"]),
    (512,1024, [1184.12,1201.63,1219.07,1236.69,1254.24], [310.89,253.59,240.61], ["1.28","1.36","1.38"]),
    (1024,1, [1300.24,1317.73,1335.27,1352.85,1369.26], [399.70,304.28,227.44], ["1.16","1.29","1.40"]),
    (1024,512, [1416.33,1433.92,1450.36,1467.86,1485.36], [336.10,273.55,240.61], ["1.25","1.33","1.38"]),
    (1024,1024, [1531.38,1549.01,1566.46,1583.98,1601.60], [315.19,264.79,242.81], ["1.27","1.34","1.37"]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, width, height, color, **attrs):
    return element(parent, "rect", x=x, y=y, width=width, height=height, fill=color, **attrs)


def line(parent, x1, y1, x2, y2, color, width=1):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=width)


def label(parent, x, y, value, size, anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, font_size=size, text_anchor=anchor, **attrs).text = value


def axes(parent):
    x,y,r,b = LAYOUT["plot"]
    g = group(parent, "grid-and-ticks")
    for i in range(6):
        level = LAYOUT["unit_y"] - i * LAYOUT["tick_step"]
        line(g,x,level,r,level,PALETTE["grid"],2.4)
        line(g,x-6,level,x,level,PALETTE["frame"],1.5)
        label(g,x-12,level+5.2,f"{1+i/10:.1f}",15,"end")
    for pre,dec,edges,_,_ in ROWS:
        center = edges[2]
        line(g,center,y,center,b,PALETTE["grid"],2.4)
        line(g,center,b,center,b+6,PALETTE["frame"],1.5)
        label(g,center,LAYOUT["category_baseline"],f"[{pre}, {dec}]",21)
    label(g,0,0,"Normalized Speedup",30.6,transform="translate(147.4 371.4) rotate(-90)")


def bars(parent):
    g = group(parent,"speedup-by-workload")
    b = LAYOUT["plot"][3]
    for pre,dec,edges,tops,values in ROWS:
        row = group(g,f"prefill-{pre}-decode-{dec}")
        for j,top in enumerate([LAYOUT["unit_y"], *tops]):
            rect(row,edges[j],top,edges[j+1]-edges[j],b-top,PALETTE[SERIES[j][0]])
        for j,(top,value) in enumerate(zip([LAYOUT["unit_y"],*tops], ["1",*values])):
            cx = (edges[j]+edges[j+1])/2
            label(row,cx+(0 if j==0 else 3),top-(2.5 if j==0 else 4.5),value+"×",11.2)


def frame(parent):
    g = group(parent,"plot-frame-and-breaks")
    x,y,r,b = LAYOUT["plot"]
    rect(g,x,y,r-x,b-y,"none",stroke=PALETTE["frame"],stroke_width=2.1)
    for center in [x,r]:
        points=[(center-15,558),(center+15,540.7),(center+12,551),(center-17,568.7)]
        element(g,"polygon",points=" ".join(f"{a},{c}" for a,c in points),fill=PALETTE["paper"])
        for a,c in [(0,1),(2,3)]:
            line(g,*points[a],*points[c],PALETTE["ink"],0.9)
    rect(g,160.5,579.6,24.2,17.5,PALETTE["paper"],rx=2,stroke=PALETTE["break_edge"],stroke_width=.8)
    label(g,172.5,591.5,"0",12)


def legend(parent):
    g = group(parent,"legend")
    rect(g,*LAYOUT["legend"],PALETTE["paper"],stroke=PALETTE["frame"],stroke_width=1.2)
    for color,lines,x,cx in SERIES:
        rect(g,x,170.4,26.5,26.6,PALETTE[color],stroke=PALETTE["legend_edge"],stroke_width=1)
        for i,s in enumerate(lines):
            label(g,cx,187.1+(i-(len(lines)-1)/2)*15,s,12.8)


def main():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(root,"title").text = "Normalized MHA speedup under varying prefill and decode workloads"
    rect(root,0,0,w,h,PALETTE["paper"])
    header = group(root,"page-header")
    header.set("font-family",FONTS["page"])
    label(header,18.7,46,"20",34,"start")
    # Preserve the independently spaced words of the typeset running header.
    authors = element(header, "text", y=46, font_size=38.05)
    for x, word in zip((1270.5,1404,1457,1522.5,1634.8,1730,1767.5),
                       "Zicheng He and Anhao Zhao, et al.".split()):
        element(authors, "tspan", x=x).text = word + " "
    chart = group(root,"mha-speedup-chart")
    chart.set("font-family",FONTS["chart"])
    defs = element(root, "defs")
    soft = element(defs, "filter", id="print-softness", x="-2%", y="-4%", width="104%", height="108%")
    element(soft, "feGaussianBlur", stdDeviation=".46")
    chart.set("filter", "url(#print-softness)")
    axes(chart)
    bars(chart)
    frame(chart)
    legend(chart)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
