"""Draw the RQP overview as editable SVG. All coordinates are in target pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000", "paper": "#FFFFFF", "blue": "#006FBF", "red": "#BF0000",
    "green": "#4DA62D", "shortcut": "#F19999", "olive": "#7EA82F",
    "gray": "#7E7E7E", "teal": "#0A759F", "budget0": "#F1F1F1",
    "budget1": "#DEF3FB", "budget2": "#E9F7FD", "budget3": "#F2FBFE",
    "budget4": "#FAD7D7",
}
FONTS = {"serif": "Liberation Serif", "size": 28.803}
LAYOUT = {"width": 2015, "height": 303, "radius": 15.71, "pitch": 44.02,
          "layer_offsets": (0, 59.99, 121.49, 182.85), "clip_top": 20}
# Layer strings describe nodes from top to bottom. Uppercase is the stage accent.
# h/m/l = heavy/medium/light outline, D = dashed outline.
# Each link matrix has a row per source node: s solid, d/r dotted forward/reverse.
STAGES = [
    ("dense", 67.76, 49.76, "blue", ("hhhh","hhh","hhh","hhhh"),
     ("sss sss sss sss","sss sss sss","ssss ssss ssss")),
    ("hgq-80000", 410.15, 48.24, "blue", ("HhHh","HhM","hHM","hhHM"),
     ("sds ssr srs srs","sss rss srr","ssss sdsd sdrs")),
    ("hgq-1000", 755.03, 48.24, "blue", ("Mhlh","MhD","hll","hmll"),
     ("s.d ss. s.d s.d","sss .ss r..","sssr s.s. s..s")),
    ("hgq-400", 1104.46, 46.51, "blue", ("lhlh","lh","hDl","hlll"),
     ("s. ss s. s.","sds .rs","sss. r.r. s..s")),
    ("rqp-400", 1389.03, 46.29, "red", ("lhlh","lhD","hDl","hHll"),
     ("s.d ss. s.d s.d","sds .rs r..","ssss r.r. r..s")),
]
BUDGETS = [(20.66,218.35,100000),(361.10,218.35,80000),
           (701.32,215.75,1000),(1041.76,215.75,400),(1381.99,215.75,400)]
CURVES = [
    ("olive", "M1771.8 255.6 C1771.8 201.25 1859.95 150.79 1968.88 142.99 H1970.39",1.805,None),
    ("blue", "M1771.8 255.6 C1781.12 179.37 1869.91 119.60 1970.39 122.20",1.805,None),
    ("gray", "M1771.37 255.6 C1775.49 202.11 1864.06 162.05 1968.88 166.59 H1970.39",1.805,"1.805 3.609"),
    ("red", "M1772.02 253.44 C1777.65 176.99 1863.84 112.67 1964.55 110.29",.902,".902 1.805"),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items() if v is not None})


def group(parent, name):
    return element(parent, "g", id=name)


def path(parent, data, color="ink", width=1.805, dash=None, fill="none"):
    return element(parent,"path",d=data,stroke=PALETTE[color],stroke_width=width,
                   stroke_dasharray=dash,fill=PALETTE.get(fill,fill),
                   stroke_linecap="round",stroke_linejoin="round")


def line(parent, a, b, color="ink", width=1.805, dash=None):
    path(parent,f"M{a[0]:.3f} {a[1]:.3f} L{b[0]:.3f} {b[1]:.3f}",color,width,dash)


def label(parent, x, y, value, vertical=False, emphasis=False, center=False):
    text = element(parent,"text",x=x,y=y,font_family=FONTS["serif"],font_size=FONTS["size"],
                   text_anchor="middle" if center else None,
                   transform=f"rotate(-90 {x} {y})" if vertical else None,
                   font_weight="bold" if emphasis else None,font_style="italic" if emphasis else None)
    text.text=value


def network(parent, name, x, y, accent, layers, connections):
    panel=group(parent,name)
    columns=[[(x+dx,y+(26.03 if i in (1,2) else 0)+j*LAYOUT["pitch"])
              for j in range(len(nodes))] for i,(dx,nodes) in enumerate(zip(LAYOUT["layer_offsets"],layers))]
    radius=LAYOUT["radius"]
    for k,nodes in enumerate(layers):
        layer=group(panel,f"{name}-layer-{k+1}")
        for (cx,cy),state in zip(columns[k],nodes):
            element(layer,"circle",cx=cx,cy=cy,r=radius,fill=PALETTE["paper"],
                    stroke=PALETTE[accent if state.isupper() else "ink"],
                    stroke_width={"h":3.609,"m":2.707,"l":1.805,"d":1.805}[state.lower()],
                    stroke_dasharray="14.437 7.218" if state=="D" else None,
                    transform=f"rotate(180 {cx} {cy})" if state=="D" else None)

    links=group(panel,name+"-connections")
    for k,matrix in enumerate(connections):
        for row,states in enumerate(matrix.split()):
            for col,state in enumerate(states):
                if state==".":
                    continue
                x1,y1=columns[k][row]
                x2,y2=columns[k+1][col]
                a,b=(x1+radius,y1),(x2-radius,y2)
                if state=="r":
                    a,b=b,a
                dotted=state!="s"
                line(links,a,b,accent if dotted else "ink",3.609 if name=="dense" else 1.805,
                     "1.805 3.609" if dotted else None)


def training_arrows(parent):
    g=group(parent,"progressive-training")
    for x,y,labels in [
        (282.70,108.99,[(287.25,87.94,"2,500"),(299.59,183.95,"300")]),
        (627.69,108.99,[]),
        (977.23,107.04,[(970.26,87.94,"200,000"),(986.51,185.03,"6,000")])]:
        tip=x+97.24
        for offset,color in [(0,"blue"),(39.63,"green")]:
            h=y+offset
            path(g,f"M{x} {h} H{tip} M{tip-14.51} {h-14.51} L{tip} {h} l-14.51 14.51",color,5.414)
        if labels:
            for tx,ty,value in labels:
                label(g,tx,ty,value)
        else:
            for h in [78.13,169.42]:
                for cx in [664.64,674.28,683.92]:
                    element(g,"circle",cx=cx,cy=h,r=1.43)


def adjustment(parent):
    g=group(parent,"bidirectional-finetuning")
    line(g,(1341.06,32.97),(1341.06,193.88),width=3.609,dash="3.609 7.218")
    path(g,"M1638.4 32.76 L1637.75 189.12 M1627.36 43.59 L1638.4 32.76 L1649.23 43.59 M1626.92 178.07 L1637.75 189.12 L1648.8 178.29","red")
    for d in ["M1621.51 189.33 L1651.39 188.90","M1621.51 32.97 L1651.39 32.54","M1637.97 115.70 L1653.78 115.49"]:
        path(g,d,width=.902,dash=".902 1.805")
    for x,y,t in [(1684.97,185.68,"Bidirectional"),(1719,169.66,"finetuning"),(1626.02,146.02,"6,000")]:
        label(g,x,y,t,vertical=True)
    label(g,1606.10,55.06,"+")
    label(g,1609.85,185.40,"-")


def budget_labels(parent):
    for i,(x,y,value) in enumerate(BUDGETS):
        g=group(parent,f"budget-{i}")
        element(g,"rect",x=x,y=y,width=271.79,height=44.62,rx=17.4,fill=PALETTE[f"budget{i}"],
                stroke=PALETTE["ink"],stroke_width=.902)
        label(g,x+135.895,round(y+30.97),f"EBOPs = {value:,}",center=True)


def accuracy_plot(parent):
    g=group(parent,"accuracy-vs-ebops")
    path(g,"M1770.29 92.53 V255.60 H1979.06 M1759.46 103.36 L1770.29 92.53 L1781.12 103.36 M1968.23 244.56 L1979.06 255.6 L1968.23 266.43")
    for color,curve,width,dash in CURVES:
        path(g,curve,color,width,dash)
    for x,ys in [(1819.02,(172.22,187.6,196.48)),(1860.81,(146.46,166.27,177.75)),(1905.21,(129.45,151.98,169.09))]:
        for y,color in zip(ys,("teal","olive","gray")):
            cross_x=x+3.0 if x==1860.81 and color=="gray" else x
            path(g,f"M{cross_x-4.33} {y-1.14} l8.66 2.28 M{cross_x+1.14} {y-4.22} l-2.28 8.44",color)
    path(g,"M1810.79 167.24 l8.66 2.39 M1816.2 164.21 l-2.17 8.45","red")
    path(g,"M1839.16 92.1 L1822.05 154.47 M1814.47 141.04 L1822.05 154.47 L1835.47 146.67")
    label(g,1783.07,48.35,"Best accuracy",emphasis=True)
    label(g,1811.22,83.40,"at budget",emphasis=True)
    label(g,1757.08,228.96,"Accuracy",vertical=True)
    label(g,1910.41,242.86,"EBOPs")


def budget_guides(parent):
    g=group(parent,"budget-to-accuracy-guides")
    for start,level,corner,end,color in [
        ((496.89,262.97),282.02,1904.78,(1905.64,128.91),"blue"),
        ((837.33,260.37),277.04,1860.81,(1860.81,146.67),"blue"),
        ((1177.55,260.37),271.63,1820.96,(1819.67,172.44),"blue"),
        ((1536.40,260.37),265.78,1812.74,(1812.95,171.14),"red")]:
        a=(round(start[0]) if color=="blue" else 1536.61,level)
        b=(corner,level)
        for p,q in [(start,a),(b,a) if color=="red" else (a,b),(b,end)]:
            line(g,p,q,color,dash="1.805 3.609")


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(root,"title").text="Resource-oriented quantiser pruning"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    clip=element(element(root,"defs"),"clipPath",id="visible-arc")
    element(clip,"rect",x=0,y=LAYOUT["clip_top"],width=w,height=h)
    arc=group(root,"one-shot-pruning")
    arc.set("clip-path","url(#visible-arc)")
    path(arc,"M513.56 26.04 C831.48 6.77 1150.05 6.77 1467.96 26.04","shortcut",3.609)
    path(arc,"M1466.88 42.29 L1500.23 27.99 L1468.83 9.8 Z","shortcut",3.609,fill="shortcut")
    for stage in STAGES:
        network(root,*stage)
    training_arrows(root)
    adjustment(root)
    budget_labels(root)
    accuracy_plot(root)
    budget_guides(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
