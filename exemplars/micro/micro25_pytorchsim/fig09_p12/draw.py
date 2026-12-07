"""Recreate PyTorchSim Fig. 9 with editable SVG bars and text."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "grid": "#D8D9D8",
    "monolithic": "#7E7F7E", "best": "#155F82",
    "random": "#E97031", "worst": "#FFC000",
}
FONTS = {"plot": "Lato", "legend": "Lato", "numeric": "DejaVu Sans"}
LAYOUT = {
    "width": 1001, "height": 292, "left": 122.69, "right": 963.62,
    "baseline": 234.86, "unit": 7.081, "bar_width": 49.6,
    "outline": 1.516, "label_gap": 16.75, "category_y": 271.04,
    "legend_box": (98.52, 21.39, 881.08, 31.88), "swatch_size": 13.3,
}
SERIES = (
    ("monolithic", "Monolithic NPU", 117.80),
    ("best", "Best-case mapping", 311.74),
    ("random", "Random mapping", 535.0),
    ("worst", "Worst-case mapping", 746.95),
)
DATA = {
    "GEMM256": (1.0, 5.7, 11.5, 17.4),
    "GEMM512": (1.0, 5.7, 12.6, 19.6),
    "GEMM1024": (1.0, 6.0, 12.7, 20.3),
    "GEMM2048": (1.0, 5.7, 8.2, 16.9),
}


def element(parent, tag, **attributes):
    attrs = {k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
             for k, v in attributes.items()}
    return ET.SubElement(parent, tag, attrs)


def rectangle(parent, x, y, width, height, color, outlined=False):
    edge = {"stroke": PALETTE["ink"], "stroke_width": LAYOUT["outline"],
            "stroke_linejoin": "round"} if outlined else {}
    return element(parent, "rect", x=x, y=y, width=width, height=height,
                   fill=PALETTE[color], **edge)


# Advance widths and optical offsets in em units keep the original chart spacing
# when typesetting with the installed sans-serif face.
ADVANCE = {
    ' ': 0.2261, '.': 0.2524, '-': 0.3062, '0': 0.5068, '1': 0.5068, '2': 0.5068,
    '3': 0.5068, '4': 0.5068, '5': 0.5068, '6': 0.5068, '7': 0.5068, '8': 0.5068,
    '9': 0.5068, 'B': 0.544, 'G': 0.6309, 'E': 0.4883, 'M': 0.855, 'N': 0.6455,
    'P': 0.5166, 'R': 0.543, 'U': 0.6416, 'W': 0.8897, 'a': 0.479, 'b': 0.5068,
    'c': 0.4229, 'd': 0.5254, 'e': 0.4976, 'f': 0.5068, 'g': 0.4707, 'h': 0.5254,
    'i': 0.2295, 'l': 0.2295, 'm': 0.7988, 'n': 0.5254, 'o': 0.5273, 'p': 0.5254,
    'r': 0.3486, 's': 0.3911, 't': 0.335, 'u': 0.5254, 'z': 0.395,
}
OPTICAL_OFFSET = {
    ' ': 0.0, '.': 0.022, '-': -0.0109, '0': -0.0015, '1': 0.0082, '2': 0.0015,
    '3': -0.0013, '4': 0.003, '5': -0.0016, '6': -0.0003, '7': -0.0076, '8': -0.0025,
    '9': -0.0026, 'B': -0.0111, 'G': -0.0161, 'E': -0.0158, 'M': 0.0182, 'N': -0.0136,
    'P': -0.0132, 'R': -0.0191, 'U': -0.0023, 'W': -0.0109, 'a': 0.0206, 'b': -0.0095,
    'c': -0.001, 'd': 0.0142, 'e': 0.0136, 'f': 0.0896, 'g': 0.0005, 'h': 0.016,
    'i': 0.0088, 'l': 0.011, 'm': 0.0358, 'n': 0.016, 'o': 0.0137, 'p': 0.0175,
    'r': 0.0149, 's': 0.0069, 't': -0.003, 'u': 0.0188, 'z': 0.0012,
}


NUMERIC_OFFSET = {
    ".": -0.011, "0": -0.0213, "1": -0.0146, "2": -0.0109, "3": -0.0259,
    "4": -0.0217, "5": -0.0224, "6": -0.0187, "7": -0.0249, "8": -0.0223, "9": -0.0237,
}


def label(parent, content, x, y, size=28.4, anchor="middle", role="plot", rotation=0):
    advances = [size * ADVANCE.get(c, 0.52) for c in content]
    start = -sum(advances) * {"start": 0, "middle": 0.5, "end": 1}[anchor]
    offsets = NUMERIC_OFFSET if role == "numeric" else OPTICAL_OFFSET
    font_scale = .867 if role == "numeric" else .881
    positions = []
    for char, advance in zip(content, advances):
        positions.append(f"{start + size * offsets.get(char, 0):.3f}")
        start += advance
    transform = f"translate({x:.3f} {y:.3f}) rotate({rotation})"
    element(parent, "text", x=" ".join(positions), transform=transform,
            font_family=FONTS[role], font_size=size * font_scale).text = content


def gridline(parent, y):
    element(parent, "line", x1=LAYOUT["left"], x2=LAYOUT["right"], y1=y, y2=y,
            stroke=PALETTE["grid"], stroke_width=1.5)


def draw_plot(root):
    grid = element(root, "g", id="grid")
    axes = element(root, "g", id="axis-labels")
    bars = element(root, "g", id="workloads")
    base, unit = LAYOUT["baseline"], LAYOUT["unit"]
    for tick in range(0, 21, 5):
        y = base - tick * unit
        if tick:
            gridline(grid, y)
        label(axes, str(tick), 90.0, y + 8.02, anchor="end", role="numeric")
    label(axes, "Normalized runtime", 39.88, 264.48, anchor="start", rotation=-90)
    step = (LAYOUT["right"] - LAYOUT["left"]) / len(DATA)
    width = LAYOUT["bar_width"]
    for i, (name, values) in enumerate(DATA.items()):
        group = element(bars, "g", id=name)
        center = LAYOUT["left"] + (i + 0.5) * step
        label(group, name, center, LAYOUT["category_y"])
        for j, ((key, _, _), value) in enumerate(zip(SERIES, values)):
            series = element(group, "g", id=f"{name}-{key}")
            x = center + (j - len(values) / 2) * width
            y = base - value * unit
            rectangle(series, x, y, width, base - y, key, outlined=True)
            label(series, f"{value:.1f}", x + width / 2, y - LAYOUT["label_gap"],
                  role="numeric")
    gridline(element(root, "g", id="baseline"), base)


def draw_legend(root):
    legend = element(root, "g", id="legend")
    rectangle(legend, *LAYOUT["legend_box"], "paper", outlined=True)
    side = LAYOUT["swatch_size"]
    for key, name, x in SERIES:
        entry = element(legend, "g", id=f"legend-{key}")
        rectangle(entry, x, 30.67, side, side, key, outlined=True)
        label(entry, name, x + 19.35, 43.98, size=24.26, anchor="start",
              role="legend")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Normalized GEMM runtime by weight tensor mapping"
    rectangle(root, 0, 0, w, h, "paper")
    draw_plot(root)
    draw_legend(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
