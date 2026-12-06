"""Draw the heterogeneous FPGA floorplan in Figure 1 using editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "page": "#FFFFFF", "fabric": "#F5F5F5", "frame": "#6A757E",
    "DSP": "#CADAD0", "CLB": "#4A7AA7", "BRAM": "#D4896A",
    "IMC": "#D6E4F0", "I/O": "#DAD4CB", "pad": "#D5D0C7",
    "outline": "#5A6771", "key_outline": "#1A3044", "ink": "#000000",
}
FONTS = {"family": "Liberation Sans", "weight": "bold", "key": 25.5, "block": 38.2,
         "width_scale": 0.977, "height_scale": 1.025}
LAYOUT = {
    "canvas": (1001, 436),
    "frame": (23.05, 70.55, 954.85, 342.90),
    "key_centers": (129.85, 316.3, 502.8, 689.3, 875.5),
    "key_size": (159.4, 40.3),
    "pad_centers": (147.5, 246.2, 344.9, 443.6, 542.3, 641, 739.7, 838.4),
    "pad_rows": (93.7, 388.5),
    "pad_size": (32.8, 23.4),
    "border": 3.2,
}
# Resource type, left and right stroke centerlines, top and bottom centerlines.
COLUMNS = [
    ("CLB", 48.15, 98.0, 115.5, 369.35),
    ("CLB", 118.95, 168.55, 115.5, 369.35),
    ("BRAM", 189.8, 239.45, 115.5, 369.35),
    ("CLB", 260.55, 310.15, 115.5, 369.35),
    ("DSP", 331.35, 381.65, 115.5, 369.35),
    ("IMC", 399.45, 543.55, 114.8, 372.05),
    ("CLB", 568.2, 618.5, 114.1, 368.15),
    ("BRAM", 643.75, 693.4, 114.1, 368.15),
    ("CLB", 718.55, 768.2, 114.1, 368.15),
    ("IMC", 793.45, 938.35, 114.8, 372.05),
]


def group(parent, name):
    return ET.SubElement(parent, "g", id=name)


def box(parent, x, y, w, h, color, border=None, thickness=0, opacity=1):
    attrs = dict(x=f"{x:.3f}", y=f"{y:.3f}", width=f"{w:.3f}", height=f"{h:.3f}",
                 fill=PALETTE[color])
    if border:
        attrs.update(stroke=PALETTE[border], **{"stroke-width": str(thickness),
                                               "stroke-opacity": str(opacity)})
    return ET.SubElement(parent, "rect", attrs)


def label(parent, x, baseline, value, style):
    transform = (f"translate({x:.3f} {baseline:.3f}) "
                 f"scale({FONTS['width_scale']} {FONTS['height_scale']})")
    attrs = {"transform": transform, "x": "0", "y": "0", "text-anchor": "middle",
             "font-family": FONTS["family"], "font-weight": FONTS["weight"],
             "font-size": str(FONTS[style]), "fill": PALETTE["ink"]}
    ET.SubElement(parent, "text", attrs).text = value


def io_symbol(parent, cx, cy, size, surround, core):
    w, h = size
    inset = 6.25
    # The double-rule symbol has a narrow warm rim around its inset plate.
    for i, fill in ((0, surround), (inset, core)):
        if i:
            rim = 3.0
            box(parent, cx - w/2 + i - rim, cy - h/2 + i - rim,
                w - 2*i + 2*rim, h - 2*i + 2*rim, core)
        box(parent, cx - w / 2 + i, cy - h / 2 + i, w - 2*i, h - 2*i,
            fill, "outline", LAYOUT["border"])


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    ET.SubElement(svg, "title").text = "IMC-enhanced heterogeneous FPGA architecture"
    box(svg, 0, 0, w, h, "page")
    key = group(svg, "resource-legend")
    for name, cx in zip(("DSP", "CLB", "BRAM", "IMC", "I/O"), LAYOUT["key_centers"]):
        entry = group(key, "key-" + name.replace("/", "").lower())
        kw, kh = LAYOUT["key_size"]
        if name == "I/O":
            io_symbol(entry, cx, 45.3, (165.7, 46.3), "page", name)
        else:
            box(entry, cx - kw/2, 25.55, kw, kh, name, "key_outline", LAYOUT["border"])
        label(entry, cx, 55.05, name, "key")

    fabric = group(svg, "fpga-fabric")
    box(fabric, *LAYOUT["frame"], "fabric", "frame", 4.8)
    columns = group(fabric, "resource-columns")
    for i, (kind, left, right, top, bottom) in enumerate(COLUMNS, 1):
        column = group(columns, f"{kind.lower()}-column-{i}")
        box(column, left, top, right-left, bottom-top, kind, "outline", 3.18, 0.805)
        if kind == "IMC":
            label(column, (left+right)/2, 257.05, kind, "block")

    for side, cy in zip(("top", "bottom"), LAYOUT["pad_rows"]):
        pads = group(fabric, f"io-{side}")
        for i, cx in enumerate(LAYOUT["pad_centers"], 1):
            io_symbol(group(pads, f"io-{side}-{i}"), cx, cy, LAYOUT["pad_size"],
                      "fabric", "pad")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
