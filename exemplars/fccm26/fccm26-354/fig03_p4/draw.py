"""Generate the IRON / AIE integration diagram using editable SVG primitives."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "annotation": "#333333",
    "file": "#F5F5F5", "file_edge": "#666666",
    "compiler": "#FFE6CC", "compiler_edge": "#D69B00",
    "framework": "#DAE8FB", "framework_edge": "#7294C2",
    "device": "#F8CECC", "device_edge": "#B85350",
    "internal": "#FF0000", "placed": "#008A00",
}
FONTS = {"sans": "Liberation Sans", "label_size": 20.8, "line_step": 25}
LAYOUT = {
    "canvas": (1022, 449), "iron": (94.3, 95.7, 706, 259.5),
    "framework": (104.6, 246.3, 415.6, 93.5), "file_size": (56.4, 62.4),
    "npu": (910.3, 142.2, 90.4, 52),
}
# Stage tuples hold id, bounds, corner radius and centered label lines.
STAGES = [
    ("frontend", (115, 142.4, 103.7, 52), 8, ("IRON", "Frontend")),
    ("amd-placer", (289.1, 142.4, 103.7, 52), 8, ("AMD", "Placer")),
    ("mlir-aie", (468.2, 126.8, 134.9, 83.1), 13, ("MLIR-AIE", "(AMD Router)")),
    ("peano", (655.1, 126.8, 124.6, 83.1), 13, ("Peano", "(Code Gen)")),
]
PNR_STAGES = [
    ("netlist", 124.4, ("Netlist", "Generation")),
    ("placement", 259.4, ("Placement",)),
    ("routing", 392.8, ("Routing",)),
]
FILES = [
    ("application", 21.6, 137.2, ("App", ".py")),
    ("architecture", 21.6, 272.1, ("Arch.", "Spec.")),
    ("internal-data", 270.9, 43.7, ()),
    ("placement-ir", 447.3, 43.7, (".mlir", "(P)")),
    ("lowered-ir", 644.6, 43.7, (".mlir", "(P&R)")),
    ("optimized-ir", 612.4, 251.5, (".mlir", "(P&R)")),
    ("other-input", 198.2, 365.7, ()),
    ("binary", 824.2, 137.2, (".elf", ".bin")),
]


def element(parent, tag, **attributes):
    attrs = {k.replace("_", "-"): str(v) for k, v in attributes.items()}
    return ET.SubElement(parent, tag, attrs)


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, bounds, fill, stroke=None, radius=0, weight=1.3):
    x, y, w, h = bounds
    return element(parent, "rect", x=x, y=y, width=w, height=h, rx=radius,
                   fill=PALETTE[fill], stroke=PALETTE.get(stroke, "none"),
                   stroke_width=weight)


def label(parent, x, baseline, value, size=None, color="ink"):
    element(parent, "text", x=x, y=baseline, text_anchor="middle",
            font_family=FONTS["sans"], font_size=size or FONTS["label_size"],
            fill=PALETTE[color]).text = value


def line(parent, points, color="ink", width=2.08, dash=None):
    attrs = {"stroke_dasharray": dash} if dash else {}
    element(parent, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
            fill="none", stroke=PALETTE[color], stroke_width=width, **attrs)


def arrow(parent, points, color="ink", tip_length=12.3, half_width=4.3):
    x, y = points[-1]
    dx, dy = x - points[-2][0], y - points[-2][1]
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length
    bx, by = x - ux * tip_length, y - uy * tip_length
    line(parent, [*points[:-1], (bx, by)], color)
    element(parent, "polygon", points=f"{x},{y} {bx-uy*half_width},{by+ux*half_width} "
            f"{bx+uy*half_width},{by-ux*half_width}", fill=PALETTE[color])


def document(parent, name, x, y, lines):
    g = group(parent, name)
    w, h = LAYOUT["file_size"]
    g.set("transform", f"translate({x} {y})")
    element(g, "path", d=f"M0 0 H{w-8.2} L{w} 8.8 V{h} H0 Z",
            fill=PALETTE["file"], stroke=PALETTE["file_edge"], stroke_width=1.25)
    line(g, [(w-8.2, 0), (w-8.1, 3.3), (w-11.1, 6), (w, 8.8)], "file_edge", 1.25)
    for i, s in enumerate(lines):
        is_routed = name in ("optimized-ir", "lowered-ir")
        baseline = 25.5 if is_routed else (26.4 if name == "placement-ir" else 26.87)
        step = 24.4 if is_routed else FONTS["line_step"]
        size = (20.58, 20.13)[i] if is_routed else FONTS["label_size"]
        label(g, w/2 - 0.15, baseline + step*i, s, size, "annotation")


def wordmark(parent):
    """Construct the two-line geometric wordmark in its local coordinate system."""
    g = group(parent, "amd-ryzen-ai")
    g.set("transform", "translate(914 111.7)")
    paths = [
        "M0 9.8 L3.7 .8 H6.2 L10 9.8 H7.7 L6.9 7.8 H3 L2.2 9.8 Z M3.7 6 H6.2 L5 2.9Z",
        "M11 9.8 V.8 H13 L16 4.1 L19 .8 H21 V9.8 H18.8 V4 L16 7 L13.2 4 V9.8Z",
        "M23 9.8 V.8 H27.2 C34 .8 34 9.8 27.2 9.8Z M25.2 7.9 H27.2 C31 7.9 31 2.7 27.2 2.7 H25.2Z",
        "M33.2 0 H43.5 V9.8 L40.5 6.8 V2.9 H36.2Z M33.2 5.3 L35.8 2.7 V7.4 H40.3 L37.4 10.1 H33.2Z",
        "M0 15.4 H5.8 Q8.7 15.4 8.7 18 Q8.7 20.1 6.5 20.6 L9.3 23.4 H6.8 L4.2 20.7 H1.8 V23.4 H0 V19.1 H5.8 Q7.6 19.1 6.6 17.2 H0Z",
        "M10 15.4 H12.3 L15 18.7 L17.7 15.4 H20 L15.9 20.4 V23.4 H14.1 V20.4Z",
        "M21 15.4 H29.1 V17.1 L23.9 21.6 H29.1 V23.4 H20.4 V21.8 L26.2 17.2 H21Z",
        "M31 15.4 H39.8 V17.2 H31Z M31 18.6 H39.8 V20.3 H32.8 V21.7 H39.8 V23.4 H31Z",
        "M41.6 23.4 V15.4 H43.4 L48.3 20.3 V15.4 H50.2 V23.4 H48.5 L43.5 18.5 V23.4Z",
    ]
    for d in paths:
        element(g, "path", d=d, fill_rule="evenodd")
    label(g, 59, 23.4, "AI", 11.4)


def build():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Integration of the PnR framework within IRON"
    box(root, (0, 0, w, h), "paper")
    iron = group(root, "iron-flow")
    box(iron, LAYOUT["iron"], "paper", "ink", weight=1.04)
    line(iron, [(94.3,226.1),(800.3,224.9)], width=2.08, dash="6.23 6.23")
    label(iron, 135.25, 123.5, "IRON", 25)
    wires = group(iron, "data-flow")
    for x1, x2 in [(78,115),(218.7,289.1),(392.8,468.2),(603.1,655.1),
                   (779.7,824.2),(880.6,910.3)]:
        arrow(wires, [(x1,167.9),(x2,167.9)])
    for x, entry, color in [(218.7,250,"internal"),(392.8,425.4,"placed")]:
        arrow(wires, [(x,167.9),(entry,167.9),(entry,246.3)], color)
    arrow(wires, [(519.8,292.5),(535,292.5),(535,209.4)])
    arrow(wires, [(254.6,396.4),(311.8,396.4),(311.8,338.6)])
    refs = group(iron, "ir-references")
    for a,b in [((239,166.5),(299.1,106)),((404,166.5),(475.5,106)),
                ((612.5,166.5),(672.8,106)),((540.5,251.5),(612.4,282.7))]:
        line(refs, [a,b], width=1, dash="3 3")
    for name,bounds,radius,lines in STAGES:
        g = group(iron, name)
        box(g, bounds, "compiler", "compiler_edge", radius)
        for i, s in enumerate(lines):
            dx = {"frontend": (-3.17, -0.4), "amd-placer": (0, 0),
                  "mlir-aie": (-0.6, -0.6), "peano": (-0.7, -0.7)}[name][i]
            baseline = 163.6 if i == 0 and name in ("frontend", "mlir-aie") else 164
            label(g, bounds[0] + bounds[2]/2 + dx, baseline + i*FONTS["line_step"], s)

    pnr = group(iron, "pnr-framework")
    box(pnr, LAYOUT["framework"], "framework", "framework_edge", 14)
    label(pnr, 311.85, 270.03, "Our PnR Framework", 18.7)
    for a,b in [(78,124.4),(234.4,259.4),(369.4,392.8)]:
        arrow(pnr, [(a,302.8),(b,302.8)])
    for name,x,lines in PNR_STAGES:
        g = group(pnr, name)
        box(g, (x,279.4,110,47.9), "paper", "ink")
        if len(lines)==1:
            label(g, x+(54 if name == "routing" else 54.45), 311, lines[0])
        else:
            for i,s in enumerate(lines):
                label(g, x+54.55, 300+i*17.08, s, 17.62)
    docs = group(root, "file-artifacts")
    for spec in FILES:
        document(docs, *spec)
    for x,y,s in [(299.35,36.08,"(Internal Data Structures)"),(672.55,36.08,"(Lowest Level)"),
                  (119.75,405.07,"(Other Formats)")]:
        label(docs, x,y,s, color="annotation")
    device = group(root, "target-device")
    box(device, LAYOUT["npu"], "device", "device_edge")
    label(device, 954.92, 175.7, "NPU")
    wordmark(device)
    return root


if __name__ == "__main__":
    svg = build()
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)
