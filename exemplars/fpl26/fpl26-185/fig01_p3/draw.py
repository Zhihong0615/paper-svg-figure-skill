"""Draw the Agilex-5 dual dot-product datapath in reference-image coordinates."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#000000", paper="#ffffff", register="#efefef", reduction="#ededed",
               arithmetic="#e99999", mux="#bad6ed", upper="#cc0000", lower="#1154cc",
               operand="#674da7")
FONTS = {"diagram": "Liberation Sans"}
LAYOUT = {
    "canvas": (1065, 379), "frame": (168.5, 29.8, 800, 321.9),
    "multiplier_centers": (386.5, 417, 448.5, 480.5, 511.8, 543.9, 576.4, 611.4, 644.2, 676.7),
    # dot center, converter center, input register top, two operand heights, accumulator
    "lanes": [
        ((435, 171), (603, 171.6), 139.3, (148.8, 193), (811.8, 171.3), "upper"),
        ((435.4, 281.9), (603, 282.2), 249.8, (261.9, 303.3), (777.9, 280), "lower"),
    ],
}

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})

def group(parent, name):
    return element(parent, "g", id=name)

def rect(g, x, y, w, h, fill, sw=2.8, radius=0):
    return element(g, "rect", x=x, y=y, width=w, height=h, rx=radius,
                   fill=PALETTE[fill], stroke=PALETTE["ink"] if sw else "none", stroke_width=sw)

def points(g, coords, color="ink", sw=2.8, fill=None):
    return element(g, "polygon" if fill else "polyline",
                   points=" ".join(f"{x:g},{y:g}" for x, y in coords),
                   stroke=PALETTE[color] if sw else "none", stroke_width=sw,
                   fill=PALETTE[fill] if fill else "none")

def arrow(g, x, y, tip, end_y=None, color="ink"):
    ey = y if end_y is None else end_y
    points(g, [(x,y),(tip-12,ey)],color)
    points(g, [(tip-18,ey-7),(tip,ey),(tip-18,ey+7)],sw=0,fill=color)

def label(g, x, baseline, value, size, color="ink"):
    element(g, "text", x=x, y=baseline, font_family=FONTS["diagram"], font_weight="bold",
            text_anchor="middle", font_size=size, fill=PALETTE[color]).text=value

def register(g, x, y, w=49, h=29, vertical=False):
    rect(g,x,y,w,h,"register")
    notch = ([(x,y+h),(x+w/2,y+h-14),(x+w,y+h)] if vertical else
             [(x,y),(x+13.5,y+h/2),(x,y+h)])
    points(g,notch)

def ellipse(g,x,y,rx,ry,sw):
    element(g,"ellipse",cx=x,cy=y,rx=rx,ry=ry,fill=PALETTE["arithmetic"],stroke=PALETTE["ink"],stroke_width=sw)

def operand_feed(root):
    g=group(root,"operand-distribution")
    points(g,[(219,78),(219,151.4)],"operand")
    points(g,[(205,291),(206,151.4),(238,151.4),(238,326)],"operand")
    points(g,[(105.7,77.8),(307.2,77.8),(307.2,261.9),(334,261.9)])
    points(g,[(137.8,86.2),(147.7,69.5)])
    points(g,[(307,148.8),(333,148.8)])
    register(g,285.4,97.1,48.9)
    for i,(y1,y2,ym,out_y) in enumerate([(158.4,194.6,160.2,192),(276.1,312.3,272.6,303.3)]):
        bank=group(g,f"reuse-bank-{i+1}")
        points(bank,[(228,y1+14.5),(275,y1+14.5)])
        points(bank,[(261,y2+14.5),(275,y2+14.5)])
        points(bank,[(295,out_y),(334,out_y)])
        register(bank,180.4,y1)
        register(bank,212.8,y2)
        points(bank,[(274.1,ym),(295.1,ym+11.4),(295.1,ym+50.8),(274.1,ym+62)],fill="mux")
    for y,s in [(112,"Vector +"),(143.2,"Shared Exp"),(174.3,"(88b)")]:
        label(g,90.8,y,s,26.25 if s == "Vector +" else 26)

def expansion(root):
    g=group(root,"dot-product-expansion")
    for start,end in [((365,113),(418,145)),((698.5,113.4),(449,141.5))]:
        points(g,[start,end],sw=1.6).set("stroke-dasharray","6.6 4.8")
    rect(g,364.1,42.6,334.5,70.5,"paper")
    for x in LAYOUT["multiplier_centers"]:
        ellipse(g,x,63,13.15,13,1.9)
        for sign in (1,-1):
            points(g,[(x-6.6,63-sign*6.6),(x+6.6,63+sign*6.6)],sw=4.7)
    rect(g,372.9,82.2,317.5,19.9,"reduction",1.65)
    label(g,531.7,99.8,"+",23)

def feedback(root):
    g=group(root,"accumulator-routing")
    for color,top,ret,roof,mx,my,cx,cy in [
            ("upper",790.4,942.3,97.5,770.5,112.9,811.8,171.3),
            ("lower",748,918.3,210.2,736.8,218.1,777.9,280)]:
        route=group(g,f"{color}-chain")
        points(route,[(top,29),(top,my)],color)
        points(route,[(ret,351),(ret,roof),(mx+65.8,roof-(1 if color=="upper" else 0)),
                      (mx+65.8,my)],color)
        points(route,[(cx,my+26),(cx,cy)],color)
        points(route,[(mx,my),(mx+82,my),(mx+67.4,my+27),(mx+14.5,my+27)],fill="mux")
        for x,y in [(top,28.6 if color=="upper" else 29.4),(ret,351.5)]:
            rect(route,x-8.4,y-8.3,16.8,16.6,color,0,1.6)
    register(g,765.6,43.6)
    register(g,723.9,78.1)

def draw_lane(root, config):
    (dx,dy),(fx,fy),top,(a,b),(ax,ay),color=config
    lane=group(root,f"{color}-datapath")
    lower=color=="lower"
    for start,end,y in [(362,406,a),(362,406,b),(dx+35,505,dy),(534,567,fy),(638,672,fy)]:
        arrow(lane,start,y,end)
    arrow(lane,702,279.75 if lower else 171.6,ax-25,ay)
    arrow(lane,ax+24,ay,874,end_y=ay,color=color)
    arrow(lane,903,ay,1026,end_y=ay,color=color)
    points(lane,[(983.6,ay+8.3),(993.1,ay-8.3)],color)
    label(lane,1013.5,261.5 if lower else 155.5,"FP32",27.25,color)
    register(lane,333.4 if lower else 333,top,29,64.6,True)
    for x in (505.2 if lower else 504.6,673 if lower else 672.6):
        register(lane,x,250.4 if lower else 139.3,29,64.6,True)
    register(lane,874.7,ay-32.1,29,64.6,True)
    ellipse(lane,dx,dy,35.3,35.3,2.8)
    label(lane,433.5,290 if lower else 176.5,"Dot10",20.5)
    ellipse(lane,fx,fy,35.4,35.2,2)
    for delta,s in [(-15,"FXP"),(4.7,"to"),(24,"FP32")]:
        label(lane,fx,fy+delta,s,16.5)
    ellipse(lane,ax,ay,24.9,23.6,2.2)
    points(lane,[(ax-15.6,ay),(ax+15.6,ay)],sw=7.6).set("stroke-linecap","round")
    points(lane,[(ax,ay-14.9),(ax,ay+14.9)],sw=7.6).set("stroke-linecap","round")

def main():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}",attrib={"stroke-linejoin":"round"})
    rect(root,0,0,w,h,"paper",0)
    rect(group(root,"dsp-enclosure"),*LAYOUT["frame"],"paper",2.9,21)
    operand_feed(root)
    expansion(root)
    feedback(root)
    for config in LAYOUT["lanes"]:
        draw_lane(root,config)
    ET.indent(root,space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    main()
