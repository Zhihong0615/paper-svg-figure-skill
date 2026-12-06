"""Draw the three bit-packing examples with editable SVG primitives."""
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "unused": "#cccccc",
    "mauve": "#c17ba0", "red": "#df000e", "blue": "#6d9eeb",
    "green": "#69a84f", "orange": "#ff9900",
}
FONTS = {"labels": "DejaVu Sans Mono", "widths": "Inter", "numerals": "Inter"}
LAYOUT = {
    "width": 838, "height": 667, "pitch": 27.98, "last_bit": 731.55,
    "bit_radius": 12.55, "outline": 2.25, "unused_radius": 11.38,
    "frame": (21.97, 21.2, 794.53, 624.47), "dividers": (229.5, 437.63),
}


@dataclass(frozen=True)
class Panel:
    title: str
    bits: int
    colors: tuple
    first_y: float
    title_baseline: float
    badge_y: float
    label_shift: tuple


PANELS = (
    Panel("E2M1", 2, ("mauve", "red", "blue", "green", "orange"),
          67.08, 54.85, 85.63, (1.5, 3.5, 2, 3, 0.5)),
    Panel("E5M2/E3M2", 3, ("blue", "green", "orange"),
          277.78, 264.42, 293.85, (0, 1.5, 0)),
    Panel("E4M3/E2M3", 4, ("green", "orange"),
          488.53, 473.13, 503.27, (-1, 0.5)),
)


def element(parent, tag, **attrs):
    def format_value(value):
        return f"{value:.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): format_value(value) for key, value in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, width):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
            stroke=PALETTE["ink"], stroke_width=width)


def label(parent, value, x, baseline, size=25.6, role="labels", bold=True, pitch=None):
    node = element(parent, "text", x=x, y=baseline, text_anchor="middle",
                   font_family=FONTS[role], font_size=size,
                   font_weight="bold" if bold else "normal")
    if len(value) == 1:
        node.text = value
        if value == "1":
            node.set("font-family", FONTS["numerals"])
        return
    # Fixed character advances preserve the column alignment of the source labels.
    advance = pitch or size * 0.627
    for index, char in enumerate(value):
        attrs = {"x": x + (index - (len(value) - 1) / 2) * advance}
        if char.isdecimal():
            attrs["font_family"] = FONTS["numerals"]
        element(node, "tspan", **attrs).text = char


def circle(parent, x, y, radius, color, outline=0):
    attrs = dict(stroke=PALETTE["ink"], stroke_width=outline) if outline else {}
    element(parent, "circle", cx=x, cy=y, r=radius, fill=PALETTE[color], **attrs)


def bit_x(index):
    """Number the slots from the right, starting at zero."""
    return LAYOUT["last_bit"] - index * LAYOUT["pitch"]


def draw_bits(parent, y, right, count, color, barred=False):
    for index in range(right, right + count):
        if color == "unused":
            # The four leading dots precede the main 20-slot grid.
            offset = -1.36 if index >= 20 else 0
            circle(parent, bit_x(index) + offset, y, LAYOUT["unused_radius"], color)
        else:
            circle(parent, bit_x(index), y, LAYOUT["bit_radius"], color, LAYOUT["outline"])
    if barred:
        line(parent, bit_x(right + count - 1) - LAYOUT["bit_radius"], y,
             bit_x(right) + LAYOUT["bit_radius"], y, LAYOUT["outline"])


def draw_badges(parent, panel):
    title_size = 29.4
    center = 32.0 + len(panel.title) * 17.78 / 2
    label(parent, panel.title, center, panel.title_baseline, title_size, pitch=17.78)
    for i, x in enumerate((53.85, 101.15, 148.47, 194.05)[:panel.bits]):
        circle(parent, x, panel.badge_y, 21.0, "paper", 2.2)
        label(parent, "1" if i == 0 else "M", x, panel.badge_y + 9.3)


def draw_panel(root, panel):
    prefix = panel.title.split("/")[0].lower()
    parent = group(root, prefix)
    draw_badges(group(parent, prefix + "-format"), panel)
    operands = group(parent, prefix + "-packed-operand")
    scale = group(parent, prefix + "-scale-operand")
    product = group(parent, prefix + "-product")
    y = panel.first_y
    scale_y, product_y = y + 57.32, y + 134.03
    n = panel.bits
    occupied = 2 * n * len(panel.colors)
    draw_bits(product, product_y, occupied, 24 - occupied, "unused")
    for j, color in enumerate(panel.colors):
        right = 2 * n * (len(panel.colors) - j - 1)
        name = chr(ord("A") + j)
        field = group(operands, f"{prefix}-field-{name}")
        result = group(product, f"{prefix}-product-{name}")
        draw_bits(field, y, right, n, color)
        draw_bits(field, y, right + n, min(n, 18 - right - n), "unused")
        label(field, name, bit_x(right + (n - 1) / 2) + panel.label_shift[j], y - 17.85)
        draw_bits(result, product_y, right, n * 2, color, barred=True)
        correction = -2 if name == "C" and n == 2 else 0
        label(result, name + "×S", bit_x(right + n - 0.5) + correction, product_y - 20.55)
    # The four-bit case leaves two extra leading empty slots.
    draw_bits(operands, y, occupied, 18 - occupied, "unused")
    draw_bits(scale, scale_y, 0, n, "paper", barred=True)
    draw_bits(scale, scale_y, n, 18 - n, "unused")
    label(scale, "S", bit_x((n - 1) / 2), scale_y - 17.85)
    for direction in (-1, 1):
        line(scale, 224.1 - 9.25, scale_y - direction * 9.25,
             224.1 + 9.25, scale_y + direction * 9.25, 5.5)
    line(parent, 139.55, y + 80.95, 802.32, y + 83.22, 3.42)
    for x in (37.9, 51.0, 64.1):
        circle(product, x, product_y + 5.1, 1.9, "ink")
    for row, value, x, baseline in (
        (operands, "18b", 779.6, y + 9.35),
        (scale, "18b", 781.7, scale_y + 9.35),
        (product, "36b", 781.4, product_y + 8.85),
    ):
        label(row, value, x, baseline, 25.8, role="widths", bold=False, pitch=16.0)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Bit packing for three floating-point format configurations"
    frame = group(root, "frame")
    element(frame, "rect", x=0, y=0, width=w, height=h, fill=PALETTE["paper"])
    x, y, width, height = LAYOUT["frame"]
    element(frame, "rect", x=x, y=y, width=width, height=height, fill="none",
            stroke=PALETTE["ink"], stroke_width=2.3, stroke_linejoin="round")
    for divider in LAYOUT["dividers"]:
        line(frame, x, divider, x + width, divider, 2.8)
    for panel in PANELS:
        draw_panel(root, panel)
    ET.indent(root, space="  ")
    # Indentation inside a text node counts as an extra space in SVG.
    for text_node in root.iter("text"):
        if len(text_node):
            text_node.text = None
            for span in text_node:
                span.tail = None
    ET.ElementTree(root).write(Path("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
