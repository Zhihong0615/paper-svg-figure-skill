"""Draw the XDNA2 AIE array schematic. Run with python3 draw.py."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "core_text": "#333333",
    "switch": "#f5f5f5", "compute": "#dae8fb", "memory": "#d4e8d3",
    "shim": "#e0d4e7", "dram": "#f8cecc", "dma": "#ffe6cc",
    "mem": "#fff1cc", "shared": "#006dae",
}
FONTS = {"family": "DejaVu Sans", "component": 21.45, "dram": 27.55, "legend": 24.5}
LAYOUT = {
    "canvas": (976, 1012), "tile_left": (143.05, 433.98, 724.85),
    "rows": (("compute", 131.88, 122.5), ("compute", 361.43, 122.59),
             ("memory", 591.06, 91.88), ("shim", 790.03, 76.80)),
    "tile_width": 183.94, "switch_side": 45.94, "stroke": 1.53,
    "left": 20.8, "right": 954.55, "top": 20.35,
    "dram_y": 903.40, "dram_height": 61.23,
    # Subpixel adjustments measured on the original horizontal stream links.
    "stream_offsets": {0: (-.21, -.41, -.06, -.06), 1: (-.16, -.36, -.36, -.12),
                       2: (-.24, -.43, .10, -.20), 3: (.05, .05, -.69, .05)},
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): f"{value:.4f}" if isinstance(value, float) else str(value)
        for key, value in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, x, y, width, height, color, stroke=None):
    element(g, "rect", x=x, y=y, width=width, height=height, fill=PALETTE[color],
            stroke=PALETTE["ink"], stroke_width=stroke or LAYOUT["stroke"])


def label(g, x, baseline, value, size="component", color="ink", anchor="middle"):
    spacing = {"Memory Tile": .24, "Shim Tile": .23, "External Memory (DRAM)": .23,
               "AXI-Stream": .64}.get(value, 0)
    element(g, "text", letter_spacing=spacing, x=x, y=baseline, fill=PALETTE[color], font_family=FONTS["family"],
            font_size=FONTS[size], text_anchor=anchor).text = value


def link(g, start, end, color="ink"):
    """Join the tips of two concave arrowheads with a thin shaft."""
    x, y = start
    u, v = end
    length = hypot(u-x, v-y)
    dx, dy = (u-x)/length, (v-y)/length
    element(g, "line", x1=x+9*dx, y1=y+9*dy, x2=u-9*dx, y2=v-9*dy,
            stroke=PALETTE[color], stroke_width=LAYOUT["stroke"])
    for px, py, sx, sy in [(x, y, dx, dy), (u, v, -dx, -dy)]:
        points = [(px+t*sx-n*sy, py+t*sy+n*sx)
                  for t, n in [(0, 0), (14.3, 7.15), (10.6, 0), (14.3, -7.15)]]
        element(g, "polygon", points=" ".join(f"{a:.3f},{b:.3f}" for a,b in points),
                fill=PALETTE[color])


def horizontal_links(g, spans, y, color, offsets=()):
    """Offsets preserve the independently aligned horizontal mesh segments."""
    offsets = tuple(offsets) + (0,) * (len(spans) + 1)
    last = LAYOUT["left"]
    for (left, right), offset in zip(spans, offsets):
        link(g, (last, y+offset), (left, y+offset), color)
        last = right
    link(g, (last, y+offsets[len(spans)]), (LAYOUT["right"], y+offsets[len(spans)]), color)


def draw_network(root):
    stream = group(root, "axi-stream-mesh")
    shared = group(root, "shared-memory-access")
    switches = group(root, "stream-switches")
    xs = LAYOUT["tile_left"]
    w = LAYOUT["tile_width"]
    side = LAYOUT["switch_side"]
    previous_switch_y = LAYOUT["top"]
    previous_tile_y = LAYOUT["top"]
    for r, (kind, y, h) in enumerate(LAYOUT["rows"]):
        sy = y - 76.55
        offsets = LAYOUT["stream_offsets"].get(r, ())
        horizontal_links(stream, [(x-76.33, x-76.33+side) for x in xs],
                         sy+side/2, "ink", offsets)
        if kind != "shim":
            horizontal_links(shared, [(x, x+w) for x in xs], y+h/2, "shared")
        for c, x in enumerate(xs):
            sx = x-76.33
            cx = sx+side/2
            box(group(switches, f"switch-{r}-{c}"), sx, sy, side, side, "switch")
            # Slight offsets preserve the source drawing's vertical cable alignment.
            vx = cx + ({0: -.55, 1: -1.6, 2: -.12}.get(c, 0) if r == 1 else 0)
            start_x = vx - (0.8 if r == 2 and c == 0 else 0)
            end_x = vx + (0.8 if r == 2 and c == 0 else 0)
            link(stream, (start_x, previous_switch_y), (end_x, sy))
            link(stream, (sx+side, sy+side), (x, y))
            if kind == "compute":
                link(shared, (x+w/2, previous_tile_y), (x+w/2, y), "shared")
            if kind == "shim":
                link(stream, (x+w/2, y+h), (x+w/2, LAYOUT["dram_y"]))
        previous_switch_y = sy+side
        previous_tile_y = y+h


def component(g, x, y, w, h, value, fill, baseline, color="ink", label_inset=.35):
    part = group(g, g.get("id")+"-"+value.lower())
    box(part, x, y, w, h, fill)
    label(part, x+w/2-label_inset, baseline, value, color=color)


def draw_tile(root, r, c, kind, x, y, h):
    g = group(root, f"{kind}-tile-{r}-{c}")
    w = LAYOUT["tile_width"]
    box(g, x, y, w, h, kind, stroke=1.75)
    if kind == "compute":
        component(g, x+16.85, y+15.3, 76.0, 76.5, "Core", "switch", y+60.2, "core_text")
        component(g, x+106.4, y+15.3, 60.65, 30.65, "Mem", "mem", y+37.2, label_inset=1.15)
        component(g, x+106.4, y+61.25, 60.65, 30.65, "DMA", "dma", y+83.2, label_inset=1.15)
    elif kind == "memory":
        component(g, x+(15.3 if c==1 else 16.85), y+17.65, 61.4, 30.65,
                  "DMA", "dma", y+41.1)
        component(g, x+107.2, y+17.65, 61.4, 30.65, "Mem", "mem", y+41.1)
    else:
        component(g, x+61.3, y+9.2, 61.3, 30.65, "DMA", "dma", y+32.05)
    offset, rise = {"compute": (-.8, 10.3), "memory": (-1.0, 10.0), "shim": (-.15, 9.8)}[kind]
    label(g, x+w/2+offset, y+h-rise, kind.capitalize()+" Tile")


def main():
    width, height = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    element(root, "title").text = "AIE array architecture in XDNA2 NPU devices"
    element(root, "rect", width=width, height=height, fill=PALETTE["paper"])
    draw_network(root)
    tiles = group(root, "aie-tiles")
    for r, (kind, y, h) in enumerate(LAYOUT["rows"]):
        for c, x in enumerate(LAYOUT["tile_left"]):
            draw_tile(tiles, r, c, kind, x, y, h)
    dram = group(root, "external-memory")
    box(dram, LAYOUT["left"], LAYOUT["dram_y"], LAYOUT["right"]-LAYOUT["left"],
        LAYOUT["dram_height"], "dram")
    label(dram, 486.7, 944.0, "External Memory (DRAM)", "dram")
    legend = group(root, "interconnect-legend")
    for x, tx, value, color in [(20.8, 74.1, "Shared Memory Access", "shared"),
                                (466.3, 521, "AXI-Stream", "ink")]:
        link(legend, (x, 979.7), (x+40, 979.7), color)
        label(legend, tx, 987.0, value, "legend", color, "start")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
