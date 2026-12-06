"""Rebuild the TGC muon tracking diagram in the pixel coordinates of the crop."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"ink": "#000000", "paper": "#FFFFFF"}
FONTS = {"layer": "Lato", "detail": "Liberation Sans", "margin": "DejaVu Sans"}
LAYOUT = {
    "canvas": (1018, 524),
    "input_y": (124.12, 263.75, 403.39),
    "input_shapes": ("(50, 3)", "(50, 2)", "(50, 2)"),
    "dense_origins": ((710.55, 67.73), (563.22, 126.3), (662.39, 280.78)),
    "lut_y": (133.13, 236.52, 344.27),
    "divider_x": 850.3,
    "outline": 3.2,
    "edge": 3.81,
}

# Advances in the source's nominal em, retained when substituting Linux fonts.
ADVANCE = {
    "layer": dict(C=.5704,o=.542,n=.5465,v=.463,e=.496,t=.338,i=.246,a=.504,
                  l=.255,H=.651,G=.617,Q=.664,L=.456,U=.644,T=.463,D=.615,
                  s=.419,I=.263,p=.555,u=.544,O=.663,r=.337,d=.554,h=.546,
                  F=.494, **{" ":.2,"-":.311,"1":.497}),
    "detail": dict(o=.5695,u=.5506,t=.3267,c=.5223,h=.5507,s=.5156,i=.2426,
                   z=.4876,e=.53, **{":":.2418," ":.2478,"(":.342,"5":.5617,
                                      "0":.5617,",":.197,"2":.5617,"1":.5617,"3":.5617})
}


# Optical width, height and baseline corrections for the substitute typefaces.
TEXT_FIT = {
    '(1,)': ('Liberation Sans', 1.05, 1.04, 0, 0.1),
    '(50, 2)': ('Liberation Sans', 1.012, 1.035, 0, 0.2),
    '(50, 3)': ('Liberation Sans', 0.988, 1.04, 0, -0.2),
    'Conv1D': ('DejaVu Sans', 0.863, 0.951, 0.125, 0),
    'Conventional HGQ': ('DejaVu Sans', 0.895, 0.96, 0.25, -0.3),
    'Dense': ('DejaVu Sans', 0.85, 0.925, 0.25, 0),
    'Flatten': ('DejaVu Sans', 0.825, 0.96, 0, 0),
    'HGQ-LUT': ('DejaVu Sans', 0.908, 0.965, 0.125, -0.3),
    'Hard Tanh': ('DejaVu Sans', 0.92, 0.934, 0, 0),
    'Input 1': ('DejaVu Sans', 0.92, 0.943, 0, 0.1),
    'Input 2': ('DejaVu Sans', 0.92, 0.943, 0, 0.1),
    'Input 3': ('DejaVu Sans', 0.895, 0.943, 0, -0.2),
    'LUT-Dense': ('DejaVu Sans', 0.908, 0.96, 0.125, -0.3),
    'Output': ('DejaVu Sans', 0.895, 0.969, 0.125, 0.1),
    'chout: 1': ('Lato', 0.987, 1.058, 0, 0),
    'out: 24': ('Lato', 0.988, 1.022, 0.125, -0.1),
    'out: 50': ('Inter', 0.932, 0.977, 0, 0.5),
    'size: 3': ('Inter', 0.92, 0.983, 0, 0),
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def label(parent, value, x, y, size=25.124, style="layer", angle=0):
    """Position live text on its original baseline, including vertical labels."""
    font, sx, sy, dx, dy = TEXT_FIT.get(value, (FONTS[style], 1, 1, 0, 0))
    positions = []
    advance = 0
    for ch in value:
        positions.append(f"{advance/sx:.3f}")
        advance += size * ADVANCE[style].get(ch, .52)
    element = node(parent, "text", transform=f"translate({x} {y}) rotate({angle}) translate({dx} {dy}) scale({sx} {sy})",
                   x=" ".join(positions), y=0, font_family=font,
                   font_size=size * (.93 if style == "layer" else 1))
    element.text = value


def detail(parent, value, x, y, angle=0):
    label(parent, value, x, y, 21.062, "detail", angle)


def box(parent, x, y, width, height, radius=17.78):
    node(parent, "rect", x=x,y=y,width=width,height=height,rx=radius,
         fill="none",stroke=PALETTE["ink"],stroke_width=LAYOUT["outline"])


def path(parent, data, weight=None, **attrs):
    node(parent, "path", d=data, stroke=PALETTE["ink"],fill="none",
         stroke_width=weight or LAYOUT["edge"], **attrs)


def arrow(parent, route, tip, angle=0):
    """Independent arrowhead permits the slight shaft offsets in the original."""
    path(parent, route)
    node(parent, "polygon", transform=f"translate({tip[0]} {tip[1]}) rotate({angle})",
         points="0,0 -20.3,-11.75 -20.3,11.75")


def inputs(parent):
    for index,(y,shape) in enumerate(zip(LAYOUT["input_y"], LAYOUT["input_shapes"]),1):
        g = group(parent, f"input-branch-{index}")
        label(g,f"Input {index}",245.66,y-21.22,29.067)
        detail(g,shape,272.08,y+33.12)
        arrow(g,f"M270.88 {y} H318.73",(332.27,y))
        box(g,341.82,y-56.01,116.90,87.89)
        box(g,341.82,y+31.63,116.90,34.10,16.07)
        label(g,"Conv1D",359.74,y-28.13)
        detail(g,"size: 3",370.34,y+.93)
        detail(g,"chout: 1",362.5,y+22.0)
        label(g,"Flatten",362.25,y+56.57)


def activation(parent,name,x,y,vertical):
    g=group(parent,name)
    w,h=(34.05,117.09) if vertical else (116.90,34.1)
    box(g,x,y,w,h,16.07)
    if vertical:
        label(g,"Hard Tanh",x+8.77,y+5.43,angle=90)
    else:
        label(g,"Hard Tanh",x+4.52,y+25.5)


def summation(parent,name,x,y):
    g=group(parent,name)
    node(g,"circle",cx=x,cy=y,r=19.14,fill="none",stroke=PALETTE["ink"],stroke_width=2.42)
    path(g,f"M{x-12.75} {y}h25.5 M{x} {y-12.77}v25.54",4.51)


def conventional(parent):
    inputs(parent)
    activation(parent,"input-activation",493.86,66.62,True)
    activation(parent,"merge-activation",653.46,246.27,False)
    activation(parent,"output-activation",803.18,213.07,True)
    for i,(x,y) in enumerate(LAYOUT["dense_origins"],1):
        g=group(parent,f"dense-{i}")
        box(g,x,y,98.45,62.9)
        label(g,"Dense",x+16.93,y+26.93)
        detail(g,"out: 50",x+18.48,y+47.85)
    summation(parent,"middle-sum",600.51,264.16)
    summation(parent,"lower-sum",713.8,403.35)
    g=group(parent,"feature-connections")
    for x,y,end in [(462.37,124.12,488.92),(533.3,97.95,706.0),
                    (532.79,156.15,558.94),(462.57,263.75,576.69),
                    (466.93,403.39,690.04),(622.3,263.75,648.85)]:
        arrow(g,f"M{x} {y} H{end-13}",(end,y))
    arrow(g,"M602.35 194.86V228",(602.35,241.45),90)
    arrow(g,"M713.04 347.67V365",(713.04,380.41),90)
    arrow(g,"M777.45 136.6V389.24 Q777.77 403.4 765 403.41 H752.31",(736.3,403.41),180)
    arrow(g,"M713.93 428.32V447.65 Q714.1 463.52 728.1 463.52 H805.12 Q819.28 463.52 819.28 447.89 V349.4",(819.28,335.86),-90)


def output_head(parent):
    arrow(parent,"M819.28 205.4 V94.59 Q819.29 79.49 833.54 79.49 H915.87 Q930.15 79.49 930.15 93.51 V123.99",(930.15,128.82),90)
    for i,(y,tip) in enumerate(zip(LAYOUT["lut_y"],(232.87,340.63,452.74)),1):
        g=group(parent,f"lut-dense-{i}")
        box(g,867.27,y,128.93,62.91)
        label(g,"LUT-Dense",875.5,y+26.93)
        detail(g,"out: 24",901.91,y+52.21)
        arrow(g,f"M930.55 {y+67.81} V{tip-10}",(931.18,tip),90)
    detail(parent,"(1,)",951.27,415.24,90)
    label(parent,"Output",886.22,474.87,29.067)


def margin(parent):
    """Visible fragments of the neighboring plot retained by the source crop."""
    g=group(parent,"adjacent-plot-crop")
    path(g,"M20 23 H37.54 V329.65 M20 323.84H37.54",1.31)
    path(g,"M26 324v3.3",.99)
    for value,x,y,size in [("1M",19,354.2,25),("T",18.2,399.7,41.2),
                           ("o",21,468,31),("t",17.7,504,31)]:
        node(g,"text",x=x,y=y,font_size=size,font_family=FONTS["margin"]).text=value
    path(g,"M20.7 450.4v2.6",1.5)


def main():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    node(root,"title").text="Hybrid HGQ-LUT architecture for TGC muon tracking"
    node(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    margin(root)
    headings=group(root,"implementation-regions")
    label(headings,"Conventional HGQ",567.72,46.28,34.945)
    label(headings,"HGQ-LUT",862.9,46.28,34.945)
    path(headings,f'M{LAYOUT["divider_x"]} 20.59v459.91',6.75,stroke_dasharray="13.506 6.753")
    conventional(group(root,"conventional-hgq"))
    output_head(group(root,"hgq-lut"))
    ET.indent(root,space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
