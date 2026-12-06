"""Draw the NIFA analytical simulator diagram, in reference-image pixel units."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#FFFFFF", "input": "#FCFBFA", "simulator": "#F5F6F8",
    "scheduler": "#DCEAF7", "hardware": "#E8F3F0", "analytics": "#EAF0F7",
    "frame": "#34567A", "box": "#5A6771", "outline": "#042433",
    "arrow": "#2B5182", "wire": "#4A5467", "heading": "#1A202B",
    "label": "#1B3A5B", "note": "#2D3748", "acam": "#47952B", "black": "#000000",
}
FONTS = {"sans": "Liberation Sans"}
LAYOUT = {
    "canvas": (1083, 394), "simulator": (265.2, 21.55, 1061.55, 351.73),
    "inputs": (20.94, 52.86, 243.34, 261.82), "scheduler": (305.41, 53.28, 347, 343.75),
    "hardware": (482.55, 35.7, 729.5, 346.55), "analytics": (777.6, 89, 1052.2, 277.85),
    "vtr": (44, 309.61, 231.95, 345.35),
}
# Box corners and the shared centerline of each text baseline.
INPUTS = [
    ("RTL Benchmarks", (42.03, 98.11, 226.1, 133.95), 123),
    ("Mapping Strategy", (42.03, 152.25, 226.1, 188.03), 178.05),
    ("IMC Arch Specs", (42.03, 206.43, 226.1, 242.18), 232),
]
PRIMITIVES = [
    ("CLBs, DSPs", (506.95, 99.4, 716.44, 145.82), 127.78),
    ("On-chip BRAM", (506.95, 185.11, 716.44, 224.82), 212.9),
    ("IMC Core", (506.95, 277.68, 716.44, 317), 306),
]
ANALYTICS = [
    ("Performance Profiler", (791.22, 142.25, 1043.98, 186.8), 170.1),
    ("Metrics Tracker", (800.24, 210.61, 1029.44, 255.05), 239.05),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, bounds, fill, stroke="box", width=1.86, dash=None):
    x, y, right, bottom = bounds
    attrs = {"stroke_dasharray": dash} if dash else {}
    return element(parent, "rect", x=x, y=y, width=right-x, height=bottom-y,
                   fill=PALETTE.get(fill, fill), stroke=PALETTE[stroke], stroke_width=width, **attrs)


def label(parent, x, y, value, size, color="note", bold=False, italic=False, center=False, **attrs):
    node = element(parent, "text", x=x, y=y, fill=PALETTE[color], font_family=FONTS["sans"],
                   font_size=size, font_weight="bold" if bold else "normal",
                   font_style="italic" if italic else "normal", text_anchor="middle" if center else "start", **attrs)
    node.text = value


def boxed_rows(parent, rows, size, color, bold=False):
    for name, bounds, baseline in rows:
        row = group(parent, name.lower().replace(",","").replace(" ", "-"))
        rect(row, bounds, "none")
        label(row, (bounds[0]+bounds[2])/2, baseline, name, size, color, bold, center=True)


def wire(parent, points, end=""):
    coords = " ".join(f"{x},{y}" for x, y in points)
    attrs = {"marker_end": "url(#arrowhead)"} if end else {}
    element(parent, "polyline", points=coords, fill="none", stroke=PALETTE["wire"],
            stroke_width=2.15, **attrs)


def block_arrow(parent, x, y, length, angle):
    # Local axis points right, with the origin at the tail center.
    shoulder = length-9
    element(parent, "polygon", transform=f"translate({x} {y}) rotate({angle})",
            points=f"0,-4.6 {shoulder},-4.6 {shoulder},-9 {length},0 {shoulder},9 {shoulder},4.6 0,4.6",
            fill=PALETTE["arrow"], stroke=PALETTE["outline"], stroke_width=2.1)


def build():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    defs = element(svg, "defs")
    marker = element(defs, "marker", id="arrowhead", markerWidth=16, markerHeight=16,
                     refX=10, refY=8, orient="auto", markerUnits="userSpaceOnUse")
    element(marker, "path", d="M0 .7 L15 8 L0 15.3 L6.2 8 Z", fill=PALETTE["wire"])
    element(svg, "rect", width=w, height=h, fill=PALETTE["white"])
    sim = group(svg, "simulator")
    rect(sim, LAYOUT["simulator"], "simulator", "frame", 1.48)
    label(sim, 776.9, 66.7, "IMC-FPGA Simulator", 26.4, "heading")

    inputs = group(svg, "input-specifications")
    rect(inputs, LAYOUT["inputs"], "input", "outline", 1.48)
    label(inputs, 31.94, 78.03, "Input Specs", 23.48, "black")
    boxed_rows(inputs, INPUTS, 20.65, "black")
    block_arrow(inputs, 250.4, 206.4, 35, 0)
    block_arrow(inputs, 132.1, 269.7, 34.7, 90)

    schedule = group(sim, "system-scheduler")
    rect(schedule, LAYOUT["scheduler"], "scheduler")
    label(schedule, 0, 0, "System Scheduler", 23.7, "label", True, center=True,
          transform="translate(334.07 198.6) rotate(-90)")

    hw = group(sim, "hardware-primitives")
    rect(hw, LAYOUT["hardware"], "hardware", "frame", 1.48, "11.4 4.85")
    label(hw, 486.88, 67, "Hardware Primitives", 26.48, "heading")
    boxed_rows(hw, PRIMITIVES, 23.6, "label", True)
    wire(hw, [(611.9,185),(611.9,157.3)], "up")
    wire(hw, [(611.9,225),(611.9,272.6)], "down")

    routes = group(sim, "compute-routes")
    for pts in [[(349.3,109.6),(501.4,109.6)], [(445.1,183.8),(445.1,132.8),(500,132.8)],
                [(349,219.5),(402,219.5)], [(442.1,260.8),(442.1,290.3),(500.5,290.3)],
                [(345.3,311),(501.5,311)], [(736.9,200.45),(769.7,200.45)]]:
        wire(routes, pts, "arrow")
    notes = [(359.24,73.1,"Layernorm",17.77),(358.94,94.08,"Residual",17.92),
             (354.2,134.1,"Maxpool",17.84),(354.48,155.08,"Softmax",17.77),
             (352.78,194.82,"ACAM",14.92),(352.78,212.07,"mode",14.92),(417.6,204.8,"DIMM",16.3),
             (417.69,222.67,"QK^T",14.76),(417.3,240.05,"Score x V",14.85),(417.68,258.05,"softmax",14.7),
             (396.6,336.78,"VMM",17.4)]
    for x,y,name,size in notes:
        label(routes,x,y,name,size,"acam" if name in ("ACAM","mode") else "note",
              name not in ("QK^T","Score x V","softmax"),True)

    analytics = group(sim, "output-analytics")
    rect(analytics, LAYOUT["analytics"], "analytics", "frame", 1.48, "11.4 4.85")
    label(analytics, 788.67,119.94,"Output Analytics",26.4,"heading")
    boxed_rows(analytics, ANALYTICS, 23.62, "label", True)
    vtr = group(svg, "verilog-to-routing")
    rect(vtr, LAYOUT["vtr"], "white")
    label(vtr,138.08,335,"Verilog-to-Routing",20.57,center=True)
    wire(vtr,[(138.25,346),(138.25,372.15),(914.95,372.15),(914.95,283)],"up")
    label(vtr,747.73,303.08,"Resource usage",20.48,bold=True,italic=True)
    label(vtr,747.16,327.05,"Fmax",20.62,bold=True,italic=True)
    return svg


if __name__ == "__main__":
    document = build()
    ET.indent(document)
    ET.ElementTree(document).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
