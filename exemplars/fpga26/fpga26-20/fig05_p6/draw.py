"""Draw the TeLLMe weight-buffer architecture with editable SVG primitives."""
from math import atan2, cos, degrees, sin
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "buffer": "#6aa2c1",
    "access": "#b0d9af", "load": "#f98b3d", "write": "#d69a00",
    "read": "#81b366", "ram": "#b0e3e6", "port": "#ffcf73",
    "axi": "#ffe6cc", "switch": "#e1d5e7", "switch_edge": "#9573a6",
    "index": "#f7cdcc", "index_edge": "#b8534f", "padding": "#f5f5f5",
    "gray": "#666666", "charcoal": "#333333", "fp16": "#fff2e5",
    "cell": "#d9e7fb", "cell_edge": "#6b8ebe", "cream": "#fef3c3", "rms_edge": "#805a00",
}
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif", "math": "DejaVu Serif"}
LAYOUT = {
    "canvas": (1035, 837), "buffer": (481.9, 332.35, 525, 281.25),
    "access": (496, 358.15, 304.5, 110.7), "load": (496, 482.2, 303.2, 108.6),
    "ram_banks": [(508.3, 700.9), (676.5, 702.1), (847.5, 702.15)],
    "axi_channels": [(0, 633, 633), (1, 701.6, 698.5), (3, 767.35, 764)],
    "index_rows": [187.85, 252.3, 318.1, 383.55], "ternary_group": [1, -1, 0, 1],
}
def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k,v in attrs.items()})

def group(parent, name):
    return element(parent, "g", id=name)

def color(name):
    return PALETTE.get(name, name)

def rect(g, x, y, w, h, fill, edge="ink", radius=0, sw=1.85):
    return element(g, "rect", x=x, y=y, width=w, height=h, rx=radius,
                   fill=color(fill), stroke=color(edge), stroke_width=sw)

def path(g, d, stroke="ink", width=1.85):
    return element(g, "path", d=d, fill="none", stroke=color(stroke), stroke_width=width)

def label(g, x, y, value, size=22.5, bold=True, family="sans", fill="ink",
          italic=False, anchor="middle", **attrs):
    t = element(g, "text", x=x, y=y, text_anchor=anchor, font_size=size,
                font_family=FONTS["serif" if italic and family == "math" else family], font_weight="bold" if bold else "normal",
                font_style="italic" if italic else "normal", fill=color(fill), **attrs)
    t.text = str(value)
    return t

def lines(g, x, y, strings, spacing=28, **kwargs):
    for i, s in enumerate(strings):
        label(g, x, y+i*spacing, s, **kwargs)

def arrow(g, points, hue="write", head=True):
    """Orthogonal or sloped bus line with an inset, four-vertex arrowhead."""
    (x0,y0),(x,y) = points[-2:]
    angle = atan2(y-y0,x-x0)
    shaft = points[:-1]+[(x-20*cos(angle),y-20*sin(angle))] if head else points
    path(g,"M"+" L".join(f"{a} {b}" for a,b in shaft),hue,5.55)
    if head:
        element(g,"polygon",points="0,0 -29.4,-14.7 -22,0 -29.4,14.7",
                transform=f"translate({x} {y}) rotate({degrees(angle)})",fill=color(hue))

def draw_packing(svg):
    g = group(svg,"packed-axi-word")
    rows = LAYOUT["index_rows"]
    rect(g,125.05,rows[0],163.5,576-rows[0],"paper")
    for y,bottom,base in zip(rows,rows[1:],(223,287,353)):
        rect(g,125.05,y,163.5,bottom-y,"index","index_edge")
        label(g,192,base,"w",24,family="math")
        label(g,217,base+4,"idx",20,False,"math",italic=True)
    for y in (385.8,423.25):
        rect(g,201.8,y,9.45,9.45,"ink","none")
    rect(g,125.05,440.75,163.5,67.3,"padding","gray")
    label(g,206.3,481.08,"Zero padding",fill="charcoal")
    rect(g,125.05,508.05,163.5,67.95,"fp16","rms_edge",sw=1.35)
    lines(g,206.4,535.65,["FP16","RMS Weight"],spacing=28.3)
    path(g,"M288.6 187.85 H318.5 M303.5 188 V576 M288.6 576 H318.5")
    lines(g,364,371,["256 x 3 bit","AXI data"])
    path(g,"M125 187.85 H118 Q110.1 187.85 110.1 205 V298 Q110.1 314.5 106 314.5 H97.8 H106 Q110.1 314.5 110.1 331 V423 Q110.1 440.75 118 440.75 H125")
    label(g,29,285,"B",21,False,"math",italic=True)
    label(g,46,289,"idx",15,False,"math")
    label(g,84,285,"× T",23,False,"math",italic=True)
    label(g,57.15,326.1,"bit index",20.6,False)
    label(g,59.9,354,"vector",20.6,False)
    g=group(svg,"ternary-index-detail")
    for i,v in enumerate(LAYOUT["ternary_group"]):
        x=310.7+i*42.3
        rect(g,x,88.35,42.3,42.05,"cell","cell_edge")
        label(g,x+21.15,116.05,v,bold=False)
    for i in range(6):
        rect(g,489.55+15*i,108.1,3.7,3.7,"ink","none")
    arrow(g,[(200.55,187.7),(200.55,107.4),(313.1,107.4)])
    path(g,"M312 131 V138 Q312 145 330 145 H425 Q443.5 145 443.5 151 V156.6 V151 Q443.5 145 462 145 H557 Q574.8 145 574.8 138 V131")
    label(g,413.3,176.2,"Group size",bold=False)
    label(g,485.6,178,"G",26,False,"serif",italic=True)
    label(g,432,204.2,"index width",bold=False)
    for x,y,s,size,ital in [(355,247,"B",29,1),(378,251,"idx",17,0),(410,247,"=",26,0),
                            (439,247,"⌈(",26,0),(467,247,"log",28,1),(487,251,"2",19,0),
                            (500,247,"3",27,0),(514,236,"G",18,1),(533,247,")⌉",26,0)]:
        label(g,x,y,s,size,False,"math",italic=ital)

def draw_channels(svg):
    g=group(svg,"parallel-axi-ingress")
    for i,(hp,yp,yd) in enumerate(LAYOUT["axi_channels"]):
        arrow(g,[(215,yp+23.5),(232.8,yp+23.5-i*.45)],head=False)
        arrow(g,[(308.7,yd+23.5+(i>0)),(354.2,yd+23.5+(i>0))])
        for x,y,title in [(102.5,yp,f"AXI HP{hp}"),(354.2,yd,"AXI DATA")]:
            rect(g,x,y,112.5,47,"axi","write")
            baseline = (662.65,730.85,795.7) if x < 200 else (662.65,728.85,793.65)
            label(g,x+55.8,baseline[i],title)
    rect(g,232.8,625.65,76,189.65,"switch","switch_edge",11.6)
    lines(g,268.8,700.9,["AXI","SMC"],spacing=54)

def draw_memory(svg):
    for i,(x,y) in enumerate(LAYOUT["ram_banks"]):
        g=group(svg,f"uram-{i}")
        rect(g,x,y,150,112.35,"ram")
        for off,port in [(0,"A"),(95.2,"B")]:
            w=56.25 if port=="A" else 54.8
            top = y + (.65 if port == "A" else 1.15)
            height = 56.3 if port == "A" else (54.4 if i == 0 else 54.55)
            rect(g,x+off,top,w,height,"port")
            port_y = 725 if i and port == "A" else 723.05
            lines(g,x+off+w/2-.85,port_y,["port",port])
        label(g,x+75,y+91.68,f"URAM {i}")

def draw_engine(svg):
    g=group(svg,"weight-management")
    rect(g,*LAYOUT["buffer"],"buffer",radius=22.5)
    rect(g,*LAYOUT["access"],"access",radius=16.7)
    rect(g,*LAYOUT["load"],"load",radius=16.7)
    label(g,647.73,425.1,"Weight Access",41.25)
    label(g,647.97,555.1,"Weight Load",46.875)
    for x,y,s in [(901.45,440,"Weight Buffer"),(905.53,476.1,"Management"),(905.41,510.85,"Unit (WBMU)")]:
        label(g,x,y,s,30,fill="paper")
    g=group(svg,"weight-consumers")
    rect(g,553.7,177.85,150.1,53.55,"axi")
    lines(g,627.1,197.9,["RMS Weight","Buf"])
    rect(g,716.65,161.15,290.25,86.8,"url(#engine-gradient)")
    label(g,860.65,217.1,"TLMM Engine",41.25)

def main():
    w,h=LAYOUT["canvas"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    gradient=element(element(svg,"defs"),"linearGradient",id="engine-gradient")
    for offset,tone in [("0%","cell"),("100%","cream")]:
        element(gradient,"stop",offset=offset,stop_color=color(tone))
    rect(svg,0,0,w,h,"paper","none")
    header = group(svg,"page-header")
    # Word centers follow the letterspaced running head in the printed page.
    names = "Ye Qiao, Zhiheng Chen, Yifan Zhang, Yian Wang, and Sitao Huang".split()
    centers = (226.4,281.55,370.6,464.27,536.14,619.9,693.75,768.76,836.65,895.38,974.18)
    for name, x in zip(names, centers):
        label(header,x,41.35,name,29,False,"serif",letter_spacing=.35)
    g=group(svg,"weight-transfer-paths")
    for y in (444.75,482.4,519.9):
        arrow(g,[(405.85,764),(405.85,y),(482.7,y)])
    for top, bottom, tip in [(508.5,509.1,699.1),(679.25,679.25,701.25),(848.65,848.65,699.1)]:
        arrow(g,[(top,613.5),(bottom,tip)])
    for x, tip in [(564.5,607.1),(629.35,607.9),(735,609.8),(801,608.7),(903.15,608.7),(972,609.8)]:
        arrow(g,[(x,701),(x,tip)],"read")
    arrow(g,[(627.4,332.35),(626.1,231.4)])
    arrow(g,[(857.7,309),(858.9,247.95)],"read")
    arrow(g,[(858.9,272),(857.9,332.35)],"read")
    draw_packing(svg)
    draw_channels(svg)
    draw_memory(svg)
    draw_engine(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__ == "__main__":
    main()
