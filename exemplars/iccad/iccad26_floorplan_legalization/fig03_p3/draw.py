"""Draw the mosaic-floorplan / twin-binary-tree example in SVG user units."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"ink": "#000000", "paper": "#FFFFFF"}
FONTS = {"label": "DejaVu Sans", "math": "DejaVu Sans"}
LAYOUT = {
    "canvas": (997, 513),
    "columns": (21.58, 113.5, 205.6, 297.6, 389.7),
    "rows": (21.75, 144.54, 267.15, 389.8),
    "wall": 2.65, "radius": 22.03, "rim": 2.55, "branch": 2.0,
    "block_font": 30.7, "node_font": 27.2, "panel_font": 24,
}

# (left, top, right, bottom) indexes into the floorplan's column and row guides.
BLOCKS = {"A": (0, 0, 1, 2), "B": (1, 0, 2, 1), "C": (2, 0, 4, 1),
          "D": (1, 1, 3, 2), "E": (0, 2, 3, 3), "F": (3, 1, 4, 3)}

# Each route connects the indicated block corners in the order shown.
ROUTES = {
    "solid": (("A", "B", "C", "F", "D", "E"), "tr", 4.25, 5.9),
    "dashed": (("C", "B", "D", "A", "E", "F"), "bl", 3.45, 5.15),
}
TREES = {
    "plus": ({"C": (597.1,45.25), "B": (537.65,129.65), "F": (656.5,129.65),
              "A": (505.05,214.2), "D": (623.85,214.2), "E": (641.8,298.75)},
             (("C","B"), ("C","F"), ("B","A"), ("F","D"), ("D","E"))),
    "minus": ({"E": (894.1,45.25), "A": (834.65,129.65), "F": (953.45,129.65),
               "D": (867.35,214.2), "B": (849.4,298.75), "C": (859.3,383.3)},
              (("E","A"), ("E","F"), ("A","D"), ("D","B"), ("B","C"))),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def label(parent, value, x, baseline, size, *, family="label", weight="bold", style="normal"):
    glyph = element(parent, "text", x=x, y=baseline, font_family=FONTS[family], font_size=size,
            font_weight=weight, font_style=style, text_anchor="middle")
    glyph.text = value
    return glyph


def line(parent, p, q, **attrs):
    element(parent, "line", x1=p[0], y1=p[1], x2=q[0], y2=q[1], **attrs)


def floorplan(parent):
    panel = group(parent, "mosaic-floorplan")
    xs, ys = LAYOUT["columns"], LAYOUT["rows"]
    corners = {"tr": {}, "bl": {}}
    for name, (i, j, k, l) in BLOCKS.items():
        x, y, right, bottom = xs[i], ys[j], xs[k], ys[l]
        block = group(panel, f"block-{name}")
        element(block, "rect", x=x, y=y, width=right-x, height=bottom-y,
                fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["wall"])
        # Small optical offsets preserve the lettering of the source figure.
        dx, dy = {"A": (.28,-.17), "B": (.12,.19), "C": (.11,.21),
                  "D": (.08,-.55), "E": (-.25,-.21), "F": (-.14,.16)}.get(name, (0,0))
        label(block, name, (x+right)/2+dx, (y+bottom)/2+8.65+dy, LAYOUT["block_font"])
        corners["tr"][name] = (right-7.45, y+7.29)
        corners["bl"][name] = (x+7.34, bottom-7.28)

    for name, (order, corner, width, radius) in ROUTES.items():
        route = group(panel, f"route-{name}", stroke=PALETTE["ink"])
        points = [corners[corner][n] for n in order]
        dashed = name == "dashed"
        for start, end in zip(points, points[1:]):
            # Restart the dash pattern at the top/left endpoint of each segment.
            p, q = sorted((start, end))
            attrs = {"stroke_dasharray": "12.5 5.55"} if dashed else {}
            if dashed and p[0] == q[0]:
                attrs["stroke_dashoffset"] = -1.8
            line(route, p, q, stroke_width=width, **attrs)
        for x, y in points:
            element(route, "circle", cx=x, cy=y, r=radius,
                    fill=PALETTE["paper" if dashed else "ink"], stroke_width=2.55 if dashed else 0)


def tree(parent, name, nodes, edges):
    panel = group(parent, f"tree-{name}")
    branches = group(panel, f"{name}-branches", stroke=PALETTE["ink"], stroke_width=LAYOUT["branch"])
    for a, b in edges:
        line(branches, nodes[a], nodes[b])
    for block, (x, y) in nodes.items():
        node = group(panel, f"{name}-node-{block}")
        element(node, "circle", cx=x, cy=y, r=LAYOUT["radius"], fill=PALETTE["paper"],
                stroke=PALETTE["ink"], stroke_width=LAYOUT["rim"])
        label(node, block, x, y+7.55, LAYOUT["node_font"])
    x = 583.2 if name == "plus" else 880.1
    y = 453 if name == "plus" else 452
    tau = label(panel, "τ", x-.8, y, 30.5, family="math", weight="normal")
    tau.set("transform", f"translate(0 {y}) skewX(-12) translate(0 {-y})")
    label(panel, "+" if name == "plus" else "−", x+23.0, y-12, 21, family="math", weight="normal")


def main():
    width, height = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    element(root, "title").text = "Six-block mosaic floorplan and corresponding twin binary trees"
    element(root, "rect", id="paper", width=width, height=height, fill=PALETTE["paper"])
    floorplan(root)
    for name, (nodes, edges) in TREES.items():
        tree(root, name, nodes, edges)
    panels = group(root, "panel-labels")
    for text, x in (("(a)",205.8), ("(b)",745.7)):
        label(panels, text, x, 489, LAYOUT["panel_font"])
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
