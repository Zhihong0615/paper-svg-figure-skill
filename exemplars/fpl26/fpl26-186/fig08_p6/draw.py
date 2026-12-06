"""Rebuild NIFA Fig. 8 as editable SVG. Run with Python 3, standard library only."""
from pathlib import Path
from math import hypot, sqrt
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#f4f4f4", "front": "#4c4c4c",
    "selected": "#059669", "note": "#ecfdf5", "legend": "#d5d6d5",
    "circle": "#0fb980", "square": "#3b82f6", "up": "#8b5cf6",
    "diamond": "#e11d48", "down": "#d97706",
    "area": ("#f7fcf0", "#d4eecd", "#9fd9b8", "#57b8d0", "#1d7db6", "#073f80"),
}
FONTS = {"family": "DejaVu Serif", "label": 20.9475, "tick": 18.62}
LAYOUT = {"canvas": (1077, 488), "left": 82.8125, "top": 43.246,
          "bottom": 416.533, "plot_width": 416.183, "panel_spacing": 466.125,
          "xlim": (-2, 40), "bar": (986.91, 98.55, 16.34, 299.55)}
# Coordinates read from the published plot, expressed as (% degradation, inference/s,
# area-bin index). Frontier and selection entries reference these observations.
PANELS = [
    dict(title="Proposed-1", ystep=46.657, ticks=9,
         series=[("512×128", "circle"), ("1024×128", "square"), ("512×64", "up")],
         samples=[[( -.1703, 1.54102, 0), (-.5584, .75751, 1), (1.8598, .42446, 3), (2.9947,.45574,2)],
                  [(1.6298,1.20334,0),(1.0462,.67384,1),(3.0696,.35961,3),(2.2879,.41998,2)],
                  [(1.5882,1.30836,1),(-.1859,.55403,2),(2.9531,.42745,3),(26.4832,.35861,5)]],
         frontier=[(0,1),(2,1),(0,2),(1,3),(1,2),(2,3)], pick=(1,2), area=23),
    dict(title="Proposed-2", ystep=67.7456, ticks=6,
         series=[("512×256","diamond"),("1024×256","down")],
         samples=[[(-1.5087,1.0673,1),(2.3619,.42704,3),(-1.6378,.58374,2)],
                  [(-.0875,.97723,1),(3.7672,.37296,3),(.817,.52696,2)]],
         frontier=[(0,2),(1,2),(0,1),(1,1)], pick=(1,2), area=16),
]
X_LABEL = "Non-DL Perf. Degradation (1 − FlexScore)"
AREA_BREAKS = (0, 5, 10, 20, 25, 30, 45)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def rect(parent, x, y, w, h, **style):
    return element(parent, "rect", x=x, y=y, width=w, height=h, **style)


def line(parent, x, y, u, v, color, width):
    return element(parent, "line", x1=x, y1=y, x2=u, y2=v, stroke=color, stroke_width=width)


def label(parent, x, y, content, size="tick", anchor="start", bold=False, rotate=False, **style):
    if rotate:
        style["transform"] = f"rotate(-90 {x} {y})"
    t = element(parent, "text", x=x, y=y, text_anchor=anchor, font_family=FONTS["family"],
                font_size=FONTS[size], font_weight="bold" if bold else "normal", **style)
    t.text = content


def marker(parent, shape, x, y, radius, **style):
    style["stroke_linejoin"] = "round"
    if shape == "circle":
        return element(parent, "circle", cx=x, cy=y, r=radius, **style)
    if shape == "square":
        return rect(parent, x-radius, y-radius, 2*radius, 2*radius, **style)
    if shape == "diamond":
        radius *= sqrt(2)
        corners = [(0,-1),(1,0),(0,1),(-1,0)]
    else:
        sign = 1 if shape == "up" else -1
        corners = [(0,-sign), (1,sign), (-1,sign)]
    return element(parent, "polygon", points=" ".join(f"{x+a*radius},{y+b*radius}" for a,b in corners), **style)


def draw_axes(parent, panel, xmap, ymap, first):
    x, right = map(xmap, LAYOUT["xlim"])
    top, bottom = LAYOUT["top"], LAYOUT["bottom"]
    for v in range(0, 41, 10):
        u = xmap(v)
        line(parent, u, top, u, bottom, PALETTE["grid"], 1)
        line(parent, u, bottom, u, bottom+4.07, "black", .93)
        label(parent, u-.2, bottom+22.45, f"{v}%", anchor="middle")
    for i in range(panel["ticks"]):
        v = i*.2
        h = ymap(v)
        line(parent, x, h, right, h, PALETTE["grid"], 1)
        line(parent, x-4.07, h, x, h, "black", .93)
        label(parent, x-8.33, h+7.07, f"{v:.1f}", anchor="end")
    rect(parent, x, top, right-x, bottom-top, fill="none", stroke="black", stroke_width=.93)
    mid = (x+right)/2
    label(parent, mid-.35, 36.0, panel["title"], "label", "middle", bold=True)
    label(parent, mid-.30, 463.0, X_LABEL, "label", "middle")
    if first:
        label(parent, 36.01, 387.18, "DL Performance (inference/s)", "label", rotate=True)


def draw_legend(parent, panel, x):
    series = panel["series"]
    rect(parent, x, 52.56, 180.88, 114.90-(3-len(series))*27.33, rx=3.72,
         fill="white", fill_opacity=.8, stroke=PALETTE["legend"], stroke_width=1.12)
    for i, (name,shape) in enumerate(series):
        y = 69.27+i*27.33
        marker(parent, shape, x+26.07, y, 7.30, fill="none", stroke=PALETTE[shape], stroke_width=2.3275)
        label(parent, x+59.58, 74.15+i*27.33, name)
    y = 67.64+len(series)*27.33
    line(parent, x+5.99,y,x+46.15,y,PALETTE["front"],2.91)
    label(parent, x+59.58, 74.15+len(series)*27.33, "Pareto front")


def draw_note(parent, panel, cx, point, start):
    x,y = point
    green = PALETTE["selected"]
    marker(parent, "circle", x,y,10.08, fill="none",stroke=green,stroke_width=3.49)
    sx, sy = start
    dx,dy = sx-x,sy-y
    length = hypot(dx,dy)
    dx,dy = dx/length,dy/length
    tx,ty = x+4.28*dx,y+4.28*dy
    line(parent,sx,sy,tx,ty,green,1.745)
    bx,by = tx+8*dx,ty+8*dy
    element(parent,"polygon",points=f"{tx},{ty} {bx-4*dy},{by+4*dx} {bx+4*dy},{by-4*dx}", fill=green,stroke=green,stroke_linejoin="round",stroke_width=1.745)
    rect(parent,cx-162.205,180.98,324.41,60.49,rx=7.45,fill=PALETTE["note"],
         fill_opacity=.99,stroke=green,stroke_opacity=.95,stroke_width=1.0)
    config = panel["series"][panel["pick"][0]][0]
    for baseline, message in [(205.0,f"Recommended: {config}"), (228.96,f"FPGA Area Cost = {panel['area']}%")]:
        label(parent,cx-.32,baseline,message,"label","middle",bold=True,fill=green)


def draw_panel(root, defs, i, panel):
    name = f"proposed-{i+1}"
    g = group(root, name)
    left = LAYOUT["left"]+i*LAYOUT["panel_spacing"]
    lo,hi = LAYOUT["xlim"]
    def xmap(v):
        return left+(v-lo)*LAYOUT["plot_width"]/(hi-lo)
    def ymap(v):
        return LAYOUT["bottom"]-v/.2*panel["ystep"]
    draw_axes(group(g,name+"-axes"), panel, xmap, ymap, i == 0)
    clip = element(defs,"clipPath", id=name+"-clip")
    rect(clip,left,LAYOUT["top"],LAYOUT["plot_width"],LAYOUT["bottom"]-LAYOUT["top"])
    marks = group(g,name+"-samples",clip_path=f"url(#{name}-clip)")
    def observation(si, pi):
        v,h,area = panel["samples"][si][pi]
        return xmap(v),ymap(h),panel["series"][si][1],PALETTE["area"][area]
    for si, samples in enumerate(panel["samples"]):
        for pi in range(len(samples)):
            x,y,shape,color = observation(si,pi)
            marker(marks,shape,x,y,5.2,fill=color,stroke=PALETTE[shape],stroke_width=.93,opacity=.45)
    front = group(g,name+"-frontier",clip_path=f"url(#{name}-clip)")
    points = [observation(*idx) for idx in panel["frontier"]]
    element(front,"polyline",points=" ".join(f"{x},{y}" for x,y,_,_ in points),
            fill="none",stroke=PALETTE["front"],stroke_width=2.91)
    for x,y,shape,color in points:
        marker(front,shape,x,y,7.807,fill=color,stroke="black",stroke_width=2.3275)
    draw_legend(group(g,name+"-legend"),panel,left+226)
    draw_note(group(g,name+"-recommendation"),panel,left+208.09,observation(*panel["pick"])[:2],
              (592.17,235.76) if i else (248.98,243.47))


def draw_scale(root):
    g = group(root, "imc-area-scale")
    x,y,w,h = LAYOUT["bar"]
    colors = PALETTE["area"]
    step = h/len(colors)
    for i,color in enumerate(reversed(colors)):
        rect(g,x,y+i*step,w,step+.02,fill=color)
    rect(g,x,y,w,h,fill="none",stroke="black",stroke_width=.93)
    for i,n in enumerate(reversed(AREA_BREAKS)):
        pos = y+i*step
        line(g,x+w,pos,x+w+4.07,pos,"black",.93)
        label(g,x+w+8.14,pos+7.07,str(n))
    label(g,1053.9,354.84,"IMC Area (% of FPGA)",rotate=True)


def main():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    defs = element(root,"defs")
    rect(root,0,0,w,h,fill=PALETTE["paper"])
    for i,panel in enumerate(PANELS):
        draw_panel(root,defs,i,panel)
    draw_scale(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
