"""Generate the editable Skip circuit diagram. Coordinates are in target pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", fork="#EC968D",
               routing="#76C1EB", token="#D5D5D5")
FONTS = dict(family="DejaVu Sans", label=18.6, caption=22.5)
LAYOUT = dict(width=852, height=901, stroke=2.58, dash=7.785,
              input_x=50.6, input_y=48.65,
              # Branch centre x, branch top, output centre x, arrow tip y.
              stages=((257.76, 98.24, 257.77, 845.45),
                      (480.32, 335.09, 479.45, 845.45),
                      (702.89, 569.20, 702.89, 842.4)))


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(parent, x, y, value, *, rotate=0, caption=False):
    """Position text by the midpoint of its alphabetic baseline."""
    transform = f"translate({x} {y})"
    if rotate:
        transform += f" rotate({rotate})"
    if caption:
        # Explicit oblique angle keeps the lettering portable on installations
        # that only include the upright face of DejaVu Sans.
        transform += " skewX(-12) scale(0.987 0.98)"
    else:
        transform += " scale(1 0.975)"
    element(parent, "text", transform=transform, text_anchor="middle",
            font_family=FONTS["family"],
            font_size=FONTS["caption" if caption else "label"]).text = value


def arrow(group, points, dashed=False):
    """Shorten the last segment to put the arrow tip at the given port."""
    px, py = points[-2]
    x, y = points[-1]
    length = ((x-px)**2 + (y-py)**2)**0.5
    dx, dy = (x-px)/length, (y-py)/length
    end = (x-6.4*dx, y-6.4*dy)
    coords = " ".join(f"{a:.3f},{b:.3f}" for a, b in [*points[:-1], end])
    opts = {"stroke_dasharray": LAYOUT["dash"]} if dashed else {}
    element(group, "polyline", points=coords, fill="none", stroke=PALETTE["ink"],
            stroke_width=LAYOUT["stroke"], marker_end="url(#arrow)", **opts)


def primitive(parent, name, x, y, w, h, kind):
    g = element(parent, "g", id=f"{parent.get('id')}-{name.lower()}")
    style = dict(fill=PALETTE[kind], stroke=PALETTE["ink"],
                 stroke_width=LAYOUT["stroke"], stroke_linejoin="round")
    if kind == "routing":
        inset = 14.2
        a, b = (inset, 0) if name == "BRANCH" else (0, inset)
        corners = ((x+a,y), (x+w-a,y), (x+w-b,y+h), (x+b,y+h))
        element(g, "polygon", points=" ".join(f"{u},{v}" for u,v in corners), **style)
    else:
        element(g, "rect", x=x, y=y, width=w, height=h, rx=0.55, **style)
    if name == "FORK":
        label(g, x+w/2+6.7, y+h/2+1.0, name, rotate=-90)
    else:
        label(g, x+w/2 - (0.8 if name == "MUX" else 0),
              y+h/2 + (6.4 if name == "SINK" else 6.8), name)


def stage(svg, index, x, top, out_x, tip_y):
    # A local origin at the top centre of BRANCH keeps port offsets reusable.
    g = element(svg, "g", id=f"skip-{index}", transform=f"translate({x} {top})")
    control = element(g, "g", id=f"comparator-control-{index}")
    arrow(control, [(LAYOUT["input_x"]-x,118.06), (-164.07,118.06)])
    for start, finish in ((93.3,15.38), (144.28,222.26)):
        arrow(control, [(-136.81,start), (-109.75,start), (-109.75,finish), (-60.1,finish)])
    flow = element(g, "g", id=f"token-paths-{index}")
    for points in (
        [(0,LAYOUT["input_y"]-top), (0,-0.65)],
        [(-28.32,27.05), (-28.32,207.0)],
        [(26.77,27.41), (26.77,57.47), (65.75,57.47), (65.75,83.5)],
        [(65.75,151.6), (65.75,180.79), (26.77,180.79), (26.77,207.0)],
        [(out_x-x,237.23), (out_x-x,tip_y-top)]):
        arrow(flow, points, dashed=True)
    primitive(g, "BRANCH", -61.8, 0, 123.6, 27.44, "routing")
    primitive(g, "MUX", -61.8, 209.06, 123.6, 27.44, "routing")
    primitive(g, "FORK", -164.07, 56.1, 27.26, 123.77, "fork")
    primitive(g, "SINK", 3.34, 84.69, 123.69, 27.5, "token")
    primitive(g, "SOURCE", 3.34, 124.08, 123.69, 27.5, "token")
    ports = element(g, "g", id=f"port-labels-{index}")
    for baseline in (49.85,198.83):
        label(ports, -40.1, baseline, "F")
        label(ports, 38.9, baseline, "T")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    defs = element(svg, "defs")
    head = element(defs, "marker", id="arrow", orient="auto", markerUnits="userSpaceOnUse",
                   markerWidth=10, markerHeight=8, refX=2.6, refY=4)
    element(head, "path", d="M0,0.5 L9,4 L0,7.5 L1.6,4 Z", fill=PALETTE["ink"])
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    for i, position in enumerate(LAYOUT["stages"], 1):
        stage(svg, i, *position)
    labels = element(svg, "g", id="interface-labels")
    label(labels, 480.8, 37.05, "Inputs arriving from Delay Generators", caption=True)
    label(labels, 37.1, 453.0, "Inputs arriving from Address Comparators", rotate=-90, caption=True)
    # Set the word centres explicitly to preserve the spacing around JOIN.
    footer = element(labels, "g", id="join-output-caption")
    for word, centre in (("Outputs", 345.1), ("feeding", 437.4),
                         ("JOIN", 511.9), ("primitives", 599.9)):
        label(footer, centre, 876.15, word, caption=True)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
