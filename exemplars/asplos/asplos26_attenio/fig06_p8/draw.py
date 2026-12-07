"""Draw the AttenIO architecture overview in the coordinate space of Figure 6."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "label": "#343441",
    "memory": "#DDEAF7", "memory_edge": "#1E4E79",
    "cache": "#FFF2CC", "cache_edge": "#FFC000",
    "control": "#FBE5D6", "control_edge": "#ED7D31",
    "compute": "#D9D9D9", "compute_edge": "#7E7E7E",
}
FONTS = {"family": "Liberation Sans", "size": 31.65}
LAYOUT = {"width": 689, "height": 337, "wire": 4, "head_length": 12, "head_width": 12}

# Stroke centerline bounds, corner radius, stroke width, paint roles, labels.
# Label tuples hold text, baseline, optical centering offset, and type-size adjustment.
BLOCKS = {
    "off-chip-memory": ((21.98, 22.50, 666.54, 90.73), 11.4, 4,
                        ("memory", "memory_edge", "label"), [("Off-Chip Memory", 68.1, 0.15, 0)]),
    "on-chip-cache": ((21.98, 128.06, 444.60, 196.35), 11.4, 4,
                      ("cache", "cache_edge", "label"), [("On-Chip Cache", 174.1, -0.30, 0)]),
    "controller": ((499.41, 128.06, 666.76, 196.35), 11.4, 4,
                   ("control", "control_edge", "ink"), [("Controller", 174.1, -0.05, -0.05)]),
    "kv-buffer": ((21.98, 234.93, 145.88, 314.60), 13.3, 4,
                  ("paper", "ink", "label"), [("KV", 266.45, 0, 0.10), ("Buffer", 305, -0.15, 0.20)]),
    "pe-array": ((201.96, 234.88, 441.00, 314.60), 0, 3.2,
                 ("compute", "compute_edge", "ink"), [("PE Array", 285.9, 0.25, 0.75)]),
    "exp-unit": ((499.18, 234.88, 666.44, 314.60), 0, 3.2,
                 ("compute", "compute_edge", "ink"), [("EXP Unit", 285.6, 0.10, 0.35)]),
}

# Each route runs from source to destination. True adds a return arrowhead.
LINKS = {
    "memory-cache": ([(335.1, 88.15), (335.1, 128.3)], True),
    "cache-array": ([(335.2, 194.9), (335.2, 234.95)], True),
    "cache-buffer": ([(81.4, 195.0), (81.4, 235.0)], False),
    "buffer-array": ([(146, 274.8), (203.1, 274.8)], False),
    "controller-cache": ([(500.2, 152.5), (442.3, 153.2)], False),
    "controller-array": ([(500.2, 170.86), (470.9, 170.86),
                          (470.9, 262.0), (442.6, 262.0)], False),
    "array-exp": ([(442.5, 288.65), (499.8, 288.65)], True),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def draw_block(parent, name, bounds, radius, width, roles, labels):
    group = element(parent, "g", id=name)
    left, top, right, bottom = bounds
    fill, edge, ink = (PALETTE[r] for r in roles)
    element(group, "rect", x=left, y=top, width=right-left, height=bottom-top,
            rx=radius, fill=fill, stroke=edge, stroke_width=width)
    for label, baseline, dx, size_adjust in labels:
        element(group, "text", x=(left+right)/2 + dx, y=baseline, fill=ink,
                text_anchor="middle", font_family=FONTS["family"],
                font_size=FONTS["size"] + size_adjust).text = label


def draw_link(parent, name, route, bidirectional):
    group = element(parent, "g", id=name)
    shaft = route.copy()
    ends = [-1, 0] if bidirectional else [-1]
    for end in ends:
        x, y = route[end]
        nx, ny = route[1 if end == 0 else -2]
        dx, dy = nx-x, ny-y
        norm = (dx*dx + dy*dy)**0.5
        ux, uy = dx/norm, dy/norm
        bx, by = x + ux*LAYOUT["head_length"], y + uy*LAYOUT["head_length"]
        half = LAYOUT["head_width"]/2
        element(group, "polygon", points=f"{x},{y} {bx-uy*half},{by+ux*half} {bx+uy*half},{by-ux*half}")
        shaft[end] = bx-ux, by-uy
    element(group, "polyline", points=" ".join(f"{x},{y}" for x, y in shaft),
            fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["wire"])


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                     height=str(height), viewBox=f"0 0 {width} {height}")
    element(svg, "title").text = "Overview of AttenIO"
    element(svg, "rect", width=width, height=height, fill=PALETTE["paper"])
    blocks = element(svg, "g", id="components")
    for name, spec in BLOCKS.items():
        draw_block(blocks, name, *spec)
    links = element(svg, "g", id="connections", fill=PALETTE["ink"])
    for name, spec in LINKS.items():
        draw_link(links, name, *spec)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
