"""Build the editable ImageHD architecture diagram in the reference pixel space."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "processor": "#C6D9F1",
    "host_ddr": "#8EB4E3", "platform": "#E8FEE9", "unit": "#D3FBD5",
    "rim": "#92D050", "link": "#D9D9D9",
}
FONTS = {"family": "Liberation Sans", "body": 25.1, "major": 28.5}
# Each box uses x, y, width, height and corner radius at the stroke center.
LAYOUT = {
    "canvas": (930, 634),
    "host": (79.6, 23.1, 758.1, 87.7, 14.5),
    "processor": (101.8, 40.4, 362.1, 50.6, 15.1),
    "host_ddr": (573.7, 41.1, 239.4, 50.5, 15),
    "device": (23.1, 162, 884, 448.9, 24.5),
    "platform": (44.6, 187.2, 708.8, 404, 22),
    "engine": (60.4, 239, 618, 327.3, 17.6),
    "cmu": (564.5, 288.7, 93, 254, 15.5),
    "sram": (692.8, 240, 39.5, 325.8, 6.5),
    "ddr": (807.2, 222.2, 79.2, 341.1, 13.2),
    "unit_size": (214.3, 110.3, 18.4), "line_spacing": 30.1,
}
# id, left edge, top edge, displayed lines (source line breaks retained)
UNITS = [
    ("pcu", 88.7, 288.7, ("Pointwise", "Convolution", "Unit (PCU)")),
    ("heu", 329.1, 288.7, ("Hyperdimensi", "onal Encoder", "Unit (HEU)")),
    ("dcu", 88.7, 432.6, ("Depthwise", "Convolution", "Unit (DCU)")),
    ("hlu", 328.6, 432.6, ("Hyperdimensi", "onal Learning", "Unit (HLU)")),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, geometry, fill, stroke="ink", weight=4.2, **style):
    x, y, w, h, r = geometry
    return element(parent, "rect", x=x, y=y, width=w, height=h, rx=r,
                   fill=PALETTE[fill], stroke=PALETTE[stroke], stroke_width=weight, **style)


def dashed_frame(parent, key, dash, gap, offsets):
    """Phase each edge from its tangent point to align the four rounded corners."""
    x, y, w, h, r = LAYOUT[key]
    box(parent, LAYOUT[key], "platform", weight=0)
    sides = [(x+r, y, w-2*r, 0), (x+w, y+r, h-2*r, 90),
             (x+w-r, y+h, w-2*r, 180), (x, y+h-r, h-2*r, 270)]
    for (u, v, length, angle), offset in zip(sides, offsets):
        element(parent, "path", d=f"M0 0 h{length} a{r} {r} 0 0 1 {r} {r}",
                transform=f"translate({u} {v}) rotate({angle})", fill="none",
                stroke=PALETTE["ink"], stroke_width=4.18,
                stroke_dasharray=f"{dash} {gap}", stroke_dashoffset=offset)


def label(parent, lines, x, baseline, size=None, anchor="middle", rotation=0, **text_style):
    scale = 0.979 if size == FONTS["major"] else 1
    layer = element(parent, "g", transform=f"translate({x} {baseline}) rotate({rotation}) scale({scale} 1)")
    for n, line in enumerate(lines):
        element(layer, "text", x=0, y=n*LAYOUT["line_spacing"], text_anchor=anchor,
                font_family=FONTS["family"], font_size=size or FONTS["body"], **text_style).text = line


def bus(parent, name, center, length, head, half_height, shaft, angle=0):
    """Symmetric, outlined double arrow in its own local coordinate system."""
    layer = group(parent, name)
    layer.set("transform", f"translate({center[0]} {center[1]}) rotate({angle})")
    a, b = length/2, length/2-head
    points = [(-a, 0), (-b, -half_height), (-b, -shaft), (b, -shaft),
              (b, -half_height), (a, 0), (b, half_height), (b, shaft),
              (-b, shaft), (-b, half_height)]
    element(layer, "polygon", points=" ".join(f"{x},{y}" for x, y in points),
            stroke=PALETTE["ink"], stroke_width=5.5, stroke_linejoin="round", fill=PALETTE["link"])


def build():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Overview of ImageHD accelerator"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    host = group(root, "host-system")
    box(host, LAYOUT["host"], "paper", weight=6.2)
    for key, wording, x, y in [("processor", "Host Processor", 282.2, 76.1),
                                ("host_ddr", "Host DDR", 692.8, 76.4)]:
        layer = group(host, key)
        box(layer, LAYOUT[key], key)
        label(layer, [wording], x, y, FONTS["major"])
    bus(host, "host-memory-bus", (519, 66.3), 106.7, 15.6, 15.5, 7.7)
    bus(root, "pcie-link", (483.9, 138.4), 45, 15.2, 15.2, 6, angle=90)
    label(root, ["PCIe"], 428.1, 146.5, FONTS["major"])
    device = group(root, "accelerator")
    box(device, LAYOUT["device"], "paper", weight=6.2)
    platform = group(device, "fpga-platform")
    dashed_frame(platform, "platform", 16.7, 12.55, (5.05, 1.4, 14.65, 11.0))
    label(platform, ["Target FPGA Platform"], 82.3, 223.3, anchor="start",
          dx="0 1.8 0 0 0 0 0 0 0 0 0 0 1.6")
    engine = group(platform, "compute-engine")
    dashed_frame(engine, "engine", 4.18, 4.18, (2.45, 2.1, 3.5, 2.7))
    label(engine, ["Compute Engine"], 80.8, 272.1, anchor="start")
    for name, x, y, lines in UNITS:
        unit = group(engine, name)
        width, height, radius = LAYOUT["unit_size"]
        box(unit, (x, y, width, height, radius), "unit", "rim", 8.4)
        label(unit, lines, x+width/2-(0.4 if name in ("pcu", "dcu") else 0),
              y+(34.6 if name in ("dcu", "hlu") else 34.05))
    for parent, key, lines, x, y, size, angle in [
        (engine, "cmu", ["Cluster Merge", "Unit (CMU)"], 616.8, 415.7, FONTS["body"], 90),
        (platform, "sram", ["On Chip Memory"], 723.2, 402.9, FONTS["major"], -90),
        (device, "ddr", ["Device Memory (DDR)"], 857.1, 392.9, FONTS["major"], -90),
    ]:
        layer = group(parent, key)
        box(layer, LAYOUT[key], "unit", "rim", 8.4)
        label(layer, lines, x, y, size, rotation=angle)
    bus(device, "device-memory-bus", (780.8, 393.8), 49.5, 11.8, 12.6, 6.3)
    return root


if __name__ == "__main__":
    svg = build()
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)
