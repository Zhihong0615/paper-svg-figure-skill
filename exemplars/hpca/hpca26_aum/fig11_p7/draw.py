"""Generate the cropped AUM architecture schematic, using pixel coordinates."""
from math import atan2, cos, sin
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "ink": "#000000", "paper": "#FFFFFF", "usage": "#FFF1CC",
    "frequency": "#DEEBF7", "resource": "#E1EFD9",
    "header": "#FAE4D5", "token": "#ECECEC",
}
FONTS = {'Regular': 'Lato', 'Bold': 'Inter', 'Italic': 'Inter', 'BoldItalic': 'Inter'}
LAYOUT = {
    "canvas": (2174, 543), "crop_top": 20, "stroke": 3.049,
    "arrow_stroke": 4.573, "arrow_length": 18.293,
    "runtime": (40, 178.02, 1936.71, 334.43),
    "profiler": (40, 350.14, 1490.99, 506.55),
    "manager": (21.84, 160.05, 2150.96, 520.69),
}

# A stage has a category, an enclosure, and two operation boxes.
STAGES = {
    "slo-analyzer": ("usage", (267.69,194.38,645.75,322.28),
        (281.57,260.68,442.66,309.01), (475.16,260.68,630.01,309.01)),
    "core-switcher": ("frequency", (854.8,194.39,1317.39,321.85),
        (868.06,263.19,1105.73,311.53), (1147.2,262.33,1306.67,310.67)),
    "allocation-tuner": ("resource", (1496.68,192.97,1922.29,320.75),
        (1512.52,264,1681.96,312.33), (1740.28,264,1909.72,312.33)),
    "au-selecting": ("usage", (267.86,364.2,646.74,492.1),
        (287.24,431.08,440.82,479.42), (474.59,431.08,628.17,479.42)),
    "processor-dividing": ("frequency", (665.56,364.01,1081.66,491.47),
        (680.63,431.54,889.9,479.88), (928.58,431.54,1065.27,479.88)),
    "resource-profiling": ("resource", (1098.73,365.63,1473.2,492.69),
        (1111.69,429.6,1261.1,477.93), (1316.78,429.6,1456.97,477.93)),
}

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): str(v) for k, v in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, bounds, fill="none", radius=0, dash=None):
    x, y, right, bottom = bounds
    attrs = dict(fill=PALETTE.get(fill, fill), stroke=PALETTE["ink"],
                 stroke_width=LAYOUT["stroke"])
    if dash:
        attrs["stroke_dasharray"] = dash
    return element(parent, "rect", x=x, y=y, width=round(right-x, 3),
                   height=round(bottom-y, 3), rx=radius, **attrs)


def path(parent, d, width=0, fill="none"):
    return element(parent, "path", d=d, fill=fill, stroke="black" if width else "none",
                   stroke_width=width)


def arrow(parent, *points):
    """An orthogonal or oblique connector, ending exactly at its destination."""
    x, y = points[-1]
    a, b = points[-2]
    angle = atan2(y-b, x-a)
    u, v = cos(angle), sin(angle)
    length = LAYOUT["arrow_length"]
    bx, by = x-length*u, y-length*v
    shaft = [*points[:-1], (bx+3*u, by+3*v)]
    path(parent, "M"+" L".join(f"{a:.2f},{b:.2f}" for a,b in shaft), LAYOUT["arrow_stroke"])
    wing = length/2
    path(parent, f"M{x},{y} L{bx-wing*v:.2f},{by+wing*u:.2f} "
                 f"L{bx+wing*v:.2f},{by-wing*u:.2f} Z", fill="black")


def stage(parent, name):
    g = group(parent, name)
    color, bounds, left, right = STAGES[name]
    box(g, bounds, color, dash="9.147 3.049")
    box(g, left, "paper")
    box(g, right, "paper")
    arrow(g, (left[2], (left[1]+left[3])/2), (right[0], (right[1]+right[3])/2))
    return g


def draw_header(parent):
    queue = group(parent, "inference-queue")
    box(queue, (21.84,-51.82,647.11,136.03))
    path(queue, "M36.62 120.34 H641.92", LAYOUT["stroke"])
    for outer, inner in [
        ((43.95,54.07,342.39,110.66), (190.81,65.6,333.73,103.32)),
        ((350.21,53.61,635.42,111.43), (496.67,64.95,624.67,102.67)),
    ]:
        box(queue, outer)
        box(queue, inner, "token", radius=6.29)
    path(queue, "M176 41.2 L182 47.5 L170.4 43.6 A16.2 16.2 0 1 1 176 41.2 Z", 2.3)
    element(queue, "circle", cx=166.8, cy=21.1, r=5)
    path(queue, "M158 36.5 Q158.8 27.7 166.7 27.7 Q174.8 27.7 175.5 36.5 Z", fill="black")
    variation = group(parent, "variation-dimensions")
    box(variation, (655.27,-51.83,1645.21,136.3), "header")
    for bounds, color in [
        ((656.38,17.54,962.35,120.34), "usage"),
        ((962.35,17.54,1339.02,120.34), "frequency"),
        ((1338.03,18.15,1643.07,120.95), "resource"),
    ]:
        box(variation, bounds, color, radius=17.14)
    hw = group(parent, "hardware-processor")
    box(hw, (1653.15,-51.83,2152.34,136.3))
    box(hw, (1945.05,9.06,2130.24,106.02))
    for x,y in [(1961.6,24.38),(2004.93,23.85),(2048.8,23.85),(2088.78,24.38)]:
        for offset in (0,40.82):
            a = x + (0.19 if offset and x != 1961.6 else 0)
            box(hw, (a,y+offset,a+27.44,y+offset+27.44))
    arrow(hw, (1745.68,98.18), (1745.68,9.06))
    arrow(hw, (1743.4,95.89), (1895.7,95.89))
    path(hw, "M1757.5 32.22 Q1760 39 1764.6 42.4 L1767.7 43.4 L1773.8 48.5 Q1783 53.4 1787 55.6 L1794 58.6 Q1800 60.8 1805 61.6 L1815 65.5 Q1827 67.7 1833 71.3 L1842.7 73.5 L1857.1 75.92", 4.573)
    path(hw, "M1753.36 38 Q1765 44.6 1789 44.11 L1863.88 43.35", 4.573)


def draw_manager(parent):
    manager = group(parent, "aum")
    box(manager, LAYOUT["manager"], dash="12.195 9.146")
    for lane, names in [("runtime", ("slo-analyzer","core-switcher","allocation-tuner")),
                        ("profiler", ("au-selecting","processor-dividing","resource-profiling"))]:
        g = group(manager, lane)
        box(g, LAYOUT[lane])
        for name in names:
            stage(g, name)
    model = group(manager, "auv-model")
    box(model, (1694.74,352.03,2132.74,508.83), "paper", 26.13)
    bucket = group(manager, "au-bucket")
    path(bucket, "M1507.55 392.15 H1605.48 V352.95 L1683.87 431.35 "
                 "L1605.48 509.74 V470.55 H1507.55 Z", 4.573)
    links = group(manager, "control-signals")
    arrow(links, (334.47,136.03), (334.47,194.26))
    arrow(links, (646.74,287.84), (859.58,287.64))
    arrow(links, (1317.39,286.6), (1496.68,288.16))
    arrow(links, (1825,352.03), (1825,312.33))
    arrow(links, (1922.29,256.86), (1972.08,256.86), (1972.08,133.46))

# Label origins are measured at the left edge of the baseline.
LABELS = {
    "slo-analyzer": [
        ('SLO Analyzer', 354.88, 241.26, 36.59, 'Bold'),
        ('Slack', 324.83, 297.28, 36.59, 'Regular'),
        ('LAG', 522.75, 297.28, 36.59, 'Regular'),
    ],
    "processor-dividing": [
        ('Processor Dividing', 730.46, 411.54, 36.59, 'Bold'),
        ('Frequency', 707.51, 468.15, 36.59, 'Regular'),
        ('Split', 964.17, 468.15, 36.59, 'Regular'),
    ],
    "resource-profiling": [
        ('Resource Profiling', 1153.58, 408.59, 36.59, 'Bold'),
        ('Bound', 1137.83, 466.2, 36.59, 'Regular'),
        ('Divide', 1339.95, 466.2, 36.59, 'Regular'),
    ],
    "allocation-tuner": [
        ('Allocation Tuner', 1590.09, 237.73, 36.59, 'Bold'),
        ('Collision', 1534.55, 300.6, 36.59, 'Regular'),
        ('Adjust', 1777.32, 300.6, 36.59, 'Regular'),
    ],
    "core-switcher": [
        ('Core Switcher', 979.18, 239.15, 36.59, 'Bold'),
        ('Efficiency', 916.44, 299.8, 36.59, 'Regular'),
        ('Change', 1171.4, 298.94, 36.59, 'Regular'),
    ],
    "au-selecting": [
        ('AU Selecting', 366.06, 408.2, 36.59, 'Bold'),
        ('ARI', 338.99, 467.69, 36.59, 'Regular'),
        ('Usage', 506.21, 467.69, 36.59, 'Regular'),
    ],
    "runtime": [
        ('Sec. VI.C', 89.17, 227.15, 36.59, 'Regular'),
        ('Runtime AU', 64.66, 271.06, 36.59, 'Bold'),
        ('Controller', 75.27, 314.96, 36.59, 'Bold'),
    ],
    "profiler": [
        ('Sec VI.B', 103.09, 398.31, 36.59, 'Regular'),
        ('Background', 71.99, 442.22, 36.59, 'Bold'),
        ('AU Profiler', 78.58, 486.12, 36.59, 'Bold'),
    ],
    "control-signals": [
        ('Performance', 659.74, 224.25, 33.66, 'Italic'),
        ('Requirement', 659.74, 264.51, 33.66, 'Italic'),
        ('Processor', 1338.41, 227.16, 33.66, 'Italic'),
        ('Placement', 1332.18, 267.42, 33.66, 'Italic'),
        ('AU Sharing', 1985.54, 201.33, 33.66, 'Italic'),
        ('Decisions', 1997.99, 241.59, 33.66, 'Italic'),
    ],
    "aum": [
        ('AUM', 1996.59, 327.2, 42.81, 'BoldItalic'),
    ],
    "au-bucket": [
        ('AU', 1555.59, 422.56, 33.66, 'Regular'),
        ('Bucket', 1529.61, 462.82, 33.66, 'Regular'),
    ],
    "auv-model": [
        ('AUV Model', 1826.05, 404.45, 36.59, 'Bold'),
        ('[Usage, Frequency, Resource,', 1724.35, 443.97, 32.2, 'Italic'),
        ('Performance, Power]', 1724.35, 482.38, 32.2, 'Italic'),
    ],
    "inference-queue": [
        ('LLM Inference Queue', 195.72, 39.94, 33.66, 'Italic'),
        ('Prompt', 215.73, 94.71, 30.37, 'Regular'),
        ('Request-1', 56.61, 93.46, 30.37, 'Italic'),
        ('Request-2', 365.46, 94.05, 30.37, 'Italic'),
        ('Token', 522.86, 94.05, 30.37, 'Regular'),
    ],
    "variation-dimensions": [
        ('Variation-1:', 726.58, 60.16, 33.66, 'Bold'),
        ('Usage Pattern', 713.05, 100.42, 33.66, 'Regular'),
        ('Variation-2:', 1067.78, 60.16, 33.66, 'Bold'),
        ('Frequency Interference', 990.57, 100.42, 33.66, 'Regular'),
        ('Variation-3:', 1407.61, 60.77, 33.66, 'Bold'),
        ('Resource Bound', 1379.06, 101.03, 33.66, 'Regular'),
    ],
    "hardware-processor": [
        ('Res. Alloc.', 1764.37, 125.82, 30.37, 'Regular'),
        ('AFU', 1666.97, 52.58, 30.37, 'Regular'),
        ('Perf.', 1666.97, 89.18, 30.37, 'Regular'),
        ('ROB', 1879.05, 52.64, 30.37, 'Regular'),
        ('LLC', 1880.69, 81.37, 30.37, 'Regular'),
        ('C', 1967.0, 47.44, 30.37, 'Regular'),
        ('C', 1966.79, 87.97, 30.37, 'Regular'),
        ('C', 2009.91, 46.83, 30.37, 'Regular'),
        ('C', 2009.3, 87.79, 30.37, 'Regular'),
        ('C', 2052.18, 47.5, 30.37, 'Regular'),
        ('C', 2053.52, 87.55, 30.37, 'Regular'),
        ('C', 2093.54, 47.53, 30.37, 'Regular'),
        ('C', 2093.2, 88.52, 30.37, 'Regular'),
    ],
}

# Reference advances in em units preserve the spacing of the published figure.
ADVANCES = {
    'Bold': {
        ' ': 0.23, '-': 0.3037, '1': 0.5109, '2': 0.5109, '3': 0.5109,
        ':': 0.272, 'A': 0.59, 'B': 0.56, 'C': 0.53, 'D': 0.63,
        'L': 0.4, 'M': 0.87, 'O': 0.68, 'P': 0.53, 'R': 0.555,
        'S': 0.47, 'T': 0.45, 'U': 0.65, 'V': 0.587, 'a': 0.4891,
        'c': 0.42, 'd': 0.54, 'e': 0.5, 'f': 0.32, 'g': 0.47,
        'h': 0.54, 'i': 0.25, 'k': 0.48, 'l': 0.25, 'm': 0.81,
        'n': 0.54, 'o': 0.54, 'r': 0.35, 's': 0.4, 't': 0.3489,
        'u': 0.54, 'v': 0.47, 'w': 0.75, 'y': 0.46, 'z': 0.38,
    },
    'BoldItalic': {
        'A': 0.581, 'U': 0.6496,
    },
    'Italic': {
        ' ': 0.2172, ',': 0.25, '-': 0.301, 'A': 0.576, 'D': 0.6196,
        'F': 0.4545, 'I': 0.25, 'L': 0.4239, 'M': 0.8587, 'P': 0.5217,
        'Q': 0.663, 'R': 0.5422, 'S': 0.4565, 'U': 0.6389, '[': 0.3068,
        'a': 0.511, 'c': 0.4131, 'e': 0.4782, 'f': 0.3044, 'g': 0.511,
        'h': 0.511, 'i': 0.2282, 'l': 0.2282, 'm': 0.7935, 'n': 0.511,
        'o': 0.511, 'q': 0.5145, 'r': 0.3478, 's': 0.386, 't': 0.3373,
        'u': 0.511, 'w': 0.7158, 'y': 0.4432,
    },
    'Regular': {
        ' ': 0.2178, '.': 0.25, 'A': 0.5781, 'B': 0.5417, 'C': 0.53,
        'D': 0.62, 'E': 0.46, 'F': 0.4579, 'I': 0.25, 'L': 0.4217,
        'O': 0.6626, 'P': 0.5181, 'R': 0.542, 'S': 0.46, 'T': 0.4819,
        'U': 0.6407, 'V': 0.57, 'a': 0.48, 'c': 0.42, 'd': 0.53,
        'e': 0.5, 'f': 0.3027, 'g': 0.46, 'h': 0.53, 'i': 0.23,
        'j': 0.24, 'k': 0.4572, 'l': 0.23, 'm': 0.795, 'n': 0.5218,
        'o': 0.5301, 'p': 0.5301, 'q': 0.5259, 'r': 0.3479, 's': 0.39,
        't': 0.337, 'u': 0.5217, 'v': 0.45, 'y': 0.4565,
    },
}

# Substitute-font metrics, in em units. Each tuple stores advance width,
# font size, the side-bearing correction and the baseline correction.
GLYPH_METRICS = {
    'Regular': {
        '.': (0.1943, 0.9375, 0.0253, -0.0073),
        'A': (0.5447, 0.8804, 0.0156, 0.0),
        'B': (0.5387, 0.8804, 0.0065, 0.0),
        'C': (0.5118, 0.883, 0.011, 0.0009),
        'D': (0.5915, 0.8804, 0.0113, 0.0),
        'E': (0.458, 0.8804, 0.01, 0.0),
        'F': (0.429, 0.8804, 0.0129, 0.0),
        'G': (0.6043, 0.883, 0.0003, 0.0009),
        'I': (0.24, 0.8804, 0.0045, 0.0),
        'L': (0.4166, 0.8804, 0.0084, 0.0),
        'O': (0.6422, 0.883, 0.0093, 0.0009),
        'P': (0.494, 0.8804, 0.0074, 0.0),
        'R': (0.4994, 0.8804, 0.0096, 0.0),
        'S': (0.4611, 0.883, 0.0047, 0.0009),
        'T': (0.5015, 0.8804, -0.0066, 0.0),
        'U': (0.6162, 0.8817, 0.0127, 0.0009),
        'V': (0.5369, 0.8804, 0.0156, 0.0),
        'a': (0.4492, 0.9104, 0.0108, 0.0007),
        'c': (0.4055, 0.9104, 0.0059, 0.0007),
        'd': (0.5021, 0.9263, 0.0119, 0.0006),
        'e': (0.4825, 0.9104, 0.0034, 0.0007),
        'f': (0.3334, 0.9462, -0.0067, 0.0),
        'g': (0.4603, 0.9326, 0.0027, 0.0121),
        'h': (0.4971, 0.9255, 0.0077, 0.0),
        'i': (0.1976, 0.883, 0.0175, 0.0),
        'j': (0.2152, 0.906, 0.0116, 0.0169),
        'k': (0.4264, 0.9255, 0.0113, 0.0),
        'l': (0.2163, 0.9255, 0.0059, 0.0),
        'm': (0.7851, 0.9091, 0.0032, 0.0),
        'n': (0.4971, 0.9091, 0.0077, 0.0),
        'o': (0.513, 0.9104, 0.0037, 0.0007),
        'p': (0.5122, 0.9432, 0.0061, 0.0176),
        'q': (0.5021, 0.9432, 0.0119, 0.0176),
        'r': (0.3345, 0.9091, 0.0057, 0.0),
        's': (0.3685, 0.9104, 0.0125, 0.0007),
        't': (0.3085, 0.8621, 0.0022, 0.0011),
        'u': (0.4967, 0.9091, 0.0146, 0.0007),
        'v': (0.4354, 0.9077, 0.009, 0.0),
        'y': (0.435, 0.9425, 0.009, 0.0177),
    },
    'Bold': {
        '-': (0.3508, 0.8667, -0.0234, 0.0146),
        '1': (0.5133, 0.871, 0.0238, 0.0),
        '2': (0.5094, 0.8723, 0.0011, 0.0),
        '3': (0.5, 0.8737, 0.0028, 0.001),
        ':': (0.2614, 0.8676, 0.017, -0.0068),
        'A': (0.6221, 0.871, -0.0117, 0.0),
        'B': (0.5513, 0.871, 0.0104, 0.0),
        'C': (0.5308, 0.8737, 0.0032, 0.001),
        'D': (0.6216, 0.871, 0.0087, 0.0),
        'L': (0.4335, 0.871, 0.0146, 0.0),
        'M': (0.8683, 0.871, 0.0042, 0.0),
        'O': (0.6742, 0.8737, 0.0049, 0.001),
        'P': (0.5202, 0.871, 0.0123, 0.0),
        'R': (0.5413, 0.871, 0.011, 0.0),
        'S': (0.4778, 0.8737, -0.0051, 0.001),
        'T': (0.5461, 0.871, -0.0256, 0.0),
        'U': (0.6287, 0.8723, 0.0088, 0.001),
        'V': (0.6138, 0.871, -0.0115, 0.0),
        'a': (0.4792, 0.8611, 0.0055, 0.0011),
        'c': (0.419, 0.8611, 0.0034, 0.0011),
        'd': (0.5284, 0.9362, -0.0015, 0.0005),
        'e': (0.4979, 0.8611, -0.0014, 0.0011),
        'f': (0.333, 0.898, 0.0013, 0.0),
        'g': (0.5389, 0.8384, -0.0255, -0.0115),
        'h': (0.535, 0.9355, 0.001, 0.0),
        'i': (0.2452, 0.8586, -0.0026, 0.0),
        'k': (0.4658, 0.9355, 0.0045, 0.0),
        'l': (0.2425, 0.9355, -0.0012, 0.0),
        'm': (0.8132, 0.8592, -0.001, 0.0),
        'n': (0.535, 0.8592, 0.001, 0.0),
        'o': (0.5422, 0.8611, -0.0033, 0.0011),
        'r': (0.3588, 0.8592, -0.0004, 0.0),
        's': (0.3911, 0.8611, 0.0094, 0.0011),
        't': (0.3329, 0.8636, 0.0007, 0.0011),
        'u': (0.5253, 0.8592, 0.002, 0.0011),
        'v': (0.4781, 0.8571, 0.0016, 0.0),
        'w': (0.7378, 0.8571, 0.0088, 0.0),
        'y': (0.4736, 0.8454, 0.0017, -0.0064),
        'z': (0.4174, 0.8571, -0.0086, 0.0),
    },
    'Italic': {
        ',': (0.3106, 0.8889, -0.0378, -0.0191),
        '-': (0.343, 0.8182, -0.0211, 0.0064),
        '1': (0.4989, 0.871, -0.0662, 0.0),
        '2': (0.5068, 0.8723, -0.0039, 0.0),
        'A': (0.5902, 0.871, -0.0112, 0.0),
        'D': (0.6256, 0.871, 0.0052, 0.0),
        'F': (0.469, 0.871, 0.008, 0.0),
        'I': (0.259, 0.871, 0.0014, 0.0),
        'L': (0.4289, 0.871, 0.0094, 0.0),
        'M': (0.8619, 0.871, 0.0018, 0.0),
        'P': (0.521, 0.871, 0.0072, 0.0),
        'Q': (0.6747, 0.9126, -0.0005, 0.0296),
        'R': (0.525, 0.871, 0.0072, 0.0),
        'S': (0.4954, 0.8646, -0.0302, -0.0057),
        'U': (0.6462, 0.8723, 0.0024, 0.001),
        '[': (0.3486, 0.9231, -0.0217, 0.0264),
        ']': (0.349, 0.9231, -0.0238, 0.0264),
        'a': (0.4998, 0.8472, 0.0073, 0.0012),
        'c': (0.4398, 0.8472, 0.0012, 0.0012),
        'e': (0.5014, 0.8472, -0.0028, 0.0012),
        'f': (0.3619, 0.881, -0.0182, -0.013),
        'g': (0.4807, 0.8384, 0.0251, -0.0037),
        'h': (0.5082, 0.9355, 0.0044, 0.0),
        'i': (0.2259, 0.8646, 0.0022, 0.0),
        'l': (0.2422, 0.9355, 0.0, 0.0),
        'm': (0.7893, 0.8451, 0.0031, 0.0),
        'n': (0.5082, 0.8451, 0.0044, 0.0),
        'o': (0.5274, 0.8472, -0.0031, 0.0012),
        'q': (0.499, 0.8557, 0.0073, 0.0059),
        'r': (0.3456, 0.8451, 0.0026, 0.0),
        's': (0.4131, 0.8472, -0.0184, 0.0012),
        't': (0.3197, 0.8523, 0.0166, 0.0012),
        'u': (0.5098, 0.8451, 0.0076, 0.0012),
        'w': (0.7171, 0.8429, -0.006, 0.0),
        'y': (0.4233, 0.8454, 0.0196, 0.0014),
    },
    'BoldItalic': {
        'A': (0.6221, 0.871, -0.0117, 0.0),
        'M': (0.8612, 0.871, 0.009, 0.0),
        'U': (0.6404, 0.8723, 0.0146, 0.001),
    },
}

# Pair corrections for the reference label spacing, in em units.
KERNING = {
    'Italic': {
        ' F': 0.0113, ' I': -0.0102, ' P': -0.0242, ' R': 0.0111, 'Pe': -0.0051,
        'Po': -0.0103, 'cy': 0.0074, 'r]': -0.0068, 'rc': -0.0069, 'si': 0.0053,
        'ss': 0.0053,
    },
    'Bold': {
        ' D': -0.02, ' M': 0.01, ' P': -0.01, ' S': -0.005, ' T': -0.01,
        'Al': 0.02, 'An': 0.02, 'Re': -0.005, 'Ru': 0.005, 'Sw': -0.01,
        'ca': -0.01, 'n-': -0.007, 'nt': -0.01, 'on': -0.0074, 'r ': 0.01,
        'ri': 0.0087, 'tc': -0.0089,
    },
    'Regular': {
        ' A': 0.0112, ' B': -0.0113, ' I': -0.0113, ' P': -0.0113, ' V': 0.0122,
        '.C': -0.02, 'AG': -0.0081, 'et': -0.0108, 'fi': 0.0073, 'nd': 0.0041,
        'ng': 0.0082, 's.': -0.0045, 'st': -0.01, 'ue': 0.0042, 'un': 0.0042,
        'us': 0.0083,
    },
    'BoldItalic': {
    },
}


def label(parent, content, x, baseline, size, style):
    """Keep each line in one text object, with its reference character spacing."""
    text = element(parent, "text", aria_label=content, font_family=FONTS[style],
                   font_weight="bold" if "Bold" in style else "normal",
                   font_style="italic" if "Italic" in style else "normal")
    for index, char in enumerate(content):
        advance = ADVANCES[style].get(char, 0.48)
        width, height, dx, dy = GLYPH_METRICS[style].get(char, (advance, 0.91, 0, 0))
        element(text, "tspan", x=round(x + dx*size, 3), y=round(baseline + dy*size, 3),
                font_size=round(size*height, 3), textLength=round(size*width, 3),
                lengthAdjust="spacingAndGlyphs").text = char
        x += (advance + KERNING[style].get(content[index:index+2], 0))*size
    return text

def main():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "AUM variation dimensions and cooperative control workflow"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    defs = element(root, "defs")
    shadow = element(defs, "filter", id="wordmark-shadow", x="-15%", y="-30%",
                     width="135%", height="170%")
    element(shadow, "feGaussianBlur", stdDeviation=1.8)
    clip = element(defs, "clipPath", id="figure-crop")
    element(clip, "rect", x=0, y=LAYOUT["crop_top"], width=w, height=h)
    diagram = element(root, "g", clip_path="url(#figure-crop)")
    draw_header(diagram)
    draw_manager(diagram)
    for component, labels in LABELS.items():
        parent = diagram.find(f".//*[@id='{component}']")
        for line in labels:
            if component == "aum":
                shadow_text = label(parent, *line)
                shadow_text.set("transform", "translate(1.6 2.6)")
                shadow_text.set("opacity", "0.5")
                shadow_text.set("filter", "url(#wordmark-shadow)")
                shadow_text.set("aria-hidden", "true")
            label(parent, *line)
    ET.indent(root, space="  ")
    for line in root.iter("text"):
        line.text = None
        for span in line:
            span.tail = None
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
