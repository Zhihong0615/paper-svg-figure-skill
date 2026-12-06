"""Draw the FPL 2026 Figure 1 feasibility frontiers in SVG user units."""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#b0b0b0",
    "aie": "#fee7e7", "pl": "#e2eefe", "aie_key": "#fee2e2", "pl_key": "#dbeafe",
    "aie_line": "#8c0303", "pl_line": "#1f77b4", "trigger": "#d62728",
    "jet": "#fe7f0e", "event": "#17becf", "vae": "#2ca02c",
    "qubit": "#d62728", "autoencoder": "#9467bd", "border": "#cccccc",
}
FONTS = dict(family="DejaVu Sans", title=27.6, axis=23.5, label=19.6, note=21.7)
LAYOUT = dict(width=853, height=778, left=103.5, right=821.3, top=54.4,
              bottom=651.5, ymax=110, key=(450, 64, 361.4, 65.3),
              workloads=(113.2, 457.6, 258, 184))
MACS = [2048 * 2**i for i in range(8)]
FRONTIERS = {"aie": [101.1,101.1,101.1,88,82.55,63,55,46.4],
             "pl": [52.15,52.15,52.15,52.15,28.4,14.9,8.65,4.65]}
WORKLOADS = [("Jet-Tagger", 4300,"jet"), ("τ Event Selection",18950,"event"),
             ("VAE at LHC (Large)",34800,"vae"), ("QBit Readout",83500,"qubit"),
             ("Deep Autoencoder",116700,"autoencoder")]
TRIGGER = 40


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name):
    return add(parent, "g", id=name)


def rect(parent, x, y, w, h, fill, **attrs):
    return add(parent, "rect", x=x, y=y, width=w, height=h, fill=fill, **attrs)


def line(parent, x1, y1, x2, y2, stroke, width, **attrs):
    add(parent,"line",x1=x1,y1=y1,x2=x2,y2=y2,stroke=stroke,stroke_width=width,**attrs)


def label(parent, x, y, words, size="label", anchor="start", rotation=0, **attrs):
    if rotation:
        attrs["transform"] = f"rotate({rotation} {x} {y})"
    add(parent,"text",x=x,y=y,font_size=FONTS[size],text_anchor=anchor,**attrs).text=words


def X(macs):
    fraction = math.log(macs/MACS[0]) / math.log(MACS[-1]/MACS[0])
    return LAYOUT["left"] + fraction*(LAYOUT["right"]-LAYOUT["left"])


def Y(mhz):
    return LAYOUT["bottom"] - mhz/LAYOUT["ymax"]*(LAYOUT["bottom"]-LAYOUT["top"])


def square(parent, x, y, color):
    rect(parent,x-8.8,y-8.4,17.6,16.8,"none",stroke=PALETTE[color],
         stroke_width=4.1, stroke_linejoin="round")


def envelopes(svg):
    fills = group(svg,"feasibility-regions")
    curves = {}
    for key, values in FRONTIERS.items():
        points = " ".join(f"{X(m):.3f},{Y(v):.3f}" for m,v in zip(MACS,values))
        curves[key] = points
        add(fills,"polygon",points=f"{X(MACS[0])},{Y(0)} {points} {X(MACS[-1])},{Y(0)}",
            fill=PALETTE[key])
    grid = group(svg,"major-grid")
    for m in MACS:
        line(grid,X(m),LAYOUT["top"],X(m),Y(0),PALETTE["grid"],1.35,opacity=.32)
    for v in range(0,101,20):
        line(grid,X(MACS[0]),Y(v),X(MACS[-1]),Y(v),PALETTE["grid"],1.35,opacity=.32)
    outlines = group(svg,"frontier-curves")
    for key, points in curves.items():
        add(outlines,"polyline",points=points,fill="none",stroke=PALETTE[key+"_line"],
            stroke_width=2.25,stroke_linejoin="round")


def axes(svg):
    g = group(svg,"axes")
    l,r,t,b = (LAYOUT[k] for k in ("left","right","top","bottom"))
    rect(g,l,t,r-l,b-t,"none",stroke=PALETTE["ink"],stroke_width=1.65)
    for m in MACS:
        line(g,X(m),b,X(m),b+7.5,PALETTE["ink"],1.55)
        label(g,X(m)-3.5,b+26.0,f"{m/1000:.1f}K",anchor="end",rotation=-45)
    for decade in (1000,10000,100000):
        for n in range(1,10):
            m=n*decade
            if MACS[0]<m<MACS[-1]:
                line(g,X(m),b,X(m),b+4.8,PALETTE["ink"],1)
    for v in range(0,101,20):
        line(g,l-7.5,Y(v),l,Y(v),PALETTE["ink"],1.55)
        label(g,l-15,Y(v)+7.0,str(v),anchor="end")
    label(g,(l+r)/2,42.3,"AIEs Expand the Extreme-Edge Scientific NN Frontiers","title","middle")
    label(g,(l+r)/2,752.9,"Total MACs in NN (log scale)","axis","middle")
    label(g,37.8,(b+t)/2,"Inferences per second (MHz)","axis","middle",-90)


def reference(svg):
    g = group(svg,"lhc-trigger-requirement")
    line(g,X(MACS[0]),Y(TRIGGER),X(MACS[-1]),Y(TRIGGER),PALETTE["trigger"],2.6,
         stroke_dasharray="9 3.4")
    label(g,461,411.5,f"LHC Trigger Frequency: {TRIGGER} MHz","note",fill=PALETTE["trigger"])
    symbols = group(svg,"workload-markers")
    for _, macs, color in WORKLOADS:
        square(symbols,X(macs),Y(TRIGGER)+.6,color)


def legend_box(svg, name, bounds):
    g = group(svg,name)
    rect(g,*bounds,PALETTE["paper"],rx=4,fill_opacity=.8,stroke=PALETTE["border"],stroke_width=1.5)
    return g


def legends(svg):
    g = legend_box(svg,"feasibility-legend",LAYOUT["key"])
    for i,(key,name) in enumerate([("aie","AIE"),("pl","PL")]):
        y=73.4+i*29.8
        rect(g,458.1,y,39.5,14.3,PALETTE[key+"_key"])
        label(g,513.4,y+14.2,name+" Feasible Implementations")
    g = legend_box(svg,"workload-legend",LAYOUT["workloads"])
    label(g,242.2,480.9,"Extreme Edge NNs",anchor="middle")
    for i,(name,_,color) in enumerate(WORKLOADS):
        y=510.6+i*29.7
        square(g,141,y-5,color)
        label(g,175.1,y,name)


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                   viewBox=f"0 0 {w} {h}",attrib={"font-family":FONTS["family"]})
    # Match the slight antialiasing softness of the published figure.
    defs = add(svg,"defs")
    soft = add(defs,"filter",id="print-softness",x="-2%",y="-2%",
               width="104%",height="104%",**{"color-interpolation-filters":"sRGB"})
    add(soft,"feGaussianBlur",stdDeviation=".63")
    root = svg
    rect(root,0,0,w,h,PALETTE["paper"])
    svg = add(root,"g",id="chart",filter="url(#print-softness)")
    envelopes(svg)
    reference(svg)
    axes(svg)
    legends(svg)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
