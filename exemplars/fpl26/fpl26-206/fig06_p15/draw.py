"""Rebuild SkipOPU Figure 6 using only editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "rule": "#7f7f7f",
    "ice": "#dae8fc", "sage": "#d5e8d4", "peach": "#ffe6cc",
    "cream": "#fff2cc", "blue": "#6c8ebf", "lime": "#bdd373",
    "gold": "#f1a226", "orange": "#ff9150", "pink": "#f8cecc",
    "pink_edge": "#d8928f",
}
FONTS = {"serif": "Liberation Serif", "math": "DejaVu Serif"}
LAYOUT = {
    "canvas": (1822, 674),
    "columns": (166.9, 319.25, 471.65, 624, 776.35, 928.75),
    "rows": (199, 256, 294.35, 330.35, 368.5, 406.5, 444.6, 482.7, 520.8, 558.9),
    "lanes": (235.15, 316.05, 402.85, 486.65),
    "slot_pitch": 60.95, "burst_width": 57.15, "burst_height": 38.1,
}
# Slot index, port label, two token indices, and colors in adjacent layers
PORTS = [(0, 0, 0, 1, "ice", "blue"), (1, 1, 3, 2, "sage", "lime"),
         (2, 2, 4, 3, "peach", "gold"), (4, 31, 47, 39, "cream", "orange")]
# One row per AXI port, in increasing order from top to bottom.
SCHEDULES = [
    (1073.5, [("ice", (0, 2, 4)), ("blue", (0, 2, 4)),
              ("lime", range(5)), ("gold", range(5))]),
    (1439.2, [(color, range(5)) for color in ("blue", "lime", "gold", "pink")]),
]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def rect(g, x, y, width, height, color, **attrs):
    return node(g, "rect", x=x, y=y, width=width, height=height,
                fill=PALETTE[color], **attrs)


def line(g, x1, y1, x2, y2, width=1, **attrs):
    node(g, "line", x1=x1, y1=y1, x2=x2, y2=y2,
         stroke=PALETTE["ink"], stroke_width=width, **attrs)


def label(g, x, y, value, size, anchor="middle", **attrs):
    node(g, "text", x=x, y=y, text_anchor=anchor, font_size=size, **attrs).text = str(value)


def brace(g, x, y, bottom):
    mid = (y + bottom) / 2
    node(g, "path", d=f"M{x+9} {y} h-4 q-5 0 -5 20 V{mid-20} q0 20 -5 20 h-4 "
         f"h4 q5 0 5 20 V{bottom-20} q0 20 5 20 h4",
         fill="none", stroke=PALETTE["ink"], stroke_width=1.9)


def cache_entry(g, cx, baseline, token, later, second):
    """Compose the key, stacked token/layer indices and channel range."""
    width = 108 if later else 90
    if second:
        width += 17
    if not later and token >= 10:
        width += 9
    x = cx - width / 2 + (1 if second and later else -.6 if second else 0)
    label(g, x, baseline, "K", 26.4, "start", font_style="italic")
    label(g, x+20, baseline-10.5, token, 16.5, "start")
    label(g, x+18.8, baseline+6.1, "i", 16.5, "start", font_style="italic")
    if later:
        label(g, x+23, baseline+6.1, "+1", 17.5, "start", font_family=FONTS["math"])

    bracket = x + (47 if later else 31 if token < 10 else 40)
    pieces = [("[", 0), ("C", 5.5), (":", 29), ("2", 42), ("C", 54), ("]", 71)] if second else [
        ("[", 0), ("0", 5.5), (":", 23.5), ("C", 36.5), ("]", 54)]
    for symbol, offset in pieces:
        is_bracket = symbol in "[]"
        if is_bracket:
            edge = bracket + offset + (2.3 if symbol == "[" else 3.2)
            inward = 3.3 if symbol == "[" else -3.3
            top, bottom = baseline-18, baseline+5
            node(g, "path", d=f"M{edge+inward} {top} H{edge} V{bottom} h{inward}",
                 fill="none", stroke=PALETTE["ink"], stroke_width=1.25)
        else:
            label(g, bracket+offset, baseline+.25, symbol, 25.4 if symbol=="C" else 24,
                  "start", font_style="italic" if symbol=="C" else "normal")



def allocation(root):
    g = group(root, "allocation")
    xs, ys = LAYOUT["columns"], LAYOUT["rows"]
    label(g, 192.5, 158, "Allocation", 30.5, font_weight="bold")
    label(g, 543, 174.85, "HBM", 30.25, font_weight="bold")
    cells = group(g, "cache-allocation")
    for col, port, first, following, light, dark in PORTS:
        cx = (xs[col] + xs[col+1]) / 2
        band = group(cells, f"port-{port}")
        for start, end, color in [(1, 4, light), (6, 8, dark)]:
            rect(band, xs[col], ys[start], xs[col+1]-xs[col], ys[end]-ys[start], color)
        label(band, cx-.85, 234, f"Port #{port}", 22.8)
        for row, baseline in enumerate([283.25, 321.35, 470, 508.1]):
            later = row >= 2
            cache_entry(band, cx-1, baseline-(2 if col>=2 and not later else 0),
                        following if later else first, later, row%2)
        for y in [394.3, 546.65]:
            label(band, cx-0.6, y, "...", 22.8)
    for y in (234,282.25,320.35,394.3,432.4,546.65):
        label(g, 699.4, y, "......", 22.8)
    grid = group(g, "hbm-grid")
    for x in xs:
        line(grid, x, ys[0], x, ys[1], 1.9)
        line(grid, x, ys[1], x, ys[-1], 1.9, stroke_opacity=".5")
    for i, y in enumerate(ys):
        rule_y = y - .25 if i == 1 else y
        line(grid, xs[0]-(.95 if i==0 else .6), rule_y, xs[-1]+.6, rule_y,
             1.9, stroke_opacity=1 if i<=1 else .5)
    brace(g, 145.9, 259.9, 443)
    brace(g, 145.9, 444.8, 557.1)
    for x,y,s in [(100,340.8,"Layer i"),(99,495,"Layer"),(99,523.8,"i+1")]:
        label(g,x,y,s,22.8)
    label(g, 543, 615, "Token-wise allocation for KV cache", 26.62)
    label(g, 543, 647.3, "across multiple HBM ports", 26.62)
    label(g, 949, 634.3, "(a)", 30.5)


def scheduling(root):
    g = group(root, "scheduling")
    label(g, 1053.8, 158, "Scheduling", 30.5, font_weight="bold")
    line(g, 978.2, 187.4, 978.2, 634, 3.8, stroke_dasharray="3.8 11.45")
    line(g, 1073.3, 176, 1733.7, 176, 1.9)
    node(g,"polygon",points="1743.7,176 1725.8,167.4 1730.8,176 1725.8,184.6")
    label(g,1390.9,171.2,"Time",22.8)
    for i, baseline in enumerate((261,342.8,428.6,512.4)):
        label(g,1024.9,baseline,f"AXI.{i}",22.8)
    for case, (start, lanes) in enumerate(SCHEDULES,1):
        schedule = group(g, f"schedule-{case}")
        for i, (color, slots) in enumerate(lanes):
            lane = group(schedule, f"case-{case}-axi-{i}")
            for s in slots:
                rect(lane, start+s*LAYOUT["slot_pitch"], LAYOUT["lanes"][i],
                     LAYOUT["burst_width"], LAYOUT["burst_height"], color,
                     stroke=PALETTE["pink_edge" if color=="pink" else "ink"],
                     stroke_opacity=1 if color=="pink" else .50, stroke_width=1.9)
    note = group(g,"contention-annotation")
    for x in (1130.6,1195.35):
        line(note,x,195.25,x,291,1.9,stroke_dasharray="5.7 5.7")
    line(note,1136,202.45,1189,202.45,1.8)
    node(note,"polygon",points="1130,202.45 1140.7,197.1 1137.5,202.45 1140.7,207.8")
    node(note,"polygon",points="1194.5,202.45 1183.5,197.1 1186.8,202.45 1183.5,207.8")
    label(note,1257.4,200,"bandwidth loss",15.25)
    label(note,1257.4,228.7,"due to contention",15.25)
    node(g,"polygon",points="1385.8,367.5 1393.3,367.5 1393.3,346.6 1431.6,378 1393.3,409.4 1393.3,388.5 1385.8,388.5")
    for x, upper, lower in [(1211.5,"(i) channel interference on","AXI.0 and AXI.1"),
                            (1586.5,"(ii) No channel interference","on AXI ports")]:
        label(g,x,576.9,upper,26.62)
        label(g,x,609.3,lower,26.62)
    label(g,1712.6,634.3,"(b)",30.5)


def main():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}", attrib={"font-family":FONTS["serif"]})
    rect(root,0,0,w,h,"paper")
    head = group(root,"page-header")
    label(head,18.5,46,"SkipOPU",36.5,"start")
    label(head,1803.6,46,"15",34.8,"end")
    allocation(root)
    scheduling(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
