"""Recreate the DCART architecture plate with editable SVG geometry and type."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "panel": "#F1F2F1",
    "prefix": "#CCC2D9", "dispatch": "#92CDDC", "worker": "#E4B8B5",
}
FONTS = {"family": "Liberation Serif", "heading_size": 24.1, "buffer_size": 24.2}
# Rectangles use (left, top, width, height, corner radius).
LAYOUT = {
    "canvas": (875, 354), "frame": (21.65, 21.87, 832.25, 246.86, 0),
    "prefix": (28.55, 31.03, 241.35, 70.64, 16),
    "dispatch": (282.3, 30.85, 116.95, 70.83, 12),
    "workers": [(428.6, 31.33), (442.35, 41.8), (449.15, 48.13)],
    "worker_size": (399.75, 52.35, 8.4),
    "control": (28.6, 135.54, 819.0, 40.26, 12.6),
    "memory": (31.88, 208.92, 812.1, 51.32, 12.0),
    "off_chip": (21.65, 298.26, 832.25, 34.25, 16),
    "buffers": [("Scan_buffer", 148.22, 290.2), ("Bucket_buffer", 310.88, 475.05),
                ("Shortcut_buffer", 495.72, 673.6), ("Tree_buffer", 694.3, 836.25)],
}
STROKE = 2.0


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, geometry, color, **style):
    x, y, w, h, r = geometry
    return element(parent, "rect", x=x, y=y, width=w, height=h, rx=r,
                   fill=PALETTE[color], stroke=PALETTE["ink"], stroke_width=STROKE,
                   stroke_linejoin="round", **style)


def label(parent, x, baseline, value, bold=True):
    element(parent, "text", x=x, y=baseline, text_anchor="middle",
            font_family=FONTS["family"], font_size=FONTS["heading_size" if bold else "buffer_size"],
            font_weight="bold" if bold else "normal").text = value


def connector(parent, x, y, end_x, end_y, two_way=False):
    attrs = {"marker_start": "url(#arrow)"} if two_way else {}
    element(parent, "line", x1=x, y1=y, x2=end_x, y2=end_y,
            stroke=PALETTE["ink"], stroke_width=1.8, marker_end="url(#arrow)", **attrs)


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    defs = element(svg, "defs")
    head = element(defs, "marker", id="arrow", markerUnits="userSpaceOnUse",
                   markerWidth=14, markerHeight=14, refX=13.5, refY=7,
                   orient="auto-start-reverse")
    element(head, "path", d="M0 0 L13.5 7 L0 14 Q4 7 0 0Z", fill=PALETTE["ink"])
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    box(group(svg, "chip-boundary"), LAYOUT["frame"], "paper")
    prefix = group(svg, "prefix-combining-unit")
    box(prefix, LAYOUT["prefix"], "prefix")
    label(prefix, 149.1, 60.05, "Prefix-based")
    label(prefix, 148.95, 85.1, "Combining Unit (PCU)")
    dispatch = group(svg, "dispatcher")
    box(dispatch, LAYOUT["dispatch"], "dispatch")
    label(dispatch, 340.75, 72.05, "Dispatcher")
    workers = group(svg, "shortcut-operating-units")
    for i, (x, y) in enumerate(LAYOUT["workers"]):
        unit = group(workers, f"sou-{i + 1}")
        box(unit, (x, y, *LAYOUT["worker_size"]), "worker")
    label(unit, 649.3, 82.05, "Shortcut-based Operating Unit (SOU)")
    fan = group(svg, "dispatch-connections")
    for (x, _), y in zip(LAYOUT["workers"], [44.6, 63.25, 76.1]):
        connector(fan, 399.4, y, x, y)
    for i in range(3):
        element(fan, "circle", cx=404.6+6*i, cy=56.4, r=1.35)
        element(fan, "circle", cx=433+5.1*i, cy=36.1+3*i, r=1.15)
    control = group(svg, "control-unit")
    box(control, LAYOUT["control"], "panel")
    label(control, 438.25, 163.1, "Control Unit")
    for x, top in [(148.9, 102.15), (340.35, 102.15), (649.45, 101.1)]:
        connector(control, x, top, x, 134.85, True)
    memory = group(svg, "on-chip-memory")
    box(memory, LAYOUT["memory"], "panel", stroke_dasharray="16.08 8.04",
        stroke_dashoffset=16.08)
    label(memory, 91.4, 229.05, "On-chip")
    label(memory, 91.2, 252.95, "Memory")
    for name, left, right in LAYOUT["buffers"]:
        buffer = group(memory, name.lower().replace("_", "-"))
        box(buffer, (left, 219.08, right-left, 34.35, 0), "paper")
        label(buffer, (left+right)/2, 244.05, name, bold=False)
    off_chip = group(svg, "off-chip-memory")
    box(off_chip, LAYOUT["off_chip"], "panel")
    label(off_chip, 437.85, 323.05, "Off-chip Memory")
    links = group(svg, "memory-connections")
    for upper, lower in [(176.55, 208.25), (261.0, 297.85)]:
        connector(links, 438.0, upper, 438.0, lower, True)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    draw()
