"""Rebuild the two-panel Pimba output-length sweep with editable SVG elements."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(
    paper="#ffffff",
    ink="#000000",
    grid="#afb0af",
    pimba="#e76e51",
    neupims="#3d9d8e",
    legend_pimba="#d96e4c",
    legend_neupims="#539d8e",
)
FONTS = dict(family="DejaVu Sans", size=27.5, advance_size=27.56, width_scale=0.90)
LAYOUT = dict(
    canvas=(917, 430),
    top=74.46,
    bottom=336.45,
    plot_width=320.75,
    left=(111.18, 560.22),
    marker_radius=8.87,
    stroke=2.955,
    legend=(327, 21.98, 307.58, 40.6),
)
TOKENS = (1, 256, 512, 768, 1024)
SYSTEMS = ("pimba", "neupims")
PANELS = [
    dict(
        id="latency",
        label="Latency (ms)",
        limits=(48, 64),
        pimba=(52.092, 52.745, 53.467, 54.204, 54.941),
        neupims=(55.987, 56.700, 57.511, 59.226, 60.070),
    ),
    dict(
        id="memory",
        label="Memory Usage (GB)",
        limits=(0, 80),
        pimba=(34.52, 37.57, 40.63, 43.69, 46.75),
        neupims=(51.54, 57.64, 63.77, 69.89, 76.02),
    ),
]
# Reference type advances in ems preserve the compact setting of the paper.
ADVANCE = dict(zip("0123456789", [0.546] * 10))
ADVANCE.update(
    {
        " ": 0.313,
        ",": 0.303,
        "O": 0.708,
        "u": 0.558,
        "t": 0.334,
        "p": 0.553,
        "T": 0.584,
        "o": 0.543,
        "k": 0.498,
        "e": 0.526,
        "n": 0.558,
        "N": 0.667,
        "m": 0.840,
        "b": 0.553,
        "r": 0.360,
        "s": 0.446,
        "P": 0.551,
        "i": 0.229,
        "a": 0.525,
        "I": 0.373,
        "M": 0.771,
        "L": 0.498,
        "c": 0.461,
        "y": 0.498,
        "(": 0.383,
        ")": 0.383,
        "U": 0.656,
        "g": 0.553,
        "G": 0.667,
        "B": 0.589,
    }
)
KERNING = {"To": -0.1021, "ke": -0.0087}
# Small offsets in the original printed tick labels, relative to centered text.
X_TICK_OFFSETS = {1: -2.06, 256: -6.53, 512: -3.14, 768: -5.14, 1024: -1.37}


def element(parent, tag, **attrs):
    return ET.SubElement(
        parent,
        tag,
        {
            k.replace("_", "-"): str(round(v, 4) if isinstance(v, float) else v)
            for k, v in attrs.items()
        },
    )


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def label(parent, value, x, y, rotate=0, anchor=0.0):
    size = FONTS["size"]
    scale = FONTS["width_scale"]
    em = FONTS["advance_size"]
    pos = 0
    xs = []
    for i, char in enumerate(value):
        pos += em * KERNING.get(value[max(0, i - 1) : i + 1], 0)
        xs.append(f"{pos / scale:.3f}")
        pos += em * ADVANCE.get(char, 0.55)
    shift = -anchor * pos - 0.3
    element(
        parent,
        "text",
        x=" ".join(xs),
        y=0,
        font_family=FONTS["family"],
        stroke=PALETTE["ink"],
        stroke_width=0.12,
        font_size=size,
        transform=f"translate({x:.3f} {y:.3f}) rotate({rotate}) translate({shift:.3f} 0) scale({scale} 1)",
    ).text = value


def marker(parent, system, x, y, r, color, stroke):
    style = dict(fill=PALETTE[color], stroke=PALETTE["ink"], stroke_width=stroke)
    if color.startswith("legend_"):
        style["stroke_linejoin"] = "round"
    if system == "pimba":
        element(parent, "circle", cx=x, cy=y, r=r, **style)
    else:
        element(parent, "rect", x=x - r, y=y - r, width=2 * r, height=2 * r, **style)


def panel(root, index, spec):
    name = spec["id"]
    g = group(root, name)
    left = LAYOUT["left"][index]
    w, top, bottom = (LAYOUT[k] for k in ("plot_width", "top", "bottom"))
    right = left + w
    low, high = spec["limits"]

    def y(value):
        return bottom - (value - low) * (bottom - top) / (high - low)

    # The first sample is at one token. Both ends have five percent padding.
    xs = [
        left + w * ((t - TOKENS[0]) / (TOKENS[-1] - TOKENS[0]) + 0.05) / 1.1
        for t in TOKENS
    ]
    ticks = [low + (high - low) * i / 4 for i in range(5)]
    grid = element(
        g,
        "g",
        id=name + "-grid",
        stroke=PALETTE["grid"],
        stroke_width=1.97,
        stroke_dasharray="7.2885 3.1518",
    )
    for x in xs:
        line(grid, x, bottom, x, top)
    for tick in ticks[1:-1]:
        line(grid, left, y(tick), right, y(tick))
    axes = element(
        g, "g", id=name + "-axes", stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"]
    )
    element(axes, "rect", x=left, y=top, width=w, height=bottom - top, fill="none")
    for x in xs:
        line(axes, x, bottom, x, bottom + 6.89)
    for tick in ticks:
        line(axes, left - 6.9, y(tick), left, y(tick))
    for system in SYSTEMS:
        series = group(g, name + "-" + system)
        points = [(x, y(v)) for x, v in zip(xs, spec[system])]
        element(
            series,
            "polyline",
            points=" ".join(f"{x:.3f},{yp:.3f}" for x, yp in points),
            fill="none",
            stroke=PALETTE[system],
            stroke_width=LAYOUT["stroke"],
        )
        for x, yp in points:
            marker(
                series, system, x, yp, LAYOUT["marker_radius"], system, LAYOUT["stroke"]
            )
    labels = group(g, name + "-labels")
    for x, t in zip(xs, TOKENS):
        label(
            labels,
            f"{t:,}",
            x + X_TICK_OFFSETS.get(t, 0) - 1.88 * index,
            370.02,
            anchor=0.5,
        )
    for i, tick in enumerate(ticks):
        x = 78.67 if index == 0 else 525.05
        label(labels, f"{tick:g}", x, 340.45 - 62.77 * i, anchor=0.5)
    label(labels, "Output Token Numbers", 127.52 + 452.65 * index, 403.93)
    label(labels, spec["label"], 40.82 + 446.37 * index, 279.25 + 43.08 * index, -90)


def build():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    element(svg, "title").text = "Latency and memory usage by output token count"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    for index, spec in enumerate(PANELS):
        panel(svg, index, spec)
    legend = group(svg, "legend")
    x, y, w, h = LAYOUT["legend"]
    element(
        legend,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        fill=PALETTE["paper"],
        stroke=PALETTE["ink"],
        stroke_width=2.95,
        stroke_linejoin="round",
    )
    for system, name, cx, tx in zip(
        SYSTEMS, ("Pimba", "NeuPIMs"), (349.34, 485.72), (375.93, 517.52)
    ):
        marker(legend, system, cx, 42.27, 10.8, "legend_" + system, 3.94)
        label(legend, name, tx, 53.1)
    return svg


if __name__ == "__main__":
    svg = build()
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )
