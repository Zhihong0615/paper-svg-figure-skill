"""Draw Pimba Figure 11. All dimensions are in pixels at the reference scale."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "ACT4": "#68A268",
    "REG_WRITE": "#CFEBCF", "COMP": "#9FADD2", "PRECHARGES": "#BB9674",
    "RESULT_READ": "#ECDED0",
}
FONTS = {"label": "DejaVu Sans", "size": 23.7, "subscript": 16.2}
LAYOUT = {
    "size": (1019, 309), "stroke": 3.02, "dash": 12.077,
    "legend": (111.43, 21.93, 822.83, 36.36),
    "command_y": 113.32, "height": 36.25, "bevel": 5.58,
    "data_y": 166.84, "pim_y": 220.32, "axis_y": 277.76,
}
# Slot boundaries allow for the slightly longer gap before the second activation.
SLOT_WIDTH = 42.29
ACTIVATION_GAP = 2.98
BOUNDARIES = tuple(124.16 + i*SLOT_WIDTH + (ACTIVATION_GAP if i >= 6 else 0)
                   for i in range(20))
COMMANDS = ("ACT4", "REG_WRITE", None, "REG_WRITE", None,
            "ACT4", "REG_WRITE", None, "REG_WRITE", None,
            "COMP", None, "COMP", None, "PRECHARGES", "RESULT_READ",
            None, "RESULT_READ", None)
# (resource, first slot, exclusive end slot, operation)
INTERVALS = [("data", 1, 5, "REG_WRITE"), ("data", 6, 10, "REG_WRITE"),
             ("pim", 10, 14, "COMP"), ("data", 15, 19, "RESULT_READ")]
# (operation, swatch x, text x, text advance)
LEGEND = [("ACT4", 121.44, 156.65, 57.2), ("REG_WRITE", 228.38, 265.7, 132.7),
          ("COMP", 414.62, 452.6, 64.1), ("PRECHARGES", 532.05, 569.3, 145.2),
          ("RESULT_READ", 731.0, 770.7, 155.2)]
TIMINGS = [(167.12, 379.89, "FAW", 251.6), (423.7, 506.75, "CCD_L", 438.4),
           (592.8, 675.8, "CCD_L", 608.5), (804.4, 887.45, "CCD_L", 819.7)]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def outline(fill, dashed=False):
    attrs = dict(fill=PALETTE[fill], stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"],
                 stroke_linejoin="round", stroke_linecap="round")
    if dashed:
        attrs["stroke_dasharray"] = LAYOUT["dash"]
    return attrs


def box(parent, x, y, w, h, fill, dashed=False):
    return node(parent, "rect", x=x, y=y, width=w, height=h, **outline(fill, dashed))


def polygon(parent, points, **attrs):
    return node(parent, "polygon", points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points), **attrs)


def token(parent, left, right, top, height, bevel, operation):
    mid, bottom = top + height / 2, top + height
    polygon(parent, [(left + bevel, top), (right - bevel, top), (right, mid),
                     (right - bevel, bottom), (left + bevel, bottom), (left, mid)],
            **outline(operation or "paper", operation is None))


def label(parent, text, x, y, width, size=None):
    node(parent, "text", x=x, y=y, font_family=FONTS["label"], font_size=size or FONTS["size"],
         textLength=width, lengthAdjust="spacingAndGlyphs").text = text


def arrow(parent, start, end, y, double=False):
    head, rise = 12.2, 4.7
    node(parent, "line", x1=start + (head if double else 0), y1=y, x2=end-head+0.5, y2=y,
         stroke=PALETTE["ink"], stroke_width=2.26, stroke_linecap="round")
    for tip, base in [(end, end-head)] + ([(start, start+head)] if double else []):
        polygon(parent, [(tip, y), (base, y-rise), (base, y+rise)], fill=PALETTE["ink"])


def draw():
    w, h = LAYOUT["size"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    node(svg, "title").text = "Pimba command scheduling"
    node(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    legend = group(svg, "legend")
    box(legend, *LAYOUT["legend"], "paper")
    for op, left, tx, width in LEGEND:
        item = group(legend, "key-" + op.lower())
        token(item, left, left+28.85, 29.46, 21.68, 3.65, op)
        label(item, op, tx, 49.9, width)
    timing = group(svg, "timing-constraints")
    for start, end, sub, tx in TIMINGS:
        arrow(timing, start, end, 101.2, True)
        label(timing, "t", tx, 85.3, 9.1)
        label(timing, sub, tx+8.2, 92.05, 33 if sub=="FAW" else 49, FONTS["subscript"])
    ca = group(svg, "command-address-bus")
    label(ca, "C/A Bus", 29.65, 140.9, 85.95)
    for i, op in enumerate(COMMANDS):
        left = BOUNDARIES[i] + (ACTIVATION_GAP if i == 5 else 0)
        token(ca, left, BOUNDARIES[i+1], LAYOUT["command_y"], LAYOUT["height"], LAYOUT["bevel"], op)
    for resource, name, tx, baseline, width in [
        ("data", "Data Bus", 18.2, 194.85, 96.4), ("pim", "PIM", 74.2, 247.9, 40.2)
    ]:
        lane = group(svg, resource)
        label(lane, name, tx, baseline, width)
        top = LAYOUT[resource+"_y"]
        box(lane, BOUNDARIES[0], top, BOUNDARIES[-1] - BOUNDARIES[0], LAYOUT["height"], "paper", True)
        for bus, first, end, op in INTERVALS:
            if bus == resource:
                box(lane, BOUNDARIES[first], top, BOUNDARIES[end]-BOUNDARIES[first],
                    LAYOUT["height"], op)
    axis = group(svg, "time-axis")
    arrow(axis, 126, 929.9, LAYOUT["axis_y"])
    label(axis, "Time", 946.3, 287.9, 53.7)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
