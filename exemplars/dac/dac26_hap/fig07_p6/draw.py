"""Rebuild HAP Figure 7. All measurements use the original 996 × 322 canvas."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "naive": "#d2d3d2",
    "overall": "#b0c4de", "match": "#eee8aa", "grid": "#afb0af",
    "rate_on_white": "#ffa190", "rate_on_blue": "#df8983",
}
FONTS = {"family": "DejaVu Sans", "legend": 19.2, "title": 19.9, "tick": 15.2}
LAYOUT = {
    "width": 996, "height": 322, "left": 85.95, "right": 911.97,
    "top": 72.42, "bottom": 255.12, "first_bar": 139.9,
    "bar_step": 39.34, "bar_width": 32.85, "group_step": 200,
    "legend_x": 163.1, "legend_step": 169.7, "group_baseline": 300,
    "rate_100_y": 73.1, "rate_20_y": 239.63,
}
# Read from bar tops and marker centers. Percentages are digitized estimates.
# R, overall utilization, matched-case utilization, matching rate
SERIES = [
    (2, [72.6, 76.1, 77.7, 78.1], [100, 90.8, 86.5, 83.4], [16.4, 54.4, 75.6, 87.1]),
    (4, [78.1, 84.4, 85.7, 86.0], [100, 93.4, 90.8, 88.9], [31.7, 75.65, 88.34, 93.70]),
    (8, [84.0, 89.9, 91.0, 91.2], [100, 96.1, 94.7, 93.6], [51.3, 85.52, 92.68, 95.73]),
    (16, [89.8, 93.1, 93.4, 93.6], [100, 97.7, 96.7, 95.9], [67.42, 89.88, 93.89, 96.32]),
]
NAIVE = 66.7
WS_MAX = (1, 2, 3, 4)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(g, x, y, w, h, color):
    return element(g, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[color])


def line(g, x, y, xx, yy, color="ink", width=1.22):
    return element(g, "line", x1=x, y1=y, x2=xx, y2=yy, stroke=PALETTE[color], stroke_width=width)


def label(g, x, y, value, size="tick", anchor="middle", rotation=None):
    t = element(g, "text", x=x, y=y, text_anchor=anchor, font_size=FONTS[size])
    if rotation:
        t.set("transform", f"rotate({rotation} {x} {y})")
    t.text = str(value)


def util_y(percent):
    return LAYOUT["bottom"] - (percent - 50) / 50 * (LAYOUT["bottom"] - LAYOUT["top"])


def rate_y(percent):
    return LAYOUT["rate_100_y"] + (100 - percent) / 80 * (LAYOUT["rate_20_y"] - LAYOUT["rate_100_y"])


def rate_curve(parent, points):
    # Reconstruct the translucent coral ink from its samples on white and blue.
    blue = bytes.fromhex(PALETTE["overall"][1:])
    blended = bytes.fromhex(PALETTE["rate_on_blue"][1:])
    alpha = 1 - (255 - blended[0]) / (255 - blue[0])
    white_sample = bytes.fromhex(PALETTE["rate_on_white"][1:])
    rgb = tuple(round((c - 255 * (1 - alpha)) / alpha) for c in white_sample)
    coral = "#%02x%02x%02x" % rgb
    element(parent, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
            stroke=coral, stroke_opacity=alpha, stroke_width=2, fill="none")
    for x, y in points:
        element(parent, "polygon", points=f"{x},{y-5.4} {x+5.4},{y+5.4} {x-5.4},{y+5.4}",
                fill=coral, fill_opacity=alpha)


def legend(svg):
    g = group(svg, "legend")
    for i, (key, title) in enumerate(zip(("naive", "overall", "match", "rate"),
                                         ("Naive", "Overall", "Match", "Match Rate"))):
        x = LAYOUT["legend_x"] + i * LAYOUT["legend_step"]
        if key == "rate":
            line(g, x, 28, x + 40, 28, "rate_on_white", 2)
            rate_curve(g, [(x + 20, 28)])
        else:
            rect(g, x, 21.25, 38.2, 13.55, key)
        label(g, x + 53.95, 35, title, "legend", "start")
        label(g, x + 19.5, 61, WS_MAX[i], "legend")
        label(g, x + 53.95, 62.8, f"ws_max={WS_MAX[i]}", "legend", "start")


def draw():
    d = LAYOUT
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(d["width"]),
                     height=str(d["height"]), viewBox=f'0 0 {d["width"]} {d["height"]}',
                     attrib={"font-family": FONTS["family"]})
    rect(svg, 0, 0, d["width"], d["height"], "paper")
    legend(svg)
    bars = group(svg, "utilization-bars")
    grid = group(svg, "match-rate-grid")
    curves = group(svg, "match-rate-curves")
    axes = group(svg, "axes")
    for i, (r, overall, matched, rates) in enumerate(SERIES):
        bar_group = group(bars, f"bars-r-{r}")
        first = d["first_bar"] + i * d["group_step"]
        points = []
        for j, (o, m, rate) in enumerate(zip(overall, matched, rates)):
            x = first + j * d["bar_step"]
            for key, low, high in (("naive", 50, NAIVE), ("overall", NAIVE, o), ("match", o, m)):
                rect(bar_group, x - d["bar_width"]/2, util_y(high), d["bar_width"],
                     util_y(low) - util_y(high), key)
            points.append((x, rate_y(rate)))
            line(axes, x, d["bottom"], x, 260.75)
            label(axes, x, 277.9, WS_MAX[j])
        rate_curve(group(curves, f"curve-r-{r}"), points)
        mid = (points[0][0] + points[-1][0]) / 2
        line(axes, mid, d["bottom"], mid, 260.75)
        label(axes, mid, d["group_baseline"], f"R = {r}", "title")
        if i < len(SERIES) - 1:
            boundary = mid + d["group_step"]/2
            line(axes, boundary, d["bottom"], boundary, 301.2, width=2.3)
    for val in range(20, 101, 20):
        y = rate_y(val)
        line(grid, d["left"], y, d["right"], y, "grid")
        line(axes, d["right"], y, d["right"]+5.7, y)
        label(axes, d["right"]+10.6, y+5.8, val, anchor="start")
    for val in range(50, 101, 10):
        y = util_y(val)
        line(axes, d["left"]-5.7, y, d["left"], y)
        label(axes, d["left"]-10.7, y+5.65, val, anchor="end")
    element(axes, "rect", x=d["left"], y=d["top"], width=d["right"]-d["left"],
            height=d["bottom"]-d["top"], fill="none", stroke=PALETTE["ink"], stroke_width=1.68)
    for x, title in ((36.1, "PE Utilization (%)"), (973.1, "Match Rate (%)")):
        label(axes, x, (d["bottom"]+d["top"])/2, title, "title", rotation=-90)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
