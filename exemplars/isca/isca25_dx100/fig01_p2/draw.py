"""Draw Figure 1 as editable geometry. Run with Python 3 (standard library)."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "panel": "#f2f2f2", "frame": "#042433",
    "bank": "#042535", "ink": "#000000", "decoder": "#bfbfbf",
    "active": "#1ebeff", "blue": "#0070c0", "orange": "#e97131",
    "violet": "#7030a0", "plum": "#77206e", "green": "#00b050",
    "row": "#4ea72e", "bus": "#ff0000", "route": "#156082",
    "select": "#45b1e0", "none": "none",
}
FONTS = {"serif": "Liberation Serif", "mono": "DejaVu Sans Mono"}
LAYOUT = {
    "canvas": (938, 993),
    "frames": [(22, 22.7, 893.5, 533.2), (22, 566, 893.5, 404.8)],
    "channels": [(37.4, 245.5), (263.2, 471.3)],
    "banks": [(54.5, 306.75), (292.5, 313.76)],
    "array": (648.4, 91.8, 28.8, 28.68, 8, 8),
    "stages": [(48.8, 625.8, 749.9, 162), (48.8, 803.2, 749.9, 148.6)],
}
# The initially interleaved accesses are linked to physical row classes.
ACCESS_COLORS = ["orange", "blue", "orange", "violet", "blue", "violet", "violet"]
STAGE_DATA = [
    dict(order=list(range(7)), slots=[1, 0, 6, 2, 3, 4, 5],
         index_x=279.6, index_step=68.5, index_y=655.8,
         address_x=241, address_step=85.9, address_y=757.1,
         bends=[697.4, 718.4, 700.6, 718.4, 718.4, 716.9, 718.1]),
    dict(order=[1, 4, 0, 2, 3, 5, 6], slots=list(range(7)),
         index_x=293.8, index_step=67.7, index_y=835.8,
         address_x=242.3, address_step=84.9, address_y=918.4,
         bends=[877.1]*7),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(g, x, y, w, h, fill, stroke="none", sw=0):
    return element(g, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[fill],
                   stroke=PALETTE[stroke], stroke_width=sw)


def poly(g, pts, fill="none", stroke="none", sw=0, closed=True):
    return element(g, "polygon" if closed else "polyline",
                   points=" ".join(f"{x:.3f},{y:.3f}" for x, y in pts),
                   fill=PALETTE[fill], stroke=PALETTE[stroke], stroke_width=sw)


def line(g, x1, y1, x2, y2, color="ink", sw=1):
    element(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE[color], stroke_width=sw)


def label(g, x, y, value, size=29.8, font="serif", **style):
    element(g, "text", x=x, y=y, font_family=FONTS[font], font_size=size,
            text_anchor="middle", **style).text = str(value)


def arrow(g, pts, color, sw, head, breadth):
    """A routed shaft ending at the base of a triangular arrowhead."""
    (ax, ay), (x, y) = pts[-2:]
    d = hypot(x-ax, y-ay)
    dx, dy = (x-ax)/d, (y-ay)/d
    bx, by = x-dx*head, y-dy*head
    poly(g, [*pts[:-1], (bx, by)], stroke=color, sw=sw, closed=False)
    poly(g, [(x, y), (bx-dy*breadth/2, by+dx*breadth/2),
             (bx+dy*breadth/2, by-dx*breadth/2)], color)


def bank(g, x, y, w, slope):
    h, rise = 137.6, w*slope
    corners = [(x,y), (x+w,y+rise), (x+w,y+h+rise), (x,y+h)]
    poly(g, corners, "paper")
    for i in range(1, 8):
        t = i/8
        line(g, x+w*t, y+rise*t, x+w*t, y+rise*t+h, sw=1.25)
        line(g, x, y+138*t, x+w, y+138*t+rise, sw=1.25)
    poly(g, corners, stroke="bank", sw=3.5)


def hierarchy(parent):
    g = group(parent, "memory-hierarchy")
    label(g, 259.65, 64, "(a) DDR4 DRAM Organization", 33.1, font_weight="bold")
    for i, (x, end) in enumerate(LAYOUT["channels"]):
        c = group(g, f"channel-{i}")
        rect(c, x, 83.1, end-x, 155.5, "panel", "frame", 1.7)
        label(c, (141.25, 368)[i], 118.1, f"Channel {i}")
        for r in range(2):
            y = 130.7 + r*51.1 - .6*i
            rect(c, x+17.6, y, 168.6, 41.9, "panel", "frame", 2.5)
            label(c, (139,365)[i], 163.1 + 51*r - i*(1-r), f"Rank {r}")
    rect(g,37.4,253.7,433.9,292.4,"panel","frame",1.7)
    arrow(g,[(139.9,226.8),(139.9,250.6)],"ink",9.2,8.4,22.5)
    for i,(x,y) in enumerate(LAYOUT["banks"]):
        b = group(g, f"bank-group-{i*3}")
        bank(b,x+56, (270.76,278.75)[i], (104.65,105)[i], (.575,.573)[i])
        bank(b,x,y,(105.7,104.9)[i],(.57,.575)[i])
        for j in range(3):
            element(b,"circle",cx=x+23.4+10.7*j,cy=y+1.8-7.5*j,r=3.25)
        label(b, 139.1 if i==0 else 376.8,535.1+i,f"Bank Group {i*3}")
    for x in (240.6,253.7,267):
        element(g,"circle",cx=x,cy=399.4,r=3.25)
    label(g,249,313.1,"Bank 0")
    label(g,299,282.2,"Bank 3")
    arrow(g,[(458.7,403.3),(489.8,403.3)],"ink",10,12.4,25.5)


def detail(parent):
    g=group(parent,"dram-bank-detail")
    rect(g,492.5,37.6,408,508.2,"panel","frame",1.7)
    label(g,765.95,73.1,"2D DRAM Array")
    poly(g,[(515.1,118.1),(562.5,92),(562.5,321.4),(515.1,295.2)],"decoder","frame",2.5)
    label(g,0,0,"Row Decoder",transform="translate(548.95 204.6) rotate(-90)")
    a=group(g,"cell-array")
    x,y,w,h,cols,rows=LAYOUT["array"]
    rect(a,x,y+2*h,w*cols,h,"active")
    for j in range(rows+1):
        line(a,x,y+j*h,x+cols*w,y+j*h,sw=1.8)
    for j in range(cols+1):
        line(a,x+j*w,y,x+j*w,y+rows*h,sw=1.8)
    for r,c,color in [(2,3,"blue"),(2,7,"blue"),(4,1,"orange"),(4,4,"orange"),
                      (5,2,"plum"),(5,5,"plum"),(5,7,"plum")]:
        rect(a,x+c*w,y+r*h,w,h,"panel",color,5)
    for i in range(cols):
        rect(a,x+i*w,y+7*h,w,h,"panel","row",5)
        cx=x+(i+.5)*w
        arrow(a,[(cx,111),(cx,347.1)],"bus",1.65,10.2,10.4)
    for i in range(rows):
        cy=105.8+i*28.7
        arrow(g,[(571.6,cy),(639.5,cy)],"select" if i==2 else "ink",5.1,15.2,15.2)
    buf=group(g,"row-buffer-and-column-selector")
    label(buf,571.65,375.1,"Row-Buffer")
    for i in range(cols):
        bx=650.2+i*28.3
        rect(buf,bx,351.3,28.3,31,"active","frame",2.4)
    for i in (3,7):
        rect(buf,650.2+i*28.3,351.3,28.3,31,"paper","blue",5)
    for i,cx in enumerate([667.7,695.9,724,752.7,780.8,809,835.4,865.5]):
        arrow(buf,[(cx,391.9),(cx,421.3)],"blue" if i==3 else "ink",3.5,11.1,11.4)
    poly(buf,[(653.6,426.8),(880,426.8),(845.8,466.7),(687.9,466.7)],"decoder","frame",2.5)
    label(buf,767.6,458,"Col Decoder")
    arrow(buf,[(768.1,470.8),(768.1,497.8)],"blue",3.4,11.4,11.4)
    rect(buf,753.8,501.1,28,31.3,"paper","blue",5)


def stage(parent, i, data):
    g=group(parent, ["incoming-requests","reordered-requests"][i])
    rect(g,*LAYOUT["stages"][i],"panel","frame",1.7)
    iy,ay=data["index_y"],data["address_y"]
    label(g,[126.2,142.5][i],iy+11-i,"B[i]",27.6,"mono")
    label(g,[124.2,133.7][i],(767.1,921.05)[i],"A[B[i]]",27.7,"mono")
    for k,(index,slot,bend) in enumerate(zip(data["order"],data["slots"],data["bends"])):
        ix=data["index_x"]+k*data["index_step"]
        ax=data["address_x"]+slot*data["address_step"]
        rect(g,ix-17.3,iy-17.8,34.6,35.6,"panel","green",5)
        label(g,ix,iy+9,index,26.2,"mono")
        rect(g,ax-17.3,ay-17.8,34.6,35.6,"panel",ACCESS_COLORS[index],5)
        arrow(g,[(ix,iy+17.8),(ix,bend),(ax,bend),(ax,ay-17.8)],"route",3.4,9.7,10)


def draw():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    rect(root,0,0,w,h,"paper")
    a=group(root,"ddr4-organization")
    rect(a,*LAYOUT["frames"][0],"none","frame",3.8)
    hierarchy(a)
    detail(a)
    b=group(root,"access-reordering")
    rect(b,*LAYOUT["frames"][1],"none","frame",3.8)
    label(b,481.75,606,"(b) Reordering Technique",33.1,font_weight="bold")
    for i,data in enumerate(STAGE_DATA):
        stage(b,i,data)
    poly(b,[(821.7,766.7),(837.5,766.7),(837.5,803),(845.6,803),(829.6,818.9),
            (813.6,803),(821.7,803)],"route","frame",2.5)
    label(b,0,0,"Reordering",33.0,font_style="italic",transform="translate(868.4 793.25) rotate(90)")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    draw()
