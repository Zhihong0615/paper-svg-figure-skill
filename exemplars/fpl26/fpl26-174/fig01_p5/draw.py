"""Generate the visible portion of the integer softmax datapath (Figure 1)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"ink": "#000000", "paper": "#FFFFFF", "cropped_edge": "#999999"}
FONTS = {"label": "Liberation Sans", "size": 17.06}
LAYOUT = {"width": 1997, "height": 265, "crop_top": 20, "border": 2.13,
          "wire": 1.066, "dash": 6.4, "arrow_length": 9.2, "arrow_halfwidth": 4.65}

# Bounds are border centerlines. Each label line has its own baseline.
# The multiplication block extends beyond the upper edge of the visible diagram.
BLOCKS = [
    ("vec-max", "dashed", (88.64,21.47,184.59,74.78), 134.22, [(55,"VecMax")]),
    ("reduce-max", "box", (227.25,21.47,355.14,74.78), 291.2, [(55,"ReduceMax")]),
    ("broadcast-max", "box", (397.75,21.47,525.7,74.78), 461.8, [(55.1,"Broadcast (m)")]),
    ("vec-clamp", "dashed", (573.64,54.53,754.86,97.16), 664.3, [(82,"VecClamp (<= Dmax)")]),
    ("parameter-memory", "box", (573.64,149.4,754.86,232.53), 664.3,
     [(187.1,"Parameter Memory"),(207.9,"(B, S, Dmax)")]),
    ("vec-mac", "dashed", (802.83,49.72,988.36,101.91), 895.48,
     [(72,"VecMAC"),(92.88,"s = B - S*d")]),
    ("reduce-sum", "box", (941.41,140.84,1090.64,183.47), 1016.12, [(169,"ReduceSum")]),
    ("reciprocal-unit", "diamond", (1133.3,111.53,1295.45,212.85), 1214.3, [(169,"Reciprocal Unit")]),
    ("integer-divider", "box", (1333.7,85.4,1538.39,143), 1435.93, [(121.12,"Integer Divider")]),
    ("leading-bit-detector", "box", (1333.7,183.47,1534.14,243.22), 1433.86,
     [(209,"Leading Bit Detector"),(230,"(Shift-Based Reciprocal)")]),
    ("broadcast-rho", "box", (1615.14,136.09,1751.59,182.91), 1683.36, [(166.12,"Broadcast (rho)")]),
    ("vec-mul", "dashed", (1624.7,-16.98,1742,91.78), 1683.35, [(46,"VecMul"),(67.12,"(s * rho)")]),
    ("output-buffer", "box", (1826.19,52.91,1975.45,136.09), 1900.82,
     [(81,"Output Buffer"),(101,"(Normalized"),(122.12,"Probabilities)")]),
]

# Centerline waypoints in signal order; the final flag selects an arrowhead.
WIRES = [
    ("input-to-max", [(37.47,22),(67.87,22),(67.87,48.65),(89.2,48.65)], True),
    ("max-to-reduction", [(184.59,48.65),(227.8,48.65)], True),
    ("reduction-to-broadcast", [(355.14,48.65),(398.3,48.65)], True),
    ("broadcast-out", [(525.7,48.65),(547.56,48.65),(547.56,20)], False),
    ("distance-to-clamp", [(664.83,21.47),(664.83,54)], True),
    ("parameters-to-clamp", [(664.83,149.4),(664.83,97.7)], True),
    ("clamp-to-mac", [(754.86,76.37),(803.3,76.37)], True),
    ("input-to-mac", [(896.11,20),(896.11,49.72)], False),
    ("parameters-to-mac", [(754.86,199.98),(896.11,199.98),(896.11,102.45)], True),
    ("mac-to-sum", [(988.36,75.3),(1016.61,75.3),(1016.61,141.3)], True),
    ("sum-to-reciprocal", [(1090.64,162.65),(1133.85,162.65)], True),
    ("divider-input", [(1255.33,137.1),(1255.33,114.74),(1334.23,114.74)], True),
    ("detector-input", [(1255.33,187.2),(1255.33,213.88),(1334.23,213.88)], True),
    ("divider-output", [(1538.39,114.74),(1581.56,114.74),(1581.56,149.94),(1615.67,148.6)], True),
    ("detector-output", [(1534.14,213.88),(1581.56,213.88),(1581.56,171.36),(1615.67,171.7)], True),
    ("rho-to-product", [(1683.89,136.09),(1683.89,92.31)], True),
    ("score-to-product", [(1581.56,20),(1581.56,50.8),(1625.23,50.8)], True),
    ("normalized-output", [(1742,54.03),(1784.11,54.03),(1784.11,95.58),(1826.72,95.02)], True),
]


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()})


def points(coords):
    return " ".join(f"{x},{y}" for x,y in coords)


def block(parent, entry):
    name, style, (x,y,r,b), center, labels = entry
    group = add(parent, "g", id=name)
    attrs = dict(fill=PALETTE["paper"], stroke=PALETTE["ink"], stroke_width=LAYOUT["border"])
    if style == "diamond":
        mid = (y+b)/2
        add(group, "polygon", points=points([(x,mid),(center,y),(r,mid),(center,b)]), **attrs)
    else:
        if style == "dashed":
            attrs["stroke_dasharray"] = LAYOUT["dash"]
        add(group, "rect", x=x,y=y,width=r-x,height=b-y, **attrs)
    for baseline, label in labels:
        add(group, "text", x=center, y=baseline, text_anchor="middle",
            font_family=FONTS["label"], font_size=FONTS["size"]).text = label


def draw():
    w,h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    add(svg,"title").text = "Integer softmax surrogate hardware pipeline"
    defs = add(svg,"defs")
    length,half = LAYOUT["arrow_length"],LAYOUT["arrow_halfwidth"]
    marker = add(defs,"marker",id="arrow", markerWidth=length, markerHeight=2*half,
                 refX=length,refY=half,orient="auto",markerUnits="userSpaceOnUse")
    add(marker,"polygon",points=points([(0,0),(length,half),(0,2*half)]))
    clip = add(defs,"clipPath",id="figure-window")
    add(clip,"rect",x=20,y=LAYOUT["crop_top"],width=w-40,height=h-LAYOUT["crop_top"])
    add(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    diagram = add(svg,"g",id="pipeline",clip_path="url(#figure-window)")
    fragments = add(diagram,"g",id="cropped-upper-edges",fill="none",stroke=PALETTE["ink"])
    add(fragments,"polyline",points="20,32.16 37.47,32.16 37.47,19",stroke_width=LAYOUT["border"])
    add(fragments,"path",d="M610.2 21.47 H716.8",stroke_width=LAYOUT["border"],
        stroke_dasharray="6.4 6.4",stroke_dashoffset=3)
    add(fragments,"line",x1=1356,y1=20.5,x2=1517,y2=20.5,stroke=PALETTE["cropped_edge"])
    wires = add(diagram,"g",id="signal-paths",fill="none",stroke=PALETTE["ink"],stroke_width=LAYOUT["wire"])
    for name, coords, arrow in WIRES:
        attrs = {"marker_end":"url(#arrow)"} if arrow else {}
        add(wires,"polyline",id=name,points=points(coords),**attrs)
    blocks = add(diagram,"g",id="processing-blocks")
    for entry in BLOCKS:
        block(blocks,entry)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    draw()
