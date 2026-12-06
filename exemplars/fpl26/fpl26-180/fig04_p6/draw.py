"""Draw the four-lane permutation unit and its stride-four access example."""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", outline="#042433",
               control="#D1D1D1", spatial="#990000", temporal="#FFCC01")
FONTS = dict(label="DejaVu Sans", display="Inter", header="Lato", coefficient="Nimbus Roman", panel="Liberation Sans")
LAYOUT = {
    "size": (1082, 431), "frame": (22.33, 21.65, 1037.39, 386.57),
    "divider": 745.58,
    "controllers": [(53.8, 32.5, "Routing Table", 155.3),
                    (281.9, 31.4, "AGU", 383.6),
                    (511.0, 32.5, "Routing Table", 614.5)],
    "stages": [(46.5, 262.5, "spatial", "Spatial Permute", 151.5, 366),
               (277.7, 488.8, "temporal", "Temporal Permute", 381.5, 366),
               (504.0, 720.05, "spatial", "Spatial Permute", 614.5, 368.3)],
    "switch_banks": [(63.53, 185.81, 109.84), (522.86, 645.19, 111.10)],
    "buffer_tops": [109.84, 174.5, 239.16, 304.72],
    "cell_x": [770.75, 837.4, 903.85, 970.54],
    "cell_y": [67.22, 133.18, 200.09, 266.09],
    "indices": [(0,7,10,13), (1,4,11,14), (2,5,8,15), (3,6,9,12)],
}
P = PALETTE


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def rect(g, x, y, w, h, r=0, stroke="none", fill="none", sw=2.1, **attrs):
    return node(g, "rect", x=x, y=y, width=w, height=h, rx=r, fill=fill,
                stroke=stroke, stroke_width=sw, **attrs)


def line(g, x1, y1, x2, y2, color=P["ink"], width=2.1, **attrs):
    return node(g, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                stroke=color, stroke_width=width, **attrs)


def label(g, value, x, y, size=20, scale=1, color=P["ink"], family="label", weight=700):
    t = node(g, "text", transform=f"translate({x} {y}) scale({scale} 1)",
             text_anchor="middle", font_family=FONTS[family], font_size=size,
             font_weight=weight, fill=color)
    t.text = value
    return t


def arrow(g, x1, y1, x2, y2, color=P["ink"]):
    angle = math.degrees(math.atan2(y2-y1, x2-x1))
    length = math.hypot(x2-x1, y2-y1)
    shaft = node(g, "g", transform=f"translate({x1} {y1}) rotate({angle})")
    line(shaft, 0, 0, length-7, 0, color)
    node(shaft, "path", d=f"M {length} 0 l -8.5 -4.5 v 9 Z", fill=color)


def control_arrow(g, x, top, tip):
    shoulder = tip-6
    node(g, "path", d=f"M{x-3} {top} h6 V{shoulder} h3 l-6 6 -6 -6 h3 Z",
         stroke=P["outline"], stroke_width=2.1, fill=P["control"])


def dashed_group(g, x, y, w, h, r, color, **attrs):
    # Clockwise traversal from the left tangent fixes the phase on all four sides.
    arc = f"a{r} {r} 0 0 1 "
    path = (f"M{x} {y+r} {arc}{r} {-r} h{w-2*r} {arc}{r} {r} "
            f"v{h-2*r} {arc}{-r} {r} h{2*r-w} {arc}{-r} {-r} Z")
    node(g, "path", d=path, fill="none", stroke=color, stroke_width=3.15,
         stroke_dasharray="25.3 9.48", **attrs)


def butterfly(g, index, left, right, top):
    bank = group(g, f"butterfly-{index}")
    levels = [top+18.42, top+82.3, top+148.65, top+212.5]
    for stage, x in enumerate((left, right)):
        for pair in range(2):
            switch = group(bank, f"bank-{index}-stage-{stage}-switch-{pair}")
            rect(switch, x, top+130.24*pair, 61.16, 101.5, 6, P["outline"])
            ports = levels[2*pair:2*pair+2]
            for y in ports:
                line(switch, x, y, x+61.16, y, stroke_dasharray="2.1 2.11")
            for start, end in [(x, x+61.16), (x+61.16, x)]:
                depth = 63.4 if pair and start > end else 61.3
                line(switch, start, ports[0], end, ports[0]+depth, stroke_dasharray="2.1 2.11")
    for source, dest in enumerate((0, 2, 1, 3)):
        arrow(bank, left+61.16, levels[source], right, levels[dest])
    return levels


def hardware(svg):
    g = group(svg, "permutation-unit")
    for i, (x, y, title, cx) in enumerate(LAYOUT["controllers"]):
        ctl = group(g, f"controller-{i}")
        control_arrow(ctl, cx, y+40.9, 100.8)
        rect(ctl, x, y, 202.85, 41.96, 7, P["outline"], P["control"])
        if title == "AGU":
            label(ctl, title, x+100.8, y+28.65, 20.35, 1.033, family="display")
        else:
            label(ctl, title, x+100.95, y+28.4, 20.35, 1.10, family="header")
    for i, (x, end, color, title, cx, baseline) in enumerate(LAYOUT["stages"]):
        stage = group(g, f"permutation-region-{i}")
        dashed_group(stage, x, 100.69, end-x, 276.81, 18, P[color])
        label(stage, title, cx, baseline, 19.85, 1.059 if color=="temporal" else 1.068, color=P[color], family="display")
    a, b = [butterfly(g, i, *args) for i,args in enumerate(LAYOUT["switch_banks"])]
    for i, top in enumerate(LAYOUT["buffer_tops"]):
        lane = group(g, f"data-lane-{i}")
        arrow(lane, 32.45, a[i], 62.6, a[i])
        arrow(lane, 247, a[i], 308.16, a[i])
        rect(lane, 308.16, top, 150.68, 36.85, 3.6, P["outline"])
        label(lane, "Buffer", 383.8, top+26.12, 19.65, 1.053, family="display")
        arrow(lane, 459.7, b[i]-.25, 519.8, b[i]-.25)
        arrow(lane, 706.36, b[i], 735.75, b[i])
    label(g, "(a)", 383.5, 401.3, 23.5, family="panel")


def memory(svg):
    g = group(svg, "temporal-permutation-example")
    arrow_centers = [(804.7,), (871.33, 871.88), (936.55, 937.3, 937.43),
                     (1002.57, 1003.28, 1003.96, 1003.65)]
    for col, centers in enumerate(arrow_centers):
        for row, x in enumerate(centers):
            top = 40.6 if row == 0 else LAYOUT["cell_y"][row-1]+39.2
            tip = LAYOUT["cell_y"][row]-1.9
            if row == col:
                control_arrow(g, x, top, tip)
            else:
                rect(g, x-3, top, 6, tip-top+5, stroke=P["outline"], fill=P["control"])
    for r, values in enumerate(LAYOUT["indices"]):
        row = group(g, f"coefficient-row-{r}")
        for col, (x, idx) in enumerate(zip(LAYOUT["cell_x"], values)):
            x += (-.36, 0, 0, .34)[r]
            y = LAYOUT["cell_y"][r] + (.46 if col in (1,2) else 0)
            rect(row, x, y, 66.65, 36.8, 3.5, P["ink"], P["paper"])
            t = label(row, None, x+31.15, y+26.34, 24, family="coefficient", weight=400)
            prefix = node(t, "tspan", font_weight=700)
            prefix.text = "c"
            prefix.tail = f"[{idx}]"
    write = group(g, "parallel-write")
    dashed_group(write, 769, 55, 70.9, 264.9, 6.5, P["spatial"])
    read = group(g, "parallel-read")
    dashed_group(read, 0, 0, 42.2, 349.8, 6, P["temporal"],
                 transform="translate(764.5 74.3) rotate(-44.55)")
    for parent, color, x, caption, cx in [(write,"spatial",804.5,"write in",803),
                                          (read,"temporal",1010.2,"read in",1011.5)]:
        arrow(parent, x, 340.2, x, 320.7, P[color])
        label(parent, caption, cx-(3.2 if color=="temporal" else .7), 359, 19.65, 1.06, color=P[color], family="display")
        label(parent, "parallel", cx+.5, 385.79, 19.65, 1.126, color=P[color], family="panel")
    label(g, "(b)", 906.5, 401.3, 23.5, family="panel")


def main():
    w,h = LAYOUT["size"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    rect(svg, 0, 0, w, h, fill=P["paper"])
    frame = group(svg, "panel-frame")
    rect(frame, *LAYOUT["frame"], stroke=P["outline"], sw=3.15)
    line(frame, LAYOUT["divider"], 21.65, LAYOUT["divider"], 409.8, width=3.15)
    hardware(svg)
    memory(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8")


if __name__ == "__main__":
    main()
