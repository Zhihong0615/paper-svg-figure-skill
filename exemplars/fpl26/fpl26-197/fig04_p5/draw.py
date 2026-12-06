"""Generate an editable vector recreation of the COMET Cache receiver."""

from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "outline": "#042433",
    "panel": "#d9d9d9",
    "module": "#f2f2f2",
    "fsm": "#61caf3",
    "state": "#84e291",
    "bram": "#f2aa84",
    "input": "#e97131",
    "output": "#0f9ed5",
}
FONTS = {"body": "Lato", "heading": "Lato"}
LAYOUT = {
    "canvas": (1629, 569),
    "stroke": 2.4,
    "panels": {
        "preprocessor": (79.88, 50.73, 836.86, 227.88),
        "data-manager": (951.81, 50.73, 646.44, 227.88),
        "completion-manager": (74.87, 322.62, 648.11, 220.02),
    },
}


def node(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def group(parent, name):
    return node(parent, "g", id=name)


def box(g, x, y, w, h, fill, r=0, **attrs):
    return node(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r * 1.063,
        ry=r,
        fill=PALETTE[fill],
        stroke=PALETTE["outline"],
        stroke_width=LAYOUT["stroke"],
        **attrs,
    )


# Each entry specifies advance, bearing and baseline corrections, font size,
# and fitted glyph width, all relative to one em.
TYPE_METRICS = {
    "body": {
        " ": (0.2854, 0, 0, 1, 0.5),
        "#": (0.6021, -0.0282, 0.0097, 0.9361, 0.6532),
        "&": (0.6443, -0.0108, 0.0052, 0.9098, 0.654),
        "-": (0.333, -0.0182, 0.1121, 1.0841, 0.3682),
        ".": (0.1764, -0.0013, 0.0052, 0.8954, 0.2251),
        "/": (0.2854, -0.0211, -0.0335, 0.865, 0.3207),
        "0": (0.5155, 0.0093, 0.005, 0.9366, 0.5016),
        "1": (0.5155, 0.09, 0, 0.9225, 0.34),
        ">": (0.6002, -0.0862, 0.0083, 1.0454, 0.726),
        "A": (0.6902, 0.0, 0.0, 0.9361, 0.6866),
        "B": (0.5799, -0.0019, 0.0, 0.9225, 0.6047),
        "C": (0.7272, -0.0011, 0.005, 0.9366, 0.7035),
        "D": (0.7732, -0.0103, 0.0, 0.9225, 0.7833),
        "E": (0.5155, -0.0006, 0.0, 0.9225, 0.5283),
        "F": (0.4878, 0.0062, 0.0, 0.9225, 0.4724),
        "G": (0.7652, 0.0109, 0.005, 0.9366, 0.7396),
        "H": (0.7548, -0.0081, 0.0, 0.9225, 0.7686),
        "I": (0.2577, 0.0011, 0.0, 0.9225, 0.2544),
        "M": (0.8008, -0.0016, 0.0, 0.9225, 0.8088),
        "N": (0.8008, -0.0162, 0.0, 0.9225, 0.8414),
        "O": (0.8468, -0.0011, 0.005, 0.9366, 0.8495),
        "P": (0.5246, -0.01, 0.0, 0.9225, 0.5476),
        "Q": (0.8476, -0.0045, 0.0008, 0.9308, 0.8156),
        "R": (0.6259, -0.0079, 0.0, 0.9225, 0.6315),
        "S": (0.4695, 0.0158, 0.005, 0.9366, 0.46),
        "T": (0.5457, -0.0003, 0.0, 0.9225, 0.6216),
        "U": (0.7272, -0.0161, 0.0051, 0.9296, 0.7661),
        "a": (0.4419, -0.0036, 0.0053, 0.8852, 0.4894),
        "b": (0.5155, -0.003, 0.0052, 0.9045, 0.516),
        "c": (0.451, 0.0051, 0.0053, 0.8852, 0.4233),
        "d": (0.5246, 0.0036, -0.0045, 0.8914, 0.528),
        "e": (0.497, 0.0091, 0.0053, 0.8852, 0.4861),
        "f": (0.2577, -0.0135, 0.0, 0.9296, 0.3296),
        "g": (0.4419, -0.0228, 0.0546, 0.9629, 0.4761),
        "h": (0.5155, 0.0033, 0.0, 0.8974, 0.5034),
        "i": (0.2301, 0.0162, 0.0, 0.8446, 0.1971),
        "l": (0.2301, -0.0067, 0.0, 0.8974, 0.2338),
        "m": (0.7917, -0.0065, 0.0, 0.8749, 0.8026),
        "n": (0.5155, 0.0033, 0.0, 0.8749, 0.5034),
        "o": (0.5707, 0.0007, 0.0054, 0.8664, 0.5742),
        "p": (0.5155, -0.0038, 0.0582, 0.97, 0.5227),
        "q": (0.5155, -0.0011, 0.0582, 0.97, 0.5211),
        "r": (0.4051, -0.0091, 0.0, 0.8749, 0.4287),
        "s": (0.3958, 0.0153, 0.0053, 0.8852, 0.375),
        "t": (0.3406, -0.0206, 0.0057, 0.7917, 0.3729),
        "u": (0.5155, 0.0078, 0.0053, 0.8749, 0.503),
        "v": (0.451, -0.0044, 0.0097, 0.8836, 0.4605),
        "w": (0.7409, -0.0097, 0.0097, 0.8836, 0.7654),
        "x": (0.5155, -0.0053, 0.0, 0.8644, 0.5297),
        "–": (0.5155, -0.1213, 0.0208, 0.9007, 0.7577),
        "’": (0.2301, -0.0219, -0.0571, 0.7951, 0.2491),
        "≥": (0.601, -0.0688, -0.0114, 1.0486, 0.7276),
    },
    "heading": {
        " ": (0.2852, 0, 0, 1, 0.5),
        "&": (0.7732, 0.0054, 0.0051, 0.9176, 0.7445),
        "-": (0.3397, -0.0145, 0.1189, 1.1387, 0.3776),
        "/": (0.2854, -0.0169, -0.0287, 0.8541, 0.3183),
        ":": (0.1727, -0.0027, 0.0052, 0.8939, 0.2847),
        "A": (0.8084, 0.0111, 0.0, 0.9036, 0.7779),
        "C": (0.7917, 0.0132, 0.0051, 0.9176, 0.7276),
        "D": (0.8233, -0.0029, 0.0, 0.9036, 0.8138),
        "I": (0.3406, -0.0048, 0.0, 0.9036, 0.3523),
        "M": (0.909, 0.0062, 0.0, 0.9036, 0.9009),
        "P": (0.673, 0.0051, 0.0, 0.9036, 0.6458),
        "R": (0.6996, -0.0027, 0.0, 0.9036, 0.6921),
        "S": (0.6237, 0.0303, 0.0051, 0.9176, 0.59),
        "U": (0.8468, -0.0082, 0.0051, 0.9106, 0.8615),
        "V": (0.6425, 0.0102, 0.0097, 0.9168, 0.7181),
        "a": (0.5439, 0.0075, 0.0053, 0.8869, 0.5985),
        "c": (0.5155, 0.0117, 0.0053, 0.8869, 0.4761),
        "d": (0.5985, 0.0048, 0.0053, 0.8865, 0.5942),
        "e": (0.5707, 0.0103, 0.0053, 0.8869, 0.5521),
        "g": (0.5523, 0.0049, 0.0582, 0.97, 0.5529),
        "h": (0.5984, 0.0045, 0.0, 0.8795, 0.5904),
        "i": (0.2762, 0.02, 0.0, 0.8924, 0.238),
        "k": (0.5707, 0.0034, 0.0, 0.8795, 0.5789),
        "l": (0.2777, 0.0032, 0.0, 0.8795, 0.2706),
        "m": (0.9848, -0.0025, 0.0, 0.8767, 0.9862),
        "n": (0.5989, 0.0045, 0.0, 0.8767, 0.5904),
        "o": (0.6157, 0.0049, 0.0053, 0.8869, 0.6005),
        "p": (0.5987, -0.0012, 0.0595, 0.9912, 0.6003),
        "q": (0.5985, 0.0048, 0.0595, 0.9912, 0.5936),
        "r": (0.4508, -0.0081, 0.0, 0.8767, 0.4794),
        "s": (0.4419, 0.017, 0.0053, 0.8869, 0.4212),
        "t": (0.4143, -0.0062, 0.0053, 0.8773, 0.4158),
        "u": (0.5985, 0.0097, 0.0053, 0.8767, 0.5898),
        "v": (0.5272, 0.0, 0.0097, 0.8852, 0.5233),
        "y": (0.5258, 0.0, 0.0534, 0.97, 0.5224),
    },
}

# Text records are (baseline x, baseline y, em size, style, content).
LABELS = {
    "preprocessor": [
        (81.21, 39.73, 29.16, "bold", "Preprocessor"),
        (31.4, 157.6, 22.68, "body", "PSN"),
        (121.69, 143.46, 22.68, "shadow", "Path/"),
        (117.72, 170.17, 22.68, "shadow", "Stripe"),
        (121.78, 196.89, 22.68, "shadow", "Calc."),
        (445.28, 121.45, 22.68, "shadow", "eStripe 0"),
        (443.16, 170.17, 22.68, "shadow", "eStripe 1"),
        (439.92, 245.61, 22.68, "shadow", "eStripe N"),
        (336.63, 80.59, 22.68, "bold", "eStripe Vector"),
        (695.02, 79.02, 22.68, "bold", "Completion"),
        (650.24, 105.74, 22.68, "bold", "Checking / Initiation"),
        (847.13, 181.17, 22.68, "shadow", "min"),
        (199.35, 159.17, 22.68, "body", "Stripe"),
        (198.93, 189.03, 22.68, "body", "Path"),
        (294.41, 129.31, 22.68, "shadow", "DeMux"),
        (371.39, 123.02, 29.16, "body", "≥"),
        (372.19, 173.32, 29.16, "body", "≥"),
        (371.35, 247.18, 29.16, "body", "≥"),
        (124.81, 255.04, 25.92, "body", "Timer"),
        (855.84, 253.47, 29.16, "body", ">"),
        (722.53, 259.75, 19.44, "shadow", "Prev Cmpl."),
        (857.1, 214.18, 29.16, "body", "–"),
    ],
    "data-manager": [
        (954.69, 41.3, 29.16, "bold", "Data Manager"),
        (1025.74, 74.31, 22.68, "body", "Update"),
        (1004.55, 101.02, 22.68, "body", "Requests Q"),
        (1039.05, 176.46, 22.68, "body", "Read"),
        (1007.0, 203.18, 22.68, "body", "Requests Q"),
        (1189.02, 218.89, 22.68, "body", "Read Request"),
        (1155.69, 245.61, 22.68, "body", "Polling/Handling FSM"),
        (1179.2, 116.74, 22.68, "body", "Update Request"),
        (1156.74, 143.46, 22.68, "body", "Polling/Handling FSM"),
        (1463.67, 113.6, 22.68, "body", "BRAM"),
        (1463.67, 148.17, 22.68, "body", "BRAM"),
        (1463.67, 217.32, 22.68, "body", "BRAM"),
        (1463.67, 251.9, 22.68, "body", "BRAM"),
        (1420.77, 64.88, 17.82, "bold", "Set-Associative"),
        (1403.02, 85.31, 17.82, "bold", "tag & data memory"),
        (1390.89, 107.31, 19.44, "body", "rd"),
        (1390.89, 151.31, 19.44, "body", "wr"),
        (1390.89, 209.46, 19.44, "body", "rd"),
        (1390.89, 251.9, 19.44, "body", "wr"),
    ],
    "interconnects": [
        (410.69, 308.47, 22.68, "bold", "Update Request:"),
        (596.89, 308.47, 22.68, "body", "Stripe & Path Bundle"),
        (452.74, 394.91, 22.68, "bold", "Read Request:"),
        (614.98, 394.91, 22.68, "body", "Completed Stripe Number"),
        (772.2, 462.49, 22.68, "bold", "Read Response:"),
        (
            946.71,
            462.49,
            22.68,
            "body",
            "Drop Counts of Each Path Starting from Stripe #",
        ),
        (804.96, 515.92, 22.68, "body", "To Host"),
        (741.64, 542.64, 22.68, "body", "Completion Metadata"),
        (1275.88, 343.05, 22.68, "body", "Input"),
        (1265.79, 387.05, 22.68, "body", "Output"),
        (431.24, 357.19, 22.68, "body", "min – 1 if min - 1 > prev cmpl."),
    ],
    "completion-manager": [
        (80.12, 313.19, 29.16, "bold", "Completion Manager"),
        (98.3, 352.48, 22.68, "body", "Completion Q"),
        (277.12, 368.19, 22.68, "body", "Completion"),
        (275.24, 394.91, 22.68, "body", "Divider FSM"),
        (580.54, 420.06, 22.68, "body", "Outstanding"),
        (580.12, 446.77, 22.68, "body", "Response Q"),
        (360.0, 460.92, 25.92, "body", "Drop Bitmap"),
        (341.89, 492.35, 25.92, "body", "Generation FSM"),
        (107.69, 446.77, 22.68, "shadow", "Next to Cmpl."),
        (124.18, 487.64, 22.68, "shadow", "Cumulative"),
        (114.0, 514.35, 22.68, "shadow", "Stripes’ Drop"),
    ],
}


def draw_labels(g, section):
    layer = group(g, section + "-labels")
    for x, y, em, style, value in LABELS[section]:
        bold = style == "bold"
        options = {"filter": "url(#text-shadow)"} if style == "shadow" else {}
        rotate = " rotate(90) scale(.9408 1.0629)" if value == "DeMux" else ""
        t = node(
            layer,
            "text",
            transform=f"translate({x} {y}){rotate}",
            font_family=FONTS["heading" if bold else "body"],
            font_weight=900 if bold else 500,
            aria_label=value,
            **options,
        )
        advance = 0
        for char in value:
            step, dx, dy, sy, length = TYPE_METRICS["heading" if bold else "body"].get(
                char, (0.5, 0, 0, 1, 0.5)
            )
            span = node(
                t,
                "tspan",
                x=round(advance + dx * em, 2),
                y=round(dy * em, 2),
                font_size=round(sy * em, 2),
                textLength=round(length * em * (1 if bold else 0.97), 2),
                lengthAdjust="spacingAndGlyphs",
            )
            span.text = char
            advance += em * step
            if char == " " and value == "eStripe Vector":
                advance -= 0.18 * em


def wire(g, points, arrow=True, color="ink", weight=2.35, head=10):
    """Orthogonal or oblique wire with a terminal triangular arrow."""
    coords = list(points)
    if arrow:
        x, y = coords[-1]
        dx, dy = x - coords[-2][0], y - coords[-2][1]
        scale = head / math.hypot(dx, dy)
        dx, dy = dx * scale, dy * scale
        coords[-1] = (x - dx, y - dy)
        node(
            g,
            "polygon",
            points=f"{x},{y} {x - dx + dy * 0.46},{y - dy - dx * 0.46} {x - dx - dy * 0.46},{y - dy + dx * 0.46}",
            fill=PALETTE[color],
        )
    node(
        g,
        "polyline",
        points=" ".join(f"{x},{y}" for x, y in coords),
        fill="none",
        stroke=PALETTE[color],
        stroke_width=weight,
    )


def queue(g, x, y, w, h):
    box(g, x, y, w, h, "module", 4)
    for offset in (18.4, 38.6, 58.5, 78.6):
        wire(g, [(x + offset, y), (x + offset, y + h)], False)


def operator(g, x, y, ry=12.57):
    node(
        g,
        "ellipse",
        cx=x,
        cy=y,
        rx=16.7,
        ry=ry,
        fill=PALETTE["panel"],
        stroke=PALETTE["outline"],
        stroke_width=LAYOUT["stroke"],
    )


def dots(g, x, y, horizontal=False):
    for i in range(3):
        node(
            g,
            "rect",
            x=x + (7.5 * i if horizontal else 0),
            y=y + (0 if horizontal else 7.07 * i),
            width=3.5,
            height=3.5,
        )


def preprocessor(g):
    box(g, 96.58, 123.02, 96.88, 81.72, "fsm", 14)
    box(g, 99.92, 228.32, 115.26, 37.72, "module", 6, filter="url(#shadow)")

    vector = group(g, "estripe-vector")
    box(vector, 263.62, 57.02, 304.01, 213.74, "module", 36, filter="url(#shadow)")

    box(vector, 275.31, 113.6, 55.12, 99.01, "panel", 9)

    wire(g, [(193.5, 162.5), (275, 162.5)], weight=3.4)

    wire(vector, [(330.3, 162.3), (363.9, 162.3)])
    for y in [113.6, 236.8]:
        wire(vector, [(347.3, 162.3), (347.3, y), (364, y)])
    for cy, ry, x, top, w, h in [
        (114.38, 13.36, 420.64, 96.31, 135.30, 34.58),
        (163.10, 13.36, 418.96, 146.60, 133.63, 33),
        (237.75, 12.57, 418.96, 222.04, 133.63, 33),
    ]:
        operator(vector, 380.55, cy, ry)
        wire(vector, [(397.25, cy), (x, cy)])
        box(vector, x, top, w, h, "state", h / 6)

    dots(vector, 477.2, 198.2)
    check = group(g, "completion-check")
    box(check, 602.71, 55.45, 304.01, 215.31, "module", 37, filter="url(#shadow)")

    wire(g, [(567.5, 162.5), (602.5, 162.5)], weight=3.5)
    for y, h in [(110.45, 23.57), (140.31, 22), (168.6, 23.57), (226.75, 22)]:
        box(check, 614.4, y, 68.49, h, "state", 4)
    for y in [122, 151.2]:
        wire(check, [(683, y), (695.5, y), (695.5, 138), (707.8, 138)])
    wire(check, [(683, 237.6), (695.7, 237.6), (695.7, 204.7), (709.6, 204.7)])
    box(check, 707.9, 127.7, 70, 22.1, "state", 4)
    box(check, 709.6, 193.9, 70.3, 21.9, "state", 4)
    dots(check, 646, 204.8)
    dots(check, 744.5, 167.2)
    dots(check, 788.2, 171.6, True)
    box(check, 830, 162.3, 69.8, 23.7, "state", 4)

    wire(check, [(865, 186), (865, 232)])
    operator(check, 864.96, 204.75)
    wire(check, [(767.8, 239.6), (767.8, 221.4), (865, 221.4)], False)
    operator(check, 864.96, 244.04)
    box(check, 699.59, 239.32, 135.30, 26.72, "state", 4)


def memory(g):
    # Each memory port has its own queue, polling FSM, and read/write buses.
    ports = [
        (
            "update",
            (1008.61, 110.45, 95.21, 25.15),
            (1135.56, 96.31, 238.86, 53.43),
            [(90.02, 34.58, 110.49), (123.02, 36.15, 135.63)],
        ),
        (
            "read",
            (1013.62, 212.61, 93.54, 23.57),
            (1133.89, 198.46, 240.53, 51.86),
            [(192.17, 36.15, 212.64), (226.75, 34.58, 237.79)],
        ),
    ]
    for name, fifo, fsm, banks in ports:
        row = group(g, name + "-port")
        queue(row, *fifo)
        x, y, w, h = fifo
        cy = y + h / 2
        wire(row, [(x + w, cy), (fsm[0], cy)])
        box(row, *fsm, "fsm", fsm[3] / 6)
        for top, height, line_y in banks:
            wire(row, [(1374.42, line_y), (1431.21, line_y)])
            box(row, 1431.21, top, 125.28, height, "bram")

    dots(g, 1492.7, 168.5)


def completion(g):
    queue(g, 119.97, 361.91, 93.54, 25.15)

    wire(g, [(213.5, 374.7), (256.8, 374.7)])
    box(g, 256.94, 347.76, 153.67, 53.43, "fsm", 9)

    for y, h in [(423.20, 31.43), (468.78, 50.29)]:
        box(g, 91.57, y, 172.05, h, "state", h / 6)

    wire(g, [(333.4, 412.5), (333.4, 401.4)])
    wire(g, [(333.4, 412.5), (176.6, 412.5), (176.6, 423.3)])
    box(g, 295.36, 432.63, 268.93, 70.72, "fsm", 12)

    wire(g, [(279.8, 479.7), (279.8, 467.4), (295.5, 467.4)])
    wire(g, [(279.8, 479.7), (279.8, 492.8), (263.6, 492.8)])
    queue(g, 591.01, 456.20, 95.21, 23.57)

    wire(g, [(591, 467.4), (564.3, 467.4)])


def interconnects(g):
    wire(g, [(20.5, 164.6), (96.5, 164.6)], color="input", weight=4.8, head=15)

    wire(
        g,
        [
            (402.08, 113.6),
            (402.08, 289.11),
            (931.5, 289.1),
            (931.5, 123),
            (1008.5, 123),
        ],
    )
    wire(
        g, [(865.3, 256.8), (865.3, 335.2), (89.4, 335.2), (89.4, 374.7), (120, 374.7)]
    )
    wire(g, [(410.5, 373.6), (941.88, 373.57), (941.88, 223.61), (1013.04, 223.61)])
    wire(g, [(1494.6, 261.3), (1494.6, 467.5), (686.7, 467.5)])
    wire(
        g,
        [(431.4, 504.4), (431.4, 522.5), (984, 522.5)],
        color="output",
        weight=4.8,
        head=15.3,
    )

    for y, c in [(356.41, "input"), (394.13, "output")]:
        wire(g, [(1375.7, y), (1216.5, y)], color=c, weight=4.8, head=15.3)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    defs = node(root, "defs")
    for name, dx, dy, blur, opacity in [
        ("shadow", 5.5, 0, 2.6, 0.42),
        ("text-shadow", 0.9, 1.2, 0.95, 0.65),
    ]:
        f = node(
            defs,
            "filter",
            id=name,
            color_interpolation_filters="sRGB",
            x="-25%",
            y="-40%",
            width="155%",
            height="190%",
        )
        node(f, "feDropShadow", dx=dx, dy=dy, stdDeviation=blur, flood_opacity=opacity)
    node(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for name, contents in [
        ("preprocessor", preprocessor),
        ("data-manager", memory),
        ("completion-manager", completion),
    ]:
        g = group(root, name)
        x, y, bw, bh = LAYOUT["panels"][name]
        frame = node(
            g,
            "g",
            transform=f"translate({x} {y}) scale(1.031 .97)",
            filter="url(#shadow)",
        )
        panel = box(
            frame, 0, 0, bw / 1.031, bh / 0.97, "panel", stroke_dasharray="3.645 3.645"
        )
        panel.set("stroke-width", "3.645")

        contents(g)
        draw_labels(g, name)
    signals = group(root, "interconnects")
    interconnects(signals)
    draw_labels(signals, "interconnects")
    # Indent structural groups only. Inline spans share a text baseline.
    ET.indent(root, space="  ")
    for text_line in root.iter("text"):
        text_line.text = None
        for span in text_line:
            span.tail = None
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
