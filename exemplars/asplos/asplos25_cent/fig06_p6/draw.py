"""Generate the CXL port block diagram using only editable SVG primitives."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "border": "#172B51", "ink": "#000000"}
FONTS = {"serif": "Liberation Serif", "roman": "Nimbus Roman", "label": 33, "queue": 30}
LAYOUT = {
    "canvas": (862, 577),
    "frame": (21.61, 86.11, 840.42, 490.4),
    "border": 2.75, "shaft": 2.75, "head_length": 11, "head_width": 11,
}
# Bounds are left, top, right, bottom. The last value is the label baseline.
BLOCKS = {
    "host-remote": ((93.5, 21.43, 780.48, 65.11), "Host / Remote PIM Device", 55),
    "local": ((208.5, 511.89, 665.5, 555.6), "Local PIM Device", 546),
    "tx": ((171.42, 105.82, 296.54, 145.4), "Tx", 137),
    "rx": ((572.61, 105.82, 698.46, 145.4), "Rx", 137),
    "pack": ((67.74, 175.33, 398.97, 219.04), "Flit Pack", 209),
    "unpack": ((468.46, 175.89, 803.8, 219.6), "Flit Unpack", 210),
    "prepare": ((70.16, 355, 398.97, 398.11), "Prepare Request", 388),
    "check": ((472.03, 353.79, 803.84, 397.5), "Integrity Check", 387),
    "data": ((134.84, 428.64, 333.65, 472.4), "Data", 462),
    "request": ((538.5, 428.64, 736.71, 472.4), "Request", 462),
}
# Each lane gives its two vertical borders and its two label lines.
LANES = {
    "transmit": [(42, 131.84, "L2R", "RWD"), (142.03, 231.29, "L2R", "NDR"),
                 (240.29, 330.1, "L2H", "NDR"), (339.65, 429.5, "L2H", "DRS")],
    "receive": [(446.87, 535.5, "R2L", "NDR"), (543.9, 632.54, "R2L", "RWD"),
                (640.9, 729.54, "H2L", "RWD"), (737.97, 826.57, "H2L", "Req")],
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def rectangle(parent, bounds):
    left, top, right, bottom = bounds
    element(parent, "rect", x=left, y=top, width=round(right-left, 2),
            height=round(bottom-top, 2), fill=PALETTE["paper"],
            stroke=PALETTE["border"], stroke_width=LAYOUT["border"])


# Optical alignment relative to each block center and nominal baseline.
# Entries specify font key, size in pixels, horizontal shift and baseline shift.
TYPE_SETTINGS = {
    "host-remote": ('serif', 33.0, -0.35, -0.1),
    "local": ('serif', 32.9, -0.35, -0.1),
    "tx": ('roman', 33.2, -0.5, 0.1),
    "rx": ('roman', 32.8, -0.25, -0.1),
    "pack": ('serif', 33.0, -0.25, -0.1),
    "unpack": ('serif', 33.0, -0.35, 0.1),
    "prepare": ('serif', 33.1, -0.6, 0.1),
    "check": ('roman', 33.0, -0.55, 0.0),
    "data": ('roman', 33.0, -0.25, 0.0),
    "request": ('roman', 33.5, -0.25, 0.1),
    "l2r-rwd": ('roman', 30.0, -1.5, 0.0),
    "l2r-rwd-2": ('roman', 29.4, -0.25, -0.25),
    "l2r-ndr": ('roman', 30.0, -0.5, 0.0),
    "l2r-ndr-2": ('roman', 30.1, -0.75, 0.1),
    "l2h-ndr": ('roman', 30.3, 2.15, 0.1),
    "l2h-ndr-2": ('roman', 30.4, 2.35, 0.05),
    "l2h-drs": ('roman', 30.1, 1.6, 0.1),
    "l2h-drs-2": ('roman', 30.3, 1.45, 0.1),
    "r2l-ndr": ('roman', 30.2, -1.65, 0.1),
    "r2l-ndr-2": ('roman', 30.0, -1.75, 0.05),
    "r2l-rwd": ('roman', 30.1, -1.25, 0.1),
    "r2l-rwd-2": ('roman', 30.0, -0.15, 0.1),
    "h2l-rwd": ('roman', 30.2, 0.0, 0.1),
    "h2l-rwd-2": ('roman', 30.5, 1.0, 0.35),
    "h2l-req": ('roman', 30.4, -1.2, -1.0),
    "h2l-req-2": ('roman', 31.1, -1.1, -0.65),
}


def label(parent, x, baseline, caption, size, row=0):
    key = parent.get("id") + ("-2" if row else "")
    family, size, dx, dy = TYPE_SETTINGS.get(key, ("serif", size, 0, 0))
    node = element(parent, "text", x=round(x+dx, 3), y=round(baseline+dy, 3), text_anchor="middle",
                   font_family=FONTS[family], font_size=size, fill=PALETTE["ink"])
    if caption.startswith(("Host", "Local")):
        # Emphasize the initials that define the queue direction abbreviations.
        chunks = [("H", "ost / "), ("R", "emote PIM Device")] if caption.startswith("Host") else [("L", "ocal PIM Device")]
        for initial, rest in chunks:
            span = element(node, "tspan", font_weight="bold")
            span.text, span.tail = initial, rest
    else:
        node.text = caption


def arrow(parent, start, end):
    x, y = start
    tx, ty = end
    length = hypot(tx-x, ty-y)
    ux, uy = (tx-x)/length, (ty-y)/length
    bx, by = tx-ux*LAYOUT["head_length"], ty-uy*LAYOUT["head_length"]
    r = LAYOUT["head_width"]/2
    element(parent, "line", x1=x, y1=y, x2=bx+ux, y2=by+uy,
            stroke=PALETTE["ink"], stroke_width=LAYOUT["shaft"])
    element(parent, "polygon", points=f"{tx},{ty} {bx-uy*r},{by+ux*r} {bx+uy*r},{by-ux*r}",
            fill=PALETTE["ink"])


def build():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "CXL Port Architecture"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    rectangle(element(svg, "g", id="port-enclosure"), LAYOUT["frame"])
    for key, (bounds, caption, base) in BLOCKS.items():
        group = element(svg, "g", id=key)
        rectangle(group, bounds)
        label(group, (bounds[0]+bounds[2])/2, base, caption, FONTS["label"])

    links = element(svg, "g", id="connections")
    for start, end in [
        ((234.25, 511), (234.25, 472.4)), ((234.25, 428.6), (234.25, 398.1)),
        ((233.45, 175.3), (234, 145.4)), ((233.85, 105.8), (233.85, 65.5)),
        ((635.5, 65.5), (635.5, 105.8)), ((635.5, 145.4), (636, 175.9)),
        ((637.95, 397.5), (637.6, 429)), ((637.6, 472.4), (637.6, 512.5)),
        ((472, 376), (399, 376.7)),
    ]:
        arrow(links, start, end)
    for side, lanes in LANES.items():
        bank = element(svg, "g", id=side+"-queues")
        tx = side == "transmit"
        top, bottom = (248.4, 327.45) if tx else (248.96, 328.04)
        for left, right, direction, kind in lanes:
            center = (left+right)/2
            group = element(bank, "g", id=(direction+"-"+kind).lower())
            rectangle(group, (left, top, right, bottom))
            for row, caption in enumerate((direction, kind)):
                label(group, center, 282+36*row, caption, FONTS["queue"], row)
            if tx:
                arrow(links, (center, top), (center, 219.65))
                arrow(links, (center, 355), (center, bottom))
            else:
                arrow(links, (center, 219.6), (center, top))
                outlet = 558.35 if (direction, kind) == ("R2L", "RWD") else center
                arrow(links, (outlet, bottom), (outlet, 353.79))
    ET.indent(svg)
    return ET.ElementTree(svg)


if __name__ == "__main__":
    build().write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
