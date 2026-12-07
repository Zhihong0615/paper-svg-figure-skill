"""Generate the editable two-scale Oaken architecture diagram."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "peripheral": "#F2F2F2",
    "core": "#9CC3E4",
    "detail": "#A3C7E7",
    "processor": "#FFD656",
    "quant": "#2D75B5",
    "dequant": "#528034",
    "mmu": "#B889DB",
    "leader": "#595959",
}
FONTS = {"family": "Lato", "title": 33, "system": 29, "unit": 26, "engine": 26}
# Rectangles are given as left, top, right, bottom in the source canvas.
LAYOUT = {
    "canvas": (1039, 380),
    "system": (21.9, 58.1, 506.4, 357.8),
    "detail": (569.8, 78.1, 1016.8, 337.9),
    "controllers": [(30.3, 118.5), (128.5, 216.7), (279.5, 367.8)],
    "host": (378.6, 68, 496.9, 151.5),
    "bus": (30.2, 195, 496, 230.2),
    "cores": [(30.2, 106.1), (116.6, 192.8), (203, 279), (289.4, 365.6), (421, 497)],
    "upper_links": (74.3, 171.4, 324.1, 437.8),
    "lower_links": (70.7, 154.6, 241.2, 327.5, 459.8),
    "dma": (876.3, 86.4, 1009, 329.9),
}
# Labels are centered on the given x coordinate, with explicit baselines.
UNITS = [
    (
        "control",
        (581.5, 86.7, 682.5, 170.5),
        "paper",
        632.5,
        [("Control", 122), ("Unit", 149.3)],
    ),
    (
        "register-file",
        (581.5, 180.5, 682.5, 329.3),
        "paper",
        632.5,
        [("Register", 248.3), ("File", 275.3)],
    ),
    (
        "vector-unit",
        (693.2, 86.7, 868.3, 170.5),
        "processor",
        780.9,
        [("Vector", 108.2), ("Processing", 135.7), ("Unit", 163.1)],
    ),
    (
        "matrix-unit",
        (693.2, 180.5, 868.3, 329.3),
        "processor",
        780.9,
        [("Matrix", 235.1), ("Processing", 262.3), ("Unit", 289.4)],
    ),
]
ENGINES = [
    ("quant", 125.9, 190.2, [("Quant.", 152), ("Engine", 178.2)]),
    ("dequant", 197.7, 262, [("Dequant.", 223.5), ("Engine", 250.2)]),
    ("mmu", 270, 321, [("MMU", 302.1)]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, bounds, color, pen=0):
    x, y, r, b = bounds
    return element(
        parent,
        "rect",
        x=x,
        y=y,
        width=round(r - x, 3),
        height=round(b - y, 3),
        fill=PALETTE[color],
        stroke=PALETTE["ink"] if pen else "none",
        stroke_width=pen,
    )


# Optical text metrics: family, size, horizontal scale, baseline offset, glyph origins.
# A single text element per line preserves the editable label.
# fmt: off
TEXT_METRICS = {
    'Oaken Accelerator': ('Lato', 33.749, 0.9075, 0.104, [-149.02, -120.95, -102.89, -85.31, -64.88, -43.14, -36.14, -13.86, 3.22, 20.48, 40.18, 48.03, 67.91, 82.36, 100.35, 113.97, 134.03]),
    'Oaken Compute Core': ('DejaVu Sans', 29.729, 0.9724, -0.744, [-159.0, -135.5, -117.4, -100.89, -82.44, -62.13, -55.13, -35.07, -16.1, 13.2, 32.39, 52.09, 63.65, 82.88, 89.88, 110.44, 128.9, 141.81]),
    'MC': ('Lato', 28.526, 1.0218, 0.051, [-21.51, 4.63]),
    'Host': ('DejaVu Sans', 26.853, 0.9651, -0.07, [-31.32, -11.03, 6.06, 20.23]),
    'Interface': ('Lato', 30.171, 0.9017, -0.007, [-64.56, -55.06, -37.01, -25.28, -7.37, 4.58, 15.36, 31.68, 46.81]),
    'Interconnect': ('DejaVu Sans', 26.853, 0.9737, -0.27, [-84.57, -75.7, -58.62, -48.54, -31.54, -20.81, -6.94, 10.56, 27.51, 43.89, 60.32, 74.37]),
    'Core': ('DejaVu Sans', 26.301, 0.9882, -0.511, [-30.36, -13.16, 3.59, 14.16]),
    '...': ('Lato', 32, 1, 0.0, [-12.4, -3.4, 5.6]),
    'Control': ('Lato', 25.961, 1.0224, -0.085, [-42.78, -27.98, -12.52, 1.9, 11.45, 20.44, 36.25]),
    'Unit': ('DejaVu Sans', 24.483, 0.9735, -0.233, [-25.15, -7.3, 8.49, 15.28]),
    'Register': ('Lato', 26.331, 1.007, 0.037, [-48.01, -31.75, -18.06, -4.35, 1.66, 12.86, 22.38, 36.95]),
    'File': ('Lato', 27.042, 0.9072, 0.009, [-22.24, -7.6, -0.32, 7.28]),
    'Vector': ('DejaVu Sans', 24.168, 1.0014, -0.128, [-38.97, -22.63, -8.15, 4.46, 13.82, 28.42]),
    'Processing': ('Lato', 26.331, 0.9344, 0.187, [-65.9, -50.37, -38.98, -22.93, -9.95, 5.17, 16.94, 28.7, 36.85, 51.86]),
    'Matrix': ('Lato', 25.69, 1.0268, -0.234, [-37.24, -13.37, -0.44, 9.56, 19.21, 24.67]),
    'DMA': ('Lato', 26.435, 0.9634, 0.35, [-31.82, -11.58, 13.6]),
    'Quant.': ('Lato', 26.305, 0.9783, -0.259, [-43.69, -21.61, -5.97, 9.94, 25.35, 36.42]),
    'Engine': ('Lato', 27.429, 1.0054, 0.086, [-41.23, -26.24, -11.31, 3.39, 10.56, 26.2]),
    'Dequant.': ('DejaVu Sans', 25.6, 0.8683, -0.383, [-65.95, -44.02, -26.75, -8.68, 9.53, 26.31, 44.88, 56.43]),
    'MMU': ('Liberation Sans', 27.224, 1.1518, -0.384, [-31.05, -8.47, 12.51]),
}
# fmt: on


def label(parent, words, x, baseline, style="system", light=False):
    family, size = FONTS["family"], FONTS[style]
    placement = {"x": x, "y": baseline, "text_anchor": "middle"}
    if words in TEXT_METRICS:
        family, size, sx, dy, origins = TEXT_METRICS[words]
        placement = {
            "transform": f"translate({x} {baseline + dy}) scale({sx} 1)",
            "x": " ".join(map(str, origins)),
            "y": 0,
        }
    element(
        parent,
        "text",
        **placement,
        font_family=family,
        font_size=size,
        font_weight="bold" if style == "engine" else "normal",
        fill=PALETTE["paper" if light else "ink"],
    ).text = words


def double_arrow(parent, x, top, bottom, head, stem):
    half = stem / 2
    outline = [
        (0, top),
        (head, top + head),
        (half, top + head),
        (half, bottom - head),
        (head, bottom - head),
        (0, bottom),
        (-head, bottom - head),
        (-half, bottom - head),
        (-half, top + head),
        (-head, top + head),
    ]
    element(
        parent, "polygon", points=" ".join(f"{x + dx:.2f},{y:.2f}" for dx, y in outline)
    )


def accelerator(svg):
    panel = group(svg, "accelerator")
    rect(panel, LAYOUT["system"], "paper", 2.8)
    label(panel, "Oaken Accelerator", 263.3, 45.2, "title")
    for idx, (l, r) in enumerate(LAYOUT["controllers"], 1):
        unit = group(panel, f"memory-controller-{idx}")
        rect(unit, (l, 68, r, 151.5), "peripheral", 1)
        label(unit, "MC", (l + r) / 2, 118.2)
    label(panel, "...", 248.5, 113.1)
    host = group(panel, "host-interface")
    rect(host, LAYOUT["host"], "peripheral", 1)
    label(host, "Host", 438.3, 102.1)
    label(host, "Interface", 438.3, 134.3)
    bus = group(panel, "interconnect")
    rect(bus, LAYOUT["bus"], "peripheral", 1)
    label(bus, "Interconnect", 262.9, 221.3)
    links = group(panel, "bidirectional-links")
    for x in LAYOUT["upper_links"]:
        double_arrow(links, x, 151.5, 195, 8.1, 3)
    for x in LAYOUT["lower_links"]:
        double_arrow(links, x, 230.2, 273.5, 12.9, 7.7)
    for idx, (l, r) in enumerate(LAYOUT["cores"], 1):
        core = group(panel, f"core-{idx}")
        rect(core, (l, 274.3, r, 348.2), "core", 1)
        label(core, "Core", (l + r) / 2, 319.1)
    label(panel, "...", 393.8, 314.2)


def compute_core(svg):
    links = group(svg, "magnification-leaders")
    x = LAYOUT["cores"][-1][1]
    l, t, r, b = LAYOUT["detail"]
    for y, end in [(274.3, t), (348.2, b)]:
        element(
            links,
            "line",
            x1=x,
            y1=y,
            x2=l,
            y2=end,
            stroke=PALETTE["leader"],
            stroke_width=2.8,
        )
    panel = group(svg, "compute-core-detail")
    rect(panel, LAYOUT["detail"], "detail", 2.8)
    label(panel, "Oaken Compute Core", 793.1, 64.4, "title")
    for name, bounds, color, cx, lines in UNITS:
        unit = group(panel, name)
        rect(unit, bounds, color, 1)
        for words, y in lines:
            label(unit, words, cx, y, "unit")
    dma = group(panel, "dma")
    rect(dma, LAYOUT["dma"], "ink")
    label(dma, "DMA", 942.9, 116.1, "unit", True)
    for color, t, b, lines in ENGINES:
        unit = group(dma, color)
        rect(unit, (884.1, t, 1001.2, b), color)
        for words, y in lines:
            label(unit, words, 942.8, y, "engine", True)


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    element(svg, "title").text = "Overall Oaken accelerator architecture"
    rect(svg, (0, 0, w, h), "paper")
    accelerator(svg)
    compute_core(svg)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
