"""Rebuild CAIS Figure 1 using SVG primitives in reference-pixel coordinates."""

from pathlib import Path
from math import atan2, degrees, hypot
import xml.etree.ElementTree as ET

PALETTE = dict(
    white="#ffffff",
    ink="#000000",
    tile="#fff2cc",
    collective="#deebf7",
    norm="#ededed",
    activation="#e7e6e6",
    gray="#a6a6a6",
    pull="#5b9bd5",
    push="#ed7d31",
    navy="#172c51",
    good="#00b050",
    bad="#d52323",
    comment="#009900",
    gather="#ffe9c1",
    global_bar="#ffaa11",
    load="#d7f4ff",
    local_bar="#e2f0d9",
    compute="#47caff",
    gain="#70ad47",
)
FONTS = dict(serif="Liberation Serif", mono="Liberation Mono", sans="Liberation Sans")
LAYOUT = dict(
    width=2168,
    height=1515,
    pipeline_rows=(68.2, 335.2),
    matrix_frames=(
        (950.7, 21.6, 1535.4, 283),
        (1553.4, 21.6, 2138, 283),
        (955.4, 300.7, 1540.2, 553),
        (1562, 298.6, 2146.6, 552.5),
    ),
    lower_frames=((34.3, 864.9, 1053.1, 1458.4), (1104.5, 864.4, 2122.9, 1458.9)),
)
svg = ET.Element("svg")


def color(key):
    return PALETTE.get(key, key)


def node(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None}
    )


def group(parent, name):
    return node(parent, "g", id=name)


def box(p, x, y, r, b, fill="none", stroke="ink", sw=3.2, rx=0, dash=None):
    return node(
        p,
        "rect",
        x=x,
        y=y,
        width=round(r - x, 3),
        height=round(b - y, 3),
        rx=rx,
        fill=color(fill),
        stroke=color(stroke),
        stroke_width=sw,
        stroke_dasharray=dash,
    )


def path(p, d, col="ink", sw=3.2, fill="none", dash=None):
    return node(
        p, "path", d=d, stroke=color(col), stroke_width=sw, fill=color(fill), stroke_dasharray=dash
    )


def line(p, x, y, X, Y, col="ink", sw=3.2, dash=None):
    return path(p, f"M{x} {y} L{X} {Y}", col, sw, dash=dash)


def dot(p, x, y, r, col):
    node(p, "circle", cx=x, cy=y, r=r, fill=color(col))


def txt(p, x, y, s, size=24, bold=False, italic=False, col="ink", anchor="middle", angle=0, font="serif"):
    t = node(
        p,
        "text",
        x=x,
        y=y,
        font_family=FONTS[font],
        font_size=size,
        font_weight="bold" if bold else None,
        font_style="italic" if italic else None,
        fill=color(col),
        text_anchor=anchor,
        transform=f"rotate({angle} {x} {y})" if angle else None,
    )
    t.text = s
    return t


def head(p, x, y, X, Y, col, length=15, width=7.5, notch=0.38):
    a, b = X - x, Y - y
    n = hypot(a, b)
    a, b = a / n, b / n
    pts = [
        (X, Y),
        (X - a * length - b * width, Y - b * length + a * width),
        (X - a * length * (1 - notch), Y - b * length * (1 - notch)),
        (X - a * length + b * width, Y - b * length - a * width),
    ]
    node(p, "polygon", points=" ".join(f"{u:.3f},{v:.3f}" for u, v in pts), fill=color(col))


def arrow(p, x, y, X, Y, col="ink", sw=3.2, length=15, width=7.5, notch=0.38):
    n = hypot(X - x, Y - y)
    k = length * (1 - notch) / n
    line(p, x, y, X - (X - x) * k, Y - (Y - y) * k, col, sw)
    head(p, x, y, X, Y, col, length, width, notch)


# Reference geometry. Each record stores x, y, width, height, fill, stroke,
# stroke width and (when used) corner radius, dash pattern and phase.
BOX_LAYOUT = {
    "basic-tp": {
        "attention-read": (85.0, 59.37, 184.18, 157.83, "none", "gray", 3.5, 10.0),
        "attention-write": (277.82, 58.78, 100.56, 159.39, "none", "pull", 3.5, 10.0),
        "ffn-read": (334.62, 59.2, 285.66, 158.97, "none", "pull", 3.5, 10.0),
        "ffn-write": (681.82, 60.3, 103.36, 157.5, "none", "gray", 3.82, 10.0),
        "output-write": (737.28, 60.3, 147.72, 157.02, "none", "gray", 3.5, 10.0),
        "input-margin": (29.32, 43.5, 68.18, 190.68, "white", "#bfbfbf", 0.8),
        "output-margin": (870.5, 42.5, 68.0, 190.68, "white", "#bfbfbf", 0.8),
        "attention-tp": (218.56, 51.52, 110.18, 175.18, "none", "ink", 3.1, 10.0, "12.9 10.05", 2.0),
        "ffn-tp": (570.06, 51.96, 162.06, 174.74, "none", "ink", 3.1, 10.0, "12.9 10.05", -4.0),
        "stage-0": (41.27, 68.27, 47.13, 141.61, "white", "ink", 3.2),
        "stage-1": (124.65, 68.27, 28.72, 141.61, "norm", "ink", 3.2),
        "stage-2": (178.15, 68.27, 28.84, 141.61, "collective", "ink", 3.2),
        "stage-3": (232.15, 68.27, 28.9, 141.73, "tile", "ink", 3.08),
        "stage-4": (285.77, 68.27, 28.78, 141.73, "tile", "ink", 3.2),
        "stage-5": (341.33, 68.27, 28.72, 141.61, "collective", "ink", 3.2),
        "stage-6": (394.73, 68.27, 28.84, 141.61, "activation", "ink", 3.2),
        "stage-7": (477.77, 68.27, 28.78, 141.61, "norm", "ink", 3.2),
        "stage-8": (531.15, 68.27, 28.9, 141.61, "collective", "ink", 3.08),
        "stage-9": (584.75, 68.27, 28.9, 141.73, "tile", "ink", 3.2),
        "stage-10": (638.27, 68.27, 28.78, 141.61, "activation", "ink", 3.2),
        "stage-11": (692.27, 68.27, 28.8, 141.73, "tile", "ink", 3.2),
        "stage-12": (745.77, 68.27, 28.8, 141.61, "collective", "ink", 3.2),
        "stage-13": (799.27, 68.27, 28.8, 141.61, "activation", "ink", 3.2),
        "stage-14": (889.35, 68.27, 47.25, 141.61, "white", "ink", 3.08),
    },
    "sequence-tp": {
        "attention-read": (169.84, 325.98, 99.16, 159.06, "none", "gray", 3.9, 10.0),
        "attention-write": (277.18, 325.98, 99.2, 159.12, "none", "pull", 3.5, 10.0),
        "ffn-read": (521.18, 327.12, 99.1, 159.26, "none", "pull", 3.5, 10.0),
        "ffn-write": (682.18, 327.18, 99.1, 159.32, "none", "gray", 3.7, 10.0),
        "attention-tp": (218.56, 318.34, 110.02, 175.36, "none", "ink", 3.1, 10.0, "12.9 10.05", 2.0),
        "ffn-tp": (570.06, 319.12, 161.94, 174.58, "none", "ink", 2.9, 10.0, "12.9 10.05", -3.0),
        "input-sp": (50.0, 319.66, 109.7, 175.24, "none", "ink", 3.1, 10.0, "12.9 10.05", 2.0),
        "middle-sp": (386.2, 318.14, 127.68, 175.18, "none", "ink", 3.1, 10.0, "12.9 10.05", 3.0),
        "output-sp": (793.86, 317.6, 130.14, 175.18, "none", "ink", 2.9, 10.0, "12.9 10.05", 4.0),
        "input-margin": (20.5, 312.62, 68.0, 190.88, "white", "#bfbfbf", 0.58),
        "output-margin": (880.5, 305.5, 68.0, 190.2, "white", "#bfbfbf", 0.7),
        "stage-0": (41.27, 335.39, 47.13, 141.67, "white", "ink", 3.2),
        "stage-1": (124.65, 335.39, 28.72, 141.67, "norm", "ink", 3.2),
        "stage-2": (178.15, 335.39, 28.84, 141.67, "collective", "ink", 3.2),
        "stage-3": (232.15, 335.39, 28.9, 141.67, "tile", "ink", 3.08),
        "stage-4": (285.77, 335.39, 28.78, 141.67, "tile", "ink", 3.2),
        "stage-5": (341.33, 335.39, 28.72, 141.67, "collective", "ink", 3.2),
        "stage-6": (394.73, 335.39, 28.84, 141.67, "activation", "ink", 3.2),
        "stage-7": (477.77, 335.39, 28.78, 141.67, "norm", "ink", 3.2),
        "stage-8": (531.15, 335.39, 28.9, 141.67, "collective", "ink", 3.08),
        "stage-9": (584.75, 335.39, 28.9, 141.67, "tile", "ink", 3.2),
        "stage-10": (638.27, 335.39, 28.78, 141.67, "activation", "ink", 3.2),
        "stage-11": (692.27, 335.39, 28.8, 141.67, "tile", "ink", 3.2),
        "stage-12": (745.77, 335.39, 28.8, 141.67, "collective", "ink", 3.2),
        "stage-13": (799.27, 335.39, 28.8, 141.67, "activation", "ink", 3.2),
        "stage-14": (889.35, 335.39, 47.25, 141.67, "white", "ink", 3.2),
    },
    "AR-GEMM": {
        "frame": (950.88, 21.6, 584.4, 261.22, "none", "ink", 3.2, 22.0),
        "channel": (1065.86, 37.4, 107.76, 204.98, "collective", "pull", 2.56, 13.0),
        "row-0-tile-0-frame": (965.6, 38.4, 90.22, 90.32, "tile", "ink", 3.08),
        "row-0-tile-1-frame": (1183.28, 37.4, 90.04, 90.68, "tile", "ink", 3.2),
        "row-0-tile-2-frame": (1304.4, 37.4, 90.22, 90.12, "none", "ink", 3.2, 0.0, "10 3.3", -11.0),
        "row-0-tile-2-part-0": (1304.4, 37.4, 45.58, 90.12, "tile", "ink", 3.0),
        "row-0-tile-3-frame": (1427.7, 37.4, 90.66, 90.24, "none", "ink", 3.08, 0.0, "10 3.3", -11.0),
        "row-0-tile-3-part-0": (1427.7, 37.4, 46.16, 90.12, "tile", "ink", 3.08),
        "equals-0-upper": (1401.78, 73.82, 20.4, 6.66, "white", "ink", 2.7),
        "equals-0-lower": (1401.78, 83.82, 20.4, 6.66, "white", "ink", 2.7),
        "row-1-tile-0-frame": (965.6, 152.8, 90.22, 90.32, "tile", "ink", 3.0),
        "row-1-tile-1-frame": (1183.28, 151.74, 90.04, 90.74, "tile", "ink", 3.2),
        "row-1-tile-2-frame": (1304.28, 151.74, 90.46, 90.06, "none", "ink", 3.2, 0.0, "10 3.3", -9.0),
        "row-1-tile-2-part-0": (1348.98, 151.74, 45.76, 90.18, "tile", "ink", 2.96),
        "row-1-tile-3-frame": (1427.58, 151.74, 90.58, 90.06, "none", "ink", 3.2, 0.0, "10 3.3", -8.0),
        "row-1-tile-3-part-0": (1472.18, 151.74, 45.98, 90.06, "tile", "ink", 3.0),
        "equals-1-upper": (1401.78, 188.7, 20.4, 6.7, "white", "ink", 2.5),
        "equals-1-lower": (1401.78, 198.82, 20.4, 6.7, "white", "ink", 2.7),
    },
    "GEMM-AR": {
        "frame": (1553.58, 21.6, 584.42, 261.22, "none", "ink", 3.2, 22.0),
        "channel": (1916.84, 38.52, 107.26, 204.86, "collective", "pull", 2.92, 13.0),
        "row-0-tile-0-frame": (1570.4, 37.8, 90.22, 90.32, "none", "ink", 3.2, 0.0, "10 3.3", -11.0),
        "row-0-tile-0-part-0": (1570.4, 37.98, 45.58, 89.9, "tile", "ink", 3.0),
        "row-0-tile-1-frame": (1690.58, 38.28, 90.16, 90.28, "none", "ink", 3.2, 0.0, "10 3.3", 5.0),
        "row-0-tile-1-part-0": (1690.58, 38.28, 90.16, 45.73, "tile", "ink", 3.2),
        "row-0-tile-2-frame": (1816.32, 38.28, 90.4, 90.4, "tile", "ink", 3.2),
        "row-0-tile-3-frame": (2033.7, 37.8, 90.22, 90.32, "tile", "ink", 3.2),
        "equals-0-upper": (1788.52, 76.82, 20.78, 6.66, "white", "ink", 2.7),
        "equals-0-lower": (1788.52, 86.82, 20.78, 6.28, "white", "ink", 2.7),
        "row-1-tile-0-frame": (1570.28, 152.26, 90.34, 90.02, "none", "ink", 3.2, 0.0, "10 3.3", -9.0),
        "row-1-tile-0-part-0": (1614.98, 152.26, 45.64, 90.26, "tile", "ink", 3.2),
        "row-1-tile-1-frame": (1690.7, 152.92, 90.04, 90.08, "none", "ink", 2.8, 0.0, "10 3.3", 9.0),
        "row-1-tile-1-part-0": (1690.58, 197.45, 90.16, 45.55, "tile", "ink", 3.2),
        "row-1-tile-2-frame": (1816.32, 152.92, 90.4, 90.16, "tile", "ink", 3.2),
        "row-1-tile-3-frame": (2033.7, 152.2, 90.22, 90.32, "tile", "ink", 3.2),
        "equals-1-upper": (1788.52, 191.82, 20.78, 6.66, "white", "ink", 2.7),
        "equals-1-lower": (1788.52, 201.82, 20.78, 6.66, "white", "ink", 2.7),
    },
    "AG-GEMM": {
        "frame": (955.58, 300.7, 584.44, 251.92, "none", "ink", 3.08, 22.0),
        "channel": (1068.42, 310.88, 107.28, 204.74, "collective", "pull", 2.92, 13.0),
        "row-0-tile-0-frame": (967.7, 310.7, 90.1, 90.2, "none", "ink", 3.0, 0.0, "10 3.3", 5.0),
        "row-0-tile-0-part-0": (967.7, 310.7, 90.1, 45.63, "tile", "ink", 2.96),
        "row-0-tile-1-frame": (1186.98, 310.7, 90.04, 90.08, "none", "ink", 3.0, 0.0, "10 3.3", 2.0),
        "row-0-tile-1-part-0": (1186.98, 310.7, 89.92, 45.25, "tile", "ink", 3.0),
        "row-0-tile-1-part-1": (1186.98, 355.23, 90.04, 45.55, "tile", "ink", 3.2),
        "row-0-tile-2-frame": (1306.7, 310.7, 90.58, 90.32, "none", "ink", 3.0, 0.0, "10 3.3", -11.0),
        "row-0-tile-2-part-0": (1306.7, 310.7, 46.1, 90.32, "tile", "ink", 3.0),
        "row-0-tile-3-frame": (1430.3, 310.7, 90.16, 90.32, "none", "ink", 3.0, 0.0, "10 3.3", -11.0),
        "row-0-tile-3-part-0": (1430.3, 310.7, 45.58, 90.32, "tile", "ink", 3.0),
        "equals-0-upper": (1403.9, 347.22, 20.4, 6.66, "white", "ink", 2.7),
        "equals-0-lower": (1403.9, 357.22, 20.4, 6.66, "white", "ink", 2.7),
        "row-1-tile-0-frame": (967.7, 425.1, 90.1, 90.32, "none", "ink", 3.2, 0.0, "10 3.3", 9.0),
        "row-1-tile-0-part-0": (967.7, 469.75, 90.1, 45.67, "tile", "ink", 3.2),
        "row-1-tile-1-frame": (1186.98, 425.34, 90.04, 90.08, "none", "ink", 3.2, 0.0, "10 3.3", 10.0),
        "row-1-tile-1-part-0": (1186.98, 425.34, 90.04, 45.01, "tile", "ink", 3.0),
        "row-1-tile-1-part-1": (1186.98, 469.75, 90.04, 45.67, "tile", "ink", 3.2),
        "row-1-tile-2-frame": (1306.34, 425.1, 90.96, 90.2, "none", "ink", 2.92, 0.0, "10 3.3", -9.0),
        "row-1-tile-2-part-0": (1351.22, 425.1, 46.08, 90.32, "tile", "ink", 3.2),
        "row-1-tile-3-frame": (1430.3, 425.1, 90.22, 90.2, "none", "ink", 3.2, 0.0, "10 3.3", -9.0),
        "row-1-tile-3-part-0": (1474.78, 425.1, 45.74, 90.32, "tile", "ink", 3.2),
        "equals-1-upper": (1403.9, 462.86, 20.22, 6.1, "white", "ink", 2.94),
        "equals-1-lower": (1403.9, 472.86, 20.22, 6.1, "white", "ink", 2.7),
    },
    "GEMM-RS": {
        "frame": (1562.0, 298.72, 584.42, 253.84, "none", "ink", 3.2, 22.0),
        "channel": (1919.52, 311.52, 107.8, 204.68, "collective", "pull", 3.0, 13.0),
        "row-0-tile-0-frame": (1573.1, 310.62, 90.78, 90.3, "none", "ink", 3.4, 0.0, "10 3.3", -11.0),
        "row-0-tile-0-part-0": (1573.1, 310.62, 46.04, 90.3, "tile", "ink", 3.4),
        "row-0-tile-1-frame": (1693.7, 311.18, 89.98, 90.42, "none", "ink", 3.0, 0.0, "10 3.3", 5.0),
        "row-0-tile-1-part-0": (1693.82, 311.18, 89.98, 45.71, "tile", "ink", 3.0),
        "row-0-tile-2-frame": (1819.2, 311.18, 90.1, 90.3, "none", "ink", 3.0, 0.0, "10 3.3", 2.0),
        "row-0-tile-2-part-0": (1819.2, 311.18, 90.1, 45.59, "tile", "ink", 3.0),
        "row-0-tile-2-part-1": (1819.2, 355.87, 90.1, 45.61, "tile", "ink", 3.08),
        "row-0-tile-3-frame": (2035.7, 311.18, 90.22, 90.3, "none", "ink", 3.0, 0.0, "10 3.3", 5.0),
        "row-0-tile-3-part-0": (2035.82, 311.18, 90.22, 45.71, "tile", "ink", 3.0),
        "equals-0-upper": (1791.5, 349.78, 20.52, 6.7, "white", "ink", 2.7),
        "equals-0-lower": (1791.5, 359.78, 20.4, 6.82, "white", "ink", 2.5),
        "row-1-tile-0-frame": (1573.1, 425.2, 90.7, 90.0, "none", "ink", 3.0, 0.0, "10 3.3", 5.0),
        "row-1-tile-0-part-0": (1617.7, 425.2, 46.1, 90.0, "tile", "ink", 3.0),
        "row-1-tile-1-frame": (1693.7, 425.58, 90.22, 90.18, "none", "ink", 3.2, 0.0, "10 3.3", 9.0),
        "row-1-tile-1-part-0": (1693.7, 470.27, 90.1, 45.49, "tile", "ink", 2.96),
        "row-1-tile-2-frame": (1819.2, 425.58, 90.1, 90.18, "none", "ink", 3.2, 0.0, "10 3.3", 2.0),
        "row-1-tile-2-part-0": (1819.2, 425.58, 90.1, 45.05, "tile", "ink", 3.2),
        "row-1-tile-2-part-1": (1819.2, 470.27, 90.1, 45.49, "tile", "ink", 3.08),
        "row-1-tile-3-frame": (2035.94, 425.58, 89.98, 90.18, "none", "ink", 2.8, 0.0, "10 3.3", 9.0),
        "row-1-tile-3-part-0": (2035.7, 470.27, 90.22, 45.49, "tile", "ink", 3.2),
        "equals-1-upper": (1791.62, 465.1, 20.28, 6.8, "white", "ink", 2.9),
        "equals-1-lower": (1791.5, 475.1, 20.52, 6.58, "white", "ink", 2.7),
    },
    "load-diagram": {
        "gpu-0-frame": (1755.88, 913.4, 153.74, 199.02, "white", "navy", 2.6, 26.0),
        "gpu-0-sm-0": (1770.46, 929.1, 56.22, 58.9, "tile", "navy", 2.6, 10.0),
        "gpu-0-sm-1": (1838.1, 929.63, 56.78, 59.25, "tile", "navy", 2.8, 10.0),
        "gpu-0-dram": (1769.5, 1043.04, 126.54, 53.46, "tile", "navy", 2.6, 9.0),
        "gpu-1-frame": (1937.9, 913.4, 153.7, 199.02, "white", "navy", 2.6, 26.0),
        "gpu-1-sm-0": (1951.98, 929.1, 56.84, 58.78, "tile", "navy", 2.6, 10.0),
        "gpu-1-sm-1": (2020.3, 929.63, 56.18, 59.37, "tile", "navy", 2.6, 10.0),
        "gpu-1-dram": (1951.48, 1043.04, 126.54, 53.58, "tile", "navy", 2.6, 9.0),
    },
    "multicast-diagram": {
        "gpu-0-frame": (676.84, 913.9, 154.16, 197.98, "white", "navy", 2.6, 26.0),
        "gpu-0-sm-0": (690.88, 929.12, 56.72, 58.9, "tile", "navy", 2.6, 10.0),
        "gpu-0-sm-1": (759.14, 930.13, 56.74, 58.89, "tile", "navy", 2.6, 10.0),
        "gpu-0-dram": (690.36, 1042.52, 126.54, 52.96, "tile", "navy", 2.6, 9.0),
        "gpu-1-frame": (859.38, 913.9, 154.1, 197.98, "white", "navy", 2.6, 26.0),
        "gpu-1-sm-0": (873.54, 929.12, 56.54, 58.9, "tile", "navy", 2.6, 10.0),
        "gpu-1-sm-1": (941.62, 930.13, 56.74, 58.83, "tile", "navy", 2.6, 10.0),
        "gpu-1-dram": (872.9, 1042.52, 126.48, 52.96, "tile", "navy", 2.6, 9.0),
    },
    "nvls-timeline": {
        "legend-gather": (321.32, 1232.78, 62.48, 28.34, "gather", "ink", 1.0),
        "legend-global_bar": (321.88, 1272.68, 61.92, 31.0, "global_bar", "ink", 1.0),
        "legend-load": (321.88, 1312.44, 61.32, 29.44, "load", "ink", 1.0),
        "legend-local_bar": (322.34, 1352.4, 60.86, 27.82, "local_bar", "ink", 1.0),
        "legend-compute": (322.34, 1389.72, 60.86, 28.3, "compute", "ink", 1.0),
        "sm-0-gather": (569.52, 1211.3, 224.18, 34.52, "gather", "ink", 0.98),
        "sm-0-wave-0-load": (837.92, 1211.3, 17.56, 34.52, "load", "ink", 1.05),
        "sm-0-wave-0-local_bar": (855.18, 1211.3, 8.34, 34.52, "local_bar", "ink", 1.05),
        "sm-0-wave-0-compute": (862.2, 1211.3, 46.66, 34.52, "compute", "ink", 1.05),
        "sm-0-wave-1-load": (912.68, 1211.3, 16.9, 34.52, "load", "ink", 0.93),
        "sm-0-wave-1-local_bar": (929.22, 1211.3, 8.1, 34.52, "local_bar", "ink", 1.05),
        "sm-0-wave-1-compute": (936.78, 1211.3, 46.42, 34.52, "compute", "ink", 1.05),
        "sm-1-gather": (569.4, 1255.72, 224.42, 34.82, "gather", "ink", 0.9),
        "sm-1-wave-0-load": (837.92, 1256.22, 17.26, 34.7, "load", "ink", 1.05),
        "sm-1-wave-0-local_bar": (855.0, 1256.22, 8.4, 35.26, "local_bar", "ink", 0.93),
        "sm-1-wave-0-compute": (862.2, 1256.22, 46.66, 34.7, "compute", "ink", 1.05),
        "sm-1-wave-1-load": (912.68, 1256.22, 16.9, 34.7, "load", "ink", 1.05),
        "sm-1-wave-1-local_bar": (929.22, 1256.22, 8.1, 35.26, "local_bar", "ink", 1.05),
        "sm-1-wave-1-compute": (936.78, 1256.22, 46.42, 34.7, "compute", "ink", 1.05),
        "sm-2-gather": (568.98, 1299.22, 224.16, 34.76, "gather", "ink", 1.1),
        "sm-2-wave-0-load": (837.5, 1298.7, 18.1, 34.82, "load", "ink", 0.85),
        "sm-2-wave-0-local_bar": (854.78, 1298.82, 8.14, 35.26, "local_bar", "ink", 1.05),
        "sm-2-wave-0-compute": (862.32, 1299.18, 45.88, 34.9, "compute", "ink", 1.05),
        "sm-2-wave-1-load": (911.9, 1298.82, 17.62, 35.26, "load", "ink", 1.05),
        "sm-2-wave-1-local_bar": (929.18, 1299.18, 8.02, 34.9, "local_bar", "ink", 1.05),
        "sm-2-wave-1-compute": (936.72, 1299.18, 46.06, 34.9, "compute", "ink", 1.05),
        "sm-3-gather": (568.88, 1343.42, 224.02, 34.7, "gather", "ink", 0.9),
        "sm-3-wave-0-load": (837.5, 1344.5, 17.02, 34.7, "load", "ink", 0.85),
        "sm-3-wave-0-local_bar": (854.22, 1344.5, 8.7, 34.7, "local_bar", "ink", 1.05),
        "sm-3-wave-0-compute": (862.32, 1344.5, 45.88, 34.7, "compute", "ink", 1.05),
        "sm-3-wave-1-load": (911.9, 1344.5, 17.62, 34.7, "load", "ink", 1.05),
        "sm-3-wave-1-local_bar": (928.8, 1344.5, 8.16, 34.7, "local_bar", "ink", 1.05),
        "sm-3-wave-1-compute": (936.72, 1344.5, 46.18, 34.7, "compute", "ink", 0.97),
        "global-barrier": (793.36, 1211.18, 40.52, 167.52, "global_bar", "ink", 1.0),
        "nvlink-gather": (569.52, 1388.78, 224.0, 34.42, "gather", "ink", 1.1),
    },
    "cais-timeline": {
        "legend-load": (1362.2, 1267.4, 61.4, 30.9, "load", "ink", 1.0),
        "legend-local_bar": (1362.2, 1308.76, 61.4, 28.9, "local_bar", "ink", 1.0),
        "legend-compute": (1362.7, 1347.68, 60.9, 28.92, "compute", "ink", 1.0),
        "sm-0-wave-0-load": (1636.0, 1213.72, 59.44, 34.7, "load", "ink", 0.93),
        "sm-0-wave-0-local_bar": (1694.18, 1213.72, 8.0, 34.7, "local_bar", "ink", 1.05),
        "sm-0-wave-0-compute": (1702.18, 1213.72, 46.12, 34.82, "compute", "ink", 0.85),
        "sm-0-wave-1-load": (1752.48, 1213.72, 58.78, 34.7, "load", "ink", 0.93),
        "sm-0-wave-1-local_bar": (1810.68, 1213.72, 8.14, 34.7, "local_bar", "ink", 1.05),
        "sm-0-wave-1-compute": (1818.82, 1213.72, 45.86, 34.7, "compute", "ink", 0.93),
        "sm-1-wave-0-load": (1694.3, 1258.0, 58.0, 35.08, "load", "ink", 1.05),
        "sm-1-wave-0-local_bar": (1752.04, 1257.88, 8.3, 34.76, "local_bar", "ink", 0.85),
        "sm-1-wave-0-compute": (1759.68, 1258.0, 46.24, 35.08, "compute", "ink", 1.05),
        "sm-1-wave-1-load": (1811.32, 1258.0, 58.0, 34.52, "load", "ink", 0.93),
        "sm-1-wave-1-local_bar": (1868.98, 1258.0, 8.62, 34.52, "local_bar", "ink", 0.93),
        "sm-1-wave-1-compute": (1876.78, 1258.0, 46.2, 34.52, "compute", "ink", 0.93),
        "sm-2-wave-0-load": (1634.9, 1301.38, 59.44, 34.88, "load", "ink", 0.97),
        "sm-2-wave-0-local_bar": (1693.28, 1301.5, 8.14, 34.64, "local_bar", "ink", 0.93),
        "sm-2-wave-0-compute": (1701.08, 1301.5, 46.2, 34.64, "compute", "ink", 0.93),
        "sm-2-wave-1-load": (1751.8, 1301.38, 57.9, 34.88, "load", "ink", 0.97),
        "sm-2-wave-1-local_bar": (1809.7, 1301.38, 7.78, 34.88, "local_bar", "ink", 0.85),
        "sm-2-wave-1-compute": (1817.6, 1301.38, 46.1, 34.76, "compute", "ink", 0.97),
        "sm-3-wave-0-load": (1693.2, 1345.98, 58.0, 34.7, "load", "ink", 1.05),
        "sm-3-wave-0-local_bar": (1751.58, 1345.42, 8.14, 35.26, "local_bar", "ink", 1.05),
        "sm-3-wave-0-compute": (1758.82, 1345.98, 46.56, 34.7, "compute", "ink", 1.05),
        "sm-3-wave-1-load": (1810.22, 1345.42, 58.24, 34.9, "load", "ink", 1.05),
        "sm-3-wave-1-local_bar": (1868.22, 1345.42, 8.28, 34.9, "local_bar", "ink", 1.05),
        "sm-3-wave-1-compute": (1875.68, 1345.42, 47.02, 34.9, "compute", "ink", 0.93),
        "nvlink-load-0": (1636.0, 1388.7, 59.44, 34.98, "load", "ink", 1.1),
        "nvlink-load-1": (1694.18, 1388.7, 58.0, 34.98, "load", "ink", 1.1),
        "nvlink-load-2": (1752.0, 1388.7, 58.0, 34.62, "load", "ink", 1.1),
        "nvlink-load-3": (1809.82, 1388.7, 58.0, 34.62, "load", "ink", 0.98),
    },
}


def component_box(parent, role):
    """Draw a measured component with its editable layer-specific ID."""
    key = parent.get("id")
    x, y, w, h, fill, stroke, weight, *options = BOX_LAYOUT[key][role]
    radius, dash, phase = options + [0, None, 0][len(options) :]
    shape = box(parent, x, y, x + w, y + h, fill, stroke, weight, radius, dash)
    shape.set("id", f"{key}-{role}")
    if phase:
        shape.set("stroke-dashoffset", str(phase))
    return shape


def pipeline(i):
    sp = bool(i)
    p = group(svg, ["basic-tp", "sequence-tp"][i])
    y = LAYOUT["pipeline_rows"][i]
    mid = y + 70.9
    for role in BOX_LAYOUT[p.get("id")]:
        if not role.startswith("stage-"):
            component_box(p, role)
    xs = [41, 124.5, 178, 232, 285.5, 341, 394.7, 477.5, 531, 584.6, 638, 692.2, 745.7, 799.2, 889.2]
    labels = [
        "Input",
        "LayerNorm",
        "g" if sp else "f",
        "Self Attention",
        "Linear",
        "g" if sp else "f",
        "Dropout",
        "LayerNorm",
        "g" if sp else "f",
        "Linear",
        "GeLU",
        "Linear",
        "g" if sp else "f",
        "Dropout",
        "Output",
    ]
    for j, (x, s) in enumerate(zip(xs, labels)):
        w = 47 if j in (0, 14) else 29.2
        if j < 14:
            end = xs[j + 1]
            if j in (6, 13):
                add = 450.3 if j == 6 else 859.4
                arrow(p, x + w, mid, add - 8, mid, length=9, width=4.8, notch=0)
                arrow(p, add + 8, mid, end, mid, length=9, width=4.8, notch=0)
            else:
                arrow(p, x + w, mid, end, mid, length=9, width=4.8, notch=0)
        component_box(p, f"stage-{j}")
        cx = x + w / 2
        if j in (0, 14):
            txt(p, cx + 5.3, mid, "Transformer", 19, angle=90)
            txt(p, cx - 18, mid, "Layer " + s, 19, angle=90)
        elif j in (2, 5, 8, 12):
            txt(p, cx, mid + 6, s, 21, italic=True)
            if j in (2, 8):
                line(p, cx - 7, mid - 8.5, cx + 7, mid - 8.5, sw=1)
        else:
            txt(p, cx - 6.7, mid, s, 20, j in (3, 4, 9, 11), angle=90)
    for x, X in [(105.4, 450.35), (463.4, 859.4)]:
        path(p, f"M{x} {mid} V{y + (188.5 if x < 200 else 187.95)} H{X} V{mid + 13}")
        head(p, X, mid + 20, X, mid + 8, "ink", 9, 4.8, 0)
        dot(p, X, mid, 9, "ink")
        dot(p, X, mid, 7.3, "#ffff00")
        line(p, X - 7, mid, X + 7, mid, sw=1.5)
        line(p, X, mid - 7, X, mid + 7, sw=1.5)
    tags = ["AG-GEMM", "GEMM-RS"] if sp else ["AR-GEMM", "GEMM-AR"]
    for x, j, c in [(218, 0, "gray"), (329, 1, "pull"), (570, 0, "pull"), (735, 1, "gray")]:
        txt(p, x, y - 20.9, tags[j], 20.5, True, col=c)
    for x in [274, 651]:
        txt(p, x, y + 178.6 if not sp else y + 176, "Tensor Parallel", 20.4, True)
    if sp:
        for x in [99, 448, 854]:
            txt(p, x, 511.4, "Sequence Parallel", 20, True)
    txt(
        p,
        455 if not sp else 479,
        281.2 if not sp else 552.9,
        [
            "(a) Basic Tensor Parallelism (Basic TP)",
            "(b) Tensor Parallelism with Sequence Parallelism (TP with SP)",
        ][i],
        31,
        True,
    )


def tile(p, x, y, s, partition, idx, column):
    prefix = f"row-{idx}-tile-{column}"
    component_box(p, prefix + "-frame")
    w = 90.4
    h = 90.5
    if partition == "full":
        txt(p, x + w / 2, y + 54.8, s, 22.4)
        return
    for j, lab in enumerate(s if isinstance(s, list) else [s]):
        part = j if isinstance(s, list) else idx
        l = x + (w / 2 * part if partition == "vertical" else 0)
        t = y + (h / 2 * part if partition == "horizontal" else 0)
        r = l + w / (2 if partition == "vertical" else 1)
        b = t + h / (2 if partition == "horizontal" else 1)
        component_box(p, prefix + f"-part-{j}")
        txt(p, (l + r) / 2, (t + b) / 2 + 7.6, lab, 22.4)


def matrix(i):
    name = ["AR-GEMM", "GEMM-AR", "AG-GEMM", "GEMM-RS"][i]
    p = group(svg, name)
    l, t, r, b = LAYOUT["matrix_frames"][i]
    component_box(p, "frame")
    xs = [
        [965.6, 1183.1, 1304.4, 1427.7],
        [1570.4, 1690.4, 1816.5, 2033.7],
        [967.7, 1186.8, 1306.4, 1430.3],
        [1573.1, 1693.7, 1818.9, 2035.7],
    ][i]
    channel = [(1065.8, 1173.5), (1916.6, 2024.1), (1068.6, 1175.7), (1919.7, 2027.7)][i]
    y0 = [37.4, 37.8, 310.7, 310.8][i]
    y1 = y0 + 114.4
    a, z = channel
    component_box(p, "channel")
    for j, y in enumerate((y0, y1)):
        n = str(j)
        cells = [
            [("PA_" + n, "full"), ("A", "full"), ("B" + n, "vertical"), ("C" + n, "vertical")],
            [("A" + n, "vertical"), ("B" + n, "horizontal"), ("PC_" + n, "full"), ("C", "full")],
            [
                ("A" + n, "horizontal"),
                (["A0", "A1"], "horizontal"),
                ("B" + n, "vertical"),
                ("C" + n, "vertical"),
            ],
            [
                ("A" + n, "vertical"),
                ("B" + n, "horizontal"),
                (["PC0_" + n, "PC1_" + n], "horizontal"),
                ("C" + n, "horizontal"),
            ],
        ][i]
        for k, (lab, partition) in enumerate(cells):
            dy = 1 if (i < 2 and k == 0 and i == 0) else 0
            tile(p, xs[k], y + dy, lab, partition, j, k)
        # Outlined arithmetic marks are shapes in the reference slide.
        centers = [
            (1288.6, 1411.8, 82.2),
            (1675.4, 1798.6, 85.0),
            (1291.2, 1414.1, 355.4),
            (1678.4, 1801.7, 358.5),
        ]
        mx, _, my = centers[i]
        my += j * [115.7, 115.2, 116.9, 115.8][i]
        icon = node(p, "g", transform=f"translate({mx} {my}) rotate(45)")
        path(icon, "M-9.7 -3 H-3 V-9.7 H3 V-3 H9.7 V3 H3 V9.7 H-3 V3 H-9.7 Z", "ink", 2.8, "white")
        for side in ["upper", "lower"]:
            component_box(p, f"equals-{j}-{side}")
    start, end = [(1041.7, 1207.5), (1890.7, 2056.6), (1042.4, 1208.7), (1893.7, 2060.1)][i]
    sy = y0 + (22.6 if i >= 2 else 45.6)
    bottom = [199.6, 197.7, 492.9, 450.4][i]
    ey = [95.7, 94.2, 378.8, 346.7][i]
    kind = "Read" if i % 2 == 0 else "Write"
    for y, Y in [(sy, sy), (bottom, ey)]:
        dot(p, start, y, 4.7, "pull")
        arrow(p, start, y, end, Y, "pull", 3.4, 15.8, 8)
    txt(p, (a + z) / 2, sy + 17, "Local " + kind, 21.8, True)
    angle = degrees(atan2(ey - bottom, end - start))
    txt(p, (a + z) / 2, (ey + bottom) / 2 - 3, "Remote " + kind, 21.8, True, angle=angle)
    labels = [["AllReduce"], ["AllReduce"], ["AllGather"], ["Reduce-", "Scatter"]][i]
    for j, s in enumerate(reversed(labels)):
        txt(p, (a + z) / 2, y1 + 69 - j * 28, s, 24.5, True, True)
    txt(p, (l + r) / 2, b - 5.7, f"({chr(99 + i)}) {name}", 31.2, True)


def table(p, xs, ys):
    box(p, xs[0], ys[0], xs[-1], ys[-1])
    for x in xs[1:-1]:
        line(p, x, ys[0], x, ys[-1])
    for y in ys[1:-1]:
        if len(xs) == 3 and p.get("id") == "existing-primitives":
            line(p, xs[0], y - 0.35, xs[1], y - 0.35)
            line(p, xs[1], y + 0.55, xs[-1], y + 0.55)
        else:
            line(p, xs[0], y, xs[-1], y)


def comparisons():
    p = group(svg, "existing-primitives")
    txt(p, 411, 610.4, "(g) Existing NVLink SHARP Primitives", 31.3, True)
    # The last column is offset slightly in the source slide.
    table(p, [23.8, 263.1, 558.4], [623.88, 668.85, 714.4, 759.95, 805.28])
    table(p, [558.4, 797.75], [625.1, 670.75, 716.1, 761.35, 806.6])
    for i, row in enumerate(
        [
            ("Primitives", "Accelerated Collective Op", "Comm. Mode"),
            ("multimem.st", "AllGather", "Push"),
            ("multimem.ld_reduce", "Reduce-Scatter", "Pull"),
            ("multimem.red", "AllReduce", "Push"),
        ]
    ):
        for j, s in enumerate(row):
            txt(
                p,
                [145, 408, 680][j],
                654 + i * 45.3 + (2 if j == 2 else 0),
                s,
                24.5,
                j == 2,
                col="push" if j == 2 else "ink",
            )
    p = group(svg, "tp-requirements")
    txt(p, 1176, 615.3, "(h) Tensor Parallelism Requirement", 31.3, True)
    box(p, 863.82, 622.4, 1499.6, 807.74)
    line(p, 1168.2, 622.4, 1168.2, 807.8)
    line(p, 1015.9, 659.6, 1015.9, 807.8)
    for i, y in enumerate([659.75, 696.6, 733.75, 770.45]):
        line(p, 1016 if i % 2 else 864, y, 1499.6, y)
    txt(p, 1021.5, 648, "TP Operation", 24.5)
    txt(p, 1334.8, 649.3, "Required Memory Semantics", 24.5, True)
    for i, row in enumerate(["AG-GEMM", "GEMM-RS", "AR-GEMM", "GEMM-AR"]):
        txt(p, 1092.2, 686.2 + i * 37.1, row, 24.4)
        txt(p, 1331.2, 685.1 + i * 37.1, ["Read Memory", "Write Memory"][i % 2], 24.6, True)
    for i, s in enumerate(["TP with SP", "Basic TP"]):
        txt(p, 941, 706.6 + 70.6 * i, s, 24.2)
    p = group(svg, "proposed-primitives")
    txt(p, 1883.4, 613.4, "(i) Our Proposal", 31.3, True)
    table(p, [1641.22, 1880.9, 2120.2], [622.9, 684.35, 746.2, 807.74])
    for i, row in enumerate([("Primitives", "Comm. Mode"), ("ld.cais", "Pull"), ("red.cais", "Push")]):
        for j, s in enumerate(row):
            txt(p, [1758, 2002][j], 663.5 + i * 61, s, 31, j == 1, col="pull" if j else "ink")
    p = group(svg, "primitive-matches")
    for x, y, X, Y in [(710, 691.5, 1249, 676.5), (705, 736.8, 1246, 714), (710, 781.8, 1249, 751.2)]:
        line(p, x + 9, y, X - 9, Y, "push", 3.2)
        head(p, X, Y, x, y, "push")
        head(p, x, y, X, Y, "push")
    for i in range(3):
        x, y = 830.6, 670.4 + 52.6 * i
        path(p, f"M{x + 22} {y - 5} A23.4 23.4 0 1 1 {x + 7} {y - 22}", "bad", 2.3)
        cross = node(p, "g", transform=f"translate({x} {y})")
        path(
            cross,
            "M-12 -14 L-10 -16 Q-3 -12 1 -8 L11 -16 L13 -14 L5 -3 L15 11 L8 16 L0 3 L-8 16 L-14 11 L-4 -3 Z",
            "none",
            0,
            "bad",
        )
    for d, start, end, control1, control2 in [
        (
            "M1485 677 C1506 651 1541 654 1680 680 L1907 723",
            (1485, 677),
            (1907, 723),
            (1504, 652),
            (1870, 715),
        ),
        ("M1486 765 C1533 687 1544 677 1642 676", (1486, 765), None, (1504, 740), None),
        ("M1485 714 C1534 793 1554 816 1675 816", (1485, 714), None, (1504, 742), (1870, 784)),
        ("M1483 790 C1591 840 1660 815 1907 775", (1483, 790), (1907, 775), (1508, 800), (1870, 783)),
    ]:
        path(p, d, "good", 3)
        head(p, *control1, *start, "good")
        if end:
            head(p, *control2, *end, "good")
    for y in [651, 717.5, 776, 833.5]:
        x = 1543
        path(p, f"M{x + 22} {y - 5} A22 22 0 1 1 {x + 7} {y - 21}", "good", 2.1)
        path(
            p,
            f"M{x - 15} {y - 1} l4 -4 9 7 Q{x + 7} {y - 10} {x + 18} {y - 17} l2 2 Q{x + 8} {y - 1} {x - 1} {y + 14} Z",
            "none",
            0,
            "good",
        )


CODE = [
    [
        "__global__ AG_GEMM_MultimemSt(......) {",
        "  // Perform AllGather with multimem.st",
        "  AllGather_MultimemSt();",
        "  // Guarantee remote GPU has pushed data to local DRAM",
        "  Global_Barrier();",
        "  // Load data to shared memory from local DRAM",
        "  Local_Load();",
        "  // Guarantee data has been in shared memory",
        "  Local_Barrier();",
        "  // Perform computation with data in shared memory",
        "  Computation();",
        "  // ......",
        "}",
    ],
    [
        "__global__ AG_GEMM_Load(......) {",
        "  // Directly read remote data to shared memory with load",
        "  Remote_Load();",
        "  // Load data to shared memory from local DRAM",
        "  Local_Load();",
        "  // Guarantee data has been in shared memory",
        "  Local_Barrier();",
        "  // Perform computation with data in shared memory",
        "  Computation();",
        "  // ......",
        "}",
    ],
]


def badge(p, x, y, n, r):
    node(p, "ellipse", cx=x, cy=y, rx=r, ry=r * 0.93, fill=color("push"))
    txt(p, x, y + r * 0.6, str(n), r * 1.65, True, col="white")


def gpu_pair(p, i):
    x, y = (675.9, 914.1) if not i else (1755.6, 913.6)
    dx = 182.6
    for j in range(2):
        l = x + dx * j
        txt(p, l + 77, y - 10, "GPU " + str(j), 24.7)
        if i:
            l -= j * 1.0
        component_box(p, f"gpu-{j}-frame")
        for k in range(2):
            a = l + 14.9 + k * 68.2
            component_box(p, f"gpu-{j}-sm-{k}")
            txt(p, a + 28.5, y + 52, "SM", 24.6)
        component_box(p, f"gpu-{j}-dram")
        txt(p, l + 77.5, y + 164.5, "DRAM", 24.5)
    cx = x + 168.7
    cy = y + 104.5
    path(p, f"M{cx - 31} {cy} l20 -20 v10 h22 v-10 l20 20 -20 20 v-10 h-22 v10 Z", "ink", 1.6, "tile")
    c = "pull" if i else "push"
    if not i:
        for a in [x + 43.4, x + 295.6]:
            arrow(p, a, y + 134, a, y + 67, c)
        for a, b in [(x + 108.8, x + 239.4), (x + 225.8, x + 108.8)]:
            h = y + (99 if b > a else 107)
            path(p, f"M{a} {y + 73} V{h} H{b} V{y + 126}", c, 3.3)
            head(p, b, y + 121, b, y + 135, c)
        for a, b, n in [(844.6, 988.6, 1), (696, 1011.4, 2), (992.4, 1013.6, 2)]:
            badge(p, a, b, n, 14.3)
    else:
        for a, b in [(1864.4, 2048.6), (1983.5, 1798.1)]:
            h = 1024 if b > a else 1013.3
            path(p, f"M{a} 1049.5 V{h} H{b} V990", c, 3.3)
            head(p, b, 1000, b, 981, c)
    a = x + 77
    path(p, f"M{a} {y + 224} C{a + 7} {y + 141} {cx - 16} {y + 200} {cx} {cy + 12}", c, 1.6, dash="7 5")
    head(p, cx - 2, cy + 21, cx, cy + 10, c, 10, 4)
    start = 1797.5 if i else 722.2
    t = txt(p, start, 1153.4 if i else 1158.2, "", 24.5, anchor="start")
    node(t, "tspan", fill=color(c), font_weight="bold").text = "Load (Pull)" if i else "Store (Push)"
    node(t, "tspan").text = " Remote Data" if i else " for Multicast"


def timeline(p, i):
    if i:
        labels = ["Remote_Load", "Local_Barrier", "Computation"]
        colors = ["load", "local_bar", "compute"]
    else:
        labels = ["AllGather_MultimemSt", "Global_Barrier", "Local_Load", "Local_Barrier", "Computation"]
        colors = ["gather", "global_bar", "load", "local_bar", "compute"]
    for j, (s, col) in enumerate(zip(labels, colors)):
        y = (1289 if i else 1243) + j * (42 if i else 39.7)
        txt(p, 1187.8 if i else 94.8, y, s, 18.8, font="mono", anchor="start")
        component_box(p, "legend-" + col)
    for j, s in enumerate(["SM0-GPU0", "SM1-GPU0", "SM0-GPU1", "SM1-GPU1", "NVLink"]):
        txt(
            p,
            (1561 if i else 500),
            ([1239, 1284.5, 1327, 1372.3, 1409.8] if i else [1235.2, 1280.3, 1323, 1368.2, 1414.5])[j],
            s,
            24.5,
        )
    for role in BOX_LAYOUT[p.get("id")]:
        if not role.startswith("legend-"):
            component_box(p, role)
    if i:
        for a in [1923.5, 2050]:
            line(p, a, 1209, a, 1440, "gain", 3.4, "10 3")
        arrow(p, 2050, 1319.3, 1923.5, 1319.3, "gain")
    X, Y = (2103, 1440.9) if i else (999.4, 1432.9)
    arrow(p, 1636 if i else 569.3, Y, X, Y, sw=2.7, length=13, width=6.7, notch=0)
    txt(p, X - 30, Y - 15 if not i else Y - 10, "time", 24.3)


def execution(i):
    p = group(svg, ["existing-execution", "proposed-execution"][i])
    l, t, r, b = LAYOUT["lower_frames"][i]
    box(p, l, t, r, b)
    divider = 1743.5 if i else 656.1
    line(p, divider, 879.4, divider, 1196.5, sw=3.1, dash="10 3.12")
    divider_y = 1196.0 if i else 1196.55
    line(p, l, divider_y, r, divider_y, dash="10 3.115")
    q = group(p, ["nvls-code", "cais-code"][i])
    for j, s in enumerate(CODE[i]):
        x = 1113.8 if i else 44.5
        y = (926.5 if i else 899.5) + j * 23.55
        t = txt(
            q,
            x,
            y,
            s,
            19.45,
            j in ([2] if i else [2, 4, 6]),
            col="comment" if "//" in s else "ink",
            anchor="start",
            font="mono",
        )
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.set("transform", f"translate({x} 0) scale(.925 1) translate({-x} 0)")
    if not i:
        badge(p, 331.4, 942, 1, 11.2)
        badge(p, 224, 1035.7, 2, 11.2)
    gpu_pair(group(p, ["multicast-diagram", "load-diagram"][i]), i)
    timeline(group(p, ["nvls-timeline", "cais-timeline"][i]), i)
    t = txt(p, 1611.5 if i else 538, 1487.8, "", 31.2, True)
    node(t, "tspan").text = "(k) Our Proposal: " if i else "(j) Existing NVLink SHARP : "
    node(t, "tspan", fill=color("pull" if i else "push")).text = "Matched" if i else "Mismatched"
    node(t, "tspan").text = " Primitives and TP Requirement"


# Per-label optical adjustments measured against the slide lettering.
# Values are baseline shifts (px) and horizontal/vertical font scale,
# relative to each label's anchor. New or renamed labels use the base style.
TYPE_METRICS = {
    "basic-tp": [
        ("Transformer", (0.1, 0.15, 1.04131, 1.037)),
        ("Layer Input", (0.955, 0.15, 0.82311, 1.0394)),
        ("LayerNorm", (0.14, -0.16, 0.96607, 0.9828)),
        ("f", (-0.87, 0.1, 0.96484, 0.77716, "Nimbus Roman")),
        ("Self Attention", (-0.05, 0.01, 1.00662, 0.9835, "Nimbus Roman")),
        ("Linear", (-0.29, 0.335, 0.98835, 0.9839, "Nimbus Roman")),
        ("f", (-0.4, 0.485, 1.15622, 0.90734)),
        ("Dropout", (-0.045, -0.16, 0.99766, 0.9859, "Nimbus Roman")),
        ("LayerNorm", (-0.15, -0.16, 0.9381, 0.9828)),
        ("f", (0.07, -1.67, 1.10515, 0.7918, "Nimbus Roman")),
        ("Linear", (-0.205, 0.335, 0.97016, 0.9839, "Nimbus Roman")),
        ("GeLU", (-0.125, -0.0, 1.01313, 1.00548, "Nimbus Roman")),
        ("Linear", (-0.725, 0.335, 0.98743, 0.9839, "Nimbus Roman")),
        ("f", (-1.05, 2.14, 1.17655, 0.9306)),
        ("Dropout", (0.15, -0.16, 0.94615, 0.98871, "Nimbus Roman")),
        ("Transformer", (0.11, 0.15, 1.04621, 1.037)),
        ("Layer Output", (1.605, -0.18, 0.82802, 1.0405)),
        ("AR-GEMM", (-0.045, -0.89, 0.963, 1.01647, "Nimbus Roman")),
        ("GEMM-AR", (0.02, -1.05, 0.96402, 0.99206, "Nimbus Roman")),
        ("AR-GEMM", (-0.5, -0.38, 0.96372, 1.00992, "Nimbus Roman")),
        ("GEMM-AR", (-0.325, 0.24, 0.96212, 1.04188)),
        ("Tensor Parallel", (0.33, -0.215, 0.96691, 0.97889, "Nimbus Roman")),
        ("Tensor Parallel", (-0.795, -1.28, 0.96521, 0.98849, "Nimbus Roman")),
        ("(a) Basic Tensor Parallelism (Basic TP)", (0.51, -0.585, 0.9865, 0.95296)),
    ],
    "sequence-tp": [
        ("Transformer", (0.1, 0.32, 1.04261, 1.0337)),
        ("Layer Input", (0.955, 0.315, 0.83219, 1.0394)),
        ("LayerNorm", (0.14, 0.005, 0.96437, 0.9828)),
        ("g", (0.505, -1.925, 0.93945, 0.97696)),
        ("Self Attention", (-0.05, 0.17, 0.98743, 0.9807, "Nimbus Roman")),
        ("Linear", (-0.29, 0.33, 0.98835, 0.9785, "Nimbus Roman")),
        ("g", (-0.34, -2.42, 0.96086, 0.95284)),
        ("Dropout", (-0.045, -0.155, 0.9994, 0.9812, "Nimbus Roman")),
        ("LayerNorm", (-0.15, 0.005, 0.9381, 0.9828)),
        ("g", (0.83, -1.585, 0.97193, 0.9649)),
        ("Linear", (-0.205, 0.33, 0.98827, 0.9785, "Nimbus Roman")),
        ("GeLU", (0.05, 0.17, 0.99978, 0.98781, "Nimbus Roman")),
        ("Linear", (-0.725, 0.33, 1.01275, 0.9785)),
        ("g", (1.01, -2.42, 0.95342, 0.95284)),
        ("Dropout", (-0.15, -0.155, 0.96238, 0.9812, "Nimbus Roman")),
        ("Transformer", (0.11, 0.32, 1.04752, 1.0337)),
        ("Layer Output", (1.605, -0.01, 0.82905, 1.0374)),
        ("AG-GEMM", (1.8, 1.93, 0.95814, 0.97574, "Nimbus Roman")),
        ("GEMM-RS", (-4.15, 1.975, 0.95917, 0.97467, "Nimbus Roman")),
        ("AG-GEMM", (-0.325, 2.145, 0.96187, 0.99688)),
        ("GEMM-RS", (-3.81, 2.345, 0.95821, 0.99971, "Nimbus Roman")),
        ("Tensor Parallel", (0.33, -0.075, 0.96691, 0.99392, "Nimbus Roman")),
        ("Tensor Parallel", (-0.67, -0.075, 0.96811, 0.99392, "Nimbus Roman")),
        ("Sequence Parallel", (-0.33, -0.025, 0.99199, 0.9799, "Nimbus Roman")),
        ("Sequence Parallel", (0.34, -0.645, 0.99312, 0.95352, "Nimbus Roman")),
        ("Sequence Parallel", (-0.16, -0.735, 0.994, 0.96086, "Nimbus Roman")),
        ("(b) Tensor Parallelism with Sequence Parallelism (TP with SP)", (0.51, -0.075, 0.9867, 0.9899)),
    ],
    "AR-GEMM": [
        ("PA_0", (-0.185, -0.55, 0.97352, 0.95536, "Nimbus Roman")),
        ("A", (2.17, -1.975, 1.00362, 0.95302, "Nimbus Roman")),
        ("B0", (0.17, -0.455, 0.98124, 0.9833)),
        ("C0", (3.34, 0.925, 0.98042, 0.97878)),
        ("PA_1", (2.49, -0.345, 0.97242, 0.98283, "Nimbus Roman")),
        ("A", (2.16, -0.8, 1.00672, 0.89378)),
        ("B1", (0.66, -1.05, 0.96512, 0.97812)),
        ("C1", (1.8, 0.46, 0.97106, 0.96954, "Nimbus Roman")),
        ("Local Read", (-0.675, -0.14, 1.00621, 1.02141, "Nimbus Roman")),
        ("Remote Read", (2.51, 2.28, 0.99704, 1.0044)),
        ("AllReduce", (-0.05, -0.48, 0.9942, 0.96555, "Nimbus Roman")),
        ("(c) AR-GEMM", (1.855, 0.005, 0.97907, 1.00125)),
    ],
    "GEMM-AR": [
        ("A0", (1.33, 0.66, 0.98017, 0.91698, "Nimbus Roman")),
        ("B0", (1.165, 2.265, 0.98515, 0.99328)),
        ("PC_0", (0.01, 0.82, 0.9841, 0.99527)),
        ("C", (1.5, -2.17, 0.98114, 0.93526, "Nimbus Roman")),
        ("A1", (0.64, 0.77, 0.97138, 0.98868, "Nimbus Roman")),
        ("B1", (1.83, 0.725, 0.97371, 1.00591)),
        ("PC_1", (2.79, 0.005, 0.96949, 0.95318, "Nimbus Roman")),
        ("C", (1.325, -1.015, 0.96128, 0.94427, "Nimbus Roman")),
        ("Local Write", (1.2, -2.115, 1.00164, 0.98588, "Nimbus Roman")),
        ("Remote Write", (3.49, -0.325, 0.99779, 1.0041)),
        ("AllReduce", (-0.05, 0.915, 0.99441, 0.99394, "Nimbus Roman")),
        ("(d) GEMM-AR", (7.685, -2.88, 0.9825, 0.97049, "Nimbus Roman")),
    ],
    "AG-GEMM": [
        ("A0", (-0.66, 1.605, 0.9784, 0.93075, "Nimbus Roman")),
        ("A0", (-0.67, 0.65, 0.97675, 0.90309, "Nimbus Roman")),
        ("A1", (-0.85, -0.48, 0.9786, 0.95547, "Nimbus Roman")),
        ("B0", (-2.0, -0.725, 0.9778, 0.9683)),
        ("C0", (0.5, 0.83, 0.9884, 0.9524)),
        ("A1", (-0.02, -0.045, 0.96971, 0.96158, "Nimbus Roman")),
        ("A0", (-1.0, 1.13, 0.97449, 0.95, "Nimbus Roman")),
        ("A1", (-0.195, -0.51, 0.97893, 0.98513, "Nimbus Roman")),
        ("B1", (-1.51, -0.72, 0.9609, 1.0167)),
        ("C1", (-1.17, 0.44, 0.95668, 0.9595, "Nimbus Roman")),
        ("Local Read", (-0.8, 0.04, 1.00823, 1.03738, "Nimbus Roman")),
        ("Remote Read", (2.82, 0.04, 0.9971, 1.0076)),
        ("AllGather", (0.28, 2.13, 0.96413, 0.9539, "Nimbus Roman")),
        ("(e) AG-GEMM", (0.35, -0.19, 0.97927, 1.00686)),
    ],
    "GEMM-RS": [
        ("A0", (1.66, 1.11, 0.98217, 0.9683, "Nimbus Roman")),
        ("B0", (1.0, 2.265, 0.97902, 1.00325)),
        ("PC0_0", (-4.99, 1.51, 0.97998, 0.971)),
        ("PC1_0", (-4.99, 1.995, 0.97092, 0.95856, "Nimbus Roman")),
        ("C0", (-3.17, 1.82, 0.9842, 0.95)),
        ("A1", (1.155, 0.53, 0.98433, 0.97684, "Nimbus Roman")),
        ("B1", (1.49, 0.61, 0.96791, 1.0032)),
        ("PC0_1", (-6.17, 1.24, 0.97156, 0.96846)),
        ("PC1_1", (-6.04, 1.82, 0.97145, 0.96377, "Nimbus Roman")),
        ("C1", (-2.68, 0.16, 0.96628, 0.95712, "Nimbus Roman")),
        ("Local Write", (1.17, 0.28, 1.00365, 1.0159, "Nimbus Roman")),
        ("Remote Write", (3.16, -0.655, 0.99854, 1.0041)),
        ("Scatter", (1.27, 2.13, 0.97023, 0.95864, "Nimbus Roman")),
        ("Reduce-", (1.385, 1.08, 0.98592, 0.96018, "Nimbus Roman")),
        ("(f) GEMM-RS", (2.2, 0.82, 0.97238, 0.99411, "Nimbus Roman")),
    ],
    "existing-primitives": [
        ("(g) Existing NVLink SHARP Primitives", (-0.16, 0.09, 0.978, 0.97782)),
        ("Primitives", (0.67, 0.38, 0.9835, 0.99711)),
        ("Accelerated Collective Op", (-0.0, -0.84, 0.98107, 0.95519)),
        ("Comm. Mode", (0.01, 0.29, 0.97945, 0.98982)),
        ("multimem.st", (-2.83, -1.5, 0.9818, 0.92766)),
        ("AllGather", (3.51, 0.12, 0.98459, 0.97188, "Nimbus Roman")),
        ("Push", (-3.5, -1.04, 0.97841, 0.99504, "Nimbus Roman")),
        ("multimem.ld_reduce", (-2.67, -1.095, 0.98399, 0.97129, "Nimbus Roman")),
        ("Reduce-Scatter", (5.97, -0.14, 0.98147, 0.96002, "Nimbus Roman")),
        ("Pull", (-3.33, -0.72, 0.98027, 0.98914, "Nimbus Roman")),
        ("multimem.red", (-2.99, -1.24, 0.9809, 0.97039, "Nimbus Roman")),
        ("AllReduce", (4.995, 0.295, 0.99333, 0.98041, "Nimbus Roman")),
        ("Push", (-3.5, -1.38, 0.98136, 0.98177, "Nimbus Roman")),
    ],
    "tp-requirements": [
        ("(h) Tensor Parallelism Requirement", (-0.805, -1.395, 0.9765, 0.85967)),
        ("TP Operation", (-0.49, -0.57, 0.98157, 0.99291)),
        ("Required Memory Semantics", (0.44, -0.065, 0.9817, 0.96054, "Nimbus Roman")),
        ("AG-GEMM", (-0.17, 0.29, 0.98536, 1.0159)),
        ("Read Memory", (0.31, -0.14, 0.9785, 0.96803, "Nimbus Roman")),
        ("GEMM-RS", (-0.17, 0.745, 0.98358, 1.0317, "Nimbus Roman")),
        ("Write Memory", (0.16, 0.1, 0.97813, 0.9877)),
        ("AR-GEMM", (-0.165, 0.415, 0.99326, 1.0317, "Nimbus Roman")),
        ("Read Memory", (0.31, -0.24, 0.9785, 0.98034, "Nimbus Roman")),
        ("GEMM-AR", (-0.15, 0.28, 0.99071, 1.0152, "Nimbus Roman")),
        ("Write Memory", (0.46, -0.24, 0.98101, 0.95067, "Nimbus Roman")),
        ("TP with SP", (-0.33, 0.115, 0.99296, 1.0145)),
        ("Basic TP", (-0.37, -0.04, 0.97918, 1.0159, "Nimbus Roman")),
    ],
    "proposed-primitives": [
        ("(i) Our Proposal", (0.01, 0.085, 0.97778, 0.96351)),
        ("Primitives", (-0.17, -0.29, 0.9872, 0.9872)),
        ("Comm. Mode", (0.81, 1.25, 0.98917, 0.99368, "Nimbus Roman")),
        ("ld.cais", (1.3, -1.16, 0.99146, 0.97436, "Nimbus Roman")),
        ("Pull", (-2.83, -0.62, 0.99013, 0.98949, "Nimbus Roman")),
        ("red.cais", (1.12, -0.83, 0.9893, 0.95566, "Nimbus Roman")),
        ("Push", (-2.67, -0.255, 0.9829, 0.99652, "Nimbus Roman")),
    ],
    "nvls-code": [
        ("__global__ AG_GEMM_MultimemSt(......) {", (0.33, -0.235, 0.9992, 0.94885)),
        ("// Perform AllGather with multimem.st", (0.525, 0.1, 0.9992, 0.9667)),
        ("AllGather_MultimemSt();", (-0.05, 0.19, 1.0027, 0.971)),
        ("// Guarantee remote GPU has pushed data to local DRAM", (0.525, 0.2, 0.9994, 0.971)),
        ("Global_Barrier();", (0.37, 0.265, 0.9982, 0.97377)),
        ("// Load data to shared memory from local DRAM", (0.69, 0.43, 0.9986, 0.97318)),
        ("Local_Load();", (0.455, 0.43, 0.99989, 0.97377)),
        ("// Guarantee data has been in shared memory", (0.7, 0.53, 0.9986, 0.98314)),
        ("Local_Barrier();", (0.75, 0.53, 0.9961, 0.96005)),
        ("// Perform computation with data in shared memory", (0.525, 0.76, 0.9994, 0.97318)),
        ("Computation();", (0.465, 0.49, 0.99969, 0.94194)),
        ("// ......", (1.21, 0.71, 0.99094, 1.0833)),
        ("}", (0.475, 0.9, 0.97268, 1.0145)),
    ],
    "existing-execution": [
        ("1", (0.52, 0.645, 1.02336, 1.08582, "Nimbus Roman")),
        ("2", (0.715, 0.315, 0.95287, 1.09133, "Nimbus Roman")),
        (
            "(j) Existing NVLink SHARP : Mismatched Primitives and TP Requirement",
            (-0.15, -0.075, 0.981, 0.97753),
        ),
    ],
    "multicast-diagram": [
        ("GPU 0", (0.17, -0.085, 0.97153, 0.9697)),
        ("SM", (-1.32, 0.08, 0.98323, 0.98152)),
        ("SM", (-0.99, 0.455, 0.98496, 0.98982)),
        ("DRAM", (0.515, -0.04, 0.97141, 1.0159, "Nimbus Roman")),
        ("GPU 1", (-3.0, 0.38, 0.98055, 0.96707, "Nimbus Roman")),
        ("SM", (0.015, 0.455, 0.9796, 0.98982)),
        ("SM", (-1.16, 0.455, 0.98551, 0.98982)),
        ("DRAM", (0.33, -0.04, 0.97258, 1.0159, "Nimbus Roman")),
        ("1", (0.51, -0.82, 0.94037, 0.92422, "Nimbus Roman")),
        ("2", (0.09, -0.76, 0.85985, 0.9206, "Nimbus Roman")),
        ("2", (0.35, -0.895, 0.84953, 0.90644, "Nimbus Roman")),
        ("Store (Push) for Multicast", (-0.02, -0.48, 0.9838, 0.9762)),
    ],
    "nvls-timeline": [
        ("AllGather_MultimemSt", (0.045, -0.245, 0.9578, 1.0032)),
        ("Global_Barrier", (0.25, -1.5, 0.95569, 1.0188)),
        ("Local_Load", (0.68, -3.85, 0.95201, 0.9683)),
        ("Local_Barrier", (0.68, -2.92, 0.9505, 0.9964)),
        ("Computation", (0.26, -0.24, 0.95608, 0.9848)),
        ("SM0-GPU0", (-0.82, -0.085, 0.98163, 0.98182)),
        ("SM1-GPU0", (-0.82, -0.62, 0.98163, 0.9964)),
        ("SM0-GPU1", (-1.16, -0.29, 0.9804, 0.99711)),
        ("SM1-GPU1", (-1.32, -0.125, 0.9832, 0.99055)),
        ("NVLink", (-1.33, 0.215, 0.98002, 0.99782, "Nimbus Roman")),
        ("time", (0.0, -0.645, 0.98211, 0.97492, "Nimbus Roman")),
    ],
    "cais-code": [
        ("__global__ AG_GEMM_Load(......) {", (0.155, -0.24, 0.9991, 0.97287)),
        ("// Directly read remote data to shared memory with load", (0.36, -0.28, 0.9989, 0.95059)),
        ("Remote_Load();", (-0.04, -0.15, 1.00095, 0.95856)),
        ("// Load data to shared memory from local DRAM", (0.36, -0.105, 0.9986, 0.95378)),
        ("Local_Load();", (0.38, -0.16, 0.9976, 0.94194)),
        ("// Guarantee data has been in shared memory", (0.36, 0.2, 0.9986, 0.98314)),
        ("Local_Barrier();", (0.42, 0.2, 0.9961, 0.9722)),
        ("// Perform computation with data in shared memory", (0.36, 0.19, 0.9987, 0.971)),
        ("Computation();", (0.205, 0.2, 0.99905, 0.9479)),
        ("// ......", (0.87, 0.64, 0.99217, 1.1404)),
        ("}", (0.62, 1.43, 0.97862, 1.03602, "DejaVu Sans Mono")),
    ],
    "load-diagram": [
        ("GPU 0", (-0.5, -1.9, 0.97528, 0.98182)),
        ("SM", (-0.83, 1.545, 0.98083, 0.9848)),
        ("SM", (-2.165, 1.115, 0.98348, 1.00251)),
        ("DRAM", (-0.16, -1.04, 0.9691, 1.0152, "Nimbus Roman")),
        ("GPU 1", (-2.84, -1.05, 0.96428, 0.98982)),
        ("SM", (-0.625, 1.115, 0.98872, 1.00251)),
        ("SM", (-1.955, 1.28, 0.98604, 1.0152)),
        ("DRAM", (0.06, -1.04, 0.96771, 1.0152, "Nimbus Roman")),
        ("Load (Pull) Remote Data", (0.62, 0.09, 0.982, 0.99291)),
    ],
    "cais-timeline": [
        ("Remote_Load", (-0.37, -0.25, 0.9589, 0.9964)),
        ("Local_Barrier", (0.01, -0.84, 0.95151, 0.9683)),
        ("Computation", (-0.235, 1.2, 0.9568, 0.971)),
        ("SM0-GPU0", (-0.165, -0.24, 0.98197, 0.99394)),
        ("SM1-GPU0", (-0.165, -0.28, 0.98197, 0.9968)),
        ("SM0-GPU1", (-0.315, 0.05, 0.98163, 0.9848)),
        ("SM1-GPU1", (-0.49, 0.04, 0.98163, 0.99609)),
        ("NVLink", (-0.49, -0.215, 0.97467, 1.00182, "Nimbus Roman")),
        ("time", (8.83, -0.48, 0.98591, 0.97462, "Nimbus Roman")),
    ],
    "proposed-execution": [
        ("(k) Our Proposal: Matched Primitives and TP Requirement", (0.01, -0.48, 0.9807, 0.96755)),
    ],
}


def align_type():
    for layer in svg.iter("g"):
        samples = TYPE_METRICS.get(layer.get("id"), ())
        for label, (sample, values) in zip(layer.findall("text"), samples):
            if "".join(label.itertext()).strip() != sample:
                continue
            dx, dy, sx, sy = values[:4]
            if len(values) == 5:
                label.set("font-family", values[4])
            x, y = float(label.get("x")), float(label.get("y"))
            old = label.get("transform", "")
            label.set(
                "transform",
                f"translate({x + dx:.3f} {y + dy:.3f}) scale({sx} {sy}) translate({-x} {-y}) {old}".strip(),
            )


def main():
    svg.clear()
    svg.set("xmlns", "http://www.w3.org/2000/svg")
    svg.set("viewBox", f"0 0 {LAYOUT['width']} {LAYOUT['height']}")
    svg.set("width", str(LAYOUT["width"]))
    svg.set("height", str(LAYOUT["height"]))
    box(svg, 0, 0, LAYOUT["width"], LAYOUT["height"], "white", "none")
    for i in range(2):
        pipeline(i)
    for i in range(4):
        matrix(i)
    comparisons()
    for i in range(2):
        execution(i)
    align_type()
    for t in svg.iter("text"):
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    ET.indent(svg, space="  ")
    for label in svg.iter("text"):
        if len(label):
            label.text = None
            for span in label:
                span.tail = None
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
