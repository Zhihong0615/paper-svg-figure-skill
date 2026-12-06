"""Draw the Figure 7 throughput comparison using editable SVG geometry."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#d7d7d7",
    "legend_edge": "#d5d6d5", "cache4": "#059669", "cache8": "#2563eb",
    "cache16": "#7c3aed", "bitmap8": "#ef4444", "rate400": "#2e7d32",
    "rate1200": "#1e88e5", "rate1600": "#e74c3c",
}
FONTS = {"family": "Nimbus Roman", "tick": 32.7, "title": 40.1, "legend": 30.0, "rate": 30.0}
LAYOUT = {
    "width": 864, "height": 499, "left": 149.25, "right": 841.7,
    "top": 21.55, "bottom": 393.65, "y_max": 2800,
    "legend": (164.15, 36.55, 420.8, 178.6), "legend_pitch": 42.45,
}
MTU = ("128B", "256B", "512B", "1KiB", "2KiB", "4KiB")
# Approximate throughput in Gbps, reconstructed from the plotted marker positions.
SERIES = (
    ("cache4", "COMET Cache - 4 paths", "diamond", (85.3, 170.7, 341.3, 682.7, 1365.3, 2730.7)),
    ("cache8", "COMET Cache - 8 paths", "circle", (51.2, 102.4, 204.8, 409.6, 819.2, 1638.4)),
    ("cache16", "COMET Cache - 16 paths", "square", (36.6, 73.1, 146.3, 292.6, 585.1, 1170.3)),
    ("bitmap8", "COMET Bitmap - 8 paths", "cross", (10.2, 20.5, 41.0, 81.9, 163.8, 327.7)),
)
RATES = ((400, "400 Gbps", "rate400", -16.4), (1200, "1.2 Tbps", "rate1200", 37.8),
         (1600, "1.6 Tbps", "rate1600", 35.2))


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def line(parent, x1, y1, x2, y2, **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, x, y, value, style, anchor="middle", **attrs):
    node(parent, "text", x=x, y=y, font_size=FONTS[style], text_anchor=anchor, **attrs).text = value


def points(coords):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in coords)


def marker(parent, shape, x, y, color):
    size = 9.95
    if shape == "circle":
        node(parent, "circle", cx=x, cy=y, r=size, fill=color)
    elif shape == "square":
        node(parent, "rect", x=x-size, y=y-size, width=2*size, height=2*size, fill=color)
    else:
        if shape == "diamond":
            d = size * 2**0.5
            vertices = [(0,-d),(d,0),(0,d),(-d,0)]
        else:
            a, b = 10.6, 5.3
            vertices = [(-a,-b),(-b,-a),(0,-b),(b,-a),(a,-b),(b,0),
                        (a,b),(b,a),(0,b),(-b,a),(-a,b),(-b,0)]
        node(parent, "polygon", points=points((x+u, y+v) for u,v in vertices), fill=color)


def draw():
    l, r, t, b = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["family"]})
    node(svg, "title").text = "Throughput scalability by MTU size"
    node(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    frame = dict(x=l, y=t, width=r-l, height=b-t)
    node(node(node(svg, "defs"), "clipPath", id="plot-clip"), "rect", **frame)
    xs = [l+(r-l)*(i+.25)/(len(MTU)-.5) for i in range(len(MTU))]

    def y_at(rate):
        return b-rate*(b-t)/LAYOUT["y_max"]

    grid = group(svg, "grid", stroke=PALETTE["grid"], stroke_width=2.1, stroke_dasharray="2.12 3.18")
    for x in xs:
        line(grid, x, b, x, t)
    for rate in (1000, 2000):
        line(grid, l, y_at(rate), r, y_at(rate))

    plot = group(svg, "measurements", clip_path="url(#plot-clip)")
    for key, _, shape, values in SERIES:
        series = group(plot, key)
        color = PALETTE[key]
        coords = list(zip(xs, map(y_at, values)))
        node(series, "polyline", points=points(coords), fill="none", stroke=color,
             stroke_width=6.36, stroke_linejoin="round")
        for x, y in coords:
            marker(series, shape, x, y, color)

    refs = group(svg, "reference-rates")
    for rate, caption, key, offset in RATES:
        y = y_at(rate)
        width = 5.3 if rate == 1600 else 6.36
        dash = "18.55 7.95" if rate == 1600 else "23.19 9.94"
        line(refs, l, y, r, y, stroke=PALETTE[key], stroke_width=width, stroke_dasharray=dash)
        label(refs, r-13.5, y+offset, caption, "rate", "end", fill=PALETTE[key], font_weight="bold")

    axes = group(svg, "axes")
    node(axes, "rect", **frame, fill="none", stroke=PALETTE["ink"], stroke_width=2.12)
    for x, caption in zip(xs, MTU):
        line(axes, x, b, x, b+9, stroke=PALETTE["ink"], stroke_width=2.12)
        label(axes, x+.25, b+40.35, caption, "tick")
    for rate in (0, 1000, 2000):
        y = y_at(rate)
        line(axes, l-9, y, l, y, stroke=PALETTE["ink"], stroke_width=2.12)
        label(axes, l-17.55, y+11.1, str(rate), "tick", "end")
    label(axes, (l+r)/2, 478.0, "MTU Size", "title")
    label(axes, 0, 0, "Throughput (Gbps)", "title", transform=f"translate(48.1 {207.5}) rotate(-90)")

    legend = group(svg, "legend")
    x, y, width, height = LAYOUT["legend"]
    node(legend, "rect", x=x, y=y, width=width, height=height, rx=5.3,
         fill=PALETTE["paper"], fill_opacity=.8, stroke=PALETTE["legend_edge"], stroke_width=2.12)
    for i, (key, caption, shape, _) in enumerate(SERIES):
        cy = y+22.55+i*LAYOUT["legend_pitch"]
        line(legend, x+9, cy, x+75.2, cy, stroke=PALETTE[key], stroke_width=6.36)
        marker(legend, shape, x+42.1, cy, PALETTE[key])
        label(legend, x+96.55, cy+10.9, caption, "legend", "start")

    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
