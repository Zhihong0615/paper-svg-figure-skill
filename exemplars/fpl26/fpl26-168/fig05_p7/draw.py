"""Draw the FPL Figure 5 page crop. All coordinates are in reference pixels."""
from math import log10
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000", "process": "#E45756", "library": "#00A6A6"}
FONTS = {"serif": "Nimbus Roman", "alternate": "Liberation Serif"}
LAYOUT = {"width": 1081, "height": 858, "left": 217.53, "right": 711.71,
          "top": 249.15, "bottom": 722.80, "panel_width": 349.1,
          "category_origin": 248.7, "category_pitch": 95.28,
          "one_ms_y": 529.1, "latency_decade": 336.9,
          "one_ms_x": 783.4, "cdf_decade": 102.9, "cdf_height": 463.7}

# Per-design values estimated from the positions on the logarithmic ordinate.
DESIGNS = [
    ("axi", 5.81, .3115, 217.83, 783.08),
    ("stream", 5.70, .310, 280.65, 802.03),
    ("switch", 5.685, .308, 377.13, 801.55),
    ("dual dma", 5.68, .311, 447.5, 815.6),
]
MEDIANS = {"library": .31, "process": 5.70}
# Screen-space Bézier approximations of the two empirical distributions.
CDF_PATHS = {
    "process": "M855.3 723 C858.1 718 858.9 609 861.1 491 C863 393 863.6 282 867.8 266.9 Q870 259.3 891 259.3 H914.3",
    "library": "M727.7 723 C729.2 714 729.5 603 731.1 491 C732.5 408 731.9 321 736.6 294 C741.4 263.2 746 262.6 757.3 262.2 L1025.9 261.7 Q1028.7 261.8 1030.5 259.8 L1043.6 259.3 Q1044.1 259.3 1044.1 256.8",
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def label(parent, value, x, y, size, stretch=1, angle=0, color="ink", font="serif"):
    t = node(parent, "text", transform=f"translate({x} {y}) scale({stretch} 1) rotate({angle})",
             font_family=FONTS[font], font_size=size, fill=PALETTE[color])
    t.text = value


def line(parent, x, y, X, Y, width):
    node(parent, "line", x1=x, y1=y, x2=X, y2=Y, stroke=PALETTE["ink"], stroke_width=width)


def symbol(parent, method, x, y, radius):
    color = PALETTE[method]
    if method == "process":
        node(parent, "circle", cx=x, cy=y, r=radius, fill=color)
    else:
        node(parent, "rect", x=x-radius, y=y-radius, width=2*radius, height=2*radius, fill=color)


def axes(parent, x):
    y = LAYOUT["bottom"]
    node(parent, "path", d=f"M{x} {LAYOUT['top']} V{y} h{LAYOUT['panel_width']}",
         fill="none", stroke=PALETTE["ink"], stroke_width=2.15)


def design_panel(svg):
    g = group(svg, "per-design")
    label(g, "(a) per design", 217.53, 224.04, 35.37, .9966)
    label(g, "swap latency (ms)", 51.02, 613.96, 35.04, .9721, -90, font="alternate")
    a = group(g, "design-axes")
    x, bottom = LAYOUT["left"], LAYOUT["bottom"]
    axes(a, x)
    def y_at(ms):
        return LAYOUT["one_ms_y"] - LAYOUT["latency_decade"]*log10(ms)
    for n in [.3,.4,.5,.6,.7,.8,.9,1,2,3,4,5,6]:
        major = n == 1
        line(a, x-(13.2 if major else 8.8), y_at(n), x, y_at(n), 2.15 if major else 1.8)
    for value, baseline in [(6,281),(4,340),(3,382),(2,441),(.6,617),(.4,676),(.3,718)]:
        small = value < 1
        dx = -17.2 if small else 0
        label(a, str(round(value*10 if small else value)), 93+dx, baseline, 34.9)
        label(a, "×", 117.62 if not small else 100.17, baseline-.19, 34.5, .996, font="alternate")
        label(a, "10", 144.31+dx, baseline if small else baseline-.15, 34.92 if small else 35.1,
              .9935 if small else 1.0015, font="serif" if small else "alternate")
        label(a, "−1" if small else "0", 163.05 if small else 180.31,
              baseline-(14.2 if small else 15.15), 24.2, .9785 if small else .963, font="alternate" if small else "serif")
    label(a, "10", 145.77, 540.75, 30)
    label(a, "0", 176.83, 528.01, 21.2)
    for i,(name, process, library, tx, ty) in enumerate(DESIGNS):
        cx = LAYOUT["category_origin"] + i*LAYOUT["category_pitch"]
        row = group(g, "design-"+name.replace(" ", "-"))
        line(a, cx, bottom, cx, bottom+13.1, 2.15)
        label(row, name, tx, ty, 26.3, angle=-30, font="alternate" if name=="switch" else "serif")
        symbol(row, "process", cx-15.25, y_at(process), 13.15)
        symbol(row, "library", cx+15.2, y_at(library), 13.15)


def cdf_panel(svg):
    g = group(svg, "pooled-cdf")
    label(g, "(b) pooled, 18×", 711.41, 222.21, 35.97, .9768)
    label(g, "CDF", 619.79, 520.46, 34.96, 1.01, -90, font="alternate")
    label(g, "swap wall-clock (ms)", 734.79, 830.12, 34.64, 1.0122, font="alternate")
    x, bottom = LAYOUT["right"], LAYOUT["bottom"]
    def x_at(ms):
        return LAYOUT["one_ms_x"] + LAYOUT["cdf_decade"]*log10(ms)
    for method, path in CDF_PATHS.items():
        series = group(g, method+"-distribution")
        node(series, "path", d=path, fill="none", stroke=PALETTE[method], stroke_width=6.1)
        symbol(series, method, x_at(MEDIANS[method]), bottom-LAYOUT["cdf_height"]/2, 10.9)
        label(series, f"{MEDIANS[method]:.2f} ms", 756.91 if method=="library" else 887.41,
              451.9, 28.15, 1.014, color=method)
    a = group(g, "cdf-axes")
    axes(a, x)
    for i,baseline in enumerate([732.77,640.97,547.53,454.91,362.9,269.89]):
        y = bottom - LAYOUT["cdf_height"]*i/5
        line(a, x-13.2, y, x, y, 2.15)
        label(a, f"{i/5:.1f}", 645.2, baseline, 30.3, 1.003, font="alternate" if i in (0,2) else "serif")
    for exponent in range(-1,3):
        for mantissa in range(1,10):
            pos = x_at(mantissa*10**exponent)
            if x < pos < x+LAYOUT["panel_width"]:
                line(a, pos, bottom, pos, bottom+(13.1 if mantissa==1 else 8.7),
                     2.15 if mantissa==1 else 1.8)
    for i in range(3):
        pos = x_at(10**i)
        label(a, "10", pos-21.45, 777.75, 30)
        label(a, str(i), pos+9.3, 765.75, 21.1)


def draw():
    w,h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    node(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    page = group(svg, "preceding-page-text")
    defs = node(svg,"defs")
    clip = node(defs,"clipPath",id="page-crop")
    node(clip,"rect",x=0,y=20,width=w,height=9)
    remnants = node(page,"g",clip_path="url(#page-crop)")
    for s,x in [("y",255),("p",297),("y",773)]:
        label(remnants,s,x,19.6,40)
    label(page,"protocol.",19.75,69.07,41.6,1.009)
    legend = group(svg,"mechanism-legend")
    for method,cx,tx in [("process",390.65,433.25),("library",686.35,728.45)]:
        symbol(legend,method,cx,140.65,13.15)
        label(legend,method+" swap",tx,152.13,33.2,1.003 if method=="process" else .9985)
    design_panel(svg)
    cdf_panel(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    draw()
