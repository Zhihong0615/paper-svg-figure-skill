"""Draw the GraphLeap host and FPGA architecture with editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "host": "#F5F5F5",
    "host_edge": "#666666", "host_text": "#333333",
    "engine": "#D9E7FB", "engine_edge": "#6B8EBE",
    "memory": "#D5E7D4", "memory_edge": "#81B366",
    "module": "#FFE6CC", "module_edge": "#D69A00",
}
FONTS = {"family": "Liberation Sans", "heading": 31.64, "section": 29.38,
         "engine": 24.86, "module": 22.6}
# Each box is (left, top, right, bottom, corner radius) at its stroke center.
LAYOUT = {
    "canvas": (924, 790), "outline": 2.26, "block_outline": 6.78,
    "host": (21.2, 22, 902.9, 157.55, 20.3),
    "cpu": (43.8, 44.6, 375.5, 135, 13.56),
    "ddr": (654.3, 44.6, 884, 135, 13.56),
    "fpga": (21.2, 248, 902.9, 768, 78),
    "compute": (58.3, 315.8, 713.9, 745.5, 64.5),
    "construction": (77.8, 383.6, 575.1, 494.4, 16.6),
    "update": (77.8, 509.1, 575.1, 722.8, 32.1),
    "buffers": (605.3, 380.55, 690.1, 722.55, 12.7),
    "hbm": (774.8, 280.3, 865.2, 745.6, 13.56),
}
# Module identifier, box, text center, and (text, baseline) pairs.
MODULES = [
    ("gather", (111.7, 581.7, 213.4, 695.6, 15.3), 161.4,
     [("Gather", 633), ("Module", 661)]),
    ("graph-convolution", (249.6, 581.7, 410.2, 695.6, 17.1), 328.65,
     [("Graph", 620), ("Convolution", 647), ("Module", 674.0)]),
    ("ffn", (450.9, 582.1, 541.1, 695.6, 13.6), 494.9,
     [("FFN", 633), ("Module", 661)]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, bounds, fill, edge, *, thick=False, dashed=False):
    x, y, right, bottom, radius = bounds
    attrs = {"stroke_dasharray": "6.78 6.78"} if dashed else {}
    return element(parent, "rect", x=x, y=y, width=right-x, height=bottom-y,
                   rx=radius, fill=PALETTE[fill], stroke=PALETTE[edge],
                   stroke_width=LAYOUT["block_outline" if thick else "outline"], **attrs)


def label(parent, value, x, baseline, style, *, color="ink", vertical=False):
    attrs = {"transform": f"rotate(-90 {x} {baseline})"} if vertical else {}
    element(parent, "text", x=x, y=baseline, fill=PALETTE[color], text_anchor="middle",
            font_family=FONTS["family"], font_size=FONTS[style], **attrs).text = value


def polygon(parent, points, fill, edge=None):
    attrs = {"stroke": PALETTE[edge], "stroke_width": LAYOUT["outline"]} if edge else {}
    return element(parent, "polygon", points=" ".join(f"{x},{y}" for x, y in points),
                   fill=PALETTE[fill], **attrs)


def bus(parent, name, start, end, head, half_head, half_shaft):
    """A double-ended bus with specified head depth and half widths."""
    x, y = start
    dx, dy = end[0]-x, end[1]-y
    length = (dx*dx + dy*dy)**0.5
    ux, uy = dx/length, dy/length
    shoulder = length-head
    profile = [(0, 0), (head, -half_head), (head, -half_shaft),
               (shoulder, -half_shaft), (shoulder, -half_head), (length, 0),
               (shoulder, half_head), (shoulder, half_shaft), (head, half_shaft),
               (head, half_head)]
    polygon(group(parent, name), [(x+a*ux-b*uy, y+a*uy+b*ux) for a,b in profile],
            "host", "host_edge")


def build():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "GraphLeap architecture"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    host = group(svg, "host-system")
    box(host, LAYOUT["host"], "paper", "ink")
    for key, name, center in [("cpu", "Host processor", 209.0), ("ddr", "Host DDR", 768.25)]:
        part = group(host, key)
        box(part, LAYOUT[key], "host", "host_edge", dashed=key=="cpu")
        label(part, name, center, 100, "heading", color="host_text")
    bus(host, "processor-ddr-link", (376.4, 89.6), (653.3, 89.8), 27.2, 11.9, 5)
    fpga = group(svg, "fpga-platform")
    box(fpga, LAYOUT["fpga"], "paper", "ink")
    label(fpga, "FPGA Platform", 186.75, 292, "heading")
    compute = group(fpga, "compute-engines")
    box(compute, LAYOUT["compute"], "paper", "ink", dashed=True)
    label(compute, "Compute Engines", 209.25, 360, "section")
    for key, title, cx, y in [("construction", "Graph Construction Engine", 325.3, 448),
                              ("update", "Feature Update Engine", 329.8, 559)]:
        engine = group(compute, key)
        box(engine, LAYOUT[key], "engine", "engine_edge", thick=True)
        label(engine, title, cx, y, "engine")
        if key == "update":
            for name, bounds, center, lines in MODULES:
                part = group(engine, name)
                box(part, bounds, "module", "module_edge", thick=True)
                for line, baseline in lines:
                    label(part, line, center, baseline, "module")
            flow = group(engine, "module-flow")
            for first, second in zip(MODULES, MODULES[1:]):
                x1, x2 = first[1][2], second[1][0]
                y = 638.6
                element(flow, "line", x1=x1, x2=x2-14, y1=y, y2=y,
                        stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])
                polygon(flow, [(x2,y), (x2-20.7,y-10.4), (x2-15.5,y),
                               (x2-20.7,y+10.4)], "ink")
    for parent, key, lines in [(compute, "buffers", [("On-Chip", 638.9, 553),
                                                     ("Buffers", 671.1, 549.6)]),
                               (fpga, "hbm", [("HBM", 827, 512.5)])]:
        memory = group(parent, key)
        box(memory, LAYOUT[key], "memory", "memory_edge", thick=True)
        for value, x, y in lines:
            label(memory, value, x, y, "engine", vertical=True)
    bus(fpga, "compute-hbm-link", (714.3, 530.9), (774, 531.6), 13.8, 10.9, 5)
    bus(svg, "ddr-hbm-link", (821.2, 137.3), (820.1, 277.1), 27.1, 11.9, 5)
    pcie = group(svg, "pcie-link")
    polygon(pcie, [(194.8,158.6),(238.5,199.5),(214.8,199.5),(214.8,212.7),
                   (238.5,212.7),(194.8,246.8),(151,212.7),(175,212.7),
                   (175,199.5),(151,199.5)], "paper", "ink")
    label(pcie, "PCIe", 203, 202.35, "engine", vertical=True)
    return svg


if __name__ == "__main__":
    drawing = build()
    ET.indent(drawing)
    ET.ElementTree(drawing).write(Path(__file__).with_name("replica.svg"),
                                  encoding="utf-8", xml_declaration=True)
