"""Draw the TAPAS datacenter floor plan in SVG user units (reference pixels)."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import atan2, degrees, hypot

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "spacer": "#bababa",
    "cool": "#80a3f9", "cold_aisle": "#c3d4f2", "hot_aisle": "#f2c8b3",
    "hotspot": "#b30226", "flow": "#0000ff", "exhaust": "#750000", "shaft_mid": "#3e0077",
    "violet": "#8e00ff", "scale_hot": "#b71a39", "scale_mid": "#dedad8",
    "scale_cold": "#4254c3",
}
FONTS = {"label": "DejaVu Sans", "body_size": 20.5, "tick_size": 22.25}
LAYOUT = {
    "canvas": (1040, 707), "room": (72.85, 26.3, 767.4, 634.35),
    "rack_width": 34.35, "outline": 2.25,
    "supply_x": (83, 196.2, 309.2, 422.4, 535.5, 648.6, 758.5),
    "legend": (872.75, 28.7, 51.2, 632.25),
}
# Each rack is described by its left edge and the x of its first fan arrow.
BANK_A = tuple(zip((74,136.1,197.9,263.05,321.85,385.45,574.2,640.95,700.15,764.95),
                   (82.8,148,206.3,275,333.3,395.1,583.8,652.4,710.8,776)))
BANK_B = tuple(zip((104.8,169.9,230.15,291.95,480.75,542.55,609.1,665.4,728.55,806.85),
                   (117.2,182.4,240.8,302.25,491.1,553,618.2,676.45,738.3,817.1)))


def staggered(first, ninth=None, upper=False):
    slots = list(BANK_B)
    slots[0] = first
    if ninth:
        slots[8] = ninth
    if upper:
        slots[1] = (slots[1][0], 179.1)
    return slots


# Row boundaries, rack positions, and sampled color classes in physical order.
ROWS = [
    (52.65,78.6,BANK_A,"CCCCLCLLLL"),
    (128.85,154.35,BANK_B,"CWCCLLLLWL"),
    (200.45,226.4,BANK_A,"CLLLLLLLLW"),
    (275.5,301.4,staggered((101.5,113.7),(739.8,748.5)),"CCCCLLLCCL"),
    (378.15,404.05,staggered((102.95,113.7),(728.55,741.7),True),"CCCCCLLLLW"),
    (455.05,480.9,BANK_A,"CLLLLLWLWL"),
    (533.35,559.2,staggered((101.5,113.7),(728.55,741.7),True),"CCLCCLLWWW"),
    (609.55,635.5,BANK_A,"CLCLLLWWHW"),
]
CLASSES = dict(C="cool", L="cold_aisle", W="hot_aisle", H="hotspot")


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent,"g",id=name)


def rect(parent, x,y,w,h, fill, **attrs):
    return element(parent,"rect",x=x,y=y,width=w,height=h,fill=PALETTE.get(fill,fill),**attrs)


def label(parent,x,y,value,size=None,rotate=0,fill="ink",anchor="middle"):
    node=element(parent,"text",transform=f"translate({x} {y}) rotate({rotate})",
                 font_family=FONTS["label"],font_size=size or FONTS["body_size"],
                 fill=PALETTE[fill],text_anchor=anchor)
    node.text=value


def gradient(defs,name,stops):
    g=element(defs,"linearGradient",id=name,x1="0%",x2="0%",y1="0%",y2="100%")
    for offset,color in stops:
        element(g,"stop",offset=offset,stop_color=PALETTE[color])


def draw_row(parent,index):
    top,bottom,racks,classes=ROWS[index]
    g=group(parent,f"row-{index+1}")
    edge=dict(stroke=PALETTE["ink"],stroke_width=LAYOUT["outline"],stroke_linejoin="round")
    rect(g,73.4,top,766.5,bottom-top,"spacer",**edge)
    for j,((left,x),code) in enumerate(zip(racks,classes)):
        rack=group(g,f"row-{index+1}-rack-{j+1}")
        rect(rack,left,top+.50,LAYOUT["rack_width"],bottom-top-.95,CLASSES[code],**edge)
        up=index%2==0
        cy=(top+bottom)/2
        for k in range(2):
            xx=x+13.7*k
            f=element(rack,"g",transform=f"translate({xx} {cy}) scale(1 {1 if up else -1})")
            fan_type = "fan-exhaust" if up else "fan-intake"
            if j==4 and k==1 and index in (5,7):
                fan_type = "fan-violet"
            element(f,"path",d="M -0.86,7.9 H 0.86 V -2.5 H 3.05 L 0,-8.4 -3.05,-2.5 H -0.86 Z",
                    fill=f"url(#{fan_type})")


def supply(parent,x,y):
    element(parent,"line",x1=x,y1=y,x2=x+36,y2=y,stroke=PALETTE["flow"],
            stroke_width=3.05,stroke_dasharray="3.05 3.05")
    element(parent,"path",d=f"M {x+35.45},{y-7.45} l 13.2,7.45 -13.2,7.45 Z",
            fill=PALETTE["flow"],stroke=PALETTE["flow"],stroke_width=2.35,stroke_linejoin="round")


def leader(parent,start,end):
    x,y=start
    dx,dy=end[0]-x,end[1]-y
    length=hypot(dx,dy)
    g=element(parent,"g",transform=f"translate({x} {y}) rotate({degrees(atan2(dy,dx))})")
    element(g,"path",d=f"M0 0 H{length-3}",stroke="black",stroke_width=1.7)
    element(g,"path",d=f"M{length} 0 l-6.4 -3 v6 Z")


def legend(parent):
    g=group(parent,"temperature-scale")
    x,y,w,h=LAYOUT["legend"]
    rect(g,x,y,w,h,"url(#thermal-scale)",stroke="black",stroke_width=2.2,stroke_linejoin="round")
    for i in range(6):
        ty=y+h*i/5
        element(g,"line",x1=x+w,y1=ty,x2=x+w+9.4,y2=ty,stroke="black",stroke_width=2.15)
        label(g,x+w+20.45,ty+7.85,str(23-i),FONTS["tick_size"],anchor="start")
    title=element(g,"text",transform="translate(999.4 0) rotate(90) scale(.98 1)",
                  font_family=FONTS["label"],font_size=27.8)
    for y,word in [(135.7,"Median "), (243,"inlet "), (312.5,"temperature "), (493.1,"(°C)")]:
        element(title,"tspan",x=y/.98,y=0).text=word


def build():
    w,h=LAYOUT["canvas"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    defs=element(svg,"defs")
    gradient(defs,"thermal-scale",[(0,"scale_hot"),(.478,"scale_mid"),(1,"scale_cold")])
    gradient(defs,"fan-exhaust",[(0,"exhaust"),(.32,"exhaust"),(.35,"shaft_mid"),(1,"flow")])
    for name, color in [("fan-intake","flow"), ("fan-violet","violet")]:
        gradient(defs,name,[(0,color),(.32,color),(.36,"shaft_mid"),(1,color)])
    rect(svg,0,0,w,h,"paper")
    room=group(svg,"datacenter")
    rect(room,*LAYOUT["room"],"hot_aisle")
    for i in range(len(ROWS)//2):
        g=group(room,f"cold-aisle-{i+1}")
        y0,y1=ROWS[2*i][1],ROWS[2*i+1][0]
        mid=(y0+y1)/2
        rect(g,72.85,y0,767.4,y1-y0,"cold_aisle")
        for j,x in enumerate(LAYOUT["supply_x"]):
            if i or j!=3:
                supply(g,x,mid-.65)
        rect(g,46.95,y0-1,27.5,y1-y0+2.1,"ink",rx=1.2)
        label(g,68,mid-.5,"AHU",20.75,-90,"paper")
        draw_row(g,2*i)
        draw_row(g,2*i+1)
    g=group(svg,"annotations")
    label(g,456.65,110.9,"Cold aisle")
    label(g,456.4,186.9,"Hot aisle",20.75)
    label(g,35.1,341.2,"Rows",20.5,-90)
    label(g,455.7,686.1,"Racks in row",20.85)
    for start,end in [((40.4,329.2),(85,287.3)),((39.2,352.5),(86.9,394)),
                      ((402.8,666.6),(338.5,628.4)),((423.3,666.4),(400.9,624.4)),
                      ((503.9,667.4),(591.3,626.1))]:
        leader(g,start,end)
    legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    build()
