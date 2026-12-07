"""Generate the Map and Zip dependency diagram with editable SVG primitives."""
from math import hypot
from pathlib import Path
import re
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#ffffff", cell="#d0cdcd", outline="#172b51", ink="#000000")
FONTS = dict(label="Liberation Sans", prose="Lato", symbol_size=29.3, index_size=20.0)
LAYOUT = dict(
    width=889, height=411, input_y=52.35, output_y=285.45,
    frame_width=195.15, frame_height=71.05, outline_width=2.45,
    cell_offsets=(5.95, 69.72, 131.76), cell_width=58.03, cell_height=54.7,
    map_left=62.55, zip_left=(404.43, 646.96), zip_output_left=526.7,
    map_nodes=(97.35, 160.5, 223.65), zip_nodes=(502.0, 624.1, 745.4),
    map_lanes=(33.05, 98.05, 158.95),
    zip_input_ports=((35.9, 97.5, 165.0), (35.0, 97.6, 162.2)),
    zip_output_ports=(31.6, 97.6, 167.7),
    map_rx=31.15, zip_rx=53.15, node_ry=31.25, divider_x=337.7,
)
CAPTIONS = ("Element-wise function f", "Element-wise function f (multi-collection)")


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, x, y, value, size, family):
    element(parent, "text", x=x, y=y, font_family=family, font_size=size).text = value


def heading(parent, cx, baseline, value):
    scale = 0.97 if value == "Zip" else 1.02
    line = element(parent, "g", transform=f"translate({cx} {baseline}) scale({scale} 1)",
                   text_anchor="middle")
    label(line, 0, 0, value, 27.1, FONTS["prose"])


# Measured advances retain the reference's Calibri spacing when set in Lato.
# Units are final canvas pixels. Treat the close "ti" pair as one shaped run.
CAPTION_ADVANCE = {
    "E": 14.75, "l": 6.75, "e": 15.25, "m": 22.75, "n": 15.0,
    "t": 8.75, "-": 9.75, "w": 21.5, "i": 6.25, "s": 11.75,
    " ": 6.25, "f": 9.5, "u": 15.5, "c": 12.0, "ti": 16.75,
    "o": 16.25, "(": 9.0, ")": 9.0,
}


def caption(parent, x, baseline, content):
    text = element(parent, "text", transform=f"translate({x} {baseline}) scale(.9775 1)",
                   font_family=FONTS["prose"], font_size=27)
    pos = 0
    for run in re.findall(r"ti|.", content):
        element(text, "tspan", x=pos/.9775, y=0).text = run
        pos += CAPTION_ADVANCE.get(run, 15)


def formula(parent, start, baseline, pieces):
    """Lay out variable indices with an explicit smaller font and lowered baseline."""
    text = element(parent, "text", x=start, y=baseline, font_family=FONTS["label"],
                   font_size=FONTS["symbol_size"])
    for value, offset, subscript in pieces:
        run = element(text, "tspan", x=start + offset, y=baseline + (6.1 if subscript else 0))
        if subscript:
            run.set("font-size", str(FONTS["index_size"]))
        run.text = value


def collection(parent, name, left, top, variable):
    items = group(parent, name)
    element(items, "rect", x=left, y=top, width=LAYOUT["frame_width"],
            height=LAYOUT["frame_height"], fill=PALETTE["paper"], stroke=PALETTE["outline"],
            stroke_width=LAYOUT["outline_width"])
    for i, offset in enumerate(LAYOUT["cell_offsets"]):
        cell = group(items, f"{name}-{i}")
        x = left + offset
        element(cell, "rect", x=x, y=top+8.05, width=LAYOUT["cell_width"],
                height=LAYOUT["cell_height"], fill=PALETTE["cell"])
        formula(cell, x+16.5, top+45.75+(0.82 if variable=="z" else 0), [(variable, 0, False), (str(i), 14.45, True)])


def arrow(parent, start, tip):
    """Use a fixed-size triangular head aligned with the shaft."""
    x, y = start
    tx, ty = tip
    length = hypot(tx-x, ty-y)
    ux, uy = (tx-x)/length, (ty-y)/length
    bx, by = tx-11.1*ux, ty-11.1*uy
    element(parent, "line", x1=x, y1=y, x2=bx+ux, y2=by+uy,
            stroke=PALETTE["ink"], stroke_width=3.65)
    corners = [(tx, ty), (bx-5.55*uy, by+5.55*ux), (bx+5.55*uy, by-5.55*ux)]
    element(parent, "polygon", points=" ".join(f"{a:.3f},{b:.3f}" for a,b in corners))


def operation(parent, i, cx, cy, paired):
    shape = group(parent, f"{'zip' if paired else 'map'}-function-{i}")
    element(shape, "ellipse", cx=cx, cy=cy, rx=LAYOUT["zip_rx" if paired else "map_rx"],
            ry=LAYOUT["node_ry"], fill=PALETTE["paper"], stroke=PALETTE["outline"],
            stroke_width=LAYOUT["outline_width"])
    pieces = [("f(x", 0, False), (str(i), 33.2, True)]
    if paired:
        pieces.extend([(",y", 44.7, False), (str(i), 67.1, True)])
    pieces.append((")", 78.2 if paired else 44.7, False))
    baseline = cy + (11.18 if paired else 11.85)
    if paired and i == 0:
        baseline -= 0.75
    formula(shape, cx-(44.3 if paired else 27.4), baseline, pieces)


def diagram():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}", fill=PALETTE["ink"])
    element(svg, "title").text = "Two example parallel patterns: Map and Zip"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    x = LAYOUT["divider_x"]
    element(svg, "line", id="divider", x1=x, x2=x, y1=30.25, y2=386,
            stroke=PALETTE["ink"], stroke_width=2.45, stroke_dasharray="9.88 7.38")
    for paired in (False, True):
        name = "zip" if paired else "map"
        panel = group(svg, name)
        cx = 624.5 if paired else 160.1
        heading(panel, cx, 40, name.title())
        caption(panel, 374.0 if paired else 17.4, 386.0 if paired else 385.15,
              CAPTIONS[int(paired)])
        top, bottom = LAYOUT["input_y"], LAYOUT["output_y"]
        lefts = LAYOUT["zip_left"] if paired else [LAYOUT["map_left"]]
        for left, var in zip(lefts, "xy"):
            collection(panel, f"{name}-input-{var}", left, top, var)
        out = LAYOUT["zip_output_left" if paired else "map_left"]
        collection(panel, f"{name}-output", out, bottom, "z" if paired else "y")
        nodes = LAYOUT[f"{name}_nodes"]
        for i, center in enumerate(nodes):
            operation(panel, i, center, 204.82 if paired else 204.1, paired)
        edges = group(panel, f"{name}-dependencies")
        for i, center in enumerate(nodes):
            if paired:
                for left, offsets in zip(lefts, LAYOUT["zip_input_ports"]):
                    arrow(edges, (left + offsets[i], top+71.1),
                          (center, 173.6))
                arrow(edges, (center+(4.9 if i==2 else 0), 235.45),
                      (out+LAYOUT["zip_output_ports"][i], bottom))
            else:
                lane = LAYOUT["map_left"]+LAYOUT["map_lanes"][i]
                arrow(edges, (lane, top+71.05), (lane, 172.05))
                arrow(edges, (lane, 235.6), (lane, bottom-(1.4, 0.6, 0.35)[i]))
    return svg


if __name__ == "__main__":
    root = diagram()
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)
