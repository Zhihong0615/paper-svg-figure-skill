"""Draw the four memory-dependence circuits. All coordinates are in reference pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#000000", paper="#ffffff", controller="#e6e6e6",
               lsq="#44e6ca", join="#be8dec", ftd="#54ddff", decision="#f1f1a5",
               rim="#e3e396", outline="#b3b3b3", gate="#e8e8d9")
FONTS = dict(label="DejaVu Sans", caption="Nimbus Roman")
LAYOUT = dict(width=1957, height=367, controller_y=45.4, controller_w=112.5,
              controller_h=238.7, p_y=77.3, s_y=248.6, radius=20,
              label_size=20, caption_y=339)
# Panel name, operator P x, controller left edge, caption center, width and text
PANELS = [
    ("naive",159.9,269.3,215.3,393,"(a) Naive approach, wrong"),
    ("queued",662.4,794.2,728.6,414,"(b) Using an LSQ, expensive"),
    ("sequential",1189.9,1299.4,1233.1,365,"(c) Sequentializing, slow"),
    ("selective",1713.8,1823.2,1747.6,255,"(d) Our approach"),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, x, y, value, *, color="ink", **attrs):
    style = dict(font_family=FONTS["label"], font_size=LAYOUT["label_size"],
                 text_anchor="middle", fill=PALETTE[color])
    element(parent,"text",x=x,y=y,**(style | attrs)).text=value


def box(parent,x,y,w,h,r,color):
    element(parent,"rect",x=x,y=y,width=w,height=h,rx=r,fill=PALETTE[color],
            stroke=PALETTE["ink"],stroke_width=1.2)


def path(parent,d,**attrs):
    return element(parent,"path",d=d,**attrs)


def arrow(parent,d):
    path(parent,d,fill="none",stroke=PALETTE["ink"],stroke_width=.96,
         marker_end="url(#arrowhead)")


def line_arrow(parent,x,y,tx,ty):
    arrow(parent,f"M{x} {y} L{tx} {ty}")


def controller(parent,name,x):
    g=group(parent,name+"-controller")
    box(g,x,LAYOUT["controller_y"],LAYOUT["controller_w"],LAYOUT["controller_h"],19,"controller")
    for y,word in [(159,"Memory"),(184,"Controller")]:
        label(g,x+55.5,y,word)


def join_node(parent,name,x,y):
    g=group(parent,name+"-join")
    element(g,"ellipse",cx=x,cy=y,rx=36,ry=19,fill=PALETTE["join"],stroke="black",stroke_width=2.3)
    label(g,x,y+5.5,"join")


def sequential(parent):
    g=group(parent,"completion-routing")
    line_arrow(g,1193.5,96,1202,113.6)
    line_arrow(g,1193.7,155.1,1169.4,172.2)
    line_arrow(g,1056.1,132.1,1100.2,170)
    line_arrow(g,1142.7,201.1,1161.2,230.2)
    f=group(g,"fast-token-delivery")
    path(f,"M1174.5 120.9 C1180 115.4 1189 113.8 1197.5 118.5 "
         "C1208 107.5 1229.8 112.4 1229 128.1 C1245.2 131 1246.2 147.3 1233.8 153 "
         "Q1226 156.7 1217.2 153.4 C1205.2 162.2 1188.7 158 1180.6 147 "
         "C1154.6 154.2 1144.1 122 1174.5 120.9 Z",fill=PALETTE["ftd"],stroke="black",stroke_width=2.4)
    label(f,1198.8,143,"FTD")
    join_node(g,"sequential",1136.6,182.5)


def selective(parent):
    g=group(parent,"address-decision")
    cloud=("M1660.2 115.3 C1678 93 1723.5 97 1748 107.8 C1773.5 100.4 1806.4 110.5 1805.3 128.1 "
           "Q1808.7 148.3 1776.2 154.2 C1775.3 172 1721.9 178 1698.9 160.1 "
           "C1679.1 167.6 1656.4 163.4 1645 155.3 C1619.4 155.9 1594.4 143.3 1603.8 126.7 "
           "C1612 113.3 1640 109.2 1660.2 115.3 Z")
    path(g,cloud,fill=PALETTE["decision"],stroke=PALETTE["outline"],stroke_width=2.4)
    path(g,cloud,transform="translate(1704 135) scale(.977 .945) translate(-1704 -135)",
         fill="none",stroke=PALETTE["rim"],stroke_width=2)
    line_arrow(g,1560,108.5,1638.7,182)
    arrow(g,"M1573.5 120 C1587 110.5 1595.5 90 1603.2 89.7 Q1616 88.4 1625.8 119.6")
    arrow(g,"M1667.4 32.1 Q1640.5 58.3 1638 119.6")
    arrow(g,"M1724.3 92.3 C1743.8 100.3 1751.6 96.6 1746.1 119.6")
    for x,y in [(1573.5,120),(1667.4,32.1)]:
        element(g,"circle",cx=x,cy=y,r=2.1)
    box(g,1614.5,120.4,38.7,26.2,1,"gate")
    box(g,1684.5,120.4,107.3,26.2,1,"gate")
    label(g,1633.8,141,"=?")
    label(g,1738,139.2,"seq / skip")
    line_arrow(g,1653.2,133.5,1679.4,133.5)
    arrow(g,"M1741 147 Q1735.5 167.8 1706.3 179.7")
    line_arrow(g,1679.8,208.4,1688.1,231.5)
    join_node(g,"selective",1673.8,189.8)


# Reference caption advances in pixels, including inter-word spacing.
# Keep the caption as a single editable text run with explicit glyph origins.
CAPTION_ADVANCES = {
    "(": 10.8, ")": 10.6, " ": 8.5, ",": 8.1, "a": 17.3, "b": 18.0,
    "c": 15.2, "d": 18.3, "e": 16.2, "g": 17.6, "h": 19.1, "i": 11,
    "l": 10.8, "n": 19.4, "o": 18.5, "p": 19.3, "q": 18.9,
    "r": 14.7, "s": 13.8, "t": 12.5, "u": 19.3, "v": 17,
    "w": 26.1, "x": 18.2, "z": 15.6, "L": 18.8, "N": 25.2, "O": 25.5,
    "Q": 23.8, "S": 17.8, "U": 24.8,
}


def caption(parent, center, width, title):
    advances = [CAPTION_ADVANCES.get(char, 17) for char in title]
    scale = width / sum(advances)
    x = center - width / 2
    origins = []
    for advance in advances:
        origins.append(f"{x / 1.06:.2f}")
        x += advance * scale
    label(parent, " ".join(origins), LAYOUT["caption_y"], title,
          transform="scale(1.06 1)", text_anchor="start", font_family=FONTS["caption"],
          font_weight="bold", font_size=31.5)


def panel(root,name,px,cx,title_x,title_width,title):
    g=group(root,name)
    sx=px-12.5
    queued=name=="queued"
    wires=group(g,name+"-connections")
    dest=713 if queued else cx
    for x,y1,y2,offset in [(px,71,83.5,21),(sx,239.8,252.25,22.2)]:
        line_arrow(wires,x+17.5,y1,dest-(2.4 if queued else 4.3),y1)
        line_arrow(wires,dest,y2,x+offset,y2)
        if queued:
            line_arrow(wires,764.4,y1,cx-2.5,y1)
            line_arrow(wires,cx,y2,766.6,y2)
    line_arrow(wires,px-60,21.1,px-(13.6 if name=="selective" else 15.7),60.9 if name=="selective" else 58.7)
    if name in ("naive","queued"):
        line_arrow(wires,sx-97.4,154.8,sx-14.6,231)
    if queued:
        q=group(g,"load-store-queue")
        box(q,713,57.9,51.3,213.7,6.6,"lsq")
        label(q,738.6,170.1,"LSQ")
    elif name=="sequential":
        sequential(g)
    elif name=="selective":
        selective(g)
    for x,y,word in [(px,LAYOUT["p_y"],"P"),(sx,LAYOUT["s_y"],"S")]:
        op=group(g,name+"-"+word)
        element(op,"circle",cx=x,cy=y,r=LAYOUT["radius"],fill=PALETTE["ink"])
        label(op,x,y+7.55,word,color="paper")
    controller(g,name,cx)
    caption(g,title_x,title_width,title)


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    marker=element(element(root,"defs"),"marker",id="arrowhead",markerUnits="userSpaceOnUse",
                   markerWidth=13,markerHeight=10,refX=12,refY=5,orient="auto")
    path(marker,"M0 0.4 L12 5 L0 9.6 Q2.4 5 0 0.4 Z",fill=PALETTE["ink"])
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    for spec in PANELS:
        panel(root,*spec)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
