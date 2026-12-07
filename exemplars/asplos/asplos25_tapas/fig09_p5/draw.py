"""Rebuild TAPAS Figure 9 as editable SVG. Run with Python 3.9 or newer."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"GPU": "#1f77b4", "Memory": "#ff7f0e", "grid": "#afb0af",
           "legend_edge": "#d5d6d5", "ink": "#000000", "paper": "#ffffff"}
FONTS = {"family": "DejaVu Sans", "size": 25.32}
LAYOUT = {"width": 1042, "height": 403, "left": 121.48, "right": 621.93,
          "plot_width": 399.1, "top": 29.36, "bottom": 296.24,
          "slot_pitch": 47.52, "first_slot": 655.25, "bar_width": 21.39}

# Approximate CDF percentiles read at two-degree intervals from 40 to 80 °C.
TEMPERATURES = range(40, 81, 2)
CDF = {
    "GPU": [0, 0, .1, .2, .4, .85, 1.6, 3.5, 5.9, 10.05, 17.45, 28.75,
            44.05, 60.9, 76.25, 87.0, 92.65, 95.9, 97.2, 97.6, 97.7],
    "Memory": [.25, .45, .65, 1, 1.45, 2.1, 3.7, 6.7, 11.75, 19.7, 30.5,
               43.0, 57.25, 72.0, 84.55, 92.6, 96, 97.3, 97.7, 97.8, 97.8],
}
# Per-slot temperatures in degrees Celsius, ordered as Q1, median, Q3.
SLOTS = {
    "GPU": [(58.17,67.25,69.98), (54.25,62.87,65.32), (56.8,65.75,68.44),
            (55.18,64.01,66.58), (57.35,66.58,69.6), (53.68,62.06,64.58),
            (56.73,65.61,68.6), (55.45,63.54,66.15)],
    "Memory": [(54.93,65.1,68.16), (50.38,61.14,64.58), (52.6,63.47,66.51),
               (51.34,62.16,65.34), (53.94,64.61,67.76), (49.46,60.34,64.1),
               (52.88,63.75,66.98), (51.2,61.94,65.33)],
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def rect(parent, x, y, w, h, **style):
    return node(parent, "rect", x=x, y=y, width=w, height=h, **style)


def line(parent, x1, y1, x2, y2, color="ink", width=2.08):
    node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE[color], stroke_width=width)


def label(parent, x, y, value, anchor="middle", rotate=False):
    attrs = {"transform": f"rotate(-90 {x} {y})"} if rotate else {}
    node(parent, "text", x=x, y=y, text_anchor=anchor, **attrs).text = str(value)


def scale(v, lo, hi, start, stop):
    return start + (v - lo) * (stop - start) / (hi - lo)


def height(v, lo, hi):
    return scale(v, lo, hi, LAYOUT["bottom"], LAYOUT["top"])


def axes(panel, name, x, yticks, xticks, ylabel):
    top, bottom, w = (LAYOUT[k] for k in ("top", "bottom", "plot_width"))
    grid = group(panel, name + "-grid")
    axis = group(panel, name + "-axes")
    for value in yticks:
        y = height(value, yticks[0], yticks[-1])
        if value not in (yticks[0], yticks[-1]):
            line(grid, x, y, x+w, y, "grid")
        line(axis, x-8.8, y, x, y)
        label(axis, x-17.8, y+9.65, value, "end")
    for pos, value in xticks:
        if name == "cdf":
            line(grid, pos, top, pos, bottom, "grid")
        line(axis, pos, bottom, pos, bottom+9)
        if name == "cdf":
            label(axis, pos, bottom+36.85, value)
        else:
            label(axis, pos+6.8, bottom+17.7, value, "end", True)
    rect(axis, x, top, w, bottom-top, fill="none", stroke=PALETTE["ink"], stroke_width=2.08)
    label(axis, x-(81.5 if name=="cdf" else 64.8), (top+bottom)/2, ylabel, rotate=True)
    if name == "cdf":
        label(axis, x+w/2, bottom+71.8, "Temperature (°C)")
    return grid, axis


def spline(points):
    """Interpolate the evenly spaced CDF samples with cubic Hermite segments."""
    d = [f"M {points[0][0]:.3f} {points[0][1]:.3f}"]
    for i, ((x,y),(xx,yy)) in enumerate(zip(points, points[1:])):
        prev = points[max(0,i-1)]
        after = points[min(len(points)-1,i+2)]
        dx = (xx-x)/3
        m1 = (yy-prev[1])/(xx-prev[0])
        m2 = (after[1]-y)/(after[0]-x)
        d.append(f"C {x+dx:.3f} {y+dx*m1:.3f} {xx-dx:.3f} {yy-dx*m2:.3f} {xx:.3f} {yy:.3f}")
    return " ".join(d)


def legend(panel, name, x, lines):
    entries = group(panel, name+"-legend")
    rect(entries,x,42.1,193.8,81.9,rx=5,fill=PALETTE["paper"],fill_opacity=.8,
         stroke=PALETTE["legend_edge"],stroke_width=2.1)
    for i, key in enumerate(CDF):
        y = 62.45 + i*37.05
        if lines:
            line(entries,x+6.5,y,x+64.6,y,key,7.5)
        else:
            rect(entries,x+10,y-8.9,50.6,17.8,fill=PALETTE[key])
        label(entries,x+81,y+8.65,key,"start")


def build():
    w,h = LAYOUT["width"],LAYOUT["height"]
    svg = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg", "width":str(w),
        "height":str(h),"viewBox":f"0 0 {w} {h}","font-family":FONTS["family"],"font-size":str(FONTS["size"])})
    rect(svg,0,0,w,h,fill=PALETTE["paper"])
    left = LAYOUT["left"]
    w = LAYOUT["plot_width"]
    bottom, top = LAYOUT["bottom"], LAYOUT["top"]
    clip = node(node(svg,"defs"),"clipPath",id="cdf-bounds")
    rect(clip,left,top,w,bottom-top)
    cdf = group(svg,"fleet-temperature-cdf")
    def tx(t):
        return scale(t,40,80,left,left+w)
    _, frame = axes(cdf,"cdf",left,range(0,101,20),[(tx(t),t) for t in range(40,81,10)],"CDF server×GPU (%)")
    curves = node(cdf,"g",id="cdf-curves",clip_path="url(#cdf-bounds)")
    for key, vals in CDF.items():
        node(curves,"path",id="cdf-"+key.lower(),d=spline([(tx(t),height(v,0,100)) for t,v in zip(TEMPERATURES,vals)]),
             fill="none",stroke=PALETTE[key],stroke_width=7.6)
    cdf.remove(frame)
    cdf.append(frame)
    legend(cdf,"cdf",134,True)

    slots = group(svg,"server-slot-temperatures")
    bars = group(slots,"median-temperatures")
    centers = [LAYOUT["first_slot"]+i*LAYOUT["slot_pitch"] for i in range(len(SLOTS["GPU"]))]
    axes(slots,"slot",LAYOUT["right"],range(40,81,10),[(x,f"GPU{i+1}") for i,x in enumerate(centers)],"Temperature (°C)")
    errors = group(slots,"interquartile-ranges")
    bw = LAYOUT["bar_width"]
    for i,key in enumerate(SLOTS):
        medians = group(bars,key.lower()+"-medians")
        ranges = group(errors,key.lower()+"-ranges")
        for center,(q1,median,q3) in zip(centers,SLOTS[key]):
            bar_center = center+(i-.5)*bw
            x = center+(i-.5)*.48*LAYOUT["slot_pitch"]
            y = height(median,40,80)
            rect(medians,bar_center-bw/2,y,bw,bottom-y,fill=PALETTE[key])
            low,high = height(q1,40,80),height(q3,40,80)
            line(ranges,x,low,x,high,width=3.8)
            for end in (low,high):
                line(ranges,x-7.5,end,x+7.5,end,width=2.6)
    legend(slots,"slot",814.8,False)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    build()
