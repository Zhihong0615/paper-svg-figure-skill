"""Generate the two buffer layouts in SORCERI Figure 5 using editable SVG."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000",
    "violet": ("#a2a1b4", "#9573a6"), "apricot": ("#ffe2c1", "#d69a00"),
    "green": ("#8fd998", "#81b366"), "rose": ("#f0bfb8", "#b8534f"),
}
FONTS = {"sans": "Liberation Sans", "variable": "Liberation Serif"}
LAYOUT = {
    "width": 1011, "height": 587, "buffers": 4, "depth": 4,
    "origins": (79.59, 566.41), "pitch": 108.18, "cell": 86.55,
    "frame_top": 122, "frame_width": 99.55, "frame_bottom": 481.14,
    "cell_inset": 7.61, "cell_top": 129.55, "cell_stroke": 2.16,
    "heading_baseline": 44.11, "heading_size": 32.45,
    "index_baseline_offset": 53.4, "index_size": 30.79,
}
SERIES = ("violet", "apricot", "green", "rose")
PANELS = (("traditional", "Traditional Partitioning"), ("diagonal", "Diagonal Partitioning"))


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(parent, x, y, value, size, font="sans", **attrs):
    node(parent, "text", x=x, y=y, text_anchor="middle", font_family=FONTS[font],
         font_size=size, **attrs).text = value


def draw_panel(root, mode, title, origin):
    p = LAYOUT
    group = node(root, "g", id=mode)
    span = (p["buffers"] - 1) * p["pitch"] + p["frame_width"]
    title_center = origin + span / 2 + (0.1 if mode == "traditional" else -10.72)
    label(group, title_center, p["heading_baseline"], title, p["heading_size"], font_weight="bold")
    for b in range(p["buffers"]):
        bank = node(group, "g", id=f"{mode}-buffer-{b}")
        x = origin + b * p["pitch"]
        node(bank, "rect", x=x, y=p["frame_top"], width=p["frame_width"],
             height=p["frame_bottom"] - p["frame_top"], fill=PALETTE["ink"])
        for d in range(p["depth"]):
            j = b if mode == "traditional" else (b - d) % p["buffers"]
            fill, stroke = PALETTE[SERIES[j % len(SERIES)]]
            left, top = x + p["cell_inset"], p["cell_top"] + d * p["cell"]
            cell = node(bank, "g", id=f"{mode}-element-{d}-{j}")
            node(cell, "rect", x=left, y=top, width=p["cell"], height=p["cell"],
                 fill=fill, stroke=stroke, stroke_width=p["cell_stroke"])
            label(cell, left + p["cell"] / 2 - 0.85, round(top + p["index_baseline_offset"] - 0.13),
                  f"({d},{j})", p["index_size"])


def arrow(parent, start, end):
    x, y = end
    angle = math.atan2(y - start[1], x - start[0])
    ux, uy = math.cos(angle), math.sin(angle)
    ends = [(x - 15.1 * ux - sign * 7.6 * uy, y - 15.1 * uy + sign * 7.6 * ux)
            for sign in (-1, 1)]
    node(parent, "path", d=f"M {start[0]} {start[1]} L {x} {y} M {ends[0][0]} {ends[0][1]} L {x} {y} L {ends[1][0]} {ends[1][1]}",
         fill="none", stroke=PALETTE["ink"], stroke_width=2.16)


def annotations(root):
    axes = node(root, "g", id="dimensions")
    arrow(axes, (87.2, 97.1), (495.65, 97.1))
    arrow(axes, (54.75, 129.55), (54.75, 473.37))
    label(axes, 282, 84.15, "P", 32.45, "variable", font_style="italic")
    label(axes, 32, 311.3, "D", 32.45, "variable", font_style="italic")
    brace = node(root, "g", id="buffer-brace")
    node(brace, "path", d="M87.2 490.9 V501.7 Q87.2 512.5 108.84 512.5 H271.1 Q292.74 512.5 292.74 519.7 V530.6 V519.7 Q292.74 512.5 314.38 512.5 H476.65 Q498.29 512.5 498.29 501.7 V490.9",
         fill="none", stroke=PALETTE["ink"], stroke_width=2.16)
    label(brace, 291.36, 566, "Buffers", 32.325)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    node(root, "title").text = "Traditional vs diagonal partitioning buffer element layout"
    node(root, "rect", id="background", width=w, height=h, fill=PALETTE["paper"])
    for (mode, title), origin in zip(PANELS, LAYOUT["origins"]):
        draw_panel(root, mode, title, origin)
    annotations(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
