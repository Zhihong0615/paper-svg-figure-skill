"""Render NELSSA Figure 3 as an editable, qualitative crossover diagram."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", frame="#323232", gpu="#8a0000",
               pnm="#989998", sample="#7f807f", guide="#696969",
               left="#316469", right="#e78331")
FONTS = {"sans": "Liberation Sans", "legend": 27.63, "axis": 30.02, "end": 34.75}
LAYOUT = {"canvas": (1006, 402), "plot": (67.4, 148.35, 799.65, 184.8),
          "legend": (185.8, 21.9, 575.65, 81), "arrow": (82, 852.5, 333.1)}
# Cubic coefficients give screen y as a function of normalized sequence length.
# Each row contains device count, trend, crossover center, and label baseline.
SERIES = [
    (2, (262.68, -29.50, -52.87, -23.31), (394.3, 240.2), 163),
    (4, (278.39, -20.55, -35.13, -27.67), (325.4, 267), 200),
    (8, (296.38, -18.64, -21.42, -31.30), (265.5, 289.9), 228),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def box(parent, bounds, **style):
    x, y, w, h = bounds
    return element(parent, "rect", x=x, y=y, width=w, height=h, **style)


def line(parent, x1, y1, x2, y2, color, width, **style):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=PALETTE[color], stroke_width=width, **style)


def label(parent, x, y, value, size, **style):
    element(parent, "text", x=x, y=y, font_size=size, **style).text = value


def triangle(parent, base, y, direction, size):
    tip = base + direction * size
    element(parent, "polygon", points=f"{base},{y-size/2} {tip},{y} {base},{y+size/2}",
            fill=PALETTE["left" if direction < 0 else "right"])


def legend(svg):
    g = group(svg, "legend")
    box(g, LAYOUT["legend"], fill="none", stroke=PALETTE["frame"], stroke_width=2.05)
    line(g, 194, 40.2, 249.3, 40.2, "gpu", 4.7, stroke_dasharray="17 7.4")
    line(g, 498.2, 40.2, 558.3, 40.2, "sample", 4.7)
    for x, name, base, direction in [(260.55, "GPU", 232.05, -1), (567.05, "PNM", 517.8, 1)]:
        label(g, x, 50, name + " Attention", FONTS["legend"])
        label(g, x+.1, 89, "Faster on " + name, FONTS["legend"])
        triangle(g, base, 79.25, direction, 23.8)


def curves(svg):
    x, y, w, h = LAYOUT["plot"]
    clip = element(element(svg, "defs"), "clipPath", id="plot-clip")
    box(clip, (x, y, w, h))
    plot = group(svg, "latency-curves", clip_path="url(#plot-clip)")
    for n, (a, b, c, d), (cx, cy), _ in SERIES:
        line(plot, cx, 150.2, cx, y+h, "guide", 3.3, stroke_dasharray="12 5.1")
        # Convert the normalized cubic polynomial to a single cubic Bézier.
        path = f"M {x},{a} C {x+w/3},{a+b/3} {x+2*w/3},{a+2*b/3+c/3} {x+w},{a+b+c+d}"
        element(plot, "path", id=f"pnm-{n}", d=path, fill="none",
                stroke=PALETTE["pnm"], stroke_width=4.7)
    line(plot, 157.2, 332.96, 640, 142.66, "gpu", 4.7, stroke_dasharray="17.2 7.3")
    for n, _, (cx, cy), baseline in SERIES:
        g = group(svg, f"threshold-{n}")
        element(g, "circle", cx=cx, cy=cy, r=12.8)
        for direction in (-1, 1):
            triangle(g, cx+5.4*direction, 127.55, direction, 21.3)
        label(g, 883.5, baseline+.1, "n", 26.83, font_style="italic")
        label(g, 897.75, baseline+4.5, "PNM", 18.04, font_style="italic")
        label(g, 945.7, baseline+1, "=", 29.8)
        label(g, 971, baseline, str(n), 26.5)


def axes(svg):
    g = group(svg, "axes")
    box(g, LAYOUT["plot"], fill="none", stroke=PALETTE["ink"], stroke_width=2.42)
    left, right, y = LAYOUT["arrow"]
    line(g, left, y, right, y, "ink", 4.7)
    for tip, offset in [(left, 16.3), (right, -16.3)]:
        element(g, "path", d=f"M {tip+offset},{y-8.2} L {tip},{y} {tip+offset},{y+8.2}",
                fill="none", stroke=PALETTE["ink"], stroke_width=4.7,
                stroke_linejoin="round", stroke_linecap="round")
    label(g, 287.7, 375.1, "Sequence Length (Tokens)", FONTS["axis"])
    label(g, 0, 0, "Decode Latency", FONTS["axis"], transform="translate(42.1 349.15) rotate(-90)")
    label(g, 67.1, 373, "Short", FONTS["end"], font_weight="bold")
    label(g, 782.1, 372.1, "Long", 34.89, font_weight="bold")


def main():
    width, height = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                     height=str(height), viewBox=f"0 0 {width} {height}",
                     attrib={"font-family": FONTS["sans"]})
    box(svg, (0, 0, width, height), fill=PALETTE["paper"])
    legend(svg)
    curves(svg)
    axes(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
