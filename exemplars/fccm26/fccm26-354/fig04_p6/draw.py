"""Recreate Figure 4 from endpoint pairs and shortest-path counts."""
from collections import Counter
from math import comb
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "ticks": "#808080",
    "grid": "#bfbfbf", "frame": "#cccccc",
    # Evenly spaced samples along the white-yellow-orange color scale.
    "channel_peak": "#fb8917",
    "ramp": ("#ffffff", "#fdfef7", "#fdfeee", "#fdfce3", "#fdfbd5",
             "#fff9c6", "#fff5b9", "#fff1ac", "#ffeb9d", "#ffe590",
             "#ffdd80", "#ffd773", "#ffd067", "#ffc759", "#ffc14d",
             "#ffb73f", "#fead33", "#fea327", "#fd981a", "#fd8c0d", "#fd8000"),
}
FONTS = {"family": "DejaVu Sans", "title": 13.76, "tick": 11.4}
LAYOUT = {
    "size": (1006, 586), "rows": 11, "columns": 11, "dy": 19.092,
    # x at A, y at row 1, column pitch
    "plots": [(64.93, 248.75, 21.751), (380.79, 248.75, 21.751),
              (64.93, 525.88, 21.751), (380.79, 525.88, 21.751),
              (671.30, 387.32, 21.955)],
    "bar": (936.97, 57.58, 23.10, 461.93), "channel_width": .30,
}
NETS = [("A1", "K11"), ("A5", "G11"), ("E7", "K1"), ("D4", "H8")]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): f"{v:.5f}"
                         if isinstance(v, float) else str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, x, y, value, size, color, anchor="middle"):
    t = element(parent, "text", x=x, y=y, fill=color, text_anchor=anchor,
                font_family=FONTS["family"], font_size=size)
    t.text = str(value)


def grid_point(address):
    return ord(address[0]) - ord("A"), int(address[1:]) - 1


def distribution(start, end):
    """Probability of traversing each undirected link in a uniform shortest path."""
    x, y = grid_point(start)
    ex, ey = grid_point(end)
    w, h = abs(ex-x), abs(ey-y)
    sx, sy = (1 if ex >= x else -1), (1 if ey >= y else -1)
    counts = {}
    for i in range(w+1):
        for j in range(h+1):
            p = (x+sx*i, y+sy*j)
            for di, dj in ((1, 0), (0, 1)):
                a, b = i+di, j+dj
                if a <= w and b <= h:
                    q = (x+sx*a, y+sy*b)
                    counts[tuple(sorted((p, q)))] = (comb(i+j, i) *
                        comb(w-a+h-b, w-a) / comb(w+h, w))
    return counts


def channel_color(fraction):
    ramp = PALETTE["ramp"]
    pos = min(1, fraction)*(len(ramp)-1)
    index = min(int(pos), len(ramp)-2)
    colors = [bytes.fromhex(c[1:]) for c in ramp[index:index+2]]
    rgb = [a+(b-a)*(pos-index) for a,b in zip(*colors)]
    # The printed channel swatches have a slightly lighter orange than the bar.
    peak = bytes.fromhex(PALETTE["channel_peak"][1:])
    end = bytes.fromhex(ramp[-1][1:])
    return "#" + bytes(round(min(255, c+(p-e)*fraction**2)) for c,p,e
                       in zip(rgb, peak, end)).hex()


def panel(root, index, title, usage):
    x0, y0, dx = LAYOUT["plots"][index]
    dy = LAYOUT["dy"]
    left, bottom = x0-1.05*dx, y0+1.05*dy
    right = x0+(LAYOUT["columns"]+.05)*dx
    top = y0-(LAYOUT["rows"]+.05)*dy
    name = f"net-{index+1}" if index < len(NETS) else "combined"
    g = group(root, name)
    channels = group(g, name+"-channels")
    maximum = max(usage.values())
    fraction = LAYOUT["channel_width"]
    for ((i,j),(k,l)), prob in usage.items():
        horizontal = j == l
        w = dx*(1-fraction if horizontal else fraction)
        h = dy*(fraction if horizontal else 1-fraction)
        element(channels, "rect", x=x0+(i+k)*dx/2-w/2, y=y0-(j+l)*dy/2-h/2,
                width=w, height=h, fill=channel_color(prob/maximum))
    grid = group(g, name+"-grid")
    labels = group(g, name+"-labels")
    for axis, count in (("x",LAYOUT["columns"]), ("y",LAYOUT["rows"])):
        for n in range(count):
            x, y = x0+n*dx, y0-n*dy
            if axis == "x":
                points = (x,bottom,x,top)
                tick = (x,bottom,x,bottom+4)
                label(labels,x,bottom+17,chr(65+n),FONTS["tick"],PALETTE["ticks"])
            else:
                points = (left,y,right,y)
                tick = (left-4,y,left,y)
                label(labels,left-8.1,y+4.4,str(n+1),FONTS["tick"],PALETTE["ticks"],"end")
            for coords, dashed in ((points,True),(tick,False)):
                x1,y1,x2,y2 = coords
                element(grid,"line",x1=x1,y1=y1,x2=x2,y2=y2,stroke=PALETTE["grid"],
                        stroke_width=1.14, **({"stroke_dasharray":"4.260 1.810"} if dashed else {}))
    element(g,"rect",x=left,y=top,width=right-left,height=bottom-top,fill="none",
            stroke=PALETTE["frame"],stroke_width=1.14)
    label(labels,(left+right)/2,top-6.7,title,FONTS["title"],PALETTE["ink"])


def legend(root, maximum):
    x,y,w,h = LAYOUT["bar"]
    gradient = element(element(root,"defs"),"linearGradient",id="usage-scale",
                       x1="0%",y1="100%",x2="0%",y2="0%")
    ramp = PALETTE["ramp"]
    for i,c in enumerate(ramp):
        element(gradient,"stop",offset=i/(len(ramp)-1),stop_color=c)
    g = group(root,"colorbar")
    element(g,"rect",x=x,y=y,width=w,height=h,fill="url(#usage-scale)",
            stroke=PALETTE["ink"],stroke_width=1)
    for i in range(int(10*maximum)+1):
        yy = y+h*(1-i/(10*maximum))
        element(g,"line",x1=x+w,y1=yy,x2=x+w+4,y2=yy,stroke=PALETTE["ink"],stroke_width=.8)
        label(g,x+w+7.6,yy+4,f"{i/10:.1f}",FONTS["tick"],PALETTE["ink"],"start")


def main():
    w,h = LAYOUT["size"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),
                      height=str(h),viewBox=f"0 0 {w} {h}")
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    total = Counter()
    for i,(a,b) in enumerate(NETS):
        usage = distribution(a,b)
        total.update(usage)
        panel(root,i,f"Net{i+1} ({a} to {b})",usage)
    panel(root,len(NETS),"Combined ("+" + ".join(f"Net{i+1}" for i in range(len(NETS)))+")",total)
    legend(root,max(total.values()))
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
