"""Generate the editable grouped accuracy chart for ViM-Q, Figure 8."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"ViM-t": "#A4B6CC", "ViM-s": "#4D9EA7", "ViM-b": "#3E5E7E",
           "ink": "#000000", "paper": "#FFFFFF", "grid": "#BFBFBF"}
# (Linux font family, em size in pixels, horizontal scale)
FONTS = {
    "legend": ("Lato", 22.5, .995),
    "metric": ("Inter", 21, .95),
    "block": ("DejaVu Sans", 21.25, .775),
    "weight": ("Liberation Sans", 22, .98),
    "tick": ("Lato", 17, 1.01),
    "value": ("DejaVu Sans", 13.25, .945),
}
LAYOUT = {"width": 994, "height": 628, "left": 80.03, "right": 972.4,
          "legend_frame": (78.9, 21.9, 892.5, 24.75), "outline": 2.15,
          "cluster_offsets": (.24, .40, .10, .08, .19, .31, -.03, .05, .21),
          "bar_fraction": 0.2, "bar_stroke": 1.75}
MODELS = ("ViM-t", "ViM-s", "ViM-b")
BLOCKS = (16, 32, 64)
WEIGHTS = (3, 4, 5)
# Rows follow block size, then weight precision. Strings preserve reported precision.
PANELS = [
    dict(id="top-1", title="Top-1 Accuracy (%)", top=82.97, bottom=291.03,
         low=50, high=90, title_y=72, header_y=110, weight_y=323, data=[
             ("67.3","78.0","81.3"), ("74.4","80.0","81.7"), ("75.3","80.1","81.7"),
             ("62.9","77.2","81.2"), ("74.2","79.9","81.7"), ("75.3","80.1","81.7"),
             ("54.9","75.8","80.8"), ("73.6","79.7","81.6"), ("75.1","80.1","81.8")]),
    dict(id="top-5", title="Top-5 Accuracy (%)", top=360.91, bottom=575.77,
         low=70, high=100, title_y=349, header_y=386, weight_y=607, data=[
             ("88.0","94.0","95.5"), ("92.2","94.8","95.6"), ("92.58","94.94","95.66"),
             ("84.93","93.58","95.38"), ("92.00","94.80","95.62"), ("92.56","94.89","95.68"),
             ("79.21","92.77","95.21"), ("91.69","94.71","95.61"), ("92.54","94.81","95.70")])
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {key.replace("_", "-"): (
        f"{value:.4f}" if isinstance(value, float) else str(value))
        for key, value in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, x, y, w, h, color, stroke=0):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=color,
                   stroke=PALETTE["ink"] if stroke else "none", stroke_width=stroke)


def label(parent, x, y, content, role, anchor="middle", **attrs):
    family, size, scale = FONTS[role]
    transform = attrs.pop("transform", "")
    element(parent, "text", x=0, y=0, font_size=size,
            font_family=family, text_anchor=anchor,
            transform=f"{transform} translate({x:.3f} {y:.3f}) scale({scale} 1)",
            **attrs).text = content


def line(parent, x1, y1, x2, y2, color, width, dashes):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
            stroke=color, stroke_width=width, stroke_dasharray=dashes)


def legend(root):
    g = group(root, "legend")
    box(g, *LAYOUT["legend_frame"], "none", LAYOUT["outline"])
    for x, model in zip((246.3, 488.6, 732.3), MODELS):
        entry = group(g, f"legend-{model}")
        box(entry, x, 30.1, 13.4, 13.3, PALETTE[model], 1.75)
        label(entry, x+18.7, 44, model, "legend", "start")


def panel(root, p):
    g = group(root, p["id"])
    left, right = LAYOUT["left"], LAYOUT["right"]
    top, bottom = p["top"], p["bottom"]
    span = right-left
    step = span/(len(BLOCKS)*len(WEIGHTS))
    bw = step*LAYOUT["bar_fraction"]

    def ordinate(value):
        return bottom-(value-p["low"])*(bottom-top)/(p["high"]-p["low"])

    label(g, (left+right)/2+1.8, p["title_y"], p["title"], "metric",
          font_style="italic", font_weight="bold")
    axes = group(g, p["id"]+"-axes")
    for tick in range(p["low"], p["high"]+1, 10):
        y = ordinate(tick)
        label(axes, left-17.5, y+5.1, f"{tick}%", "tick", "end")
        if p["low"] < tick < p["high"]:
            line(axes, left, y, right, y, PALETTE["grid"], 1.75, "1.75 1.75")

    for b, block in enumerate(BLOCKS):
        block_g = group(g, f'{p["id"]}-B{block}')
        start = left + b*len(WEIGHTS)*step
        if b:
            line(block_g, start, top, start, bottom, PALETTE["ink"], 1.75, "5.25 1.75")
        label(block_g, start+len(WEIGHTS)*step/2+(3.9-b*1.15), p["header_y"],
              f"B = {block}", "block", font_weight="bold")
        for w, bits in enumerate(WEIGHTS):
            cluster = group(block_g, f'{p["id"]}-B{block}-W{bits}')
            index = b*len(WEIGHTS)+w
            offsets = LAYOUT["cluster_offsets"]
            offset = offsets[index] if len(offsets) == len(p["data"]) else 0
            center = start+(w+0.5)*step+offset
            label(cluster, center, p["weight_y"], f"W={bits}", "weight")
            for m, (model, value) in enumerate(zip(MODELS, p["data"][index])):
                x = center+(m-(len(MODELS)-1)/2)*bw
                y = ordinate(float(value))
                bar = group(cluster, f'{cluster.get("id")}-{model}')
                box(bar, x-bw/2, y, bw, bottom-y, PALETTE[model], LAYOUT["bar_stroke"])
                outside = bottom-y < len(value+"%")*FONTS["value"][1]*.56+12
                end = y-6 if outside else bottom-10
                label(bar, 0, 0, value+"%", "value", "end",
                      transform=f"translate({x-4.8:.3f} {end:.3f}) rotate(90)",
                      fill=PALETTE["ink" if outside else "paper"])
    box(g, left, top, span, bottom-top, "none", LAYOUT["outline"])


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    root.set("stroke-linejoin", "round")
    element(root, "title").text = "ViM accuracy across weight bit-width and quantization block size"
    box(root, 0, 0, w, h, PALETTE["paper"])
    legend(root)
    for p in PANELS:
        panel(root, p)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
