"""Generate the editable cache-hit-rate comparison, using only the standard library."""
from math import ceil, floor
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#dddddd",
               RE="#ebde9c", UP="#97d897", IP="#e07b7b", BAT="#76b6c4")
FONTS = dict(family="Liberation Sans", title=35.75, legend=32.05, axis=32.05, tick=28.5)
LAYOUT = dict(width=1907, height=447, left=102.25, top=110.85, bottom=357.4,
              panel_width=569.75, panel_step=606.6, first_center=76.05,
              category_step=139.23, bar_width=25.06, ymax=66,
              hatch_dx=21.405, hatch_dy=21.475)
METHODS = ("RE", "UP", "IP", "BAT")
DATASETS = ("Games", "Beauty", "Books", "Industry")
# Each row holds percentages in legend order. RE lies on the zero baseline.
MODELS = {
    "Qwen2-1.5B": [(0,50,30,56), (0,26,50,53), (0,31,44,53), (0,18,40,43)],
    "Qwen2-7B": [(0,45,30,56), (0,29,50,55), (0,32,44,52), (0,18,33,33)],
    "Llama3-1B": [(0,50,30,58), (0,29,51,54), (0,33,44,51), (0,18,38,40)],
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): f"{value:.4f}" if isinstance(value, float) else str(value)
        for key, value in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def rect(parent, x, y, w, h, **style):
    return node(parent, "rect", x=x, y=y, width=w, height=h, **style)


def line(parent, x, y, x2, y2, **style):
    return node(parent, "line", x1=x, y1=y, x2=x2, y2=y2,
                stroke=PALETTE["ink"], **style)


def label(parent, x, y, value, role, anchor="middle", **style):
    node(parent, "text", x=x, y=y, font_size=FONTS[role],
         text_anchor=anchor, **style).text = str(value)


def lattice(lo, hi, origin, step):
    for n in range(ceil((lo-origin)/step), floor((hi-origin)/step)+1):
        yield n, origin+n*step


def hatched_box(parent, defs, name, method, x, y, w, h, legend=False):
    """Clip a regular vector hatch lattice to the colored rectangle."""
    box = group(parent, name)
    if not h:
        node(box, "title").text = f"{method} 0%"
        return
    rect(box, x, y, w, h, fill=PALETTE[method])
    clip = node(defs, "clipPath", id=name+"-clip")
    rect(clip, x, y, w, h)
    hatch = node(box, "g", clip_path=f"url(#{name}-clip)", fill="none",
                 stroke=PALETTE["ink"], stroke_width=1.8)
    dx, dy = LAYOUT["hatch_dx"], LAYOUT["hatch_dy"]
    if method == "UP":
        for _, xx in lattice(x-1, x+w+1, 789.1 if legend else 168.1, dx):
            line(hatch, xx, y, xx, y+h)
        for _, yy in lattice(y-1, y+h+1, 26.9 if legend else 347.9, dy):
            line(hatch, x, yy, x+w, yy)
    elif method == "BAT":
        # Intersection of each rising diagonal with the bottom edge.
        ref_x, ref_y = (1217.1, 27.5) if legend else (215.5, 343.5)
        slope = dy/dx
        origin = ref_x-(y+h-ref_y)/slope
        for _, start in lattice(x-h/slope-2, x+w+2, origin, 2*dx):
            line(hatch, start, y+h, start+h/slope, y)
    else:
        radius = 4.15 if method == "RE" else 2.13
        origin_x = (607.15 if method == "RE" else 992.2) if legend else 189.9
        for row, yy in lattice(y-6, y+h+6, 37.65 if legend else 315.8, dy):
            for _, xx in lattice(x-6, x+w+6, origin_x+(row%2)*dx/2, dx):
                node(hatch, "circle", cx=xx, cy=yy, r=radius,
                     stroke_width=2.15 if method == "RE" else 1.75)
    rect(box, x, y, w, h, fill="none", stroke=PALETTE["ink"], stroke_width=1.8)


def panel(root, defs, index, model, rows):
    g = group(root, f"panel-{index+1}")
    left = LAYOUT["left"]+index*LAYOUT["panel_step"]
    top, bottom, width = (LAYOUT[k] for k in ("top","bottom","panel_width"))
    mid = left+width/2
    label(g, mid, 92.7, model, "title")
    scale = (bottom-top)/LAYOUT["ymax"]
    axes = group(g, f"grid-{index+1}")
    for tick in (0,20,40,60):
        yy = bottom-tick*scale
        line(axes, left-6.25, yy, left, yy, stroke_width=1.45)
        if index == 0:
            label(axes, left-12.8, yy+10.5, tick, "tick", "end")
    bw = LAYOUT["bar_width"]
    for n, (dataset, rates) in enumerate(zip(DATASETS, rows)):
        center = left+LAYOUT["first_center"]+n*LAYOUT["category_step"]
        data = group(g, f"{model}-{dataset}")
        for j, (method, rate) in enumerate(zip(METHODS, rates)):
            hatched_box(data, defs, f"{model}-{dataset}-{method}", method,
                        center+(j-2)*bw, bottom-scale*rate, bw, scale*rate)
        line(g, center, bottom, center, bottom+6.3, stroke_width=1.45)
        label(g, center, 390.05, dataset, "tick")
    guides = group(g, f"horizontal-guides-{index+1}")
    for tick in (20, 40, 60):
        yy = bottom-tick*scale
        node(guides, "line", x1=left, y1=yy, x2=left+width, y2=yy,
             stroke=PALETTE["grid"], stroke_opacity=0.77, stroke_width=1.45,
             stroke_dasharray="5.58 1.98")
    rect(g, left, top, width, bottom-top, fill="none", stroke=PALETTE["ink"], stroke_width=2.15)
    label(g, mid, 426.05, "Dataset", "axis")
    if index == 0:
        label(g, 0, 0, "Cache Hit Rate(%)", "axis", transform=f"translate(44.1 {(top+bottom)/2}) rotate(-90)")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}", attrib={"font-family":FONTS["family"]})
    node(root, "title").text = "System cache hit rate by model, dataset, and method"
    defs = node(root, "defs")
    rect(root, 0, 0, w, h, fill=PALETTE["paper"])
    legend = group(root, "legend")
    for x, method in zip((587.45,786.05,984.65,1168.85), METHODS):
        hatched_box(legend, defs, "legend-"+method, method, x, 21.15, 64.25, 22.35, True)
        label(legend, x+90.1, 43.55, method, "legend", "start")
    for i, (model, rows) in enumerate(MODELS.items()):
        panel(root, defs, i, model, rows)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
