"""Draw ARMOR Figure 8 as editable SVG. Run with python3 draw.py."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "Random": "#DA7842", "L1": "#34692E", "L2": "#489CD0",
    "MeanAct": "#93358F", "Taylor": "#65A542",
    "grid": "#D9D9D9", "paper": "#FFFFFF", "ink": "#000000", "hairline": "#C3C3C3",
}
FONTS = {"family": "Nimbus Roman", "percent": "Liberation Serif", "size": 41.5}
LAYOUT = {
    "width": 1404, "height": 350, "left": 151.3, "right": 1383.6,
    "baseline": 245.4, "grid_step": 48.67, "minimum": 40, "tick_step": 10,
    "grid_width": 3.25, "bar_width": 13.58, "series_pitch": 17.15,
    "tick_baseline": 285.75, "title_x": 562, "title_baseline": 328.6,
    "legend_box": (650.4, 22.2, 729.6, 47.85), "key_size": 20.35,
}
MACS = ("1.00", "0.80", "0.64", "0.51", "0.41", "0.33",
        "0.26", "0.21", "0.17", "0.13", "0.11")
# Approximate robustness percentages recovered from the printed bar heights.
ROBUSTNESS = {
    "Random": (75.71,73.19,70.06,66.55,61.24,59.25,58.45,56.85,52.74,52.60,50.88),
    "L1": (75.71,68.41,66.95,65.75,64.69,64.55,64.55,63.49,63.49,62.56,51.01),
    "L2": (75.71,75.45,74.65,74.25,73.46,72.93,72.53,72.66,72.13,71.73,45.84),
    "MeanAct": (75.71,75.84,75.97,74.25,73.45,71.06,70.27,61.77,58.71,54.86,54.59),
    "Taylor": (75.71,75.44,75.18,74.65,73.98,74.38,73.72,73.98,73.45,71.33,70.80),
}
LEGEND_KEYS = (669.95, 855.25, 947.05, 1039.45, 1237.9)


def node(parent, tag, **attrs):
    def format_value(v):
        return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): format_value(v) for k, v in attrs.items()
    })


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def rect(parent, x, y, width, height, color, **attrs):
    return node(parent, "rect", x=x, y=y, width=width, height=height,
                fill=PALETTE[color], **attrs)


# Letter positions preserve the original chart's tight typesetting.
# Unlisted labels use the font's own advances.
LETTER_OFFSETS = {
    "Random": (0, 27, 45.25, 66.25, 86.5, 105.75),
    "L1": (0, 24), "L2": (0, 23.75),
    "MeanAct": (0, 36.5, 54, 72.25, 92.75, 123, 141),
    "Taylor": (0, 24.25, 42.75, 63.5, 75, 95.75),
    "Normalized # of MACs": (0, 29.5, 49.75, 63.25, 95.25, 113.75, 124.75,
                             136.5, 154.75, 172.75, 193.5, 202.5, 224.25,
                             233.75, 254.75, 268.75, 277.75, 313.75, 343.75, 370.75),
    "Robustness": (0, 27.25, 47.25, 68.25, 88, 104.5, 115.75, 136.25, 154, 170.25),
}


def label(parent, x, y, value, offsets=None, **attrs):
    offsets = LETTER_OFFSETS.get(value) if offsets is None else offsets
    positions = " ".join(f"{x + dx:.2f}" for dx in offsets) if offsets else x
    node(parent, "text", stroke=PALETTE["ink"], stroke_width=0.3,
         x=positions, y=y, **attrs).text = value


def y_at(percent):
    return LAYOUT["baseline"] - (percent - LAYOUT["minimum"]) * LAYOUT["grid_step"] / LAYOUT["tick_step"]


def center(index):
    pitch = (LAYOUT["right"] - LAYOUT["left"]) / len(MACS)
    return LAYOUT["left"] + (index + 0.5) * pitch


def draw_chart(svg):
    grid = group(svg, "horizontal-grid")
    ticks = group(svg, "tick-labels")
    for i in range(5):
        value = LAYOUT["minimum"] + i * LAYOUT["tick_step"]
        y = y_at(value)
        rect(grid, LAYOUT["left"], y - LAYOUT["grid_width"]/2,
             LAYOUT["right"] - LAYOUT["left"], LAYOUT["grid_width"], "grid")
        label(ticks, 64.9, y + 10.9, f"{value}%", (0, 20.85, 41.6), font_family=FONTS["percent"])

    bars = group(svg, "saliency-series")
    for j, (name, values) in enumerate(ROBUSTNESS.items()):
        series = group(bars, f"bars-{name}")
        for i, value in enumerate(values):
            x = center(i) + (j - (len(ROBUSTNESS)-1)/2) * LAYOUT["series_pitch"]
            y = y_at(value)
            rect(series, x - LAYOUT["bar_width"]/2, y, LAYOUT["bar_width"],
                 LAYOUT["baseline"] - LAYOUT["grid_width"]/2 - y, name)
    for i, name in enumerate(MACS):
        label(ticks, center(i) - 36.0, LAYOUT["tick_baseline"], name, (0, 20.5, 30.8, 50.35))

    titles = group(svg, "axis-titles")
    label(titles, LAYOUT["title_x"], LAYOUT["title_baseline"], "Normalized # of MACs")
    label(titles, 10.75, 49.5, "Robustness", transform="translate(0 250) rotate(-90)")
    rect(titles, 559.4, 294, 391.5, 0.96, "hairline")


def draw_legend(svg):
    legend = group(svg, "legend")
    rect(legend, *LAYOUT["legend_box"], "paper", stroke=PALETTE["ink"],
         stroke_width=2.55, stroke_linejoin="round")
    for name, x in zip(ROBUSTNESS, LEGEND_KEYS, strict=True):
        item = group(legend, f"key-{name}")
        rect(item, x, 36.25, LAYOUT["key_size"], LAYOUT["key_size"], name)
        label(item, x + 28.35, 57.15, name)


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                     height=str(height), viewBox=f"0 0 {width} {height}")
    node(svg, "title").text = "Robustness using different saliency functions"
    rect(svg, 0, 0, width, height, "paper")
    chart = group(svg, "robustness-chart", font_family=FONTS["family"], font_size=FONTS["size"])
    draw_chart(chart)
    draw_legend(chart)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
