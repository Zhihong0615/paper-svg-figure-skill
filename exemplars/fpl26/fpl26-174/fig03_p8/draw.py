"""Draw Figure 3 with a shared throughput scale and log2 tile-count axes."""
from math import log2
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#dfdfdf",
               blue="#1f77b4", red="#d62728")
FONTS = dict(family="DejaVu Sans", tick=23.2, label=27.38)
LAYOUT = dict(width=1037, height=248, crop_top=20, crop_left=20,
              left=100.38, panel_stride=474.93, first_tick=118.56,
              octave=80.423, bottom=155.8, zero=152.39, px_per_unit=.406,
              tick_baseline=193, label_baseline=227)
TILES = (8, 16, 32, 64, 128, 184)
X_TICKS = (8, 16, 32, 64, 128, 256)
# Throughput per tile estimated from marker positions in the supplied crop.
SERIES = (("blue", "circle", 1.411), ("red", "square", 2.212))


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def line(parent, x1, y1, x2, y2, **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, x, y, value, size, anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, font_family=FONTS["family"],
            font_size=size, text_anchor=anchor, **attrs).text = str(value)


def panel(root, index, color, marker, rate):
    L = LAYOUT
    dx = index * L["panel_stride"]
    left, bottom = L["left"] + dx, L["bottom"]
    def x(n):
        return L["first_tick"] + dx + L["octave"] * log2(n/8)
    def y(v):
        return L["zero"] - L["px_per_unit"] * v
    prefix = "panel-" + color
    group = element(root, "g", id=prefix)
    grid = element(group, "g", id=prefix+"-grid", stroke=PALETTE["grid"],
                   stroke_width=1.73, stroke_dasharray="6.18 2.75")
    # The final gridline is clipped at the right plot boundary.
    grid_clip = element(root.find("defs"), "clipPath", id=prefix+"-grid-bounds")
    element(grid_clip, "rect", x=left, y=L["crop_top"], width=x(256)-left+.36,
            height=bottom-L["crop_top"])
    grid.set("clip-path", f"url(#{prefix}-grid-bounds)")
    for tick in X_TICKS:
        line(grid, x(tick), bottom, x(tick), L["crop_top"])
    for tick in (0, 200):
        line(grid, left, y(tick), x(256), y(tick))
    axes = element(group, "g", id=prefix+"-axes", stroke=PALETTE["ink"], stroke_width=1.72)
    line(axes, left, L["crop_top"], left, bottom+.86)
    line(axes, left, bottom, x(256)+.86, bottom)
    labels = element(group, "g", id=prefix+"-labels")
    for tick in X_TICKS:
        line(axes, x(tick), bottom, x(tick), bottom+7.45)
        label(labels, x(tick), L["tick_baseline"], tick, FONTS["tick"])
    for tick in (0, 200):
        line(axes, left-7.44, y(tick), left, y(tick))
        if index == 0:
            label(labels, left-19.2, y(tick)+8.6, tick, FONTS["tick"], "end")
    label(labels, (left+x(256))/2, L["label_baseline"], "AIE count", FONTS["label"])
    data = element(group, "g", id=prefix+"-throughput", fill=PALETTE[color],
                   clip_path="url(#crop)")
    points = [(x(n), y(n*rate)) for n in TILES]
    element(data, "polyline", points=" ".join(f"{a:.3f},{b:.3f}" for a,b in points),
            fill="none", stroke=PALETTE[color], stroke_width=4.22)
    for a,b in points:
        if marker == "circle":
            element(data, "circle", cx=a, cy=b, r=6.34)
        else:
            element(data, "rect", x=a-6.24, y=b-6.24, width=12.48, height=12.48)


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    defs = element(root, "defs")
    clip = element(defs, "clipPath", id="crop")
    element(clip, "rect", x=LAYOUT["crop_left"], y=LAYOUT["crop_top"], width=w, height=h)
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    title = element(root, "g", id="cropped-y-label", clip_path="url(#crop)")
    label(title, 0, 0, "Giga elems", 28, transform="translate(23 101) rotate(-90)")
    for i, series in enumerate(SERIES):
        panel(root, i, *series)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
