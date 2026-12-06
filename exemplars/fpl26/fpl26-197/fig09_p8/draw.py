"""Draw the COMET path-jitter capacity plot with editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "grid": "#DFDFDF",
    "frame": "#D5D6D5", "annotation": "#1E3FAF",
    "cache": ("#3B82F6", "#60A5FA", "#93C5FD", "#BFDBFE", "#DBEAFE"),
    "bitmap": ("#F87171", "#FCA5A5", "#FECACA", "#FEE2E2", "#FEF2F2"),
}
FONTS = {"family": "Nimbus Roman", "tick": 32.05, "title": 36.65, "note": 25.05,
         "legend": 32.25}
LAYOUT = {
    "width": 845, "height": 430, "left": 143, "right": 824.3, "top": 26.4,
    "baseline": 322.59, "pixels_per_1000": 48.58, "first_group": 219.98,
    "group_step": 131.62, "bar_width": 46.05, "stroke": 1.85,
}
# Jitter (ms), cache sets, and capacities estimated from the plotted heights.
DATA = [(0.5, 32, 4680, 4120), (1.0, 64, 2368, 2062),
        (2.0, 128, 1198, 1028), (3.0, 256, 604, 685), (4.0, 256, 604, 514)]
SERIES = [("cache", "COMET Cache (400G)"), ("bitmap", "COMET Bitmap (400G)")]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): str(v) for k, v in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, fill, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=fill, **attrs)


def line(parent, x1, y1, x2, y2, color=PALETTE["ink"], **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=color, stroke_width=LAYOUT["stroke"], **attrs)


def label(parent, x, y, value, size="tick", anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, font_size=FONTS[size],
            text_anchor=anchor, **attrs).text = str(value)


def y_at(value):
    return LAYOUT["baseline"] - value * LAYOUT["pixels_per_1000"] / 1000


def center(i):
    return LAYOUT["first_group"] + i * LAYOUT["group_step"]


def draw_axes(root):
    axes = group(root, "axes")
    left, base = LAYOUT["left"], y_at(0)
    line(axes, left, LAYOUT["top"], left, base)
    line(axes, left - 8, base, LAYOUT["right"], base)
    for value in range(0, 6001, 2000):
        y = y_at(value)
        line(axes, left - 8, y, left, y)
        label(axes, left - 15.85, y + 10.95, value, anchor="end")
    for i, (jitter, *_) in enumerate(DATA):
        x = center(i)
        line(axes, x, base, x, base + 8)
        label(axes, x, base + 38.3, f"{jitter:.1f}")
    label(axes, (left + LAYOUT["right"]) / 2, 402, "Path Jitter (ms)", "title")
    label(axes, 0, 0, "Max Connections", "title",
          transform="translate(46 175) rotate(-90)")


def draw_series(root):
    bars = group(root, "capacity-bars")
    notes = group(root, "cache-set-labels")
    width = LAYOUT["bar_width"]
    for i, (_, sets, cache, bitmap) in enumerate(DATA):
        pair = group(bars, f"jitter-{i + 1}")
        x = center(i)
        for j, ((key, _), value) in enumerate(zip(SERIES, (cache, bitmap))):
            rect(pair, x + (j - 1) * width, y_at(value), width, y_at(0) - y_at(value),
                 PALETTE[key][i], stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])
        for content, gap in [(sets, 32.25), ("sets", 12.4)]:
            label(notes, x - width / 2, y_at(cache) - gap, content, "note",
                  font_weight="bold", fill=PALETTE["annotation"])


def draw_legend(root):
    legend = group(root, "legend")
    rect(legend, 377, 43, 430.4, 100.6, PALETTE["paper"], rx=5.8,
         fill_opacity=0.9, stroke=PALETTE["frame"], stroke_width=LAYOUT["stroke"])
    for i, (key, caption) in enumerate(SERIES):
        y = 55.9 + 45.55 * i
        rect(legend, 389.8, y, 64.3, 22.55, PALETTE[key][0],
             stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])
        label(legend, 479.7, y + 22.13 + 0.45 * i, caption, "legend", anchor="start",
              letter_spacing=(-0.032, -0.108)[i])


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(w),
                              "height": str(h), "viewBox": f"0 0 {w} {h}",
                              "font-family": FONTS["family"]})
    rect(root, 0, 0, w, h, PALETTE["paper"])
    grid = group(root, "grid")
    for value in range(2000, 6001, 2000):
        line(grid, LAYOUT["left"], y_at(value), LAYOUT["right"], y_at(value),
             PALETTE["grid"], stroke_dasharray="1.85 3.01")
    draw_series(root)
    draw_axes(root)
    draw_legend(root)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
