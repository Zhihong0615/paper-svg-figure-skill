"""Generate the editable VGG11 latency/sparsity figure using only the stdlib."""
from dataclasses import dataclass
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(background="#FFFFFF", ink="#000000", grid="#B0B0B0",
               tconv="#548ED4", econv="#F79546", sparsity="#111111")
FONTS = dict(family="DejaVu Sans", regular=23.4775, exponent=16.435,
             emphasis_stroke=0.75)
LAYOUT = dict(width=1085, height=458, left=87.435, right=998.995, top=21.21,
              baseline=402.572, first_layer=161.329, spacing=95.4713,
              bar_width=32.4603, pixels_per_mcycle=330.779,
              pixels_per_percent=6.45133)


@dataclass(frozen=True)
class Layer:
    label: str
    tconv: int  # cycles
    econv: int
    sparsity: float  # percent
    note_dx: float  # offsets from the TConv bar's top center
    note_dy: float


LAYERS = [
    Layer("Conv 0", 52864, 26598, 54.114, -13.84, -8.31),
    Layer("Conv 1", 256512, 89992, 34.329, -4.45, -5.18),
    Layer("Conv 2", 212992, 51680, 19.714, -2.88, -6.75),
    Layer("Conv 3", 419584, 79704, 15.202, -6.01, -6.75),
    Layer("Conv 4", 674304, 61840, 23.590, -6.01, -6.75),
    Layer("Conv 5", 854016, 51600, 9.842, -7.58, -6.75),
    Layer("Conv 6", 638976, 24560, 18.738, -7.58, -8.31),
    Layer("Conv 7", 233472, 8048, 6.140, -7.58, -6.75),
    Layer("Avg.", 417840, 49253, 22.709, -54.53, -6.75),
]


def element(parent, tag, **attrs):
    def format_value(value):
        return f"{value:.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return ET.SubElement(parent, tag, {k.replace("_", "-"): format_value(v)
                                      for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def line(parent, x1, y1, x2, y2, width=1.252, color="ink", **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=PALETTE[color], stroke_width=width, **attrs)


def rect(parent, x, y, width, height, color, border=0.939):
    element(parent, "rect", x=x, y=y, width=width, height=height,
            fill=PALETTE[color], stroke=PALETTE["ink"], stroke_width=border)


def label(parent, x, y, content, emph=False, vertical=False, **attrs):
    if emph:
        attrs.update(stroke=PALETTE["ink"], stroke_width=FONTS["emphasis_stroke"],
                     stroke_linejoin="round")
    if vertical:
        attrs["transform"] = f"rotate(-90 {x} {y})"
    element(parent, "text", x=x, y=y, **attrs).text = content


def axes(root):
    p = LAYOUT
    left, right, base = p["left"], p["right"], p["baseline"]
    g = group(root, "axes-and-grid")
    for i in range(6):
        y = base - i * 0.2 * p["pixels_per_mcycle"]
        if i:
            line(g, left, y, right, y, .939, "grid", stroke_dasharray="3.475 1.503",
                 opacity=.62)
        line(g, left-5.48, y, left, y)
        label(g, 46.74 if i in (1, 4) else 45.175, y+11.36, f"{i/5:.1f}")
        ry = base - i * 10 * p["pixels_per_percent"]
        line(g, right, ry, right+5.48, ry)
        label(g, right+10.96, ry+11.50, str(i*10))
    for x in (left, right):
        line(g, x, p["top"]-.6, x, base, 1.55)
    line(g, left, base, right, base, 1.55)
    label(g, 39.36, 289.90, "Latency (Cycles)", True, True)
    label(g, 1058.77, 269.44, "Sparsity (%)", True, True)
    label(g, 26.39, 47.22, "×")
    label(g, 42.13, 47.71, "10")
    label(g, 72.18, 38.40, "6", font_size=FONTS["exponent"])


def arrow(parent, x, y, dx, dy):
    """Bend right of the chord; stop a small clearance above the second bar."""
    cx, cy = dx/2 + .35*dy, dy/2 - .35*dx
    tx, ty = dx-cx, dy-cy
    length = hypot(tx, ty)
    ux, uy = tx/length, ty/length
    ex = x + dx - 2.1*ux
    ey = y + dy - 2.1*uy
    tx, ty = ex-(x+cx), ey-(y+cy)
    length = hypot(tx, ty)
    ux, uy = tx/length, ty/length
    path = (f"M{x:.3f},{y:.3f} Q{x+cx:.3f},{y+cy:.3f} {ex:.3f},{ey:.3f} "
            f"m{-7.52*ux+3.76*uy:.3f},{-7.52*uy-3.76*ux:.3f} L{ex:.3f},{ey:.3f} "
            f"l{-7.52*ux-3.76*uy:.3f},{-7.52*uy+3.76*ux:.3f}")
    element(parent, "path", d=path, fill="none", stroke=PALETTE["ink"],
            stroke_width=1.878, stroke_linecap="round", stroke_linejoin="round")


def series(root):
    bars = group(root, "latency-bars")
    notes = group(root, "latency-reductions")
    ticks = group(root, "layer-labels")
    trend = group(root, "input-sparsity", fill=PALETTE["sparsity"])
    points = []
    p = LAYOUT
    w, base = p["bar_width"], p["baseline"]
    for i, layer in enumerate(LAYERS):
        x = p["first_layer"] + i*p["spacing"]
        heights = [v*p["pixels_per_mcycle"]/1e6 for v in (layer.tconv, layer.econv)]
        pair = group(bars, f"latency-{i}")
        for bx, h, color in zip((x-w, x), heights, ("tconv", "econv")):
            rect(pair, bx, base-h, w, h, color)
        bx, by = x-w/2, base-heights[0]
        arrow(notes, bx, by, w, heights[0]-heights[1])
        change = 100*(layer.econv/layer.tconv - 1)
        label(notes, bx+layer.note_dx, by+layer.note_dy, f"{change:.0f}%", True)
        line(ticks, x, base, x, base+5.48)
        offset = -25.04 if layer.label == "Avg." else -40.61
        label(ticks, x+offset+(1.56 if layer.label=="Conv 5" else 0),
              base+29.60, layer.label, True)
        points.append((x, base-layer.sparsity*p["pixels_per_percent"]))
    element(trend, "polyline", points=" ".join(f"{x:.3f},{y:.3f}" for x,y in points),
            fill="none", stroke=PALETTE["sparsity"], stroke_width=3.13)
    for x,y in points:
        element(trend, "circle", cx=x, cy=y, r=5.478)


def legend(root):
    g = group(root, "legend")
    for x, tx, key, name in [(507.09,551.85,"tconv","TConv"),
                             (659.875,703.07,"econv","EConv")]:
        rect(g, x, 31.365, 37.564, 25.142, key, 1.30)
        label(g, tx, 51.58, name, True)
    line(g, 804.83, 43.77, 842.40, 43.77, 3.13, "sparsity", stroke_linecap="square")
    element(g, "circle", cx=823.62, cy=43.77, r=5.478, fill=PALETTE["sparsity"])
    label(g, 851.16, 51.58, "Sparsity (%)", True)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "VGG11 layer-wise latency and input sparsity on CIFAR-10"
    element(root, "rect", width=w, height=h, fill=PALETTE["background"])
    chart = group(root, "vgg11-chart", font_family=FONTS["family"],
                  font_size=FONTS["regular"], fill=PALETTE["ink"])
    axes(chart)
    series(chart)
    legend(chart)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
