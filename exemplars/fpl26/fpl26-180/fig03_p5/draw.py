"""Draw the two architectural views in Fig. 3 using editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "edge": "#042433",
    "panel": "#d1d1d1", "gold": "#ffcc01", "control": "#c04e15",
    "register": "#990000", "scratch": "#fbe3d6", "transfer": "#f2aa84",
    "regular": "#c1e5f5", "klss": "#e59edd", "bus": "#585858",
}
FONTS = {"heading": "Inter", "body": "DejaVu Sans", "math": "DejaVu Serif",
         "module": "Liberation Sans", "core": "Lato"}
LAYOUT = {
    "canvas": (1080, 409), "overview": (21.59, 21.83, 495.35, 304.97),
    "detail": (534.53, 27.73, 524.35, 332.8), "unit": (690, 55.9, 293.8, 220.2),
    "cores": ((705.53, "Regular", "regular"), (794.2, "KLSS", "klss"),
              (884.8, "Regular", "regular")),
    "axi_lanes": (82.7, 100.3, 116.7, 253.3, 270.8, 287.3, 425.6, 443, 459.5),
    "lane_count": 256, "unit_count": 256,
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def box(g, x, y, w, h, fill, stroke="edge", sw=1.76, radius=0, **attrs):
    return node(g, "rect", x=x, y=y, width=w, height=h, rx=radius,
                fill=PALETTE[fill], stroke=PALETTE.get(stroke, "none"), stroke_width=sw, **attrs)


def label(g, value, x, baseline, width, size=19, bold=True, color="ink", font=None):
    """Center an editable label in its measured typographic span."""
    n = node(g, "text", x=x, y=baseline, text_anchor="middle", font_size=size,
             font_family=FONTS[font or ("heading" if bold else "body")],
             font_weight=700 if bold else 400, fill=PALETTE[color],
             textLength=width, lengthAdjust="spacingAndGlyphs")
    n.text = value


def polygon(g, points, color, outline=None):
    node(g, "polygon", points=" ".join(f"{x},{y}" for x, y in points),
         fill=PALETTE[color], stroke=PALETTE.get(outline, "none"), stroke_width=1.8)


def wire(g, points, color="ink", sw=1.8, dash=None, head=0):
    """Draw an orthogonal wire, optionally terminated by a solid arrowhead."""
    x, y = points[-1]
    if head:
        px, py = points[-2]
        dx, dy = x-px, y-py
        norm = (dx*dx+dy*dy)**0.5
        dx, dy = dx/norm, dy/norm
        bx, by = x-head*dx, y-head*dy
        polygon(g, [(x,y), (bx-head*dy/2,by+head*dx/2),
                    (bx+head*dy/2,by-head*dx/2)], color)
        points = [*points[:-1], (bx,by)]
    node(g, "polyline", points=" ".join(f"{a},{b}" for a,b in points),
         fill="none", stroke=PALETTE[color], stroke_width=sw,
         **({"stroke_dasharray":dash} if dash else {}))


def lane_bus(g, x, top, bottom):
    pts = [(0,top),(8.6,top+8.8),(3.9,top+8.8),(3.9,bottom-8.8),
           (8.6,bottom-8.8),(0,bottom),(-8.6,bottom-8.8),
           (-3.9,bottom-8.8),(-3.9,top+8.8),(-8.6,top+8.8)]
    polygon(g, [(x+a,b) for a,b in pts], "bus", "edge")


def overview(root):
    g = group(root, "accelerator-overview")
    box(g, *LAYOUT["overview"], "paper", radius=15)
    scheduler = group(g, "datapath-scheduler")
    box(scheduler,45.32,34.8,450.51,29.8,"gold","ink")
    label(scheduler,"Datapath Scheduler",270.75,57,190,18.75)
    for x in [155.4,386.8]:
        wire(scheduler,[(x,65.5),(x,84.5)],dash="1.8 1.8",head=7.5)
    wire(scheduler,[(45,49.7),(30.5,49.7),(30.5,252),(43.8,252)],dash="1.8 1.8")
    wire(scheduler,[(30.5,199.1),(44.5,199.1)],head=7.5)
    modules = [
        ("compute-array",45.32,216.56,"Compute Array",125.8,143.75,
         [(62.91,121.9,86.2,"Registers",64.5),(165.18,121.57,86.23,"Control",51.75)]),
        ("permute-unit",278.06,216.47,"Permute Unit",349.25,126.25,
         [(293.89,120.94,86.2,"AGU",32.75),(395.76,121.36,86.15,"Control",53)])]
    for name,x,w,title,cx,tw,children in modules:
        m = group(g,name)
        box(m,x,84.53,w,74.74,"panel")
        label(m,title,cx,108,tw,18.75,font="module" if name=="compute-array" else "heading")
        for bx,by,bw,caption,cw in children:
            box(m,bx,by,bw,27.2,"control" if caption=="Control" else "register",radius=4.5)
            label(m,caption,bx+bw/2,by+18.8,cw,14.2 if name=="compute-array" else 14.9,
                  False,"paper",font="body" if name=="compute-array" else "heading")
    mem = group(g,"memory-hierarchy")
    for x in [155.4,387.8]:
        lane_bus(mem,x,159.6,183.9)
        label(mem,f"{LAYOUT['lane_count']} lanes",x+46.8,177,68.75,14.2,False)
    box(mem,44.09,184.3,450.44,29.83,"scratch")
    label(mem,"Multi-bank Scratchpad",268.95,206,218.75,18.75)
    lane_bus(mem,270.4,213.8,237.5)
    box(mem,44.09,237.37,450.44,29.8,"transfer")
    label(mem,"Gather-Scatter Unit",269.2,260,186,18.5)
    for x in LAYOUT["axi_lanes"]:
        wire(mem,[(x,287),(x,267.1)],head=7.1)
    label(mem,"AXI",58.8,284,23,14.6,False)
    for cx in (184.8,357):
        for dx in (-6.5,0,6.5):
            node(mem,"circle",cx=cx+dx,cy=278.7,r=1.25)
    box(mem,44.5,286.5,452.2,31.6,"ink",None)
    label(mem,"HBM Controller",271.35,309,140.75,18.55,False,"paper")
    for x,w in [(44.5,209.5),(287.1,209.6)]:
        box(mem,x,333.7,w,35.5,"ink",None)
        label(mem,"HBM Stack",x+w/2+0.5,359,99.25,18.65,False,"paper")
    label(g,"(a)",271.65,385,25.75,18.25)


def feed(g, x, y, color):
    pts=[(0,-4.7),(21,-4.7),(21,-9),(30.3,0),(21,9),(21,4.7),(0,4.7)]
    polygon(g,[(x+a,y+b) for a,b in pts],color,"edge")


def compute_detail(root):
    g=group(root,"compute-array-detail")
    box(g,*LAYOUT["detail"],"panel")
    label(g,"Compute",591.2,52,89.75,18.75)
    label(g,"Array",669.5,52,50.75,18.75)
    inputs=group(g,"broadcast-inputs")
    for x,y,signal_y,color in [(551.71,79.05,116.7,"control"),(552.29,179.5,221.4,"register")]:
        box(inputs,x,y,107.64,75.2,color,radius=13)
        feed(inputs,x+107.64,signal_y,color)
    label(inputs,"Control",605.55,123,60.75,16.55,False,"paper",font="heading")
    label(inputs,"Modulus",606.2,212,70.5,16.3,False,"paper")
    label(inputs,"Registers",606.2,234,74.5,16.55,False,"paper",font="heading")
    u=group(g,"compute-unit")
    box(u,*LAYOUT["unit"],"panel",sw=2.7,radius=27,stroke_dasharray="10.5 8",stroke_dashoffset=5.4)
    for x,y,color in [(983.8,116.6,"control"),(983.8,221.5,"register")]:
        feed(g,x,y,color)
    for cx in (1013.5,1026.3,1038.6):
        node(g,"circle",cx=cx,cy=168,r=2.55)
    for x in (767.8,899.2):
        box(u,x-36.8,68.7,73.6,38.9,"scratch",radius=6.4)
        label(u,"64-bit",x+(1 if x>800 else -0.75),95,48,16.7)
        wire(u,[(x,69),(x,107.6)],dash="2 1.9")
        wire(u,[(x,107.6),(x,126.3)],head=7.9)
    for cx in (767,900):
        polygon(u,[(cx-42,125),(cx+42,125),(cx+61.5,157.2),(cx-61.5,157.2)],"ink")
    for x,elbow,dest,color in [(741,169.5,722.5,"register"),(745.9,169.5,764.8,"register"),
                               (799,170.6,817.9,"gold"),(868.2,170.6,849.4,"gold"),
                               (920.9,169.5,902.1,"register"),(925.7,169.5,944.6,"register")]:
        wire(u,[(x,157.2),(x,elbow),(dest,elbow),(dest,182.8)],color,2.6,head=8.3)
    for index,(x,name,color) in enumerate(LAYOUT["cores"]):
        core=group(u,f"core-{index+1}-{name.lower()}")
        box(core,x,182.67,78.24,77.86,color,radius=13.3)
        label(core,name,x+(39.1 if name=="Regular" else 40.7),216,
              65.5 if name=="Regular" else 43.75,17.2,font="core" if name=="Regular" else "heading")
        label(core,"Core",x+(41 if name=="KLSS" else 39.5),239,40.75,16.7)
    label(g,"Compute Unit",809.9,300.1,133.75)
    label(g,"×"+str(LAYOUT["unit_count"]),907.9,299.85,53,18.5,True,font="math")
    legend=group(g,"datapath-legend")
    for x,cx,bits,color in [(564.2,706.4,32,"register"),(807.8,950,62,"gold")]:
        wire(legend,[(x,329.4),(x+60,329.4)],color,2.5,head=8)
        label(legend,f"{bits}-bit datapath",cx,336,150.5,18.5)
    label(g,"(b)",797.55,385,26.5,18.25)


def main():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    box(root,0,0,w,h,"paper",None)
    overview(root)
    compute_detail(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
