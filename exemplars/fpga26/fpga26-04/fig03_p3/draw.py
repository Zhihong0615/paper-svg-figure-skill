"""Rebuild the page crop and its layer quantization illustration using native SVG."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "plot": "#FEFFFF", "ink": "#000000",
           "mapping": "#960D52", "levels": "#F27100"}
FONTS = {"serif": ("Liberation Serif", "DejaVu Serif", "Nimbus Roman"),
         "sans": "Liberation Sans", "math": "Nimbus Roman"}
LAYOUT = {"width": 1048, "height": 1096, "plot_box": (196, 567, 652, 509),
          "origin": (284.23, 1017.56), "axis_width": 9.134, "dot": 4.567,
          "arrow_length": 36.535, "marker_radius": 18.267}
LEVELS = [(284.23, 1007.70), (421.78, 889.38), (572.68, 844.75), (723.15, 708.80)]
# Three cubic spans of the continuous mapping, including their shared knots.
CURVE = [(285.20, 1019.51), (279.96, 976.66), (311.43, 936.89), (366.98, 912.35),
         (413.99, 891.57), (471.71, 884.34), (523.70, 868.78),
         (624.60, 838.56), (699.86, 780.25), (720.43, 711.87)]
# face, horizontal scale, vertical scale, x and y bearings in em
TYPE_FIT = {
    'italic': {
        ',': (0, 0.8125, 0.9259, 0.0156, 0.0019),
        'q': (2, 0.9362, 1.0462, 0.0613, 0.0103),
        'x': (2, 1.0000, 0.9778, 0.0600, 0.0002),
        '∂': (1, 1.0476, 0.9403, -0.0324, -0.0088),
    },
    'roman': {
        '(': (2, 0.9259, 1.0698, 0.0030, 0.0174),
        ')': (2, 0.8846, 1.0698, -0.0065, 0.0174),
        ',': (2, 0.8963, 0.9015, 0.0018, 0.0091),
        '-': (0, 0.9755, 0.8028, 0.0082, -0.0597),
        '.': (0, 0.9231, 0.8462, -0.0117, -0.0069),
        '1': (1, 0.7895, 0.8133, -0.0047, 0.0000),
        '9': (2, 0.8837, 0.8592, 0.0235, -0.0258),
        'I': (0, 0.9875, 0.9848, -0.0171, -0.0095),
        'L': (0, 0.8985, 0.9728, 0.0087, -0.0000),
        'T': (2, 1.0065, 0.9851, -0.0077, 0.0125),
        'U': (1, 0.8684, 0.8933, -0.0347, 0.0051),
        'a': (2, 1.0185, 0.9662, -0.0013, 0.0071),
        'b': (2, 0.9514, 1.0013, 0.0084, 0.0029),
        'c': (2, 0.9565, 0.9787, 0.0210, 0.0102),
        'd': (2, 0.9514, 0.9851, 0.0223, 0.0051),
        'e': (2, 1.0065, 0.9569, 0.0155, 0.0133),
        'g': (0, 0.9768, 0.9595, -0.0057, 0.0251),
        'h': (0, 1.0500, 0.9464, 0.0023, -0.0063),
        'i': (2, 0.9540, 0.9440, 0.0088, -0.0124),
        'k': (0, 1.0167, 0.9446, -0.0050, 0.0094),
        'l': (0, 1.0232, 0.9714, -0.0065, -0.0063),
        'm': (1, 0.8664, 0.8333, -0.0085, 0.0000),
        'n': (1, 0.8709, 0.8083, -0.0104, -0.0063),
        'o': (2, 0.9485, 0.9634, 0.0158, -0.0011),
        'p': (2, 1.0093, 0.9940, -0.0032, 0.0115),
        'q': (2, 0.9537, 0.9853, 0.0162, 0.0069),
        'r': (2, 1.0060, 0.9533, 0.0186, -0.0063),
        's': (0, 0.9062, 0.9315, 0.0268, 0.0053),
        't': (1, 0.8584, 0.8203, -0.0044, -0.0048),
        'u': (2, 1.0551, 0.9500, 0.0067, -0.0012),
        'v': (1, 0.8263, 0.7825, 0.0189, -0.0215),
        'w': (2, 1.0403, 0.9727, -0.0107, 0.0056),
        'x': (1, 0.8300, 0.8389, 0.0071, 0.0123),
        'y': (0, 0.9875, 0.9537, 0.0029, 0.0123),
        'z': (2, 0.9120, 0.9333, 0.0145, -0.0155),
        '—': (0, 0.6569, 1.0500, 0.0336, -0.0175),
        '≈': (0, 1.0800, 0.9737, 0.0284, 0.0663),
        'ﬁ': (0, 1.1213, 0.9609, -0.0362, -0.0063),
        'ﬂ': (0, 1.0321, 0.9294, -0.0260, -0.0141),
    },
    'bold': {
        '-': (0, 1.0000, 1.1000, 0.0100, 0.0050),
        '.': (0, 0.9324, 0.8735, 0.0032, 0.0060),
        '3': (2, 0.9348, 0.8949, 0.0307, 0.0096),
        'B': (0, 0.9524, 0.9851, 0.0035, 0.0034),
        'N': (1, 0.8214, 0.8654, -0.0099, -0.0033),
        'P': (2, 0.9666, 0.9646, 0.0102, 0.0113),
        'S': (2, 0.8651, 0.9306, 0.0128, 0.0039),
        'a': (2, 0.9209, 0.9150, 0.0203, 0.0044),
        'c': (2, 0.9761, 0.9320, 0.0136, 0.0071),
        'd': (2, 0.9875, 0.9875, 0.0129, 0.0124),
        'e': (2, 1.0423, 0.9325, 0.0105, 0.0042),
        'g': (0, 0.9935, 0.9740, -0.0023, 0.0224),
        'i': (0, 0.9435, 0.9554, 0.0360, 0.0094),
        'l': (2, 0.9710, 0.9875, 0.0292, 0.0031),
        'm': (2, 1.0557, 0.9060, 0.0108, 0.0046),
        'n': (1, 0.8529, 0.8208, -0.0086, 0.0094),
        'o': (2, 1.0772, 0.9335, 0.0059, 0.0058),
        'r': (0, 0.9065, 0.9500, 0.0215, 0.0094),
        's': (1, 0.6425, 0.8274, 0.0332, 0.0076),
        't': (1, 0.7705, 0.8286, 0.0069, 0.0029),
        'u': (1, 0.8377, 0.8273, -0.0034, 0.0043),
        'v': (1, 0.7562, 0.8067, 0.0438, -0.0086),
    },
}
TEXT_RUNS = [
    ('italic', 47.317, 37.360, 37.360, '∂qx',
     (445.43, 460.75, 495.27)),
    ('roman', 47.317, 37.360, 37.360, '()',
     (482.45, 516.34)),
    ('italic', 98.592, 37.360, 37.360, '∂x',
     (469.56, 485.44)),
    ('roman', 72.962, 37.360, 37.360, '≈1(9)',
     (546.01, 580.16, 985.44, 996.57, 1013.94)),
    ('italic', 72.962, 37.360, 37.360, ',',
     (596.41,)),
    ('roman', 151.354, 37.211, 37.360, 'which allows gradient ﬂow through quantized operations without',
     (20.43, 48.23, 68.24, 78.33, 94.25, 123.61, 140.62, 150.44, 160.27, 178.76, 206.56, 230.41, 249.01, 262.86, 279.86, 298.69, 308.77, 325.41, 345.58, 366.67, 386.77, 405.26, 442.36, 454.12, 474.14, 487.68, 506.44, 526.2, 544.8, 574.16, 592.88, 612.64, 629.64, 649.81, 661.57, 671.65, 687.43, 704.32, 732.49, 751.25, 770.82, 787.45, 801.29, 818.3, 830.06, 840.14, 858.9, 879.06, 902.92, 930.71, 940.8, 952.55, 972.57, 991.33, 1011.09)),
    ('roman', 197.017, 37.360, 37.360, 'modiﬁcation.',
     (21.81, 51.33, 70.42, 89.32, 99.45, 120.37, 136.36, 153.43, 165.24, 175.36, 194.19, 214.44)),
    ('bold', 288.571, 45.455, 45.455, '3.3 Pruning via Norm-Based Selection',
     (21.81, 45.18, 56.27, 125.09, 152.99, 172.45, 199.63, 227.63, 242.27, 270.27, 305.31, 329.36, 343.99, 378.36, 411.99, 437.04, 456.49, 497.63, 513.9, 543.63, 566.63, 586.04, 608.59, 645.45, 668.36, 690.59, 705.36, 727.9, 748.63, 764.9, 779.54, 804.59)),
    ('roman', 345.650, 38.107, 37.360, 'To reduce resource usage, we prune spline connections by eval-',
     (20.69, 41.08, 71.83, 85.74, 103.0, 122.29, 142.52, 158.83, 187.45, 201.32, 218.35, 233.22, 252.42, 272.66, 286.53, 302.84, 331.42, 351.65, 366.51, 383.93, 402.98, 419.64, 439.6, 467.77, 496.35, 516.12, 530.3, 550.53, 571.19, 599.77, 614.63, 634.41, 644.47, 654.8, 675.45, 704.03, 720.34, 739.55, 760.2, 780.85, 798.15, 814.46, 826.51, 836.83, 856.04, 876.69, 903.14, 921.93, 953.1, 969.87, 988.8, 1006.22, 1016.28)),
    ('roman', 391.308, 38.107, 37.360, 'uating their contribution over the input domain. In contrast to',
     (21.81, 42.05, 59.46, 71.5, 81.83, 102.49, 134.5, 146.54, 167.04, 184.07, 194.4, 221.53, 237.84, 257.05, 277.7, 289.74, 303.92, 314.25, 333.03, 353.27, 365.31, 375.64, 394.84, 428.42, 447.36, 466.03, 483.06, 510.16, 522.2, 542.7, 572.69, 583.02, 603.67, 623.45, 643.68, 668.68, 687.96, 707.17, 737.27, 754.69, 765.02, 785.67, 807.01, 818.33, 851.94, 868.25, 887.46, 908.11, 920.15, 934.33, 951.74, 966.6, 991.6, 1003.64)),
    ('roman', 436.971, 37.696, 37.360, 'conventional LUT-based neural networks—which rely on sequen-',
     (21.81, 37.95, 56.95, 77.38, 95.81, 112.66, 133.09, 145.0, 155.22, 174.22, 194.65, 211.88, 231.1, 251.01, 277.28, 297.6, 310.34, 328.92, 346.15, 360.85, 377.97, 406.31, 426.75, 443.6, 463.61, 477.64, 494.86, 514.05, 534.48, 551.33, 563.24, 591.1, 610.1, 624.12, 643.42, 658.12, 686.1, 714.25, 734.54, 744.75, 760.88, 790.44, 804.16, 821.01, 830.96, 859.65, 878.65, 908.35, 923.05, 940.17, 959.13, 979.15, 996.0, 1016.43)),
    ('roman', 482.633, 38.107, 37.360, 'tial LUT indexing, making every LUT entangled with the next',
     (21.81, 33.85, 44.18, 61.6, 85.18, 105.31, 131.87, 168.14, 178.47, 199.12, 218.41, 235.17, 253.85, 264.17, 284.83, 303.88, 325.79, 355.9, 373.31, 392.82, 403.15, 423.81, 456.39, 473.19, 491.83, 508.86, 523.57, 556.76, 576.88, 603.44, 639.72, 656.75, 677.41, 689.45, 706.87, 727.52, 746.57, 756.63, 773.93, 806.74, 835.21, 845.54, 857.58, 891.61, 903.65, 924.15, 954.71, 975.37, 992.14, 1010.81)),
]

def element(parent, tag, **attrs):
    """Add one editable SVG primitive, translating Python-style attribute names."""
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def line(parent, x1, y1, x2, y2, width, **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE["ink"],
                   stroke_width=width, **attrs)


def text(parent, value, x, y, size, family, **attrs):
    element(parent, "text", x=x, y=y, font_size=size, font_family=family, **attrs).text = value


def page_text(svg):
    """Set display math and justified column text using calibrated font metrics."""
    page = group(svg, "page-excerpt")
    equation = group(page, "straight-through-estimator")
    line(equation, 444.65, 63.36, 530.65, 63.36, 2.092)
    for index, (style, baseline, em_x, em_y, content, positions) in enumerate(TEXT_RUNS):
        run = group(equation if index < 5 else page, f"text-run-{index+1}")
        run.set("aria-label", content)
        for char, x in zip(content.replace(" ", ""), positions):
            face, sx, sy, dx, dy = TYPE_FIT[style][char]
            transform = (f"translate({x+dx*em_x:.3f},{baseline+dy*em_y:.3f}) "
                         f"scale({sx*em_x/em_y:.5f},{sy})")
            text(run, char, 0, 0, em_y, FONTS["serif"][face], transform=transform,
                 font_style="italic" if style == "italic" else "normal",
                 font_weight="bold" if style == "bold" else "normal")


def quantizer_label(parent, name, x, y, angle, output=False):
    g = group(parent, name, transform=f"translate({x} {y}) rotate({angle})")
    # Baseline shifts are explicit so that the notation survives SVG editor imports.
    if output:
        positions = [(0.125, -.25, "q"), (17, 9.13, "l"), (24.2, -.375, "("),
                     (36.4, -.375, "x"), (51.3, 8.76, "l"), (60.25, 8.13, "+1"),
                     (89.2, -.25, ","), (106, -.5, "3 bits"), (194.5, -.25, ")")]
    else:
        positions = [(0, .5, "q"), (17, 9.38, "l"), (26.2, 9.63, "−1"),
                     (54.9, .5, "("), (67.1, .625, "x"), (82, 9.63, "l"),
                     (89.2, .375, ","), (105.125, .25, "2 bits"), (194.5, .25, ")")]
    for px, py, value in positions:
        family = FONTS["sans"] if "bits" in value else FONTS["math"]
        sx = 1.05 if value in ("+1", "−1") else 1.017 if value == "2 bits" else 1
        sy = .98 if "bits" in value else .94 if value == "+1" else 1
        text(g, value, 0, 0, 25.96 if py > 8 else 36.54, family,
             transform=f"translate({px} {py}) scale({sx} {sy})",
             font_style="italic" if value in ("q", "x", "l") else "normal")


def quantization_plot(svg):
    plot = group(svg, "layer-quantization")
    x, y, w, h = LAYOUT["plot_box"]
    element(plot, "rect", x=x, y=y, width=w, height=h, fill=PALETTE["plot"])
    grid = group(plot, "quantization-grid")
    dot = LAYOUT["dot"]
    for i in range(1, 8):
        y = LAYOUT["origin"][1] - i * 43.9656
        x = 279.56 if i in (5, 6) else 281.12
        line(grid, x, y, x+442.04, y, 4.7, stroke_dasharray=f"{dot} {dot}")
    for x, bottom, top in [(421.78, 1022.21, 708.81), (571.15, 1020.69, 710.46),
                           (721.55, 1014.60, 709.34)]:
        line(grid, x, bottom, x, top, 4.7, stroke_dasharray=f"{dot} {dot}")

    axes = group(plot, "axes")
    ox, oy = LAYOUT["origin"]
    for tx, ty, angle in [(844.91, oy, 0), (ox, 581.55, -90)]:
        arrow = group(axes, "input-axis" if angle == 0 else "output-axis",
                      transform=f"translate({tx} {ty}) rotate({angle})")
        length = LAYOUT["arrow_length"]
        line(arrow, -(tx-ox if not angle else oy-ty), 0, -length+1, 0, LAYOUT["axis_width"])
        element(arrow, "polygon", points=f"0,0 {-length},{length/2} {-length},{-length/2}")

    mapping = group(plot, "continuous-mapping")
    pairs = [f"{x},{y}" for x, y in CURVE]
    element(mapping, "path", d="M"+" C".join((pairs[0], " ".join(pairs[1:]))),
            fill="none", stroke=PALETTE["mapping"], stroke_width=2*dot,
            stroke_dasharray=f"{2*dot} {2*dot}")
    levels = group(plot, "quantized-levels", fill=PALETTE["levels"])
    for x, y in LEVELS:
        element(levels, "circle", cx=x, cy=y, r=LAYOUT["marker_radius"])
    labels = group(plot, "domain-labels")
    for value, x, y in [("a",272.96,1059.92), ("b",710.21,1064.96), ("b",244.50,723.085)]:
        text(labels, value, x, y, 45.67, FONTS["math"], font_style="italic")
    quantizer_label(plot, "input-notation", 397.67, 1065.62, 0)
    quantizer_label(plot, "output-notation", 246.33, 968.21, -90, output=True)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "KANELÉ — layer-wise uniform quantization"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    page_text(svg)
    quantization_plot(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
