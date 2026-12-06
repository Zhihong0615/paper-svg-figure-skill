"""Generate the editable two-panel hardware throughput chart using standard Python."""
from math import cos, log, pi, sin
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "surround": "#F5F5F5", "ink": "#000000",
    "cpu": "#F19685", "small": "#1F78B4", "large": "#A6CEE3", "gpu": "#1CB3B0",
    "axis": "#808080", "grid": "#B0B0B0", "legend_edge": "#CCCCCC",
}
FONTS = {"family": "DejaVu Sans", "title": 14.72, "axis": 14.8, "tick": 11.7,
         "legend": 11.7, "legend_title": 7.6}
LAYOUT = {
    "canvas": (2142, 351), "margin": 20,
    # left, top, right, bottom, first category center, category pitch, bar width
    "Decode": (62.5, 40.85, 1383.46, 291.86, 160.12, 125.05, 18.76),
    "Prefill": (1437.08, 41.54, 2116.61, 292.12, 1508.22, 134.36, 20.15),
}
HARDWARE = [("cpu", "i9-13900KF"), ("small", "xczu2cg"),
            ("large", "xczu3eg"), ("gpu", "Jetson AGX Orin")]
# Approximate throughput values reconstructed from the reference bar heights.
DATA = {
    "Decode": [
        [10.53, 10.58, 10.42, 10.26, 9.93, 9.29, 8.37, 6.96, 5.21, 3.48],
        [19.08, 19.05, 18.97, 18.82, 18.54, 18.13, 17.44, 16.17, 14.55, 12.91],
        [19.15, 19.14, 19.08, 19.01, 18.86, 18.69, 18.37, 17.58, 16.28, 14.62],
        [33.11, 33.13, 32.35, 31.60, 29.60, 29.98, 29.22, 28.12, 25.43, 21.06],
    ],
    "Prefill": [
        [16.1, 24.2, 33.9, 46.8, 50], [25, 26, 28, 29, 29],
        [43, 48, 50, 52, 54.2], [207.5, 285.3, 349.5, 508.5, 659.8],
    ],
}
IDEAL = [
    [23,23,22.94,22.73,22.36,21.68,20.7,19.18,17.22,15.28],
    [23.05,23.05,23.05,22.97,22.75,22.36,21.80,20.70,19.14,17.27],
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): (f"{value:.4f}" if isinstance(value, float) else str(value))
        for key, value in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, x, y, w, h, color, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=color, **attrs)


def line(parent, x, y, u, v, color, width, **attrs):
    return element(parent, "line", x1=x, y1=y, x2=u, y2=v, stroke=color,
                   stroke_width=width, **attrs)


def label(parent, x, y, content, style="tick", anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, text_anchor=anchor,
            font_size=FONTS[style], **attrs).text = str(content)


def y_coordinate(phase, value):
    bottom = LAYOUT[phase][3]
    if phase == "Decode":
        return bottom - 7.215 * value
    return bottom - 61.44 * log(value / 13.37)


def reference_marker(parent, x, y, index):
    color = PALETTE["axis"]
    if index == 0:
        line(parent, x-2.2, y, x+2.2, y, color, .75)
        line(parent, x, y-2.2, x, y+2.2, color, .75)
    else:
        points = []
        for i in range(10):
            angle = i*pi/5 - pi/2
            radius = 2.9 if i % 2 == 0 else 1.25
            points.append(f"{x+radius*cos(angle):.2f},{y+radius*sin(angle):.2f}")
        element(parent, "polygon", points=" ".join(points), fill=color)


def legend(panel, phase):
    g = group(panel, phase.lower()+"-legend")
    x, y = (1241.8, 46.6) if phase == "Decode" else (1975.1, 47.0)
    width = 135.7
    rows = ([("ideal", "xczu2cg ideal"), ("ideal", "xczu3eg ideal")]
            if phase == "Decode" else []) + HARDWARE
    box(g, x, y, width, 17.36*len(rows)+16.6, PALETTE["paper"], rx=2,
        fill_opacity=.8, stroke=PALETTE["legend_edge"], stroke_opacity=.8, stroke_width=.75)
    label(g, x+width/2, y+10.7, "Hardware", "legend_title")
    for i, (key, name) in enumerate(rows):
        mid = y+22.8+i*17.36
        if key == "ideal":
            line(g,x+5,mid,x+28.4,mid,PALETTE["axis"],1,stroke_dasharray="4 2")
            reference_marker(g,x+16.7,mid,i)
        else:
            box(g,x+5,mid-4.2,23.4,8.4,PALETTE[key])
        label(g,x+37.7,mid+4.2,name,"legend","start")


def chart(svg, phase):
    slug = phase.lower()
    panel = group(svg, slug)
    left, top, right, bottom, first, pitch, width = LAYOUT[phase]
    mid = (left+right)/2
    box(panel,left,top,right-left,bottom-top,PALETTE["paper"])
    bars = group(panel,slug+"-bars")
    for j, ((key, _), values) in enumerate(zip(HARDWARE, DATA[phase])):
        series = group(bars,slug+"-"+key)
        for i, value in enumerate(values):
            y = y_coordinate(phase,value)
            box(series,first+i*pitch+(j-2)*width,y,width,bottom-y,PALETTE[key])
    if phase == "Decode":
        for j, values in enumerate(IDEAL):
            series = group(panel, "ideal-"+HARDWARE[j+1][0])
            points = [(first+i*pitch+(j-.5)*width,y_coordinate(phase,v))
                      for i,v in enumerate(values)]
            element(series,"polyline",points=" ".join(f"{x:.2f},{y:.2f}" for x,y in points),
                    fill="none",stroke=PALETTE["axis"],stroke_width=1,stroke_dasharray="4 2")
            for x,y in points:
                reference_marker(series,x,y,j)
    axes = group(panel,slug+"-axes")
    ticks = range(0,35,5) if phase=="Decode" else [20,30,50,100,200,400]
    for value in ticks:
        y = y_coordinate(phase,value)
        if value:
            line(axes,left,y,right,y,PALETTE["grid"],.7,stroke_dasharray="1.78 1.14",opacity=.55)
        line(axes,left-2.6,y,left,y,PALETTE["axis"],.8)
        label(axes,left-5.6,y+4.25,value,anchor="end")
    box(axes,left,top,right-left,bottom-top,"none",stroke=PALETTE["axis"],stroke_width=1.22)
    for i in range(len(DATA[phase][0])):
        x = first+i*pitch
        line(axes,x,bottom,x,bottom+2.8,PALETTE["axis"],.8)
        label(axes,x,bottom+14.25,32*2**i)
    label(axes,mid,322.5,phase+" Length","axis")
    ylabel_x = 36.2 if phase=="Decode" else 1403.5
    ylabel_y = (top+bottom)/2
    label(axes,ylabel_x,ylabel_y,phase+" Speed (token/s)","axis",
          transform=f"rotate(-90 {ylabel_x} {ylabel_y})")
    label(panel,mid,top-4.3,f"{phase} Speed (token/s) vs {phase} Length (Grouped by Hardware)","title")
    legend(panel,phase)


def main():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),
                     height=str(h),viewBox=f"0 0 {w} {h}")
    svg.set("font-family",FONTS["family"])
    m = LAYOUT["margin"]
    box(svg,0,0,w,h,PALETTE["paper"])
    box(svg,m,m,w-2*m,h-2*m,PALETTE["surround"])
    for phase in DATA:
        chart(svg,phase)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
