"""Reconstruct Figure 7 as editable vector geometry. Run with Python 3."""
from math import ceil, floor
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#dedede", reference="#808080",
               Baseline="#9d9e9d", G2="#4e79a7", G4="#f28e2b", G8="#76b7b2")
FONTS = {"sans": "DejaVu Sans", "math": "DejaVu Sans"}
LAYOUT = dict(canvas=(2175, 774), origins=(96.35, 635.72, 1175.12, 1714.46),
              width=422.1, top=(97.25, 363.86), lower=(458.95, 725.62),
              block_step=82.22, block_width=18.09, event_step=107.0,
              event_width=62.06, tick_font=20.18, hatch_pitch=20.19)
SERIES = ("Baseline", "G2", "G4", "G8")
# Ratios digitized from the plotted bar heights at the target resolution.
MODELS = [
    ("VGG11 (CIFAR-10)", ["Conv0","Conv1","Conv2+3","Conv4+5","Conv6+7"],
     [(1.193,1.255,1.229),(1.194,1.204,1.158),(1.152,1.084,1.070),
      (1.065,1.022,1.013),(1,1,1)], [1,1.343,1.186,1.099]),
    ("ResNet18 (CIFAR-10)", ["Conv0","Res0","Res1","Res2","Res3"],
     [(1.207,1.311,1.279),(1.127,1.136,1.123),(1.225,1.185,1.120),
      (1.136,1.071,1.050),(1.054,1.020,1.011)], [1,1.347,1.188,1.091]),
    ("SpikingFormer-4-256 (CIFAR-10)", ["SPS","Enc0","Enc1","Enc2","Enc3"],
     [(1.231,1.175,1.114),(1.054,1.032,1.023),(1.159,1.064,1.030),
      (1.235,1.117,1.041),(1.346,1.261,1.132)], [1,1.407,1.223,1.099]),
    ("SpikingFormer-2-512 (CIFAR-100)", ["SPS","Enc0.SSA","Enc0.FFN","Enc1.SSA","Enc1.FFN"],
     [(1.222,1.160,1.099),(1.004,1.002,1.001),(1.007,1.004,1.002),
      (1.246,1.145,1.045),(1.234,1.182,1.079)], [1,1.380,1.215,1.086])]
# Inset frame, distance between ticks, tick increment, bar heights (axis units).
INSETS = [
    ((383,111.25,134.8,90.5),34.25,5,[1,11.9,3.3,1.1]),
    ((922.35,111.25,134.8,90.5),37.8,5,[1,10.75,3.6,1.5]),
    ((1265.6,111.25,134.8,87.7),34.7,10,[1,22.6,8.5,3]),
    ((1799,111.25,126.4,85.3),24.3,10,[1,31.3,13.2,5])]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, **style):
    return element(parent,"rect",x=x,y=y,width=w,height=h,**style)


def line(parent, x1, y1, x2, y2, width=1.35, color="ink", **style):
    return element(parent,"line",x1=x1,y1=y1,x2=x2,y2=y2,stroke=PALETTE[color],stroke_width=width,**style)


def label(parent, value, x, y, size=None, anchor="middle", rotation=0, **style):
    if rotation:
        style["transform"] = f"rotate({rotation} {x} {y})"
    node=element(parent,"text",x=x,y=y,font_size=size or LAYOUT["tick_font"],
                 text_anchor=anchor,**style)
    node.text=value
    return node


def bar(parent, x, y, width, bottom, series, fine=False):
    """Intersect regularly spaced 45-degree rules with the bar rectangle."""
    rect(parent,x,y,width,bottom-y,fill=PALETTE[series])
    pitch = LAYOUT["hatch_pitch"] * (2/3 if fine and series != "G8" else 1)
    directions = {"Baseline": (), "G2": (-1,), "G4": (1,), "G8": (-1,1)}
    segments = []
    for slope in directions[series]:
        # At any ordinate v, the rule crosses at x = slope*v + intercept.
        phase = 8.1 if slope == -1 else 9.85
        lo, hi = sorted((-slope*y, -slope*bottom))
        for n in range(ceil((x+lo-phase)/pitch), floor((x+width+hi-phase)/pitch)+1):
            intercept = phase+n*pitch
            start,end = sorted(((x-intercept)/slope,(x+width-intercept)/slope))
            v1,v2 = max(y,start),min(bottom,end)
            if v2 > v1:
                segments.append(f"M{slope*v1+intercept:.3f} {v1:.3f} L{slope*v2+intercept:.3f} {v2:.3f}")
    if segments:
        element(parent,"path",d=" ".join(segments),stroke=PALETTE["ink"],stroke_width=1.68,fill="none")
    rect(parent,x,y,width,bottom-y,fill="none",stroke=PALETTE["ink"],stroke_width=.90)


def inset(parent, index):
    g=group(parent,f"group-overhead-{index+1}")
    (x,y,w,h),spacing,step,values=INSETS[index]
    b=y+h
    rect(g,x,y,w,h,fill=PALETTE["paper"])
    for j in range(int(h/spacing)+1):
        yy=b-spacing*j
        line(g,x-5.8,yy,x,yy)
        label(g,str(step*j),x-10.9,yy+7.6,anchor="end")
    centers=[x+w*(.111+j*.2593) for j in range(4)]
    for cx,s,v,t in zip(centers,SERIES,values,"B248"):
        bw=w*.134
        bar(g,cx-bw/2,b-spacing*v/step,bw,b,s)
        line(g,cx,b,cx,b+5.8)
        label(g,t,cx,b+23.3)
    line(g,x,b-spacing/step,x+w,b-spacing/step,.88,"reference",stroke_dasharray="3.5 2")
    rect(g,x,y,w,h,fill="none",stroke=PALETTE["ink"],stroke_width=1.0)
    cx=x+w/2
    label(g,"O",cx-6,y-4.8,20.18,font_style="italic")
    label(g,"G",cx+7.5,y-2.0,14.2,font_style="italic")


def panel(root, index, lower):
    title,names,throughput,events=MODELS[index]
    letter=chr(ord("a")+index+4*lower)
    g=group(root,"panel-"+letter)
    x=LAYOUT["origins"][index]
    w=LAYOUT["width"]
    top,bottom=LAYOUT["lower" if lower else "top"]
    scale,base=(491.2,.95) if lower else (561.5,.9)
    def ordinate(value):
        return bottom-(value-base)*scale
    label(g,f"({letter})",x-50.6,top-20,21.9,"start",font_weight="bold")
    if not lower:
        label(g,title,x+w/2+(8 if index==3 else 0),81.0,26.9)
    ticks=[1+i*.1 for i in range(5)] if lower else [.9+i*.1 for i in range(5)]
    axes=group(g,"scale-"+letter)
    for val in ticks:
        y=ordinate(val)
        line(axes,x,y,x+w,y,.70,"grid",stroke_dasharray="2.6 1.5")
        line(axes,x-5.9,y,x,y)
        if index==0:
            label(axes,f"{val:.1f}",x-11.2,y+7.15,anchor="end")
    if index==0:
        label(axes,"Event Reduction" if lower else "Throughput Speedup",39.9,
              (top+bottom)/2+1,25.2,rotation=-90)
    for j,name in enumerate(SERIES if lower else names):
        data=group(g,f"bars-{letter}-{j+1}")
        if lower:
            cx=x+50.0+j*LAYOUT["event_step"]
            bw=LAYOUT["event_width"]
            bar(data,cx-bw/2,ordinate(events[j]),bw,bottom,name)
            label(data,name,cx,bottom+27.25)
        else:
            cx=x+46.35+j*LAYOUT["block_step"]
            bw=LAYOUT["block_width"]
            for k,ratio in enumerate(throughput[j]):
                bar(data,cx+(k-1.5)*bw,ordinate(ratio),bw,bottom,SERIES[k+1],True)
            label(data,name,cx-1.4,bottom+25.7,anchor="end",rotation=-25)
        line(data,cx,bottom,cx,bottom+5.9)
    line(g,x,ordinate(1),x+w,ordinate(1),1.58,"reference",stroke_dasharray="6 3")
    line(g,x,top,x,bottom)
    line(g,x-.65,bottom,x+w,bottom)
    if not lower:
        inset(g,index)


def main():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}",attrib={"font-family":FONTS["sans"]})
    rect(root,0,0,w,h,fill=PALETTE["paper"])
    for i in range(len(MODELS)):
        panel(root,i,False)
        panel(root,i,True)
    legend=group(root,"legend")
    for x,s in zip((764.2,977.2,1123.5,1269.7),SERIES):
        bar(legend,x,21.3,47.1,49.9,s)
        label(legend,s,x+66.2,43.0,23.55,"start")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
