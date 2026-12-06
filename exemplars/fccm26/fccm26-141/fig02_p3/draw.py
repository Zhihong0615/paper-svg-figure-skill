"""Draw the PeterPan metadata packet using editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000"}
FONTS = {"family": "Nimbus Roman", "variable": 45.0, "index": 25.25, "number": 45.0,
         "zero_family": "Liberation Serif", "zero": 44.75}
LAYOUT = {
    "canvas": (873, 144),
    "frame": (22.03, 21.67, 851.68, 122.2),
    "radius": 15.1,
    "stroke": 2.53,
    "dividers": (116.09, 223.17, 323.73, 424.29, 648.03, 748.61),
    "numerator_y": 61.0,
    "denominator_y": 111.0,
    "rule_width": 75.42,
    "dots": (482.12, 542.48, 600.30),
    "dot_y": 71.97,
    "dot_radius": 13.84,
    "zero_centers": (699.94, 800.44),
    "zero_baseline": 85.75,
}

# Index, divisor, variable x, index x, fraction-rule center, divisor center.
FRACTIONS = (
    ("row", 16, 35.25, 68.0, (69.82, 71.53), 71.0),
    ("col", 16, 137.75, 170.25, (170.35, 71.92), 169.0),
    ("row", 32, 239.25, 271.5, (275.94, 71.92), 274.25),
    ("col", 32, 341.25, 374.25, (374.00, 71.53), 372.5),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
            stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])


def label(parent, value, x, y, style, anchor="start"):
    element(parent, "text", x=x, y=y, font_size=FONTS[style],
            text_anchor=anchor).text = str(value)


def draw_frame(parent):
    left, top, right, bottom = LAYOUT["frame"]
    frame = group(parent, "packet-frame")
    element(frame, "rect", x=left, y=top, width=right-left, height=bottom-top,
            rx=LAYOUT["radius"], fill="none", stroke=PALETTE["ink"],
            stroke_width=LAYOUT["stroke"])
    for x in LAYOUT["dividers"]:
        line(frame, x, top, x, bottom)


def draw_fraction(parent, index, divisor, variable_x, index_x, rule_center, number_x):
    field = group(parent, f"field-{index}-over-{divisor}")
    label(field, "N", variable_x, LAYOUT["numerator_y"], "variable")
    label(field, index, index_x, LAYOUT["numerator_y"], "index")
    x, y = rule_center
    half = LAYOUT["rule_width"] / 2
    line(field, x-half, y, x+half, y)
    label(field, divisor, number_x, LAYOUT["denominator_y"], "number", "middle")


def generate():
    width, height = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                     height=str(height), viewBox=f"0 0 {width} {height}")
    element(svg, "title").text = "PeterPan metadata packet"
    element(svg, "rect", id="background", width=width, height=height, fill=PALETTE["paper"])
    packet = element(svg, "g", id="packet", fill=PALETTE["ink"], font_family=FONTS["family"])
    draw_frame(packet)
    for fraction in FRACTIONS:
        draw_fraction(packet, *fraction)
    omitted = group(packet, "omitted-fields")
    for x in LAYOUT["dots"]:
        element(omitted, "circle", cx=x, cy=LAYOUT["dot_y"], r=LAYOUT["dot_radius"])
    zeros = element(packet, "g", id="zero-fields", font_family=FONTS["zero_family"])
    for x in LAYOUT["zero_centers"]:
        label(zeros, 0, x, LAYOUT["zero_baseline"], "zero", "middle")
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    generate()
