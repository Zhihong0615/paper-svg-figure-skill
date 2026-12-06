"""Generate the latency comparison as editable SVG. Geometry is in target pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "load": "#990000",
    "transfer": "#0B5394", "execute": "#F6B26B",
}
FONTS = {"family": "Liberation Serif", "label": 39, "time": 32, "small_time": 26}
LAYOUT = {
    "width": 1073, "height": 491, "left": 21.98, "bar_height": 63.54,
    "stroke": 2.32, "legend_y": 427.03, "legend_height": 41.88,
    "swatch_width": 70.8,
}

# Each stage ends at a measured x-coordinate. The source uses schematic widths.
ROWS = [
    ("software", 21.71, [("execute", 907.72)], ("SoA SW", 918.65, 67.1)),
    ("software-pyramid", 102.03, [("execute", 464.62)],
     ("SoA SW - Pyramidal", 474.3, 147.1)),
    ("hardware", 184.43, [("load", 56.68), ("transfer", 92.9), ("execute", 136.85)],
     ("SoA HW", 184.8, 229.2)),
    ("hardware-pyramid", 264.96,
     [("load", 55.79), ("transfer", 61.15), ("execute", 68.85),
      ("load", 102.72), ("transfer", 108.49), ("execute", 116.48),
      ("load", 149.83), ("transfer", 155.1), ("execute", 162.49)],
     ("SoA HW - Pyramidal", 202.6, 309.2)),
    ("this-work", 344.5,
     [("load", 54.9), ("transfer", 59.8), ("execute", 68.77),
      ("transfer", 72.95), ("execute", 80.0), ("transfer", 85.12), ("execute", 92.08)],
     ("This Work", 113.0, 392.1)),
]
TIMES = {
    "software": ("2247s", 826.7, 77.1, "time"),
    "software-pyramid": ("1168s", 384.6, 160.5, "time"),
    "hardware": ("8.5s", 93.6, 244.4, "small_time"),
}
LEGEND = [
    ("load", 21.98, "Bitstream Load", 101.25),
    ("transfer", 416.92, "Data Transfer", 497.35),
    ("execute", 784.34, "Exec. Time", 864.0),
]


def group(parent, name):
    return ET.SubElement(parent, "g", id=name)


def box(parent, x, y, width, height, stage):
    ET.SubElement(parent, "rect", x=str(x), y=str(y), width=f"{width:.3f}",
                  height=str(height), fill=PALETTE[stage], stroke=PALETTE["ink"],
                  **{"stroke-width": str(LAYOUT["stroke"]), "stroke-linejoin": "round"})


# Optical spacing for the display lettering, in pixels at the reference size.
# Word starts are relative to the label anchor, so a row can move as a unit.
WORD_SPACING = {
    "SoA": [0, 21, 41.5], "SW": [0, 21], "HW": [0, 30],
    "Pyramidal": [0, 22.5, 43.5, 57.5, 77.5, 109.5, 121.5, 143.5, 161.5],
    "This": [0, 25, 46, 56], "Work": [0, 35, 56, 70],
    "Bitstream": [0, 24, 35, 46, 63, 75, 88, 107, 126],
    "Load": [0, 22, 43, 62], "Data": [0, 29, 48, 60],
    "Transfer": [0, 21, 35, 54, 75, 91, 103, 122],
    "Exec.": [0, 22, 42, 59, 76], "Time": [0, 22, 34, 65],
}
WORD_STARTS = {
    "SoA SW": (0, 76), "SoA SW - Pyramidal": (0, 76, 143, 165.5),
    "SoA HW": (0, 78), "SoA HW - Pyramidal": (0, 78, 154, 176.5),
    "This Work": (-1, 80), "Bitstream Load": (-1.25, 166.75),
    "Data Transfer": (0, 86.65), "Exec. Time": (0, 94),
}


def label(parent, content, x, baseline, role="label"):
    text = ET.SubElement(parent, "text", x=str(x), y=str(baseline),
                         **{"font-size": str(FONTS[role])})
    if content not in WORD_STARTS:
        text.text = content
        return
    scale = FONTS[role] / 39
    for index, (word, start) in enumerate(zip(content.split(), WORD_STARTS[content])):
        origins = WORD_SPACING.get(word, [0])
        positions = " ".join(f"{x + (start + dx) * scale:.2f}" for dx in origins)
        span = ET.SubElement(text, "tspan", x=positions)
        span.text = word
        if index < len(WORD_STARTS[content]) - 1:
            span.tail = " "


def build():
    width, height = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                     height=str(height), viewBox=f"0 0 {width} {height}",
                     **{"font-family": FONTS["family"], "fill": PALETTE["ink"]})
    ET.SubElement(svg, "title").text = "Latency comparison for pyramidal 3D image registration"
    ET.SubElement(svg, "rect", width="100%", height="100%", fill=PALETTE["paper"])
    chart = group(svg, "implementations")
    for name, y, stages, caption in ROWS:
        row = group(chart, name)
        x = LAYOUT["left"]
        for stage, end in stages:
            box(row, x, y, end-x, LAYOUT["bar_height"], stage)
            x = end
        label(row, *caption)
        if name in TIMES:
            label(row, *TIMES[name])
    key = group(svg, "legend")
    for stage, x, caption, label_x in LEGEND:
        item = group(key, "legend-" + stage)
        box(item, x, LAYOUT["legend_y"], LAYOUT["swatch_width"], LAYOUT["legend_height"], stage)
        label(item, caption, label_x, 461.2)
    ET.indent(svg)
    return ET.ElementTree(svg)


if __name__ == "__main__":
    build().write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
