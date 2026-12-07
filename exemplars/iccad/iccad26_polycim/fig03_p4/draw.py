"""Draw the three Conv1D iteration spaces of PolyCIM Figure 3."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "outline": "#3a3737",
    "plane": "#f2f2f2", "edge": "#4f5f7b", "code": "#f1f1f1",
    "dash": "#aeaaaa", "keyword": "#c55910", "operator": "#2d74b6",
    "schedule": "#8396af",
    "input": ("#a8d08d", "#ffd865", "#9cc2e5", "#c8c8c8", "#f3b082",
              "#8ea9db", "#8396af", "#be8f00", "#ffbf00", "#ff0000"),
}
FONTS = {"serif": "Liberation Serif", "sans": "Liberation Sans",
         "mono": "Liberation Mono", "math": "DejaVu Serif", "formula": "Nimbus Roman"}
LAYOUT = {
    "canvas": (2134, 406), "code_box": (213.2, 22.8, 366.5, 121),
    "kernel": 3, "tile": 4, "positions": 8,
    # Each layer specifies its lower left node and its rectangular frame.
    "layers": {
        "original": [((96.1,259.6),(96.2,175.8,307.3,84.4)),
                     ((67.6,289.2),(68.4,205.1,307.2,85.2))],
        "tile-zero": [((880.5,258.6),(880.4,174.6,131.1,84.8)),
                      ((851.7,286.4),(851.4,202.1,131.8,85.2))],
        "tile-one": [((1123.1,254.5),(1122.8,171.2,130,84)),
                     ((1095.1,283.5),(1092.5,199.1,132,84.2))],
        "affine-zero": [((1687.7,278.8),(1687.8,69.4,133,208.4)),
                        ((1653.1,314),(1653.5,102.7,134.1,214.8))],
        "affine-one": [((1937.8,280.2),(1937.8,70.5,132.8,208.6)),
                       ((1905.9,315.4),(1905.5,102.3,133.2,215.8))],
    },
    # Vertical, horizontal and oblique axis tips, followed by label origins.
    "axes": {
        "original": ((96.4,135.3),(441.5,260),(37,321),(91,123),(457,267),(19,343)),
        "tile-zero": ((880.8,134.7),(1052.7,259.3),(820.8,320.3),(875.5,125),(1059,261),(803.8,342)),
        "tile-one": ((1123.2,130),(1295.6,254.3),(1063,318),(1117.5,123),(1304,257),(1045.5,340)),
        "affine-zero": ((1687.8,40.2),(1863.2,277.6),(1627.5,343.5),(1682.5,36),(1840,304),(1609.5,335)),
        "affine-one": ((1937.9,41.5),(2113.2,279),(1876.5,346.5),(1933,37),(2091.5,305),(1856.5,339)),
    },
}
def elem(parent, tag, **attributes):
    attrs = {k.replace("_", "-"): str(v) for k,v in attributes.items()}
    return ET.SubElement(parent, tag, attrs)

def group(parent, name):
    return elem(parent, "g", id=name)

def rect(g, box, **attrs):
    x,y,w,h = box
    return elem(g,"rect",x=x,y=y,width=w,height=h,**attrs)

def label(g,x,y,value,size=26,font="serif",italic=False,**attrs):
    t = elem(g,"text",x=x,y=y,font_family=FONTS[font],font_size=size,
             font_style="italic" if italic else "normal",**attrs)
    t.text = value
    return t

def polygon(g, points, color):
    elem(g,"polygon",points=" ".join(f"{x:.3f},{y:.3f}" for x,y in points),fill=color)

def arrow(g,start,end,color="#000000",width=1.5,length=15,half=7.5):
    x,y=start
    ex,ey=end
    norm=hypot(ex-x,ey-y)
    dx,dy=(ex-x)/norm,(ey-y)/norm
    bx,by=ex-length*dx,ey-length*dy
    elem(g,"line",x1=x,y1=y,x2=bx+.5*dx,y2=by+.5*dy,stroke=color,stroke_width=width)
    polygon(g,[(ex,ey),(bx-half*dy,by+half*dx),(bx+half*dy,by-half*dx)],color)

def code_inset(svg):
    g=group(svg,"conv1d-loop")
    rect(g,LAYOUT["code_box"],fill=PALETTE["code"],stroke=PALETTE["dash"],
         stroke_width=0)
    x,y,w,h=LAYOUT["code_box"]
    for y_edge in (y,y+h):
        elem(g,"line",x1=x,y1=y_edge,x2=x+w,y2=y_edge,stroke=PALETTE["dash"],
             stroke_width=3.8,stroke_dasharray="15 11.2")
    for x_edge in (x,x+w):
        elem(g,"line",x1=x_edge,y1=y,x2=x_edge,y2=y+h,stroke=PALETTE["dash"],
             stroke_width=3.8,stroke_dasharray="15 11.2",stroke_dashoffset=10 if x_edge==x else 0)
    elem(g,"path",d="M213,83 C187,84 169,105 163,132",fill="none",
         stroke=PALETTE["dash"],stroke_width=3.8,stroke_dasharray="15 10")
    polygon(g,[(161.8,143.2),(156.8,127.3),(171.7,129.1)],PALETTE["dash"])
    for row,(var,limit) in enumerate(zip("ijk",(2,LAYOUT["positions"],LAYOUT["kernel"]))):
        x,y=220.5+13.7*row,46+30*row
        for col,s,key in [(0,"for","keyword"),(4,var,"ink"),(6,"in","operator"),(9,f"[0,{limit}):","ink")]:
            label(g,x+col*13.75-.5,y,s,23.05,"mono",fill=PALETTE[key],
                  font_weight="bold" if key!="ink" else "normal")
    label(g,260.6,136,"O[i,j] += I[j+k]*W[i,k]",22.96,"mono")

# Minor offsets of the columns and rows in the source illustration.
COL_X=(0,43.5,87,130.5,176.4,219.9,263.4,306.9)
COL_Y=(0,-1.25,-1.35,-.75,-1.25,-1.6,-1.8,-2.05)
TOP_Y=(0,-1.3,-2,-1.5,-1.5,-1.8,-2.7,-2.8)

def column_x(index):
    """Repeat the measured column spacing for wider domains."""
    block, col = divmod(index, len(COL_X))
    return block * (COL_X[-1] + 43.5) + COL_X[col]

def draw_nodes(g, origin, cols, offset, affine, back):
    ox,oy=origin
    rows=LAYOUT["kernel"] + (cols-1 if affine else 0)
    for row in range(rows):
        for col in range(cols):
            address=offset+(row if affine else row+col)
            if affine:
                x=ox+col*44.15
                y=oy-row*42 + (0,.1,.2,.4,-.1,0)[row%6]
            else:
                idx=offset+col
                x=ox+column_x(idx)-column_x(offset)-(.5 if row==2 else 0)
                offsets=TOP_Y if row==2 else COL_Y
                rise = row*41.8 - (.6 if row==1 else 0)
                y=oy-rise+offsets[idx%8]-offsets[offset%8]
                if row==1 and idx==7:
                    y-=.6
            valid=not affine or 0<=row-col<LAYOUT["kernel"]
            style={} if valid else {"stroke_dasharray":"1.0 1.4"}
            elem(g,"circle",cx=round(x,2),cy=round(y,2),r=7.45 if back else 8.25,
                 fill=PALETTE["input"][address] if valid else PALETTE["paper"],
                 stroke=PALETTE["outline"],stroke_width=1.25 if valid else 1.25,**style)

def space(svg,name,cols,offset=0,affine=False):
    g=group(svg,name)
    layers=LAYOUT["layers"][name]
    vert,horiz,depth,vl,hl,dl=LAYOUT["axes"][name]
    for i,(origin,box) in enumerate(layers):
        layer=group(g,name+("-rear" if i==0 else "-front"))
        rect(layer,box,fill=PALETTE["plane"],fill_opacity=1 if i==0 else .92,
             stroke=PALETTE["edge"],stroke_width=.95)
        if i==0:
            pivot=(vert[0],horiz[1])
            for tip in (vert,horiz,depth):
                arrow(layer,pivot,tip)
        draw_nodes(layer,origin,cols,offset,affine,i==0)
    label(g,*vl,"p" if affine else "k",italic=True)
    label(g,*dl,"i",italic=True)
    label(g,*hl,"j",italic=True)
    if name!="original":
        label(g,hl[0]+6.5,hl[1]+5,"i",19,italic=True)
        tx,ty={"tile-zero":(932.5,138),"tile-one":(1172,133),
               "affine-zero":(1747.5,42),"affine-one":(1999,44)}[name]
        label(g,tx-1.3,ty,"j",25,italic=True)
        label(g,tx+5,ty+5,"o",19,italic=True)
        label(g,tx+22,ty+1,"=",25,font="math")
        label(g,tx+50,ty,str(int(offset>0)))

def math_line(g,y,tokens):
    """Place math runs on a common baseline, with independently editable subscripts."""
    for x,s in tokens:
        if s[0]=="_":
            label(g,x-.5,y+5.4,s[1:],19.5,"formula",italic=True)
        elif s == "→":
            label(g,x+5.5,y+4,s,25,"formula")
        elif s == "=":
            label(g,x+.2,y+.6,s,25,"math")
        elif s == ",":
            label(g,x-.8,y,s,26.8,"formula")
        elif s in ("i","j","k"):
            label(g,x-1 if s=="j" else x,y,s,25.1,"formula",italic=True)
        else:
            label(g,x,y,s,26.8,"formula",italic=s.isalpha())

def schedules(svg):
    g=group(svg,"pre-tiling-schedule")
    label(g,471.2,201,"Pre-tiling schedule",34.85,"sans",font_weight="bold")
    arrow(g,(478.4,227.5),(795.4,227.5),PALETTE["schedule"],7.7,22.5,11.3)
    math_line(g,270.5,[(499,"{"),(522,"("),(533,"i"),(540,","),(552,"j"),(559,","),(568,"k"),(583,")"),(596,"→"),(628,"("),(639,"i"),(646,","),(658,"j"),(665,"_o"),(675,","),(686,"j"),(694,"_i"),(701,","),(710,"k"),(724,")"),(741,"|")])
    math_line(g,300,[(493,"j"),(498,"_o"),(516,"="),(542,"⌊"),(554,"j"),(563,"/"),(573,"4"),(584,"⌋"),(601,"and"),(658,"j"),(664,"_i"),(679,"="),(707,"j"),(713,"%"),(735,"4"),(753,"}")])
    g=group(svg,"affine-schedule")
    label(g,1332,201,"Affine schedule",34.85,"sans",font_weight="bold")
    arrow(g,(1333.6,227.5),(1604,227.5),PALETTE["schedule"],7.7,22.5,11.3)
    math_line(g,269.9,[(1330,"{"),(1343,"("),(1353,"i"),(1361,","),(1373,"j"),(1379,"_o"),(1389,","),(1402,"j"),(1408,"_i"),(1415,","),(1424,"k"),(1438,")"),(1452,"→"),(1484,"("),(1495,"i"),(1502,","),(1514,"j"),(1520,"_o"),(1531,","),(1543,"j"),(1549,"_i"),(1556,","),(1567,"p"),(1579,")"),(1596,"|")])
    math_line(g,300,[(1413,"p"),(1433,"="),(1461,"j"),(1468,"_i"),(1480,"+"),(1505,"k"),(1518,"}")])

def main():
    w,h=LAYOUT["canvas"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),
                   height=str(h),viewBox=f"0 0 {w} {h}")
    rect(svg,(0,0,w,h),fill=PALETTE["paper"])
    code_inset(svg)
    space(svg,"original",LAYOUT["positions"])
    for transform in ("tile","affine"):
        for i,tile in enumerate(("zero","one")):
            space(svg,f"{transform}-{tile}",LAYOUT["tile"],i*LAYOUT["tile"],transform=="affine")
    schedules(svg)
    g=group(svg,"panel-labels")
    for x,s in [(221,"(a)"),(1047.5,"(b)"),(1862.5,"(c)")]:
        label(g,x,379,s,30,"sans",text_anchor="middle")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    main()
