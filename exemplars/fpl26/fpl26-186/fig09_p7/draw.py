"""Re-create the supplied page crop. All dimensions are in target-image pixels."""
from math import cos, sin, pi, sqrt
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "annotation": "#434443",
    "Crossbar": "#7ec8e3", "ACAM": "#b5ead7", "ADC": "#ffb3ba",
    "Other": "#cbd5e1", "legend": "#d0d1d0", "grid": "#bbbbbb",
}
FONTS = {"table": "Nimbus Roman", "chart": "DejaVu Serif"}
LAYOUT = {
    "width": 1181, "height": 916, "table_left": 126.9, "table_right": 947.22,
    "columns": (506.18, 692.85, 875.02), "row_step": 41.097,
    "axis_left": 91.09, "axis_right": 532.87, "baseline": 843.12,
    "upper_top": 555.65, "pie_y": 707.84, "pie_x": (649.13, 811.90, 974.66),
}
RESOURCES = ("IMCs", "DSPs", "CLBs", "BRAMs", "Fmax")
TABLE = [
    ("ResNet-9", 62.29, [
        ("19 (6%)", "12 (13%)", "35 (13%)"), ("0", "0", "0"),
        ("61 (0.4%)", "63 (0.4%)", "185 (2%)"), ("28 (5%)", "28 (6%)", "16 (2%)"),
        ("168 MHz", "158 MHz", "215 MHz")]),
    ("VGG-11", 289.45, [
        ("85 (29%)", "44 (49%)", "148 (57%)"), ("0", "0", "0"),
        ("99 (1%)", "101 (1%)", "212 (2%)"), ("30 (6%)", "30 (7%)", "12 (2%)"),
        ("133 MHz", "138 MHz", "154 MHz")]),
]
NAMES = ("Proposed-1", "Proposed-2", "Azure-Lily")
# Overall energy (pJ), crossbar contribution, conversion block.
ENERGY = [(57.65, 35.22, "ACAM"), (110.25, 65.94, "ACAM"), (1573.32, 37.34, "ADC")]
AREAS = (.047, .091, .079)
# Wedge fractions retain more precision than the rounded printed percentages.
PIES = [
    [("Crossbar", .4939, 49), ("ACAM", .4435, 44), ("Other", .0626, 6)],
    [("Crossbar", .5093, 51), ("ACAM", .4575, 46), ("Other", .0332, 3)],
    [("Crossbar", .3417, 34), ("ADC", .6137, 61), ("Other", .0446, 4)],
]

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for key, v in attrs.items()
    })


def group(parent, name):
    return node(parent, "g", id=name)


def label(parent, x, y, value, size, anchor="middle", bold=False, family="chart", **attrs):
    e = node(parent, "text", x=x, y=y, font_family=FONTS[family], font_size=size,
             text_anchor=anchor, font_weight="bold" if bold else "normal", **attrs)
    e.text = str(value)
    return e


def rect(parent, x, y, w, h, color, **attrs):
    return node(parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[color], **attrs)


def line(parent, x1, y1, x2, y2, width=2.35, color="ink", **attrs):
    return node(parent, "line", x1=x1, x2=x2, y1=y1, y2=y2,
                stroke=PALETTE[color], stroke_width=width, **attrs)


def draw_table(root):
    g = group(root, "implementation-results")
    left = LAYOUT["table_left"]
    for y, w in [(20.67, 1.34), (247.50, 2.08), (475.26, 3.33)]:
        line(g, left, y, LAYOUT["table_right"], y, w)
    for model, first, rows in TABLE:
        body = group(g, model.lower())
        label(body, left, first+81.45, model, 33.209, "start", family="table", style="font-kerning:none")
        for i, (metric, row) in enumerate(zip(RESOURCES, rows)):
            y = first + i*LAYOUT["row_step"]
            label(body, 285.53, y, metric, 33.209, "start", family="table")
            for x, value in zip(LAYOUT["columns"], row):
                # TeX uses a 0.35-em interword space in these cells.
                label(body, x, y-.20, value, 33.209, family="table", word_spacing=3.32)


def draw_energy(root):
    g = group(root, "energy-breakdown")
    left, right = LAYOUT["axis_left"], LAYOUT["axis_right"]
    base, top = LAYOUT["baseline"], LAYOUT["upper_top"]
    low = lambda pj: base - .80323*pj
    high = lambda pj: 674.02 - .39458*(pj-1400)
    label(g, (left+right)/2, 538.03, "Energy Breakdown", 23.49, bold=True)
    for i, (total, crossbar, converter) in enumerate(ENERGY):
        x = 151.33 + i*160.65
        bar = group(g, f"energy-{NAMES[i].lower()}")
        split = low(crossbar)
        end = low(total) if total <= 200 else low(200)
        rect(bar, x-39.43, split, 78.86, base-split, "Crossbar")
        rect(bar, x-39.43, end+(0.73 if total<=200 else 0), 78.86,
             split-end-(1.46 if total<=200 else .73), converter)
        line(bar, x-39.43, split, x+39.43, split, 1.47, "paper")
        if total > 200:
            end = high(total)
            rect(bar, x-39.43, end+.73, 78.86, high(1400)-end-.73, converter)
        label(bar, x, end-7.9, f"{round(total)} pJ", 19.08, bold=True)
        label(bar, x, 879.1, NAMES[i], 20.55)
        line(bar, x, base, x, base+10.28)
    for value in (0, 50, 100, 150, 1400, 1600):
        y = low(value) if value<1400 else high(value)
        if value:
            line(g, left, y, right, y, 2.35, "grid", opacity=.1)
        line(g, left-10.28, y, left, y)
        label(g, 70.5, y+7.6, value, 20.55, "end")
    for y in (base, top):
        line(g, left-1.17, y, right+1.17, y)
    for x in (left, right):
        line(g, x, top, x, high(1400))
        line(g, x, low(200), x, base)
        for y in (high(1400),low(200)):
            line(g, x-7.8, y+2.6, x+7.8, y-2.6)
    for x, bottom, factor in [(202.83,788.05,"27×"),(363.48,745.72,"14×")]:
        upper = 614.4
        line(g,x,upper,x,bottom,2.6,"annotation")
        for y,dy in [(upper,7),(bottom,-7)]:
            node(g,"polyline",points=f"{x-3.4},{y+dy} {x},{y} {x+3.4},{y+dy}",
                 fill="none",stroke=PALETTE["annotation"],stroke_width=2.8,
                 stroke_linecap="round",stroke_linejoin="round")
        label(g,x+11.5,(upper+bottom)/2+7,factor,23.49,"start",True,fill=PALETTE["annotation"])


def draw_area(root):
    g = group(root, "area-breakdown")
    label(g,811.9,538.74,"Area Breakdown",23.49,bold=True)
    for x, name, area, slices in zip(LAYOUT["pie_x"], NAMES, AREAS, PIES):
        pie = group(g, "area-"+name.lower())
        y = LAYOUT["pie_y"]
        radius = 69.76*sqrt(area/.091)
        theta = -pi/2
        for color,fraction,percent in slices:
            end = theta - 2*pi*fraction
            point = lambda t: f"{x+radius*cos(t):.4f},{y+radius*sin(t):.4f}"
            node(pie,"path",d=f"M{x},{y} L{point(theta)} A{radius},{radius} 0 {int(fraction>.5)} 0 {point(end)} Z",
                 fill=PALETTE[color],stroke=PALETTE["paper"],stroke_width=2.94)
            mid = (theta+end)/2
            outside = color=="Other"
            distance = (1.28 if outside else .60)*radius
            label(pie,x+distance*cos(mid),y+distance*sin(mid)+(7.0 if outside else 6.4),
                  f"{percent}%",20.55 if outside else 23.49,bold=True)
            theta = end
        label(pie,x,819.57,name,19.08,bold=True)
        label(pie,x,840.95,f"{area:.3f} mm²",19.08,bold=True)
    legend = group(g,"component-legend")
    rect(legend,593.08,862.35,437.63,31.15,"paper",rx=3.52,
         stroke=PALETTE["legend"],stroke_width=2.94)
    for x, color in zip((600.13,732.04,840.05,931.45),("Crossbar","ACAM","ADC","Other")):
        rect(legend,x,870.46,35.23,12.33,color,stroke=PALETTE["paper"],stroke_width=2.94)
        label(legend,x+40.5,882.79,color,17.62,"start")


def draw_margin(root):
    # A sliver of the adjacent inference-rate panel is visible in the source crop.
    defs = node(root,"defs")
    clip = node(defs,"clipPath", id="page-crop")
    rect(clip,1090,550,71,366,"paper")
    g = group(root,"adjacent-axis")
    g.set("clip-path","url(#page-crop)")
    label(g,1134.33,881.98,"Inference/s/mm²",27.41,"start",
          transform="rotate(-90 1134.33 881.98)")
    for i in range(1,6):
        label(g,1149.98,896.1-(i-1)*73.33,i,22.43,"start")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                      viewBox=f"0 0 {w} {h}")
    rect(root,0,0,w,h,"paper")
    draw_table(root)
    draw_energy(root)
    draw_area(root)
    draw_margin(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
