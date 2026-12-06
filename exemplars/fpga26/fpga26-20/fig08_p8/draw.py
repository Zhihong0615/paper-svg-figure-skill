"""Build the TeLLMe decoding-attention schematic using editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "frame": "#36383c",
    "port": "#ccdba6", "query": "#a1b66b", "key": "#ffccff",
    "value": "#00cccc", "axi": "#647586", "axi_frame": "#314253", "first": "#d5e7d4",
    "second": "#ffe6cc", "remaining": "#ededed", "mac": "#f19c99",
    "stream": "#d4e1f5", "sum": "#d6b15c", "sum_frame": "#3a5331",
}
FONTS = {"labels": "Liberation Sans", "margin": "Liberation Serif"}
LAYOUT = {
    "canvas": (1137, 431), "stroke": 1.55, "cell_height": 30.8,
    "input_port": (21.3, 164.5, 69.3, 215.8),
    "query": (113.7, 199.2, 46.3, 146.4),
    "key_cache": (277.9, 234.2, 394.8), "value_cache": (795.5, 209.6, 900.3),
    "key_mac": (261.7, 272.5), "value_mac": (797.1, 264.8),
    "scores": (455.1, 741.6), "stream_start": (556.7, 280.1),
    "softmax": (356.6, 344.8, 258.8, 46.2),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def box(parent, x, y, w, h, color, border="ink", radius=0, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, rx=radius,
                   fill=PALETTE[color], stroke=PALETTE[border],
                   stroke_width=LAYOUT["stroke"], **attrs)


def label(parent, x, baseline, value, size=18.5, bold=False, **attrs):
    node = element(parent, "text", x=x, y=baseline, font_family=FONTS["labels"],
                   font_size=size, text_anchor="middle",
                   font_weight="bold" if bold else "normal", **attrs)
    node.text = value
    return node


def wire(parent, points, arrow=True):
    attrs = {"marker_end": "url(#arrow)"} if arrow else {}
    element(parent, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
            fill="none", stroke=PALETTE["ink"], stroke_width=1.55, **attrs)


def head_row(parent, x, y, tail_width, prefix="Head", label_baseline=21):
    for i, (color, width) in enumerate(zip(("first", "second", "remaining"),
                                           (77, 77, tail_width))):
        box(parent, x, y, width, LAYOUT["cell_height"], color,
            border="frame" if i == 2 else "ink")
        if i < 2:
            label(parent, x + width / 2 - 1.9, y + label_baseline, f"{prefix} {i+1}")
        x += width


def cache(parent, kind, title, tail_width):
    x, width, center = LAYOUT[kind + "_cache"]
    g = group(parent, kind + "-cache")
    bus = group(g, kind + "-axi", transform=f"translate({center} 0)")
    element(bus, "polygon", points="-23.2,172.3 23.2,172.3 23.2,186 46,186 0,202.2 -46,186 -23.2,186",
            fill=PALETTE["axi"], stroke=PALETTE["axi_frame"], stroke_width=1.55)
    label(bus, -1.1, 195 if kind == "key" else 192.6, "AXI", 17, True, fill=PALETTE["paper"])
    box(g, x, 141.5, width, 30.8, kind, radius=4.4)
    label(g, center - .6, 162, title, bold=True)
    head_row(g, x, 203.1, tail_width)


def input_stage(root):
    g = group(root, "query-input")
    box(g, *LAYOUT["input_port"], "port", border="frame", radius=10.4)
    port = group(g, "port-label", transform="translate(55.6 271.2) rotate(-90)")
    line = label(port, 0, -4.6, "", 21.6)
    element(line, "tspan", font_weight="bold").text = "QUERY"
    element(line, "tspan").text = " INPUT"
    label(port, 0, 21.2, "ADDRESS PORT", 21.6)
    box(g, *LAYOUT["query"], "query")
    label(g, 0, 0, "Query", 28, True, transform="translate(145.2 271.4) rotate(-90)")
    heads = group(g, "query-heads", transform="translate(217.6 156.9) rotate(90)")
    head_row(heads, 0, 0, 77.2, label_baseline=22.7)


def mac(root, kind):
    g = group(root, kind + "-multiply-accumulate")
    x, y = LAYOUT[kind + "_mac"]
    box(g, x, y, 109.3, 61.5, "mac")
    for offset, title in [(25.7, "Head-wise"), (48.7, "MAC")]:
        label(g, x + (52.6 if title == "Head-wise" else 54.65), y + offset, title)


def score_buffers(root):
    g = group(root, "score-buffers")
    for x in LAYOUT["scores"]:
        for i, color in enumerate(["first", "second"]):
            box(g, x, 280.1 + 30.8*i, 30.7, 30.8, color)
    label(g, 472, 255.1, "New Score", 15.4)
    x, y = LAYOUT["stream_start"]
    for i in range(4):
        box(g, x + 15.4*i, y, 15.4, 30.8, "stream")
    for baseline, title in [(247, "Atten. Score"), (269, "Stream")]:
        label(g, x + 30.8, baseline, title, 15.4, True, font_style="italic")
    label(g, 678.2, 301, "Projection", 13.85)


def online_softmax(root):
    g = group(root, "online-softmax")
    box(g, *LAYOUT["softmax"], "paper", radius=7, stroke_dasharray="4.8 4.4",
        fill_opacity=0)
    box(g, 441.1, 352.5, 46.1, 30.8, "remaining", border="frame")
    label(g, 464.1, 373.2, "max", bold=True)
    box(g, 564.4, 352.5, 46.2, 30.8, "sum", border="sum_frame")
    label(g, 587.5, 376.9, "Σ", 24.6)
    for x, y in [(382.2, 374.9), (525.8, 373.1)]:
        label(g, x, y, "Update", 13.85)
    label(g, 667.5, 363.1, "After traversing", 13.85)
    label(g, 669, 383.8, "one token", 13.85)
    label(g, 460.8, 410.2, "Online Softmax")


def connections(root):
    g = group(root, "dataflow")
    for points in [
        [(90.6,272.4),(113.7,272.4)], [(160,272.4),(186.8,272.4)],
        [(217.6,272.4),(233.1,272.4),(233.1,303.2),(261.7,303.2)],
        [(316.4,234),(316.4,272.5)], [(371,295.5),(453.9,295.5)],
        [(487.4,295.5),(556.7,295.5)], [(709.8,295.5),(741.6,295.5)],
        [(772.4,295.5),(797.1,295.5)], [(834,234),(834,264.8)],
        [(834,326.3),(834,360.2)], [(405.3,368),(441.1,368)],
        [(548.4,368),(564.4,368)],
    ]:
        wire(g, points)
    for points in [[(618.3,294.8),(646.7,294.8)], [(316.4,334),(316.4,368),(359.3,368)],
                   [(487.2,368),(503.4,368)], [(610.6,368),(718.5,368),(718.5,295.5)]]:
        wire(g, points, False)


def crop_margins(root, defs):
    """Retain the visible slivers of adjacent typesetting in the reference crop."""
    clip = element(defs, "clipPath", id="page-crop")
    element(clip, "rect", x=20, y=20, width=1097, height=391)
    g = group(root, "page-text-fragments", clip_path="url(#page-crop)",
              font_family=FONTS["margin"])
    for x, baseline, glyph in [(65.4, 17.8, "g"), (240.4, 17.8, "g"),
                               (800.7, 17.7, "p"), (855, 17.6, "("),
                               (887.8, 22.2, "PE"), (973, 17.6, ")")]:
        element(g, "text", x=x, y=baseline, font_weight="bold",
                font_size=24 if glyph == "PE" else 33).text = glyph
    for x, baseline, initial in [(1111.6, 64.1, "h"), (1112.5, 109.4, "i"),
                                 (1110.4, 155.4, "V"), (1112.7, 200.8, "s"),
                                 (1112.6, 246.2, "l"), (1112.6, 292.1, "s"),
                                 (1112.4, 338, "a"), (1112.4, 383.1, "m")]:
        element(g, "text", x=x, y=baseline, font_size=37.3).text = initial


def build():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    defs = element(root, "defs")
    marker = element(defs, "marker", id="arrow", markerWidth=15, markerHeight=15,
                     refX=14.5, refY=7.5, orient="auto", markerUnits="userSpaceOnUse")
    element(marker, "path", d="M0 0.4 L14.5 7.5 L0 14.6 L4.5 7.5 Z")
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    crop_margins(root, defs)
    connections(root)
    input_stage(root)
    cache(root, "key", "K Cache", 77)
    cache(root, "value", "V Cache", 55.6)
    for kind in ["key", "value"]:
        mac(root, kind)
    score_buffers(root)
    online_softmax(root)
    head_row(group(root, "decoded-output"), 795.5, 360.2, 55.6, "Out")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    build()
