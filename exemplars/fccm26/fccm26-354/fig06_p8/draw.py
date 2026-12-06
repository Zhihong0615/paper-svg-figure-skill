"""Generate an editable vector version of FCCM 2026 Figure 6 (stdlib only)."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import radians, sin

PALETTE = dict(manual="#1f77b4", amd="#ff7e0e", bb="#2c9f2c", bbcg="#d52728",
               sa_milp="#9367bc", lsmo="#8b554a", milp="#e277c2", ink="#000000",
               paper="#ffffff", grid="#b0b0b0", legend="#fefefe", border="#d5d5d5")
FONTS = dict(family="DejaVu Sans", legend=22.8, tick=22.8, category=19.49,
             value=19.95, title=22.8)
LAYOUT = dict(width=1831, height=437, left=129.3, right=1809.42, top=70.45,
              bottom=314.06, ymax=125, first=294.30, pitch=225.02, bar=25.31,
              angle=55, label_y=340.4, line_height=21.65)
# Order in the legend also determines the order within each cluster.
SERIES = [
    ("manual", "Manual Placement", 213.4), ("amd", "AMD Placer", 531.7),
    ("bb", "SA + BB", 769.9), ("bbcg", "SA + BBCG", 973.7),
    ("sa_milp", "SA + MILP", 1210.5), ("lsmo", "LSMO", 1435.8),
    ("milp", "MILP", 1609.2)]
# Category lines, population and displayed percentages in series order.
CATEGORIES = [
    (("Small Pipeline", "Synthetic"), 56, [100,61,98,98,80,98,100]),
    (("Large Pipeline", "Synthetic"), 50, [100,30,88,98,62,92,66]),
    (("Small Feedback Loop", "Synthetic"), 40, [100,88,98,100,93,100,93]),
    (("Large Feedback Loop", "Synthetic"), 42, [100,71,100,100,88,98,71]),
    (("Small", "Real World Application"), 7, [100,100,100,100,86,100,100]),
    (("Large", "Real World Application"), 7, [100,57,100,100,57,86,14]),
    (("Total",), 202, [100,62,96,99,79,97,81])]


def node(parent, tag, **attrs):
    attrs = {k.replace("_", "-"): (f"{v:.4f}" if isinstance(v, float) else str(v))
             for k, v in attrs.items()}
    return ET.SubElement(parent, tag, attrs)


def group(parent, name):
    return node(parent, "g", id=name)


def rect(parent, x, y, w, h, color, **attrs):
    return node(parent, "rect", x=x, y=y, width=w, height=h, fill=color, **attrs)


def label(parent, x, y, content, style, anchor="middle", **attrs):
    node(parent, "text", x=x, y=y, text_anchor=anchor, font_size=FONTS[style],
         **attrs).text = str(content)


def line(parent, x1, y1, x2, y2, **attrs):
    node(parent, "line", x1=x1, x2=x2, y1=y1, y2=y2, **attrs)


def yscale(value):
    return LAYOUT["bottom"] - value * (LAYOUT["bottom"] - LAYOUT["top"]) / LAYOUT["ymax"]


def draw_categories(svg):
    clusters = group(svg, "benchmark-categories")
    d = LAYOUT
    for i, (names, count, values) in enumerate(CATEGORIES):
        g = group(clusters, f"category-{i+1}")
        center = d["first"] + i*d["pitch"]
        for j, ((key, _, _), value) in enumerate(zip(SERIES, values)):
            gbar = group(g, f"category-{i+1}-{key}")
            x = center + (j-(len(SERIES)-1)/2)*d["bar"]
            y = yscale(value)
            rect(gbar, x-d["bar"]/2, y, d["bar"], d["bottom"]-y, PALETTE[key])
            # Center each rotated numeral block over its own bar.
            angle = radians(d["angle"])
            half_width = len(str(value))*FONTS["value"]*.636/2
            tx = x + 6.1*sin(angle)
            ty = y - 6.7 - half_width*sin(angle)
            label(gbar, 0, 0, value, "value",
                  transform=f"translate({tx:.3f} {ty:.3f}) rotate(-{d['angle']})")
        line(g, center, d["bottom"], center, d["bottom"]+5.9, stroke=PALETTE["ink"], stroke_width=1.15)
        for row, s in enumerate((*names, f"(N={count})")):
            label(g, center, d["label_y"]+row*d["line_height"], s, "category")


def draw_axes(svg):
    g = group(svg, "axes-and-grid")
    d = LAYOUT
    for value in range(0, d["ymax"]+1, 25):
        y = yscale(value)
        line(g, d["left"]-5.7, y, d["left"], y, stroke=PALETTE["ink"], stroke_width=1.15)
        label(g, 118.1, y+8.5, value, "tick", "end")
        if 0 < value < d["ymax"]:
            line(g, d["left"], y, d["right"], y, stroke=PALETTE["grid"],
                 stroke_width=1.3, stroke_dasharray="4.55 2.31", opacity=.65)
    rect(g, d["left"], d["top"], d["right"]-d["left"], d["bottom"]-d["top"],
         "none", stroke=PALETTE["ink"], stroke_width=1.3)
    center = (d["right"]+d["left"])/2
    label(g, center, 411.6, "Benchmark Categories", "title", font_weight="bold")
    for baseline, center_y, s in [(38, 196.2, "Successfully Solved"),
                                  (63.3, 191.9, "Benchmarks (%)")]:
        label(g, 0, 0, s, "title", font_weight="bold",
              transform=f"translate({baseline} {center_y}) rotate(-90)")


def draw_legend(svg):
    g = group(svg, "legend")
    rect(g, 204.4, 21, 1530, 39.9, PALETTE["legend"], rx=4.4,
         stroke=PALETTE["border"], stroke_width=1.65)
    for key, name, x in SERIES:
        rect(g, x, 31.45, 45.55, 15.7, PALETTE[key])
        label(g, x+63.55, 47.2, name, "legend", "start")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg", "width":str(w),
                     "height":str(h), "viewBox":f"0 0 {w} {h}", "font-family":FONTS["family"]})
    node(svg, "title").text = "Success rate of placement algorithms by benchmark category"
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    draw_categories(svg)
    draw_axes(svg)
    draw_legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
