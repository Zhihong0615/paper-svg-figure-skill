"""Draw the configurable-CAM architecture in measured target-image coordinates."""
from math import cos, sin, radians, hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#221F1F", accent="#BC4825", cam="#FBE2D5", rim="#733115",
               memory="#E8E9EA", bus="#DAEAF7", paper="#FFFFFF", icon="#030406")
FONTS = dict(sans="Liberation Sans", math="Liberation Serif")
LAYOUT = dict(canvas=(1029, 474), system=(292.24, 21.65, 714.7, 370.95),
              memory=(292.24, 403.27, 714.7, 49.30), cam=(658.5, 64.75, 203.25, 141.2),
              kernel_y=262.95, kernel_height=64.55, outline=2.48)
KERNELS = [
    ("edge", 320.55, 133.45, [(303, "Load edge")], 381.8, 398.85),
    ("vertex", 519.75, 203.05, [(291, "Load vertex’s"), (315, "offset and length")], 620.85, 398.85),
    ("adjacency", 797.45, 184.1, [(303, "Load adj list")], 840.8, 397.05),
]
# Values have independent anchors to accommodate the mixed typography.
SETTINGS = [
    (127, "Input data width:", 205.4, "32 bits"),
    (160, "CAM block size:", 200.3, "128"),
    (192.2, "Functionality:", 179.8, "BCAM"),
    (225, "Result encoding:", None, ""),
    (291, "CAM unit size:", 185.1, "8192"),
]


def element(parent, tag, **attributes):
    attrs = {k.replace("_", "-"): str(PALETTE.get(v, v)) for k, v in attributes.items()}
    return ET.SubElement(parent, tag, attrs)


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, bounds, fill="paper", stroke="ink", **attributes):
    x, y, width, height = bounds
    return element(parent, "rect", x=x, y=y, width=width, height=height, fill=fill,
                   stroke=stroke, stroke_width=LAYOUT["outline"], **attributes)


def path(parent, d, fill="none", stroke="none", width=1, **attributes):
    return element(parent, "path", d=d, fill=fill, stroke=stroke, stroke_width=width, **attributes)


def label(parent, x, y, content, size=20, anchor="start", color="ink", italic=False, family="sans"):
    node = element(parent, "text", x=x, y=y, text_anchor=anchor, fill=color,
                   font_family=FONTS[family], font_size=size, font_weight="bold",
                   font_style="italic" if italic else "normal")
    node.text = content
    return node


def arrow(parent, points, color="ink", width=5, tip=15, half=7.5):
    """Polyline with a triangular arrowhead sized independently of the shaft."""
    x, y = points[-1]
    dx, dy = x - points[-2][0], y - points[-2][1]
    length = hypot(dx, dy)
    ux, uy = dx/length, dy/length
    bx, by = x - tip*ux, y - tip*uy
    coords = " ".join(f"{a},{b}" for a,b in [*points[:-1], (bx, by)])
    element(parent, "polyline", points=coords, stroke=color, stroke_width=width, fill="none")
    path(parent, f"M{x},{y} L{bx-half*uy},{by+half*ux} {bx+half*uy},{by-half*ux} Z", color)


def bus(parent, x, top, bottom):
    path(parent, f"M{x},{top} l19,19.3 h-13.25 v{bottom-top-19.3} h-12.35 V{top+19.3} h-12.4 Z",
         "bus", "ink", LAYOUT["outline"])


def gear(parent, cx, cy):
    """Eight radial teeth on the gear and a spanner across its hub."""
    g = element(parent, "g", transform=f"translate({cx} {cy})", stroke_linejoin="round")
    def point(radius, deg):
        return f"{radius*cos(radians(deg)):.3f},{radius*sin(radians(deg)):.3f}"
    segments = ["M" + point(21.8, -18)]
    for i in range(8):
        a = 45*i
        for angle, radius in [(-15, 22), (-12, 26), (-9, 26.6), (9, 26.6),
                              (12, 26), (15, 22), (18, 21.8)]:
            segments.append("L" + point(radius, a+angle))
        segments.append("A21.8,21.8 0 0 1 " + point(21.8, a+27))
    path(g, " ".join(segments)+" Z", "paper", "icon", 1.9)
    element(g, "circle", cx=0, cy=0, r=16.15, fill="none", stroke="icon", stroke_width=1.9)
    path(g, "M-3.4,-11.2 C5.4,-14 13.5,-6.6 11.2,3.3 L20.7,12.8 "
         "C31,15.2 28.6,28 19.5,27.3 Q14.3,27.1 12.3,20.7 L2.7,11.1 "
         "C-6.8,13.6 -13.6,6.1 -11.2,-3.4 L-4,4 L2.4,2.6 L4.1,-3.5 Z",
         "paper", "icon", 1.9)
    element(g, "circle", cx=20, cy=20, r=2.7, fill="paper", stroke="icon", stroke_width=1.7)


def settings(root):
    g = group(root, "compilation-settings")
    path(g, "M211,341.85 H21.24 V87.85 H282.17 V292", stroke="ink", width=2.5)
    for y, key, value_x, value in SETTINGS:
        box_y = y-10
        element(g, "rect", x=34.8, y=box_y, width=9, height=9, rx=.7,
                fill="paper", stroke="accent", stroke_width=1.15)
        label(g, 56.5, y, key, 18.08, color="accent", italic=True)
        if value:
            label(g, value_x, y, value, 18, italic=value=="128")
    label(g, 56.15, 257.9, "priority-based encoding", 18.06)
    gear(group(g, "settings-icon"), 247.1, 330.85)


def math_label(g, x, y, parts, size=20, offsets=None):
    """Baseline-adjusted subscripts remain independently editable text spans."""
    node = label(g, x, y, "", size, italic=True, family="math")
    node.set("xml:space", "preserve")
    node.set("letter-spacing", "0.95")
    for i, (content, sub) in enumerate(parts):
        span = element(node, "tspan", y=y+4 if sub else y,
                       font_size=size*.76 if sub else size)
        if offsets:
            span.set("x", str(x + offsets[i]))
        if content == "CAM":
            span.set("font-size", "18.3")
            span.set("letter-spacing", "0.35")
        if content == "depth":
            span.set("font-size", "21.1")
        if content in ("<", ">"):
            span.set("font-family", FONTS["sans"])
            span.set("font-style", "normal")
        span.text = content


def connections(root):
    g = group(root, "configuration-routes")
    arrow(g, [(283.4,105.3),(658.6,105.3)], "accent", 2.5, 10, 5)
    arrow(g, [(621.25,263),(621.25,168.8),(657.4,168.8)], "accent", 2.5, 10, 5)
    label(g, 334.35, 132.1, "Configure before compilation", 18.16, color="accent")
    label(g, 453.8, 182.9, "Runtime configure", 18.16, color="accent")
    math_label(g, 411.5, 232, [("CAM",False),("depth",False),("=",False),("L",False),("a",True)], offsets=[0,48.3,110.5,136.2,147.5])
    arrow(g, [(566.6,225.8),(619,225.8)],width=1.55,tip=10,half=5)
    g = group(root, "kernel-dataflow")
    arrow(g, [(454,295.2),(519.8,295.2)])
    arrow(g, [(722.8,295.2),(797.5,295.2)])
    arrow(g, [(481.15,341.5),(481.15,297.4)],width=1.6,tip=10,half=5)
    arrow(g, [(830.7,263),(830.7,206.6)])
    arrow(g, [(925.6,263),(925.25,171.45),(861.6,171.45)])
    label(g, 839.8, 244.1, "Update", 18.15, color="accent")
    label(g, 879.8, 160, "Search", 18.15, color="accent")
    math_label(g, 774.3, 247, [("List",False),("a",True)],18.5)
    math_label(g, 942, 221, [("List",False),("b",True)],18.5)
    path(g, "M862.8,100.9 H985.1 V87.8 L1004.4,107 L985.1,126 V113 H862.8 Z",
         "bus","ink",2.5)
    label(g, 886.8, 91, "Outputs",19.82)


def build():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}")
    element(root,"title").text = "System architecture of CAM-based triangle counting"
    element(root,"rect",width=w,height=h,fill="paper")
    g = group(root, "system-boundary")
    x, y, w, h = LAYOUT["system"]
    # Each side begins at a different phase in the rectangular dash pattern.
    for d, offset in [(f"M{x},{y} h{w}", .53), (f"M{x},{y+h} h{w}", -.05),
                      (f"M{x},{y} v{h}", 7.4), (f"M{x+w},{y} v{h}", 2.25)]:
        path(g, d, stroke="ink", width=LAYOUT["outline"],
             stroke_dasharray="7.44 2.48", stroke_dashoffset=offset)
    label(g, 304.35, 58.05, "Triangle Counting", 26.47)
    settings(root)
    connections(root)
    cam = group(root, "cam-unit")
    box(cam, LAYOUT["cam"], "cam","rim")
    label(cam,760.1,144.1,"CAM unit",23.18,"middle")
    for name,x,width,lines,port,bottom in KERNELS:
        g = group(root, "load-"+name)
        box(g,(x,LAYOUT["kernel_y"],width,LAYOUT["kernel_height"]))
        for y, content in lines:
            label(g,x+width/2,y,content,19.85,"middle")
        bus(g, port,334.25,bottom)
    g = group(root, "memory-operands")
    def pair(x, y, first, second, a, b, offsets):
        math_label(g,x,y,[("<",False),(first,False),(a,True),(",",False),
                          (second,False),(b,True),(">",False)], offsets=offsets)
    pair(439.4,365.9,"V","V","a","b",[0,11.1,25.4,35.8,44.0,57.5,71.0])
    pair(652.5,355.9,"O","L","a","a",[0,11.5,26.5,37.3,45.8,57.4,71.2])
    pair(652.5,380.9,"O","L","b","b",[0,11.5,26.5,37.3,45.8,57.4,71.2])
    pair(860.8,374.9,"List","List","a","b",[0,12.0,49.0,59.6,68.3,105.8,119.0])
    g = group(root,"off-chip-memory")
    box(g,LAYOUT["memory"],"memory")
    label(g,649.9,437.2,"Off-chip memory",23.05,"middle")
    return root


if __name__ == "__main__":
    drawing = build()
    ET.indent(drawing)
    # Avoid introducing whitespace between adjacent math spans.
    for node in drawing.iter("text"):
        if len(node):
            node.text = None
            for span in node:
                span.tail = None
    ET.ElementTree(drawing).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                                  xml_declaration=True)
