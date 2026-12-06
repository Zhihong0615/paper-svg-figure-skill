"""Draw Figure 5 as editable SVG geometry. Coordinates are in reference pixels."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "panel": "#e6e6e6",
    "init": "#64e6cf", "join": "#be8dec", "logic": "#ededa1",
    "junction": "#56b3e8", "outline": "#676767",
}
FONTS = {"label": "DejaVu Sans", "register": "DejaVu Sans Mono"}
LAYOUT = {
    "width": 943, "height": 933, "stroke": 2.58, "dash": 7.80,
    "init_x": (308.3, 391.6, 706.8, 790.1, 873.3),
    "address_taps": (261.1, 343.6, 432.8),
    "comparison_x": (267.9, 349.2, 439.9),
    "successor_taps": (274.8, 357.3, 446.7),
    "control_taps": (660.0, 742.4, 824.9),
    "result_y": (567.9, 609.2, 650.4),
    "skip_top": (554.1, 595.4, 634.6),
    "panels": (
        ("address-window", 275.6, 145.9, 143.7, 151.2),
        ("completion-window", 674.2, 145.9, 225.5, 151.2),
        ("address-comparators", 223.5, 410.1, 257.7, 144.1),
        ("skip", 605.9, 526.7, 259.6, 164.7),
    ),
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def box(parent, x, y, w, h, color, **attrs):
    return node(parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[color], **attrs)


def label(parent, x, y, value, size, *, centered=False, vertical=False,
          italic=False, bold=False, font="label"):
    attrs = {"transform": f"rotate(-90 {x} {y})"} if vertical else {}
    if italic:
        # Shear about the baseline for consistent italics across renderers.
        attrs["transform"] = f"translate({x} {y}) skewX(-12)"
        x, y = 0, 0
    elem = node(parent, "text", x=x, y=y, stroke="none", fill=PALETTE["ink"],
                font_family=FONTS[font], font_size=size,
                font_weight="bold" if bold else "normal",
                font_style="normal",
                text_anchor="middle" if centered else "start", **attrs)
    elem.text = value


def poly(parent, points, **attrs):
    node(parent, "polyline", points=" ".join(f"{x:.3f},{y:.3f}" for x,y in points),
         fill="none", **attrs)


def wire(parent, points, *, arrow=False, dashed=False):
    """Terminate a routed polyline with the reference's concave arrowhead."""
    points = list(points)
    if arrow:
        x,y = points[-1]
        dx,dy = x-points[-2][0], y-points[-2][1]
        length = math.hypot(dx,dy)
        ux,uy = dx/length,dy/length
        def tip(back, side):
            return x-back*ux-side*uy, y-back*uy+side*ux
        points[-1] = tip(10,0)
        corners = [(x,y), tip(13.8,5.1), tip(11,0), tip(13.8,-5.1)]
        node(parent, "polygon", points=" ".join(f"{a:.3f},{b:.3f}" for a,b in corners),
             fill=PALETTE["ink"], stroke="none")
    attrs = {"stroke_dasharray": LAYOUT["dash"]} if dashed else {}
    poly(parent, points, **attrs)


def junction(parent, x, y):
    node(parent, "circle", cx=x, cy=y, r=6.05, fill=PALETTE["junction"])


def component(parent, name, x, y, w, h, color, value, size=19.3, vertical=False, font="label"):
    g = group(parent,name)
    box(g,x,y,w,h,color,stroke_linejoin="round")
    cx,cy = x+w/2,y+h/2
    offset = size*.355
    label(g,cx+offset if vertical else cx,cy if vertical else cy+offset,value,size,
          centered=True,vertical=vertical,font=font,bold=value=="!=")


def width_mark(parent, x,y, value, tx,ty):
    poly(parent,[(x-6.5,y+6.5),(x+6.5,y-6.5)],stroke_width=1.05)
    label(parent,tx,ty,str(value),16.5)


def draw():
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(LAYOUT["width"]),
                      height=str(LAYOUT["height"]),viewBox=f'0 0 {LAYOUT["width"]} {LAYOUT["height"]}')
    box(root,0,0,LAYOUT["width"],LAYOUT["height"],"paper")
    diagram = node(root,"g",id="dependency-circuit",stroke=PALETTE["ink"],stroke_width=LAYOUT["stroke"])
    panels = group(diagram,"functional-regions")
    for name,x,y,w,h in LAYOUT["panels"]:
        box(panels,x,y,w,h,"panel",id=name+"-region",rx=6.5,stroke=PALETTE["outline"],
            stroke_width=1.2,stroke_dasharray="1.6 0.8")

    addr = group(diagram,"address-channels")
    wire(addr,[(536,44.4),(536,109.2)],arrow=True)
    wire(addr,[(536,73.05),(234.9,73.05),(234.9,222.9),(293.5,222.9)],arrow=True)
    wire(addr,[(322,221.5),(376.8,221.5)],arrow=True)
    wire(addr,[(405.4,221.5),(432.8,221.5),(432.8,497.0)],arrow=True)
    for x in LAYOUT["address_taps"][:2]:
        wire(addr,[(x,221.5),(x,497.0)],arrow=True)
    wire(addr,[(20.5,787.9),(708,787.9),(708,813.3)],arrow=True)
    wire(addr,[(144.3,787.9),(144.3,442.4),(169.8,442.4)],arrow=True)
    wire(addr,[(198.8,430.4),(446.7,430.4),(446.7,497.0)],arrow=True)
    for x in LAYOUT["successor_taps"][:2]:
        wire(addr,[(x,429.6),(x,497.0)],arrow=True)

    ctrl = group(diagram,"completion-channels")
    wire(ctrl,[(536,139),(536,221.5),(691.9,221.5)],arrow=True,dashed=True)
    for start,end in [(720.5,774.9),(803.9,858.1)]:
        wire(ctrl,[(start,221.5),(end,221.5)],arrow=True)
    wire(ctrl,[(888.4,221.5),(914.3,221.5),(914.3,341.2),(144.4,341.2),
               (144.4,417.1),(169.8,417.1)],arrow=True,dashed=True)
    for x,top in zip(LAYOUT["control_taps"],LAYOUT["skip_top"]):
        wire(ctrl,[(x,221.5),(x,top-2.7)],arrow=True,dashed=True)
        wire(ctrl,[(x,top+32.4),(x,731.4)],arrow=True,dashed=True)
    wire(ctrl,[(742.4,760.6),(742.4,813.3)],arrow=True,dashed=True)
    wire(addr,[(728.6,843),(728.6,882.2)],arrow=True)

    logic = group(diagram,"comparison-and-skip")
    for i,(x,y,s,top) in enumerate(zip(LAYOUT["comparison_x"],LAYOUT["result_y"],
                                        LAYOUT["control_taps"],LAYOUT["skip_top"]),1):
        wire(logic,[(x,538.1),(x,y),(s-19.2,y)],arrow=True)
        component(logic,f"compare-{i}",x-26.2,499.0,52.4,39.1,"logic","!=",22.2)
        gate = group(logic,f"skip-{i}")
        box(gate,s-18.1,top,36.2,32.5,"logic",stroke_linejoin="round")
        for sign in [-1,1]:
            poly(gate,[(s-17.6*sign,top+.7),(s+17.6*sign,top+31.8)])
    for i,x in enumerate(LAYOUT["init_x"],1):
        component(diagram,f"init-{i}",x-13.75,159.5,27.5,123.8,"init","INIT",18.5,True,"register")
    component(diagram,"predecessor",474.1,111.4,123.8,27.5,"paper","PRED MEM")
    component(diagram,"address-join",171.7,368.5,27.5,123.8,"join","JOIN",19.3,True,"register")
    component(diagram,"completion-join",640.7,733.1,205.2,27.4,"join","JOIN",font="register")
    component(diagram,"successor-join",666.6,815.5,123.8,27.5,"join","JOIN",font="register")
    component(diagram,"successor",666.6,884.3,123.8,27.5,"paper","SUCC MEM")

    forks = group(diagram,"forks")
    for x,y in [(536,72),(144.3,787.5)]+[(x,221.5) for x in
            (*LAYOUT["address_taps"][:2],*LAYOUT["control_taps"])]+[(x,429.5) for x in LAYOUT["successor_taps"][:2]]:
        junction(forks,x,y)
    notes = group(diagram,"channel-annotations")
    for x,y,text in [(481.2,37.1,"pred addr"),(544.6,207.2,"done"),(19.1,777.1,"succ addr")]:
        label(notes,x,y,text,22.3)
    for x,y,text in [(281,139,"Delay Generator"),(678.8,139,"Delay Generator"),
                     (488.8,434,"Address"),(488.8,455.1,"Comparators"),(611.4,518.9,"Skip")]:
        label(notes,x,y,text,16.6,italic=True)
    for mark in [(364.2,73,32,345.2,67.1),(246.4,789.1,32,227.1,781.2),
                 (261.1,382.2,32,233.8,381.1),(343.7,382.2,32,316.5,381.1),
                 (431.8,382.2,32,404.4,381.1),(658.7,382.2,0,642.1,381.1),
                 (744.3,382.2,0,727.7,381.1),(824.7,382.2,0,808.2,381.1),
                 (916.4,324.4,0,899.6,322.9)]:
        width_mark(notes,*mark)
    for y in LAYOUT["result_y"]:
        width_mark(notes,550.2,y-1.8,1,539.7,y-6.9)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    draw()
