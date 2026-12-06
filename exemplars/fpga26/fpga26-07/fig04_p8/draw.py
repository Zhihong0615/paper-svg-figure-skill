"""Draw Figure 4 from its measured geometry. All dimensions are in SVG pixels."""
from dataclasses import dataclass
from math import ceil, floor
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"ink": "#000000", "paper": "#FFFFFF"}
FONTS = {"sans": "Liberation Sans", "axis": 27, "tick": 23, "exponent": 16}
LAYOUT = {
    "width": 987, "height": 517, "top": 43.8, "row_pitch": 140.075,
    "panel_height": 116.7, "panel_width": 362.85, "bar_ratio": .8,
    "bar_stroke": 2.7, "frame_stroke": 1.8,
    "hatch_pitch": 10.744, "tile_pitch": 64.44, "tile_y": 222, "hatch_width": 1.8,
    "accuracy_x": 871.6, "x_tick_y": 462.4, "x_title_y": 490.35,
}

@dataclass(frozen=True)
class Column:
    key: str
    label: str
    left: float
    zero_x: float
    bin_pitch: float
    tick_step: int
    tile_x: int
    tile_alignment: float
    hatch_phase: float

COLUMNS = (
    Column("weights", "Weight Bit-Width", 96.43, 127.94, 37.475, 2, 207, -.42, .48),
    Column("activations", "Data Bit-Width", 482.2, 509.04, 25.78, 3, 608, .16, -.13),
)

# Depth of each bar cap below the upper frame on the original log-fraction
# scale. A missing bin has no visible bar. Each tuple starts at zero bits.
MODELS = (
    ("75.3", (2.95,33.75,36.35,41.35,47.75,56.42,64.01,74.75,106.28),
     (22.15,None,54.15,None,54.15,30.42,17.55,20.28,25.55,38.28,38.28,49.01,62.95)),
    ("74.5", (1.37,41.8,48.27,55,63.47,79.93,97.47),
     (15.27,42.47,38.27,49,36.47,25,22.14,28.47,35.14,42.47,54.2,54.2)),
    ("72.4", (0,52.6,62.73,71.93,92.33),
     (10.84,38.33,29.40,32.6,35.13,25,33.8,40.27,42.6,63)),
)

def element(parent, tag, **attrs):
    values = {k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
              for k, v in attrs.items()}
    return ET.SubElement(parent, tag, values)

def group(parent, name):
    return element(parent, "g", id=name)

def line(parent, x1, y1, x2, y2, width):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=PALETTE["ink"], stroke_width=width)

def label(parent, value, x, y, size, anchor="start", scale=1, rotation=0):
    transform = f"translate({x:.3f} {y:.3f}) rotate({rotation}) scale({scale} 1)"
    element(parent, "text", transform=transform, text_anchor=anchor,
            font_size=size, font_family=FONTS["sans"]).text = str(value)

def tile_spans(start, end, origin, alignment):
    stride = LAYOUT["tile_pitch"]
    for index in range(floor((start-origin)/stride)-1, ceil((end-origin)/stride)+1):
        left = origin + round(index*stride+alignment)
        right = origin + round((index+1)*stride+alignment)
        if right > start and left < end:
            yield left, right

def draw_bar(parent, name, x, y, width, bottom, col):
    """Intersect a regularly spaced family of 45-degree lines with the bar."""
    bar = group(parent, name)
    right = x + width
    pitch = LAYOUT["hatch_pitch"]
    segments = []
    for left, tile_right in tile_spans(x, right, col.tile_x, col.tile_alignment):
        for upper, lower in tile_spans(y, bottom, LAYOUT["tile_y"], -.13):
            # Each printed hatch tile starts on a whole-pixel boundary.
            phase = left + upper + col.hatch_phase
            x0, x1 = max(x, left), min(right, tile_right)
            y0, y1 = max(y, upper), min(bottom, lower)
            for k in range(ceil((x0+y0-phase)/pitch), floor((x1+y1-phase)/pitch)+1):
                intercept = phase + k*pitch
                start, end = max(x0, intercept-y1), min(x1, intercept-y0)
                segments.append(f"M{start:.3f},{intercept-start:.3f}L{end:.3f},{intercept-end:.3f}")
    element(bar, "path", d=" ".join(segments), fill="none", stroke=PALETTE["ink"],
            stroke_width=LAYOUT["hatch_width"])
    element(bar, "path", d=f"M{x},{bottom}V{y}H{right}V{bottom}", fill="none",
            stroke=PALETTE["ink"], stroke_width=LAYOUT["bar_stroke"])

def axes(parent, col, row, top, bottom):
    ticks = group(parent, "ticks-"+parent.get("id"))
    left, right = col.left, col.left+LAYOUT["panel_width"]
    interval = col.bin_pitch*col.tick_step/4
    for i in range(ceil((left-col.zero_x)/interval), floor((right-col.zero_x)/interval)+1):
        x = col.zero_x + i*interval
        major = i%4 == 0
        length, width = (10.8,.72) if major else (5.4,.54)
        line(ticks, x, top, x, top+length, width)
        line(ticks, x, bottom, x, bottom-length, width)
        if major and row == len(MODELS)-1:
            label(ticks, i*col.tick_step//4, x, LAYOUT["x_tick_y"], FONTS["tick"], "middle", scale=.93)
    for x, direction in [(left,1),(right,-1)]:
        line(ticks, x, (top+bottom)/2, x+10.8*direction, (top+bottom)/2,.72)
    element(parent, "rect", x=left,y=top,width=right-left,height=bottom-top,
            fill="none",stroke=PALETTE["ink"],stroke_width=LAYOUT["frame_stroke"])
    if col.key == "weights":
        for i, exponent in enumerate(["0","−2","−4"]):
            baseline = top+17.65+48.9*i
            split = 84.1 if i==0 else 74.8
            label(ticks, "10", split, baseline, FONTS["tick"], "end")
            label(ticks, exponent, split, baseline-8.35, FONTS["exponent"], scale=.94)

def make_figure():
    w,h=LAYOUT["width"],LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text="Weight and activation bit-widths of HGQ models"
    element(svg, "rect", width=w,height=h,fill=PALETTE["paper"])
    for row,(accuracy,*series) in enumerate(MODELS):
        top = LAYOUT["top"]+row*LAYOUT["row_pitch"]
        bottom = top+LAYOUT["panel_height"]
        model = group(svg,f"model-{row+1}")
        for col, depths in zip(COLUMNS,series):
            name=f"{col.key}-{row+1}"
            panel=group(model,name)
            width=col.bin_pitch*LAYOUT["bar_ratio"]
            for i,depth in enumerate(depths):
                if depth is not None:
                    draw_bar(panel,f"{name}-bit-{i}",col.zero_x+i*col.bin_pitch-width/2,
                             top+depth,width,bottom,col)
            axes(panel,col,row,top,bottom)
        label(model, accuracy, LAYOUT["accuracy_x"], top+68.55, 24, scale=.98)
        label(model, "%", LAYOUT["accuracy_x"]+48.6, top+68.55, 24)
    titles=group(svg,"axis-titles")
    for col in COLUMNS:
        label(titles,col.label,col.left+LAYOUT["panel_width"],LAYOUT["x_title_y"],
              FONTS["axis"],"end",scale=.994)
    label(titles,"Fraction",40.2,139.8,FONTS["axis"],scale=.981,rotation=-90)
    label(titles,"Accuracy",858.3,40.15,FONTS["axis"],scale=.977)
    ET.indent(svg)
    return ET.ElementTree(svg)

if __name__ == "__main__":
    make_figure().write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)
