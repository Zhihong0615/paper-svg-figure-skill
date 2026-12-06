"""Editable reconstruction of ImageHD Figure 2 and its visible page excerpt."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "frame": "#172c51",
    "pcu": "#dae2f3", "dcu": "#fae4d5", "buffer": "#d0cece",
    "ppe": "#2e5496", "dpe": "#333e50", "element_border": "#0f243e",
    "adder": "#3a3838", "stream": "#843b0c", "residual": "#001f5f",
    "feed": "#163d63", "dimension": "#4471c4",
}
FONTS = {"body": "Nimbus Roman", "label": "DejaVu Sans", "unit": "Liberation Sans", "buffer": "Lato",
         "bank": "Liberation Sans", "element": "Lato", "panel": "Inter"}
LAYOUT = {
    "canvas": (1089, 566), "frame": (34.77, 201.98, 1057.31, 542.83),
    "pcu_origins": (141.02, 822.25), "dcu": (313.78, 230.15, 773.79, 528.5),
    "ppe_tops": (333.71, 383.46, 432.97, 482.49),
    "dpe_tops": (324.25, 374, 423.51, 473.03),
    "row_banks": ((329.01,325.41), (330.38,377.64), (329.01,430.23)),
    "weight_banks": ((516.12,321.24), (516.67,372.2), (516.81,420.56), (516.81,470.08)),
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def rect(g, x, y, right, bottom, fill, stroke=None, width=3.16, radius=0):
    attrs = {"stroke": PALETTE[stroke], "stroke_width": width} if stroke else {}
    return node(g, "rect", x=x, y=y, width=round(right-x, 3), height=round(bottom-y, 3),
                rx=radius, fill=PALETTE[fill] if fill else "none", **attrs)


def label(g, x, y, content, size=18.8, color="ink", font="label", stretch=1, **attrs):
    if stretch != 1:
        attrs["transform"] = f"translate({x} {y}) scale({stretch} 1)"
        x = y = 0
    t = node(g, "text", x=x, y=y, text_anchor=attrs.pop("anchor", "middle"),
             font_family=FONTS[font], font_size=size, fill=PALETTE[color], **attrs)
    t.text = content
    return t


def polygon(g, points, color):
    node(g, "polygon", points=" ".join(f"{x},{y}" for x,y in points), fill=PALETTE[color])


def arrow(g, points, color="feed", width=2, head=12.6):
    """Terminal triangle follows the last horizontal or vertical wire segment."""
    x,y = points[-1]
    a,b = points[-2]
    distance = abs(x-a) + abs(y-b)
    dx,dy = (x-a)/distance, (y-b)/distance
    cx,cy = x-head*dx, y-head*dy
    node(g, "polyline", points=" ".join(f"{u},{v}" for u,v in [*points[:-1], (cx,cy)]),
         fill="none", stroke=PALETTE[color], stroke_width=width)
    polygon(g, [(x,y), (cx-dy*head/2,cy+dx*head/2), (cx+dy*head/2,cy-dx*head/2)], color)


def buffer(g, bounds, words, baseline):
    x,y,r,b = bounds
    rect(g,x,y,r,b,"buffer","ink")
    for i,word in enumerate(words):
        label(g,(x+r)/2,baseline+i*25.4,word,19.5,font="buffer",stretch=1.05)


def processing_element(g, x, y, name, kind):
    rect(g,x,y,x+92.33,y+31.55,kind,"element_border",1.05,5.25)
    label(g,x+46,y+22.5,name,19.3,color="paper",font="element")


def pcu(parent, name, origin):
    g = group(parent,name,transform=f"translate({origin} 0)")
    rect(g,0,229.05,126.72,528.5,"pcu","frame",4.74)
    label(g,63,253,"PCU",20.99,font="unit",font_weight="bold")
    buffer(g,(8.77,261.47,117.84,314.43),["Weight","Buffer"],282.1)
    rect(g,8.77,325.4,117.84,519.95,None,"ink")
    previous = 314.4
    for i,y in enumerate(LAYOUT["ppe_tops"]):
        x = 16.04 + i % 2 * .76
        arrow(g,[(63,previous),(63,y)])
        processing_element(g,x,y,f"PPE {i}","ppe")
        previous = y+31.4


def dcu(parent):
    g = group(parent,"depthwise-convolution")
    rect(g,*LAYOUT["dcu"],"dcu","frame",4.74)
    label(g,540.5,253,"DCU",20.99,font="unit",font_weight="bold")
    row = group(g,"row-buffer")
    rect(row,323.56,281.1,487.14,517,None,"ink")
    label(row,404.5,310,"Row Buffer",18.5,font="panel",stretch=1.02)
    for i,(x,y) in enumerate(LAYOUT["row_banks"]):
        rect(row,x,y,x+151.23,y+34.91,"buffer","ink",3.16,5.9)
        label(row,x+75.55,y+24.7,f"Bank {i}",19.5,font="bank",stretch=1.02)
    for end in [330,479.7]:
        arrow(row,[(404.5,481.9),(end,481.9)],"dimension")
    label(row,365.8,504,"N",19.7,font="buffer",font_style="italic")
    label(row,418.4,504,"Columns")
    weights = group(g,"depthwise-weights")
    rect(weights,503.22,282.04,638.03,517.95,None,"ink")
    label(weights,572.15,308.15,"Weight Buffer",18,font="panel",stretch=1.05)
    for i,(x,y) in enumerate(LAYOUT["weight_banks"]):
        rect(weights,x,y,x+106.72,y+37.45,"buffer","ink",3.16,6.25)
        label(weights,x+53.5,y+25.85,f"Bank {i}",19.5,font="bank",stretch=1.02)
    lanes = group(g,"window-and-elements")
    buffer(lanes,(652.8,252,761.75,305),["Window","Buffer"],272.9)
    rect(lanes,652.8,317.6,761.75,516.3,None,"ink")
    arrow(g,[(404.6,282),(533.8,282),(533.8,262.7),(652.8,262.7)],"residual")
    previous = 305
    for i,y in enumerate(LAYOUT["dpe_tops"]):
        x = 660.05 + (i % 2)*.78
        arrow(lanes,[(x+46,previous),(x+46,y)])
        arrow(lanes,[(623.6,y+16),(x,y+16)])
        processing_element(lanes,x,y,f"DPE {i}","dpe")
        previous = y+31.4


def excerpt(parent):
    g = group(parent,"page-excerpt")
    # Word origins preserve the justified spacing of the typeset column.
    lines = [
        (49.02, "A. Pointwise Convolution Unit (PCU)", [48.964,62.523,104.515,156.869,178.069]),
        (108.97, "For a given layer l in the inverted residual block, the PCU",
         [58.927,76.112,84.023,109.258,132.66,139.319,150.567,166.228,201.825,236.863,264.977,280.649]),
        (157.04, "is instantiated twice: ﬁrst as an expansion layer that increases",
         [48.964,58.867,108.062,135.659,154.418,165.975,178.637,222.144,245.307,263.509]),
    ]
    # Letter positions retain the original column typography and ligature.
    advances = {
        'A.': [0.0, 25.36],
        'Pointwise': [0.0, 22.04, 42.8, 54.34, 75.09, 86.63, 114.32, 125.86, 142.01],
        'Convolution': [0.0, 27.69, 48.44, 67.54, 85.97, 106.72, 118.26, 139.02, 150.56, 162.1, 182.86],
        'Unit': [0.0, 29.97, 50.73, 62.27],
        '(PCU)': [0.0, 13.82, 39.19, 66.87, 96.84],
        'For': [0.0, 22.46, 43.21],
        'a': [0.0],
        'given': [0.0, 20.76, 31.26, 51.39, 69.82],
        'layer': [0.0, 11.54, 29.97, 50.73, 69.16],
        'l': [0.0],
        'in': [0.0, 11.54],
        'the': [0.0, 11.54, 32.3],
        'inverted': [0.0, 11.54, 30.64, 50.77, 69.2, 83.02, 94.56, 112.99],
        'residual': [0.0, 13.82, 32.25, 48.4, 59.94, 80.7, 101.45, 119.88],
        'block,': [0.0, 20.76, 32.3, 53.05, 71.48, 92.24],
        'PCU': [0.0, 23.08, 50.77],
        'is': [0.0, 11.54],
        'instantiated': [0.0, 11.54, 32.3, 48.44, 59.98, 78.41, 99.17, 110.71, 122.25, 140.68, 152.22, 170.65],
        'twice:': [0.0, 11.54, 41.51, 53.05, 71.48, 89.91],
        'ﬁrst': [0.0, 23.08, 36.9, 53.05],
        'as': [0.0, 18.43],
        'an': [0.0, 18.43],
        'expansion': [0.0, 17.81, 38.56, 59.32, 77.75, 98.51, 114.65, 126.19, 146.95],
        'that': [0.0, 11.54, 32.3, 50.73],
        'increases': [0.0, 11.54, 32.3, 50.73, 64.55, 82.98, 101.41, 117.56, 135.99],
    }
    for i,(baseline,line,xs) in enumerate(lines):
        for word,x in zip(line.split(),xs):
            positions = " ".join(f"{x*300/72-181+offset:.2f}" for offset in advances[word])
            label(g,positions,baseline,word,41.51,font="body",anchor="start",
                  font_style="italic" if i==0 or word=="l" else "normal")


def build():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                     viewBox=f"0 0 {w} {h}")
    node(svg,"title").text = "Streaming Architecture of Inverted Residual Block"
    rect(svg,0,0,w,h,"paper")
    excerpt(svg)
    g = group(svg,"inverted-residual-block")
    rect(g,*LAYOUT["frame"],None,"frame",6.32)
    arrow(g,[(69.7,285),(69.7,216),(1018.8,216),(1018.8,284.6)],"residual",3.2)
    rect(g,47.68,284.97,91.72,493.57,"buffer","ink")
    rect(g,996.76,284.61,1040.8,493.21,"adder","buffer",1)
    for x,word,color in [(69.7,"Input Buffer","ink"),(1018.8,"Residual Adder","paper")]:
        label(g,0,6.9,word,color=color,transform=f"translate({x} 389) rotate(-90)")
    left,right = LAYOUT["pcu_origins"]
    pcu(g,"input-pcu",left)
    dcu(g)
    pcu(g,"output-pcu",right)
    stream = group(g,"main-stream")
    for x,end,y in [(91.6,139.7,392.5),(266.7,313.1,392.5),(773.4,820.8,392.3),(950.8,997.2,391)]:
        shoulder=end-24.3
        polygon(stream,[(x,y-12.4),(shoulder,y-12.4),(shoulder,y-25.4),(end,y),
                        (shoulder,y+25.4),(shoulder,y+12.4),(x,y+12.4)],"stream")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    build()
