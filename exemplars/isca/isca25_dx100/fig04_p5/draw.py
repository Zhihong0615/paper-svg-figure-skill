"""Parametric reconstruction of DX100 Fig. 4. Run with Python 3.9+."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff", "ink": "#000000", "panel": "#f2f2f2",
    "header": "#d9d9d9", "frame": "#042433", "red": "#fbb4ae",
    "green": "#cceac4", "orange": "#fdd9a6", "blue": "#b3cde3",
    "sram_blue": "#b4cde4", "prev_red": "#9e716e",
    "prev_green": "#8a9e87", "prev_orange": "#a68e71",
}
FONTS = {"serif": "Nimbus Roman", "heading": "Liberation Serif", "index": "Liberation Mono",
         "label": 31.72, "title": 38.05}
LAYOUT = {
    "canvas": (926, 835), "row_panel": (21.5, 21.04, 407.75, 396.87),
    "word_panel": (422.62, 21.04, 904.32, 441.75),
    "slice_panel": [(21.5,413.5),(362.83,415.02),(362.83,455.23),
                    (901.54,455.23),(901.54,814.15),(21.5,814.15)],
    "bcam": (31.9,471.6,265.0,803.4), "sram": (284.17,471.6,890.83,803.4),
    "slice_side": 159.95, "slice_origins": [(233.12,119.71),(199.3,153.87),(181.3,171.1)],
    "word_grid": ([549.7,596.5,631.88,717.65,844.1],[81.30,118.28,154.81,191.91,228.91,265.56,302.58,339.08,375.72,412.73]),
    "row_grid": ([40.7,76.35,112.18,257.18],[523.5,560.25,597.25,634.25,670.90,707.81,744.96]),
    "first_column": ([294.68,329.2,363.8,398.65,486.23,571.06],[523.5,560.25,597.25,634.25,670.90,707.81,744.96]),
    "last_column": ([607.3,641.92,677.0,711.5,796.25,881.13],[522.47,559.41,596.44,633.44,670.25,707.60,744.30]),
}
ROW_DATA = [
    ["V","S","RO"], ["1","1","0×010A"], ["0","–","–"],
    ["1","1","0×40E1"], ["1","0","0×7101"], ["1","0","0×F0B1"],
]
COLUMN_HEADER = ["V","S","H","CO","Tail i"]
COLUMNS = [
    [COLUMN_HEADER, ["1","1","1","0×42","7"], ["–"]*5,
     ["1","1","0","0×7E","5"], ["1","0","0","0×0A","6"], ["1","0","1","0×21","3"]],
    [COLUMN_HEADER, ["1","1","0","0×83","21"], ["–"]*5,
     ["1","0","1","0×36","123"], ["1","0","0","0×2A","52"], ["0","–","–","–","–"]],
]
WORDS = [(4,"–"),(15,"–"),(13,"–"),(7,"–"),(10,2),(6,1),(0,0),(12,4)]
TAIL_COLORS = {3:"blue", 5:"green", 6:"orange", 7:"red"}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, bounds, fill, stroke=None, width=2.4):
    x,y,r,b = bounds
    return element(g,"rect",x=x,y=y,width=r-x,height=b-y,fill=PALETTE[fill],
                   stroke=PALETTE[stroke] if stroke else "none",stroke_width=width)


def points(vertices):
    return " ".join(f"{x:.3f},{y:.3f}" for x,y in vertices)


def line(g, vertices, color="ink", width=2.4, **attrs):
    return element(g,"polyline",points=points(vertices),fill="none",
                   stroke=PALETTE[color],stroke_width=width,**attrs)


def arrow(g, vertices, color="ink", both=False):
    """Shorten the shaft under each triangular tip, including diagonal tips."""
    shaft = list(vertices)
    for i,j in ([(-1,-2),(0,1)] if both else [(-1,-2)]):
        x,y = vertices[i]
        dx,dy = x-vertices[j][0], y-vertices[j][1]
        length = hypot(dx,dy)
        u,v = dx/length,dy/length
        bx,by = x-9.6*u,y-9.6*v
        shaft[i] = (bx+u,by+v)
        head = [(x,y),(bx-4.8*v,by+4.8*u),(bx+4.8*v,by-4.8*u)]
        element(g,"polygon",points=points(head),fill=PALETTE[color])
    line(g,shaft,color)


def label(g,x,y,value,size=None,face="serif"):
    if isinstance(value,str) and value.startswith("0×"):
        # Split the typeset address around the thin diagonal cross.
        suffix = value[2:]
        em = FONTS["label"]
        widths = {"A": .722, "B": .667, "E": .611, "F": .556}
        tail_width = em*sum(widths.get(ch,.5) for ch in suffix)
        left = x-(em*.5+18+tail_width)/2
        label(g,left+em*.25,y,"0")
        cross(g,left+em*.5+9,y-7.7,7.5)
        label(g,x+(em*.5+18)/2,y,suffix)
        return
    family = FONTS["heading"] if size==FONTS["title"] or value=="0" else FONTS[face]
    t = element(g,"text",x=x,y=y,text_anchor="middle",font_family=family,
                font_size=size or FONTS["label"])
    if value in ("i","Tail i","Prev. i"):
        t.text = value[:-1]
        element(t,"tspan",font_family=FONTS["index"]).text = "i"
    else:
        t.text = str(value)


def cross(g,x,y,r):
    for slope in (-1,1):
        line(g,[(x-r,y-slope*r),(x+r,y+slope*r)],width=1.65)


def dots(g,x,y,dx=12.7,dy=0):
    for i in [-1,0,1]:
        element(g,"circle",cx=x+i*dx,cy=y+i*dy,r=3.05)


def table(parent,name,geometry,rows,baselines,colors=None,index_column=False):
    xs,ys = geometry
    top = ys[0]
    g = group(parent,name)
    height = ys[-1]-top
    box(g,(xs[0],top,xs[-1],top+height),"white")
    for i,row in enumerate(rows):
        y = ys[i]
        fill = "header" if i==0 else (colors or {}).get(i)
        if fill:
            box(g,(xs[0],y,xs[-1],ys[i+1]),fill)
        if index_column:
            box(g,(xs[0],y,xs[1],ys[i+1]),"header")
        for j,value in enumerate(row):
            center = (xs[j]+xs[j+1])/2
            if value=="–":
                dash_y = round(baselines[i]-(10.4 if index_column else 11.5)-0.5)+0.5
                line(g,[(center-10,dash_y),(center+10,dash_y)],width=1)
            else:
                label(g,center,baselines[i],value)
    for x in xs[1:-1]:
        line(g,[(x,top),(x,top+height)],width=2.55)
    for i in range(1,len(rows)):
        y = ys[i]
        line(g,[(xs[0],y),(xs[-1],y)],width=2.52)
    element(g,"rect",x=xs[0],y=top,width=xs[-1]-xs[0],height=height,
            stroke=PALETTE["ink"],stroke_width=2.4,fill="none")


def overview(root):
    g = group(root,"row-table")
    box(g,LAYOUT["row_panel"],"panel","ink",1.57)
    label(g,214.7,64,"(a) Row Table",FONTS["title"])
    for x,y,word in [(57.7,108.2,"#CH"),(144.2,108.2,"#RA"),
                     (70,142.15,"#BG"),(157.4,142.15,"#BA")]:
        label(g,x,y,word,28.85)
    cross(g,101.2,100.8,7.35)
    cross(g,186.9,99.1,8.55)
    cross(g,113.9,134.2,7.35)
    for x,y in LAYOUT["slice_origins"]:
        side = LAYOUT["slice_side"]
        box(g,(x,y,x+side,y+side),"white","ink")
    dots(g,299.8,137.0,8.8,-9)
    label(g,261.4,244.2,"Row Table",face="heading")
    label(g,261.4,282,"Slice 0")
    label(g,114.5,245.2,"64")
    label(g,114.5,282,"Rows",face="heading")
    label(g,255.4,381.1,"8 Columns")
    arrow(g,[(173.4,161.5),(223.0,113.4)],both=True)
    arrow(g,[(166.4,332.5),(166.4,172.5)],both=True)
    arrow(g,[(178.5,345.7),(338.5,345.7)],both=True)


def word_table(root):
    g = group(root,"word-table")
    box(g,LAYOUT["word_panel"],"panel","ink",1.57)
    label(g,663.4,64,"(c) Word Table",FONTS["title"])
    label(g,475.7,237,"TILE")
    label(g,475.7,273.5,"Words")
    arrow(g,[(527.5,437.5),(527.5,79.85)],both=True)
    rows = [["i","V","WO","Prev. i"]] + [[str(i),"1",str(w),str(p)] for i,(w,p) in enumerate(WORDS)]
    table(g,"word-entries",LAYOUT["word_grid"],rows,
          [111,148,185,221.7,258.8,295.9,332.9,369.1,406.0],
          {i+1:c for i,c in TAIL_COLORS.items()},True)
    links = group(g,"previous-iteration-links")
    xs,ys = LAYOUT["word_grid"]
    # Port offsets keep the two red arrows distinct where they meet word 4.
    routes = {4:(19.7,-5),5:(28.6,0),6:(39.3,0),7:(18.9,8)}
    def row_center(index):
        return (ys[index+1]+ys[index+2])/2

    for index,(lane_offset,port_offset) in routes.items():
        previous = WORDS[index][1]
        y = row_center(index)+port_offset
        dest = row_center(previous)+port_offset
        lane = xs[-1]+lane_offset
        color = "prev_"+TAIL_COLORS.get(index,"red")
        arrow(links,[(xs[-1],y),(lane,y),(lane,dest),(xs[-1]+1.55,dest)],color)
    dots(g,696.5,429.36)


def slice_detail(root):
    g = group(root,"row-table-slice")
    for start,end in [((21.5,413.1),(181.3,331)),((363,414),(341.25,331))]:
        line(g,[start,end],width=2,stroke_dasharray="7.8 6")
    element(g,"polygon",points=points(LAYOUT["slice_panel"]),fill=PALETTE["panel"],
            stroke=PALETTE["ink"],stroke_width=1.57)
    label(g,192.8,455.95,"(b) Row Table Slice",FONTS["title"])
    bcam = group(g,"bcam")
    box(bcam,LAYOUT["bcam"],"header","frame")
    label(bcam,148.65,507.12,"Row Info",face="heading")
    bases = [553.1,590.1,627,664,701.15,738.1]
    table(bcam,"row-info",LAYOUT["row_grid"],ROW_DATA,bases)
    dots(bcam,148.6,755.35)
    label(bcam,148.6,790.15,"BCAM Cell")
    sram = group(g,"sram")
    box(sram,LAYOUT["sram"],"header","frame")
    for i,(key,title,center) in enumerate([("first_column","Column 0 Info",432.7),
                                           ("last_column","Column 7 Info",744.45)]):
        label(sram,center,507.12-i,title,face="heading" if i==0 else "serif")
        fills = {r:TAIL_COLORS.get(int(row[-1])) for r,row in enumerate(COLUMNS[i])
                 if i==0 and row[-1].isdigit()}
        if i==0:
            fills[5] = "sram_blue"
        table(sram,key,LAYOUT[key],COLUMNS[i],[y-0.55*i for y in bases],fills)
    dots(sram,589.7,634.3)
    dots(sram,419.6,759.4)
    dots(sram,749.1,759.4)
    label(sram,587.4,790.15,"SRAM Cell",face="heading")


def main():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                     viewBox=f"0 0 {w} {h}")
    element(svg,"title").text = "DX100 Indirect Access unit — Row Table and Word Table"
    box(svg,(0,0,w,h),"white")
    overview(svg)
    word_table(svg)
    slice_detail(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
