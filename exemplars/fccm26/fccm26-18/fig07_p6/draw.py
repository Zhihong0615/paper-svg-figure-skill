"""Editable SVG reconstruction of the LUTLinear hardware diagram (FCCM Fig. 7)."""
from pathlib import Path
from math import atan2, degrees, hypot
from xml.etree import ElementTree as ET

PALETTE = {
    "white": "#ffffff", "black": "#000000", "blue": "#dae8fc", "blue_edge": "#6c8ebf",
    "green": "#d5e8d4", "green_edge": "#82b366", "reader": "#647687",
    "reader_edge": "#314354", "purple": "#e1d5e7", "purple_edge": "#9673a6",
    "red": "#f8cecc", "red_edge": "#b85450", "gold": "#fff2cc",
    "gold_edge": "#d6b656", "gray_edge": "#666666",
}
FONTS = {"sans": "Liberation Sans"}
LAYOUT = {
    "width": 2163, "height": 649, "dpe_columns": (201.5, 307, 430.5),
    "dpe_rows": (150, 270.2, 365.5), "engine_rows": (108.5, 211.6, 354.2),
    "register_columns": (1563, 1748.7), "caption_baseline": 621.8,
}
CENTROIDS = (("#202020", "#7c7c7c", "#e4e4e4"),
             ("#d7d7d7", "#444444", "#9a9a9a"),
             ("#f5f5f5", "#d4d4d4", "#7a7a7a"))


def color(key):
    return PALETTE.get(key, key)


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def box(g, x, y, width, height, fill, edge, weight=3.2, **attrs):
    return node(g, "rect", x=x, y=y, width=width, height=height, fill=color(fill),
                stroke=color(edge), stroke_width=weight, **attrs)


def label(g, x, y, s, size, ink="black", rotation=0):
    attrs = {"transform": f"rotate({rotation} {x} {y})"} if rotation else {}
    node(g, "text", x=x, y=y, font_size=size, text_anchor="middle",
         fill=color(ink), **attrs).text = s


def lines(g, pts, ink="black", width=1.6, **attrs):
    node(g, "polyline", points=" ".join(f"{x},{y}" for x, y in pts),
         stroke=color(ink), fill="none", stroke_width=width, **attrs)


def arrow(g, pts, ink="black", width=1.6):
    node(g, "polyline", points=" ".join(f"{x},{y}" for x, y in pts),
         stroke=color(ink), fill="none", stroke_width=width, marker_end=f"url(#{ink}-tip)")


def broad_arrow(g, start, end):
    x, y = start
    dx, dy = end[0]-x, end[1]-y
    length = hypot(dx, dy)
    neck = length-18.5
    node(g, "polygon", transform=f"translate({x} {y}) rotate({degrees(atan2(dy, dx))})",
         points=f"0,-4 {neck},-4 {neck},-10 {length},0 {neck},10 {neck},4 0,4",
         fill=color("gold"), stroke=color("gold_edge"), stroke_width=1.6)


def callout(g, x, y, w, h, r, ink):
    box(g, x, y, w, h, "none", ink, rx=r, stroke_dasharray="9.49 9.49")


def search_detail(root):
    g = group(root, "centroid-search-detail")
    callout(g, 21.6, 61, 700.4, 443.6, 66.5, "blue_edge")
    box(g, 90.2, 239.2, 15.8, 63.6, "red", "red_edge", 1.6)
    label(g, 67.4, 271, "Input Vector", 30.1, rotation=-90)
    lines(g, [(106,271),(138.5,271)])
    for r, cy in enumerate(LAYOUT["dpe_rows"]):
        row = group(g, f"distance-chain-{r+1}")
        arrow(row, [(138.5,271),(138.5,cy+.5),(169.5,cy+.5)])
        for c, cx in enumerate(LAYOUT["dpe_columns"]):
            y = cy - (1.6 if c==2 else 0)
            box(row, cx-31.6, y-23.8, 63.2, 47.6, "blue", "blue_edge")
            label(row, cx+0.4, y+(7.9 if r and c==0 else 9.3), "dPE",
                  27 if r and c==0 else 25.4)
            by = (190,310.3,405.5)[r]
            box(row, cx-31.6, by, 63.2, 15.9, CENTROIDS[r][c], "gray_edge", 1.6)
            arrow(row, [(cx,by),(cx,y+23.8)])
            if c<2:
                broad_arrow(row,(cx+28,y), ((275 if c==0 else 382.6),y-0.3))
        label(row,388,cy+4.5,"⋮",16)
    for x in LAYOUT["dpe_columns"]:
        label(g,x,229,"...",19)
    for x in (208,303,430):
        arrow(g,[(284,450),(x,426)],"blue_edge")
    label(g,284,474.5,"centroids",27)
    label(g,362.8,95.9,"distance",23.7)
    label(g,362.8,125,"& index",23.7)
    for start,end in [((463,141.5),(525,182)),((463,269.6),(525,332.7)),
                      ((463,374),(525,332.7)),((557.5,182.8),(620,254.8)),
                      ((565.5,334.5),(620,255))]:
        broad_arrow(g,start,end)
    for x,y in [(525.8,142.8),(525.8,293.1),(620.8,215.6)]:
        box(g,x,y,31.7,79.1,"white","black",1.6)
        label(g,x+24.6,y+38.5,"argmin",23.7,rotation=-90)
    arrow(g,[(652.5,255),(708.4,255)])
    label(g,682.4,301.7,"Min",27)
    label(g,682.4,335,"Index",27)


def reader(g, x, y, w, h, labels, size, rotate=False):
    box(g,x,y,w,h,"reader","reader_edge",1.6)
    cx, cy = x+w/2, y+h/2-(1.7 if rotate else 0)
    textgroup = node(g,"g",transform=f"translate({cx} {cy}) rotate({-90 if rotate else 0})")
    for i,s in enumerate(labels):
        label(textgroup,0,(i-.5)*size*1.23+size*.34,s,size,"white")


def engine(root):
    g = group(root,"lutlinear-engine")
    for x,top,bottom in [(927.9,86,211.5),(956,275,354),
                         (1220.7,86,211.6),(1256.1,86,354.2)]:
        arrow(g,[(x,top),(x,bottom)])
    lines(g,[(953.5,86),(953.5,211.5)])
    for y,h in [(145,103.2),(287.6,103.1)]:
        reader(g,742.5,y,63.3,h,["Input","Reader"],27,True)
    for y,route in [(141,196.5),(244.2,196.5),(386.6,339.1)]:
        arrow(g,[(806,route),(817.4,route),(817.4,y),(848.3,y)])
    reader(g,876.8,22.4,102.9,63.4,["Centroid","Reader"],25.4)
    reader(g,1149.5,22.4,142.4,63.4,["LUT + Weight","Idx Reader"],22.2)
    for i,y in enumerate(LAYOUT["engine_rows"]):
        row = group(g,f"engine-lane-{i+1}")
        box(row,848.4,y,158.1,63.5,"blue","blue_edge")
        label(row,927.5,y+44.7,"BPCSU",31.7)
        arrow(row,[(1008,y+32.5),(1116.7,y+32.5)])
        box(row,1116.7,y,205.9,63.5,"green","green_edge")
        label(row,1219.7,y+44.7,"2D-PSum",31.7)
    for x in [903.3,1184.5]:
        arrow(g,[(x-1,86.6),(x,113.2)])
    label(g,1054,130.7,"Idx FIFO",19)
    for x in (927,1220):
        label(g,x,305,"...",19)
    for x,y,by,ey in [(1169,192.6,173.5,211.3),(1173,287.5,276,307.3),
                       (1173,339,323,357.6),(1173,430.2,415,448.7)]:
        arrow(g,[(x,by),(x,ey)],"green_edge")
        node(g,"circle",cx=1145.5,cy=y,r=11.9,stroke="black",stroke_width=1.6,fill="none")
        lines(g,[(1133.6,y),(1157.4,y)])
        lines(g,[(1145.5,y-11.9),(1145.5,y+11.9)])
    box(g,1116.7,449.1,205.9,63.4,"purple","purple_edge")
    label(g,1219.7,493.6,"Accumulator",31.7)
    arrow(g,[(1220.7,514),(1220.7,528)])
    box(g,1116.7,528.4,205.9,31.7,"red","red_edge")
    label(g,1220,552.2,"Dequantizer",27)
    label(g,1009,490.4,"Exec. Ctrl",25.4)
    arrow(g,[(1074.4,481.5),(1116.7,481.5)])


def psum_detail(root):
    g=group(root,"prefix-sum-detail")
    callout(g,1470.2,21.6,574.2,538.3,80.8,"green_edge")
    for x,y in [(1487,69.5),(1487,295.5)]:
        box(g,x,y,50.8 if y<100 else 67.9,67.4,"white","black")
    label(g,1512.5,97.7,"Idx",25.4)
    label(g,1512.5,129.4,"Reg.",25.4)
    label(g,1521,322.6,"w_Idx",25.4)
    label(g,1521,354.3,"Reg.",25.4)
    for y in [99.4,330]:
        arrow(g,[(1403.4,y),(1486.9,y)])
    label(g,1436,137.3,"Idx FIFO",23.7)
    label(g,1428,284.7,"weight",25.4)
    label(g,1428,316.4,"Idx FIFO",25.4)
    box(g,1588.4,50.1,337.8,106.3,"green","green_edge")
    label(g,1757.5,116.6,"2D LUT Buffer",31.7)
    broad_arrow(g,(1539,99.4),(1588.5,100.3))
    for i,x in enumerate(LAYOUT["register_columns"]):
        bank=group(g,f"lut-bank-{i+1}")
        for offset in [38.8,76.8,115]:
            lines(bank,[(x+offset,236),(x+offset,259)])
        for y in [194.3,258.2]:
            box(bank,x,y,152,42.6,"white","black")
            label(bank,x+76,y+29.9,"LUT Row Reg.",22.2)
        for offset in [41.5,76.8,115]:
            arrow(bank,[(x+offset,301),(x+offset,336 if offset<76 else 317)])
        long_x = x + (101.5 if i else 95.4)
        broad_arrow(bank,(long_x,148.2 if i else 157.5),
                    (long_x-.8,260 if i else 256.4))
        short_x = x + (51.3 if i else 60)
        broad_arrow(bank,(short_x,148.2),(short_x,204.5))
    broad_arrow(g,(1555,348.9),(1756.6,349))
    broad_arrow(g,(1555,329.5),(1588.4,331))
    for i,base in enumerate([1563.4,1749.2]):
        mux=group(g,f"value-copy-muxes-{i+1}")
        for offset in [51,76.3,101.7]:
            arrow(mux,[(base+offset,333),(base+offset,400.8)])
        for dx, y in [(50.7,316.5),(25.3,325.3),(0,337.8)]:
            x=base+dx
            node(mux,"polygon",points=f"{x},{y} {x+101.6},{y} {x+85.7},{y+23.2} {x+15.9},{y+23.2}",
                 fill=color("purple"),stroke=color("purple_edge"),stroke_width=1.6)
    label(g,1968.5,339.8,"Value Copy",27)
    label(g,1968.5,373.2,"Multiplexers",27)
    for y,s in [(401.3,"Expanded Output Reg."),(473.2,"Cascaded Output Reg.")]:
        box(g,1529.2,y,405.4,42.5,"white","black")
        label(g,1731.8,y+30.8,s,28.45)
        arrow(g,[(1935,y+21.9),(1959.9,y+21.9)])
    box(g,1959.9,401.3,67.7,115.6,"blue","blue_edge")
    for y,s in [(450.7,"SIMD"),(484,"Adder")]:
        label(g,1993.7,y,s,27)
    for x,y,end in [(1449,496.6,1528.3),(2029,458.9,2095)]:
        arrow(g,[(x,y),(end,y)],"cascade",3.2)
    for x,y,s in [(1434.1,528.3,"From Previous"),(1434.1,561.6,"2D-PSum"),
                  (2085.1,530,"To Next"),(2085.1,563.2,"2D-PSum")]:
        label(g,x,y,s,27)


def generate():
    w,h = LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}",attrib={"font-family":FONTS["sans"]})
    node(root,"title").text="LUTLinear engine and its centroid search and prefix-sum units"
    defs=node(root,"defs")
    PALETTE["cascade"]=PALETTE["green_edge"]
    for ink in ["black","blue_edge","green_edge","cascade"]:
        scale=1.45 if ink=="cascade" else 1
        marker=node(defs,"marker",id=f"{ink}-tip",markerUnits="userSpaceOnUse",
                    markerWidth=14*scale,markerHeight=14*scale,refX=14,refY=7,orient="auto",viewBox="0 0 14 14")
        node(marker,"path",d="M0 0 L14 7 L0 14 L3.8 7 Z",fill=color(ink))
    node(root,"rect",width=w,height=h,fill="white")
    search_detail(root)
    engine(root)
    psum_detail(root)
    zoom=group(root,"detail-leaders")
    for a,b,ink in [((697,75),(848.4,211.6),"blue_edge"),((717.4,469),(848.4,275),"blue_edge"),
                    ((1322.6,211.6),(1493,44),"green_edge"),((1322.6,275),(1475,507),"green_edge")]:
        lines(zoom,[a,b],ink,3.2,stroke_dasharray="9.49 9.49")
    caps=group(root,"panel-titles")
    for x,s in [(375.5,"(a) BPCSU"),(1077.5,"(b) LUTLinear Engine"),(1750,"(c) 2D LUT PSum Engine")]:
        label(caps,x,LAYOUT["caption_baseline"],s,30)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    generate()
