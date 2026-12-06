"""Rebuild FCCM Fig. 5 as editable SVG, using only the Python standard library."""
from math import log2, log10
from pathlib import Path
from xml.etree import ElementTree as ET

# Swatches are sampled at full coverage on the white background of the legend.
PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#e8e8e8",
    "legend": "#d7d7d7", "edge": "#bebebe", "edge_right": "#c5c5c5",
    "act": "#b0cfe4", "joint": "#ff7f0e", "lut": "#b5ddb5",
    "arith": "#f0b3b4", "fp16": "#d9cae7", "fp8": "#d6c4c0",
    "w4a8": "#f5cfe9", "outline": "#fc6e0f", "arrow": "#ff6500",
}
FONTS = {"family": "DejaVu Sans", "label": 19.9, "tick": 16.55, "legend": 16.6}
LAYOUT = {
    "width": 1034, "height": 508, "plot": (98, 32, 679.2, 421.9),
    "first_x": 124.5, "octave": 58.74, "log_origin": 418.25, "decade": 114.75,
    "legend": (716.8, 40.3, 285.3, 346), "row_y": 53.9, "row_step": 24.34,
    "grid_centers": (124.15, 183.15, 241.85, 300.46, 359.45, 418.0, 476.48, 535.56, 594.0, 652.62),
    "stroke": 3.24, "radius": 4.87, "marker_edge": 1.55,
}
LENGTHS = tuple(16 << i for i in range(10))
# Approximate throughput readings digitized at the ten observed marker centers.
SERIES = [
    ("act", "Act. VQ", [610,1220,2450,4900,10000,11400,10800,9950,8350,6740],
     [38,38.18,38.18,38.36,38.74,39.67,41.26,44.33,50.66,63.2]),
    ("joint", "Act. + Weight VQ", [10597,13288,15198,16092,16248,15638,14217,12068,9770,7590],
     [836,836,839,847,853,870,900,984,1110,1380]),
    ("lut", "Weight VQ LUT", [213,427,852,1710,3440,5900,8380,9650,8650,7310],
     [13.28,13.34,13.34,13.41,13.54,13.86,14.41,15.49,17.70,22.09]),
    ("arith", "Weight VQ Arith.", [5600]*10,
     [868,868,868,869,871,878,897,968,1080,1300]),
    ("fp16", "FP16", [5850]*10, [610,610,612,614,618,630,654,710,810,894]),
    ("fp8", "FP8", [5830]*10, [894]*10),
    ("w4a8", "W4A8", [7950,7940,7930,7900,7870,7820,7730,7520,7220,6980],
     [700,700,701,703,708,719,751,817,955,1160]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def line(parent, x1, y1, x2, y2, color, width, **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=color, stroke_width=width, **attrs)


def label(parent, x, y, s, size, anchor="start", **attrs):
    element(parent,"text",x=x,y=y,font_size=size,text_anchor=anchor,**attrs).text = str(s)


def x_position(n):
    return LAYOUT["first_x"] + LAYOUT["octave"] * log2(n / LENGTHS[0])


def y_position(v):
    return LAYOUT["log_origin"] - LAYOUT["decade"] * log10(v / 10)


def axes(root):
    g = group(root, "axes-and-grid")
    l,t,r,b = LAYOUT["plot"]
    for n,grid_x in zip(LENGTHS, LAYOUT["grid_centers"]):
        x = x_position(n)
        line(g,grid_x,t,grid_x,b,PALETTE["grid"],1.35)
        line(g,x,b,x,b+6,PALETTE["ink"],1.28)
        label(g,x-.25,445.9,n,FONTS["tick"],"middle")
    for exponent in range(1,5):
        for m in range(1,10):
            y = y_position(m * 10**exponent)
            if y < t:
                break
            major = m == 1
            line(g,l-(6 if major else 3.5),y,l,y,PALETTE["ink"],1.1 if major else .85)
            if major:
                line(g,l,y,r,y,PALETTE["grid"],1.35)
                label(g,58.3,y+6.25,"10",FONTS["tick"])
                label(g,79.1,y-.05,exponent,12)
    line(g,l,t,r,t,PALETTE["ink"],1.35)
    line(g,l,t,l,b,PALETTE["ink"],1.35)
    label(g,(l+r)/2,471.5,"Sequence Length",FONTS["label"],"middle")
    label(g,0,0,"Throughput (GFLOPS)",FONTS["label"],"middle",transform="translate(46.8 226.6) rotate(-90)")


def paint(key):
    # Undo the reference's 35% opacity blend so crossings composite correctly.
    if key == "joint":
        return PALETTE[key], 1
    rgb = bytes.fromhex(PALETTE[key][1:])
    color = bytes(max(0,round(255+(v-255)/.35)) for v in rgb)
    return "#" + color.hex(), .35


def trace(parent, key, phase, points, markers):
    color, alpha = paint(key)
    style = {"stroke_dasharray": "12.25 5.4"} if phase == "decode" else {"stroke_linecap":"round"}
    element(parent,"polyline",points=" ".join(f"{x:.3f},{y:.3f}" for x,y in points),
            fill="none",stroke=color,stroke_opacity=alpha,stroke_width=LAYOUT["stroke"],
            stroke_linejoin="round",**style)
    r = LAYOUT["radius"]
    for x,y in markers:
        style = dict(fill=color, fill_opacity=alpha,stroke=color,
                     stroke_width=LAYOUT["marker_edge"],stroke_opacity=alpha)
        if phase == "prefill":
            element(parent,"circle",cx=x,cy=y,r=r,**style)
        else:
            element(parent,"rect",x=x-r,y=y-r,width=2*r,height=2*r,**style)


def chart(root):
    g = group(root,"throughput-series")
    for key,name,prefill,decode in SERIES:
        method = group(g,"series-"+key)
        for phase,values in (("prefill",prefill),("decode",decode)):
            points = [(x_position(n),y_position(v)) for n,v in zip(LENGTHS,values)]
            trace(group(method,f"{key}-{phase}"),key,phase,points,points)


def legend(root):
    g = group(root,"legend")
    x,y,w,h = LAYOUT["legend"]
    element(g,"rect",x=x,y=y,width=w,height=h,rx=3.6,fill=PALETTE["paper"],
            stroke=PALETTE["legend"],stroke_width=1.8)
    for i,(key,name,*_) in enumerate(SERIES):
        for j,phase in enumerate(("prefill","decode")):
            y = LAYOUT["row_y"]+(2*i+j)*LAYOUT["row_step"]
            row = group(g,f"legend-{key}-{phase}")
            trace(row,key,phase,[(722.85,y),(756.85,y)],[(739.85,y)])
            label(row,769.8,y+5.45,f"{name} ({phase.title()})",FONTS["legend"])


def annotations(root):
    g = group(root,"co-quantization-callout")
    element(g,"rect",x=718.1,y=89.7,width=285,height=50.2,rx=7.3,
            fill="none",stroke=PALETTE["outline"],stroke_width=3.55)
    for end in [(522.4,64.2),(554.5,186.6)]:
        x,y=end
        start=(715.5,114.6)
        dx,dy=start[0]-x,start[1]-y
        length=(dx*dx+dy*dy)**.5
        u,v=dx/length,dy/length
        line(g,*start,x+8*u,y+8*v,PALETTE["arrow"],3.4,stroke_dasharray="10.6 10.6")
        corners=[end,(x+12*u+6*v,y+12*v-6*u),(x+12*u-6*v,y+12*v+6*u)]
        element(g,"polygon",points=" ".join(f"{a},{b}" for a,b in corners),fill=PALETTE["arrow"])


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                      viewBox=f"0 0 {w} {h}")
    element(root,"title").text = "Qwen 3 1.7B throughput on AMD V80 FPGA"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    line(root,20,487.5,1014,487.5,PALETTE["edge"],1)
    line(root,1013.5,20,1013.5,487,PALETTE["edge_right"],1)
    # The source figure was antialiased before placement on the page.
    defs = element(root, "defs")
    soften = element(defs, "filter", id="print-softening", color_interpolation_filters="sRGB")
    element(soften, "feGaussianBlur", stdDeviation=.38)
    chart_area = group(root,"figure",font_family=FONTS["family"], filter="url(#print-softening)")
    axes(chart_area)
    chart(chart_area)
    legend(chart_area)
    l,t,r,b = LAYOUT["plot"]
    spines = group(root, "foreground-spines")
    line(spines,r-.1,t,r-.1,b,PALETTE["ink"],1.36)
    line(spines,l-.65,b-.13,r+.6,b-.13,PALETTE["ink"],1.36)
    annotations(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
