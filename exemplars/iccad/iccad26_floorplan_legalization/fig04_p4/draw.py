"""Draw the six-block construction in the coordinate system of the reference crop."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#000000", paper="#ffffff", block="#f4f5f4",
               muted="#989998", horizontal="#d62728", vertical="#1f77b4")
FONTS = dict(sans="DejaVu Sans", serif="Liberation Serif", math="DejaVu Sans")
LAYOUT = dict(width=1162, height=988, root_y=63.16, level_gap=70.974,
              tree_radius=26.362, stroke=2.257, thin=1.505,
              floor_origin=(374.05, 569.83), floor_size=328.14)

# Each row specifies the node's x position. Child order is left, right.
TREES = {
    "plus": (
        [[("C",267.31)], [("B",142.74),("F",391.88)],
         [("A",77.96),("2",207.52),("D",327.11),("e",456.66)],
         [("n",48.06),("1",137.76),("3",267.31),("E",386.90)],
         [("4",327.11),("5",446.70)]],
        dict(C="BF", B="A2", F="De", A="n1", D="3E", E="45")),
    "minus": (
        [[("E",808.93)], [("A",684.36),("F",933.50)],
         [("w",609.62),("D",759.10),("5",868.73),("s",998.28)],
         [("B",699.31),("4",818.90)], [("1",639.51),("C",759.10)],
         [("2",699.31),("3",818.90)]],
        dict(E="AF", A="wD", F="5s", D="B4", B="1C", C="23"))
}
# Block boxes and boundary centers in units of floor width/8, height/6.
BLOCKS = dict(A=(0,0,2,4), B=(2,0,2,2), C=(4,0,4,2),
              D=(2,2,4,2), E=(0,4,6,2), F=(6,2,2,4))
BOUNDARIES = dict(w=(0,3), e=(8,3), s=(4,6), n=(4,0),
                  **{"1":(2,2),"2":(4,1),"3":(5,2),"4":(3,4),"5":(6,4)})
# Start, two tangent control points and tip for each cubic in the reference layout.
ARCS = [
    ("w5",(385.76,747.64,446.98,815.26,519.01,831.67,601.86,796.86)),
    ("w1",(391.03,727.78,410.93,719.43,428.07,708.16,442.46,693.95)),
    ("15",(467.93,692.83,505.54,733.97,549.94,763.77,601.12,782.21)),
    ("5e",(637.14,782.47,657.03,774.12,674.18,762.85,688.57,748.64)),
    ("12",(473.07,673.08,492.96,664.74,510.11,653.47,524.50,639.26)),
    ("2e",(555.95,627.36,614.20,638.76,659.42,668.59,691.59,716.86)),
    ("s4",(536.16,880.03,531.95,852.47,522.73,827.50,508.50,805.11)),
    ("4n",(494.07,770.80,484.70,705.04,495.96,643.80,527.86,587.08)),
    ("43",(511.24,777.36,537.66,754.76,557.74,728.23,571.49,697.76)),
    ("s3",(546.06,881.76,573.16,823.16,584.74,762.31,580.79,699.22)),
    ("3n",(577.18,661.27,572.97,633.71,563.75,608.74,549.52,586.34)),
]


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return add(parent,"g",id=name,**attrs)


def label(parent, value, x, baseline, size, color="ink", **style):
    attrs = dict(font_family=FONTS["sans"], font_weight="bold", text_anchor="middle")
    attrs.update(style)
    add(parent,"text",x=x,y=baseline,font_size=size,fill=PALETTE[color],**attrs).text=value


def axis_color(key):
    return "horizontal" if key in "125we" else "vertical"


def node(parent, key, center, radius, *, internal=False, dashed=False):
    x,y=center
    color="ink" if internal else axis_color(key)
    style=dict(fill=PALETTE["paper"], stroke=PALETTE[color],
               stroke_width=LAYOUT["thin" if dashed else "stroke"])
    # Begin virtual-leaf dashes at six o'clock, traveling counterclockwise.
    circle=add(parent,"circle",r=radius,transform=f"translate({x} {y}) rotate(90) scale(1 -1)",
               **style)
    if dashed:
        circle.set("stroke-dasharray","5.567 2.407")
    large=internal or (not dashed and key.isalpha())
    label(parent,key,x,y+(6.64 if large else 5.82),24.07 if large else 21.063,color)


def draw_tree(svg,name,rows,children):
    tree=group(svg,"tree-"+name)
    centers={key:(x,LAYOUT["root_y"]+depth*LAYOUT["level_gap"])
             for depth,row in enumerate(rows) for key,x in row}
    branches=group(tree,"branches-"+name,stroke=PALETTE["ink"],stroke_width=LAYOUT["thin"])
    for parent,kids in children.items():
        for key in kids:
            x,y=centers[parent]
            end_x,end_y=centers[key]
            line=add(branches,"line",x1=x,y1=y,x2=end_x,y2=end_y)
            if key not in children:
                line.set("stroke-dasharray","5.567 2.407")
    vertices=group(tree,"vertices-"+name)
    for key,center in centers.items():
        node(group(vertices,f"{name}-{key}"),key,center,LAYOUT["tree_radius"],
             internal=key in children,dashed=key not in children)
    x=rows[0][0][1]
    math=dict(text_anchor="start",font_weight="normal",font_family=FONTS["math"])
    label(tree,"τ",x-25.6,502.5,27.08,font_style="italic",**math)
    label(tree,"+" if name=="plus" else "−",x-8.05,492.13,18.96,**math)
    label(tree,"*",x+11.2,492.13,18.96,**math)


def draw_floor(svg):
    x,y=LAYOUT["floor_origin"]
    size=LAYOUT["floor_size"]
    floor=group(svg,"floorplan",transform=f"translate({x} {y}) scale({size/328.14}) translate(-374.05 -569.83)")
    dx,dy=328.14/8,328.14/6
    for key,(col,row,w,h) in BLOCKS.items():
        tile=group(floor,"block-"+key)
        left,top=374.05+col*dx,569.83+row*dy
        add(tile,"rect",x=left,y=top,width=w*dx,height=h*dy,fill=PALETTE["block"],
            stroke=PALETTE["ink"],stroke_width=LAYOUT["stroke"])
        label(tile,key,left+w*dx/2,top+h*dy/2+7.46,27.08,"muted")
    for axis in ("horizontal","vertical"):
        edges=group(floor,"constraints-"+axis)
        for key,pts in ARCS:
            if axis_color(key[0])!=axis:
                continue
            coords="M {} {} C {} {} {} {} {} {}".format(*pts)
            path=add(edges,"path",id="edge-"+key,d=coords,stroke=PALETTE[axis],fill="none",
                     stroke_width=1.805,stroke_linecap="round",marker_end=f"url(#arrow-{axis})")
            if axis=="vertical":
                path.set("stroke-dasharray","6.68 2.889")
    for key,(col,row) in BOUNDARIES.items():
        node(group(floor,"boundary-"+key),key,(374.05+col*dx,569.83+row*dy),
             22.183 if key.isalpha() else 17.065)
    for axis,suffix,left,base in [("horizontal","H",302.67,740.35),("vertical","V",522.32,959.83)]:
        style=dict(text_anchor="start",font_weight="normal",font_style="italic")
        label(floor,"G",left,base,24.07,axis,**style)
        label(floor,suffix,left+18.66,base+3.95,16.85,axis,**style)


def draw_margin(svg):
    # Visible sliver of the adjoining paper column, clipped at the crop edge.
    margin=group(svg,"adjacent-column",clip_path="url(#column-clip)")
    lines = [
        ("pre", "Nimbus Roman", 1101.55, 37.05, 34.80, 1.1724),
        ("gate", "Nimbus Roman", 1101.55, 83.30, 35.80, 1.0950),
        ("where", "Nimbus Roman", 1100.30, 318.05, 34.80, 1.1264),
        ("tion", "Nimbus Roman", 1102.80, 368.05, 34.80, 1.0575),
        ("is th", "Nimbus Roman", 1102.30, 412.80, 34.80, 1.0575),
        ("4", "DejaVu Serif", 1101.55, 502.80, 37.80, 1.0370),
        ("To", "Liberation Serif", 1100.80, 559.80, 35.80, 1.0056),
        ("exp", "Nimbus Roman", 1102.80, 606.05, 34.80, 1.0575),
        ("RQ1", "Liberation Serif", 1102.80, 651.80, 36.80, 0.9783),
        ("dis", "Nimbus Roman", 1102.55, 696.80, 34.80, 1.0575),
        ("RQ2", "Liberation Serif", 1102.30, 742.80, 36.80, 0.9565),
        ("lytic", "Nimbus Roman", 1101.30, 789.05, 35.80, 1.0950),
        ("app", "Nimbus Roman", 1101.80, 834.05, 34.80, 1.1034),
        ("RQ3", "Liberation Serif", 1102.30, 879.80, 36.80, 0.9565),
        ("to", "Liberation Serif", 1102.80, 925.55, 33.80, 1.1361),
        ("RQ4", "Liberation Serif", 1102.30, 970.30, 35.80, 0.9832),
    ]
    for value, family, x, baseline, size, stretch in lines:
        label(margin, value, 0, 0, size, font_family=family, text_anchor="start",
              transform=f"translate({x} {baseline}) scale({stretch} 1)",
              font_weight="bold" if value.startswith("RQ") else "normal")


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                   viewBox=f"0 0 {w} {h}")
    add(svg,"title").text="TBMF construction for a six-block floorplan"
    defs=add(svg,"defs")
    for axis in ("horizontal","vertical"):
        marker=add(defs,"marker",id="arrow-"+axis,viewBox="-1 -5 10 10",refX=7,refY=0,
                   markerWidth=10,markerHeight=10,orient="auto",markerUnits="userSpaceOnUse")
        add(marker,"path",d="M 1 -3 L 7 0 L 1 3 Z",fill=PALETTE[axis],
            stroke=PALETTE[axis],stroke_width=1.805,stroke_linejoin="round")
    add(add(defs,"clipPath",id="column-clip"),"rect",x=1080,y=0,width=62,height=968)
    add(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    for name,(rows,children) in TREES.items():
        draw_tree(svg,name,rows,children)
    draw_floor(svg)
    draw_margin(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
