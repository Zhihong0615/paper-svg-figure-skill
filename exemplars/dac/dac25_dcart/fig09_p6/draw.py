"""Generate the cropped two-panel runtime comparison using editable SVG primitives."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "ART": "#38AD6B",
    "SMART": "#F96600", "CuART": "#AF77DD", "DCART-C": "#EDC668",
    "DCART": "#1970DD", "diamond": "#1A6FDF",
}
FONTS = {"family": "Nimbus Roman", "category": 28.93, "legend": 20.53,
         "axis": 31.27, "exponent": 21.47}
LAYOUT = {"width": 1150, "height": 359, "margin": 20, "top": 57.74,
          "bottom": 308.36, "pitch": 99.865, "stroke": 1.867,
          "hatch": .934, "diagonal_stroke": 1.01, "diagonal_pitch": 14.935, "grid_pitch": 10.733}
SERIES = ("ART", "SMART", "CuART", "DCART-C", "DCART")
LABELS = ("IPGEO", "DICT", "EA", "DE", "RS", "RD")
# Each row gives the five measured bar-top ordinates in display pixels.
PANELS = {
    "left": (-186.03, [
        (166.50, 241.57, 256.05, 300.38, 301.36),
        (133.30, 227.08, 242.95, 300.38, 301.36),
        (141.28, 241.57, 248.56, 299, 301.36),
        (84.83, 198.61, 213.09, 298.51, 301.36),
        (94.09, 198.61, 234.57, 299.49, 301.36),
        (112.81, 213.09, 227.08, 300.38, 301.36)]),
    "right": (529.62, [
        (71.24, 129.56, 143.64, 155.27, 298.01),
        (70.84, 127.68, 148.28, 152.02, 298.01),
        (68.48, 124.92, 142.17, 147.29, 298.01),
        (61.48, 119.81, 136.55, 162.26, 298.01),
        (67.99, 123.05, 138.91, 148.28, 298.01),
        (68.48, 123.55, 136.16, 145.42, 298.01)])}
BAR_EDGES = (9.81, 26.15, 42, 57.85, 73.75, 90.09)


def node(parent, tag, **attrs):
    def fmt(v):
        return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): fmt(v) for k,v in attrs.items()})


def line(g, x1, y1, x2, y2, **attrs):
    return node(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def rect(g, x, y, w, h, **attrs):
    return node(g, "rect", x=x, y=y, width=w, height=h, **attrs)


# Character spacing in the source figure is quantized by its plotting software.
ADVANCES = {
    "category": dict(I=8.86, P=16.34, G=20.07, E=17.73, D=21, C=19.14, R=19.13),
    "legend": dict(A=14.47, R=13.53, S=11.2, M=18.2, C=13.53, u=9.8,
                   D=14.94, T=12.14, **{"-":7}),
    "axis": dict(N=22.4, o=15.87, r=10.26, m=24.27, a=14, l=8.87, i=8.86,
                 z=14, e=14, d=15.87, t=8.87, **{" ":7.93,"1":15.87}),
}


def label(g, x, y, value, role, **attrs):
    if role in ("legend", "category"):
        y += .24
    if len(value)>1 and all(ch in ADVANCES.get(role,{}) for ch in value[:-1]):
        positions=[x]
        for ch in value[:-1]:
            positions.append(positions[-1]+ADVANCES[role][ch])
        x=" ".join(f"{v:.2f}" for v in positions)
    node(g, "text", x=x, y=y, font_family=FONTS["family"], font_size=FONTS[role],
         fill=PALETTE["ink"], stroke="none", **attrs).text = value


def swatch(parent, x, y, w, h, method, gid, *, bottom_edge=True, legend_key=False):
    g = node(parent, "g", id=gid, transform=f"translate({x-.06:.3f} {y:.3f})",
             stroke=PALETTE[method], fill="none")
    pen = LAYOUT["hatch"]
    pitch = LAYOUT["diagonal_pitch"]
    # Local hatch origin is half a thin stroke inside the outline.
    a, b, c, d = pen/2, w-pen/2, pen/2, h-pen/2
    hatch = node(g, "g", stroke_width=pen if method=="SMART" else LAYOUT["diagonal_stroke"], stroke_linecap="round")
    if method == "SMART":
        for i in range(math.floor((d-c)/LAYOUT["grid_pitch"])+1):
            v = c + i*LAYOUT["grid_pitch"]
            line(hatch, a,v,b,v)
        for i in range(math.floor((b-a)/LAYOUT["grid_pitch"])+1):
            u = a + i*LAYOUT["grid_pitch"]
            line(hatch, u,c,u,d)
    elif method == "DCART":
        tile = node(g, "svg", width=w, height=h, overflow="hidden")
        size = 15.65
        phase = 0 if legend_key else size/2
        for row in range(math.ceil(h/size)+1):
            for col in range(math.ceil(w/size)):
                u,v = a+(col+.5)*size+(1.8 if phase else 0), row*size+phase
                r=size/2
                node(tile, "polygon", points=f"{u},{v-r} {u+r},{v} {u},{v+r} {u-r},{v}",
                     stroke="none", fill=PALETTE["diamond"])
    else:
        # Intersect the two 45-degree line families with the swatch bounds.
        for i in range(-math.ceil(w/pitch), math.ceil((h+w)/pitch)+1):
            k = i*pitch
            if method in ("ART","DCART-C"):
                lo,hi=max(0,k-(d-c)),min(b-a,k)
                if lo<=hi: line(hatch,a+lo,c+k-lo,a+hi,c+k-hi)
            if method in ("CuART","DCART-C"):
                lo,hi=max(0,-k),min(b-a,d-c-k)
                if lo<=hi: line(hatch,a+lo,c+k+lo,a+hi,c+k+hi)
    if bottom_edge:
        rect(g,0,0,w,h,stroke_width=LAYOUT["stroke"])
    else:
        node(g, "path", d=f"M0,{h} V0 H{w} V{h}", stroke_width=LAYOUT["stroke"])


def legend(g, left):
    offset=left-529.62
    group=node(g,"g",id=g.get("id")+"-legend")
    rect(group,531+offset,21.29,595.44,28.96,fill="white",stroke="black",
         stroke_width=LAYOUT["stroke"])
    for method,x,tx in zip(SERIES,[535.71,628.54,750.8,866.99,1008.88],
                           [581.86,674.73,797.01,913.21,1055.09]):
        swatch(group,x+offset,25.53,44.85,20.98,method,group.get("id")+"-"+method, legend_key=True)
        label(group,tx+offset,42.8,method,"legend")


def axes(g,left,logarithmic):
    p=LAYOUT["pitch"]
    right=left+6*p
    top,bottom=LAYOUT["top"],LAYOUT["bottom"]
    a=node(g,"g",id=g.get("id")+"-axes",stroke="black",stroke_width=LAYOUT["stroke"])
    rect(a,left,top,right-left,bottom-top,fill="none")
    # The heavy horizontal frame strokes sit above the baseline bars.
    line(a,left,top,right,top)
    line(a,left,bottom,right,bottom)
    for i in range(1,12):
        x=left+i*p/2
        length=15.86 if i%2 else 7.98
        line(a,x,top,x,top+length)
        line(a,x,bottom,x,bottom-length)
    if logarithmic:
        majors=[298.01,189.36,81.09]
        minors=[302.74,265.41,246.29,232.7,221.96,213.59,206.1,200.09,194.47,
                157.14,138.03,124.43,113.7,105.32,97.83,91.82,86.21]
    else:
        minors,majors=[272.4,200.98,129.16],[236.94,165.02,93.7]
    for ticks,length in [(majors,15.80),(minors,7.95)]:
        for y in ticks:
            line(a,left,y,left+length,y)
            line(a,right-length,y,right,y)
    ref=297.62 if logarithmic else 301.36
    line(a,left+.89,ref,right,ref,stroke_dasharray="10.27 9.8")
    for i,name in enumerate(LABELS):
        origin=[537.53,646.27,760.14,860.01,961.75,1058.82][i]
        label(a,origin+left-529.62,337.72,name,"category")
    if logarithmic:
        for exponent,y in enumerate([309.72,200.99,92.73]):
            label(a,469.39,y,"10","axis")
            label(a,501.12,y-12.6,str(exponent),"exponent")
        label(a,0,0,"Normalized time","axis",transform="translate(464.03 299.46) rotate(-90)")


def build():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    rect(root,0,0,w,h,fill=PALETTE["paper"])
    defs=node(root,"defs")
    clip=node(defs,"clipPath",id="figure-crop")
    rect(clip,LAYOUT["margin"],0,w-LAYOUT["margin"],h)
    scene=node(root,"g",id="comparison",clip_path="url(#figure-crop)")
    for name,(left,rows) in PANELS.items():
        g=node(scene,"g",id="panel-"+name)
        for i,(workload,row) in enumerate(zip(LABELS,rows)):
            bars=node(g,"g",id=f"{name}-{workload}")
            for j,(method,top) in enumerate(zip(SERIES,row)):
                x=left+i*LAYOUT["pitch"]+BAR_EDGES[j]
                swatch(bars,x,top,BAR_EDGES[j+1]-BAR_EDGES[j],LAYOUT["bottom"]-top,
                       method,f"{name}-{workload}-{method}", bottom_edge=name=="left")
        axes(g,left,name=="right")
        legend(g,left)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    build()
