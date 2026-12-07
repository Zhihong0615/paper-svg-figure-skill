"""Draw the two utilization panels of AttenIO Figure 12 using native SVG."""
from pathlib import Path
from math import floor
import xml.etree.ElementTree as ET

PALETTE = {"ink": "#000000", "paper": "#FFFFFF", "grid": "#D9D9D9",
           "hatch_edge": "#EDEDED"}
FONTS = {"family": "Liberation Sans", "weight": "700", "label": 20.6, "panel": 26.0}
LAYOUT = {"width": 1040, "height": 313, "outline": 1.85, "key": 10.3,
          "grid_weight": 1.45}
METHODS = ("FLAT", "Standard", "FlashAttention-2", "AttenIO")
DIMENSIONS = (64, 128)
# Percentages quoted in the text are retained. Other values follow bar heights.
PANELS = {
    "pe": dict(tag="(a)", tag_x=19.5, title="PE Utilization", title_pos=(43, 147.6),
               span=(110.7, 626.8), base=258.5, unit=2.19, grid_y=(258.5,192.85,127.15,61.5), ticks=(0, 30, 60, 90),
               tick_x=92.9, tick_labels=(264.4, 199.4, 134.4, 68.4), centers=(239.7, 497.8), width=36.8,
               pitch=46.8, series=METHODS, values=((11, 36.8, 51.4, 82.1),
               (11, 50.1, 66.8, 90.3)), legend_x=(103, 194.1, 321.8, 522.5),
               legend_y=47, legend_baseline=54.1, label_y=290, multiline=False,
               hatch_origin=(0, 0)),
    "exp": dict(tag="(b)", tag_x=621.3, title="EXP Unit Utilization",
                title_pos=(646, 143.85), span=(713, 1019.8), base=237.85, unit=8.917, grid_y=(237.85,192.85,148.74,103.73,59.59),
                ticks=(0, 5, 10, 15, 20), tick_x=695.15, tick_labels=(244.4, 199.4, 155.4, 110.4, 66.4),
                centers=(789.8, 943.4), width=34.1, pitch=43.8, series=METHODS[2:],
                values=((6, 19.9), (4.1, 11.2)), legend_x=(678.3, 900.8),
                legend_y=44.2, legend_baseline=51.2, label_y=269, multiline=True,
                hatch_origin=(-4, 1)),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def label(parent, x, y, value, anchor="start", size=None, **attrs):
    node = element(parent, "text", x=x, y=y, text_anchor=anchor,
                   font_size=size or FONTS["label"], **attrs)
    node.text = str(value)


def rect(parent, x, y, width, height, **style):
    return element(parent, "rect", x=x, y=y, width=width, height=height, **style)


def patterns(defs):
    for name, panel in PANELS.items():
        period = 15
        hatch = element(defs, "pattern", id=f"{name}-hatch", patternUnits="userSpaceOnUse",
                        width=period, height=period, x=panel["hatch_origin"][0],
                        y=panel["hatch_origin"][1])
        rect(hatch, 0, 0, period, period, fill=PALETTE["paper"])
        # The source uses an eight-step diagonal printer's hatch.
        step = period / 8
        for offset in (-period, 0, period, 2*period):
            start = 9 + offset
            left = [(floor(start-i*step+.5), round(y*step+.2))
                    for i in range(8) for y in (i, i+1)]
            right = [(floor(start+(3-i)*step+.5), round(y*step+.2))
                     for i in reversed(range(8)) for y in (i+1, i)]
            points = " ".join(f"{u},{v}" for u,v in left+right)
            element(hatch, "polygon", points=points, stroke=PALETTE["hatch_edge"],
                    stroke_width=1.8, stroke_linejoin="round")
            element(hatch, "polygon", points=points,
                    stroke=PALETTE["paper"], stroke_width=.65, stroke_opacity=.24)
    dots = element(defs, "pattern", id="dots", patternUnits="userSpaceOnUse",
                   width=15, height=15)
    rect(dots, 0, 0, 15, 15, fill=PALETTE["paper"])
    for row in range(4):
        for col in range(-1, 2):
            x = 3.2 + 7.5*col + 3.75*(row % 2)
            rect(dots, round(x), round(1.7+3.75*row), 2, 2, fill=PALETTE["ink"])



def swatch(parent, name, method, x, y, w, h):
    fills = dict(zip(METHODS, ("url(#dots)", PALETTE["paper"],
                                f"url(#{name}-hatch)", PALETTE["ink"])))
    rect(parent, x, y, w, h, fill=fills[method], stroke=PALETTE["ink"],
         stroke_width=LAYOUT["outline"], stroke_linejoin="round")


def rule(parent, panel, y):
    left, right = panel["span"]
    element(parent, "line", x1=left, x2=right, y1=y, y2=y,
            stroke=PALETTE["grid"], stroke_width=LAYOUT["grid_weight"])


def draw_panel(root, name, p):
    container = group(root, f"panel-{name}")
    label(container, p["tag_x"], 40.05, p["tag"], size=FONTS["panel"])
    grid = group(container, f"{name}-grid-and-ticks")
    for tick, y, baseline in zip(p["ticks"], p["grid_y"], p["tick_labels"]):
        if tick:
            rule(grid, p, y)
        tx, ty = p["tick_x"], baseline-.4
        label(grid, 0, 0, f"{tick}%", "end",
              transform=f"translate({tx} {ty}) scale(.989 1.035)")
    x, y = p["title_pos"]
    label(container, x, y, p["title"], "middle", transform=f"rotate(-90 {x} {y})")
    clip_id = f"{name}-plot-clip"
    clip = element(container, "clipPath", id=clip_id)
    rect(clip, p["span"][0], 0, p["span"][1]-p["span"][0], p["base"]-.72)
    for center, dim, values in zip(p["centers"], DIMENSIONS, p["values"]):
        bars = group(container, f"{name}-head-{dim}")
        columns = group(bars, f"{name}-columns-{dim}", clip_path=f"url(#{clip_id})")
        for i, (method, value) in enumerate(zip(p["series"], values)):
            x = center + (i-(len(values)-1)/2)*p["pitch"] - p["width"]/2
            height = p["unit"] * value
            swatch(columns, name, method, x, p["base"]-height+.1, p["width"], height+2)
        lines = ["Head", f"dimension {dim}"] if p["multiline"] else [f"Head dimension {dim}"]
        for i, line in enumerate(lines):
            label(bars, center, p["label_y"]+23*i, line, "middle")
    # Baseline is drawn across the feet of the columns.
    rule(container, p, p["base"])
    key = group(container, f"{name}-legend")
    for x, method in zip(p["legend_x"], p["series"]):
        side = LAYOUT["key"]
        swatch(key, name, method, x, p["legend_y"]-side/2, side, side)
        label(key, x+15.0, p["legend_baseline"], method)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "PE and EXP unit utilization by head dimension"
    patterns(element(root, "defs"))
    rect(root, 0, 0, w, h, fill=PALETTE["paper"])
    figure = group(root, "utilization", font_family=FONTS["family"],
                   font_weight=FONTS["weight"], fill=PALETTE["ink"])
    for name, panel in PANELS.items():
        draw_panel(figure, name, panel)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
