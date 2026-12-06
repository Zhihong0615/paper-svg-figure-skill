"""Generate the editable energy-efficiency comparison in replica.svg."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "a100-bf16": "#1f77b4", "a100-int8": "#17becf", "a100-int4": "#ff7f0e",
    "mi210-bf16": "#d62728", "mi210-int8": "#2ca02c", "lut-llm": "#bcbd22",
    "ink": "#000000", "paper": "#ffffff", "legend-border": "#d9d9d9",
}
FONTS = {"family": "DejaVu Sans", "axis": 16.9, "legend": 15.25}
LAYOUT = {
    "canvas": (1065, 371),
    # Left, top, right, baseline and pixels per vertical unit
    "config": (67.02, 21.28, 836.96, 299.4, 46.83),
    "summary": (907.08, 21.28, 1043.96, 322.5, 65.94),
    "first_center": 141.45, "pitch": 124.17, "bar_width": 16.56,
    "summary_center": 975.52, "summary_bar_width": 15.23,
    "legend_box": (74.6, 28.8, 646, 49), "legend_columns": (80.4, 305.7, 537.9),
}
SERIES = (
    ("a100-bf16", "A100 BF16 Baseline"), ("a100-int8", "A100 GPTQ INT8"),
    ("a100-int4", "A100 GPTQ INT4"), ("mi210-bf16", "MI210 BF16 Baseline"),
    ("mi210-int8", "MI210 GPTQ INT8"), ("lut-llm", "LUT-LLM"),
)
# Values digitized from bar heights, in the same order as SERIES.
CONFIGS = (
    ((32, 16), (.580, .930, 1.158, .580, .611, 3.539)),
    ((32, 64), (.603, .889, 1.102, .552, .580, 4.313)),
    ((32, 256), (.589, .857, 1.145, .580, .603, 4.568)),
    ((128, 16), (.580, .921, 1.158, .580, .589, 1.754)),
    ((128, 64), (.603, .889, 1.102, .552, .574, 3.301)),
    ((128, 256), (.589, .857, 1.145, .580, .597, 4.226)),
)
GEOMEAN = (.590, .892, 1.133, .572, .590, 3.456)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def rect(parent, x, y, width, height, fill, **style):
    return element(parent, "rect", x=x, y=y, width=width, height=height, fill=fill, **style)


def label(parent, x, y, value, anchor="middle", **style):
    element(parent, "text", x=x, y=y, text_anchor=anchor, **style).text = str(value)


def tick(parent, x1, y1, x2, y2):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
            stroke=PALETTE["ink"], stroke_width=1.38)


def bars(parent, name, center, width, baseline, scale, values):
    group = element(parent, "g", id=name)
    left = center - width * len(SERIES) / 2
    for i, ((key, _), value) in enumerate(zip(SERIES, values, strict=True)):
        rect(group, left + i * width, baseline - value * scale, width, value * scale,
             PALETTE[key], id=f"{name}-{key}", stroke=PALETTE["ink"], stroke_width=1.76)


def panel(root, name, categories, width, count, ylabel, label_x):
    left, top, right, bottom, scale = LAYOUT[name]
    group = element(root, "g", id=f"{name}-panel")
    for i, (center, caption, values) in enumerate(categories):
        bars(group, f"{name}-group-{i+1}", center, width, bottom, scale, values)
    axes = element(group, "g", id=f"{name}-axes")
    rect(axes, left, top, right-left, bottom-top, "none", stroke=PALETTE["ink"], stroke_width=1.37)
    for i in range(count):
        y = bottom - i * scale
        tick(axes, left-5.9, y, left, y)
        label(axes, left-11.8, y+6.3, i, "end")
    for center, caption, _ in categories:
        tick(axes, center, bottom, center, bottom+5.9)
        label(axes, center, bottom+24.55, caption)
    label(axes, 0, 0, ylabel, transform=f"translate({label_x} {(top+bottom)/2}) rotate(-90)")
    return axes


def legend(root):
    group = element(root, "g", id="legend", font_size=FONTS["legend"])
    rect(group, *LAYOUT["legend_box"], PALETTE["paper"], rx=3,
         stroke=PALETTE["legend-border"], stroke_width=1.7)
    for i, (key, caption) in enumerate(SERIES):
        x = LAYOUT["legend_columns"][i//2]
        y = 35.5 + (i%2) * 22.25
        rect(group, x, y, 30.7, 10.8, PALETTE[key], stroke=PALETTE["ink"], stroke_width=1.76)
        label(group, x+42.7, y+11, caption, "start")


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["family"],
                                                       "font-size": str(FONTS["axis"])})
    element(root, "title").text = "Energy efficiency across inference configurations"
    rect(root, 0, 0, w, h, PALETTE["paper"])
    categories = [(LAYOUT["first_center"]+i*LAYOUT["pitch"], f"[{a},{b}]", values)
                  for i, ((a,b), values) in enumerate(CONFIGS)]
    axes = panel(root, "config", categories, LAYOUT["bar_width"], 6, "Energy Efficiency (tokens/J)", 33.65)
    label(axes, 452, 347, "Inference Config ([input len, output len])")
    panel(root, "summary", [(LAYOUT["summary_center"], "Geomean", GEOMEAN)],
          LAYOUT["summary_bar_width"], 5, "Normalized Energy Eff.", 873.85)
    legend(root)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
