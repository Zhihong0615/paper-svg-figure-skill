"""Generate the SORCERI contraction unit as a standalone, editable SVG."""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "type": "#333333",
    "neutral": "#F5F5F5", "neutral_edge": "#666666",
    "pipeline": "#D5E7D4", "pipeline_edge": "#81B366",
    "buffer": "#F7CDCC", "buffer_edge": "#B8534F",
    "wire": "#4D4D4D", "switch": "#E6E6E6",
}
FONTS = {"family": "Liberation Sans", "heading": 28.6, "annotation": 26.4}
LAYOUT = {
    "canvas": (996, 325),
    # Each block specifies x, y, width, height, corner radius and color.
    "blocks": {
        "reduction": (140.7, 86.2, 154, 175.65, 23, "neutral"),
        "router": (360.3, 86.2, 220, 87.9, 13.2, "pipeline"),
        "loopback": (514.2, 215.8, 220, 87.85, 13.2, "pipeline"),
        "buffer": (334.1, 232.3, 109.9, 55, 8.2, "buffer"),
        "final": (734.2, 86.2, 197.9, 87.9, 13.2, "neutral"),
    },
    "input_lanes": (115.1, 151.7, 231.6),
    # Each path ends at the tip of an arrowhead.
    "routes": {
        "reduction-output": [(294.8, 107), (360.3, 107)],
        "completed-output": [(580.3, 107), (734.2, 107)],
        "operand-a": [(579, 151), (647.4, 151), (647.4, 215.8)],
        "operand-b": [(579, 129), (678.1, 129), (678.1, 215.8)],
        "buffer-return": [(334.1, 258.7), (315.5, 258.7), (315.5, 151), (360.3, 151)],
        "final-output": [(932.1, 129), (976, 129)],
    },
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def path(parent, data, color, width):
    return element(parent, "path", d=data, fill="none", stroke=PALETTE[color], stroke_width=width)


def arrow(parent, points, color="ink", thickness=3.3, head=(23.2, 15.6)):
    """Draw a routed shaft and a triangular head oriented to the final segment."""
    x, y = points[-1]
    dx, dy = x - points[-2][0], y - points[-2][1]
    length = math.hypot(dx, dy)
    u, v = dx / length, dy / length
    depth, width = head
    bx, by = x - depth * u, y - depth * v
    shaft = points[:-1] + [(bx + u, by + v)]
    path(parent, "M " + " L ".join(f"{a:g} {b:g}" for a, b in shaft), color, thickness)
    corners = [(x, y), (bx-v*width/2, by+u*width/2), (bx+v*width/2, by-u*width/2)]
    element(parent, "polygon", points=" ".join(f"{a:g},{b:g}" for a,b in corners), fill=PALETTE[color])


def label(parent, x, baseline, content, bold=False, color="ink", **attrs):
    element(parent, "text", x=x, y=baseline, text_anchor="middle",
            font_family=FONTS["family"], font_size=FONTS["heading" if bold else "annotation"],
            font_weight="bold" if bold else "normal", fill=PALETTE[color], **attrs).text = content


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "Streaming contraction unit architecture"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    blocks = {}
    for name, (x, y, bw, bh, r, color) in LAYOUT["blocks"].items():
        blocks[name] = group(svg, name)
        rect = element(blocks[name], "rect", x=x, y=y, width=bw, height=bh, rx=r,
                       fill=PALETTE[color], stroke=PALETTE[color+"_edge"], stroke_width=2.2)
        if name == "final":
            rect.set("stroke-dasharray", "6.6 6.6")

    inputs = group(svg, "parallel-inputs")
    for y in LAYOUT["input_lanes"]:
        arrow(inputs, [(73.7, y), (141, y)])
    for y in (172.9, 190.5, 208.1):
        element(inputs, "rect", x=95.7, y=y, width=4.4, height=4.4)
    path(inputs, "M74.7 108 H69.4 Q63.7 108 63.7 131 V154 Q63.7 174 58.7 174 H54.9 "
         "H58.7 Q63.7 174 63.7 193 V218 Q63.7 240 69.4 240 H74.7", "neutral_edge", 2.2)
    label(inputs, 0, 0, "Parallelization Factor", transform="translate(39.2 173) rotate(-90)")

    buses = group(svg, "datapath")
    for name, points in LAYOUT["routes"].items():
        arrow(group(buses, name), points)
    path(buses, "M444 258.7 H514", "ink", 3.3)

    router = blocks["router"]
    path(router, "M360.3 108 L489 121 M495.5 121.6 L564 128.2", "wire", 2.2)
    arrow(router, [(562,128.3), (580.3,129)], "wire", 2.2, (19,13.2))
    path(router, "M360.3 152 H404.6 V143.9 H423.8", "wire", 2.2)
    arrow(router, [(438,134.5), (492.2,134.5), (492.2,108), (580.3,108)], "wire", 2.2, (19,13.2))
    arrow(router, [(438,153.2), (492.2,153.2), (580.3,152.3)], "wire", 2.2, (19,13.2))
    element(router, "polygon", points="423.7,136 438,125 438,162.6 423.7,151.8",
            fill=PALETTE["switch"], stroke=PALETTE["wire"], stroke_width=2.2)
    headings = {
        "reduction": [(216.5, 149, "Reduction"), (216.3, 183.9, "Sum"), (216.9, 216.8, "(II=1)")],
        "router": [(469.3, 41.1, "Packet Router"), (469.3, 75.8, "(II=1)")],
        "loopback": [(623, 252, "Loopback Sum"), (623.4, 286.8, "(II=1)")],
        "final": [(832, 140, "Final Sum")],
    }
    for name, lines in headings.items():
        color = "type" if name in ("reduction", "final") else "ink"
        for x, y, content in lines:
            label(blocks[name], x, y, content, True, color)
    label(blocks["buffer"], 388, 267, "Line Buf")
    notes = group(svg, "packet-labels")
    for x, y, content in [(655.9,57.2,"completed or"), (656.1,90.2,"partial sums"),
                          (632,184.2,"a"), (693.3,184.2,"b"), (480.2,252.2,"a+b")]:
        label(notes, x, y, content)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
