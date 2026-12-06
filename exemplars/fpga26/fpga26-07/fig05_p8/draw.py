"""Reconstruct Figure 5 of the HGQ paper with editable SVG primitives."""
from math import ceil, floor, log10
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000"}
FONTS = {"axes": "Liberation Sans", "annotations": "Lato", "readouts": "DejaVu Sans"}
LAYOUT = {
    "canvas": (1004, 547), "left": (99.0, 475.46), "top": 83.40,
    "row_step": 137.09, "panel_width": 355.31, "panel_height": 114.24,
    "frame": 1.75, "bar_outline": 2.627, "tick": .70,
    "hatch_pitch": 10.5, "hatch_phase": (3.79, 6.38), "hatch_width": 1.77,
    "floor": .0001, "bar_ratio": .8,
}
# Center of bin zero, bin spacing, last labeled bin, major-tick interval.
COLUMNS = [
    ("weights", "Weight Bit-Width", 127.11, 29.908, 10, 2),
    ("activations", "Data Bit-Width", 501.70, 25.235, 12, 3),
]
# Approximate fractions recovered from the published logarithmic bar heights.
MODELS = [
    ("1.90 mrad",
     [.4793382,.2055057,.1384288,.0874062,.0570419,.0248641,.0049121,.0016037,.0007018,.0001002,.0002005],
     [.0056424,.4936813,0,0,0,.004232,.0126939,.0634791,.0959075,.1340004,.1594002,.0296252,.0014105]),
    ("2.03 mrad",
     [.6451543,.175264,.0859094,.0590443,.0259649,.005915,.0019047,.0007018,.0001003,.0002005],
     [.0056428,.4937224,0,0,.0028213,.0028213,.060661,.1029828,.1340116,.143886,.0507865,.0028213]),
    ("2.38 mrad",
     [.7447137,.1562813,.0689678,.0235577,.0044109,.0011026,.0007018,.0003007],
     [.0056427,.4936758,0,.0028213,.0014106,.0888662,.0874545,.1692825,.1058002,.0395004,.0056427]),
]


def add(parent, tag, **attrs):
    def value(v):
        return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): value(v) for k, v in attrs.items()})


def rect(parent, x, y, w, h, **style):
    return add(parent, "rect", x=x, y=y, width=w, height=h, **style)


def line(parent, x, y, u, v, width):
    add(parent, "line", x1=x, y1=y, x2=u, y2=v, stroke=PALETTE["ink"], stroke_width=width)


def label(parent, x, y, string, size, family="axes", stretch=1, **attrs):
    if stretch != 1:
        transform = attrs.pop("transform", "")
        attrs["transform"] = f"{transform} translate({x} {y}) scale({stretch} 1)"
        x = y = 0
    add(parent, "text", x=x, y=y, font_family=FONTS[family], font_size=size, **attrs).text = string


def bars(parent, defs, key, col, values, x, y, center, step):
    w, h = LAYOUT["panel_width"], LAYOUT["panel_height"]
    bottom = y + h
    clip_id = key + "-bins"
    clip = add(defs, "clipPath", id=clip_id)
    outlines = []
    for index, fraction in enumerate(values):
        if fraction <= 0:
            continue
        top = y + h * log10(fraction) / log10(LAYOUT["floor"])
        left = center + (index - LAYOUT["bar_ratio"] / 2) * step
        right = left + step * LAYOUT["bar_ratio"]
        rect(clip, left, top, right-left, max(0, bottom-top))
        outlines.append(f"M{left:.4f} {bottom+2:.4f}V{top:.4f}H{right:.4f}V{bottom+2:.4f}")
    hatch = add(parent, "g", id=key+"-hatching", clip_path=f"url(#{clip_id})")
    pitch, phase = LAYOUT["hatch_pitch"], LAYOUT["hatch_phase"][col]
    for k in range(floor((x+y-phase)/pitch), ceil((x+w+bottom-phase)/pitch)+1):
        intercept = k*pitch + phase
        line(hatch, intercept-y, y, intercept-bottom, bottom, LAYOUT["hatch_width"])
    add(parent, "path", id=key+"-outlines", d=" ".join(outlines), fill="none",
        stroke=PALETTE["ink"], stroke_width=LAYOUT["bar_outline"])


def panel(root, defs, row, col):
    name, title, center, step, last, major = COLUMNS[col]
    key = f"{name}-model-{row+1}"
    x, y = LAYOUT["left"][col], LAYOUT["top"] + row*LAYOUT["row_step"]
    w, h = LAYOUT["panel_width"], LAYOUT["panel_height"]
    g = add(root, "g", id=key)
    bounds = add(defs, "clipPath", id=key+"-frame")
    rect(bounds, x, y, w, h)
    data = add(g, "g", id=key+"-bars", clip_path=f"url(#{key}-frame)")
    bars(data, defs, key, col, MODELS[row][col+1], x, y, center, step)
    ticks = add(g, "g", id=key+"-ticks")
    for i in range(-major*2, (last//major+2)*4):
        px = center + i*step*major/4
        if x < px < x+w:
            length = 10.51 if i % 4 == 0 else 5.25
            line(ticks, px, y, px, y+length, LAYOUT["tick"])
            line(ticks, px, y+h, px, y+h-length, LAYOUT["tick"])
    for side in (0,1):
        px = x+side*w
        line(ticks, px, y+h/2, px+(1-2*side)*10.51, y+h/2, LAYOUT["tick"])
    rect(g, x, y, w, h, fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["frame"])
    labels = add(g, "g", id=key+"-labels")
    if col == 0:
        for py, exp in zip((y+17.1, y+65.3, y+114.2), ("0","−2","−4")):
            start = 62.6 if exp == "0" else 53.5
            label(labels, start, py, "10", 22)
            label(labels, start+24, py-7.8, exp, 16)
    if row == len(MODELS)-1:
        for index in range(0,last+1,major):
            label(labels, center+index*step, y+h+21.1, str(index), 22, text_anchor="middle")
        label(labels, x+w, y+h+48.4, title, 26.4, stretch=.995, text_anchor="end")


def draw():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    add(svg, "title").text = "Muon tracking HGQ models — weight and activation bit-width distributions"
    defs = add(svg, "defs")
    rect(svg, 0, 0, w, h, fill=PALETTE["paper"])
    for row in range(len(MODELS)):
        for col in range(len(COLUMNS)):
            panel(svg, defs, row, col)
    labels = add(svg, "g", id="shared-labels")
    label(labels, 0, 0, "Fraction", 32.77, stretch=.97, transform="translate(44.17 197.79) rotate(-90)")
    label(labels, 840.53, 78.22, "Resolution", 28, "annotations", stretch=.981)
    for row, (name,*_) in enumerate(MODELS):
        number, unit = name.split()
        baseline = (149.1, 287.1, 423.3)[row]
        label(labels, 848.5, baseline, number, 22.2, "readouts", stretch=.895)
        label(labels, 896.8-(.35 if row else 0), baseline, unit, 24.83,
              "annotations", stretch=.997)
    # Four small fragments of the preceding caption visible inside the source crop.
    marks = add(svg, "g", id="cropped-caption-fragments")
    add(marks, "path", d="M350 23Q353 17 360 21Q366 25 368 20H370Q368 28 360 25Q353 21 352 24Z M649 20H653Q653 23 657 20H660Q653 28 649 22Z M805 20H807L810 24L809 25Z M982 20H984L980 25L979 24Z")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    draw()
