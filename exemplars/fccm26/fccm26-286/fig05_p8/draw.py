"""Draw Figure 5 from measured axes and graphically recovered sample values."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", hgq="#0000FF", offline="#FF0000",
               grid="#AFAFAF", legend_edge="#CCCCCC")
FONTS = dict(labels="Inter", ticks="Liberation Sans")
LAYOUT = dict(width=1005, height=540, frame=(116.26, 21.57, 983.57, 451.38),
              x_origin=208.17, x_step=52.56, y_origin=419, y_step=247.03,
              legend=(649.3, 34.4, 321.4, 121.6), marker_radius=9.15)
MOMENTA = (5, 7.5, 10, 12.5, 15, 17.5, 20)
# Values digitized from marker centers, in separation-power units.
SERIES = (
    ("hgq", "HGQ-LUT", (4.063,4.099,3.906,3.724,3.408,3.148,2.845), 6.25, None),
    ("offline", "Offline ML (LSTM)", (4.204,4.279,4.080,3.832,3.509,3.218,2.921), 3.8, "14.1 6.5"),
    ("ink", "Traditional", (3.889,3.954,3.764,3.553,3.278,3.055,2.699), 3.8, "14.1 6.5"),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def line(parent, x1, y1, x2, y2, color, width):
    return element(parent,"line",x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width)


# Measured character origins preserve the source figure’s typesetting.
# Unlisted labels use natural font spacing.
LETTERING = {
    'Momentum (GeV/c)': (32.476, 0.9983, -144.64, -0.53, [0.0, 26.26, 46.48, 75.34, 94.56, 114.83, 126.62, 146.65, 0, 182.7, 194.34, 216.58, 232.42, 252.65, 262.66, 278.89]),
    'Separation Power': (32.476, 0.9795, -0.04, 134.79, [0.0, 19.6, 39.21, 58.6, 78.0, 89.23, 107.8, 120.47, 128.84, 149.47, 0, 176.63, 196.22, 216.23, 242.16, 261.77]),
    'HGQ-LUT': (23.0, 0.9484, 0.69, 0.16, [0.0, 16.53, 34.46, 52.1, 61.15, 73.81, 90.63]),
    'Offline ML (LSTM)': (23.905, 0.8374, 1.47, -0.67, [0.0, 19.11, 27.47, 37.77, 45.38, 53.29, 69.41, 0, 90.01, 113.9, 0, 133.75, 143.75, 157.63, 174.65, 190.32, 214.06]),
    'Traditional': (23.143, 0.9364, -0.35, -1.3, [0.0, 12.09, 20.29, 34.03, 49.9, 56.4, 65.92, 72.48, 87.92, 102.52, 116.75]),

}


def label(parent, value, x, y, size, stretch, family, anchor="start", angle=0):
    origins = None
    if family == "ticks":
        size, stretch, anchor = 24.0, 0.90, "start"
        if "." in value:
            x -= 44.6
            origins = [0, 14.4, 22.0, 36.0]
        else:
            x -= 5.9 if len(value) == 1 else 12.9
            origins = [0, 14.4][:len(value)]
            y -= 0.2
    elif value in LETTERING:
        size, stretch, dx, dy, origins = LETTERING[value]
        x, y, anchor = x+dx, y+dy, "start"
    transform = f"translate({x} {y}) rotate({angle}) scale({stretch} 1)"
    node = element(parent,"text",transform=transform,font_family=FONTS[family],font_size=size,
            text_anchor=anchor)
    if origins:
        node.set("x", " ".join(map(str, origins)))
    node.text=value


def x_position(value):
    return LAYOUT["x_origin"]+(value-6)*LAYOUT["x_step"]


def y_position(value):
    return LAYOUT["y_origin"]-(value-2.75)*LAYOUT["y_step"]


def draw_axes(root):
    l,t,r,b=LAYOUT["frame"]
    grid=element(root,"g",id="grid")
    ticks=element(root,"g",id="axis-ticks")
    for value in range(6,21,2):
        x=x_position(value)
        line(grid,x,t,x,b,PALETTE["grid"],2.08)
        line(ticks,x,b,x,b+9.1,PALETTE["ink"],2.08)
        label(ticks,str(value),x-(1.6 if value<10 else 3),481.1,23,0.94,"ticks","middle")
    for i in range(7):
        value=2.75+i/4
        y=y_position(value)
        line(grid,l,y,r,y,PALETTE["grid"],2.08)
        line(ticks,l-9.1,y,l,y,PALETTE["ink"],2.08)
        label(ticks,f"{value:.2f}",100.8,y+9.9,23,1,"ticks","end")
    element(root,"rect",id="axes-frame",x=l,y=t,width=r-l,height=b-t,
            fill="none",stroke=PALETTE["ink"],stroke_width=2.08)
    titles=element(root,"g",id="axis-titles")
    label(titles,"Momentum (GeV/c)",517.8,513.3,33.5,.893,"labels","middle")
    label(titles,"Separation Power",46.2,261,33.5,.91,"labels","middle",-90)


def draw_curve(parent, key, points, width, dash, markers):
    color=PALETTE[key]
    path=element(parent,"polyline",points=" ".join(f"{x:.3f},{y:.3f}" for x,y in points),
                 fill="none",stroke=color,stroke_width=width,stroke_linejoin="round")
    if dash:
        path.set("stroke-dasharray",dash)
    for x,y in markers:
        element(parent,"circle",cx=x,cy=y,r=LAYOUT["marker_radius"],fill=color)


def build():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    element(root,"title").text="Separation power at different particle momenta"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    draw_axes(root)
    curves=element(root,"g",id="data-series")
    legend=element(root,"g",id="legend")
    x,y,lw,lh=LAYOUT["legend"]
    element(legend,"rect",x=x,y=y,width=lw,height=lh,rx=4.6,fill=PALETTE["paper"],
            stroke=PALETTE["legend_edge"],stroke_width=2.6,opacity=.8)
    for i,(key,name,values,width,dash) in enumerate(SERIES):
        points=list(zip(map(x_position,MOMENTA),map(y_position,values)))
        draw_curve(element(curves,"g",id=f"series-{key}"),key,points,width,dash,points)
        cy=y+21+38*i
        row=element(legend,"g",id=f"legend-{key}")
        left,right=(656.5,714.8) if not dash else (659.6,711.7)
        draw_curve(row,key,[(left,cy),(right,cy)],width,dash,[(685.65,cy)])
        label(row,name,732.4,cy+9.4,24.3,.887,"labels")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                               xml_declaration=True)


if __name__=="__main__":
    build()
