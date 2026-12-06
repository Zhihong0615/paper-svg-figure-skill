"""Draw Figure 2 of FlexViT using editable SVG geometry and live type."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import atan2, degrees, hypot

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "host": "#e6e6e6",
    "host_edge": "#b8b8b8", "block": "#dae8fc", "blue": "#6c8ebf",
    "signal": "#ff9999", "multiply": "#fafcd4", "accumulate": "#ffd279",
    "multiply_edge": "#ffcc99", "accumulate_edge": "#cc6666", "header": "#fff2cc",
}
FONTS = {"serif": "Nimbus Roman", "caption_face": "Liberation Serif", "module": 28.2, "cell": 25, "caption": 37.3}
LAYOUT = {
    "canvas": (1003, 1204), "frame": (252.4, 21.9, 624, 509.8),
    "engine": (502.3, 111.1, 280.5, 305.9), "reader": (303.4, 111.1, 152.7, 102),
    "scheduler": (814, 60.1, 47.2, 458.8), "output": (303.4, 468, 445.7, 50.9),
    "pe": (262.9, 700.5, 210.5, 289.9),
    "columns": [502.6, 595.9, 686.2, 781.4, 878.5, 981.8],
}
READERS = [("Input",139,175.7), ("Weight",238.5,264.5), ("Bias",340.5,378.7)]
STEPS = [
    ("Step 0", ["A0 = 0"]), ("Step 1", ["A1 =", "A0+M1"]),
    ("Step 2", ["A2 =", "A1+M2"]), ("••••••", ["••••••"]),
    ("Step (k-1)", ["A1 = Ak-", "1+Mk"]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent,x,y,w,h,fill="block",edge="blue",lw=1.3,r=0,**attrs):
    return element(parent,"rect",x=x,y=y,width=w,height=h,rx=r,
                   fill=PALETTE.get(fill,fill),stroke=PALETTE.get(edge,edge),
                   stroke_width=lw,**attrs)


def label(parent,x,y,value,size=None,bold=False,rotate=0,anchor="middle"):
    node=element(parent,"text",x=x,y=y,font_family=FONTS["serif"],
                 font_size=size or FONTS["module"],text_anchor=anchor)
    if bold:
        node.set("font-weight","bold")
    if rotate:
        node.set("transform",f"rotate({rotate} {x} {y})")
    node.text=value
    return node


def panel_caption(parent, baseline, words):
    # Word anchors retain the typeset spacing of the two subfigure captions.
    caption = group(parent, parent.get("id")+"-caption")
    for x, word in words:
        label(caption,x,baseline,word,FONTS["caption"]).set("font-family",FONTS["caption_face"])


def line(parent,x1,y1,x2,y2,color="ink",width=1.3):
    element(parent,"line",x1=x1,y1=y1,x2=x2,y2=y2,stroke=PALETTE[color],stroke_width=width)


def arrow(parent,start,end,color="ink",length=20,half=10):
    x,y=start
    dx,dy=end[0]-x,end[1]-y
    span=hypot(dx,dy)
    a=element(parent,"g",transform=f"translate({x} {y}) rotate({degrees(atan2(dy,dx))})")
    line(a,0,0,span-length*.68,0,color,3.8)
    element(a,"polygon",points=f"{span},0 {span-length},{half} {span-length*.77},0 {span-length},{-half}",
            fill=PALETTE[color])


def architecture(root):
    a=group(root,"architecture")
    box(a,*LAYOUT["frame"],"none","ink")
    box(a,127.15,20.55,103,511.1,"host","host_edge",.65)
    label(a,170.1,275.6,"CPU",27.1,True,90)
    label(a,562.5,50.8,"FPGA Accelerator",26.8,True)
    control=group(a,"scheduler-control")
    line(control,267.1,60.1,814,60.1,"signal",3.8)
    line(control,269,60,269,340.7,"signal",3.8)
    x,y,w,h=LAYOUT["reader"]
    for i,(name,signal,data) in enumerate(READERS):
        g=group(a,"read-"+name.lower())
        box(g,x,y+i*h,w,h)
        label(g,x+w/2,y+i*h+42.5,"Read")
        label(g,x+w/2 + (2.7 if name=="Weight" else -.35),y+i*h+77,name)
        arrow(g,(269,signal),(x,signal),"signal")
        arrow(g,(229.7,data),(x,data))
    e=group(a,"gemm-engine")
    box(e,*LAYOUT["engine"])
    label(e,641.8,144.8,"GEMM Engine")
    for start,end in [((456.1,175.1),(560.3,174.8)),((456.1,265.3),(520.1,265.3)),
                      ((379.8,417.3),(379.8,465.5)),((656,394.6),(656.5,467.6))]:
        arrow(e,start,end,"blue")
    for name,coords,r in [("input-buffer",(560.4,162.3,191,25.2),3.8),
                          ("weight-buffer",(522.4,202.3,26.7,192.4),4.3),
                          ("pe-array",(559.8,202.3,192.4,192.4),29)]:
        g=group(e,name)
        box(g,*coords,"blue","none",0,r,filter="url(#shadow)")
    label(e,658,182,"Input buffer")
    label(e,527.7,295.1,"Weight buffer",rotate=90)
    label(e,655.8,301.8,"PE Array")
    box(a,*LAYOUT["scheduler"])
    label(a,829.4,289.6,"Scheduler",rotate=90)
    box(a,*LAYOUT["output"])
    label(a,525.5,501.9,"PPU")
    arrow(a,(814,264),(782.7,264),"signal")
    arrow(a,(813.3,493.3),(749,493.3),"signal")
    arrow(a,(230.8,85.5),(814.9,85.5))
    arrow(a,(303.4,492.7),(229.7,493))
    g=group(a,"legend")
    box(g,252.4,535.4,624,60,"none","ink",1.3,8.8)
    for name,c,cx,left,right,y in [("Data transfers","ink",350,287.3,389.4,578.4),
                      ("Signals","signal",554.3,507.8,605.8,577),
                      ("Memory transfers","blue",774,718.3,832.8,577)]:
        label(g,cx,564 if c=="ink" else 563,name,23.0)
        arrow(g,(left,y),(right,y),c)
    panel_caption(a,650.1,[(255.8,"(a)"),(352,"FlexViT"),(500.5,"Hardware"),(677.3,"Accelerator.")])


def step_table(parent):
    g=group(parent,"accumulation-steps")
    edges=LAYOUT["columns"]
    box(g,edges[0],861.9,edges[-1]-edges[0],126.1,"paper","ink")
    box(g,edges[0],861.9,edges[-1]-edges[0],37.7,"header","ink")
    for x in edges[1:-1]:
        line(g,x,861.9,x,988)
    for i,(title,values) in enumerate(STEPS):
        x=(edges[i]+edges[i+1])/2 + (2 if i==0 else 0)
        if title == "••••••":
            for y_dot in (883.3,945.1):
                for j in range(6):
                    element(g,"circle",cx=x-17.45+j*7.55,cy=y_dot,r=2.45)
            continue
        label(g,x+(2.9 if i==2 else 0),887.7,title,FONTS["cell"])
        for j,value in enumerate(values):
            y=953.3 if len(values)==1 else 939.6+30*j
            label(g,x-(1.5 if i==2 else 0),y,value,FONTS["cell"])


def computational_flow(root):
    p=group(root,"computational-flow")
    box(p,*LAYOUT["pe"],"none","ink")
    label(p,277,691.2,"PE",25)
    for name,x,y in [("Input",20.6,704.3),("Weight",21.9,827.8)]:
        g=group(p,"local-"+name.lower())
        box(g,x,y,151.5,100.9)
        label(g,x+75.7,y+42.2,name)
        label(g,x+75.7,y+76.5,"buffer")
    for start,end in [((172.3,754.6),(288,754)),((173.6,878.2),(288,788.7)),
                      ((363.8,814),(363.8,868.9)),((363.8,969.8),(363.8,1020.2))]:
        arrow(p,start,end,length=22.5,half=11.3)
    for x,y,s in [(217.6,713.5,"Input"),(217.6,744,"[0...k-1]"),(215.5,776.5,"Weight"),
                  (215.5,806.7,"[0...k-1]"),(420,845,"M[0...k-1]"),(450.7,1012.7,"Result[0...k-1]")]:
        label(p,x,y,s,25)
    for name,y,fc,ec in [("Multiplier",713.1,"multiply","multiply_edge"),
                         ("Accumulator",868.9,"accumulate","accumulate_edge"),
                         ("PPU",1020.1,"block","blue")]:
        g=group(p,"detail-"+name.lower())
        box(g,288,y,151.5,100.9,fc,ec)
        label(g,363.8,y+59,name)
    element(p,"path",d="M440 917.5 H482.7 V903 L501 924.4 L482.7 945 V931.3 H440 Z",
            fill="none",stroke=PALETTE["ink"],stroke_width=2.5,filter="url(#shadow)")
    step_table(p)
    panel_caption(p,1175.2,[(132.7,"(b)"),(278.6,"Computational"),(435.5,"flow"),
                            (528.8,"within"),(613,"the"),(706.7,"GEMM"),(835.2,"Engine.")])


def main():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    defs=element(root,"defs")
    filt=element(defs,"filter",id="shadow",x="-30%",y="-30%",width="170%",height="170%")
    element(filt,"feDropShadow",dx=2.6,dy=3.5,stdDeviation=2.6,flood_opacity=.3)
    box(root,0,0,w,h,"paper","none")
    architecture(root)
    computational_flow(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
