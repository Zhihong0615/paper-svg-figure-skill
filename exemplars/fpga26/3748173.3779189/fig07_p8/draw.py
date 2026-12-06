"""Rebuild Figure 7 as editable SVG. All dimensions are in reference pixels."""

from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(
    ink="#000000",
    paper="#FFFFFF",
    panel="#F1F2F1",
    violet="#EDEAF1",
    blue="#DBEDF3",
    rose="#F1DCDA",
    peach="#FBEBDD",
    annotation="#808080",
)
FONTS = dict(oblique="DejaVu Sans", signal="DejaVu Sans Mono", heading="Liberation Sans")
# Optical metrics for mapping the original lettering to locally available faces.
# Each record holds face index, horizontal/vertical scale, bearing offsets and advance.
FACES = (
    FONTS["signal"],
    "Liberation Mono",
    "Lato",
    FONTS["heading"],
    "DejaVu Sans",
    "Inter",
    "Liberation Serif",
)
LETTERING = {
    "signal": {
        "'": (0, 1.178, 0.89, -1.086, -2.056, 14.0),
        ",": (0, 1.162, 1.118, -0.856, 0.322, 13.52),
        ".": (5, 1.39, 1.356, 2.353, -0.114, 14.0),
        "0": (4, 0.961, 0.891, 0.016, -0.369, 14.0),
        "1": (3, 1.046, 0.966, 0.483, -0.041, 14.0),
        "2": (0, 0.945, 0.892, 0.648, 0.044, 14.0),
        "3": (0, 0.918, 0.9, 0.681, -0.034, 14.0),
        "4": (0, 1.031, 0.944, -0.289, 0.669, 13.76),
        "5": (0, 0.926, 0.902, 0.724, -0.207, 13.52),
        "6": (4, 0.907, 0.884, 0.344, -0.254, 13.81),
        "8": (0, 0.945, 0.912, 0.477, 0.328, 13.52),
        "9": (4, 0.895, 0.88, 0.515, -0.662, 14.0),
        ":": (1, 1.188, 0.967, -1.128, -0.031, 13.57),
        "A": (0, 1.048, 0.927, -0.284, 0.597, 14.0),
        "B": (0, 0.927, 0.909, 0.494, -0.024, 13.76),
        "C": (0, 1.063, 0.892, -0.36, -0.238, 13.76),
        "D": (0, 1.036, 0.912, -0.092, 0.152, 13.52),
        "E": (0, 0.893, 0.907, 0.908, 0.239, 13.52),
        "F": (4, 0.973, 0.923, 0.439, 0.289, 13.52),
        "I": (0, 1.02, 0.906, -0.265, 0.421, 13.52),
        "L": (2, 0.937, 0.931, 1.364, 0.282, 13.63),
        "M": (1, 1.046, 1.02, -0.309, 0.17, 13.52),
        "N": (1, 1.033, 1.019, -0.05, 0.449, 13.76),
        "O": (1, 1.058, 0.995, -0.168, 0.075, 13.76),
        "P": (0, 0.96, 0.935, 0.026, 0.63, 13.52),
        "R": (0, 0.862, 0.926, 1.099, 0.228, 13.76),
        "S": (2, 1.012, 0.953, 0.475, 0.506, 13.76),
        "[": (1, 0.95, 1.017, 0.193, -0.153, 14.0),
        "]": (1, 0.948, 1.018, 0.862, -0.147, 13.62),
        "a": (2, 1.078, 1.025, 1.068, -0.179, 14.0),
        "b": (2, 0.97, 0.992, 0.826, -0.25, 13.52),
        "c": (4, 0.927, 0.905, 1.169, -0.129, 13.52),
        "d": (2, 0.985, 0.991, 0.591, 0.206, 13.76),
        "e": (0, 0.946, 0.921, 0.621, -0.019, 13.76),
        "g": (2, 1.07, 1.061, 0.629, 0.836, 13.57),
        "i": (0, 1.007, 0.916, -0.003, -0.02, 14.0),
        "k": (4, 0.961, 0.957, 0.575, 0.242, 13.52),
        "l": (1, 1.012, 1.001, -0.092, 0.223, 14.0),
        "m": (1, 0.97, 0.954, 0.309, -0.017, 13.53),
        "n": (0, 0.997, 0.922, 0.108, -0.012, 13.52),
        "o": (4, 0.954, 0.918, 0.393, 0.145, 14.05),
        "p": (2, 0.979, 1.023, 0.929, 0.131, 13.52),
        "r": (0, 1.006, 0.917, -1.175, 0.088, 14.0),
        "s": (0, 0.986, 0.927, 0.235, 0.008, 14.0),
        "t": (0, 1.08, 0.934, -0.821, -0.043, 14.0),
        "u": (0, 1.004, 0.95, -0.017, -0.078, 14.0),
        "w": (1, 0.942, 0.988, 0.552, 0.065, 13.52),
        "x": (5, 1.069, 0.95, 0.42, 0.038, 14.0),
        "y": (3, 1.06, 0.979, 0.872, 0.228, 14.0),
        "z": (5, 0.984, 0.953, 0.873, -0.071, 13.81),
        "{": (4, 0.955, 1.013, -0.408, 0.445, 13.52),
        "}": (4, 0.963, 1.017, 0.364, 0.492, 13.76),
    },
    "heading": {
        ",": (3, 0.998, 1.078, 0.236, 0.05, 6.01),
        "-": (0, 1.021, 0.882, -2.642, -1.217, 8.61),
        "0": (0, 1.041, 1.021, -0.096, 0.017, 14.0),
        "1": (5, 0.955, 0.949, 1.919, -0.094, 14.3),
        "5": (5, 1.039, 1.029, -0.451, 0.149, 14.36),
        "6": (5, 0.97, 1.037, 0.249, 0.242, 13.97),
        "E": (3, 0.806, 1.108, 0.972, -0.139, 13.6),
        "F": (5, 0.98, 1.027, 0.4, -0.552, 13.02),
        "M": (5, 1.027, 1.059, 0.25, 0.046, 22.01),
        "P": (3, 0.899, 1.069, 0.766, -0.844, 15.0),
        "S": (3, 0.842, 1.103, 0.465, -0.013, 13.5),
        "[": (4, 1.104, 1.106, 0.127, 2.037, 8.06),
        "]": (4, 1.096, 1.106, -1.587, 2.036, 8.06),
        "a": (5, 0.986, 1.035, 0.245, 0.146, 13.5),
        "b": (5, 1.107, 1.036, -0.153, 0.098, 15.5),
        "e": (5, 0.985, 1.026, 0.502, 0.024, 13.67),
        "g": (4, 1.02, 1.02, 0.249, 0.187, 15.1),
        "i": (4, 1.134, 1.008, -0.127, -0.112, 6.51),
        "l": (4, 1.17, 0.999, -0.192, 0.036, 6.51),
        "m": (3, 1.123, 1.044, 0.491, 0.225, 22.61),
        "n": (1, 1.123, 1.042, -0.051, -0.11, 15.05),
        "o": (4, 1.037, 1.009, -0.027, -0.013, 15.1),
        "p": (5, 1.104, 1.035, -0.092, 0.123, 15.12),
        "s": (5, 0.912, 1.026, -0.237, 0.04, 10.99),
        "t": (5, 1.232, 1.055, 0.519, 0.356, 9.01),
        "u": (3, 1.116, 1.048, 0.368, 0.28, 15.0),
        "w": (4, 1.071, 0.987, -0.155, 0.178, 20.03),
        "x": (4, 0.916, 0.997, 0.368, 0.07, 13.02),
        "y": (0, 0.978, 1.023, -0.49, 0.346, 12.97),
        "z": (0, 0.97, 0.992, -1.214, 0.151, 11.99),
    },
}

OBLIQUE_ADVANCES = {
    "A": 16.551,
    "P": 14.531,
    "o": 14.765,
    "r": 9.025,
    "D": 17.522,
    "B": 15.033,
    "C": 15.023,
    "O": 18.025,
    "p": 15.511,
    "e": 13.525,
    "a": 13.5,
    "n": 15.033,
    "d": 15.034,
    " ": 5.935,
    "c": 11.514,
    "k": 13.5,
    "i": 6.511,
    "R": 14.958,
    "N": 17.597,
    "5": 13.721,
    "L": 12.52,
    "U": 17.276,
    "T": 13.698,
    "2": 13.721,
    "3": 13.721,
}

LAYOUT = dict(
    width=984,
    height=504,
    stroke=3.52,
    pitch=13.75,
    panel="M21.07 341.14 H648.53 V116.69 L583.13 51.26 H21.07 Z",
    dsp=(126.9, 357.86, 155.58, 123.95),
    norm=(674.15, 357.86, 122.95, 123.95),
)
# Port, label origin, word origin, baseline, packed word, colored field extents.
PACKING = [
    (
        "APort",
        40.04,
        188.8,
        140.3,
        "{0,xexp[3:0],11'b0,1,xmant[9:0]}",
        [(219.5, 116.8, 125, 34.1, "violet"), (447.6, 116.8, 164.7, 34.1, "violet")],
    ),
    (
        "DPort",
        38.84,
        188.8,
        185.9,
        "{0,yexp[3:0],11'b0,1,ymant[9:0]}",
        [(219.5, 160.2, 125, 34.2, "blue"), (447.6, 160.2, 164.7, 34.2, "blue")],
    ),
    (
        "BPort",
        41.54,
        299.0,
        234.4,
        "{0,1,5'b0,1,wzmant[9:0]}",
        [(334.9, 208.9, 14.5, 34.2, "peach"), (432.8, 208.9, 179.5, 34.2, "rose")],
    ),
    (
        "CPort",
        41.34,
        147.5,
        280.3,
        "{0,wzexp[3:0],16'b0,crt[5:0],16'b0}",
        [(176.3, 256.5, 139.1, 34.2, "rose"), (418.5, 256.5, 111.1, 34.2, "peach")],
    ),
    (
        "RND",
        54.06,
        367.9,
        326.2,
        "{0,1,21'b0,1,16'b0}",
        [(403.8, 300.6, 14.5, 34.2, "peach"), (515, 300.6, 14.6, 34.2, "peach")],
    ),
]
# Mux x and centerline, wire ends, data labels and baselines, register x.
SELECTORS = [
    (747.02, 102.36, 668.4, 859.8, "wmant", "zmant", "wzmant", 669.3, 70.1, 111.3, 778.8, 79, 795.6),
    (
        799.81,
        206.57,
        677.3,
        899.2,
        "wexp[3:0]",
        "zexp[3:0]",
        "wzexp",
        672,
        174.3,
        215.9,
        833.2,
        183.3,
        848.3,
    ),
    (
        814,
        310.77,
        674.5,
        957.5,
        "xmant[5:0]",
        "ymant[5:0]",
        "crt[5:0]",
        672.4,
        278.5,
        320.1,
        857.1,
        284.1,
        906.7,
    ),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, x, y, w, h, color, outline=False):
    return element(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        fill=PALETTE[color],
        stroke=PALETTE["ink"] if outline else "none",
        stroke_width=LAYOUT["stroke"],
    )


def path(g, d, color="none", weight=None, **attrs):
    return element(
        g,
        "path",
        d=d,
        fill=PALETTE.get(color, color),
        stroke=PALETTE["ink"],
        stroke_width=LAYOUT["stroke"] if weight is None else weight,
        **attrs,
    )


def wire(g, x, y, end):
    path(g, f"M{x} {y} H{end}")


def label(g, x, y, value, role="signal", italic=False, color="ink"):
    if italic:
        # The reference uses oblique upright letters with explicit advances.
        unit = 0.84 if color == "annotation" else 1
        width, height, slant = 1.016, 1.036, -0.342
        cursor, origins = 0, []
        for char in value:
            origins.append(f"{cursor / width:.2f}")
            cursor += OBLIQUE_ADVANCES.get(char, 14)
        element(
            g,
            "text",
            x=" ".join(origins),
            font_family=FONTS["oblique"],
            font_size=24,
            fill=PALETTE[color],
            transform=f"translate({x + 0.04} {y + 0.05}) scale({unit}) matrix({width} 0 {slant * height} {height} 0 0)",
            **{"xml:space": "preserve"},
        ).text = value
        return
    if role == "signal" and not value.startswith("{"):
        x -= 0.35
        y -= 0.32
    metrics = LETTERING[role]
    unit = 0.84 if color == "annotation" else 1
    letters = element(
        g, "g", transform=f"translate({x} {y}) scale({unit})", aria_label=value, fill=PALETTE[color]
    )
    cursor = 0
    pitch = 13.86 if value.startswith("{0,wzexp") else LAYOUT["pitch"]
    for i, char in enumerate(value):
        face, sx, sy, dx, dy, advance = metrics.get(char, (0, 1, 1, 0, 0, 5.6 if char == " " else 14))
        offset = i * pitch - (0.24 if i % 2 else 0) if role == "signal" else cursor
        if char != " ":
            glyph = element(
                letters,
                "text",
                font_family=FACES[face],
                font_size=24,
                transform=f"translate({offset + dx:.3f} {dy}) scale({sx} {sy})",
            )
            glyph.text = char
            if (
                role == "signal"
                and char == "0"
                and FACES[face] in ("Lato", "DejaVu Sans", "Liberation Sans", "Inter")
            ):
                slash = path(letters, "M2.5 -4 l8.8 -7", weight=2.05, stroke_linecap="butt")
                slash.set("transform", glyph.get("transform"))
            if role == "signal" and not value.startswith("{"):
                glyph.set("stroke", PALETTE["ink"])
                glyph.set("stroke-width", "0.34")
        cursor += advance


def packing(root):
    g = group(root, "operand-packing")
    dotted = dict(stroke_dasharray="2.087 4.173")
    path(g, LAYOUT["panel"], "panel", 2.1, **dotted)
    path(g, "M123.13 120.59 V332.18", "none", 2.1, **dotted)
    label(g, 40.94, 91.02, "Operand  Packing", italic=True)
    path(g, "M41.4 92.85 H242.29", "none", 1.25)
    label(g, 318, 91.1, "[x mul w], [y mul z]", role="heading")
    for (name, x, start, y, word, fields), base in zip(PACKING, [141.7, 187.9, 235, 283.3, 328.4]):
        row = group(g, "packing-" + name)
        for field in fields:
            box(row, *field)
        label(row, x, base, name, italic=True)
        label(row, start, y, word)


def selector(root, index, spec):
    x, y, left, end, a, b, out, lx, ay, by, ox, oy, reg = spec
    g = group(root, "selector-" + out.split("[")[0])
    wire(g, left, y - 18.28, x)
    wire(g, left, y + 17.97, x)
    wire(g, x + 24.5, y, end)
    path(g, f"M{x} {y - 36.6} l24.5 19.5 v34.2 l-24.5 19.5 Z", "violet")
    if index == 2:
        path(g, f"M{x + 38.2} {y - 13} l26.3 13 -26.3 13 Z", "violet")
        element(
            g,
            "ellipse",
            cx=x + 71.5,
            cy=y,
            rx=6.1,
            ry=5.4,
            fill=PALETTE["violet"],
            stroke=PALETTE["ink"],
            stroke_width=LAYOUT["stroke"],
        )
    box(g, reg, y - 11.75, 16.32, 36.33, "paper", True)
    path(g, f"M{reg} {y + 5.8} l8.3 6 -8.3 5.5", weight=3.15)
    for xx, yy, word in [(lx, ay, a), (lx, by, b), (ox, oy, out)]:
        label(g, xx, yy, word)
    label(
        g,
        897.59,
        [63.9, 152.8, 241.7][index],
        f"{[5, 2, 3][index]} LUTs",
        italic=True,
        color="annotation",
    )


def datapath(root):
    dsp = group(root, "dsp48e2")
    box(dsp, *LAYOUT["dsp"], "blue", True)
    for pin, y, base in zip(
        ["A", "D", "B", "C", "INMODE"],
        [374.76, 393.56, 413.1, 433.31, 457.66],
        [381.1, 400.2, 421.1, 442.3, 464.9],
    ):
        wire(dsp, 111.5 if pin == "INMODE" else 94.6, y, 126.9)
        label(dsp, 21.9 if pin == "INMODE" else 65.2, base, pin)
    wire(dsp, 282.7, 415.27, 442.58)
    for x, y, s in [
        (156.2, 413, "DSP48E2"),
        (163.3, 443.1, "clk x2"),
        (298.8, 374.1, "P[21:0]"),
        (298.8, 404.2, "MantMulRes"),
        (299.3, 448.2, "P[42:38]"),
        (299.3, 478.3, "ExpAddRes"),
    ]:
        label(dsp, x, y, s)
    norm = group(root, "normalization")
    box(norm, *LAYOUT["norm"], "violet", True)
    for s, x, baseline, y in [
        ("Sign", 563.4, 373.2, 381.41),
        ("Exp.msb", 565.4, 403.5, 411.4),
        ("MantRes", 565.4, 436.7, 441.53),
        ("ExpRes", 564, 466.1, 473.8),
    ]:
        wire(norm, 540.6, y, 674)
        label(norm, x, baseline, s)
    wire(norm, 797.1, 421.98, 930.68)
    for x, y, s in [
        (708.4, 398.1, "Norm"),
        (701.6, 428.1, "Logic"),
        (694.5, 458.2, "clk x1"),
        (814.1, 381.5, "Final"),
        (814.1, 411.4, "FP16Out"),
        (811.6, 476.2, "x2"),
    ]:
        label(norm, x, y, s)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element(
        "svg",
        dict(xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}"),
    )
    svg.set("stroke-linejoin", "round")
    svg.set("stroke-linecap", "round")
    box(svg, 0, 0, w, h, "paper")
    label(
        group(svg, "format-title"),
        21.4,
        39.2,
        "FP16 Mul, 1-bit Sign, 10-bit Mantisa, 5-bit Exponent",
        role="heading",
    )
    packing(svg)
    for index, spec in enumerate(SELECTORS):
        selector(svg, index, spec)
    datapath(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
