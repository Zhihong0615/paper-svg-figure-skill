"""Draw the single-connection bitmap scaling chart in editable SVG."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", grid="#DFDFDF", frame="#D5D6D5",
               green="#3ED84C", violet="#7788EE")
FONTS = dict(family="Nimbus Roman", alternate="Liberation Serif", title=40.9, tick=34.8, legend=32, ratio=35)
LAYOUT = dict(width=745, height=437, left=142.42, right=708.8, top=26.5,
              bottom=315.7, zero_y=316.46, y_step=1.8508, x_ticks=(5, 10, 15, 20, 25),
              y_ticks=(50, 100, 150), legend=(158.3, 43.7, 239.5, 100.4))
# Each series gives bandwidth, bitmap growth in KiB/ms, color, and marker.
SERIES = (("400 Gbps", 1.49, "green", "circle"),
          ("1.6 Tbps", 5.96, "violet", "square"))
MARK_EVERY_MS = 3


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def line(parent, x1, y1, x2, y2, **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, x, y, content, size, anchor="middle", family=None, **attrs):
    element(parent, "text", x=x, y=y, font_family=family or FONTS["family"],
            font_size=FONTS[size], text_anchor=anchor, **attrs).text = str(content)


def xcoord(ms):
    lo, hi = min(LAYOUT["x_ticks"]), max(LAYOUT["x_ticks"])
    return LAYOUT["left"] + (ms-lo)/(hi-lo)*(LAYOUT["right"]-LAYOUT["left"])


def ycoord(kib):
    return LAYOUT["zero_y"] - kib*LAYOUT["y_step"]


def mark(parent, x, y, shape, color):
    r = 7.25
    if shape == "circle":
        element(parent, "circle", cx=x, cy=y, r=r, fill=color)
    else:
        element(parent, "rect", x=x-r, y=y-r, width=2*r, height=2*r, fill=color)


def draw_series(root):
    series = group(root, "bandwidth-series", clip_path="url(#plot-clip)")
    for name, slope, key, shape in SERIES:
        curve = group(series, key+"-curve")
        lo, hi = min(LAYOUT["x_ticks"]), max(LAYOUT["x_ticks"])
        color = PALETTE[key]
        line(curve, xcoord(lo), ycoord(lo*slope), xcoord(hi), ycoord(hi*slope),
             stroke=color, stroke_width=5.85)
        for ms in range(lo, hi+1, MARK_EVERY_MS):
            mark(curve, xcoord(ms), ycoord(ms*slope), shape, color)


def draw_axes(root, grid):
    l, r, t, b = (LAYOUT[k] for k in ("left","right","top","bottom"))
    axes = group(root, "axes")
    strokes = group(axes, "spines-and-ticks", stroke=PALETTE["ink"], stroke_width=2.34)
    line(strokes, l, t, l, b)
    line(strokes, l, b, r, b)
    ticks = group(axes, "tick-labels")
    for ms in LAYOUT["x_ticks"]:
        x = xcoord(ms)
        line(grid, x, t+2.47, x, b)
        line(strokes, x, b, x, b+10.3)
        label(ticks, x, 359.78, ms, "tick")
    for kib in LAYOUT["y_ticks"]:
        y = ycoord(kib)
        line(grid, l, y, r, y)
        line(strokes, l-10.3, y, l, y)
        label(ticks, 121.85, y+12.18, kib, "tick", "end")
    label(axes, (l + r) / 2, 408.0, "Round-Trip Latency (ms)", "title", family=FONTS["alternate"])
    label(axes, 0, 0, "Bitmap Size (KiB)", "title", transform="translate(49 171.5) rotate(-90)")


def draw_legend(root):
    g = group(root, "legend")
    x,y,w,h = LAYOUT["legend"]
    element(g,"rect",x=x,y=y,width=w,height=h,rx=5.6,fill=PALETTE["paper"],
            fill_opacity=.8,stroke=PALETTE["frame"],stroke_width=2.4)
    for i,(name, _, key, shape) in enumerate(SERIES):
        cy = 67.68 + i*45.3
        line(g,168.4,cy,238.4,cy,stroke=PALETTE[key],stroke_width=5.85)
        mark(g,203.4,cy,shape,PALETTE[key])
        label(g,261.1,cy+11.31,name,"legend","start")


def dimension(parent, name, start, end, text_pos, caption):
    x,y=start
    ex,ey=end
    dx,dy=ex-x,ey-y
    ux,uy=dx/hypot(dx,dy),dy/hypot(dx,dy)
    g=group(parent,name)
    arrows=element(g,"g",stroke=PALETTE["ink"],stroke_width=3.6,
                   stroke_linecap="round",stroke_linejoin="round",fill="none")
    line(arrows,x,y,ex,ey,stroke_dasharray="12.97 5.57")
    for px,py,sign in [(x,y,1),(ex,ey,-1)]:
        bx,by=px+sign*13*ux,py+sign*13*uy
        element(arrows,"polyline",points=f"{bx-6.6*uy},{by+6.6*ux} {px},{py} {bx+6.6*uy},{by-6.6*ux}")
    label(g,*text_pos,caption,"ratio",font_weight="bold", family=FONTS["alternate"])


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    clip=element(element(root,"defs"),"clipPath",id="plot-clip")
    l,r,t,b=(LAYOUT[k] for k in ("left","right","top","bottom"))
    element(clip,"rect",x=l,y=t,width=r-l,height=b-t)
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    grid=group(root,"grid",stroke=PALETTE["grid"],stroke_width=2.34,
               stroke_dasharray="2.34 3.842",clip_path="url(#plot-clip)")
    draw_series(root)
    draw_axes(root,grid)
    draw_legend(root)
    dims = group(root, "scaling-factors")
    near, far = min(LAYOUT["x_ticks"]), max(LAYOUT["x_ticks"])
    low_rate, high_rate = (series[1] for series in SERIES)
    lower_y, upper_y = ycoord(far * low_rate), ycoord(far * high_rate)
    dimension(dims, "latency-ratio", (l + 10.2, lower_y), (r - 10.5, lower_y),
              ((l + r) / 2, lower_y - 18.5), f"{far / near:g}×")
    dimension(dims, "bandwidth-ratio", (r, upper_y + 10.1), (r, lower_y - 10.3),
              (r - 38.7, (upper_y + lower_y) / 2 + 8.3), f"{high_rate / low_rate:g}×")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
