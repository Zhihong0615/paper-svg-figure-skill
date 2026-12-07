"""Construct the CAIS load/reduction workflow in target-image coordinates."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(ink="#000000", white="#FFFFFF", operation="#DEEBF7",
               decision="#FFF2CC", blue="#5B9BD5")
FONTS = dict(family="Liberation Serif", body=21.25, branch=23.85,
             title=23.82, badge=20)
LAYOUT = dict(width=1067, height=637, outline=3.22, wire=3.85,
              diamond_rx=96.3, diamond_ry=32.4,
              panels={"load": (22.25, 580.45), "reduction": (608.3, 1045.25)},
              top=107.15, bottom=615.15)


def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return el(parent, 'g', id=name)


def label(parent, x, baseline, value, size="body", anchor="middle", bold=False, color="ink"):
    el(parent, "text", x=x, y=baseline, text_anchor=anchor, font_family=FONTS["family"],
       font_size=FONTS[size], font_weight="bold" if bold else "normal",
       fill=PALETTE[color]).text = value


def box(parent, name, edges, rows, color="operation", anchor="middle"):
    """Place action rows using (anchor x, baseline y, text) triples."""
    x, y, right, bottom = edges
    g = group(parent, name)
    radius = (bottom-y)/6
    el(g, "rect", x=x, y=y, width=right-x, height=bottom-y, rx=radius,
       fill=PALETTE[color], stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])
    for text_x, baseline, content in rows:
        label(g, text_x, baseline, content, anchor=anchor)


def decision(parent, name, x, y, content, label_at, color="decision"):
    rx, ry = LAYOUT["diamond_rx"], LAYOUT["diamond_ry"]
    g = group(parent, name)
    points = [(x-rx,y), (x,y-ry), (x+rx,y), (x,y+ry)]
    el(g, "polygon", points=" ".join(f"{a},{b}" for a,b in points),
       fill=PALETTE[color], stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])
    label(g, *label_at, content, "branch")


def arrows(parent, routes):
    g = group(parent, parent.get('id')+"-arrows")
    for route in routes:
        el(g, "polyline", points=" ".join(f"{x},{y}" for x,y in route),
           fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["wire"],
           marker_end="url(#arrowhead)")


def panel(parent, name, title):
    x, right = LAYOUT["panels"][name]
    y, bottom = LAYOUT["top"], LAYOUT["bottom"]
    g = group(parent, name)
    el(g,"rect",x=x,y=y,width=right-x,height=bottom-y,fill="none",
       stroke=PALETTE["blue"],stroke_width=3.15,stroke_dasharray="12 8.85")
    cx = 293.42 if name=="load" else 827.66
    for baseline, content in [(575.92, title[0]),(604.48,title[1])]:
        label(g,cx,baseline,content,"title",bold=True)
    return g


def branch_labels(parent, labels):
    g = group(parent,parent.get("id")+"-conditions")
    for x,y,content in labels:
        label(g,x,y,content,"branch","start")


def load_module(g):
    arrows(g, [
        [(393.5,182),(394,216.8)], [(394.3,276.6),(394.6,296.5)],
        [(394.9,360.8),(395.1,388.3)], [(299,328.5),(284,328.5),(284,149.65),(263,149.65)],
        [(166.7,182),(166.9,216.8)], [(166.9,276.6),(167,296.5)],
        [(167,361),(167.3,388.2)], [(71,149.65),(45.85,149.65),(45.85,511.4),(80.6,511.4)],
        [(489.6,149.65),(559.1,149.65),(559.1,508.3),(535,508.3)]])
    decision(g,"load-packet-type",393.55,149.9,"Packet Type?", (392.86, 158.01))
    decision(g,"load-status",166.65,149.9,"Status?", (166.90, 158.42))
    decision(g,"load-count",167.0,328.85,"Count?", (166.88, 334.26))
    decision(g,"load-result",394.9,328.85,"Result?", (396.21, 334.11))
    box(g,"cached-response",(80.3,217.25,253.65,276.55),
        [(84.94, 239.84, "1. Send Response"),(85.06, 265.39, "2. Increment Count")], anchor="start")
    box(g,"load-lookup",(307.65,217.25,481.15,276.55),
        [(393.84, 241.01, "Check CAM"),(393.84, 266.27, "Lookup Table")])
    box(g,"load-release",(80.8,388.3,253.9,447.95),[(166.79, 425.34, "Release Entry")])
    box(g,"load-forward",(310.2,388.3,480.5,447.55),
        [(314.26, 410.29, "1. Forward to GPU"),(314.07, 435.40, "2. Allocate Entry")], anchor="start")
    box(g,"load-store",(80.7,481.8,254.45,541.25),
        [(84.89, 504.66, "1. Store Request"),(85.08, 530.31, "2. Increment Count")], anchor="start")
    box(g,"load-fill",(272.75,467.15,535.15,549.65),
        [(277.36, 492.15, "1. Status = Load-Ready"),(276.61, 517.66, "2. Send Resp. for Stored Req."),(276.99, 542.70, "3. Store Data")], anchor="start")
    branch_labels(g,[(31.80,127.40,"Load-Wait"),(113.30,203.34,"Load-Ready"),
                     (482.89,139.06,"Response"),(401.40,203.26,"Request"),
                     (288.43,317.19,"Hit"),(175.38,380.95,"nGPU-1"),(403.57,380.84,"Miss")])
    badges=group(g,"load-step-numbers")
    for x,y,n in [(324.3,204.1,1),(321.45,373.65,2),(283.5,453.3,3),
                  (92.9,203.5,4),(91.7,469.5,4),(91.0,375.9,5)]:
        el(badges,"ellipse",cx=x,cy=y,rx=10.65,ry=10.2,fill=PALETTE["blue"])
        label(badges,x,y+6.5,str(n),"badge",bold=True,color="white")


def reduction_module(g):
    arrows(g,[[(724.55,182),(725,217)],[(725.5,276.6),(725.7,298)],
              [(725.6,362),(725.95,389.5)],[(821.7,329.9),(845.6,329.55)],
              [(931.3,359.15),(931.9,386.2)],[(932,450.8),(932.3,475.75)]])
    decision(g,"reduction-packet-type",724.55,149.9,"Packet Type?", (723.92, 158.01))
    decision(g,"reduction-result",725.75,329.95,"Result?", (727.38, 335.55),"white")
    decision(g,"reduction-count",932.0,418.6,"Count?", (931.88, 424.55),"white")
    box(g,"reduction-lookup",(638.8,217.25,812.25,276.55),
        [(723.34, 241.01, "Check CAM"),(723.40, 266.27, "Lookup Table")])
    box(g,"reduction-allocate",(641.25,389.5,811.55,449.25),[(722.59, 428.04, "Allocate Entry")],"white")
    box(g,"reduction-add",(845.85,299.95,1016.25,359.15),
        [(847.99, 323.10, "1. Compute Sum"),(848.11, 348.44, "2. Increment Count")], "white", "start")
    box(g,"reduction-send",(845.85,475.95,1018.65,535.15),
        [(858.95, 499.16, "1. Release Entry"),(858.89, 524.55, "2. Send out Sum")], anchor="start")
    branch_labels(g,[(732.70,203.19,"Request"),(734.76,382.22,"Miss"),(940.41,470.41,"nGPU-1")])


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    defs=el(root,"defs")
    marker=el(defs,"marker",id="arrowhead",markerUnits="userSpaceOnUse",orient="auto",
              markerWidth=12,markerHeight=12,refX=11.5,refY=6)
    el(marker,"path",d="M 0 .35 L 11.5 6 L 0 11.65 Z",fill=PALETTE["ink"])
    el(root,"rect",width=w,height=h,fill=PALETTE["white"])
    load_module(panel(root,"load",("Micro-Function 1:","Load Request Merging")))
    reduction_module(panel(root,"reduction",("Micro-Function 2:","Reduction Request Merging")))
    g=group(root,"dispatch")
    arrows(g,[[(256.3,54.35),(297,54.35)],[(393.35,86.65),(393.5,117.5)],
              [(489.4,54.35),(724.4,54.35),(724.4,117.5)]])
    box(g,"arrival",(82.55,24.7,256.3,84.5),[(170.80, 61.25, "Packet Arrive")],"white")
    decision(g,"access-type",393.45,54.55,"Access Type?", (392.45, 62.20))
    branch_labels(g,[(333.80,102.45,"Load"),(622.06,101.72,"Reduction")])
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
