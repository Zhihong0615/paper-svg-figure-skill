"""Generate the editable FPGA '26 Figure 10 replica using the standard library."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", seri="#FF0000",
               cpu="#0000FF", gpu="#007F00", divider="#656665")
FONTS = dict(serif="Nimbus Roman")
LAYOUT = dict(width=1009, height=508, left=113.88, right=987.50,
              top=62.674, bottom=444.231, ymax=50, tick=12.45,
              stroke=4.15, axis=2.075, normal=33.075, small=28.94)
# Throughput in primitive GERIS, read from the publication's plotted vertices.
VALUES = {
    "SORCERI": [1.6338,4.9013,9.8029,14.704,14.704,29.409,29.4088,44.1116,18.7235,18.7439,28.109,28.1163,24.6871,28.1054,28.1146,28.1177,20.8854,24.4645,25.628,29.5245,30.4786],
    "SERI": [1.8335,5.5399,11.2549,14.3154,9.6773,18.9666,19.4546,16.0462,18.2663,9.9215,18.6198,9.5617,8.5301,17.6299,21.2351,18.2833,20.5262,17.733,17.6575,22.8358,14.6353],
    "64-CPU": [1.5461,2.8794,4.9388,7.3573,7.1604,13.5659,12.2068,17.3886,21.0575,15.1434,23.734,21.2161,29.0772,22.2657,18.482,26.5517,18.8433,27.1258,21.1213,21.9949,18.6171],
    "A40 GPU": [4.5896,9.1607,13.3834,19.6219,17.0976,25.8767,20.7892,30.4013,31.94,18.5963,35.4717,27.4093,30.7946,39.1964,28.4988,31.1559,32.5621,34.6465,20.6513,20.904,14.7152],
}
# Color key, dash pattern in stroke widths, marker, legend sample center.
STYLES = {
    "SORCERI": ("ink", (), "circle", (188.33,104.18)),
    "SERI": ("seri", (3.7,1.6), "triangle", (188.33,151.18)),
    "64-CPU": ("cpu", (6.4,1.6,1,1.6), "cross", (487.35,104.18)),
    "A40 GPU": ("gpu", (1,1.65), "tripod", (755.12,104.18)),
}
TICKS = {0:"ss|ss", 3:"pp|ss", 8:"dd|ss", 12:"pp|pp", 17:"dd|pp", 20:"dd|dd"}
# Boundary positions in fractional quartet-class indices.
DIVIDERS = (7.5, 15.5)
HEADINGS = ((250.675,"1,2"), (577.253,"3"), (836.299,"4,5"))


# Glyph advances in em units for the figure's serif text.
ADVANCES = dict(zip("Througpt (PimveGERIS)C-UAsd[]",
                    (.610,.500,.332,.500,.500,.500,.500,.277,.250,.332,.555,
                     .277,.777,.500,.443,.721,.610,.666,.332,.555,.332,.666,
                     .332,.721,.721,.389,.500,.332,.332)))
ADVANCES["O"] = .721
KERNING = {"iv": -.025, "ve": -.015}
ADVANCES.update(dict.fromkeys("0123456789", .5))


def el(parent, tag, **attrs):
    def fmt(v):
        return f"{v:.4f}" if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_", "-"):fmt(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return el(parent, "g", id=name, **attrs)


def line(parent, x1, y1, x2, y2, **attrs):
    return el(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, text, x, y, size=None, **attrs):
    # Explicit Times-compatible advances preserve the publication's typesetting
    # across renderers with different kerning and hinting settings.
    size = size or LAYOUT["normal"]
    if all(c in ADVANCES for c in text):
        widths = [(ADVANCES[c] + KERNING.get(text[i:i+2], 0)) * size
                  for i, c in enumerate(text)]
        if attrs.pop("text_anchor", "start") == "end":
            x -= sum(widths)
        positions = []
        for width in widths:
            positions.append(f"{x:.3f}")
            x += width
        x = " ".join(positions)
    el(parent, "text", x=x, y=y, font_size=size, **attrs).text = text


def x_at(index):
    count = len(next(iter(VALUES.values())))
    return LAYOUT["left"] + (index+1)*(LAYOUT["right"]-LAYOUT["left"])/(count+1)


def y_at(value):
    return LAYOUT["bottom"] - value*(LAYOUT["bottom"]-LAYOUT["top"])/LAYOUT["ymax"]


def axes(root):
    l, r, t, b = (LAYOUT[k] for k in ("left","right","top","bottom"))
    w = LAYOUT["stroke"]
    div = group(root,"class-dividers",stroke=PALETTE["divider"],stroke_width=w,
                stroke_dasharray=f"{w} {w*1.65}")
    for index in DIVIDERS:
        line(div,x_at(index),b,x_at(index),t)
    frame = group(root,"axis-frame",stroke=PALETTE["ink"],stroke_width=LAYOUT["axis"])
    el(frame,"rect",x=l,y=t,width=r-l,height=b-t,fill="none")
    labels = group(root,"tick-labels")
    for value in range(0,LAYOUT["ymax"]+1,10):
        y = y_at(value)
        line(frame,l,y,l+LAYOUT["tick"],y)
        line(frame,r,y,r-LAYOUT["tick"],y)
        label(labels,str(value),l-14.30,y+11.31,text_anchor="end")
    for index, name in TICKS.items():
        x = x_at(index)
        line(frame,x,b,x,b-LAYOUT["tick"])
        # The math separator spans a full em and is centered on the tick.
        left,right = name.split("|")
        bar_x = x + LAYOUT["small"] * (sum(ADVANCES[c] for c in left)
                                       - sum(ADVANCES[c] for c in right)) / 2
        label(labels,"["+left,bar_x-4.84,b+35.77,LAYOUT["small"],text_anchor="end")
        line(labels,bar_x-0.45,458.53,bar_x-0.45,487.17,stroke=PALETTE["ink"],stroke_width=1.3)
        label(labels,right+"]",bar_x+4.91,b+35.77,LAYOUT["small"])
    label(group(root,"y-axis-title"),"Throughput (Primitive GERIS)",0,0,
          transform="translate(43.022 459.508) rotate(-90)")


def marker(parent, shape, x, y, color):
    w = LAYOUT["stroke"]
    g = el(parent,"g",transform=f"translate({x:.4f} {y:.4f}) scale({w/4.15})",
           stroke=color,stroke_width=4.15)
    if shape == "circle":
        el(g,"circle",cx=0,cy=0,r=4.15,fill=color)
    elif shape == "triangle":
        el(g,"polygon",points="0,4.15 4.15,-4.15 -4.15,-4.15",fill=color)
    elif shape == "cross":
        el(g,"path",d="M-6.225 6.225L6.225 -6.225 M-6.225 -6.225L6.225 6.225",fill="none")
    else:
        el(g,"path",d="M0 0V-10.375 M0 0L-8.3 5.1875 M0 0L8.3 5.1875",fill="none")


def series(parent, name, points, markers):
    key, dash, shape, _ = STYLES[name]
    color, w = PALETTE[key], LAYOUT["stroke"]
    attrs = dict(stroke_dasharray=" ".join(str(n*w) for n in dash)) if dash else dict(stroke_linecap="square")
    el(parent,"polyline",points=" ".join(f"{x:.4f},{y:.4f}" for x,y in points),
       fill="none",stroke=color,stroke_width=w,stroke_linejoin="round",**attrs)
    for x,y in markers:
        marker(parent,shape,x,y,color)


def headings(root):
    g = group(root,"regime-headings")
    for x in (114.96,450.94,768.86,986.21):
        line(g,x,20.69,x,51.17,stroke=PALETTE["ink"],stroke_width=2.49,stroke_linecap="square")
    for x, values in HEADINGS:
        label(g,"μ",0,0,28.94, font_family=FONTS["serif"],
              transform=f"translate({x} 42.30) skewX(-13)")
        for y in (31.87,37.42):
            line(g,x+27,y,x+46,y,stroke=PALETTE["ink"],stroke_width=1.16)
        label(g,values[0],x+54.42,42.30,LAYOUT["small"])
        if len(values)>1:
            label(g,",",x+69.7,42.30,LAYOUT["small"],font_style="italic")
            label(g,values[-1],x+80.12,42.30,LAYOUT["small"])


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                      viewBox=f"0 0 {w} {h}",attrib={"font-family":FONTS["serif"]})
    el(root,"title").text = "Average throughput by quartet class"
    el(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    axes(root)
    plot = group(root,"throughput-series")
    legend = group(root,"legend")
    for name,values in VALUES.items():
        key,_,_,(x,y) = STYLES[name]
        points = [(x_at(i),y_at(value)) for i,value in enumerate(values)]
        series(group(plot,"series-"+key),name,points,points)
        sample = group(legend,"key-"+key)
        series(sample,name,[(x-33.20,y),(x+33.20,y)],[(x,y)])
        label(sample,name,x+59.76,y+11.84)
    headings(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
