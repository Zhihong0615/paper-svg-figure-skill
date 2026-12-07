"""Reconstruct Pimba Figure 8 using native, editable SVG components."""
from pathlib import Path
from math import hypot
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000", "paper": "#FFFFFF", "spu": "#E8E8E8", "spe": "#EEF2FB",
    "register": "#D2D2D2", "math": "#C4DFB4", "mux": "#CCCCCC", "grid": "#A5A5A5",
    "U0": "#006DC6", "U1": "#77A7DC", "B0": "#008E00", "B1": "#72BB73",
    "B2": "#CFE8D0", "first_bottom": "#2D8E00", "bubble": "#FEFFFF",
    "upper_mid": "#65A7DC", "upper_end": "#CCE1F3",
    "bottom_mid": "#65BB65", "bottom_end": "#CCE8CC",
}
FONTS = {"label": "DejaVu Sans", "action": "DejaVu Sans"}
LAYOUT = {"canvas": (975, 624), "spu": (22.12, 54.85, 329.6, 564.3),
          "spe_outline": [(357.18,110.58),(634,110.6),(634,447.6),(527.3,447.6),
                          (528,564),(357.18,564.39)],
          "columns": [728.2,783.8,839.4,895], "stage_y": [53.5,181.1,316,449.8],
          "cell": 44.7, "stroke": 2.65}
SCHEDULE = [("U0","B1","U1","B2"), ("B0","U0","B1","U1"),
            (None,"B0","U0","B1"), (None,None,"B0","U0")]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent,"g",id=name)


def box(parent,x,y,right,bottom,fill,stroke="ink",sw=None,r=0,**attrs):
    return node(parent,"rect",x=x,y=y,width=round(right-x,3),height=round(bottom-y,3),
                rx=r,fill=PALETTE.get(fill,fill),stroke=PALETTE.get(stroke,stroke),
                stroke_width=LAYOUT["stroke"] if sw is None else sw,**attrs)


def route(parent,points,fill="none",sw=2.65,dashed=False,closed=False):
    return node(parent,"polygon" if closed else "polyline",
                points=" ".join(f"{x},{y}" for x,y in points),fill=PALETTE.get(fill,fill),
                stroke=PALETTE["ink"],stroke_width=sw,
                **({"stroke_dasharray":"10.6 10.6"} if dashed else {}))


def arrow(parent,points,length=13,width=10):
    # Stop the shaft at the head base so a rounded cap never protrudes at the tip.
    (x0,y0),(x,y)=points[-2:]
    dx,dy=x-x0,y-y0
    norm=hypot(dx,dy)
    dx,dy=dx/norm,dy/norm
    bx,by=x-length*dx,y-length*dy
    route(parent,[*points[:-1],(bx,by)])
    route(parent,[(x,y),(bx-dy*width/2,by+dx*width/2),
                  (bx+dy*width/2,by-dx*width/2)],"ink",0,closed=True)


# Font metrics for functional blocks, action badges and timing labels.
TEXT_STYLES = {
    "Register": ("Inter", 21, .935),
    "Bottom Bank Row Buffer": ("Inter", 21, .966),
    "Upper Bank Row Buffer": ("Lato", 23, .936),
    "Dot Product": ("Lato", 23, .91), "Unit": ("Lato", 23, .89),
    "Multiplier": ("DejaVu Sans", 21, .87), "Adder": ("DejaVu Sans", 21, .883),
    "Accumulator": ("DejaVu Sans", 21, .878),
    "Read": ("DejaVu Sans", 18.4, .93), "Write": ("Inter", 19.4, 1.03),
    "Iteration": ("Inter", 22, .883), "PIPELINE": ("Inter", 26.5, .968),
}

def label(parent,x,baseline,value,size=21,scale=.91,bold=False,color="ink"):
    face,size,scale=TEXT_STYLES.get(value,(FONTS["action" if bold else "label"],size,scale))
    el=node(parent,"text",transform=f"translate({x} {baseline}) scale({scale} 1)",
            x=0,y=0,text_anchor="middle",font_family=face,
            font_size=size,font_weight="bold" if bold else "normal",fill=PALETTE[color])
    el.text=value
    return el


def dram(parent,name,x,y,w,h,caption_x,baseline):
    g=group(parent,name)
    box(g,x,y,x+w,y+h,"paper","none")
    for px in (62.85,91.26,119.48,147.71,175.23,203.45,231.66,259.99,288.39):
        node(g,"line",x1=px,x2=px,y1=y,y2=y+h,stroke=PALETTE["grid"],stroke_width=2.85)
    for j in range(1,4):
        py=y+j*h/4
        node(g,"line",x1=x,x2=x+w,y1=py,y2=py,stroke=PALETTE["grid"],stroke_width=2.85)
    box(g,caption_x-58.5,baseline-27.5,caption_x+58.5,baseline+11,"paper","none")
    box(g,x,y,x+w,y+h,"none",r=1)
    label(g,caption_x,baseline,"DRAM Cell")


def bank_buffer(parent,name,x,y,right,colors,caption):
    g=group(parent,name)
    for l,r,c in zip([x,129,221.4],[129,221.4,right],colors):
        box(g,l,y,r,y+28.4,c,"none")
    box(g,x,y,right,y+28.4,"none",r=.8)
    label(g,(x+right)/2,y+21.2,caption)


def spu(root):
    g=group(root,"shared-spu")
    box(g,*LAYOUT["spu"],"spu",sw=4)
    callout=group(g,"spe-magnification")
    for pts in [[(231,303.4),(357.18,110.58)],[(231,342),(357.18,564.39)]]:
        route(callout,pts,dashed=True)
    wires=group(g,"bank-routing")
    for pts in [[(100,228),(100,249.6),(44,249.6),(44,310.2),(69.7,310.2)],
                [(98.2,386),(98.2,366),(42.2,366),(42.2,338),(69.7,338)],
                [(135,273.1),(107,273.1),(107,311.2),(134.4,311.2)],
                [(97.7,333.2),(133.5,333.2)],[(230,322.8),(264,322.8)],
                [(292.4,311.6),(309.6,311.6),(309.6,248.7),(272.6,248.7),(272.6,230.4)],
                [(292.4,337.4),(309.6,337.4),(309.6,365.9),(272.6,365.9),(272.6,385.8)]]:
        arrow(wires,pts,14,11)
    for pts in [[(166.5,178.4),(166.5,200)],[(189.6,199.5),(189.6,178)],
                [(158.8,415),(158.8,439.7)],[(182.8,438.7),(182.8,414.5)]]:
        arrow(wires,pts,15,12)
    for pts in [[(69.7,294.4),(97.7,305.8),(97.7,339.5),(69.7,350.8)],
                [(264.2,305.9),(292.4,294.5),(292.4,350.8),(264.2,339.6)]]:
        route(g,pts,"mux",closed=True)
    dram(g,"upper-dram",35.14,64.9,281.1,113.37,170.7,131)
    dram(g,"bottom-dram",34.6,439.4,282.32,113.92,175.3,505)
    bank_buffer(g,"upper-buffer",36.5,199.7,314.2,["U0","upper_mid","upper_end"],"Upper Bank Row Buffer")
    bank_buffer(g,"bottom-buffer",37.8,386.5,316,["B0","bottom_mid","bottom_end"],"Bottom Bank Row Buffer")
    box(g,135.1,257.1,230.3,289.3,"register",r=.7)
    label(g,182.7,282,"Register")
    box(g,135.5,303.2,231,342,"math",r=.6)
    label(g,183.2,331,"SPE")


def spe(root):
    g=group(root,"spe-datapath")
    route(g,LAYOUT["spe_outline"],"spe",4,closed=True)
    wires=group(g,"dataflow")
    for x in [378.7,416,468.3,532.2,582.2]:
        arrow(wires,[(x,98.7),(x,121)],13,9.6)
        arrow(wires,[(x,149.3),(x,257 if x==378.7 else 176.7)],13,9.6)
    for x in [429.3,560]:
        arrow(wires,[(x,230.6),(x,257.7)])
    for x,tip in [(429.2,455.2),(557.4,527.9)]:
        arrow(wires,[(x,286),(x,335),(tip,335)])
    for x,y1,y2 in [(378.8,286,395),(490.7,362,392),(378.8,421,447),(441.8,501.5,525.7)]:
        arrow(wires,[(x,y1),(x,y2)])
    route(wires,[(496,420.7),(496,429.8)])
    arrow(wires,[(496,429.8),(438,429.8),(438,447)])
    arrow(wires,[(496,429.8),(585.3,429.8),(585.3,507.8)])
    route(wires,[(469.6,50.6),(468.3,109)])
    for i,(x,y,right,bottom,cy) in enumerate([(368.83,121.23,620.1,149.15,144),
                (370.22,257.85,621.6,285.77,281),(370.22,392.48,621.6,420.42,415)]):
        reg=group(g,f"register-{i+1}")
        box(reg,x,y,right,bottom,"register",r=1)
        label(reg,(x+right)/2,cy,"Register")
    for name,x,y,r,b,lines in [
        ("mx-left",391.23,176.48,492.56,230.52,[("MX",200.5),("Multiplier",225)]),
        ("mx-right",507.41,176.48,608.7,230.52,[("MX",200.5),("Multiplier",225)]),
        ("mx-adder",457.5,308.1,526.2,362.2,[("MX",331),("Adder",356)]),
        ("dot-product",371.23,447.3,513.63,501.36,[("Dot Product",470),("Unit",496)]),
        ("accumulator",370.1,525.7,513.8,553.7,[("Accumulator",548)])]:
        block=group(g,name)
        box(block,x,y,r,b,"register" if name=="accumulator" else "math",r=.8)
        for value,cy in lines:
            label(block,(x+r)/2,cy,value)
    for name,x,y,w in [("Read",434,62.5,70),("Write",545.7,457.7,70)]:
        box(g,x,y,x+w,y+33.2,"ink","none",r=7)
        label(g,x+w/2,y+24.4,name,18.4,.98,True,"paper")
    for text,x in [("q",375.5),("d",413.8),("k",527.4),("v",581.1)]:
        label(g,x,89.1,text,22)
        label(g,x+9,95.4,"t",15)
    label(g,461.4,37.1,"S",23)
    label(g,475.1,43.2,"t-1",14)
    label(g,581.4,533.2,"S",23)
    label(g,590.1,539.3,"t",14)


def pipeline(root):
    g=group(root,"pipeline-schedule")
    for y,start,end in [(135.1,635.5,947),(271.6,642,951),(405.6,642,951)]:
        route(g,[(start,y),(end,y)],dashed=True)
    for i,(row,y) in enumerate(zip(SCHEDULE,LAYOUT["stage_y"])):
        stage=group(g,f"stage-{i+1}")
        label(stage,682.6,y+31.5-(.5 if i in (1,2) else 0),f"Stage {i+1}",scale=.86)
        for j,(value,x) in enumerate(zip(row,LAYOUT["columns"])):
            if i==2 and j in (1,2): x-=1
            if i==3 and j==3: x-=1
            side=LAYOUT["cell"]
            color="first_bottom" if (i,j)==(1,0) else value
            attrs={} if value else {"stroke_dasharray":"9 10"}
            box(stage,x,y,x+side,y+side,color or "bubble",r=.5,**attrs)
            if value:
                label(stage,x+side/2,y+31.4-(.4 if i in (1,2) else 0),value,22,.864).set("font-family", "Liberation Sans")
    for j,x in enumerate([747.6,803.1,859,915]):
        label(g,x,542.6,"i" if not j else f"i+{j}",scale=.858)
    label(g,665.6,560.2,"Iteration")
    arrow(g,[(721.7,554.2),(954.9,554.2)],17.9,13.6)


def main():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",{"xmlns":"http://www.w3.org/2000/svg","width":str(w),"height":str(h),
                           "viewBox":f"0 0 {w} {h}","stroke-linejoin":"round","stroke-linecap":"round"})
    node(root,"title").text="Pimba accelerator architecture leveraging access interleaving"
    box(root,0,0,w,h,"paper","none")
    spu(root)
    spe(root)
    pipeline(root)
    captions=group(root,"panel-titles")
    for x,name in [(164,"SPU"),(485.3,"SPE"),(809.6,"PIPELINE")]:
        label(captions,x,603,name,26.5,.915)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
