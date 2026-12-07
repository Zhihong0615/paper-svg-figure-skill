"""Draw the NELSSA architecture in SVG. All dimensions are in reference pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "prefill": "#F1F1F1",
    "decode": "#D9D9D9", "host": "#FAE8DA", "pnm": "#F5C5A0",
    "link": "#7E7E7E", "grid": "#ABABAB", "row2": "#CFCFCF",
    "row5": "#CACACA", "row6": "#E6E6E6",
}
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif"}
LAYOUT = {"width": 961, "height": 1213, "stroke": 2.164,
          "bus_left": 164.66, "bus_right": 869.98, "stage_pitch": 45.435}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, x, y, right, bottom, fill, stroke=None, **attrs):
    return element(parent, "rect", x=x, y=y, width=round(right-x, 3),
                   height=round(bottom-y, 3), fill=PALETTE[fill],
                   stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"] if stroke is None else stroke,
                   **attrs)


def label(parent, value, x, y, size, bold=False, rotate=False, color="ink", font="sans"):
    t = element(parent, "text", x=x, y=y, font_size=size, font_family=FONTS[font],
                font_weight="bold" if bold else "normal", fill=PALETTE[color])
    if rotate:
        t.set("transform", f"rotate(-90 {x} {y})")
    else:
        # Match rasterized slide baselines and Arial's cap height at this scale.
        t.set("transform", f"translate(0 {round(y)}) scale(1 1.015) translate(0 {-y})")
    # Preserve the individually spaced type in the source slide.
    adjustments = {
        "Prefill Node": {8: 2.6, 9: -.88},
        "Decode Node": {7: 2.93, 8: -.88},
        "Device Interconnect (PCIe/CXL)": {21: -3.58, 25: -7.34},
        "Q-K Dot-Product": {1: .48, 2: -.74, 8: 2.13, 9: -.71},
        "(a) As-is LLM Infrastructure": {6: 1.03, 7: .73},
        "Dispatch (Query, IDs)": {15: -1.76},
    }
    if value in adjustments:
        offsets = adjustments[value]
        t.set("dx", " ".join(str(offsets.get(i, 0)) for i in range(max(offsets)+1)))
    t.text = value
    return t


def line(parent, x1, y1, x2, y2, color, width, **attrs):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
            stroke=PALETTE[color], stroke_width=width, **attrs)


def node(parent, name, role, layers, columns, rows, title_pos, chip_x, chip_y):
    """Stack of cards with a two-by-two accelerator array on the front card."""
    g = group(parent, name)
    fill = {"Prefill": "prefill", "Decode": "decode", "PNM": "host"}[role]
    for bounds in layers:
        box(g, *bounds, fill)
    label(g, role+" Node", *title_pos, 28.17, True)
    for i, (left, right) in enumerate(columns):
        for j, top in enumerate(rows):
            box(g, left, top, right, top+36.78, "pnm" if role=="PNM" else "prefill")
            label(g, "PNM" if role=="PNM" else "GPU", chip_x[i], chip_y+j*44.805, 30.26)


def overview(root):
    a = group(root, "baseline")
    label(a, "(a) As-is LLM Infrastructure", 18.6, 42.37, 30.26)
    # Draw the links across back cards and under front cards.
    node(a, "baseline-prefill", "Prefill",
         [(43.5,65,296.63,199.13),(39.16,69.33,292.30,205.63),(32.68,75.81,285.82,212.12)],
         [(45.66,151.67),(166.82,275)], [121.25,166.68], (79.59,110.06), [66.42,189.54],151.87)
    line(a, 286.9,146.13,343.68,146.13,"link",13.1)
    node(a, "baseline-decode", "Decode",
         [(363.71,54.17,616.85,188.32),(359.38,58.5,612.51,194.81),
          (352.88,65,606.02,199.13),(348.56,69.33,601.70,205.63),(344.23,75.81,597.37,212.12)],
         [(357.21,463.23),(478.38,584.39)], [121.25,164.52], (374.7,110.06), [379.12,500.08],150.94)
    b = group(root, "proposed")
    label(b, "(b) Proposed LLM Infrastructure with NELSSA",18.6,254.65,30.26)
    label(b, "Short Attention / FFN",363.86,285.65,23.74,True)
    label(b, "Long Attention",710.81,285.65,23.74,True)
    node(b, "proposed-prefill", "Prefill",
         [(47.83,292.18,300.97,428.47),(41.34,298.66,294.47,434.97),(34.84,305.15,287.98,439.3)],
         [(47.83,153.84),(168.99,275)], [350.59,393.86], (79.59,338.73), [69.56,191.38],380.23)
    line(b,289.06,375.47,343.36,375.47,"link",13.15)
    node(b, "proposed-decode", "Decode",
         [(355.05,294.34,608.19,430.64),(348.56,298.66,601.7,434.97),(344.23,305.15,597.37,439.3)],
         [(357.21,463.23),(478.38,584.39)], [348.43,393.86], (376.83,338.73), [379.4,500.78],379.3)
    node(b, "proposed-pnm", "PNM",
         [(666.61,298.66,939.22,432.81),(662.28,302.99,932.73,439.3)],
         [(681.75,787.76),(807.24,913.26)], [348.43,393.86], (721.83,338.73), [703.85,828.05],378.58)
    line(b,598.22,375.47,661.81,375.47,"link",13.95)


def tip(parent, x, y, direction):
    base = y-direction*17.31
    element(parent,"polygon",points=f"{x},{y} {x-8.655},{base} {x+8.655},{base}")


def arrow(parent, x, top, bottom, direction):
    up, down = direction in ("up","both"), direction in ("down","both")
    line(parent,x,top+(16 if up else 0),x,bottom-(16 if down else 0),"ink",4.33)
    if up:
        tip(parent,x,top,-1)
    if down:
        tip(parent,x,bottom,1)


def badge(parent, number, cx, cy, x, y, rotated=False):
    element(parent,"circle",cx=cx,cy=cy,r=17.31)
    label(parent,str(number),x,y,32.47,True,rotated,"paper")


def cache(parent):
    g = group(parent, "clustered-kv-cache")
    box(g,569.25,962.88,833.2,1112.17,"host")
    label(g,"DDR5 DRAM",633.05,989.37,23.74)
    left, top, pitch = 581.0, 996.05, 15.57
    for i,(count,color) in enumerate(zip([16,17,16,16,18,17,18],
                ["prefill","row2","decode","prefill","row5","row6","paper"])):
        y = top+i*pitch
        right = left+23.66+(count-1)*12.55
        element(g,"rect",x=left,y=y,width=right-left,height=pitch,fill=PALETTE[color],
                stroke=PALETTE["grid"],stroke_width=.675)
        for j in range(count-1):
            x = left+23.66+j*12.55
            line(g,x,y,x,y+pitch,"grid",.675)
        label(g,f"C{i+1}" if i<6 else "…",586.4 if i<6 else 588.56,
              1009.98+i*pitch if i<6 else 1099.47,13.04,True)
    label(g,"Clustered",639,1041.92,25.95,True,font="serif")
    label(g,"KV Cache",636.84,1070.05,25.95,True,font="serif")


STAGES = [("Input Buffer",359.53,915.48),("Q-K Dot-Product",335.74,960.89),
          ("Softmax",376.84,1006.30),("A-V MAC",372.51,1051.71),("Output Buffer",307.61,1097.12)]


def module(parent):
    g = group(parent, "pnm-module")
    for bounds in [(203.6,865.53,867.82,1140.29),(197.11,859.03,861.33,1133.81),
                   (188.46,852.54,852.68,1127.32),(177.64,848.21,846.19,1120.82)]:
        box(g,*bounds,"pnm")
    label(g,"[ PNM Module ]",427.72,875,25.95,True)
    engine = group(g,"attention-compute-engine")
    box(engine,190.62,882.83,556.26,1112.17,"host")
    for i,word in enumerate(["Attention","Compute","Engine"]):
        label(engine,word,198.27,907.33+i*23.8,19.43)
    for i,(name,x,baseline) in enumerate(STAGES):
        y = 891.48+i*LAYOUT["stage_pitch"]
        box(engine,298.79,y,538.96,y+30.29,"paper")
        label(engine,name,x,baseline,21.65)
    for y in (938.64,984.07,1029.51,1074.15):
        tip(engine,419.955,y,1)
    label(engine,"(Vec",446.07,1097.12,15.13)
    label(engine,"& LSE)",482.85,1097.12,15.13)
    for word,x in [("Compute",251.75),("Pipeline",279.87)]:
        label(engine,word,x,1067.6,23.74,True,True)
    badge(engine,3,243.625,1089.455,255.8,1099.03,True)
    box(g,569.25,882.83,833.2,917.44,"host")
    label(g,"Memory Ctrl.",635.21,907.07,23.74)
    cache(g)
    arrow(g,701.225,917.44,963.43,"both")


def architecture(root):
    g = group(root,"architecture-detail")
    for x,y,r,b in [(145.18,468.5,592.24,439.3),(911,479.3,934.1,437.25)]:
        line(g,x,y,r,b,"ink",2.3,stroke_dasharray="9 6")
    element(g,"rect",x=117.12,y=469.65,width=798.24,height=681.4,rx=20,
            fill="none",stroke=PALETTE["ink"],stroke_width=2.3,stroke_dasharray="8.66 6.49",stroke_dashoffset=5)
    left,right = LAYOUT["bus_left"],LAYOUT["bus_right"]
    for name,top,bottom,color,value,x,baseline,size,bold in [
        ("decode-gpu",478.24,515.02,"decode","Decode GPU Node",402.55,507.57,25.95,True),
        ("network-interface",556.13,588.58,"paper","Network Interface (RoCEv2 RDMA Endpoint)",285.72,580.18,23.74,False),
        ("device-interconnect",774.65,807.11,"paper","Device Interconnect (PCIe/CXL)",354.96,797.9,23.74,False)]:
        part = group(g,name)
        box(part,left,top,right,bottom,color)
        label(part,value,x,baseline,size,bold)
    host = group(g,"pnm-node-host")
    box(host,left,629.69,right,731.38,"host")
    label(host,"PNM Node Host (CPU)",380.91,661.37,25.95,True)
    box(host,175.47,670.8,504.34,724.89,"paper")
    box(host,525.97,670.8,857,724.89,"paper")
    label(host,"Request Dispatcher",218.55,695.48,25.95)
    label(host,"(Route to Target PNMs)",229.37,719.28,19.43)
    label(host,"Output Aggregator",580.67,707.59,25.95)
    flow = group(g,"request-and-result-flow")
    for top,bottom in [(513.94,554.91),(732.66,773.64)]:
        arrow(flow,507.58,top,bottom,"down")
        arrow(flow,531.39,top,bottom,"up")
    arrow(flow,516.24,589.66,631.59,"both")
    arrow(flow,524.895,803.86,845.91,"both")
    for number,cx,cy,x,y in [(1,150.595,535.585,141.78,546.92),(2,217.665,752.13,208.73,764.21),
                              (4,570.325,751.345,561.2,763.43),(5,570.325,535.585,562.42,546.92)]:
        badge(flow,number,cx,cy,x,y)
    for value,x,y in [("Decode Query & Cluster IDs",174.19,542.64),("Dispatch (Query, IDs)",240.43,759.73),
                      ("Final Output Vec",594.55,542.64),("& LSE",789.31,542.64),
                      ("Partial Output Vec",593.32,759.73),("& LSE",805.36,759.73)]:
        label(flow,value,x,y,23.74,True)
    module(g)
    label(g,"(c) NELSSA Architecture",130.26,1186.05,30.26)


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(root,"title").text = "Overall architecture of NELSSA"
    box(root,0,0,w,h,"paper",0)
    overview(root)
    architecture(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
