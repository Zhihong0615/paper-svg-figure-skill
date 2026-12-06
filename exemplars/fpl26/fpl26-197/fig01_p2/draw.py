"""Editable vector reconstruction of the cross-region RDMA example."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "packet": "#156082",
    "outline": "#042433", "upper": "#F2AA84", "middle": "#4EA72E",
    "lower": "#7030A0", "failure": "#FF0000",
}
FONTS = {"label": "Lato", "number": "Lato"}
LAYOUT = {
    "canvas": (936, 314), "flow_y": 155.45, "tube_rx": 14.35, "tube_ry": 18.8,
    "tube_span": 56.7, "packet_size": (37, 22.3), "route_width": 5,
    "servers": [(68.9, 119.7, 1), (775.25, 118.7, 1.017)],
    "labels": [("Regional DC 1", 18, 99, 29, "region"),
               ("Regional DC 2", 738, 90, 29, "region"),
               ("RDMA Flow", 179, 207, 22, "flow")],
    "packets": [(328, 102.2, -74, "1"), (370.4, 154.4, 0, "8"),
                (416.1, 154.6, 0, "5"), (461.4, 155, 0, "2"),
                (351.9, 248.5, 44.5, "6"), (399.4, 276, 19.3, "3")],
    "failures": [(458.5, 39), (414.7, 154)],
}
# Optical spacing in local coordinates, including the space characters.
LABEL_POSITIONS = {
    "region": "0 18 30.5 44.8 52 68 83 96 103 110 134 155 163",
    "flow": "0 14.3 32 50 65 72 83 88 100",
}
ROUTES = {
    "upper": "M294 155.4 C312.5 155.4 323.2 137.5 327.6 102.4 C332.5 75.5 345.5 61 358 61 "
             "C389 61 416 55.6 416 49.5 S444 37.8 474 37.8 "
             "C533 37.8 600.7 64.5 600.7 97 C600.7 128.8 611.2 155.4 623 155.4",
    "middle": "M294 155.1 H623",
    "lower": "M294 155.5 C315 155.5 332 187.5 332 217.8 "
             "C332 250.6 378 280.3 424 280.3 C451.5 280.3 473.6 269.9 473.6 258 "
             "C473.6 246.5 499 236.2 522.3 236.2 C548 236.2 571.6 215 571.6 196 "
             "C571.6 175.6 596.8 155.5 622 155.5",
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def rect(parent, x, y, w, h, **attrs):
    return node(parent, "rect", x=x, y=y, width=w, height=h, **attrs)


def server(parent, idx, x, y, scale):
    rack = group(parent, f"datacenter-{idx}", transform=f"translate({x} {y}) scale({scale} 1)")
    rack.set("filter", "url(#icon-softness)")
    for row in range(3):
        top = row * 21.3
        rect(rack, 0, top, 68, 17.3, rx=3.6)
        for led in range(3):
            node(rack, "circle", cx=10.8 + led * 10.65, cy=top + 8.6, r=2.05, fill=PALETTE['paper'])
    rect(rack, 31, 59.7, 6.1, 8.7)
    for left, width in [(-4.2, 30.9), (31, 6.1), (41.5, 30.9)]:
        rect(rack, left, 72.5, width, 6.5)


def terminal(parent, name, x, end):
    """Horizontal elliptical cylinder with the exposed end facing the server."""
    y, rx, ry = (LAYOUT[k] for k in ('flow_y', 'tube_rx', 'tube_ry'))
    span = LAYOUT['tube_span']
    tube = group(parent, name, fill=PALETTE['paper'], stroke=PALETTE['outline'], stroke_width=2.5)
    node(tube, "path", d=f"M{x} {y-ry} h{span} a{rx} {ry} 0 0 1 0 {2*ry} h{-span} a{rx} {ry} 0 0 1 0 {-2*ry} Z")
    node(tube, "ellipse", cx=x + end * span, cy=y, rx=rx, ry=ry)


def packet(parent, i, x, y, angle, value):
    box = group(parent, f"packet-{i}", transform=f"translate({x} {y}) rotate({angle})")
    w, h = LAYOUT['packet_size']
    rect(box, -w/2, -h/2, w, h, fill=PALETTE['packet'], stroke=PALETTE['outline'], stroke_width=2.7)
    if value == "1":
        # The original uses a single stem for the numeral one.
        rect(box, -1.45, -10, 2.9, 20, fill=PALETTE['paper'])
    else:
        node(box, "text", x=0, y=10, text_anchor="middle", font_family=FONTS['number'],
             font_size=27.6, fill=PALETTE['paper']).text = value


def draw():
    w, h = LAYOUT['canvas']
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    defs = node(svg, "defs")
    softness = node(defs, "filter", id="icon-softness", color_interpolation_filters="sRGB")
    node(softness, "feGaussianBlur", stdDeviation=0.33)
    rect(svg, 0, 0, w, h, fill=PALETTE['paper'])
    routes = group(svg, "wan-paths", fill="none", stroke_width=LAYOUT['route_width'])
    for name, data in ROUTES.items():
        node(routes, "path", id=f"path-{name}", d=data, stroke=PALETTE[name])
    access = group(svg, "regional-connections", fill=PALETTE['packet'])
    terminal(access, "left-terminal", 223.6, 0)
    terminal(access, "right-terminal", 636.6, 1)
    rect(access, 158, 150, 66, 10.05)
    rect(access, 692.7, 150, 66.2, 10.05)
    for i, server_spec in enumerate(LAYOUT['servers'], 1):
        server(svg, i, *server_spec)
    traffic = group(svg, "traffic")
    for i, spec in enumerate(LAYOUT['packets'], 1):
        packet(traffic, i, *spec)
    failures = group(svg, "failures", stroke=PALETTE['failure'], stroke_width=6.4)
    for x, y in LAYOUT['failures']:
        node(failures, "path", transform=f"translate({x} {y})", d="M-15.5 -16 L15.5 16 M-15.5 16 L15.5 -16")
    labels = group(svg, "labels", font_family=FONTS['label'], fill=PALETTE['ink'])
    for value, x, y, size, spacing in LAYOUT['labels']:
        caption = group(labels, f"label-{value.lower().replace(' ', '-')}", transform=f"translate({x} {y})")
        label = node(caption, "text", x=LABEL_POSITIONS[spacing], font_size=size)
        label.text = value
        if value == "Regional DC 1":
            # The source uses the same straight-stem numeral as the upper packet.
            caption.set("aria-label", value)
            label.text = value[:-1].rstrip()
            rect(caption, 169.05, -20.9, 2.85, 20.9)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
