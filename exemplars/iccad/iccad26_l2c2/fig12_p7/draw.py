"""Generate the editable vector artwork for L²C² Figure 12."""
from math import log2
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#dadada",
    "split": "#3a73b8", "ring": "#e67e12", "ratio": "#b0000f",
}
FONTS = {"family": "DejaVu Sans", "tick": 19.5, "axis": 24.15,
         "vertical": 22.08, "ratio": 21.8, "legend": 19.7}
LAYOUT = {
    "width": 970, "height": 416, "frame": (62.67, 22.77, 946.81, 338.06),
    "grid_x": dict(zip((16, 64, 256, 1024, 4096, 16384, 65536, 131072),
                       (102.625, 226.676, 349.971, 474.062, 597.912, 721.971, 845.38, 906.938))),
    "first_x": 102.55, "octave": 61.88, "y_ticks": (77.91, 177.75, 277.42),
    "legend_x": 770.75, "legend_y": (280.55, 309.95),
    "stroke": 5.5, "radius": 6, "dash": "20.4 8.74",
}
# Ordinates are measured on the published log-latency axis (no numeric labels).
# N, tick label, Split-Comm y, Ring y, ratio caption
SAMPLES = [
    (16, "16", 324.2, 297.9, "1.83x"), (64, "64", 312.2, 250.55, "4.18x"),
    (256, "256", 299.55, 225.75, "5.49x"), (1024, "1k", 269.45, 217.1, "3.35x"),
    (4096, "4k", 221.8, 200.7, "1.61x"), (16384, "16k", 165, 161, "1.09x"),
    (65536, "64k", 74, 74, "1.00x"), (131072, "128k", 37.2, 37.2, "1.00x"),
]
SERIES = [("split", "Split-Comm", 2), ("ring", "Ring", 3)]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, color, width):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                stroke=PALETTE[color], stroke_width=width)


def label(parent, x, y, value, role, anchor="start", color="ink", **extra):
    node(parent, "text", x=x, y=y, font_family=FONTS["family"], font_size=FONTS[role],
         font_weight="normal" if role == "legend" else "bold", text_anchor=anchor,
         fill=PALETTE[color], **extra).text = value


def x_position(n):
    return LAYOUT["first_x"] + LAYOUT["octave"] * log2(n / SAMPLES[0][0])


def axes(parent):
    left, top, right, bottom = LAYOUT["frame"]
    grid = group(parent, "grid")
    ticks = group(parent, "ticks")
    for n, name, *_ in SAMPLES:
        x = x_position(n)
        grid_x = LAYOUT["grid_x"].get(n, x)
        line(grid, grid_x, top, grid_x, bottom, "grid", .48)
        line(ticks, x, bottom, x, bottom + 8.3, "ink", 2.65)
        label(ticks, x, 364.25, name, "tick", "middle")
    for y in LAYOUT["y_ticks"]:
        line(grid, left, y, right, y, "grid", .48)
        line(ticks, left - 7.5, y, left, y, "ink", 2.65)
    # Minor log ticks at 2 through 9 within each decade.
    for decade in (1, 10, 100, 1000, 10000, 100000):
        for digit in range(1, 10):
            x = x_position(decade * digit)
            if left < x < right:
                line(ticks, x, bottom, x, bottom + 3.3, "ink", .85)
    g = group(parent, "axes")
    node(g, "rect", x=left, y=top, width=right-left, height=bottom-top,
         fill="none", stroke=PALETTE["ink"], stroke_width=3.49)
    label(g, (left+right)/2, 391.3, "Input seq-len", "axis", "middle")
    label(g, 0, 0, "Mem Access Latency (log)", "vertical", "middle",
          transform="translate(37.95 181.2) rotate(-90)")


def plot_series(parent, key, index):
    g = group(parent, key)
    points = [(x_position(s[0]), s[index]) for s in SAMPLES]
    # The line and marker layers have a subpixel registration offset in print.
    line_offset = -0.45 if key == "split" else -0.35
    node(g, "polyline", points=" ".join(f"{x:.3f},{y+line_offset:.3f}" for x, y in points),
         fill="none", stroke=PALETTE[key], stroke_width=LAYOUT["stroke"],
         stroke_dasharray=LAYOUT["dash"], stroke_linejoin="round")
    for x, y in points:
        node(g, "circle", cx=x, cy=y, r=LAYOUT["radius"], fill=PALETTE[key])


def annotations(parent):
    g = group(parent, "latency-ratios")
    for n, _, lower, upper, ratio in SAMPLES:
        x = x_position(n)
        item = group(g, f"ratio-{n}")
        # Arrows stop just inside the rims of the two markers.
        for tip, sign in ((min(upper+4.9, (upper+lower)/2+1.6), 1),
                          (max(lower-4.9, (upper+lower)/2-1.6), -1)):
            node(item, "path", d=f"M {x-2.2} {tip+sign*5.45} L {x} {tip} l 2.2 {sign*5.45}",
                 fill="none", stroke=PALETTE["ratio"], stroke_width=2.7,
                 stroke_linejoin="round", stroke_linecap="round")
        line(item, x, upper+4.9, x, lower-4.9, "ratio", 2.7)
        before = n >= 65536
        label(item, x + (-10 if before else 6.85), (upper+lower)/2 + 5.65,
              ratio, "ratio", "end" if before else "start", "ratio")


def legend(parent):
    g = group(parent, "legend")
    x = LAYOUT["legend_x"]
    for (key, name, _), y in zip(SERIES, LAYOUT["legend_y"]):
        line(g, x-27.5, y, x+22, y, key, LAYOUT["stroke"])
        node(g, "circle", cx=x, cy=y, r=9.4, fill=PALETTE[key])
        label(g, x+43.25, y+6.75, name, "legend")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    node(svg, "title").text = "Memory access saving of Split-Comm"
    node(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    # Match the soft antialiasing of the published figure at its native size.
    soft = node(node(svg, "defs"), "filter", id="print-softening",
                color_interpolation_filters="sRGB")
    node(soft, "feGaussianBlur", stdDeviation=".40")
    chart = group(svg, "memory-access-latency")
    chart.set("filter", "url(#print-softening)")
    axes(chart)
    for key, _, index in SERIES:
        plot_series(chart, key, index)
    annotations(chart)
    legend(chart)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
