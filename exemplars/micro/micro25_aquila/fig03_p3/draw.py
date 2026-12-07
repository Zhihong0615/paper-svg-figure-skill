"""Generate the editable matrix-to-graph SpMM example from MICRO 2025."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(white="#ffffff", panel="#f1f2f1", ink="#000000", outline="#042333",
               node="#c4dbec", feature="#fb9966", updated="#39779d", edge="#2a6a9a")
FONTS = {"sans": "Liberation Sans", "label_size": 21.3, "width_scale": 0.982}
LAYOUT = {
    "canvas": (1025, 275), "panel": (21.4, 21.6, 982.6, 231.9),
    "matrix_a": ((75.42, 112.90, 151.11, 188.74), (80.0, 117.4, 155.85, 193.34)),
    "matrix_b": ((258.5, 295.93, 333.34, 371.84), (80.0, 117.4, 155.85, 193.34)),
    "matrix_c": ((440.69, 478.6, 516.44, 553.99), (79.14, 117.37, 154.97, 192.47)),
    "matrix_badges": (238.4, 422.5), "graphs": ((0, 0), (237.2, 0)),
    "nodes": ((670.89, 89.38), (620.58, 169.45), (721.43, 169.45)),
}
# Entries are (destination row, source column).
NONZEROS = {(0, 1): "a", (0, 2): "b", (1, 0): "c", (2, 1): "d"}
# Quadratic control point, shaft endpoint, and tangent-oriented arrowhead for each arc.
EDGES = {
    "a": ("M615.5 152 Q630 116 648.6 104.3", "644,101.3 657,98.6 651.2,110.4", 627, 117),
    "b": ("M726.5 152 Q715 119 692.8 104.6", "690,110.5 684.6,98.8 697.5,101.7", 723.5, 123.4),
    "c": ("M674.4 106.6 Q664.7 140.5 644.4 156.6", "640.1,151.5 637.5,163.6 650.5,160.3", 648.7, 140.4),
    "d": ("M636.5 176.5 Q667.5 187.2 696.3 179.9", "691.3,174.6 704.1,177.4 694.4,185.9", 674, 178.1),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def rect(parent, x, y, w, h, color, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[color], **attrs)


def label(parent, x, y, value, size=None, **attrs):
    transform = attrs.pop("transform", "") + f" translate({x} {y}) scale({FONTS['width_scale']} 1)"
    element(parent, "text", x=0, y=0, transform=transform.strip(), font_size=size or FONTS["label_size"],
            text_anchor="middle", **attrs).text = str(value)


def grid(parent, xs, ys, fill, outline="outline", entries=None):
    """Draw a grid from column and row boundaries, including irregular cells."""
    x, y = xs[0], ys[0]
    width, height = xs[-1]-x, ys[-1]-y
    rect(parent, x, y, width, height, fill)
    for (row, col), value in (entries or {}).items():
        w, h = xs[col+1]-xs[col], ys[row+1]-ys[row]
        rect(parent, xs[col], ys[row], w, h, "node")
        label(parent, xs[col]+w/2, ys[row]+.72*h, value)
    attrs = dict(stroke=PALETTE[outline], stroke_width=1.85)
    element(parent, "rect", x=x, y=y, width=width, height=height, fill="none", **attrs)
    for cx in xs[1:-1]:
        element(parent, "line", x1=cx, x2=cx, y1=y, y2=ys[-1], **attrs)
    for cy in ys[1:-1]:
        element(parent, "line", x1=x, x2=xs[-1], y1=cy, y2=cy, **attrs)


def badge(parent, x, y, rx, ry, number, size, baseline):
    element(parent, "ellipse", cx=x, cy=y, rx=rx, ry=ry, fill=PALETTE["node"],
            stroke=PALETTE["outline"], stroke_width=1.85)
    label(parent, x, y+baseline, number, size)


def matrices(parent):
    p = group(parent, "sparse-matrix-a")
    xs, ys = LAYOUT["matrix_a"]
    grid(p, xs, ys, "white", entries=NONZEROS)
    label(p, 132.6, 46.1, "Source Index (K)")
    label(p, 0, 0, "Target Index (N)", transform="translate(44 129.3) rotate(-90) scale(0.981 1)")
    for i in range(3):
        label(p, (xs[i]+xs[i+1])/2, 69.0, i)
        label(p, 61.2, ys[i]+27.0, i)
    label(p, 132.65, 230.1, "Sparse Matrix A")
    for i, (name, header, color, hx) in enumerate([
        ("b", "Feature Dim. (M)", "feature", 312.7),
        ("c", "Output Dim. (M)", "updated", 500.1),
    ]):
        p = group(parent, "feature-matrix-"+name)
        xs, ys = LAYOUT["matrix_"+name]
        grid(p, xs, ys, color, "ink" if i else "outline")
        label(p, hx, 66.0, header)
        for row, cy in enumerate((97.55, 137.15, 175.55)):
            badge(p, LAYOUT["matrix_badges"][i], cy-.7*i, 13.95, 13.93, row, 19.4, 8.2)
        if i:
            label(p, 495.55, 221.25, "Updated")
            label(p, 495.35, 244.1, "Feature Matrix C")
        else:
            label(p, 311.3, 233.1, "Feature Matrix B")
    p = group(parent, "operators", stroke=PALETTE["ink"], stroke_width=2.45)
    element(p, "path", d="M198 127.7 l18 18 M216 127.7 l-18 18 M380.6 131.8 h19 M380.6 141.4 h19")
    element(p, "polygon", points="572.8,130 596.8,130 596.8,124.5 607.7,135.3 596.8,146 596.8,140.6 572.8,140.6",
            stroke=PALETTE["outline"], stroke_width=1.3)


def graph(parent, updated):
    dx, dy = LAYOUT["graphs"][updated]
    prefix = "updated" if updated else "input"
    p = group(parent, prefix+"-graph", transform=f"translate({dx} {dy})")
    for key, (curve, head, x, y) in EDGES.items():
        arc = group(p, prefix+"-edge-"+key)
        element(arc, "path", d=curve, fill="none", stroke=PALETTE["edge"], stroke_width=1.95)
        element(arc, "polygon", points=head, fill=PALETTE["edge"])
        if not updated:
            label(arc, x, y, key)
    for i, ((x, y), (vx, vy)) in enumerate(zip(LAYOUT["nodes"], [(695.35,74.82),(590.77,194.2),(693.57,194.2)])):
        vertex = group(p, f"{prefix}-vertex-{i}")
        badge(vertex, x, y, 17.75, 17.99, i, 21.3, 7.9)
        grid(vertex, [vx + j*19.77 for j in range(4)], [vy, vy+20.12], "updated" if updated else "feature")


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["sans"]})
    rect(svg, 0, 0, w, h, "white")
    x, y, w, h = LAYOUT["panel"]
    frame = group(svg, "background-panel")
    rect(frame, x, y, w, h, "panel")
    for start, end, phase in [
        ((x, y), (x+w, y), 7.65), ((x, y+h), (x+w, y+h), 0),
        ((x, y), (x, y+h), 0), ((x+w, y), (x+w, y+h), 1.15)
    ]:
        element(frame, "line", x1=start[0], y1=start[1], x2=end[0], y2=end[1],
                stroke=PALETTE["outline"], stroke_width=1.83,
                stroke_dasharray="7.33 4.88", stroke_dashoffset=phase)
    matrices(svg)
    p = group(svg, "graph-abstraction")
    label(p, 780, 47.1, "Graph Abstraction")
    graph(p, False)
    graph(p, True)
    p = group(p, "feature-update")
    label(p, 799.6, 125.4, "Update")
    label(p, 799.6, 159.2, "Features")
    element(p, "polygon", points="753.2,132.2 841.5,132.2 841.5,128.2 853.9,134.4 841.5,140.6 841.5,136.6 753.2,136.6")
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
