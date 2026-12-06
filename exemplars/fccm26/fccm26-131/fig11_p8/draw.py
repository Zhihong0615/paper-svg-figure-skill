"""Rebuild Figure 11 as editable SVG using only the Python standard library."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", gpu="#0B3041", ours="#91D050",
               grid="#D9D9D9", accent="#E97131")
# Font family, pixel size and horizontal scale for each text style.
FONTS = {
    "tick": ("Liberation Sans", 21.13, .94),
    "category": ("Lato", 20.22, 1.04),
    "label": ("Lato", 21.98, 1.0),
    "legend": ("DejaVu Sans", 22.47, .90),
    "model": ("Lato", 21.62, 1.10),
    "xlabel": ("Lato", 20.77, 1.13),
    "callout": ("Liberation Sans", 21.13, 1.03),
}
LAYOUT = dict(width=1049, height=678, outline=2.96, bar_width=18, legend_height=26.40)
CATEGORIES = ("96", "112", "160", "224", "256", "Average")
MODELS = ("ViM-t", "ViM-s")


@dataclass(frozen=True)
class Panel:
    name: str
    frame: tuple  # left, top, right, baseline
    legend: tuple  # left, top, right, first and second swatch centers
    divider: float
    maximum: int
    tick_step: int
    ylabel: str
    ylabel_center: tuple
    model_baseline: float
    category_baseline: float
    xlabel_position: tuple
    title_centers: tuple
    gains: tuple  # height estimates from the source figure; averages from its caption text
    grid_centers: tuple  # bottom-to-top gridline centers
    averages: tuple


PANELS = (
    Panel("throughput", (122.68, 62.47, 1024.87, 270.22), (121.26, 21.9, 1025.87, 361.75, 741.12),
          580.42, 10, 2, "Throughput", (36, 160.4), 94.0, 299.0, (578.2, 324.0), (356.8, 810.8),
          (9.245, 7.647, 4.143, 2.166, 1.601, 4.96, 4.00, 3.32, 1.72, .92, .72, 2.14), (228.81, 187.35, 145.32, 103.74), ("4.96x", "2.14x")),
    Panel("efficiency", (129.06, 393.8, 1026.38, 601.98), (130.52, 353.25, 1027.38, 368.35, 745.1),
          582.37, 120, 30, "Energy Efficiency", (39, 497.8), 426.8, 631.55, (584.3, 654.4), (356.8, 810.8),
          (113.5, 91.3, 48.74, 26.15, 19.96, 59.8, 47.86, 40.52, 21.4, 11.5, 9.2, 26.1), (550, 497.67, 445.86), ("59.8x", "26.1x")),
)


def element(parent, tag, **attrs):
    values = {k.replace("_", "-"): (f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v))
              for k, v in attrs.items()}
    return ET.SubElement(parent, tag, values)


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, w, h, color="none", outline=True):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE.get(color, color),
                   stroke=PALETTE["ink"] if outline else "none", stroke_width=LAYOUT["outline"],
                   stroke_linejoin="round")


def line(parent, x, y, x2, y2, color, weight, **attrs):
    element(parent, "line", x1=x, y1=y, x2=x2, y2=y2, stroke=PALETTE[color], stroke_width=weight, **attrs)


def label(parent, x, y, value, role="tick", anchor="middle", **attrs):
    family, size, sx = FONTS[role]
    node = element(parent, "text", x=0, y=0, font_family=family, font_size=size,
                   transform=f"translate({x:.3f} {y:.3f}) scale({sx} 1)", text_anchor=anchor, **attrs)
    node.text = str(value)


def legend(parent, p):
    g = group(parent, p.name + "-legend")
    left, top, right, gpu, ours = p.legend
    h = LAYOUT["legend_height"]
    rect(g, left, top, right-left, h)
    for x, color, name in [(gpu, "gpu", "GPU (Quant)"), (ours, "ours", "Ours")]:
        rect(g, x-6.7, top+h/2-6.7, 13.4, 13.4, color)
        label(g, x+12.6, top+20.7, name, "legend", "start")


def callout(parent, x, y, base_y, value):
    color = "accent"
    line(parent, x-11, y, x+11, y, color, 2.1)
    tip = base_y
    line(parent, x, y, x, tip-11, color, 2.1)
    element(parent, "polygon", points=f"{x-6.8},{tip-13} {x+6.8},{tip-13} {x},{tip}", fill=PALETTE[color])
    label(parent, x, y-8, value, "callout", font_weight="bold", fill=PALETTE[color])


def panel(svg, p):
    layer = group(svg, p.name)
    legend(layer, p)
    l, t, r, b = p.frame
    scale = (b-t)/p.maximum
    grid = group(layer, p.name+"-grid")
    for tick in range(0, p.maximum+1, p.tick_step):
        y = b-tick*scale
        if 0 < tick < p.maximum:
            grid_y = p.grid_centers[tick//p.tick_step-1]
            line(grid, l+.25, grid_y, r, grid_y, "grid", 2.24, stroke_dasharray="2.24 2.24")
        label(grid, l-20.9, y+5.65, tick, anchor="end")
    count = len(CATEGORIES)
    pitch = (r-l)/len(p.gains)
    w = LAYOUT["bar_width"]
    annotations = []
    for j, name in enumerate(MODELS):
        model = group(layer, p.name+"-"+name.lower())
        label(model, p.title_centers[j], p.model_baseline, name, "model", font_style="italic")
        for i, category in enumerate(CATEGORIES):
            k = j*count+i
            x = l+pitch*(k+.5)
            y = b-p.gains[k]*scale
            bars = group(model, f"{p.name}-{name.lower()}-{category.lower()}")
            rect(bars, x-w, b-scale, w, scale, "gpu")
            rect(bars, x, y, w, b-y, "ours")
            label(bars, x, p.category_baseline, category, "category" if category=="Average" else "tick")
            if category == "Average":
                annotations.append((x-w/2, y, min(b-scale+2, b-4), p.averages[j]))
    rect(layer, l, t, r-l, b-t)
    line(layer, p.divider, t, p.divider, b, "ink", 2.15, stroke_dasharray="6.7 2.35")
    marks = group(layer, p.name+"-callouts")
    for args in annotations:
        callout(marks, *args)
    x, y = p.ylabel_center
    axes = group(layer, p.name+"-axis-titles")
    rotated = element(axes, "g", transform=f"translate({x} {y}) rotate(-90)", font_weight="bold")
    label(rotated, 0, 0, "Normalized", "label")
    label(rotated, 0, 23, p.ylabel, "label")
    label(axes, *p.xlabel_position, "Image Resolution", "xlabel", font_style="italic")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", dict(xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                                 viewBox=f"0 0 {w} {h}", **{"font-family": "Lato"}))
    rect(svg, 0, 0, w, h, "paper", False)
    for p in PANELS:
        panel(svg, p)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
