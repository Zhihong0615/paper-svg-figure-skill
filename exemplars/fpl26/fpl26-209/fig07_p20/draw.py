"""Reconstruct Figure 7 with editable SVG geometry and live serif text."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", grid="#D4D4D4",
               saliency="#295474", guided="#D36D38")
FONTS = dict(family="Nimbus Roman", axis="Liberation Serif", size=25.2)
LAYOUT = dict(width=1617, height=363, frame=1.56, grid=1.56, line=2.95, radius=6.15)
X_TITLE = "Latency (×1000 cycles)"
METHODS = (("saliency", "w/o co-design"), ("guided", "w/ co-design"))

# Pixel coordinates in the native figure viewBox. Keeping the observed points
# avoids implying that digitized measurements are original experimental data.
PANELS = [
    dict(name="attn-cnn", xgrid=(263.21, 406.4),
         ygrid=(89.38, 148.15, 206.92), frame=(119.96,30.68,549.35,265.86),
         xticks=(400,300,200,100), yticks=(80,75,70,65,60), ytext=52.65, xbase=302.85, tick_size=25.15,
         title=(215.45,337.4), legend=(138.35,182.94,345.85,246.9),
         keys=(172.5,199.0,230.9,196.15), key_baselines=(205.7,237.9),
         saliency=[(229.5,79),(293.3,87.7),(351.9,100.1),(410.9,114.3),(445.9,150.3),
                   (469.3,164.9),(516.1,173.8),(533.6,230.4)],
         guided=[(170.8,79.1),(223.7,79.4),(270.6,76.8),(317.3,77.1),(352.9,79.3),
                 (388,76.5),(417.3,78.8),(446.4,79.7),(469.7,79.5),(493.5,106.6),(511,142.5)]),
    dict(name="alexnet", xgrid=(785.7, 930.86),
         ygrid=(111.25, 189.99), frame=(640.66,32.64,1076.14,268.36),
         xticks=(300,200,100,0), yticks=(80,60,40,20), ytext=573.45, xbase=305.5, tick_size=25.15,
         title=(729.85,337.4), legend=(655.19,179.13,860.39,253.85),
         keys=(688.5,197.8,235.2,712.15), key_baselines=(204.6,242.0),
         saliency=[(648.5,48.9),(881.6,93.2),(925.8,110.7),(946.3,130.9),(973.8,165.7),
                   (991.2,202.9),(1005.7,229.4),(1016.9,239.5)],
         guided=[(648.7,51.2),(734.3,51.8),(802.6,52.1),(857.4,54.4),(900.9,56.7),
                 (936.5,56.7),(964.6,58.6),(987.2,62),(1004.7,88.4),(1019.2,118.4),(1030.6,155)]),
    dict(name="two-stream", xgrid=(1266.14, 1372.34, 1478.61),
         ygrid=(80.35, 127.1, 173.2, 219.65), frame=(1159.63,34.37,1584.64,266.35),
         xticks=(140,120,100,80,60), yticks=(90,80,70,60,50,40), ytext=1093.65, xbase=302.6, tick_size=24.6,
         title=(1258.2,335.95), legend=(1175.6,178.6,1381.14,246.44),
         keys=(1210.4,195.7,229.6,1233.55), key_baselines=(202.5,236.4),
         saliency=[(1226.8,73),(1357.4,66.5),(1444.3,71.5),(1444.3,100.5),(1444.3,147.2),
                   (1444.3,198.6),(1444.3,221.2),(1444.3,242.5)],
         guided=[(1226.8,73.2),(1270.4,72.7),(1313.6,72.8),(1335.4,72.3),(1357.3,74.1),
                 (1400.5,72.7),(1422.6,72.7),(1444.4,75.2),(1466,77),(1488,77),
                 (1509.7,74.8),(1531.4,81.3),(1553.1,119.3)])
]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {key.replace("_","-"):str(value) for key,value in attrs.items()})


def box(parent, bounds, fill, stroke="none"):
    x,y,r,b = bounds
    return node(parent,"rect",x=x,y=y,width=r-x,height=b-y,fill=fill,stroke=stroke,
                stroke_width=LAYOUT["frame"])


def line(parent, x1,y1,x2,y2,color,width):
    node(parent,"line",x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width)


def label(parent,x,y,value,anchor="middle",**attrs):
    scale=attrs.pop("width_scale",1)
    if scale!=1:
        attrs["transform"]=f"translate({x} {y}) scale({scale} 1)"
        x=y=0
    node(parent,"text",x=x,y=y,stroke=PALETTE["ink"],stroke_width=.28,text_anchor=anchor,**attrs).text=str(value)


def plot_series(parent, key, coords):
    color=PALETTE[key]
    node(parent,"polyline",points=" ".join(f"{x},{y - .2:.2f}" for x,y in coords),
         fill="none",stroke=color,stroke_width=LAYOUT["line"],stroke_linejoin="round")
    for x,y in coords:
        node(parent,"circle",cx=x,cy=y,r=LAYOUT["radius"],fill=color)


def draw_panel(root,p):
    name=p["name"]
    group=node(root,"g",id=name)
    axes=node(group,"g",id=name+"-axes")
    l,t,r,b=p["frame"]
    for i,v in enumerate(p["xticks"]):
        x=l+(r-l)*i/(len(p["xticks"])-1)
        if 0 < i < len(p["xticks"]) - 1:
            gx=p["xgrid"][i-1]
            line(axes,gx,t,gx,b,PALETTE["grid"],LAYOUT["grid"])
        label(axes,x-.4,p["xbase"],v,font_size=p["tick_size"]-.3,font_family=FONTS["axis"])
    for i,v in enumerate(p["yticks"]):
        y=t+(b-t)*i/(len(p["yticks"])-1)
        if 0 < i < len(p["yticks"]) - 1:
            gy=p["ygrid"][i-1]
            line(axes,l,gy,r,gy,PALETTE["grid"],LAYOUT["grid"])
        label(axes,p["ytext"],y+6.85,f"{v}%","start",width_scale=.981,font_size=p["tick_size"],font_family=FONTS["axis"])
    box(axes,p["frame"],"none",PALETTE["ink"])
    label(axes,*p["title"],X_TITLE,"start",font_family=FONTS["axis"],width_scale=1.027,font_size=p["tick_size"]-.64)
    if name=="attn-cnn":
        label(axes,0,0,"Robustness",transform="translate(38.08 153.2) rotate(-90) scale(1.013 .985)")
    for key,_ in METHODS:
        plot_series(node(group,"g",id=f"{name}-{key}"),key,p[key])
    legend=node(group,"g",id=name+"-legend")
    box(legend,p["legend"],PALETTE["paper"],PALETTE["ink"])
    cx,y0,y1,tx=p["keys"]
    for (key,title),y,baseline in zip(METHODS,(y0,y1),p["key_baselines"]):
        line(legend,cx-20.3,y,cx+20.3,y,PALETTE[key],LAYOUT["line"])
        node(legend,"circle",cx=cx,cy=y,r=LAYOUT["radius"],fill=PALETTE[key])
        label(legend,tx,baseline,title,"start",font_size=p["tick_size"]-.32,width_scale=1.023)


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    root.attrib.update({"font-family":FONTS["family"],"font-size":str(FONTS["size"]),
                        "stroke-linecap":"round"})
    defs=node(root,"defs")
    filt=node(defs,"filter",id="print-softening",x="-2%",y="-4%",width="104%",height="108%",color_interpolation_filters="sRGB")
    node(filt,"feGaussianBlur",stdDeviation=".32")
    box(root,(0,0,w,h),PALETTE["paper"])
    page=node(root,"g",id="figure",filter="url(#print-softening)")
    for panel in PANELS:
        draw_panel(page,panel)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
