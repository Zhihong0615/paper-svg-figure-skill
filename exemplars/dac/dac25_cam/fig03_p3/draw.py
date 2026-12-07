"""Generate the editable DSP CAM architecture diagram in pixel coordinates."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#221F1F", outline="#062432", mapping="#DBEAF7",
               frame="#4C4C4E", broadcast="#FBE3D5", update="#1B609C",
               search="#BF5127", result="#1E295C")
FONTS = dict(main="Liberation Sans", signal="Inter", vertical="DejaVu Sans", weight=700)
LAYOUT = dict(canvas=(1048, 386), stroke=2.78, arrow=(11.2, 11.2),
              demux=[(242.16,142.6),(294.6,89.4),(294.6,353),(242.16,300)],
              encoder=[(875.42,33.1),(927.81,60.2),(927.81,336.7),(875.42,363.8)],
              controller=(317.8,21.66,201.6,67.8), mapping=(335.7,111.44,165.7,47.91),
              broadcast=(335.7,209.71,165.7,45.13), cell_x=637.9, cell_w=196.1,
              cell_h=47.74, rows=(33.36,90.29,146.15,315.8),
              buses=dict(update=(587.54,(43.52,102.18,160.15,326.78)),
                         search=(612.75,(71.57,130.93,188.18,351.07)),
                         ink=(560.56,(57.26,115.14,174.29,339.07))))

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})

def group(parent, name):
    return element(parent,"g",id=name)

def coords(points):
    return " ".join(f"{x:g},{y:g}" for x,y in points)

def wire(g, points, color="ink"):
    element(g,"polyline",points=coords(points), fill="none",stroke=PALETTE[color],
            stroke_width=LAYOUT["stroke"])

def arrow(g, start, tip, color="ink"):
    dx,dy=tip[0]-start[0],tip[1]-start[1]
    ux,uy=dx/hypot(dx,dy),dy/hypot(dx,dy)
    length,width=LAYOUT["arrow"]
    x,y=tip[0]-ux*length,tip[1]-uy*length
    wire(g,[start,(x+ux,y+uy)],color)
    element(g,"polygon",points=coords([tip,(x-uy*width/2,y+ux*width/2),
                                       (x+uy*width/2,y-ux*width/2)]),fill=PALETTE[color])

def box(g, bounds, fill="paper", edge="ink", radius=0):
    x,y,w,h=bounds
    element(g,"rect",x=x,y=y,width=w,height=h,rx=radius,fill=PALETTE[fill],
            stroke=PALETTE[edge],stroke_width=LAYOUT["stroke"])

def wedge(g, key):
    element(g,"polygon",points=coords(LAYOUT[key]),fill=PALETTE["paper"],
            stroke=PALETTE["outline"],stroke_width=LAYOUT["stroke"])

def label(g, s, x, y, size=26.0, color="ink", face="main", angle=0, sx=1):
    transform=f"translate({x} {y}) rotate({angle}) scale({sx} 1)"
    element(g,"text",transform=transform,font_family=FONTS[face],font_size=size,
            font_weight=FONTS["weight"],fill=PALETTE[color]).text=s

def draw():
    w,h=LAYOUT["canvas"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                   viewBox=f"0 0 {w} {h}")
    element(svg,"title").text="Architecture of DSP-based CAM block"
    element(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    inp=group(svg,"input-demultiplexer")
    wedge(inp,"demux")
    arrow(inp,(44,210.1),(242.2,210.1))
    wire(inp,[(108.1,210.1),(108.1,114.0)])
    arrow(inp,(106.9,114.0),(266.5,114.0))
    for x,y in [(171.7,102),(170.7,199)]:
        wire(inp,[(x,y),(x+13,y+24)])
    label(inp,"Input",19.28,191.13)
    label(inp,"Control signals",89.21,87.84,22.45,face="signal",sx=1.0826)
    label(inp,"Data bits",119.47,253.86,22.48,face="signal",sx=1.0881)
    label(inp,"DeMUX",279.89,265.07,23.12,face="vertical",angle=-90,sx=.9345)

    logic=group(svg,"update-search-logic")
    for name,fill,edge in [("controller","mapping","ink"),("mapping","mapping","frame"),
                           ("broadcast","broadcast","ink")]:
        box(logic,LAYOUT[name],fill,edge)
    arrow(logic,(418.6,90.5),(418.6,111.4))
    for y in (135.43,232.3):
        arrow(logic,(295.4,y),(335.7,y))
    label(logic,"Cell Address",340,50)
    label(logic,"Controller",355.98,80.94)
    label(logic,"Mapping",365,145)
    label(logic,"Update logic",338.54,191.96,color="update")
    label(logic,"Broadcast",355.28,242.01)
    label(logic,"Search logic",337.8,289.1,color="search")
    arrow(logic,(295.3,318.48),(559.8,318.48))
    label(logic,"Reset",377.23,347.92,23.11,face="signal",sx=1.0541)

    for color,feed in [("search",232.3),("update",135.43),("ink",None)]:
        bus=group(svg,{"ink":"reset","update":"mapping","search":"broadcast"}[color]+"-fanout")
        x,ys=LAYOUT["buses"][color]
        if feed:
            wire(bus,[(502.6,feed),(x,feed)],color)
        wire(bus,[(x,ys[0]-1.32),(x,ys[-1]+1.32)],color)
        for i,y in enumerate(ys):
            tip=LAYOUT["cell_x"]-(1.9 if color=="update" and i else 1 if color=="ink" and i else 0)
            arrow(bus,(x,y),(tip,y),color)
            if color!="ink" and i in (1,2):
                element(bus,"circle",cx=x,cy=y,r=5.8,fill=PALETTE[color])

    cells=group(svg,"cam-array")
    for i,top in enumerate(LAYOUT["rows"]):
        cell=group(cells,f"cam-cell-{i+1}")
        x,w=LAYOUT["cell_x"],LAYOUT["cell_w"]
        box(cell,(x,top,w,LAYOUT["cell_h"]),radius=1.7)
        label(cell,"CAM cell",680.9,round(top)+33.9)
        mid=(57.36,114.15,169.57,339.07)[i]
        arrow(cell,(x+w+1,mid),(873.1,mid),"result")
    for y in (271.7,284.2,296.6):
        element(cells,"rect",x=778,y=y,width=5.1,height=5.1,fill=PALETTE["ink"])
    anno=group(svg,"register-annotations")
    wire(anno,[(653,218.3),(629.4,159.4)],"update")
    wire(anno,[(653,247.2),(629.4,188.1)],"search")
    label(anno,"register A:B",666.5,226.95,color="update")
    label(anno,"register C",666.1,256.1,color="search")
    out=group(svg,"output-encoder")
    wedge(out,"encoder")
    label(out,"Encoder",892.02,149.42,23.03,face="signal",angle=90,sx=1.0552)
    arrow(out,(929,206.1),(996.8,206.1))
    label(out,"Output",942.7,191.1)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                              xml_declaration=True)

if __name__=="__main__":
    draw()
