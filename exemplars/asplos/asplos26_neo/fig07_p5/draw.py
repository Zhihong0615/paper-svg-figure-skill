"""Draw Neo Figure 7 as editable SVG. Coordinates are in reference pixels."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#d0cdcd",
    "bars": ("#d7f3dc", "#74c69d", "#40916b"),
    "swatches": ("#dff4df", "#8bcda4", "#589c75"),
}
FONTS = {"family": "Liberation Sans", "size": 32.5}
LAYOUT = {
    "canvas": (1040, 311), "frame": (121, 36.4, 1018.6, 243.95),
    "tick_y": (243.95, 191.5, 138.95, 88.95, 36.4),
    "number_baselines": (255, 202.6, 150, 97.7, 45.2),
    "label_baseline": 284.2, "stroke": 1.9,
    "legend": (739.35, 40.6, 269.9, 120.1),
}
SERIES = ("90th Percentile", "95th Percentile", "99th Percentile")
# Scene, tick center, label center, four bar boundaries, percentile values.
SCENES = (
    ("Family", 196.5, 200, (131.1, 173.65, 218.65, 261.1), (2, 2, 5)),
    ("Francis", 346.5, 344.5, (281.1, 323.65, 366.15, 408.5), (4, 6, 14)),
    ("Lighthouse", 496.5, 497.5, (431.2, 473.65, 516.15, 558.5), (7, 12, 31)),
    ("Horse", 646.1, 645.5, (581.2, 623.7, 666.2, 708.6), (0, 1, 2)),
    ("Playground", 796.1, 799, (731.2, 773.7, 816.2, 858.6), (2, 3, 5)),
    ("Train", 946.1, 944.5, (878.7, 923.7, 966.2, 1008.6), (4, 7, 15)),
)
# Source raster rounds bar tops at these ordinate positions.
TOPS = {1:238.9, 2:233.95, 3:228.95, 4:223.9, 5:218.9, 6:213.9,
        7:208.9, 12:181.5, 14:171.45, 15:166.45, 31:83.95}


# Optical glyph origins relative to each label anchor. SVG text accepts a list
# of x positions, preserving each label as one selectable text object.
LABEL_OFFSETS = {
    "Family": (-47.75, -29.25, -11.25, 16.5, 23.5, 31),
    "Francis": (-53.5, -34.75, -24, -6.5, 11.75, 29, 36.5),
    "Lighthouse": (-80.75, -62.5, -55, -36.5, -17.75, -8.5, 9.75, 28.75, 46.5, 62.5),
    "Horse": (-44, -20.25, -1.75, 9, 25.5),
    "Playground": (-82.75, -61.5, -54.25, -37, -20.25, -2.25, 8.75, 27.25, 45, 63.75),
    "Train": (-35.25, -18.75, -8, 9.5, 17),
    "Order Difference": (-120.1, -95.35, -83.85, -65.85, -48.35, -37.6, -28.35, -5.6,
                         2.15, 11.15, 20.15, 37.65, 48.15, 65.65, 84.15, 101.15),
    "0": (-17.85,), "10": (-34.4, -17.4), "20": (-35.4, -17.4),
    "30": (-35.15, -17.4), "40": (-35.15, -17.4),
}
for caption in ("90th Percentile", "95th Percentile", "99th Percentile"):
    LABEL_OFFSETS[caption] = (0.5, 19, 37.75, 47, 64, 74, 95, 112.5, 123.25,
                              140.5, 158, 176.75, 186.25, 193.75, 200.5)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, x, y, width, height, fill, stroke="none"):
    return element(parent, "rect", x=x, y=y, width=width, height=height,
                   fill=fill, stroke=stroke, stroke_width=LAYOUT["stroke"], stroke_linejoin="round")


def line(parent, x1, y1, x2, y2, color, width):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=width)


def label(parent, x, y, value, anchor="middle", **attrs):
    offsets = LABEL_OFFSETS.get(str(value))
    if offsets:
        x = " ".join(f"{x + offset:.2f}" for offset in offsets)
        anchor = "start"
    element(parent, "text", x=x, y=y, text_anchor=anchor, font_family=FONTS["family"],
            font_size=FONTS["size"], **attrs).text = str(value)


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "Temporal similarity of sort order per tile"
    box(svg, 0, 0, w, h, PALETTE["paper"])
    left, top, right, base = LAYOUT["frame"]
    ink = PALETTE["ink"]
    grid = group(svg, "horizontal-grid")
    for y in LAYOUT["tick_y"][1:-1]:
        line(grid, left, y, right, y, PALETTE["grid"], 1.9)
    bars = group(svg, "percentile-bars")
    for scene, _, _, edges, values in SCENES:
        panel = group(bars, scene.lower())
        for x, end, value, color in zip(edges, edges[1:], values, PALETTE["bars"]):
            if value:
                y = TOPS.get(value, base - value * (base - top) / 40)
                box(panel, x, y, end - x, base - y, color, ink)
    axes = group(svg, "axes")
    box(axes, left, top, right-left, base-top, "none", ink)
    for i, (y, baseline) in enumerate(zip(LAYOUT["tick_y"], LAYOUT["number_baselines"])):
        line(axes, 111, y, left, y, ink, 2)
        label(axes, 91.6 if i == 0 else 90.9, baseline, i*10, "end")
    for scene, center, label_center, _, _ in SCENES:
        line(axes, center, base, center, 253.4, ink, 2.4)
        label(axes, label_center, LAYOUT["label_baseline"], scene)
    label(axes, 0, 0, "Order Difference", transform="translate(44.3 138.4) rotate(-90)")
    legend = group(svg, "legend")
    box(legend, *LAYOUT["legend"], PALETTE["paper"], ink)
    for i, (caption, color) in enumerate(zip(SERIES, PALETTE["swatches"])):
        y = (50.8, 89.55, 128.05)[i]
        box(legend, 749.5, y, 22.5, 22.5, color, ink)
        label(legend, 781.9, y+22.3, caption, "start")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    draw()
