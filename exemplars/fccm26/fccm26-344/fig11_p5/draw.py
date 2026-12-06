"""Draw the NetCilk remote notifier server, using SVG coordinates in pixels."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "address": "#B75350",
    "outbound": "#9573A5", "inbound": "#82B266", "local": "#D79A00",
}
FONTS = {"family": "Liberation Sans", "size": 21.8}
LAYOUT = {"width": 864, "height": 378, "outline": 3.65}
BLOCKS = {
    "demux": [(300.9, 59.2), (391.7, 22.9), (391.7, 240.8), (300.9, 204.5)],
    "arbiter": [(538.8, 125.4), (629.65, 161.7), (629.65, 307.1), (538.8, 343.5)],
}
# Each terminal point is the arrow tip. Head dimensions are independent of the shaft.
ROUTES = [
    ("counter-address", "address", [(194.7,132.5), (302,132.5)], 6.1, 25.3, 25.4),
    ("address-upper-bits", "address", [(265.55,132.5),(265.55,259.95),(352.75,259.95),(352.75,223.5)], 5.45,25.3,25.4),
    ("remote-send", "outbound", [(392.5,78.25),(831.35,78.25),(831.35,344.9)], 5.45,25.4,25.4),
    ("local-address", "ink", [(391.7,186.45),(537.0,186.15)], 3.65,20.35,20.4),
    ("remote-receive", "inbound", [(264.55,357.4),(264.55,296.25),(538.0,296.25)], 5.45,25.4,25.4),
    ("local-delivery", "local", [(629.7,235.45),(793.3,235.5)], 5.45,25.4,25.4),
]
# Each line specifies its text, horizontal center, baseline, and weight.
LABELS = {
    "source": [("From Local",105.25,110,400), ("Argument Notifier",105.25,136,400), ("Network",105.25,163,400)],
    "address": [("Counter",234,92,400), ("Address",234,120,400)],
    "selector": [("Address",203.25,216,400), ("Upper Bits",203.25,243,700)],
    "stages": [("Demux",345.75,140,400), ("Arbiter",583.75,241,400)],
    "outbound": [("Counter Address",606.5,72,400), ("to Remote",606.5,100,700)],
    "inbound": [("Counter Address",414,288,400), ("from Remote",413.75,316,700)],
    "slave": [("Inter-FPGA",195.25,317.75,400), ("Slave",197.75,345,400)],
    "master": [("Inter-FPGA",764,307.75,400), ("Master",766.25,334,400)],
    "destination": [("To Local",722.75,190,400), ("Argument Server",722.75,218,400)],
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def points(coords):
    return " ".join(f"{x:.3f},{y:.3f}" for x,y in coords)


def arrow(parent, name, color, route, width, length, span):
    group = element(parent, "g", id=name, fill=PALETTE[color])
    x, y = route[-1]
    dx, dy = x-route[-2][0], y-route[-2][1]
    distance = hypot(dx,dy)
    ux, uy = dx/distance, dy/distance
    bx, by = x-length*ux, y-length*uy
    element(group, "polyline", points=points([*route[:-1], (bx+ux,by+uy)]),
            fill="none", stroke=PALETTE[color], stroke_width=width)
    element(group, "polygon", points=points([(x,y),(bx-uy*span/2,by+ux*span/2),
                                              (bx+uy*span/2,by-ux*span/2)]))


def build():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "Remote notifier server architecture"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    routes = element(svg, "g", id="routes")
    for route in ROUTES:
        arrow(routes, *route)
    blocks = element(svg, "g", id="logic-blocks", fill=PALETTE["paper"],
                     stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])
    for name, corners in BLOCKS.items():
        element(blocks, "polygon", id=name, points=points(corners))
    labels = element(svg, "g", id="labels", fill=PALETTE["ink"], text_anchor="middle",
                     font_family=FONTS["family"], font_size=FONTS["size"])
    for name, lines in LABELS.items():
        group = element(labels, "g", id=f"label-{name}")
        for content, x, y, weight in lines:
            element(group, "text", x=x, y=y, font_weight=weight).text = content
    return svg


if __name__ == "__main__":
    document = build()
    ET.indent(document)
    ET.ElementTree(document).write(Path(__file__).with_name("replica.svg"),
                                   encoding="utf-8", xml_declaration=True)
