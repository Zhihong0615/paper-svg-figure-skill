"""Rebuild Fig. 8 using native SVG text, lines, and data-driven rectangles."""
from math import ceil, floor
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", Weight="#9d9e9d",
               Buffer="#f28e2b", Calculation="#4e79a7", divider="#d9d9d9", grid="#b0b0b0")
FONTS = dict(chart="DejaVu Sans", page="Liberation Serif")
LAYOUT = dict(width=1145, height=677, left=134.88, right=1054.4, top=143,
              baseline=534.75, unit=87.95, first=176.6, group_step=231.75,
              bar_width=69.57, label_size=31.1, group_baseline=648)
COMPONENTS = ("Weight", "Buffer", "Calculation")
METHODS = ("B", "G2")
# Segment durations in units of 100,000 cycles, estimated from stack boundaries.
BLOCKS = [
    ("Enc0.SSA", ((1.138, .123, 1.737), (1.399, .184, 1.427))),
    ("Enc0.FFN", ((.247, .060, 1.195), (.495, .092, .922))),
    ("Enc1.SSA", ((.686, .157, 3.395), (.690, .209, 2.476))),
    ("Enc1.FFN", ((.127, .060, 1.989), (.355, .093, 1.316))),
]
# Spacing is measured horizontally. Phase aligns the ruling across bars.
HATCHES = {"Calculation": (21.322, .31, -1), "Buffer": (35.546, -8.535, 1)}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })


def group(parent, name):
    return node(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, width, color="ink", **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                stroke=PALETTE[color], stroke_width=width, **attrs)


def label(parent, x, y, words, size=None, anchor="middle", **attrs):
    node(parent, "text", x=x, y=y, font_size=size or LAYOUT["label_size"],
         text_anchor=anchor, **attrs).text = str(words)


def segment(parent, component, x, top, width, height):
    """Fill each stack segment, rule it within its bounds, then outline it."""
    layer = node(parent, "g", **{"aria-label": component})
    box = dict(x=x, y=top, width=width, height=height)
    node(layer, "rect", **box, fill=PALETTE[component])
    if component in HATCHES:
        pitch, phase, slope = HATCHES[component]
        # Each diagonal satisfies x - slope*y = phase + n*pitch.
        limits = [xx - slope*yy for xx in (x, x+width) for yy in (top, top+height)]
        paths = []
        for n in range(ceil((min(limits)-phase)/pitch), floor((max(limits)-phase)/pitch)+1):
            offset = phase + n*pitch
            a, b = sorted((offset+slope*top, offset+slope*(top+height)))
            a, b = max(x, a), min(x+width, b)
            paths.append(f"M{a:.3f},{(a-offset)*slope:.3f} L{b:.3f},{(b-offset)*slope:.3f}")
        node(layer, "path", d=" ".join(paths), fill="none", stroke=PALETTE["ink"], stroke_width=1.78)
    node(layer, "rect", **box, fill="none", stroke=PALETTE["ink"], stroke_width=1.78)


def draw_chart(root):
    l = LAYOUT
    base, step, bar = l["baseline"], l["group_step"], l["bar_width"]
    bars = group(root, "block-comparisons")
    captions = group(root, "category-labels")
    for i, (name, methods) in enumerate(BLOCKS):
        left = l["first"] + i*step
        block = group(bars, name.replace(".", "-"))
        for j, (method, durations) in enumerate(zip(METHODS, methods)):
            x = left + j*bar
            stack = group(block, block.get("id") + "-" + method)
            bottom = base
            for component, duration in zip(COMPONENTS, durations):
                height = duration*l["unit"]
                segment(stack, component, x, bottom-height, bar, height)
                bottom -= height
            center = x+bar/2
            line(captions, center, base, center, 550.3, 3.55)
            label(captions, center, 589, method)
        label(captions, left+bar, l["group_baseline"], name)
    grid = group(root, "grid")
    for i in range(len(BLOCKS)-1):
        x = l["first"] + bar + (i+.5)*step
        line(grid, x, l["top"], x, base, 1.78, "divider")
    axes = group(root, "axes")
    for tick in range(5):
        y = base-tick*l["unit"]
        if tick:
            line(grid, l["left"], y, l["right"], y, 1.78, "grid",
                 stroke_dasharray="6.575 2.844", stroke_opacity=".30")
        line(axes, 119.35, y, l["left"], y, 3.55)
        label(axes, 88.28, y+13.17, tick, 35.55)
    line(axes, l["left"], l["top"]-1.35, l["left"], base+1.55, 3.11)
    line(axes, l["left"], base, l["right"], base, 3.11)
    label(axes, 0, 0, "Cycles", 40, transform="translate(51 339) rotate(-90)")
    label(axes, 135.05, 126, "×10", 35.55, "start")
    label(axes, 209.7, 113.3, "5", 24.9, "start")
    legend = group(root, "legend")
    for component, x in zip(COMPONENTS, (302.65, 488.96, 661.62)):
        segment(legend, component, x, 79.2, 37.3, 21.85)
        label(legend, x+49.75, 101, component, anchor="start")


def page_edges(root):
    # The source crop includes a small strip of adjoining typeset material.
    defs = node(root, "defs")
    clip = node(defs, "clipPath", id="page-crop")
    node(clip, "rect", x=20, y=20, width=1105, height=637)
    edge = node(root, "g", id="page-fragments", clip_path="url(#page-crop)",
                font_family=FONTS["page"])
    label(edge, 254, 28, "i", 40, "start")
    for y, word in [(94,"T"), (144,"p"), (193,"th"), (575,"p"), (625,"c"), (673,"th")]:
        label(edge, 1108, y, word, 41, "start")
    for y, weight in [(214,3.55), (273.9,2), (408.1,3.55), (456.5,3.55)]:
        line(edge, 1117.2, y, 1135, y, weight)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}",
                      attrib={"font-family": FONTS["chart"]})
    node(root, "title").text = "SpikingFormer-2-512 latency breakdown"
    node(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    draw_chart(root)
    page_edges(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
