"""Draw the bidirectional ViM encoder and its selective state-space dataflow."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#000000", outline="#042433", paper="#FFFFFF",
               detail="#F9FDF8", cloud="#E8E8E8", dash="#BFBFBF",
               peach="#FBE3D6", loop="#F2AA84", green="#D9F2D0",
               blue="#DCEAF7", pink="#F2CFED", flip="#F2F2F2")
FONTS = {"body": "Lato", "heading": "Lato"}
LAYOUT = dict(size=(1054, 677), encoder=(21.9, 29.9, 567, 610.9),
              legend=(606, 30.4, 426.2, 137.2), detail=(606, 176.2, 426.2, 464.6),
              branch_origins=((0, 0), (205.9, -0.7)), stroke=2.4)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def box(g, bounds, fill, edge="ink", radius=0, width=None, dash=None):
    x, y, w, h = bounds
    return element(g, "rect", x=x, y=y, width=w, height=h, rx=radius,
                   fill=PALETTE[fill], stroke=PALETTE[edge],
                   stroke_width=width or LAYOUT["stroke"],
                   **({"stroke_dasharray": dash} if dash else {}))


def label(g, x, baseline, content, size=23, width=None, bold=False, italic=False):
    attrs = {"textLength": width, "lengthAdjust": "spacingAndGlyphs"} if width else {}
    node = element(g, "text", x=x, y=baseline, text_anchor="middle",
                   font_family=FONTS["heading" if bold else "body"], font_size=size,
                   font_weight="bold" if bold else "normal",
                   font_style="italic" if italic else "normal", **attrs)
    node.text = content


def wire(g, points, arrow=True, dash=None):
    element(g, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
            fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"],
            **({"marker_end": "url(#arrow)"} if arrow else {}),
            **({"stroke_dasharray": dash} if dash else {}))


def projection(g, cx, top, width, height, expands=True):
    inset = height * .25
    a, b = width / 2 - inset, width / 2
    if not expands:
        a, b = b, a
    element(g, "polygon", points=f"{cx-a},{top} {cx+a},{top} {cx+b},{top+height} {cx-b},{top+height}",
            fill=PALETTE["blue"], stroke=PALETTE["outline"], stroke_width=LAYOUT["stroke"])


def operator(g, x, y, symbol, r=17.5):
    element(g, "circle", cx=x, cy=y, r=r, fill=PALETTE["pink"],
            stroke=PALETTE["outline"], stroke_width=LAYOUT["stroke"])
    if symbol in ("+", "×"):
        ops = element(g, "g", transform=f"rotate({45 if symbol == '×' else 0} {x} {y})")
        for dx, dy in ((r, 0), (0, r)):
            wire(ops, [(x-dx,y-dy),(x+dx,y+dy)], False)
    elif symbol == "•":
        element(g, "circle", cx=x, cy=y+2, r=2.5)
    else:
        label(g, x, y+8.2, symbol, 22)


def branch(parent, name, origin):
    dx, dy = origin
    g = group(parent, name.lower()+"-branch", transform=f"translate({dx} {dy})")
    box(g, (184.3,232.1-dy,160.3,37.3), "peach", radius=6)
    label(g,264.5,259-dy,"Causal Conv1D",22,153)
    wire(g,[(264.4,269.5),(264.4,286.2)])
    operator(g,264.4,303.9,"σ")
    box(g,(168.6,325.7,191.4,124.3),"cloud","dash",21,dash="7 3")
    # The activation fans out to three learned projections and a direct u input.
    wire(g,[(264.4,321.4),(264.4,344.6)])
    for x in (202.2,330.3):
        wire(g,[(264.4,333.5),(x,333.5),(x,344.8)])
    wire(g,[(298.4,333.5),(298.4,463.3)])
    projection(g,202.2,345.2,50,18,False)
    wire(g,[(202.2,363.2),(202.2,378.5)])
    projection(g,202.2,378.7,50,18.3)
    wire(g,[(202.2,397),(202.2,411.3)])
    operator(g,202.2,429.4,"S")
    wire(g,[(219.8,429.4),(233.5,429.4),(233.5,463.3)])
    for x in (264.4,330.3):
        projection(g,x,345.2,50,27.5)
        wire(g,[(x,372.7),(x+.6,463.8)])
    for x, s in zip((248.5,281,313.3,345.6),"ΔBuC"):
        label(g,x,443,s,18)
    box(g,(184.7,464.3,160.5,58.6),"green",radius=10)
    label(g,264.5,487.2-dy,name,23,85 if name=="Forward" else 101)
    label(g,264.5,512.1-dy,"SSM",22.5,46)
    label(g,162.9,479.6,"z",18)


def encoder(svg):
    g = group(svg,"vim-encoder")
    box(g,LAYOUT["encoder"],"paper","outline",width=3.2)
    for pts in [
        [(264.4,20.5),(264.4,44.3)],[(264.4,81.7),(264.4,97.3),(134.2,97.3),(134.2,113.6)],
        [(264.4,97.3),(368.4,97.3),(368.4,113.6)],
        [(134.2,97.3),(54.2,97.3),(54.2,611.1),(211,611.1)],
        [(134.2,145.2),(133.8,185.5)],[(133.8,220.9),(133.8,493.6),(184.5,493.6)],
        [(133.8,276.6),(101,276.6),(101,331.9)],
        
        [(368.4,145.2),(368.4,160.9),(264.4,160.9),(264.4,232)],
        [(368.4,160.9),(470.4,160.9),(470.4,176.2)],[(470.4,213.2),(470.4,232)],
        [(345.2,493.5),(390.6,493.5)],[(265.1,523),(265.1,560.7),(327.6,560.7)],
        [(471,522.4),(471,542)],[(414.9,560.6),(363.2,560.6)],
        [(345.4,578.3),(345.4,595.4)],[(308,611.3),(246.5,611.3)],[(228.9,628.8),(228.9,658)]
    ]:
        wire(g,pts)
    # The flipped gate signal joins the forward block without an arrowhead.
    wire(g, [(101,445.8),(101,504.2),(184.7,504.2)], False)
    box(g,(202.5,44.6,123.3,37.1),"green",radius=6.5)
    label(g,264.2,72,"Norm",22,59)
    label(g,495.8,70,"ViM Encoder",26,152,True)
    for x in (134.2,368.4):
        projection(g,x,113.6,85.6,31.7)
    operator(g,133.8,203.3,"σ")
    rotated=element(g,"g",transform="translate(100.9 388.9) rotate(-90)")
    box(rotated,(-57,-18.4,114,36.8),"flip")
    label(rotated,0,8,"Flip",22,37)
    for x,y in ((413.9,176.3),(414.9,542)):
        box(g,(x,y,113,37),"flip")
        label(g,x+56.5,y+27.3,"Flip",22.5,36)
    for name,origin in zip(("Forward","Backward"),LAYOUT["branch_origins"]):
        branch(g,name,origin)
    operator(g,345.4,560.8,"+")
    projection(g,345.4,595.4,85.5,31.9,False)
    operator(g,228.9,611.3,"+")


def legend(svg):
    g=group(svg,"symbol-legend")
    box(g,LAYOUT["legend"],"paper","outline",width=2.75)
    projection(g,697.3,35.3,67.3,28.2)
    projection(g,770.7,35.3,67.3,28.2,False)
    label(g,891.7,57.2,"Linear Projection",20,154)
    for x,s,c,center,w in [(637.3,"σ","SiLU",679.4,38),(760.7,"S","SoftPlus",817.3,74),(895.2,"E","Exponential",964.7,108)]:
        operator(g,x,92,s,14.8)
        label(g,center,99.1,c,20,w)
    for x,s in [(628.2,"•"),(773.6,"×"),(804.8,"+")]:
        operator(g,x,139,s,14.8)
    label(g,700.1,146.3,"Dot Product",20,110)
    label(g,926.4,146.3,"Element-wise Mul/Add",20,207)


def selective_ssm(svg):
    g=group(svg,"selective-ssm")
    wire(g,[(566.1,385),(606,176.2)],False,"7 2.5")
    wire(g,[(551,463.6),(554,450)],False,"7 2.5")
    wire(g,[(550,522.4),(605.9,641)],False,"7 2.5")
    box(g,LAYOUT["detail"],"detail","outline",width=3.19,dash="9.58 3.19")
    box(g,(625,365.2,142.1,146.5),"peach","loop",width=2.2,dash="7 2.6")
    for x,s in [(641.3,"A"),(739.5,"Δ"),(840.4,"B"),(895.7,"u"),(950.8,"D"),(1005.8,"z")]:
        label(g,x,206.1,s,25.5)
    for pts in [
        [(641.3,214.2),(641.3,268.7),(663.6,268.7)],
        [(739.5,214.2),(739.5,268.7),(698.6,268.7)],[(739.5,268.7),(778.6,268.7)],
        [(840.4,214.2),(840.4,268.7),(813.7,268.7)],
        [(681.1,286.2),(681.1,317)],[(681.1,352),(681.1,378.1)],
        [(796.1,286.2),(796.1,342.8)],[(895.7,214.2),(895.7,360.6),(813.7,360.6)],
        [(895.7,360.6),(933.2,360.6)],[(950.8,214.2),(950.8,342.8)],
        [(681.1,413.3),(681.1,449.4),(714.4,449.4)],
        [(796.1,378.1),(796.1,449.4),(749.6,449.4)],
        [(732.1,467),(732.1,499.2),(790.8,499.2)],
        [(732.1,499.2),(634.8,499.2),(634.8,395.8),(663.6,395.8)],
        [(894.8,463.5),(894.8,499.2),(826.1,499.2)],
        [(808.6,516.7),(808.6,550.7),(863.2,550.7)],
        [(950.8,378.2),(950.8,550.7),(898.3,550.7)],
        [(880.7,568.2),(880.7,590.9),(938.9,590.9)],
        [(1005.8,214.2),(1005.8,590.9),(974.1,590.9)],
        [(956.5,608.4),(956.5,630.7)]
    ]:
        wire(g,pts)
    for x,y,s in [(681.1,268.7,"×"),(796.1,268.7,"×"),(681.1,334.5,"E"),
                  (681.1,395.8,"×"),(732.1,449.4,"+"),(796.1,360.6,"×"),
                  (950.8,360.6,"×"),(808.6,499.2,"•"),(880.7,550.7,"+"),(956.5,590.9,"×")]:
        operator(g,x,y,s)
    label(g,894.8,455.1,"C",25)
    label(g,695.8,536.3,"State Update",20,120,italic=True)
    label(g,695.8,562.4,"Loop",20,43,italic=True)
    label(g,703,624.3,"Selective SSM",25.5,166,True)


def main():
    w,h=LAYOUT["size"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    defs=element(svg,"defs")
    marker=element(defs,"marker",id="arrow",markerUnits="userSpaceOnUse",markerWidth=10,markerHeight=10,
                   refX=9.6,refY=5,orient="auto")
    element(marker,"path",d="M0 0 L9.6 5 L0 10Z")
    element(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    encoder(svg)
    legend(svg)
    selective_ssm(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
