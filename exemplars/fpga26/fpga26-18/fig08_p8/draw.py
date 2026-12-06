"""Draw Figure 8 from SORCERI using editable SVG geometry."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "box": "#EDEDED", "frame": "#36383C",
    "read": "#FFF1CC", "gold": "#D5B556", "write": "#F7CDCC", "rose": "#B8534F",
    "overlap": "#FFE6CC", "amber": "#D69A00", "red": "#B10000",
}
FONTS = {"family": "Liberation Sans", "size": 26.52}
LAYOUT = {
    "canvas": (1029, 460), "pitch": 33.15, "line": 2.21, "highlight_line": 3.315,
    # Left, top, column count, row count, top dimension, side dimension
    "buffers": [
        ("input", 94.25, 154.5, 5, 5, "e0", "f0"),
        ("intermediate", 430.2, 154.5, 7, 5, "ab", "f0"),
        ("output", 775.1, 154.5, 7, 7, "ab", "cd"),
    ],
    "steps": [(224.55, 334.15, "(e0|f0)", "(ab|f0)"),
              (626.9, 733.25, "(ab|f0)", "(ab|cd)")],
    "routes": [
        ("input-read", "gold", [(259,175.5),(278.75,175.5),(278.75,76)]),
        ("intermediate-write", "red", [(389.35,77),(389.35,170),(429.2,170)]),
        ("intermediate-read", "gold", [(644.6,319),(644.6,330.25),(681.1,330.25),(681.1,76)]),
        ("output-write", "red", [(790.5,77),(790.5,153.4)]),
    ],
    "note": ["Intermediate buffer with", "orthogonal partitioning requirement"],
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def rect(parent, x, y, w, h, fill, stroke=None, weight=0, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[fill],
                   stroke=PALETTE.get(stroke, "none"), stroke_width=weight, **attrs)


def path(parent, d, color="ink", weight=None):
    return element(parent, "path", d=d, fill="none", stroke=PALETTE[color],
                   stroke_width=weight or LAYOUT["line"])


def label(parent, x, baseline, words):
    element(parent, "text", x=x, y=baseline, text_anchor="middle",
            font_family=FONTS["family"], font_size=FONTS["size"]).text = words


def brace(parent, length, placement):
    """Four quarter-circle bends with a straight span on either side of the cusp."""
    r = 16.58
    half = length / 2
    d = (f"M0 {r} A{r} {r} 0 0 1 {r} 0 H{half-r} "
         f"A{r} {r} 0 0 0 {half} {-r} A{r} {r} 0 0 0 {half+r} 0 "
         f"H{length-r} A{r} {r} 0 0 1 {length} {r}")
    path(parent, d).set("transform", placement)


def buffer(parent, name, x, y, cols, rows, across, down):
    p = LAYOUT["pitch"]
    w, h = cols*p, rows*p
    g = group(parent, name)
    grid = group(g, name+"-grid")
    rect(grid, x, y, w, h, "paper", "ink", LAYOUT["line"])
    if name != "input":
        for i in range(1, cols):
            path(grid, f"M{x+i*p} {y} v{h}", weight=2.43)
    if name != "output":
        for i in range(1, rows):
            path(grid, f"M{x} {y+i*p} h{w}", weight=2.38)

    bands = group(g, name+"-access")
    bx, by = x-1.1, y-1.1
    def cell(i, j, cw, ch, fill, edge):
        rect(bands, bx+i*p, by+j*p, cw*p, ch*p, fill, edge, LAYOUT["highlight_line"])
    if name == "input":
        cell(0,0,cols,1,"read","gold")
    elif name == "intermediate":
        for j in range(1, rows):
            cell(cols-1,j,1,1,"read","gold")
        cell(cols-1,0,1,1,"overlap","amber")
        for i in range(cols-1):
            cell(i,0,1,1,"write","rose")
    else:
        cell(0,0,1,rows,"write","rose")

    dims = group(g, name+"-dimensions")
    brace(dims, w, f"translate({x} {y-27.65})")
    side = x - (29.85 if name == "intermediate" else 27.65)
    brace(dims, h, f"translate({side} {y}) rotate(90) scale(1 -1)")
    label(dims, x+w/2, 103.0, across)
    label(dims, side-(37.4 if down=="cd" else 35.4), y+h/2+(6.5 if down=="cd" else 8.8), down)


def arrow(parent, points, color):
    x,y = points[-1]
    px,py = points[-2]
    length = hypot(x-px, y-py)
    dx,dy = (x-px)/length,(y-py)/length
    bx,by = x-22.1*dx,y-22.1*dy
    shaft = points[:-1]+[(bx,by)]
    path(parent, "M"+" L".join(f"{u} {v}" for u,v in shaft), color, LAYOUT["highlight_line"])
    corners = [(x,y),(bx-7.8*dy,by+7.8*dx),(bx+7.8*dy,by-7.8*dx)]
    element(parent, "polygon", points=" ".join(f"{u},{v}" for u,v in corners),fill=PALETTE[color])


def main():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg,"title").text = "HRR steps input and output partitioning requirements"
    rect(svg,0,0,w,h,"paper")
    for spec in LAYOUT["buffers"]:
        buffer(svg,*spec)
    for name,color,points in LAYOUT["routes"]:
        arrow(group(svg,name),points,color)
    for i,(x,arrow_x,source,result) in enumerate(LAYOUT["steps"],1):
        g = group(svg,f"hrr-step-{i}")
        rect(g,x,22,221.1,55.25,"box","frame",2.21,rx=8.5)
        # Keep the operands editable and size the mathematical arrow independently.
        label(g,arrow_x-58.8,58.05,source)
        label(g,arrow_x+(59.0 if i==1 else 62.6),58.05,result)
        element(g, "path", d="M-12 50.8 H10 L6 46.1 Q9.5 49.6 12.6 51.4 "
                "Q9.1 53.2 6 56.4 L10 52 H-12 Z",
                transform=f"translate({arrow_x} 0)", fill=PALETTE["ink"])
    note = group(svg,"buffer-requirement")
    element(note,"path",d="M541.85 374.6 V352.2 L530.2 358 L544.1 330.3 "
            "L558 358 L546.35 352.2 V374.6 Z",fill=PALETTE["ink"])
    for i,line in enumerate(LAYOUT["note"]):
        label(note,544.1 if i else 540.6,401+i*33.15,line)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
