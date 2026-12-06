"""Recreate AIE4ML Figure 4 and its surrounding precision notes as editable SVG."""
from math import log2
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#b0b0b0",
               series="#1f77b4", limit="#ff0000")
FONTS = dict(serif="Nimbus Roman", sans="DejaVu Sans", math="DejaVu Math TeX Gyre")
LAYOUT = dict(width=1081, height=564, left=112.43, stride=326.869,
              panel_width=293.30, top=290.227, bottom=457.66, inset=13.33,
              zero_y=450.05, pixels_per_top=1.01612, tick_size=21.554,
              label_size=28.02, note_size=33.209)
COUNTS = (8, 16, 32, 64, 128, 256, 296)
# Absolute throughput digitized from the vector plot, in TOPs.
SERIES = (
    ("i8×i8", (3.036, 8.095, 16.191, 32.381, 64.763, 129.526, 149.796)),
    ("i16×i8", (2.264, 4.528, 9.055, 18.111, 36.222, 72.443, 83.751)),
    ("i16×i16", (0.878, 1.756, 3.511, 7.022, 14.045, 28.089, 32.483)),
)
TILINGS = ((165.38, "i8", "i8", (4, 8, 8)), (421.85, "i16", "i8", (4, 4, 8)),
           (694.92, "i16", "i16", (4, 4, 4)))


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })


def group(parent, name):
    return add(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, width, color="ink", **attrs):
    return add(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
               stroke=PALETTE[color], stroke_width=width, **attrs)


def label(parent, x, y, value, size, face="sans", anchor="start", **attrs):
    add(parent, "text", x=x, y=y, font_family=FONTS[face], font_size=size,
        text_anchor=anchor, **attrs).text = str(value)


def precision_notes(root):
    notes = group(root, "precision-notes")
    line(notes, 33.62, 34.60, 1046.49, 34.60, 3.48)
    size = LAYOUT["note_size"]
    for idx, (acc, output, symbol) in enumerate(((32, 8, "*"), (64, 16, "†"))):
        y = 73.95 + idx * 37.06
        label(notes, 33.62 + idx, y - 11.72, symbol, 24.907, "serif")
        words = f"Uses {acc}-bit accumulator, 32-bit bias and stores outputs in {output}-bit."
        starts = (54.90, 130.97, 222.68, 404.79, 495.51, 560.88,
                  621.08, 709.18, 818.85, 856.43)
        for word, x in zip(words.split(), starts):
            label(notes, x + idx * 1.846, y, word, size, "serif")
    row = group(notes, "tilings")
    y = 148.02
    label(row, 42.15, y, "Tilings:", size, "serif")
    for x, lhs, rhs, dims in TILINGS:
        cross = x + (25.83 if lhs == "i8" else 42.44)
        rhs_x = cross + 27.43
        bracket = rhs_x + (46.69 if rhs == "i8" else 63.30)
        label(row, x, y, lhs, size, "serif")
        for direction in (-1, 1):
            line(row, cross + 13.71 - 8.05, y - 8.3 - direction * 8.05,
                 cross + 13.71 + 8.05, y - 8.3 + direction * 8.05, 1.48)
        label(row, rhs_x, y, rhs + ":", size, "serif")
        for pos, sign in ((bracket + 7, 1), (bracket + 104.98, -1)):
            add(row, "polyline", points=f"{pos+3*sign},{y-24} {pos-2.8*sign},{y-8.4} {pos+3*sign},{y+7.6}",
                fill="none", stroke=PALETTE["ink"], stroke_width=1.45)
        for idx, val in enumerate(dims):
            start = bracket + 14.47 + idx * 33.31
            label(row, start, y, val, size, "serif")
            if idx < 2:
                label(row, start + 18.0, y, ",", size, "serif")


def panel(root, idx, title, values):
    p = group(root, f"panel-{title.replace('×', '-')}")
    left = LAYOUT["left"] + idx * LAYOUT["stride"]
    width = LAYOUT["panel_width"]
    right = left + width
    mid = left + width / 2
    top, bottom = LAYOUT["top"], LAYOUT["bottom"]

    def count_x(count):
        fraction = log2(count / COUNTS[0]) / log2(COUNTS[-1] / COUNTS[0])
        return left + LAYOUT["inset"] + fraction * (width - 2 * LAYOUT["inset"])

    def throughput_y(tops):
        return LAYOUT["zero_y"] - LAYOUT["pixels_per_top"] * tops

    grid = group(p, f"grid-{idx}")
    ticks = group(p, f"ticks-{idx}")
    tick_size = LAYOUT["tick_size"]
    for count in COUNTS[:-1]:
        x = count_x(count)
        line(grid, x, bottom, x, top, 1.078, "grid", stroke_dasharray="3.9875 1.7243")
        line(ticks, x, bottom, x, bottom + 7.54, 1.724)
        label(ticks, x, 489.12, count, tick_size, anchor="middle")
    for value in (50, 100, 150):
        y = throughput_y(value)
        line(grid, left, y, right, y, 1.078, "grid", stroke_dasharray="3.9875 1.7243")
        line(ticks, left - 7.54, y, left, y, 1.724)
        if idx == 0:
            label(ticks, left - 15.08, y + 8.18, value, tick_size, anchor="end")
    data = group(p, f"throughput-{idx}")
    points = [(count_x(n), throughput_y(v)) for n, v in zip(COUNTS, values)]
    add(data, "polyline", points=" ".join(f"{x:.4f},{y:.4f}" for x, y in points),
        stroke=PALETTE["series"], stroke_width=2.155, fill="none")
    for x, y in points:
        add(data, "circle", cx=x, cy=y, r=7.545, fill=PALETTE["series"])
    x, y = points[-1]
    line(data, x, throughput_y(0), x, y, 2.155, "limit", stroke_dasharray="7.975 3.449")
    add(p, "rect", x=left, y=top, width=width, height=bottom-top,
        fill="none", stroke=PALETTE["ink"], stroke_width=1.82)
    for y, txt in ((277.29, title), (542.90, "AIE count")):
        label(p, mid, y, txt, LAYOUT["label_size"], anchor="middle")
    if idx == 0:
        label(p, 0, 0, "Throughput (TOPs)", LAYOUT["label_size"],
              transform="translate(41.77 505.81) rotate(-90)")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    add(root, "title").text = "Linear-layer throughput across AIE tiles"
    add(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    precision_notes(root)
    for idx, (title, values) in enumerate(SERIES):
        panel(root, idx, title, values)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
