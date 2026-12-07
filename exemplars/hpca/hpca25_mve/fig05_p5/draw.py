"""Rebuild the cropped dimension-tree illustration with editable SVG geometry."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "mask": "#f2f2f2",
    "back": "#f8ddff", "front": "#cf89b9", "grid": "#7030a0",
    "outer": "#f3b183", "outer_edge": "#c45a11", "outer_line": "#843b0b",
    "masked_outer": "#fbe5d6", "masked_outer_edge": "#f3b183",
    "middle": "#8eaadc", "middle_edge": "#1e4e79", "middle_text": "#203764",
    "masked_middle": "#dae3f3", "masked_middle_edge": "#9dc3e6",
    "lane": "#a9d18e", "lane_edge": "#548234", "lane_text": "#375722",
    "masked_lane": "#e2f0d9", "dim_brace": "#5b9bd5", "map": "#4471c4",
}
FONTS = {"diagram": "Liberation Sans"}
LAYOUT = {
    "canvas": (855, 371), "crop": (19, 20, 816, 331),
    "planes": [(84.6, 14.5), (107, 36.8)],
    "columns": (0, 61.4, 123), "rows": (0, 59.6, 119.5, 181),
    "values": ("a", "b", "c", "d", "e", "f"),
    # x and width of each internal node, followed by its pair of lane boxes.
    # Each lane box specifies left edge, top edge, width and height.
    "branches": [
        (498, 73, [(401.6,48.8,[(398,225,24.4,65.7),(428,225,26,65.7)]),
                   (472.6,46.8,[(469,227,26.3,65.4),(500.7,227,26.1,65.4)]),
                   (545.5,46.7,[(539.8,225,24.2,65.5),(571,225,24.8,65.5)])]),
        (713.5, 74.7, [(616.4,48.4,[(612.7,225.2,24.4,65.7),(644,227,24.7,65.4)]),
                       (689.2,46.6,[(683.5,227.1,26.2,65.4),(715.1,227.1,26.3,65.4)]),
                       (761.8,46.6,[(758.1,225.2,24.3,65.7),(789.9,225.2,24.4,65.7)])]),
    ],
}


def element(parent, tag, **attributes):
    attrs = {k.replace("_", "-"): str(PALETTE.get(v, v) if k in ("fill", "stroke") else v) for k,v in attributes.items()}
    return ET.SubElement(parent, tag, attrs)


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent,x,y,w,h,fill,stroke="none",radius=0,sw=1.8,**attrs):
    return element(parent,"rect",x=x,y=y,width=w,height=h,rx=radius,fill=fill,
                   stroke=stroke,stroke_width=sw,**attrs)


def path(parent,d,color,sw=1.8,**attrs):
    return element(parent,"path",d=d,stroke=color,stroke_width=sw,fill="none",**attrs)


def label(parent,x,y,string,size=29.75,color="ink",anchor="middle"):
    element(parent,"text",x=x,y=y,font_family=FONTS["diagram"],font_size=size,
            text_anchor=anchor,fill=color).text=string


def arrow(parent,x,y,tx,ty,color):
    length=hypot(tx-x,ty-y)
    ux,uy=(tx-x)/length,(ty-y)/length
    bx,by=tx-11*ux,ty-11*uy
    path(parent,f"M{x} {y} L{bx} {by}",color)
    element(parent,"polygon",points=f"{tx},{ty} {bx-5.6*uy},{by+5.6*ux} {bx+5.6*uy},{by-5.6*ux}",fill=color)


def logical(parent):
    for layer,(x,y) in enumerate(LAYOUT["planes"]):
        g=group(parent,["rear-plane","front-plane"][layer])
        xs,ys=LAYOUT["columns"],LAYOUT["rows"]
        rect(g,x,y,xs[-1],ys[-1],["back","front"][layer],"grid")
        path(g,f"M{x+xs[1]} {y} v{ys[-1]}","grid")
        for dy in ys[1:-1]:
            path(g,f"M{x} {y+dy} h{xs[-1]}","grid")
        if layer:
            for i,v in enumerate(LAYOUT["values"]):
                label(g,x+30+61*(i%2),(79.2,140.1,200.3)[i//2],v,33.5)

    g=group(parent,"dimension-annotations")
    path(g,"M235 28 l5.8 -5.8 -1 -2","outer_line")
    path(g,"M237.7 36.8 Q248.7 36.8 248.7 37.8 V216.8 Q248.7 217.8 237.7 217.8","dim_brace")
    path(g,"M109 231 Q109 242 110 242 H229 Q230 242 230 231","lane_edge")
    for x,y,s,c in [(338.25,43,"Length=2","outer_line"),(318,122.1,"Dim[1]","middle_text"),
                    (316,157,"Length=3","middle_text"),(302.9,234,"Dim[0]","lane_text"),
                    (302,269,"Length = 2","lane_text")]:
        label(g,x,y,s,color=c)


def physical(parent):
    rect(parent,603.2,-30,220.2,328,"mask","ink",10,1.8,stroke_dasharray="15 5.6 1.8 5.6",stroke_dashoffset=7)
    for i,(cx,w,nodes) in enumerate(LAYOUT["branches"]):
        g=group(parent,["active-subtree","masked-subtree"][i])
        outer=["outer_line","masked_outer_edge"][i]
        edge=["middle_edge","masked_middle_edge"][i]
        rect(g,cx-w/2,-9,w,53.3,["outer","masked_outer"][i],["outer_edge",outer][i],8)
        label(g,cx-2,33.8,f"[{i}]",33.5)
        for j,(x,width,lanes) in enumerate(nodes):
            child=group(g,f"branch-{i}-{j}")
            mid=x+width/2
            arrow(child,cx,45,mid,109.2,outer)
            rect(child,x,109.6,width,48.6,["middle","masked_middle"][i],edge,8)
            if i==0:
                label(child,mid+(-2,-1,0)[j],145.9,f"[{j}]",33.5)
            for k,(lx,ly,lw,lh) in enumerate(lanes):
                center=lx+lw/2
                arrow(child,mid,158.3,center,ly-.6,edge)
                rect(child,lx,ly,lw,lh,["lane","masked_lane"][i],["lane_edge","lane"][i],4)
                if i==0:
                    label(child,center-1,(271.15,273.15,271.15)[j],LAYOUT["values"][2*j+k],33.5)
    g=group(parent,"dimension-extents")
    for x,y,w,h,c,r,phase in [(441,-25.25,330,76.8,"outer_line",9,13.5),(388.8,94.5,214.4,69.2,"middle_edge",12,5.75),
                        (388.8,217.55,72.4,80.4,"lane_edge",10,2.75)]:
        rect(g,x,y,w,h,"none",c,r,1.8,stroke_dasharray="7.45 5.6",stroke_dashoffset=phase)


def captions(parent):
    for x,right in [(83.6,236.8),(374.6,835.7)]:
        path(parent,f"M{x} 287.7 Q{x} 306.5 {x+1.6} 306.5 H{right-1.6} Q{right} 306.5 {right} 287.7","ink",2.8)
    label(parent,157.1,342,"3D Logical Registers",30)
    label(parent,605.37,343.76,"Physical SIMD Register (PR)")
    path(parent,"M311.3 330.9 H371","map",3.2,stroke_dasharray="13 9 3 10")
    path(parent,"M358 323.4 L370.7 330.9 L358 338.4","map",3.2)


def main():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    defs=element(root,"defs")
    clip=element(defs,"clipPath",id="figure-crop")
    rect(clip,*LAYOUT["crop"],"paper")
    rect(root,0,0,w,h,"paper")
    body=element(root,"g",clip_path="url(#figure-crop)")
    logical(group(body,"logical-registers"))
    physical(group(body,"physical-register"))
    captions(group(body,"register-mapping"))
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
