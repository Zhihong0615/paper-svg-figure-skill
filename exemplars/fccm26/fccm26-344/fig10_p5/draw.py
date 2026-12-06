"""Generate the editable vector version of the NetCilk remote notifier diagram."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "notifier": "#dae8fb",
    "highlight": "#a5bbd9", "input": "#b75350", "local": "#d79a00",
    "receive": "#82b266", "send": "#9573a5",
}
FONTS = {"family": "Liberation Sans", "large": 23.3, "normal": 19.4, "small": 17.5}
LAYOUT = {
    "canvas": (916, 554), "outline": 3.88,
    "notifier": (24.7, 22.65, 750.7, 202.7),
    "highlight": (322.75, 22.5, 588, 202.7),
}
# Rectangle centerline edges, followed by the text styling and line baselines.
NODES = [
    ("notifier-network", (51.65, 83.8, 303.3, 169.2), "normal", 177.55,
     [("Argument Notifier Network", 135.1)]),
    ("remote-server", (349.8, 79.95, 562.75, 170.95), "large", 456.35,
     [("Remote Notifier", 119.15), ("Server", 147.95)]),
    ("local-server", (613.17, 81.9, 712.89, 167.25), "normal", 663.45,
     [("Argument", 106.1), ("Notifier", 133.15), ("Server", 162)]),
    ("upper-pe", (206.53, 245, 306.23, 330.4), "normal", 256.95,
     [("Task", 282), ("PE", 310.7)]),
    ("lower-pe", (64.47, 322.67, 164.18, 408.02), "small", 115.7,
     [("Task", 359.05), ("PE", 387.75)]),
    ("memory", (784.35, 22.67, 893.83, 388.47), "normal", 838.65,
     [("Memory", 201), ("Hierarchy", 230)]),
    ("ethernet", (22.72, 454.94, 893.83, 531.47), "large", 458.25,
     [("Ethernet Star Network", 501.05)]),
]
# Connection endpoints are arrow tips. The final flag adds a head at the source.
LINKS = [
    ("lower-address", (114.2, 322), (114.75, 169.2), "ink", False),
    ("upper-address", (256.4, 245), (256.4, 169.2), "ink", False),
    ("upper-value", (306.3, 287.8), (784.3, 287.8), "ink", True),
    ("lower-value", (164.2, 365.25), (784.3, 365.25), "ink", True),
    ("local-memory", (712.9, 124.65), (784.35, 124.65), "ink", True),
    ("memory-ethernet", (839.1, 388.45), (839.1, 455), "ink", True),
    ("incoming-address", (303.3, 127.5), (349.8, 126.7), "input", False),
    ("local-delivery", (562.75, 126.2), (613.17, 126.05), "local", False),
    ("remote-receive", (403.1, 454.9), (403.9, 172), "receive", False),
    ("remote-send", (510.4, 171), (509.5, 455.8), "send", False),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def rect(parent, edges, color, **style):
    x, y, right, bottom = edges
    return element(parent, "rect", x=x, y=y, width=right-x, height=bottom-y,
                   fill=PALETTE[color], **style)


def label(parent, x, baseline, value, size, bold=False):
    element(parent, "text", x=x, y=baseline, text_anchor="middle",
            font_family=FONTS["family"], font_size=FONTS[size],
            font_weight="bold" if bold else "normal").text = value


def arrow(parent, name, start, end, color, both):
    group = element(parent, "g", id=name)
    dx, dy = end[0]-start[0], end[1]-start[1]
    length = hypot(dx, dy)
    ux, uy = dx/length, dy/length
    head, half, stroke = (21.7, 10.85, 3.88) if color == "ink" else (26.7, 13.4, 5.82)
    fill = PALETTE[color]

    def head_at(tip, direction):
        x, y = tip
        bx, by = x-direction*ux*head, y-direction*uy*head
        points = [(x, y), (bx-uy*half, by+ux*half), (bx+uy*half, by-ux*half)]
        element(group, "polygon", points=" ".join(f"{a:.3f},{b:.3f}" for a, b in points), fill=fill)

    inset = head-0.5
    element(group, "line", x1=start[0]+ux*inset*both, y1=start[1]+uy*inset*both,
            x2=end[0]-ux*inset, y2=end[1]-uy*inset, stroke=fill, stroke_width=stroke)
    head_at(end, 1)
    if both:
        head_at(start, -1)


def build():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "Remote notifier server inside the HardCilk argument notifier"
    background = element(svg, "g", id="subsystems")
    rect(background, (0, 0, w, h), "paper")
    for region in ("notifier", "highlight"):
        rect(background, LAYOUT[region], region)
    links = element(svg, "g", id="connections")
    for link in LINKS:
        arrow(links, *link)
    for name, bounds, size, center, lines in NODES:
        group = element(svg, "g", id=name)
        rect(group, bounds, "paper", stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])
        for value, baseline in lines:
            label(group, center, baseline, value, size, name == "memory")
    captions = element(svg, "g", id="annotations")
    for x, y, value in [(169, 59, "Argument Notifier"), (190.15, 195, "Argument"),
                        (190.15, 224.15, "Address"), (621.85, 334, "Argument Value")]:
        label(captions, x, y, value, "large")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    build()
