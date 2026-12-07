"""Generate the SPIMOE Figure 4 latency comparison as editable vector artwork."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#d9d9d9",
    "hatch_edge": "#e2f0ef", "gpu": "#9cd0ca", "pim": "#f2b24e",
}
FONTS = {"axis": "Nimbus Roman", "legend": "Lato"}
LAYOUT = {
    "width": 844, "height": 385, "left": 88.12, "right": 821.94,
    "top": 75.37, "bottom": 293.76, "max_ms": 25, "tick_step": 5,
    "outline": 3.56, "bar_width": 27.52, "bar_offset": 17.30,
    "axis_size": 28.5, "tick_size": 18.5, "legend_size": 25,
}
BATCH_SIZES = (2, 4, 8, 16, 32, 64)
# Latencies estimated from the published bar heights, in milliseconds.
SERIES = (
    {"id": "gpu", "name": "A100 GPU", "values": (9.70, 10.12, 10.52, 10.90, 21.57, 22.14),
     "offset": -1, "swatch": (271.3, 22.0), "label_x": 355, "label_scale": .99},
    {"id": "pim", "name": "PIM", "values": (.65, 1.29, 2.59, 5.18, 10.36, 20.74),
     "offset": 1, "swatch": (502.5, 23.4), "label_x": 589, "label_scale": 1.03},
)


def element(parent, tag, **attrs):
    values = {k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
              for k, v in attrs.items()}
    return ET.SubElement(parent, tag, values)


def label(parent, x, y, value, size, family="axis", **attrs):
    element(parent, "text", x=x, y=y, font_family=FONTS[family],
            font_size=size, **attrs).text = str(value)


def gpu_hatch(index):
    # The source restarts its texture at each bar, shifting the tile origin.
    return ("gpu-hatch", "gpu-hatch", "gpu-shift-1", "gpu-shift-1",
            "gpu-shift-1", "gpu-shift-2")[index % 6]


def box(parent, x, y, width, height, fill, **attrs):
    return element(parent, "rect", x=x, y=y, width=width, height=height, fill=fill, **attrs)


def create_hatches(svg):
    defs = element(svg, "defs")
    for series in SERIES:
        key = series["id"]
        pat = element(defs, "pattern", id=f"{key}-hatch", patternUnits="userSpaceOnUse",
                      width=9, height=9)
        box(pat, 0, 0, 9, 9, PALETTE["paper"])
        if key == "gpu":
            # Three parallel segments maintain continuity across the tile edges.
            for k in (-5, 4, 13):
                element(pat, "line", x1=k+2, y1=-2, x2=k-11, y2=11,
                        stroke=PALETTE["hatch_edge"], stroke_width=3.66)
                element(pat, "line", x1=k+2, y1=-2, x2=k-11, y2=11,
                        stroke=PALETTE[key], stroke_width=2.28)
        else:
            for start in (.52, 4.52):
                box(pat, 0, start, 9, 2.48, PALETTE[key])


    for shift in (1, 2):
        shifted = element(defs, "pattern", id=f"gpu-shift-{shift}",
                          patternTransform=f"translate({shift} 0)")
        shifted.set("{http://www.w3.org/1999/xlink}href", "#gpu-hatch")


def draw_plot(svg):
    l = LAYOUT
    left, right, top, bottom = (l[k] for k in ("left", "right", "top", "bottom"))
    step = (right-left) / len(BATCH_SIZES)
    def y(value):
        return bottom - value / l["max_ms"] * (bottom-top)

    ticks = range(0, l["max_ms"]+1, l["tick_step"])
    grid = element(svg, "g", id="grid", stroke=PALETTE["grid"], stroke_width=1.15)
    for val in ticks:
        element(grid, "line", x1=left, x2=right, y1=y(val), y2=y(val))
    for i in range(1, len(BATCH_SIZES)):
        x = left + step*i
        element(grid, "line", x1=x, x2=x, y1=top, y2=bottom)
    for s in SERIES:
        bars = element(svg, "g", id=f"bars-{s['id']}", stroke=PALETTE["ink"],
                       stroke_width=l["outline"], stroke_linejoin="round")
        for i, val in enumerate(s["values"]):
            x = left + step*(i+.5) + s["offset"]*l["bar_offset"] - l["bar_width"]/2
            pattern = gpu_hatch(i) if s["id"] == "gpu" else "pim-hatch"
            box(bars, x, y(val), l["bar_width"], bottom-y(val), f"url(#{pattern})",
                id=f"{s['id']}-batch-{BATCH_SIZES[i]}")
    axes = element(svg, "g", id="axes")
    box(axes, left, top, right-left, bottom-top, "none", stroke=PALETTE["ink"],
        stroke_width=l["outline"], stroke_linejoin="round")
    ticks_group = element(axes, "g", id="tick-labels", font_weight="bold")
    for val in ticks:
        label(ticks_group, 76, y(val)+6.4, val, l["tick_size"], text_anchor="end")
    for i, batch in enumerate(BATCH_SIZES):
        label(ticks_group, left+step*(i+.5), 324, batch, l["tick_size"], text_anchor="middle")
    label(axes, 0, 0, "Batch Size", 28.25, transform="translate(348 364) scale(1.02 1)")
    label(axes, 0, 0, "Latency (ms)", l["axis_size"],
          transform="translate(40 264) rotate(-90)")


def main():
    svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg",
                     "width": str(LAYOUT["width"]), "height": str(LAYOUT["height"]),
                     "viewBox": f"0 0 {LAYOUT['width']} {LAYOUT['height']}"})
    element(svg, "title").text = "MoE FFN latency by batch size"
    create_hatches(svg)
    box(svg, 0, 0, LAYOUT["width"], LAYOUT["height"], PALETTE["paper"])
    draw_plot(svg)
    legend = element(svg, "g", id="legend")
    for s in SERIES:
        box(legend, *s["swatch"], 65.8, 27.2, f"url(#{s['id']}-hatch)",
            stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])
        label(legend, 0, 0, s["name"], LAYOUT["legend_size"], "legend",
              transform=f"translate({s['label_x']} 46) scale({s['label_scale']} 1)")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
