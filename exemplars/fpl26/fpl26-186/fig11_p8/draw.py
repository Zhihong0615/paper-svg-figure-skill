"""Generate the editable BERT-Tiny energy comparison in figure coordinates."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000", "paper": "#ffffff", "dimm": "#7ec8e3",
    "projection": "#ffb3ba", "other": "#d4d5d4", "crossbar": "#2b9e8f",
    "conversion": "#b5ead7", "fabric": "#ffdac1", "proposed2": "#e8853d",
    "legend": "#d0d1d0", "grid": "#f8f8f8", "ratio_grid": "#f3f3f3",
    "baseline": "#c3cbd5", "component_baseline": "#c6cdd8", "guide": "#aaaaaa", "note": "#333332",
    "floor": "#545554", "legend_dash": "#4c4c4c", "dashed_teal": "#6abbb0", "dashed_orange": "#eea977",
}
FONTS = dict(family="DejaVu Serif", tick=30.95, design=28.8, title=34.5,
             legend=20.0, percent=18, multiple=22, floor=33)
LAYOUT = dict(width=1960, height=637, top=100.1, bottom=507.7,
              panels=((152.9,656.5),(838.7,1342.3),(1524.4,1883.0)),
              first_group=(210.9,896.6), group_pitch=96.94,
              design_pitch=24.23, bar_width=21.9, hatch_pitch=29.02)
LENGTHS = (128,256,512,1024,2048)
DESIGNS = ("P1","P2","AL")
# Cumulative operation shares, ordered by design within each length.
OPERATION = [
    [(96.3,97.7,100),(95.8,97.4,100),(63.8,98.6,100)],
    [(98.0,98.9,100),(97.8,99,100),(77.8,99.2,100)],
    [(98.9,99.5,100),(98.8,99.5,100),(87.6,99.6,100)],
    [(99.4,99.75,100),(99.3,99.7,100),(93.3,99.8,100)],
    [(99.7,99.85,100),(99.7,99.85,100),(96.6,99.9,100)],
]
# Cumulative hardware energy, normalized to the P2 total for each length.
COMPONENT = [
    [(.262,.447,1.125),(.137,.327,1),(0,.672,1.951)],
    [(.293,.494,1.144),(.149,.355,1),(0,.378,1.806)],
    [(.309,.530,1.155),(.158,.375,1),(0,.205,1.728)],
    [(.323,.551,1.162),(.161,.390,1),(0,.106,1.692)],
    [(.328,.563,1.167),(.162,.395,1),(0,.055,1.678)],
]
OPERATION_CALLOUTS = {0: ("35%", 197), 1: ("21%", 169), 2: ("12%", 150)}
COMPONENT_CALLOUTS = ("1.9×", "1.8×", "1.7×", "1.7×", "1.7×")
RATIOS = [
    ("Overall-P1","crossbar","circle",False,(1.737,1.578,1.496,1.456,1.439)),
    ("Overall-P2","proposed2","square",False,(1.95,1.804,1.728,1.691,1.677)),
    ("DIMM-P1","dashed_teal","circle",True,(1.149,1.254,1.324,1.368,1.393)),
    ("DIMM-P2","dashed_orange","square",True,(1.30,1.439,1.531,1.591,1.627)),
]


def element(parent, tag, **attrs):
    def fmt(v):
        return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v,float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_","-"):fmt(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent,"g",id=name)


def rect(g,x,y,w,h,color,**kw):
    return element(g,"rect",x=x,y=y,width=w,height=h,fill=PALETTE.get(color,color),**kw)


def line(g,x1,y1,x2,y2,color,width,dash=None):
    attrs = {"stroke_dasharray":dash} if dash else {}
    return element(g,"line",x1=x1,y1=y1,x2=x2,y2=y2,stroke=PALETTE[color],
                   stroke_width=width,**attrs)


def label(g,x,y,value,style,anchor="middle",angle=0,bold=False,color="ink"):
    attrs = {"transform":f"rotate({angle} {x} {y})"} if angle else {}
    t=element(g,"text",x=x,y=y,text_anchor=anchor,font_family=FONTS["family"],
              font_size=FONTS[style],font_weight="bold" if bold else "normal",
              fill=PALETTE[color],**attrs)
    t.text=str(value)


def patterns(root):
    defs=element(root,"defs")
    p=LAYOUT["hatch_pitch"]
    # A half-period stagger repeats the dot lattice on alternate rows.
    dots=element(defs,"pattern",id="dots",patternUnits="userSpaceOnUse",
                 x=211.2-p/4,y=292.1-p/4,width=p,height=p)
    for x,y in [(p/4,p/4),(3*p/4,p/4),(0,3*p/4),(p/2,3*p/4),(p,3*p/4)]:
        element(dots,"circle",cx=x,cy=y,r=3.22,fill="white")
    stripes=element(defs,"pattern",id="stripes",patternUnits="userSpaceOnUse",
                    x=525.4,y=0,width=p,height=p)
    for b in (0,p,2*p):
        element(stripes,"path",d=f"M {b-p} {p} l {p} {-p}",stroke="white",stroke_width=3.65)


def axes(g,i,ticks,transform,title,tx):
    x,r=LAYOUT["panels"][i]
    top,bottom=LAYOUT["top"],LAYOUT["bottom"]
    for value in ticks:
        y=transform(value)
        line(g,x,y,r,y,"ratio_grid" if i==2 else "grid",2.8)
        line(g,x-12.7,y,x,y,"ink",2.9)
        label(g,x-25,y+11.5,str(value) if i==0 else f"{value:.1f}","tick","end")
    rect(g,x,top,r-x,bottom-top,"none",stroke="black",stroke_width=2.9)
    label(g,tx,(top+bottom)/2,title,"title",angle=-90)


def stack_panel(root,i,data,colors,scale,ticks,title):
    name=("operations","components")[i]
    g=group(root,name)
    transform=lambda v: LAYOUT["bottom"]-scale*v
    axes(g,i,ticks,transform,title,(47,743)[i])
    if i==1:
        x,r=LAYOUT["panels"][i]
        line(g,x+1.5,transform(1),r-1.5,transform(1),"component_baseline",3.7,"4 5.6")
    for j,(length,stacks) in enumerate(zip(LENGTHS,data)):
        center=LAYOUT["first_group"][i]+j*LAYOUT["group_pitch"]
        gg=group(g,f"{name}-N{length}")
        label(gg,center,580,length,"tick")
        for k,values in enumerate(stacks):
            bar=group(gg,f"{name}-{length}-{DESIGNS[k]}")
            x=center+(k-1)*LAYOUT["design_pitch"]
            w=LAYOUT["bar_width"]
            previous=0
            for value,color in zip(values,colors):
                if value>previous:
                    y,h=transform(value),scale*(value-previous)
                    rect(bar,x-w/2,y,w,h,color)
                    if k:
                        rect(bar,x-w/2,y,w,h,"url(#dots)" if k==1 else "url(#stripes)")
                    rect(bar,x-w/2,y,w,h,"none",stroke="white",stroke_width=2 if i==0 else 1.25)
                previous=value
            label(bar,x+8.15,530.9,DESIGNS[k],"design",angle=-90)
        x=center+LAYOUT["design_pitch"]
        if i==0 and j in OPERATION_CALLOUTS:
            text, y = OPERATION_CALLOUTS[j]
            label(gg,x,y,text,"percent",bold=True)
        elif i==1:
            label(gg,x,173,COMPONENT_CALLOUTS[j],
                  "multiple",bold=True,color="note")


def ratio_panel(root):
    g=group(root,"energy-ratios")
    x,r=LAYOUT["panels"][2]
    xs=[1540.8+j*81.48 for j in range(len(LENGTHS))]
    y=lambda v:472.3-(v-1)*354.3
    for xx,n in zip(xs,LENGTHS):
        line(g,xx,101.5,xx,506.3,"ratio_grid",2.9)
        line(g,xx,507.7,xx,520.4,"ink",2.9)
        label(g,xx,556,n,"tick")
    axes(g,2,[1,1.2,1.4,1.6,1.8,2],y,"Total energy ratio",1428)
    for value,dash,color in [(1,"4 5.6","baseline"),(1.438,"13.5 5.8","guide"),(1.677,"13.5 5.8","guide")]:
        line(g,x,y(value),r-1.5,y(value),color,3.7,dash)
    for name,color,shape,dashed,values in reversed(RATIOS):
        s=group(g,name)
        points=list(zip(xs,map(y,values)))
        attrs={"stroke_dasharray":"16 7"} if dashed else {}
        element(s,"polyline",points=" ".join(f"{xx},{yy}" for xx,yy in points),
                fill="none",stroke=PALETTE[color],stroke_width=4.4 if dashed else 6.5,**attrs)
        radius=5.2 if dashed else 9.2
        edge=dict(stroke="white",stroke_width=1.3 if dashed else 2.4)
        for xx,yy in points:
            if shape=="circle":
                element(s,"circle",cx=xx,cy=yy,r=radius,fill=PALETTE[color],**edge)
            else:
                rect(s,xx-radius,yy-radius,radius*2,radius*2,color,**edge)
    for yy,v in [(222,"1.7×"),(307,"1.4×")]:
        label(g,1622,yy,v,"floor",bold=True,color="floor")


def legends(root):
    g=group(root,"legends")
    for x,r in [(265.2,544.4),(819.3,1361.6),(1469.7,1937.6)]:
        rect(g,x,21.8,r-x,64.6,"paper",rx=3.5,stroke=PALETTE["legend"],stroke_width=3.4)
    for x,y,c,s in [(275,38,"dimm","DIMM"),(275,67.3,"projection","Proj+FFN"),
                    (433.7,38,"other","Other"),(829,38,"crossbar","Crossbar"),
                    (829,67.3,"conversion","Conversion (ACAM/ADC)"),
                    (1132,38,"fabric","Rest FPGA Fabric")]:
        rect(g,x,y-5.15,36.2,10.3,c)
        label(g,x+(42 if x==829 else 43.5),y+6.85,s,"legend","start")
    for x,y,c,s,dash in [(1475,38,"crossbar","Azure-Lily / Proposed-1",None),
                         (1475,67.3,"proposed2","Azure-Lily / Proposed-2",None),
                         (1767.6,38,"ink","Overall",None),(1770,67.3,"legend_dash","DIMM only","16 7")]:
        line(g,x,y,x+45.3,y,c,4.5 if dash else 5.7,dash)
        label(g,(1523.1 if x<1700 else 1816),y+6.85,s,"legend","start")


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    patterns(root)
    rect(root,0,0,w,h,"paper")
    stack_panel(root,0,OPERATION,("dimm","projection","other"),3.883,range(0,101,20),
                "Energy Breakdown (%)")
    stack_panel(root,1,COMPONENT,("crossbar","conversion","fabric"),194.15,
                (0,.5,1,1.5,2),"Per-component breakdown")
    ratio_panel(root)
    legends(root)
    label(root,975.8,609,"Sequence Length (N)","title")
    ET.indent(root,space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
