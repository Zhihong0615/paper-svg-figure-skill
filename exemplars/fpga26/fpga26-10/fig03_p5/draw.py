"""Generate the two assignment graphs of HACE Figure 3 from editable primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000", "condition": "#D40000", "assignment": "#0000FF"}
FONTS = {"label": "DejaVu Sans"}
LAYOUT = {"width": 641, "height": 373, "radius": 23.27, "stroke": 4.37,
          "dash": 4.365, "type_size": 22.65, "head": 9.2, "divider": 283.65}
# Node centers, separately retained because even the shared motifs are offset in print.
PANELS = {
    "original": {"assign": (253.31, 93.80), "or": (45.69, 149.04),
                 "upper-eq": (170.18, 147.58), "and": (112.36, 244.18),
                 "lower-eq": (211.34, 245.71)},
    "equivalent": {"assign": (595.61, 93.97), "or": (314.78, 149.21),
                   "upper-eq": (437.06, 147.75), "and": (381.43, 244.34),
                   "lower-eq": (481.47, 245.20), "upper-index": (545.52, 147.75),
                   "lower-index": (554.71, 245.20)}
}
SYMBOLS = {"assign": "=", "or": "||", "and": "&&", "upper-eq": "==",
           "lower-eq": "==", "upper-index": "[]", "lower-index": "[]"}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, x, y, value, size=None, **attrs):
    item = element(parent, "text", x=x, y=y, font_size=size or LAYOUT["type_size"],
                   text_anchor="middle", **attrs)
    item.text = value
    return item


def line(parent, points, color="ink", width=None, **attrs):
    element(parent, "polyline", points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points),
            fill="none", stroke=PALETTE[color], stroke_width=width or LAYOUT["stroke"], **attrs)


def arrow(parent, points, color="ink", phase=0):
    dash = LAYOUT["dash"]
    style = {"stroke_dasharray": f"{dash} {dash}", "stroke_dashoffset": phase} if color=="condition" else {}
    line(parent, points, color, **style)
    (a,b),(x,y) = points[-2:]
    dx,dy = (x>a)-(x<a), (y>b)-(y<b)
    h = LAYOUT["head"]
    line(parent, [(x-h*dx+h*dy,y-h*dy-h*dx),(x,y),(x-h*dx-h*dy,y-h*dy+h*dx)],color,2.92)


def constant(parent, name, x, y, value, tip):
    g = group(parent, name)
    arrow(g, [(x,y),(x,tip)])
    hw, hh, bevel = 18.0, 12.15, 7.2
    vertices = [(x-hw,y),(x-hw+bevel,y-hh),(x+hw-bevel,y-hh),
                (x+hw,y),(x+hw-bevel,y+hh),(x-hw+bevel,y+hh)]
    element(g, "polygon", points=" ".join(f"{a},{b}" for a,b in vertices),
            fill=PALETTE["paper"], stroke=PALETTE["ink"], stroke_width=.73)
    label(g, x + (0.8 if value != "1" else 0.15),
          round(y + (8.6 if value == "S1" else 7.3)), value)


def panel(root, name, nodes):
    g = group(root, name)
    edges = group(g, name+"-connections")
    ax, ay = nodes["assign"]
    ox, oy = nodes["or"]
    cx, cy = nodes["and"]
    ex, ey = nodes["upper-eq"]
    lx, ly = nodes["lower-eq"]
    original = name=="original"
    upper = nodes.get("upper-index", nodes["upper-eq"])[0]
    lower = nodes.get("lower-index", nodes["lower-eq"])[0]
    mid, low = ey-2.05, cy-.35
    arrow(edges, [(ax,ay),(ax,low),(lower+25.4,low)])
    arrow(edges, [(ax,mid),(upper+25.4,mid)])
    if not original:
        arrow(edges, [(upper,mid),(ex+25.4,mid)])
        arrow(edges, [(lower,ly-1.97),(lx+25.4,ly-1.97)])
    arrow(edges, [(cx,low),(ox,low),(ox,oy+25.6)])
    # The two legs have distinct dash origins at the bend.
    top = ay+.55
    line(edges,[(ox,top-2.18),(ox,oy-25.5)],"condition",
         stroke_dasharray="4.365 4.365", stroke_dashoffset=1.52)
    arrow(edges, [(ox,top),(ax-(25 if original else 26.3),top)],"condition",.22)
    for x,y,tip in [(ex,ey-.35,ox+25.4),(lx,low,cx+25.4)]:
        arrow(edges, [(x,y),(tip,y)], "condition", (tip + (8.95 if x==ex else 3.2) + LAYOUT["dash"] - x) % (2*LAYOUT["dash"]))
    arrow(edges, [(cx+.6,292.6),(cx+.6,cy+25.4)],"condition")
    constant(g,name+"-assigned-state",ax-.25,33.4,"S1",ay-25.2)
    for key,value,tag_y in ([("upper-eq","S0",200.9),("lower-eq","S4",298.5)] if original else
                             [("upper-eq","1",201.1),("upper-index","0",201.1),
                              ("lower-eq","1",298.5),("lower-index","4",298.5)]):
        x,y=nodes[key]
        constant(g,name+"-"+key+"-operand",x,tag_y,value,y+25.45)
    for key,(x,y) in nodes.items():
        n = group(g,name+"-"+key)
        element(n,"circle",cx=x,cy=y,r=LAYOUT["radius"],fill=PALETTE["paper"],
                stroke=PALETTE["assignment" if key=="assign" else "ink"],stroke_width=LAYOUT["stroke"])
        # Baselines follow the typeset rows. Paired equality signs have a
        # slight optical offset within their circular outline.
        baseline = round(y + {"assign":7.1, "or":6.3, "and":6.2,
                              "lower-eq":6.1, "lower-index":6.1}.get(key,6.4))
        if not original and key in ("or", "and"):
            baseline = round(y + 6.65)
        dx = {"assign":.72, "and":-.7, "upper-eq":.54, "lower-eq":.63}.get(key,0)
        label(n,x+dx,baseline,SYMBOLS[key])
    label(g,ox-12.8,121.1,"1" if original else "2")
    cond=label(g,cx-1.6,313,"!Cdata",fill=PALETTE["condition"])
    element(cond,"tspan",font_size=15.5,dy=4.0).text="1"
    label(g,146.2 if original else 451.4,347 if original else 348,
          "a) Original AG" if original else "b) Equivalent AG")


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    root.set("font-family",FONTS["label"])
    element(root,"title").text="Original and equivalent assignment graphs"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    line(root,[(LAYOUT["divider"],20.85),(LAYOUT["divider"],350)],width=2.91,
         stroke_dasharray="2.91 8.73")
    for name,nodes in PANELS.items():
        panel(root,name,nodes)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
