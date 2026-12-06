"""Regenerate Figure 6 as editable SVG using the Python standard library."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000", "inactive": "#B3B3B3"}
FONTS = {"caption": "Liberation Sans", "register": "DejaVu Serif"}
LAYOUT = {
    "canvas": (1013, 897), "lanes": 8, "cell": 47.42, "stroke": 2.37,
    "direct_x": 66.44, "staged_x": 611.76, "panel_step": 426.8,
    "direct_y": (68.22, 246.08), "staged_y": (70.6, 165.44, 260.28, 355.12),
    "label_x": (29.5, 574.8), "label_baseline": 99.96,
    "text_size": 28.45, "label_size": 23.1,
}
SHIFT_STEPS = (4, 2, 1)
CAPTIONS = (
    "a) All connection paths",
    "b) Highlighted paths the first element could take during a shift",
)


def element(parent, tag, **attrs):
    attributes = {k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
                  for k, v in attrs.items()}
    return ET.SubElement(parent, tag, attributes)


def label(group, x, baseline, value, register=False):
    element(group, "text", x=x, y=baseline, text_anchor="middle",
            font_family=FONTS["register" if register else "caption"],
            font_size=LAYOUT["label_size" if register else "text_size"],
            font_weight="bold" if register else "normal").text = value


def register(group, name, x, y):
    row = element(group, "g", id=group.get("id") + "-" + name)
    cell, count = LAYOUT["cell"], LAYOUT["lanes"]
    borders = element(row, "g", fill="none", stroke=PALETTE["ink"],
                      stroke_width=LAYOUT["stroke"])
    for lane in range(count):
        element(borders, "rect", x=x + lane*cell, y=y, width=cell, height=cell)


def arrow(group, start, end, highlight, color):
    """A constant-size triangular tip and a shaft ending at its base."""
    x, y = start
    tx, ty = end
    length = hypot(tx-x, ty-y)
    ux, uy = (tx-x)/length, (ty-y)/length
    depth, half, width = (20.8, 6.95, 3.56) if highlight else (16.88, 5.62, 2.37)
    # The original triangular caps protrude slightly beyond the shaft endpoint.
    tx, ty = tx + ux*width/2, ty + uy*width/2
    bx, by = tx-depth*ux, ty-depth*uy
    element(group, "line", x1=x, y1=y, x2=bx+ux, y2=by+uy,
            stroke=color, stroke_width=width)
    points = [(tx, ty), (bx-half*uy, by+half*ux), (bx+half*uy, by-half*ux)]
    element(group, "polygon", points=" ".join(f"{a:.3f},{b:.3f}" for a,b in points),
            fill=color)


def network(root, staged, highlight):
    kind = "staged" if staged else "direct"
    panel = element(root, "g", id=f"{kind}-{'highlight' if highlight else 'all'}")
    x, cell, n = LAYOUT[kind+"_x"], LAYOUT["cell"], LAYOUT["lanes"]
    offset = LAYOUT["panel_step"] if highlight else 0
    levels = [y+offset for y in LAYOUT[kind+"_y"]]
    names = ["A", *(f"T{i}" for i in range(len(levels)-2)), "B"]
    for name, y in zip(names, levels):
        register(panel, name, x, y)
        label(panel, LAYOUT["label_x"][int(staged)],
              LAYOUT["label_baseline"]+y-levels[0]+offset, name, True)
    reachable = {0}
    for stage, (source, dest) in enumerate(zip(levels, levels[1:])):
        paths = element(panel, "g", id=f"{panel.get('id')}-connections-{stage}")
        shifts = (0, SHIFT_STEPS[stage]) if staged else range(n)
        links = [(i, (i+s)%n) for i in range(n) for s in shifts]
        for active in ([False, True] if highlight else [False]):
            color = PALETTE["inactive" if highlight and not active else "ink"]
            layer = element(paths, "g", id=paths.get("id")+("-selected" if active else "-base"))
            for i, j in links:
                if highlight and (i in reachable) != active:
                    continue
                dx = -1.18 if active else 0
                arrow(layer, (x+(i+.5)*cell+dx, source+cell+dx),
                      (x+(j+.5)*cell+dx, dest+dx), active, color)
        reachable = {j for i,j in links if i in reachable}


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    titles = element(root, "g", id="titles")
    label(titles, 254.9, 40.85, "Fully Connected")
    label(titles, 800.25, 40.85, "Multistage Shift")
    captions = element(root, "g", id="captions")
    for highlight in (False, True):
        for staged in (False, True):
            network(root, staged, highlight)
        label(captions, 504.1, (444.0, 870.8)[highlight], CAPTIONS[highlight])
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
