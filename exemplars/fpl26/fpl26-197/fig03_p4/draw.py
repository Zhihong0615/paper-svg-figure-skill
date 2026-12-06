"""Generate the editable COMET receiver bitmap diagram using standard-library SVG."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", panel="#F2F2F2", outline="#042433", ink="#000000",
               cell="#D9D9D9", grid="#7E7E7E", reducible="#84E291",
               stripe="#45B1E0", arrival="#E97131", result="#4EA72E")
FONTS = {"label": "Lato", "emphasis": "DejaVu Sans"}
LAYOUT = dict(size=(932, 471), panel=(21.3, 24.5, 755.4, 357.6), radius=60,
              grid_x=259.45, columns=12, pitch=40.1, row_height=(39.25,39.20,39.05,39.2),
              row_tops=(92.6, 164.4, 235.4, 308.85), bases=(122, 193, 264, 338))
STRIPE = 10
BITS = ("0111", "0101", "0100", "0100")
PACKETS = ((11, 2, 783.3, 112.6, 131, 213.6), (11, 3, 784.3, 159.4, 179.3, 290.4))
NEXT_BASES = (14, 12, 12, 12)


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def rect(parent, x, y, w, h, fill, **attrs):
    return node(parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE.get(fill, fill), **attrs)


def label(parent, x, y, value, size=25, width=None, color="ink", bold=False, **attrs):
    if width:
        attrs.update(textLength=width, lengthAdjust="spacingAndGlyphs")
    item = node(parent, "text", x=x, y=y, font_family=FONTS["emphasis" if bold else "label"],
                font_size=size, font_weight=700 if bold else 400, fill=PALETTE[color], **attrs)
    item.text = str(value)


def line(parent, x1, y1, x2, y2, color, width):
    node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE[color], stroke_width=width)


def draw_row(parent, index, bits):
    row = group(parent, f"path-{index}")
    x, pitch = LAYOUT["grid_x"], LAYOUT["pitch"]
    y, base = LAYOUT["row_tops"][index], LAYOUT["bases"][index]
    w, h = pitch * LAYOUT["columns"], LAYOUT["row_height"][index]
    rect(row, x, y, w, h, "cell")
    # Only the contiguous received prefix following the completed stripe reduces.
    prefix = bits[1:].split("0", 1)[0]
    if prefix:
        rect(row, x+pitch, y, pitch*len(prefix), h, "reducible")
    for col in range(1, LAYOUT["columns"]):
        left = x + pitch * col + (0.6 if index == 0 else 0)
        line(row, left, y, left, y+h, "ink" if index == 0 and col == 2 else "grid", 2.2)
    rect(row, x, y, w, h, "none", stroke=PALETTE["ink"], stroke_width=2.4)
    for col, bit in enumerate(bits):
        cx = x + (col + 0.5) * pitch + (0.7 if index == 0 else 0.3)
        if bit == "1":
            top = base - 18 - int(index == 0 and col == 1)
            tint = "arrival" if (STRIPE+col, index) in {(packet[0], packet[1]) for packet in PACKETS} else "ink"
            # The source uses an unadorned vertical stem for each set bit.
            stem = rect(row, cx-1.2, top, 2.5, 18, tint)
            node(stem, "title").text = "1"
        else:
            label(row, cx-6.95, base, bit, 24.7, 14.0)
    baseline = base + (0, 0, 2, 1)[index]
    row_label = group(row, f"path-{index}-label")
    if index == 3:
        row_label.set("transform", "translate(1 0)")
    label(row_label, 27.3, baseline+0.4, "(eStripe", 24, 83)
    label(row_label, 115.7, baseline+2.4, "=", 35, 17.5)
    numeral(row_label, 139.3, baseline, STRIPE, step=13.1)
    label(row_label, 166, baseline+1.6, ")", 25.5, 7.6)
    label(row_label, 180.9, baseline, "Path", 24.5, 47.6)
    numeral(row_label, 235.4, baseline, index, step=13.2)


def numeral(parent, x, baseline, value, bold=False, color="ink", step=13.5, height=18):
    """Set tabular digits, including the source typeface's straight-sided one."""
    digits = group(parent, f"{parent.get('id')}-number-{int(x)}")
    node(digits, "title").text = str(value)
    for i, digit in enumerate(str(value)):
        left = x + i * step
        if digit == "1":
            thickness = 4.2 if bold else 2.5
            rect(digits, left+(step-thickness)/2, baseline-height, thickness, height, color)
        else:
            label(digits, left, baseline, digit, height*1.38, step, color, bold)


def draw_packets(parent):
    packets = group(parent, "packet-arrivals")
    for stripe, path, x, y, start, elbow in PACKETS:
        packet = group(packets, f"packet-to-path-{path}")
        dest = LAYOUT["grid_x"] + (stripe - STRIPE + 0.5) * LAYOUT["pitch"]
        tip = LAYOUT["row_tops"][path]
        node(packet, "path", d=f"M{x} {start} H757 V{elbow} H{dest} V{tip-11}",
             stroke=PALETTE["arrival"], stroke_width=4.45, fill="none")
        node(packet, "polygon", points=f"{dest-6.7},{tip-13.4} {dest+6.7},{tip-13.4} {dest},{tip}",
             fill=PALETTE["arrival"])
        rect(packet, x, y, 126, 37.6, "cell", stroke=PALETTE["grid"], stroke_width=2.2)
        label(packet, x+13.8, y+27.5, "Pkt", 21.6, 31.1)
        label(packet, x+51.7, y+29, "(", 22.6, 7.3)
        numeral(packet, x+59.5, y+27.5, stripe, step=11.5, height=16)
        label(packet, x+82, y+27.5, f", {path})", 21.8, 29.1)
    line(packets, 784, 203.3, 910.6, 203.3, "ink", 2.2)
    node(packets, "polygon", points="776.7,203.3 785.6,198.9 785.6,207.7")
    label(packets, 830.5, 230, "Rx", width=29.7)


def draw():
    w, h = LAYOUT["size"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    defs = node(svg, "defs")
    blur = node(defs, "filter", id="shadow")
    node(blur, "feGaussianBlur", stdDeviation=2.6)
    rect(svg, 0, 0, w, h, "paper")
    panel = group(svg, "receiver")
    rect(panel, *LAYOUT["panel"], "ink", rx=LAYOUT["radius"], opacity=.40,
         transform="translate(5.4 0)", filter="url(#shadow)")
    rect(panel, *LAYOUT["panel"], "panel", rx=LAYOUT["radius"], stroke=PALETTE["outline"], stroke_width=2.2)
    for i, bits in enumerate(BITS):
        draw_row(panel, i, bits)
    active = group(panel, "active-stripe")
    rect(active, 258.5, 73.8, 39.8, 292.8, "none", rx=6.3, stroke=PALETTE["stripe"], stroke_width=4.5)
    label(active, 230.9, 61.4, "Stripe", 23.8, 76.6, "stripe", True)
    numeral(active, 313.6, 61, STRIPE, True, "stripe", 15)
    legend = group(panel, "legend")
    rect(legend, 510.1, 36.1, 40.1, 39.3, "reducible", stroke=PALETTE["grid"], stroke_width=2.2)
    label(legend, 563.3, 65, "Reducible", 23.4, 104.1)
    label(legend, 673.3, 65, "bits", 23.4, 38.6)
    draw_packets(svg)
    result = group(svg, "reduction-result")
    # Word anchors preserve the wide spacing and tight numerals of the source.
    for x, width, word in [(134.5, 55.6, "Path"), (198, 14, "0"), (217.6, 16, "–"),
                           (239.7, 14, str(len(BITS)-1)), (261.5, 102, "eStripes"),
                           (368, 99, "become")]:
        label(result, x, 413.2, word, 23.4, width, "result", True)
    label(result, 473, 413.2, "{", 25, 13, "result", True)
    for i, value in enumerate(NEXT_BASES):
        suffix = "}" if i == len(NEXT_BASES)-1 else ","
        left = 484.5 + i*40.5
        numeral(result, left, 413.2, value, True, "result", 14.8)
        label(result, left+29.6, 413.2, suffix, 25, 6.4 if suffix == "," else 12, "result", True)
    for x, width, word in [(133.5, 58, "after"), (201, 139, "completing"),
                           (344.9, 76.6, "Stripe"),
                           (463.7, 19.3, "&"), (490.3, 118.4, "reduction")]:
        label(result, x, 444.3, word, 23.4, width, "result", True)
    numeral(result, 427.6, 444.3, STRIPE, True, "result", 15)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
