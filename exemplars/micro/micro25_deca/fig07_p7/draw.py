"""Draw the DECA cooperative tile processing diagram. Run with Python 3."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "deca": "#E1EFD9",
    "module": "#F1F2F1", "current": "#F8CAAC", "next": "#C5DFB4",
    "previous": "#B4C6E7",
}
FONTS = {"family": "Liberation Sans", "small": 21.7, "large": 27.3}
LAYOUT = {
    "canvas": (1003, 511), "deca": (197.2, 20.25, 785.5, 314.3),
    "stroke": 3.1, "buffer_width": 135.85, "pipeline_width": 327.15,
    "module_height": 82.45, "tile_width": 89.55, "tile_height": 35.35,
    "arrow_length": 15.4, "arrow_half_width": 7.65,
}
# ID, title, left, top, width class, tile text, tile color
MODULES = [
    ("loader-1", "Loader 1", 221.6, 55.75, "buffer", "Tile i", "current"),
    ("loader-2", "Loader 2", 221.6, 219.53, "buffer", "Tile i+1", "next"),
    ("vector-pipeline", "Vector Pipeline", 427.5, 138.25, "pipeline", "Tile i", "current"),
    ("output-1", "TOut Reg 1", 824.6, 55.75, "buffer", "Tile i", "current"),
    ("output-2", "TOut Reg 2", 824.6, 219.53, "buffer", "Tile i-1", "previous"),
    ("cpu-core", "CPU Core (AMX)", 427.5, 354.85, "pipeline", "Tile i-1", "previous"),
]
# Paths run from source to destination. The boolean selects metadata dashes.
LINKS = [
    ("cache-bus", [(50,179.5),(169.45,179.5),(169.45,96.95),(197.2,96.95)], False, False),
    ("loader-to-pipeline", [(357.4,96.95),(392.45,96.95),(392.45,179.5),(427.5,179.5)], True, False),
    ("pipeline-to-output", [(754.8,179.5),(789.65,179.5),(789.65,96.95),(824.6,96.95)], True, False),
    ("output-to-core", [(892.65,302.1),(892.65,396.05),(754.8,396.05)], True, False),
    ("core-to-loader", [(427.5,396.05),(289.55,396.05),(289.55,302.1)], True, True),
]
STEPS = [("D1",168.65,176.85), ("D2",591.25,100.85), ("D3",790.65,139.45),
         ("C1",841.2,395.9), ("C2",588.95,469.2), ("C3",357,395.9)]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, x, y, w, h, color, outlined=True):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[color],
                   stroke=PALETTE["ink"] if outlined else "none", stroke_width=LAYOUT["stroke"])


def label(parent, value, x, baseline, size="small"):
    element(parent, "text", x=x, y=baseline, text_anchor="middle",
            font_family=FONTS["family"], font_size=FONTS[size]).text = value


def points(coords):
    return " ".join(f"{x:.3f},{y:.3f}" for x,y in coords)


def link(parent, name, vertices, arrow=True, dashed=False):
    g = group(parent, name)
    line = list(vertices)
    if arrow:
        x,y = line[-1]
        dx,dy = x-line[-2][0], y-line[-2][1]
        length = hypot(dx,dy)
        ux,uy = dx/length,dy/length
        bx,by = x-ux*LAYOUT["arrow_length"], y-uy*LAYOUT["arrow_length"]
        r = LAYOUT["arrow_half_width"]
        element(g, "polygon", points=points([(x,y),(bx-uy*r,by+ux*r),(bx+uy*r,by-ux*r)]))
        line[-1] = (bx+ux,by+uy)
    element(g, "polyline", points=points(line), fill="none", stroke=PALETTE["ink"],
            stroke_width=LAYOUT["stroke"], stroke_dasharray="9 3.2" if dashed else "none")


def module(parent, name, title, x, y, kind, tile, color):
    g = group(parent, name)
    w,h = LAYOUT[kind+"_width"], LAYOUT["module_height"]
    wide = kind == "pipeline"
    cx = x+w/2
    box(g,x,y,w,h,"module")
    label(g,title,cx,y+(34.9 if wide else 23.4),"large" if wide else "small")
    tw,th = LAYOUT["tile_width"],LAYOUT["tile_height"]
    ty = y+(h-th if wide else 36.5)
    tile_group = group(g,name+"-tile")
    box(tile_group,cx-tw/2,ty,tw,th,color)
    label(tile_group,tile,cx,ty+(26.2 if color == "previous" else 25.7))


def draw():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg,"title").text = "DECA–CPU core cooperative tile processing"
    box(svg,0,0,w,h,"paper",False)
    region = group(svg,"accelerator-region")
    box(region,*LAYOUT["deca"],"deca",False)
    label(region,"DECA",589.7,56.8,"large")
    routes = group(svg,"connections")
    for route in LINKS:
        link(routes,*route)
    memory = group(svg,"memory-system")
    for name,x,y,w,h,letters,base,spacing in [
        ("memory",22.13,55.75,29.84,247.1,"MEM",157,32.5),
        ("last-level-cache",65.25,110.9,23.9,123.6,"LLC",151.1,31.1),
        ("l2-cache",101.45,110.9,23.9,123.6,"L2",167.1,31.8),
    ]:
        g = group(memory,name)
        box(g,x,y,w,h,"module")
        for i,char in enumerate(letters):
            # Memory labels are stacked with a common left margin.
            text = element(g, "text", x=x+(3.7 if name == "memory" else 3.0),
                           y=base+i*spacing, font_family=FONTS["family"],
                           font_size=26.0 if name == "last-level-cache" else 27.5)
            text.text = char
    hardware = group(svg,"hardware")
    for row in MODULES:
        module(hardware,*row)
    steps = group(svg,"processing-steps")
    for code,x,y in STEPS:
        g = group(steps,"step-"+code)
        element(g,"ellipse",cx=x,cy=y,rx=22.75,ry=20.65,fill=PALETTE["paper"],
                stroke=PALETTE["ink"],stroke_width=2.05)
        offset = {"C1": (0.6, 10.0), "C2": (-1.2, 9.7), "C3": (-1.2, 10.0),
                  "D1": (0, 10.0), "D2": (0, 10.9), "D3": (0.3, 10.3)}
        dx, baseline = offset[code]
        label(g,code,x+dx,y+baseline,"large")
    legend = group(svg,"legend")
    for key,title,y,baseline in [("data","tile data",416.05,400.2),
                                 ("metadata","tile metadata",466.8,450.0)]:
        label(legend,title,80.2 if key=="data" else 85.8,baseline)
        link(legend,key,[(36.5,y),(135.9,y-.9)],dashed=key=="metadata")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    draw()
