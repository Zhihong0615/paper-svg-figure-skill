"""Draw the HardCilk Fibonacci instance with editable SVG geometry and type."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#000000", paper="#FFFFFF", scheduler="#D5E8D4",
               scheduler_edge="#82B266", notifier="#DAE8FB", notifier_edge="#6C8EBE")
FONTS = dict(family="Liberation Sans", node=24.35, link=20.3)
LAYOUT = dict(width=980, height=543, border=4.1, wire=2.04,
              head_length=17, head_half_width=8.7, stack_offset=10.2)

# Each label row holds its text and baseline. Asterisks delimit bold task names.
# Boxes use the centerline of their stroke.
MODULES = [
    ("scheduler-sum", (22.32,30.9,123.81,218.16), "scheduler", [("Scheduler",134),("*sum*",165)]),
    ("scheduler-fib", (22.32,289.57,123.81,218.16), "scheduler", [("Scheduler",392),("*fib*",423)]),
    ("notifier", (328.8,67.37,221.17,81.19), "notifier", [("*sum* Argument",102),("Notifier",132)]),
    ("pe-sum", (336.91,197.27,93.29,64.96), "stack", [("*sum*",224),("PEs",253.7)]),
    ("pe-fib", (458.62,280.5,93.35,64.95), "stack", [("*fib*",307),("PEs",336.7)]),
    ("allocator", (395.74,400.2,217.12,81.16), "plain", [("*sum* Closure",435),("Allocator",465)]),
    ("memory", (833.03,34.91,124.83,476.93), "plain", [("Memory",268),("Hierarchy",299)]),
]

# Tail, tip, whether to include a tail arrowhead, and (x, baseline, text) rows.
LINKS = [
    ("offload-sum",(148.5,44.15),(832.6,44.15),True, [(473.8,35,"Offloading *sum* tasks from BRAM")]),
    ("ready-sum",(328,109),(149.7,109.2),False, [(244.6,98,"Ready *sum* tasks"),(244.4,128,"to scheduler")]),
    ("manage-closures",(551.6,109),(830.8,109),True, [(684.8,100,"Manage in-memory"),(684.8,130,"closures")]),
    ("schedule-sum",(148,228.25),(327.4,228.8),False, [(242.4,250,"*sum* tasks")]),
    ("return-sum",(374.5,186.5),(373.4,151.3),False, [(273,179,"Argument Address")]),
    ("return-fib",(506.1,269),(506.3,151.6),False, [(595.5,195,"Argument Address")]),
    ("access-sum",(433.6,230.7),(830.8,230.7),True, [(689,248,"Access task data")]),
    ("schedule-fib",(149.5,313.1),(449.3,312.4),True, [(236.3,331,"*fib* tasks")]),
    ("access-fib",(553.2,311.9),(830.8,311.9),True, [(687,333,"Access task data")]),
    ("allocate",(505.2,399.3),(506.25,346.5),False, [(364,368,"Pre-allocated"),(364,392,"empty closure addresses")]),
    ("fetch-address",(614.5,441.8),(834,440.9),True, [(724.7,433,"Fetch pre-allocated"),(727.4,463,"addresses")]),
    ("offload-fib",(147.9,496.1),(830.7,496.8),True, [(459.8,518,"Offloading *fib* tasks from BRAM")]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def label(parent, x, y, content, size):
    node = element(parent, "text", x=x, y=y+0.1, font_family=FONTS["family"],
                   font_size=size, text_anchor="middle")
    node.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    for i, run in enumerate(content.split("*")):
        if run:
            element(node, "tspan", font_weight="bold" if i % 2 else "normal").text = run


def module(parent, name, bounds, kind, rows):
    group = element(parent, "g", id=name)
    x,y,w,h = bounds
    fill = PALETTE.get(kind, PALETTE["paper"])
    edge = PALETTE.get(kind+"_edge", PALETTE["ink"])
    for offset in ([LAYOUT["stack_offset"], 0] if kind=="stack" else [0]):
        element(group, "rect", x=x-offset, y=y-offset, width=w, height=h,
                fill=fill, stroke=edge, stroke_width=LAYOUT["border"])
    for content, baseline in rows:
        label(group, x+w/2 + (1.5 if name == "memory" else 0), baseline, content, FONTS["node"])


def connection(parent, name, start, end, two_way, rows):
    group = element(parent, "g", id=name)
    dx,dy = end[0]-start[0], end[1]-start[1]
    length = hypot(dx,dy)
    ux,uy = dx/length,dy/length
    def head(tip, sign):
        x,y = tip
        bx,by = x-sign*ux*LAYOUT["head_length"], y-sign*uy*LAYOUT["head_length"]
        vx,vy = -uy*LAYOUT["head_half_width"], ux*LAYOUT["head_half_width"]
        element(group, "polygon", points=f"{x},{y} {bx+vx},{by+vy} {bx-vx},{by-vy}")
        return bx,by
    a = head(start,-1) if two_way else start
    b = head(end,1)
    element(group,"line",x1=a[0],y1=a[1],x2=b[0],y2=b[1],
            stroke=PALETTE["ink"],stroke_width=LAYOUT["wire"])
    for x,y,content in rows:
        label(group,x,y,content,FONTS["link"])


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg,"title").text = "HardCilk instantiation for the Fibonacci example"
    element(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    links = element(svg,"g",id="connections")
    for spec in LINKS:
        connection(links,*spec)
    nodes = element(svg,"g",id="modules")
    for spec in MODULES:
        module(nodes,*spec)
    # Avoid inserting formatting whitespace into text spans.
    Path(__file__).with_name("replica.svg").write_bytes(ET.tostring(svg,encoding="utf-8"))


if __name__ == "__main__":
    main()
