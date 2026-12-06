"""Recreate the NetCilk hierarchy diagram with editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", fabric="#B7C7B4", local="#D5E8D4")
FONTS = dict(family="Liberation Sans", body=28.6, task=23.8, region=26.2)
LAYOUT = dict(canvas=(969, 809), fabric=(20.22, 22.12, 282.42, 787.14),
              inter_box=(32.18, 34.04, 210.90, 669.28),
              panel_left=306.23, network_x=(350.32, 517.57), queue_left=591.03)

# Coordinates are in page pixels. The two instances have slightly different spacing.
PANELS = [
    dict(name="1", frame=(22.13, 947.33, 355.8), shade=(318.18,32.93,666.12,343.88),
         net_top=66.17, net_label=126, region=(482.4,295), footer=309,
         queue_right=744.60, rows=[(62.66,51.65,800.11,92,100.0,82.2),
                                    (195.35,184.4,800.11,224,232.65,214.8)]),
    dict(name="n", frame=(454.7, 946.75,787.17), shade=(315.76,466.45,668.6,772.88),
         net_top=496.15, net_label=557, region=(485,726), footer=738,
         queue_right=749.4, rows=[(496.15,485.12,800.11,526,533.56,515.4),
                                   (628.94,617.86,800.75,657,666.3,648.3)]),
]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def rect(parent, bounds, fill, stroke=0):
    x,y,r,b = bounds
    attrs = dict(x=x, y=y, width=r-x, height=b-y, fill=PALETTE[fill])
    if stroke:
        attrs.update(stroke=PALETTE["ink"], stroke_width=stroke)
    return node(parent, "rect", **attrs)


def label(parent, x, y, words, size=None, weight="normal", style="normal", **attrs):
    el = node(parent, "text", x=x, y=y, font_size=size or FONTS["body"],
              font_weight=weight, font_style=style, text_anchor="middle", **attrs)
    el.text = words
    return el


def arrow(parent, start, end, y, head=20.4, half=10.2, width=2.4, both=False, rise=0):
    """A straight shaft with editable triangular heads. Rise is the endpoint offset."""
    direction = 1 if end > start else -1
    node(parent, "line", x1=start+direction*(head/2 if both else 0), y1=y,
         x2=end-direction*head/2, y2=y+rise, stroke=PALETTE["ink"], stroke_width=width)
    def tip(x, cy, sign):
        base=x-sign*head
        node(parent,"polygon",points=f"{x},{cy} {base},{cy-half} {base},{cy+half}")
    tip(end,y+rise,direction)
    if both:
        tip(start,y,-direction)


def draw_fabric(svg):
    g=group(svg,"inter-fpga-fabric")
    rect(g,LAYOUT["fabric"],"fabric")
    rect(g,LAYOUT["inter_box"],"paper",2.4)
    for y,words,bold in [(309,"Inter-FPGA",False),(343,"Network",False),
                          (378,"Higher",True),(412,"Latency",True)]:
        label(g,120.4,y,words,weight="bold" if bold else "normal")
    heading=label(g,151.5,700.1,None,weight="bold")
    heading.text="Latency-"
    node(heading,"tspan",font_size=FONTS["region"]).text="Insensitive"
    label(g,151.5,734,"Region",FONTS["region"])
    label(g,151.5,769,"New NetCilk",FONTS["region"],style="italic")
    txt=label(g,0,0,None,FONTS["body"],transform="translate(269.1 379.7) rotate(-90)")
    node(txt,"tspan",font_weight="bold").text="High Bandwidth"
    node(txt,"tspan").text=" Connections"


def draw_panel(svg, p):
    g=group(svg,"fpga-"+p["name"])
    y,right,bottom=p["frame"]
    rect(g,(LAYOUT["panel_left"],y,right,bottom),"paper",2.4)
    rect(g,p["shade"],"local")
    net=group(g,"local-network-"+p["name"])
    l,r=LAYOUT["network_x"]
    top=p["net_top"]
    rect(net,(l,top,r,top+201.35),"paper",4.8)
    for dy,words,weight in [(0,"Local","normal"),(33,"Network","normal"),
                             (69,"Lower","bold"),(102,"Latency","bold")]:
        baseline=p["net_label"]+dy+int(p["name"]=="n" and words in ("Network","Latency"))
        label(net,433.7,baseline,words,weight=weight)
    for i,(qy,py,px,baseline,cy,ay) in enumerate(p["rows"],1):
        row=group(g,f"fpga-{p['name']}-task-lane-{i}")
        ql,qr=LAYOUT["queue_left"],p["queue_right"]
        rect(row,(ql,qy,qr,qy+72.05),"paper",3.6)
        rect(row,(px,py,px+130.5,py+94.25),"paper",3.6)
        for x,second in [((ql+qr)/2-0.5,"Queue"),(866.4,"PE")]:
            label(row,x,baseline,"Task",FONTS["task"])
            label(row,x,baseline+(35 if p["name"]=="1" and i==2 else 36),second,FONTS["task"])
        arrow(row,r+1.2,ql-1,cy,both=True)
        arrow(row,qr,px,ay)
        arrow(row,px,qr+1.5,ay+35.8)
    x,base=p["region"]
    label(g,x,base,"Latency-insensitive",FONTS["region"],"bold")
    label(g,x,base+36,"Region",FONTS["region"])
    label(g,797.4,p["footer"]-0.4,"FPGA "+p["name"],weight="bold")
    label(g,797.7,p["footer"]+36,"Modified HardCilk",style="italic")


def main():
    w,h=LAYOUT["canvas"]
    svg=ET.Element("svg",dict(xmlns="http://www.w3.org/2000/svg",width=str(w),
                              height=str(h),viewBox=f"0 0 {w} {h}"))
    svg.set("font-family",FONTS["family"])
    rect(svg,(0,0,w,h),"paper")
    draw_fabric(svg)
    for panel in PANELS:
        draw_panel(svg,panel)
    links=group(svg,"inter-fpga-links")
    arrow(links,210.75,349.5,166.9,26,13.45,4.8,True)
    arrow(links,210.75,349.5,597.9,26,13.45,4.8,True,-0.75)
    dots=group(svg,"omitted-fpgas")
    for i in range(4):
        y=367.56+i*21.43
        rect(dots,(596.3,y,603.45,y+7.2),"ink")
    ET.indent(svg)
    Path(__file__).with_name("replica.svg").write_bytes(ET.tostring(svg,encoding="utf-8"))


if __name__=="__main__":
    main()
