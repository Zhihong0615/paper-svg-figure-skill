"""Recreate the two-panel SkipOPU evaluation figure with editable SVG geometry."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "frame": "#bcbcbc",
    "axis": "#838383", "legend": "#e5e5e5",
    "skip": "#3071ae", "gpu": "#457c3f",
    "prefill": "#dae8fc", "prefill_edge": "#6c8ebf",
    "decode": "#fff2cc", "decode_edge": "#d6b656", "total": "#ff0000",
}
FONTS = {"figure": "Nimbus Roman", "header": "Liberation Serif"}
LAYOUT = {
    "canvas": (1822, 610), "plot": (211, 128.5, 895.8, 513.1),
    "x_origin": 242.1, "x_per_percent": 12.453, "unity_y": 495.45,
    "y_per_unit": 374.9, "bar_start": 983.1, "bar_pitch": 113.45,
    "bar_width": 45.5, "baseline": 528.16,
}
RATIOS = [0, 10, 25, 40, 50]
# Speedups estimated from point positions; annotations use the published precision.
# Offset pairs position the annotations relative to their markers.
SERIES = [
    ("SkipOPU", "skip", [1, 1.12, 1.3524, 1.6512, 1.9327],
     [None, (-8, -8), (-8, -11.8), (-9, -13.7), (-8, 39.8)]),
    ("GPU", "gpu", [1, 1.05, 1.07, 1.14, 1.16],
     [None, (2, 22.8), (-4, -17.4), (0, -16.3), (3, -13.6)]),
]
# Stack top, phase boundary, overall label/baseline, decode label/baseline,
# and prefill label/baseline, all measured in the reference coordinate system.
STAGES = [
    (173.8, 430.7, "1.56", 158.5, "1.0", 356.1, "1.0", 506.2),
    (219.6, 479,   "1.36", 208.4, "1.0", 356.1, "1.94", 508.6),
    (281,   486.8, "1.09", 269.6, "1.26", 340.4, "2.31", 512.8),
    (287.8, 488.8, "1.06", 274.4, "1.29", 333.2, "2.43", 512.8),
    (290.4, 490.2, "1.05", 281,   "1.30", 333.2, "2.51", 512.8),
    (293.7, 490.2, "1.03", 281,   "1.32", 328.8, "2.51", 512.8),
    (300.7, 490.2, "1.0",  287.8, "1.36", 324.2, "2.51", 512.8),
]
# Lower and upper dashed guides; label rows have individual optical offsets.
TRANSITIONS = [
    (510.2, None, [(1035,483.8,"+ DSP"), (1040,500,"packing")]),
    (505.4,337.4, [(1151.5,420.3,"+ Dynamic"), (1154.5,438.4,"skipping")]),
    (503,330.5, [(1265,406.6,"+ KV Cache"), (1265.5,424.8,"reuse")]),
    (496.4,328.2, [(1376,393.2,"+ dataflow"), (1379,411.3,"optimization")]),
    (None,325.8, [(1485,349.6,"+ Token-wise"), (1492.5,363.6,"mapping")]),
    (None,319, [(1602.5,340.4,"+ KV"), (1606,358.7,"Buffer")]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v)
                                       for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, fill="none", **style):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=fill, **style)


def line(parent, x1, y1, x2, y2, color, width, **style):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=color, stroke_width=width, **style)


def label(parent, x, y, content, size, anchor="middle", **style):
    element(parent, "text", x=x, y=y, text_anchor=anchor,
            font_size=size, **style).text = str(content)


def marker(parent, x, y, key):
    sign = 1 if key == "skip" else -1
    element(parent, "polygon", points=f"{x},{y-2.4*sign} {x-2.5},{y+2*sign} {x+2.5},{y+2*sign}",
            fill=PALETTE["paper"], stroke=PALETTE[key], stroke_width=1.4)


def sensitivity(root):
    panel = group(root, "skipping-sensitivity")
    axes = group(panel, "speedup-axes")
    l,t,r,b = LAYOUT["plot"]
    rect(axes,174.99,124.5,727.6,409,stroke=PALETTE["frame"],stroke_width=.65)
    rect(axes,l,t,r-l,b-t,stroke=PALETTE["axis"],stroke_width=1.03)
    xs = [LAYOUT["x_origin"] + n * LAYOUT["x_per_percent"] for n in RATIOS]

    def ordinate(value):
        return LAYOUT["unity_y"] - (value-1) * LAYOUT["y_per_unit"]

    for x, ratio in zip(xs, RATIOS):
        line(axes,x,b,x,b+2.6,PALETTE["axis"],.7)
        label(axes,x,530.6,f"{ratio}%",18.5)
    for tick in range(10,20,2):
        y = ordinate(tick/10)
        line(axes,l-2.8,y,l,y,PALETTE["axis"],.7)
        label(axes,l-4.5,y+6.7,f"{tick/10:.1f}",18.5,"end")
    label(axes,550.7,583.4,"Skipping Ratio",27.4)
    label(axes,0,0,"Normalized Speedup",27.3,transform="translate(151 345.5) rotate(-90)")
    legend = group(panel,"sensitivity-legend")
    rect(legend,220,137.6,132.1,56,PALETTE["paper"],stroke=PALETTE["legend"],rx=3)
    for idx,(name,key,values,offsets) in enumerate(SERIES):
        s = group(panel,"series-"+key)
        coords = list(zip(xs, map(ordinate, values)))
        element(s,"polyline",points=" ".join(f"{x},{y}" for x,y in coords),
                fill="none",stroke=PALETTE[key],stroke_width=1.0)
        for (x,y),v,offset in zip(coords,values,offsets):
            marker(s,x,y,key)
            if offset:
                label(s,x+offset[0],y+offset[1],f"{v:.2f}×",16.7)
        y = 150.8+25.2*idx
        line(legend,226,y,262.8,y,PALETTE[key],1.03)
        marker(legend,244.5,y,key)
        label(legend,277,y+6.4,name,17.7,"start")
    label(panel,868.3,581.4,"(a)",27.8)


def breakdown(root):
    panel = group(root,"latency-breakdown")
    base = LAYOUT["baseline"]
    width = LAYOUT["bar_width"]
    centers = [LAYOUT["bar_start"]+i*LAYOUT["bar_pitch"] for i in range(len(STAGES))]
    line(panel,914.9,base,1709.4,base,PALETTE["ink"],2.35)
    for i,(x,stage) in enumerate(zip(centers,STAGES)):
        top,split,total,total_y,decode,decode_y,prefill,prefill_y = stage
        bar = group(panel,f"optimization-stage-{i+1}")
        for phase,y,bottom in [("decode",top,split),("prefill",split,base)]:
            rect(bar,x-width/2,y,width,bottom-y,PALETTE[phase],
                 stroke=PALETTE[phase+"_edge"],stroke_width=2.15)
        for val,y,color in [(total,total_y,"total"),(decode,decode_y,"ink"),(prefill,prefill_y,"ink")]:
            label(bar,x-1.8,y,val+"×",16.9,fill=PALETTE[color])
    for i,(low,high,rows) in enumerate(TRANSITIONS):
        notes = group(panel,f"stage-transition-{i+1}")
        for y in [low,high]:
            if y:
                end = centers[i+1]-width/2-1
                line(notes,centers[i]+width/2,y,end-4,y,PALETTE["ink"],1.15,
                     stroke_dasharray="3.4 3.4")
                element(notes,"path",d=f"M {end} {y} l -7 -3 1.8 3 -1.8 3 Z")
        for x,y,word in rows:
            label(notes,x,y,word,13.9,font_style="italic")
    legend = group(panel,"phase-legend")
    for i,phase in enumerate(["prefill","decode"]):
        y = 155.6+41.3*i
        rect(legend,1577.6,y,22.9,22.9,PALETTE[phase],
             stroke=PALETTE[phase+"_edge"],stroke_width=1.1)
        label(legend,1610.4,y+14.8+i*1.7,phase.capitalize(),18,"start")
    label(panel,1322.2,574.5,"Normalized Latency",41.2)
    label(panel,1681.1,581.4,"(b)",27.8)


def main():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                      viewBox=f"0 0 {w} {h}",attrib={"font-family":FONTS["figure"]})
    rect(root,0,0,w,h,PALETTE["paper"])
    header = group(root,"page-header")
    label(header,18.0,46,"SkipOPU",36.7,"start",font_family=FONTS["header"])
    label(header,1803.7,46,"23",34,"end",font_family=FONTS["header"])
    sensitivity(root)
    breakdown(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
