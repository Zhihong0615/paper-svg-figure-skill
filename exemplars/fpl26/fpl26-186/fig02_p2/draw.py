"""Draw the Figure 2 ReRAM dot-product engine using editable SVG primitives."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "core": "#E9EAEC",
    "array": "#DDE9DF", "block": "#D9D9D9", "slate": "#5A6771",
    "frame": "#585858", "detail_frame": "#747474", "dac": "#D4896A",
    "output": "#8ED973", "adc": "#4A7AA7", "wire": "#A9B4BC",
    "junction": "#156082", "cell": "#DDD9D1", "edge": "#042433",
    "guide": "#909DA7", "return": "#B0CABA",
}
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif"}


@dataclass(frozen=True)
class Row:
    wire_y: float
    contact_y: float
    dac_x: float
    dac_y: float
    voltage_baseline: float
    resistor_dx: float
    resistor_dy: float


@dataclass(frozen=True)
class Column:
    contact_x: float
    wire_x: float
    current_label_x: float
    arrow_tip_y: float


LAYOUT = {
    "canvas": (1000, 417),
    "core": (21.7, 22.0, 482.93, 370.0),
    "detail": (539.98, 22.27, 438.32, 372.29),
    "array": (142.44, 91.46, 165.66, 165.72),
    "blocks": [
        ("input-buffer", "Input Buffer", (37.1, 83.95, 51.45, 217.8), 71.0, 192.6),
        ("accumulation", "Accumulation", (339.85, 83.95, 51.6, 217.8), 373.9, 192.2),
        ("output-buffer", "Output Buffer", (440.7, 81.75, 51.7, 217.4), 475.0, 190.1),
    ],
    "adc": (132.7, 309.7, 194.7, 48.8),
    "rows": [
        Row(81.34, 83.0, 556.9, 81.1, 114.6, 25.2, 30.9),
        Row(169.48, 171.0, 556.0, 169.3, 206.7, 28.4, 32.3),
        Row(257.15, 259.5, 555.7, 255.5, 288.4, 25.2, 30.9),
    ],
    "cols": [
        Column(677.7, 730.4, 735.55, 392.4),
        Column(780.6, 833.0, 845.0, 392.4),
        Column(883.1, 936.03, 941.0, 389.3),
    ],
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def box(parent, bounds, fill, border, width=2):
    x, y, w, h = bounds
    return node(parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[fill],
                stroke=PALETTE[border], stroke_width=width)


def line(parent, x, y, x2, y2, color, width, **attrs):
    return node(parent, "line", x1=x, y1=y, x2=x2, y2=y2,
                stroke=PALETTE[color], stroke_width=width, **attrs)


def polygon(parent, points, color, **attrs):
    return node(parent, "polygon", points=" ".join(f"{x},{y}" for x, y in points),
                fill=PALETTE[color], **attrs)


def label(parent, x, y, value, size, family="sans", color="ink", bold=False, **attrs):
    t = node(parent, "text", x=x, y=y, font_family=FONTS[family], font_size=size,
             font_weight="bold" if bold else "normal", fill=PALETTE[color], **attrs)
    t.text = value
    return t


def arrow(parent, x, y, color, rotation=0):
    polygon(parent, [(0,-5.7),(22.9,-5.7),(22.9,-11.6),(34.6,0),
                     (22.9,11.6),(22.9,5.7),(0,5.7)], color,
            transform=f"translate({x} {y}) rotate({rotation})")


def draw_core(svg):
    g = group(svg, "computing-core")
    box(g, LAYOUT["core"], "core", "frame", 3.08)
    label(g, 36, 52.1, "In-memory Computing Core", 30.3, bold=True)
    for name, title, bounds, x, y in LAYOUT["blocks"]:
        b = group(g, name)
        box(b, bounds, "block", "slate")
        label(b, 0, 0, title, 28.15, bold=True, text_anchor="middle",
              transform=f"translate({x} {y}) rotate(-90)")
    b = group(g, "analog-multiply")
    box(b, LAYOUT["array"], "array", "slate")
    for x, symbol in [(177.8, "I"), (195.0, "="), (218.3, "V"), (235.2, "×"), (251.5, "G")]:
        label(b, x, 186, symbol, 24, "serif", bold=symbol.isalpha(),
              font_style="italic" if symbol.isalpha() else "normal")
    b = group(g, "adc-array")
    box(b, LAYOUT["adc"], "block", "slate")
    label(b, 230, 344, "ADC Array", 28.25, bold=True, text_anchor="middle")
    flow = group(g, "core-dataflow")
    for y in [149.4, 192.7, 235.9]:
        arrow(flow, 98.1, y, "dac")
        arrow(flow, 398.7, y-2.6, "output")
    for x in [179.2, 222.4, 266.0]:
        arrow(flow, x, 264.4, "adc", 90)
    node(flow, "polyline", points="333.7,343.3 371.9,343.3 371.9,320.5",
         fill="none", stroke=PALETTE["return"], stroke_width=4)
    polygon(flow, [(365.8,322),(371.9,309.7),(378,322)], "return")
    for x,y,s in [(106,127.2,"V"),(141.8,292.5,"I")]:
        label(flow, x, y, s, 28, "serif", "slate", bold=True)
    guides = group(svg, "magnification-guides")
    for y, end in [(91.5,25.3),(259.3,394.6)]:
        line(guides, 223.5, y, 540, end, "guide", 2, stroke_dasharray="8 6")


def draw_cell(parent, col, row, column, lane):
    x, y = column.contact_x, lane.contact_y
    out, bottom = column.wire_x, y + 65.3
    cell = group(parent, f"conductance-{col}-{row}")
    line(cell, x, y, out, bottom, "junction", 1.5)
    element = group(cell, f"resistor-{col}-{row}",
                    transform=f"translate({x + lane.resistor_dx} {y + lane.resistor_dy}) rotate(55)")
    box(element, (-21.6,-8.1,43.2,16.2), "cell", "edge", 1)
    label(element, 0, 6.6, f"G{col}{row}", 21, "serif", "slate",
          bold=True, text_anchor="middle")
    for cx,cy in [(x,y),(out,bottom)]:
        node(cell, "circle", cx=cx, cy=cy, r=6.15, fill=PALETTE["junction"])


def draw_detail(svg):
    panel = group(svg, "crossbar-detail")
    box(panel, LAYOUT["detail"], "array", "detail_frame", 3.15)
    label(panel, 552.7, 53, "ReRAM Crossbar", 28.2, bold=True)
    grid = group(panel, "crossbar-wires")
    for lane in LAYOUT["rows"]:
        line(grid, lane.dac_x + 55, lane.wire_y, LAYOUT["cols"][-1].wire_x + 1,
             lane.wire_y, "wire", 4.06)
    for col, column in enumerate(LAYOUT["cols"], 1):
        x, tip = column.wire_x, column.arrow_tip_y
        line(grid, x, 80, x, tip-9, "wire", 4.1)
        polygon(grid, [(x-6.2,tip-12.1),(x+6.2,tip-12.1),(x,tip)], "wire")
        label(grid, column.current_label_x, 361.3, f"I{col}", 27.5,
              "serif", "slate", bold=True)
    for row, lane in enumerate(LAYOUT["rows"], 1):
        g = group(panel, f"row-{row}")
        x, center = lane.dac_x, lane.dac_y
        polygon(g, [(x,center-21.2),(x+74,center-10.7),
                    (x+74,center+10.7),(x,center+21.2)], "dac",
                stroke=PALETTE["edge"], stroke_width=3)
        label(g, x+2.2, center+10, "DAC", 29.2, color="paper")
        label(g, 639.1, lane.voltage_baseline, f"V{row}", 27.5,
              "serif", "slate", bold=True)
        for col, column in enumerate(LAYOUT["cols"], 1):
            draw_cell(g, col, row, column, lane)
    g = group(panel, "symbol-legend")
    for y, s, name in [(328,"I","Current"),(357.2,"V","Voltage"),(386,"G","Conductance")]:
        label(g, 558, y, s, 25, "serif", bold=True, font_style="italic", text_anchor="middle")
        label(g, 0, 0, name, 25, "serif",
              transform=f"translate(586.6 {y}) scale(1.04 1)")


def main():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    node(svg, "title").text = "ReRAM-based in-memory dot product engine"
    node(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    draw_core(svg)
    draw_detail(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
