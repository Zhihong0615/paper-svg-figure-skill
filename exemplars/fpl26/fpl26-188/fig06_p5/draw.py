"""Generate the two-stage ExSpike attention diagram using editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import atan2, degrees, cos, sin

PALETTE = dict(ink="#000000", paper="#ffffff", kv="#d6e2be", attention="#ddd5e4", reduction="#ff0000")
FONTS = dict(serif="Nimbus Roman", digit_size=30.3, label_size=29.4, heading_size=22.2)
LAYOUT = dict(canvas=(1079, 631), stroke=2.77, dash_period=33.06,
              columns=(0, 36.2, 72.65, 108.75, 156.55, 192.65, 228.85, 264.95),
              rows=(0, 36.2, 72.75, 107.85, 143.85),
              origins=dict(k=(39.84,70), v=(355.54,70), q=(724.55,70),
                           mask=(39.84,387.43), status=(376.5,432.68), output=(719.42,386.93)))
# Periods denote the omitted channels. The status gates whole columns of Q.
DATA = dict(k=["101.001","010.011","001.010","100.101"],
            v=["001.010","001.001","001.000","101.100"],
            q=["101.010","000.001","001.110","100.101"])
DATA["mask"] = ["".join("." if a=="." else str(int(a)&int(b)) for a,b in zip(k,v))
                for k,v in zip(DATA["k"], DATA["v"])]
DATA["status"] = ["".join("." if "." in col else max(col) for col in zip(*DATA["mask"]))]
DATA["output"] = ["".join("." if a=="." else str(int(a)&int(b)) for a,b in zip(q,DATA["status"][0])) for q in DATA["q"]]

def elem(parent, tag, **attrs):
    return ET.SubElement(parent,tag,{k.replace("_","-"):str(v) for k,v in attrs.items()})

def group(parent, name):
    return elem(parent,"g",id=name)

def line(p,x1,y1,x2,y2,**attrs):
    elem(p,"line",x1=x1,y1=y1,x2=x2,y2=y2,**attrs)

def rect(p,x,y,w,h,color,border="none"):
    elem(p,"rect",x=x,y=y,width=w,height=h,fill=color,stroke=border)

def label(p,x,y,value,size=None,italic=False,bold=False,angle=0,color="ink"):
    elem(p,"text",transform=f"translate({x} {y}) rotate({angle})",text_anchor="middle",
         font_family=FONTS["serif"],font_size=size or FONTS["label_size"],
         font_style="italic" if italic else "normal",font_weight="bold" if bold else "normal",
         fill=PALETTE[color],stroke="none").text=value

def arrow(p,points,color="ink",scale=1):
    x,y=points[-1]
    dx,dy=x-points[-2][0],y-points[-2][1]
    angle=atan2(dy,dx)
    end=(x-15*scale*cos(angle),y-15*scale*sin(angle))
    elem(p,"polyline",points=" ".join(f"{a},{b}" for a,b in [*points[:-1],end]),stroke=PALETTE[color],fill="none")
    elem(p,"path",d="M0 0 L-18.8 -9.4 Q-13.5 0 -18.8 9.4 Z",
         transform=f"translate({x} {y}) rotate({degrees(angle)}) scale({scale})",stroke="none",fill=PALETTE[color])

# Optical centering and baselines of the typeset matrix entries (pixels).
COLUMN_OFFSETS = {
    "k": (0,0,.3,0,.3,.3,.7), "mask": (0,0,.3,0,.3,.3,.7),
    "v": (.6,.4,.7,.7,.7,.7,1), "q": (.7,1,1,.8,1.3,1,1.3),
    "status": (.3,.3,.7,.3,.7,.7,1), "output": (.85,1,1.3,1,1.3,1.3,1),
}
BASELINE_OFFSETS = {
    "k": (-.3,-.3,0,0), "v": (-.3,-.3,0,0), "q": (-.3,-.3,0,0),
    "mask": (.3,.3,.6,.6), "status": (0,), "output": (0,.6,0,0),
}

def matrix(p,key):
    g=group(p,key+"-matrix")
    x,y=LAYOUT["origins"][key]
    xs=[x+d for d in LAYOUT["columns"]]
    rows=DATA[key]
    ys=[y+d for d in LAYOUT["rows"][:len(rows)+1]]
    for r,row in enumerate(rows):
        for c,val in enumerate(row):
            mid=(xs[c]+xs[c+1])/2 + COLUMN_OFFSETS[key][c]
            green=key in ("k","v","mask")
            active=(DATA["mask"][r][c]=="1" if green else DATA["status"][0][c]=="1") if c!=3 else False
            if key == "output":
                active = val == "1"
            if active:
                rect(g,xs[c],ys[r],xs[c+1]-xs[c],ys[r+1]-ys[r],PALETTE["kv" if green else "attention"])
            base=ys[r]+27.15 + BASELINE_OFFSETS[key][r]
            if (r==1 and c>=3 and key in ("k","v","q")) or (r==2 and c>=3 and key=="output"):
                base += .9
            if val==".":
                label(g,mid+1.15,base-(2.3 if r==3 else 7.4 if key=="status" else 9.0),"...",size=27)
            else:
                label(g,mid+.2,base,val,size=FONTS["digit_size"])
    for xi, width in zip(xs, (2.77,3.1,3.06,2.91,2.93,2.95,2.94,2.77)):
        line(g,xi,ys[0],xi,ys[-1],stroke_width=width)
    for i,yi in enumerate(ys):
        line(g,xs[0],yi,xs[-1],yi,stroke_width=2.77 if i in (0,len(ys)-1) else 3.05)

def channel_header(p,key):
    x,y=LAYOUT["origins"][key]
    g=group(p,key+"-channel-span")
    end=x+LAYOUT["columns"][-1]
    for a,d in [(x,1),(end,-1)]:
        line(g,a,y,a,45.85)
        arrow(g,[(a+d*46,45.85),(a,45.85)],scale=.67)
    offset={"k":-.7,"v":-1.7,"q":4}[key]
    label(g,(x+end)/2+offset,51.0,"All Input Channels",FONTS["heading_size"])

def frame(p,x,right,phases):
    g=group(p,"kv-stage-boundary" if x<100 else "attention-stage-boundary")
    for (a,b,c,d),phase in zip([(x,21.57,right,21.57),(x,609.52,right,609.52),
                                (x,21.57,x,609.52),(right,21.57,right,609.52)],phases):
        line(g,a,b,c,d,stroke_dasharray="19.3 13.76",stroke_dashoffset=phase)

def main():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",dict(xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}"))
    rect(root,0,0,w,h,PALETTE["paper"])
    diagram=elem(root,"g",id="attention-core",stroke=PALETTE["ink"],stroke_width=LAYOUT["stroke"],
                 stroke_linecap="round",stroke_linejoin="round")
    frame(diagram,22.23,669.43,(-11,0,-3,8))
    frame(diagram,676.67,1057.54,(-7.5,0,-6.5,9))
    for key in DATA:
        matrix(diagram,key)
    for key in ("k","v","q"):
        channel_header(diagram,key)
    ops=group(diagram,"logic-operators")
    for x,y,w,h,name,tint in [(173.26,276.63,315.7,48.67,"Element-wise AND","kv"),
                               (729.74,287.1,249.9,48.65,"Row-wise AND","attention")]:
        rect(ops,x,y,w,h,PALETTE[tint],PALETTE["ink"])
        label(ops,x+w/2+.8,y+33.4,name,italic=True)
    flows=group(diagram,"logic-connections")
    for x in [247.54,403.64]:
        arrow(flows,[(x,224.5),(x,276.63)])
    arrow(flows,[(330.9,325.5),(330.9,343.89),(153.84,343.89),(153.84,370)])
    arrow(flows,[(537.29,427.45),(537.29,312.98),(729.74,312.98)])
    arrow(flows,[(865,227.85),(865,287.1)])
    arrow(flows,[(865,335.75),(865,386.93)])
    red=group(diagram,"column-reduction")
    for x in [67.48,101.94,139.7,223.2,257.9,299.5]:
        arrow(red,[(x,370.45),(x,547.3)],"reduction")
    arrow(red,[(240.8,563.75),(403.55,563.75),(403.55,476.7)],"reduction")
    label(red,332.4,464.8,"Column-wise",italic=True,angle=-90,color="reduction")
    label(red,362,463.9,"OR",size=30.2,italic=True,angle=-90,color="reduction")
    names=group(diagram,"signal-labels")
    for x,y,s in [(162.3,248.9,"K Spikes"),(501.7,248.9,"V Spikes"),(808.7,248.9,"Q Spikes"),
                  (509.5,509.8,"KV Status"),(173.1,577.9,"KV Mask"),(173.5,602.3,"(on-the-fly)"),
                  (852.8,567.1,"Attention Spikes")]:
        label(names,x,y,s,italic=True)
    titles=group(diagram,"stage-titles")
    for x,y,s,angle in [(562.5,564.8,"First-stage KV",0),(563,599.9,"Computation",0),
                        (1013.3,335.7,"Second-stage Attention",-90),(1049,336,"Computation",-90)]:
        label(titles,x,y,s,size=29.6,bold=True,angle=angle)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    main()
