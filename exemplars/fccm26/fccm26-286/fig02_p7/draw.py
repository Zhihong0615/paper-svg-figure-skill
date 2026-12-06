"""Editable SVG reconstruction of the OpenML and CERNBox resource frontiers."""
from math import cos, sin, pi, log10
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "HGQ-LUT": "#0000ff", "HGQ": "#000000",
    "NLA": "#ff0000", "TreeLUT": "#800080", "AmigoLUT": "#00008a",
    "LogicNets": "#daa51f", "NeuraLUT": "#546b2f", "PolyLUT": "#ff1493",
    "PolyLUT-Add": "#696969", "QKeras": "#0000ff", "ReducedLUT": "#00cdd1",
    "DSP-Prune": "#ff00ff", "DWN": "#ff8c00", "MetaML-Pro": "#218a21",
    "SymbolNet": "#8a4412", "KANELE": "#bf00bf",
}
FONTS = {"family": "DejaVu Sans", "tick": 24.65, "legend": 30.6, "title": 41.25, "x_title": 40.8}
LAYOUT = {
    "size": (1090, 567), "top": 23.12, "bottom": 323.87, "radius": 13.12,
    # Left edge, right edge, location of 1K, pixels/decade, accuracy at y=295.3, pixels/%.
    "OpenML": (137.88, 554.1, 276.62, 138.73, 70, 37.48),
    "CERNBox": (637.34, 1053.6, 699.14, 118.15, 72, 37.98*2),
    "legend_x": (54.0, 290.42, 551.27, 836.74),
    "legend_text_x": (93.6, 330.4, 592.75, 877.65),
}
# Marker centers digitized on the reference canvas, in back-to-front paint order.
# A suffix '*' distinguishes originally reported results.
SAMPLES = {
    "OpenML": {
        "QKeras": [(526.5,63)], "SymbolNet": [(172.3,258)],
        "MetaML-Pro": [(431.6,66.8)], "DSP-Prune": [(379.9,59.5)],
        "DWN": [(387.4,59.3)], "HGQ": [(216,175.4),(296.7,111.8),(384.8,48.1),(416.5,36.9)],
        "NLA*": [(311.4,70.5)], "TreeLUT": [(326.9,85.4)],
        "KANELE*": [(168.5,310.3),(221.6,177.9),(248.5,125.4),(257,98.4),(289.4,70.4)],
        "KANELE": [(224.7,310.3),(251.5,177.9),(269,125.4),(274.9,98.4),(300.5,70.4)],
        "NLA": [(319.6,89.3)],
        "HGQ-LUT": [(187,137.9),(247.4,96.7),(292.1,70.4),(326.8,51.8),(381.3,36.8)],
    },
    "CERNBox": {
        "PolyLUT-Add": [(883.7,67.2)], "QKeras": [(812.7,272.1),(888.1,82.3)],
        "PolyLUT": [(981.6,59.6)], "NeuraLUT": [(931.5,67.2)],
        "ReducedLUT": [(751.7,257.1),(907.8,74.8)], "LogicNets": [(885.7,310.3)],
        "AmigoLUT": [(710.2,226.7),(891.8,112.8)],
        "NLA*": [(809,67.3)], "NLA": [(810.7,74.8)],
        "HGQ": [(674.9,264.7),(697.9,203.8),(758.0,105.1),(791.8,59.6),(821.8,44.4)],
        "KANELE": [(784.7,59.6)], "HGQ-LUT": [(659.3,219.1),(678.3,165.9),(717.7,105.1),(761.9,59.6),(791.4,36.6)],
    },
}
PENTAGONS = {"QKeras", "DSP-Prune", "SymbolNet", "MetaML-Pro"}
LEGEND = [
    ["HGQ-LUT", "HGQ", "NLA", "TreeLUT"], ["AmigoLUT", "LogicNets", "NeuraLUT", "PolyLUT"],
    ["PolyLUT-Add", "QKeras", "ReducedLUT", "DSP-Prune"], ["DWN", "MetaML-Pro", "SymbolNet", "KANELE"],
]


# Each cell is aligned to the source legend's text baseline and handle center.
LEGEND_BASELINES = [
    (433.7,469.9,503.7,540.2), (431.8,467.9,504.4,540.7),
    (431.4,467.5,503.4,541.6), (431.6,467.7,504.2,540.5),
]
LEGEND_CENTERS = [
    (422.9,459.1,492.9,529.6), (420.9,457.0,493.5,529.7),
    (420.9,457.0,492.6,531.3), (420.9,457.0,493.5,529.7),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()})


def line(parent, x1,y1,x2,y2,width=1.4,color="#000000", **attrs):
    return element(parent,"line",x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width,**attrs)


def label(parent, x,y, string, role, anchor="start", **attrs):
    element(parent,"text",x=x,y=y,text_anchor=anchor,font_family=FONTS["family"],
            font_size=FONTS[role],**attrs).text = string


def symbol(g, name, x,y):
    color = PALETTE[name]
    if name == "HGQ-LUT":
        for direction in (-1,1):
            line(g,x-12.25,y-12.25*direction,x+12.25,y+12.25*direction,6.8,color)
    elif name in PENTAGONS:
        angles = [-pi/2+i*2*pi/5 for i in range(5)]
        points = [(x+13.45*cos(a),y+13.45*sin(a)) for a in angles]
        element(g,"polygon",points=point_string(points),fill=color)
    else:
        element(g,"circle",cx=x,cy=y,r=LAYOUT["radius"],fill=color)


def point_string(points):
    return " ".join(f"{x:.3f},{y:.3f}" for x,y in points)


def series(parent, key, points, legend=False, frontier_width=3.3):
    name = key.rstrip("*")
    g = element(parent,"g",id=parent.get("id")+"-"+key.replace("*","-reported"))
    reported = key.endswith("*")
    if name in {"HGQ","HGQ-LUT","KANELE"} and (legend or len(points)>1):
        x,y = points[0]
        path = [(x-34,y),(x+34,y)] if legend else points
        element(g,"polyline",points=point_string(path),fill="none",stroke=PALETTE[name],
                stroke_width=frontier_width if name=="HGQ-LUT" else 3.3,
                stroke_opacity=0.5 if reported else 1,
                stroke_dasharray="none" if name=="HGQ-LUT" else "12 5.5")
    for x,y in points:
        if reported:
            element(g,"circle",cx=x,cy=y,r=LAYOUT["radius"]-0.75,fill=PALETTE[name],
                    fill_opacity=0.5,stroke=PALETTE[name],stroke_opacity=0.7,stroke_width=1.5)
        else:
            symbol(g,name,x,y)


def panel(svg, name):
    left,right,origin,decade,low,yscale = LAYOUT[name]
    top,bottom = LAYOUT["top"],LAYOUT["bottom"]
    g = element(svg,"g",id=name)
    axes = element(g,"g",id=name+"-axes")
    element(axes,"rect",x=left,y=top,width=right-left,height=bottom-top,fill="none",stroke="black",stroke_width=1.37)
    for power in range(2,7):
        for m in range(1,10):
            value = m*10**power
            x = origin+decade*(log10(value)-3)
            if left-.2 <= x <= right+.2:
                major = m == 1
                line(axes,x,bottom,x,bottom+(6 if major else 3.4),1.3 if major else 1.05)
                if major:
                    label(axes,x,354.25,{2:"100",3:"1K",4:"10K",5:"100K",6:"1M"}[power],"tick","middle")
    for i in range(8):
        val = low+i*(1 if name=="OpenML" else 0.5)
        y = 295.3-(val-low)*yscale
        line(axes,left-5.8,y,left,y)
        label(axes,left-(11.3 if name=="OpenML" else 11.5),y+(9.4 if name=="OpenML" else 9.0),f"{val:.1f}","tick","end")
    data = element(g,"g",id=name+"-designs")
    for key,points in SAMPLES[name].items():
        series(data, key, points, frontier_width=2.3 if name == "CERNBox" else 3.3)


def draw():
    w,h = LAYOUT["size"]
    svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(svg,"title").text = "Accuracy versus LUT usage on OpenML and CERNBox"
    element(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    for name in SAMPLES:
        panel(svg,name)
    titles = element(svg,"g",id="axis-labels")
    label(titles,0,0,"Accuracy (%)","title","middle",transform="translate(56.65 173.7) rotate(-90)")
    label(titles,982.0,399.4,"LUT","x_title")
    g = element(svg,"g",id="legend")
    for col,names in enumerate(LEGEND):
        for row,name in enumerate(names):
            baseline = LEGEND_BASELINES[col][row]
            cy = LEGEND_CENTERS[col][row]
            series(g,name,[(LAYOUT["legend_x"][col],cy)], legend=True, frontier_width=2.35)
            label(g,LAYOUT["legend_text_x"][col],baseline,name,"legend")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    draw()
