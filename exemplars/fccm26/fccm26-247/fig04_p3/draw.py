"""Generate the editable eight-bit TransDot barrel-shifter schematic."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(
    paper="#ffffff",
    panel="#f3f3f3",
    ink="#000000",
    mux="#d9d9d9",
    half="#4a86e8",
    quarter="#ff0000",
    quarter_mux="#f4cccc",
)
FONTS = {"signal": "Liberation Sans", "size": 23.5}
LAYOUT = {
    "canvas": (769, 432),
    "panel": (22.06, 101.28, 599.44, 270.78),
    "stroke": 2.50,
    "junction_radius": 4.95,
    "inputs": (95.76, 163.32, 230.66, 298.21, 365.62, 433.10, 500.55, 568.04),
    "stages": (
        (182.60, (85.24, 152.59, 220.10, 287.55, 355.04, 422.48, 489.93, 557.43)),
        (259.80, (74.68, 142.38, 209.45, 277.21, 344.90, 412.59, 480.55, 548.10)),
        (334.70, (63.76, 130.86, 198.34, 267.10, 334.83, 401.86, 469.90, 537.96)),
    ),
    "mux_width": 46.8,
    "mux_base": 32.75,
    "mux_height": 16.7,
}


def element(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def group(parent, name):
    return element(parent, "g", id=name)


def wire(parent, *points, color="ink", width=None):
    element(
        parent,
        "polyline",
        points=" ".join(f"{x},{y}" for x, y in points),
        fill="none",
        stroke=PALETTE[color],
        stroke_width=width or LAYOUT["stroke"],
    )


def junction(parent, x, y, color="ink"):
    element(
        parent, "circle", cx=x, cy=y, r=LAYOUT["junction_radius"], fill=PALETTE[color]
    )


def polygon(parent, points, color):
    element(
        parent,
        "polygon",
        points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points),
        fill=PALETTE[color],
        stroke=PALETTE["ink"],
        stroke_width=LAYOUT["stroke"],
    )


def mux_bank(parent, index, y, centers):
    bank = group(parent, f"shift-stage-{index}")
    wire(bank, (centers[0], y + 8.4), (654.7, y + 8.4), width=5.0)
    a, b = LAYOUT["mux_width"] / 2, LAYOUT["mux_base"] / 2
    for x in centers:
        h = LAYOUT["mux_height"]
        polygon(bank, [(x - a, y), (x + a, y), (x + b, y + h), (x - b, y + h)], "mux")


def side_mux(parent, x, top, facing, color):
    """Boundary selector with its wide edge opposite the narrow output edge."""
    dx = 14 * facing
    polygon(
        parent, [(x, top), (x + dx, top + 6), (x + dx, top + 33), (x, top + 39)], color
    )


def datapath(parent):
    g = group(parent, "data-and-zero-fill")
    inputs = LAYOUT["inputs"]
    (ya, a), (yb, b), (yc, c) = LAYOUT["stages"]
    for x, start in zip(inputs, [91, 91, 91, 91, 91, 90, 89, 90]):
        wire(g, (x, start), (x, ya))
    for i in range(len(a)):
        wire(g, (a[i], ya + 16), (a[i], yb))
        wire(g, (b[i], yb + 16), (b[i], yc))
        wire(
            g,
            (c[i], yc + 16),
            (c[i], [381.2, 381, 380.8, 381.2, 380.8, 380, 381, 381.8][i]),
        )
    # Each following bank can take a lane displaced by one, two, or four bits.
    for x, y, dx, dy in [
        (95.8, 144.4, 145.35, 151.5),
        (185.5, 137.8, 212.7, 148.4),
        (230.7, 141.45, 280.2, 149.3),
        (319.7, 136.6, 347.7, 148.3),
        (365.7, 139, 415.17, 146.8),
        (453.6, 135.5, 482.59, 146.9),
        (500.6, 137.2, 550.1, 144.8),
    ]:
        wire(g, (x, y), (dx, dy), (dx, ya))
    for x, y, dx, dy in [
        (a[0], 212.6, 202.14, 222.7),
        (a[1], 212.35, 269.83, 222.55),
        (a[2], 211.9, 303.6, 220.6),
        (a[3], 211.7, 370.5, 225.1),
        (318, 228.6, 337.7, 240),
        (384.5, 233, 405.2, 245.7),
        (a[4], 212.2, 473.04, 222.4),
        (a[5], 211.35, 540.72, 221.5),
    ]:
        # Two wires terminate at the side selectors instead of the next bank.
        points = [(x, y), (dx, dy)]
        if dx not in (303.6, 370.5):
            points.append((dx, yb))
        wire(g, *points)
    for i, (y, dx, dy) in enumerate(
        [
            (306.2, 326.5, 322.9),
            (299.45, 394.55, 316.55),
            (295.0, 462.59, 312.4),
            (289.8, 530.6, 307.1),
        ]
    ):
        wire(g, (b[i], y), (dx, dy), (dx, yc))
        junction(g, b[i], y)
    z = 35.17
    wire(g, (z, 83.7), (z, 327.39), (260, 327.39), (260, yc))
    for y, x, end in [(175.61, 77.83, ya), (251.1, 134.95, yb)]:
        wire(g, (z, y), (x, y), (x, end))
        junction(g, z, y)
    wire(g, (61.5, 251.1), (61.5, yb))
    for x in [56.1, 123.6, 191]:
        wire(g, (x, 327.39), (x, yc))
        junction(g, x, 327.39)


def controls(parent):
    g = group(parent, "quarter-width-controls")

    def red(*p):
        wire(g, *p, color="quarter")

    red((35.17, 127.65), (440, 127.65))
    junction(g, 35.17, 127.65)
    red((178.8, 122), (178.8, 113.25), (658.3, 113.25))
    for x, top, mid, input_x, tap_y, shift_x, shift_y, lower_x, lower_top, dot_y in [
        (171.6, 118.6, 189.6, 163.3, 146.5, 200, 47.6, 192.6, 164.5, 115.1),
        (439.6, 116.4, 456.8, 432.2, 142.8, 472.2, 54.9, 463.3, 163.9, 113.25),
    ]:
        red((input_x, tap_y), (x, tap_y))
        red((mid, 113.25), (mid, lower_top + 4))
        red((x + 7, 113.25), (x + 7, top + 4))
        red((shift_x, shift_y), (shift_x, 174.3), (lower_x, 174.3))
        junction(g, input_x, tap_y, "quarter")
        junction(g, mid, dot_y, "quarter")
        side_mux(g, x, top, 1, "quarter_mux")
        side_mux(g, lower_x, lower_top, -1, "quarter_mux")
    junction(g, 446.6, 113.25, "quarter")
    g = group(parent, "half-width-controls")

    def blue(*p):
        wire(g, *p, color="half")

    blue((326.36, 47.3), (326.36, 127.7), (319.7, 127.7))
    blue((350.50, 44.6), (350.50, 175.6), (327.9, 175.6))
    blue((298.9, 141.7), (307, 141.7))
    junction(g, 298.9, 141.7, "half")
    blue((313, 151), (313, 161.65), (377.55, 161.65), (377.55, 215))
    blue((310.6, 217), (310.6, 207.26), (654.7, 207.26))
    blue((326.2, 199.8), (326.2, 253.2), (317.7, 253.2))
    blue((35.17, 240.15), (372.4, 240.15))
    junction(g, 377.55, 207.9, "half")
    junction(g, 35.17, 240.15, "half")
    for x, y, facing in [
        (306, 117.4, 1),
        (328.15, 166, -1),
        (317.6, 242, -1),
        (303.6, 209.55, 1),
        (370.5, 212.4, 1),
    ]:
        side_mux(g, x, y, facing, "half")


def labels(parent):
    g = group(parent, "signal-labels")

    def label(x, y, s, color="ink", size=None):
        element(
            g,
            "text",
            x=x,
            y=y,
            font_family=FONTS["signal"],
            font_size=size or FONTS["size"],
            fill=PALETTE[color],
        ).text = s

    label(27.41, 78.95, "0", size=26.96)
    for i, x in enumerate(
        [72.82, 139.67, 206.7, 273.47, 343.15, 407.65, 476.15, 544.67]
    ):
        label(x, 76.22 if i == 6 else 75.96, f"in[{7 - i}]")
    for i, x in enumerate([30.93, 99.3, 167.9, 236.26, 304.83, 373.4, 445.22, 513.55]):
        label(x, 407.22 if i == 6 else 406.93, f"out[{7 - i}]")
    for x, y, s, col in [
        (164.82, 39.93, "sh3[0]", "quarter"),
        (267.02, 38.2, "sh1[1]", "half"),
        (339.33, 37.97, "sh1[0]", "half"),
        (440.12, 36.98, "sh2[0]", "quarter"),
    ]:
        label(x, y, s, col)
    for x, y, s in [
        (665.78, 120.2, "mode[0]"),
        (660.3, 190.97, "sh0[0]"),
        (660.35, 220.22, "mode[1]"),
        (657.85, 274.95, "sh0[1]"),
        (656.88, 350.97, "sh0[2]"),
    ]:
        label(x, y, s)


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
        attrib={"stroke-linejoin": "round"},
    )
    element(svg, "title").text = "Reconfigurable barrel shifter architecture"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    x, y, pw, ph = LAYOUT["panel"]
    element(
        svg,
        "rect",
        x=x,
        y=y,
        width=pw,
        height=ph,
        fill=PALETTE["panel"],
        stroke=PALETTE["ink"],
        stroke_width=LAYOUT["stroke"],
    )
    datapath(svg)
    for i, (y, centers) in enumerate(LAYOUT["stages"]):
        mux_bank(svg, i, y, centers)
    controls(svg)
    labels(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
