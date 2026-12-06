"""Draw NetCilk's remote task server. Coordinates are in source-image pixels."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "status": "#B75350",
    "slave": "#82B266", "master": "#9573A5",
    "to_scheduler": "#6C8EBE", "from_scheduler": "#D6B555",
}
FONTS = {"family": "Liberation Sans", "size": 22.28}
LAYOUT = {
    "canvas": (894, 589), "stroke": 3.72, "port_stroke": 5.57,
    "internal_head": (20.8, 20.8), "port_head": (26, 26),
    "boxes": {
        "control-fsm": (74.45, 89.78, 148.48, 86.32),
        "request-generator": (328.78, 87.93, 129.83, 89.1),
        "local-writer": (345.48, 412.5, 222.52, 55.72),
        "local-reader": (345.48, 510.86, 222.52, 55.66),
    },
    "switches": {
        "demux": [(141.25,264.23),(234.13,227.10),(234.13,449.65),(141.25,412.56)],
        "arbiter": [(657.2,225.43),(749.95,262.49),(749.95,410.92),(657.2,448.05)],
    },
    "kill": (413.12,282.73,32.5), "junction": (92,339.37,10.4),
}

# Polyline vertices run from source to arrow tip.
ROUTES = {
    "receive": ("ink", [(91.9,338.4),(141.25,338.4)]),
    "observe-input": ("ink", [(91.25,339.4),(90.55,177.1)]),
    "select-demux": ("ink", [(185.88,176.2),(185.88,246.37)]),
    "generate": ("ink", [(223,133.05),(328.78,132.6)]),
    "new-request": ("ink", [(458.6,132.46),(601.45,132.46),(601.45,281.0),(657.2,281.0)]),
    "suppress-request": ("ink", [(234.13,282.73),(382.45,282.73)]),
    "forward-request": ("ink", [(234.13,336.5),(657.2,336.65)]),
    "remote-tasks": ("ink", [(234.13,393.92),(290.68,394.87),(290.68,440.35),(345.48,440.35)]),
    "local-tasks": ("ink", [(568,538.69),(582.98,538.69),(582.98,392.28),(657.2,392.28)]),
    "scheduler-status": ("status", [(149.54,20.22),(149.54,91)]),
    "network-in": ("slave", [(27.15,339.37),(83.02,339.37)]),
    "network-out": ("master", [(751.8,337.56),(825.3,337.56)]),
    "scheduler-in": ("to_scheduler", [(457.74,469),(457.74,491.35),(38.13,493.23)]),
    "scheduler-out": ("from_scheduler", [(40.15,541.42),(346.8,539.65)]),
}

# Horizontal centers and alphabetic baselines for each editable line.
LABELS = {
    "control-fsm": [(148.75,127,"Control"),(148.75,154.75,"FSM")],
    "request-generator": [(393.7,127,"Request"),(393.7,155,"Generator")],
    "demux": [(187.7,346,"Demux")], "arbiter": [(703.65,344.1,"Arbiter")],
    "kill": [(413.12,289.75,"Kill")],
    "local-writer": [(456.75,448.1,"Local Network Writer")],
    "local-reader": [(456.75,533.1,"Local Network"),(456.75,561,"Reader")],
    "scheduler-status": [(95.85,44.95,"Steal /"),(95.85,73.1,"Serve")],
    "generate": [(274.1,112.15,"Generate")], "select-demux": [(149.7,212,"Select")],
    "new-request": [(533.85,118.95,"New Request")],
    "suppress-request": [(301.7,273.15,"Request")],
    "forward-request": [(508.5,303,"Request"),(511.5,331.2,"Forward")],
    "network-in": [(74.9,378.85,"Inter-FPGA"),(77.35,407,"Slave")],
    "network-out": [(817,285.85,"Inter-FPGA"),(819.5,314.2,"Master")],
    "remote-tasks": [(339,375.05,"Tasks From"),(339,403,"Remote")],
    "local-tasks": [(652.65,500.1,"Tasks From"),(652.65,528,"Local")],
    "scheduler-in": [(184.95,513.1,"To Local Scheduler")],
    "scheduler-out": [(182.9,561.1,"From Local Scheduler")],
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def points(vertices):
    return " ".join(f"{x:.3f},{y:.3f}" for x,y in vertices)


def arrow(group, role, vertices):
    """Size the triangular head in absolute pixels, aligned to the final segment."""
    port = role != "ink"
    length, width = LAYOUT["port_head" if port else "internal_head"]
    stroke = LAYOUT["port_stroke" if port else "stroke"]
    x,y = vertices[-1]
    dx,dy = x-vertices[-2][0], y-vertices[-2][1]
    norm = hypot(dx,dy)
    ux,uy = dx/norm,dy/norm
    bx,by = x-length*ux,y-length*uy
    color = PALETTE[role]
    element(group,"polyline", points=points([*vertices[:-1],(bx+ux,by+uy)]),
            fill="none", stroke=color, stroke_width=stroke)
    element(group,"polygon",points=points([(x,y),(bx-uy*width/2,by+ux*width/2),
                                          (bx+uy*width/2,by-ux*width/2)]),fill=color)


def build():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(root,"title").text = "Remote task server architecture"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    blocks = element(root,"g",id="components",fill=PALETTE["paper"],
                     stroke=PALETTE["ink"],stroke_width=LAYOUT["stroke"])
    for name,(x,y,width,height) in LAYOUT["boxes"].items():
        element(element(blocks,"g",id=name),"rect",x=x,y=y,width=width,height=height)
    for name,vertices in LAYOUT["switches"].items():
        element(element(blocks,"g",id=name),"polygon",points=points(vertices))
    for name in ("kill","junction"):
        x,y,r = LAYOUT[name]
        element(element(blocks,"g",id=name),"circle",cx=x,cy=y,r=r,
                fill=PALETTE["ink" if name=="junction" else "paper"],
                stroke_width=0 if name=="junction" else LAYOUT["stroke"])
    wires = element(root,"g",id="connections")
    for name,(role,vertices) in ROUTES.items():
        arrow(element(wires,"g",id=name),role,vertices)
    labels = element(root,"g",id="labels",text_anchor="middle",fill=PALETTE["ink"],
                     font_family=FONTS["family"],font_size=FONTS["size"])
    for name,lines in LABELS.items():
        group = element(labels,"g",id=f"{name}-label")
        for x,y,caption in lines:
            element(group,"text",x=x,y=y).text = caption
    ET.indent(root)
    return ET.ElementTree(root)


if __name__ == "__main__":
    build().write(Path(__file__).with_name("replica.svg"), encoding="utf-8",xml_declaration=True)
