"""Regenerate Figure 12 using only standard-library SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(green="#0FB980", blue="#3B82F6", orange="#F97316",
               ink="#000000", paper="#FFFFFF", grid="#AAAAAA", note="#545554")
FONTS = {"serif": "DejaVu Serif", "tick": 6, "axis": 7.5, "legend": 7, "note": 6.5}
# Dimensions in figure points, with the origin at the first panel's top-left.
LAYOUT = dict(canvas=(1035, 505), origin=(111.09, 84.17), scale=4.0900,
              width=52.004717, height=63.648, spacing=84.247642,
              x_inset=5.468990, x_step=10.628207)
LENGTHS = (128, 256, 512, 1024, 2048)
SERIES = (("Proposed-1", "green", "circle", None),
          ("Proposed-2", "blue", "square", "7.4 3.2"),
          ("Azure-Lily", "orange", "diamond", "2 3.3"))
# Each scale is specified by the position of the unit baseline and points per unit.
PANELS = [
    dict(id="speedup", label="Speedup", title_pos=(-16.445,48.4411875),
         baseline=60.754909, unit=8.7038045, ticks=(2,4,6),
         green=(1.580404, 2.279546, 4.138021, 5.818280, 7.535950),
         blue=(1.482706, 2.230560, 3.890210, 5.538990, 7.647877)),
    dict(id="area-efficiency", label="Inference/s/mm²", title_pos=(-22.15,63.1443125),
         baseline=52.799033, unit=29.253518, ticks=(1.,1.5,2.,2.5),
         green=(0.986588, 1.261527, 1.964483, 2.261044, 2.414634),
         blue=(0.699044, 1.107066, 1.711918, 2.068273, 2.439024)),
    dict(id="energy-efficiency", label="Inference/J", title_pos=(-22.15,52.8474375),
         baseline=51.509812, unit=43.350674, ticks=(1.,1.5,2.),
         green=(1.713404, 1.552421, 1.478973, 1.456164, 1.428610),
         blue=(1.902793, 1.791270, 1.675099, 1.660750, 1.676376),
         guides=((1.4,7.706572),(1.7,18.334779))),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()
                                      if v is not None})


def line(parent, x1, y1, x2, y2, **style):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **style)


def label(parent, x, y, value, size, angle=0, **style):
    transform = f"rotate({angle} {x} {y})" if angle else None
    element(parent, "text", x=x, y=y, font_size=size, transform=transform, **style).text = str(value)


def marker(parent, shape, x, y):
    if shape == "circle":
        element(parent, "circle", cx=x, cy=y, r=2.5)
    else:
        rotation = f"rotate(45 {x} {y})" if shape == "diamond" else None
        element(parent, "rect", x=x-2.5, y=y-2.5, width=5, height=5, transform=rotation)


def draw_panel(chart, defs, index, spec):
    name = spec["id"]
    panel = element(chart, "g", id=name, transform=f"translate({index*LAYOUT['spacing']} 0)")
    w, h = LAYOUT["width"], LAYOUT["height"]
    clip = element(defs, "clipPath", id=f"{name}-clip")
    element(clip, "rect", width=w, height=h)
    xs = [LAYOUT["x_inset"] + j*LAYOUT["x_step"] for j in range(len(LENGTHS))]

    def y(value):
        return spec["baseline"] - (value-1)*spec["unit"]

    grid = element(panel, "g", id=f"{name}-grid", stroke=PALETTE["grid"],
                   stroke_opacity=.095, stroke_width=.8)
    ticks = element(panel, "g", id=f"{name}-ticks")
    tick_style = dict(stroke=PALETTE["ink"], stroke_width=.8)
    for x, n in zip(xs, LENGTHS):
        line(grid, x, 0, x, h)
        line(ticks, x, h, x, h+3.5, **tick_style)
        # Shift the baseline start by one rotated digit for four-digit labels.
        extra = (len(str(n))-3)*2.695845
        label(ticks, x-4.861359-extra, h+18.313709+extra, n, FONTS["tick"], -45)
    for value in spec["ticks"]:
        pos = y(value)
        line(grid, 0, pos, w, pos)
        line(ticks, 0, pos, -3.5, pos, **tick_style)
        label(ticks, -7, pos+2.28125, value, FONTS["tick"], text_anchor="end")
    label(panel, *spec["title_pos"], spec["label"], FONTS["axis"], -90)

    data = element(panel, "g", id=f"{name}-data", clip_path=f"url(#{name}-clip)")
    for title, color, shape, dash in SERIES:
        points = list(zip(xs, map(y, spec.get(color, [1]*len(xs)))))
        series = element(data, "g", id=f"{name}-{title.lower()}")
        element(series, "polyline", points=" ".join(f"{x},{v}" for x,v in points),
                fill="none", stroke=PALETTE[color], stroke_width=2,
                stroke_dasharray=dash, stroke_linejoin="round")
        marks = element(series, "g", fill=PALETTE[color], stroke=PALETTE["paper"], stroke_width=.8)
        for x, v in points:
            marker(marks, shape, x, v)
    for value, left in spec.get("guides", ()):
        line(data, 0, y(value), w, y(value), stroke=PALETTE["note"], stroke_opacity=.5,
             stroke_width=1, stroke_dasharray="3.7 1.6")
        label(panel, left, y(value)-2.15, f"{value}×", FONTS["note"],
              font_weight="bold", fill=PALETTE["note"])
    element(panel, "rect", width=w, height=h, fill="none", **tick_style)


def main():
    width,height = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    element(root, "title").text = "BERT-Tiny speedup and efficiency across sequence lengths"
    defs = element(root, "defs")
    element(root, "rect", width=width, height=height, fill=PALETTE["paper"])
    x,y = LAYOUT["origin"]
    chart = element(root, "g", id="figure", font_family=FONTS["serif"],
                    transform=f"translate({x} {y}) scale({LAYOUT['scale']})")
    for i,spec in enumerate(PANELS):
        draw_panel(chart, defs, i, spec)
    legend = element(chart, "g", id="legend")
    for i,(title,color,_,_) in enumerate(SERIES):
        left = 9.370625 + i*62.415625
        element(legend, "rect", x=left, y=-15.3195, width=14, height=4.9, fill=PALETTE[color])
        label(legend, left+16.8, -10.346, title, FONTS["legend"])
    label(chart, 60.37375, 96.293, "Sequence Length (N)", FONTS["legend"])
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
