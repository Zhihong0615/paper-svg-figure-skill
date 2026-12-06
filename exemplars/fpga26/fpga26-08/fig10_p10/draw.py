"""Rebuild Figure 10 from its shared resource and timing series (standard library)."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "text": "#262626", "heading": "#000000",
    "lsq": "#C23B22", "ours": "#1F77B4", "grid": "#D0D1D0",
    "spine": "#CCCDCC", "legend": "#CCCCCC",
}
FONTS = {"sans": "Liberation Sans", "serif": "Nimbus Roman"}
LAYOUT = {
    "canvas": (2106, 1600), "left": (81.047, 773.197, 1477.260),
    "top": 28.022, "row_pitch": 535.004, "height": 363.212,
    "width": ((573.072, 584.984, 584.984), (561.179, 579.513, 584.984),
              (573.072, 584.984, 584.984)),
    "caption_center": (348.0, 1052.1, 1756.2),
    "legend_size": (284.125, 67.528),
}
X_TICK_STEPS = (250, 1000, 250)
X_LIMITS = (2750, 9000, 2750)
Y_LIMITS = (45, 9, 9)
RESOURCES = ("Slice Count", "LUT Count", "FF Count")
METRICS = ("Execution Time (μs)", "Cycles (k)", "Critical Path (ns)")
TITLES = ("Execution Time", "Clock Cycles", "CP")
SERIES = {
    "lsq": {
        "name": "LSQ-Based Approach",
        "resource": ((377,538,752,964,1379,1762,2266,2428),
                     (1076,1546,2331,3066,4638,6103,7956,8690),
                     (992,1076,1327,1506,1759,1984,2242,2457)),
        "cycles": (8521,3273,2203,1661,1346,1137,1058,1058),
        "cp": (3.62,6.04,6.48,6.60,6.70,6.89,6.82,7.30),
    },
    "ours": {
        "name": "Our Approach",
        "resource": ((298,339,382,449,490,579,642,700,782),
                     (861,1030,1167,1433,1515,1786,2001,2229,2508),
                     (701,787,903,1080,1157,1339,1480,1622,1817)),
        "cycles": (8011,4022,2695,2036,1639,1377,1191,1054,1055),
        "cp": (5.26,5.33,5.35,5.26,7.31,7.44,7.62,7.67,7.76),
    },
}
# Annotation offsets use the chart's original typographic unit (about 1.07 px).
LSQ_OFFSETS = (
    [(0,-2)]*4 + [(-8,-10),(-12,-10),(-28,-15),(-6,-10)],
    [(0,-2),(2,-2),(2,-2),(0,-2),(-12,-10),(-12,-10),(-30,-10),(-8,-10)],
    [(8,5),(-2,18),(-2,18),(-4,18),(-15,18),(-20,18),(-25,18),(-12,18)],
    [(0,-5)]*6 + [(-20,-5),(0,-5)],
    [(0,-2)]*4 + [(-8,-10),(-12,-10),(-28,-10),(-6,-10)],
    [(8,5),(0,14),(-2,14),(-4,14),(-15,18),(-15,18),(-25,18),(-12,18)],
    [(-6,-8),(-3,-8),(-6,-8),(-6,-8),(-20,-10),(-11,-10),(-8,-10),(3,-10)],
    [(-6,-8),(0,-8),(-6,-8),(-6,-8),(-20,-10),(-11,-10),(-8,-10),(3,-10)],
    [(8,5),(0,18),(-16,19),(-12,18),(-26,18),(-17,18),(-13,18),(-12,18)],
)
TIME_LABELS = [(-12,0)]*3 + [(-10,18),(-2,20)] + [(-5,16)]*4
CYCLE_LABELS = [(-15,14)]*2 + [(-14,14)]*4 + [(-13,14),(-10,14),(-8,14)]
CP_LABELS = [(-5,-9)]*3 + [(-10,-9)] + [(-5,-9)]*5
FF_LABELS = [(-15,8)]*4 + [(-5,16),(-15,12),(-15,12),(-13,14),(-13,14)]
OUR_OFFSETS = (TIME_LABELS,CYCLE_LABELS,CP_LABELS)*2 + (
    FF_LABELS, FF_LABELS, CP_LABELS[:3]+[(-12,-9)]+CP_LABELS[4:],
)


def node(parent, tag, **attrs):
    def value(v):
        return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_","-"):value(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def label(parent, x, y, content, size, anchor="start", color="text", **style):
    item = node(parent, "text", x=x, y=y, font_size=size, text_anchor=anchor,
                fill=PALETTE[color], **style)
    if isinstance(content, int) and size==21.406:
        # Match the printed sans-serif numeral height and tabular advances.
        item.set("transform", f"translate({x} {y}) scale(.995 1.022) translate({-x} {-y})")
    item.text = str(content)
    return item


def line(parent, x, y, xx, yy, color, width):
    node(parent, "line", x1=x, y1=y, x2=xx, y2=yy, stroke=PALETTE[color],
         stroke_width=width)


def marker(parent, name, x, y, radius, legend=False):
    edge = name if legend else "paper"
    style = dict(fill=PALETTE[name], stroke=PALETTE[edge],
                 stroke_width=1.07 if legend else (0.938 if name=="lsq" else 0.856))
    if name=="lsq":
        node(parent, "polygon", points=f"{x},{y-radius} {x-radius},{y+radius} {x+radius},{y+radius}", **style)
    else:
        node(parent, "circle", cx=x, cy=y, r=radius, **style)


def grid_paints(root):
    """A one-pixel edge ramp gives thin grid rules consistent optical weight."""
    defs = node(root, "defs")
    for name, horizontal in (("vertical", True), ("horizontal", False)):
        paint = node(defs, "linearGradient", id=f"grid-{name}", x2=int(horizontal),
                     y2=int(not horizontal))
        # Coverage of a 1.284 px rule averaged over a one-pixel footprint.
        for distance, opacity in ((-1.65,0),(-1.190,0),(-.190,1),
                                  (.127,1),(1.127,0),(1.65,0)):
            if name == "horizontal" and -1.6 < distance < 0:
                distance += .026
            node(paint, "stop", offset=(distance+1.65)/3.30,
                 stop_color=PALETTE["grid"], stop_opacity=opacity)


def axes(panel, prefix, row, col, box):
    x,y,w,h = box
    nx = X_LIMITS[row] // X_TICK_STEPS[row]
    grid = group(panel, prefix+"-grid")
    # The source clips the outer grid strokes to the frame.
    clip = node(panel, "clipPath", id=prefix+"-frame")
    node(clip, "rect", x=x,y=int(y),width=int(x+w+1)-x,height=h+1)
    grid.set("clip-path", f"url(#{prefix}-frame)")
    ticks = group(panel, prefix+"-ticks")
    for i in range(nx+1):
        xx = x+w*i/nx
        node(grid,"rect",x=xx-1.65,y=y,width=3.30,height=h,fill="url(#grid-vertical)")
        if i:
            label(ticks,xx,y+h+23.78,i*X_TICK_STEPS[row],21.406,"middle")
    for i in range(10):
        yy = y+h*(1-i/9)
        node(grid,"rect",x=x,y=yy-1.65,width=w,height=3.30,fill="url(#grid-horizontal)")
        label(ticks,x-8.89,yy+7.26,i*(Y_LIMITS[col]//9),21.406,"end")
    line(panel,x,y,x,y+h,"spine",1.07)
    line(panel,x,y+h,x+w,y+h,"spine",1.07)
    label(ticks,x+w/2,y+h+50.68,RESOURCES[row],25.687,"middle")
    tx,ty = x-(42.38 if col==0 else 30.47),y+h/2
    label(ticks,tx,ty,METRICS[col],25.687,"middle",transform=f"rotate(-90 {tx} {ty})")


def series(panel, prefix, name, row, col, box):
    x,y,w,h = box
    data = SERIES[name]
    pts = []
    for resource,cycles,cp in zip(data["resource"][row],data["cycles"],data["cp"]):
        val = (cycles*cp/1000,cycles/1000,cp)[col]
        pts.append((x+w*resource/X_LIMITS[row],y+h*(1-val/Y_LIMITS[col])))
    layer = group(panel,prefix+"-"+name)
    for xx,yy in pts:
        marker(layer,name,xx,yy,5.862 if name=="lsq" else 5.351)
    node(layer,"polyline",points=" ".join(f"{xx:.3f},{yy:.3f}" for xx,yy in pts),
         fill="none",stroke=PALETTE[name],stroke_width=1.498,stroke_linejoin="round")
    labels = group(layer,prefix+"-"+name+"-labels")
    offsets = (LSQ_OFFSETS if name=="lsq" else OUR_OFFSETS)[row*3+col]
    for i,((xx,yy),(dx,dy)) in enumerate(zip(pts,offsets)):
        param = 2*(i+1)
        text = f"({param},{param})" if name=="lsq" else str(i)
        label(labels,xx+dx*1.0703,yy+dy*1.0703,text,17.125,color=name)


def legend(panel, prefix, col, box):
    x,y,w,h = box
    lw,lh = LAYOUT["legend_size"]
    left = x+w-10.703-lw
    top = y+(h-lh-10.703 if col==2 else 10.703)
    layer = group(panel,prefix+"-legend")
    node(layer,"rect",x=left,y=top,width=lw,height=lh,rx=4.281,fill=PALETTE["paper"],
         stroke=PALETTE["legend"],stroke_width=.856,opacity=.775)
    for i,name in enumerate(SERIES):
        yy = top+16.69+i*30.553
        line(layer,left+8.56,yy,left+51.37,yy,name,1.498)
        marker(layer,name,left+29.97,yy,5.351,legend=True)
        label(layer,left+69.1,yy+7.35,SERIES[name]["name"],21.406)


# Advances in pixels preserve the typeset caption spacing in the substitute serif.
CAPTION_ADVANCE = {
    " ": 8.30, "(": 10.06, ")": 10.46, ".": 8.10,
    "a": 16.80, "b": 18.00, "c": 15.14, "d": 18.63, "e": 16.24,
    "f": 15.51, "g": 17.30, "h": 20.56, "i": 10.69, "k": 20.36,
    "l": 10.79, "m": 30.05, "n": 20.46, "o": 18.30, "s": 14.18,
    "t": 11.89, "u": 19.86, "v": 17.57, "x": 18.63, "y": 18.26,
    "C": 23.45, "E": 20.22, "F": 18.10, "L": 19.16, "P": 20.39,
    "S": 16.74, "T": 21.65, "U": 25.54,
}
CAPTION_KERN = {"(b":0.80,"(c":-0.16,"(d":-0.16,"(e":-0.16,"(f":0.40,
                "(h":0.80,"(i":0.40,"ex":0.23,"ec":0.23,"oc":0.23}


def caption(panel, center, baseline, content):
    positions = []
    advance = 0
    for index,char in enumerate(content):
        positions.append(advance)
        advance += CAPTION_ADVANCE.get(char,17) + CAPTION_KERN.get(content[index:index+2],0)
    origin = center-advance/2+.70
    item = label(panel,origin,baseline,content,33.209,color="heading",
                 font_family=FONTS["serif"],font_weight="bold")
    item.set("transform",f"translate(0 {baseline-.40}) scale(1 .953) translate(0 {-baseline})")
    item.set("x", " ".join(f"{origin+v:.2f}" for v in positions))


def draw():
    width,height = LAYOUT["canvas"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(width),height=str(height),
                      viewBox=f"0 0 {width} {height}", attrib={"font-family":FONTS["sans"]})
    node(root,"title").text = "Timing and area of Histogram implementations"
    node(root,"rect",x=0,y=0,width=width,height=height,fill=PALETTE["paper"])
    grid_paints(root)
    for row,resource in enumerate(RESOURCES):
        for col,title in enumerate(TITLES):
            letter = chr(ord("a")+3*row+col)
            prefix = "panel-"+letter
            panel = group(root,prefix)
            box = (LAYOUT["left"][col],LAYOUT["top"]+row*LAYOUT["row_pitch"],
                   LAYOUT["width"][row][col],LAYOUT["height"])
            axes(panel,prefix,row,col,box)
            for name in SERIES:
                series(panel,prefix,name,row,col,box)
            legend(panel,prefix,col,box)
            caption(panel,LAYOUT["caption_center"][col],502.412+row*LAYOUT["row_pitch"],
                    f"({letter}) {title} vs. {resource}")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    draw()
