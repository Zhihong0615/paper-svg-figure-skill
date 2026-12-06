"""Draw NetCilk's execution-tree example in editable SVG user-space pixels."""
from math import atan2, copysign, degrees, hypot, sqrt
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "muted": "#333333",
    # Task identity maps to (fill, outline).
    "T0": ("#f8cecc", "#b75350"), "T1": ("#dae8fb", "#6c8ebe"),
    "T2": ("#d5e8d4", "#82b266"), "T3": ("#fff1cc", "#d6b555"),
    "T4": ("#e1d5e7", "#9573a5"), "T5": ("#f5f5f5", "#666666"),
    "T": ("#637686", "#304353"),
}
FONTS = {"sans": "Liberation Sans", "size": 23.5}
LAYOUT = {"width": 960, "height": 1055, "stroke": 1.96, "radius": 29.35,
          "queue_width": 234.76, "row_height": 76.3, "pe_width": 78.3,
          "card_size": 58.7, "stream_width": 23.5, "stream_pitch": 31.3}
NODES = {"T0": (474.85, 51), "T1": (368.3, 141), "T2": (573.7, 138.1),
         "T3": (286.15, 231), "T4": (446.55, 231), "T5": (652, 231)}
BRANCHES = [("T0", "T1"), ("T0", "T2"), ("T1", "T3"), ("T1", "T4"), ("T2", "T5")]


def elem(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return elem(parent, "g", id=name)


def label(parent, x, y, value, anchor="middle", color="ink", bold=False):
    elem(parent, "text", x=x, y=y, text_anchor=anchor, fill=PALETTE[color],
         font_weight="bold" if bold else "normal").text = value


def box(parent, x, y, w, h, style=None):
    fill, edge = PALETTE[style] if style else (PALETTE["paper"], PALETTE["ink"])
    return elem(parent, "rect", x=x, y=y, width=w, height=h, fill=fill, stroke=edge,
                stroke_width=LAYOUT["stroke"])


def arrow(parent, start, end, controls=None, dashed=False, concave=False):
    """End the shaft at the head's base. Control points set its final tangent."""
    x, y = end
    u, v = controls[-1] if controls else start
    length = hypot(x-u, y-v)
    dx, dy = (x-u)/length, (y-v)/length
    depth = 12 if concave else 15
    end_xy = f"{x-depth*dx:.2f} {y-depth*dy:.2f}"
    curve = "C " + " ".join(f"{i} {j}" for i, j in controls) if controls else "L"
    elem(parent, "path", d=f"M {start[0]} {start[1]} {curve} {end_xy}", fill="none",
         stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"],
         stroke_dasharray="15.65 15.65" if dashed else "none")
    outline = "0,0 -18,9 -13,0 -18,-9" if concave else "0,0 -16,8.3 -16,-8.3"
    elem(parent, "polygon", points=outline, transform=f"translate({x} {y}) rotate({degrees(atan2(dy,dx))})")


def tree(svg):
    g = group(svg, "execution-tree")
    fill, edge = PALETTE["T"]
    elem(g, "ellipse", cx=479.7, cy=350.25, rx=305.2, ry=35.2, fill=fill, stroke=edge,
         stroke_width=LAYOUT["stroke"])
    label(g, 478.7, 357.1, "Rest of the Execution Tree", color="paper")
    for src, dst in BRANCHES:
        x, y = NODES[src]
        u, v = NODES[dst]
        offset = LAYOUT["radius"] / sqrt(2)
        side = copysign(offset, u-x)
        arrow(g, (x+side, y+offset), (u-side, v-offset), concave=True)
    for task, end in zip(("T3", "T4", "T5"), ((287, 325.8), (446.2, 313.2), (651.9, 322.2))):
        arrow(g, NODES[task], end, concave=True)
    label(g, 409.5, 54, "Root")
    for task, (x, y) in NODES.items():
        node = group(g, "node-" + task)
        fill, edge = PALETTE[task]
        elem(node, "circle", cx=x, cy=y, r=LAYOUT["radius"], fill=fill, stroke=edge,
             stroke_width=LAYOUT["stroke"])
        label(node, x-(1.8 if task=="T0" else 1), y+(7.9 if task=="T2" else 7), task, color="muted" if task=="T5" else "ink")


# Each stage specifies its two resource columns, queue titles and letter position.
PANELS = {
    "a": (60.25, 375.1, 514.65, 638.85, 167, 504, 627, 25, 441),
    "b": (521.87, 836.75, 514.65, 638.85, 640.4, 500, 627, 501.9, 441),
    "c": (60.25, 365.35, 833, 957.27, 178.7, 821, 944, 19.4, 795),
    "d": (520.87, 835.75, 833, 957.27, 642.5, 821, 944, 501.9, 793),
}
# Card upper-left coordinates. Cards appear over the PE frame during execution.
CARDS = {
    "a": [("T0",222.65,523.4), ("T0",418.25,483.3)],
    "b": [("T2",619.8,523.4), ("T1",688.1,524.45), ("T0",879.8,484.3)],
    "c": [("T2",144.4,842.75), ("T1",218.75,842.75), ("T2",222.7,966.05),
          ("T1",410.35,798.35), ("T2",412.25,921.7)],
    "d": [("T",876,798.35), ("T",876,921.7)],
}


def actions(g, stage):
    if stage == "a":
        arrow(g,(252,523.4),(432.9,483.3),[(306,441),(416,438)], dashed=True)
        label(g,290,449,"Execute")
    elif stage == "b":
        arrow(g,(836.8,553.8),(757.6,552.9))
        label(g,796.9,539,"Spawn")
    elif stage == "c":
        arrow(g,(248.1,842.8),(425,798.3),[(301,758),(415,747)], dashed=True)
        arrow(g,(144.4,872),(222.6,995.6),[(7,978),(166,991)], dashed=True,concave=True)
        arrow(g,(252,966),(411.9,936),[(308,938),(361,934)], dashed=True)
        label(g,288.1,766,"Execute")
        label(g,335.2,928.2,"Execute")
        label(g,55.1,940,"Steal")
    else:
        for y in (871.25,995.5):
            arrow(g,(795,y),(756.6,y))
            arrow(g,(793,y),(834.9,y))


def panel(svg, stage):
    qx, px, top, bottom, tx, ty0, ty1, lx, ly = PANELS[stage]
    g = group(svg, "stage-" + stage)
    label(g,lx,ly,f"({stage})","start",bold=True)
    for i, (y, ty) in enumerate(((top,ty0),(bottom,ty1))):
        row = group(g, f"{stage}-queue-and-pe-{i}")
        box(row,qx,y,LAYOUT["queue_width"],LAYOUT["row_height"])
        label(row,tx+(3.9 if stage=="d" and i else 0),ty,f"Task queue {i}")
        py = y + (1 if stage=="b" and i==0 else 0)
        box(row,px,py,LAYOUT["pe_width"],LAYOUT["row_height"])
        pe_center = px + LAYOUT["pe_width"]/2 - {"b": 1.9, "d": 1}.get(stage, 0)
        pe_baseline = y + (44.9 if stage in ("c","d") and i==0 else 46.3 if i==0 else 45.2)
        label(row,pe_center,pe_baseline,f"PE {i}")
        if stage == "d":
            for j in range(6):
                box(row,566.9+j*LAYOUT["stream_pitch"],y+(9.99 if i==0 else 9.26),LAYOUT["stream_width"],
                    LAYOUT["card_size"],"T")
    actions(group(g,"transfers-"+stage),stage)
    size = LAYOUT["card_size"]
    for n, (task,x,y) in enumerate(CARDS[stage]):
        card = group(g, f"{stage}-card-{n}-{task}")
        box(card,x,y,size,size,task)
        text_x = x+size/2 - (1.7 if stage=="b" and task!="T2" else 0)
        text_y = y+37.1 - (0.9 if y<top or bottom-45<y<bottom or (stage=="b" and task=="T1") else 0)
        label(card,text_x,text_y,task,color="paper" if task=="T" else "ink")


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    svg = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg","width":str(w),"height":str(h),
                            "viewBox":f"0 0 {w} {h}", "font-family":FONTS["sans"],
                            "font-size":str(FONTS["size"])})
    elem(svg,"title").text = "Example task-parallel execution"
    elem(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    tree(svg)
    for stage in PANELS:
        panel(svg,stage)
    ET.indent(svg,space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
