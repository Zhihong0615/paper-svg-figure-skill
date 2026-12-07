"""Generate the two editable schedules in L²C² Figure 10. Python 3, stdlib only."""

from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "read": "#93B1BC",
    "ffn": "#D8D8D8",
    "write": "#C0B7D0",
    "agile_write": "#B8ADC9",
    "comm": "#DEE7C9",
    "key_read": "#BACFD6",
    "key_write": "#C1BCDD",
    "key_comm": "#DFE8CB",
    "hot": "#AA2811",
    "cold": "#355867",
    "transfer": "#D5782A",
    "benefit": "#7D934A",
    "brace": "#A5A5A5",
    "hatch": "#8A8A8A",
}
FONTS = {"sans": "Liberation Sans"}
LAYOUT = {
    "canvas": (1036, 289),
    "stroke": 2.6,
    "upper": (106.9, 150.8),
    "lower": (178.6, 222.50),
    "iterations": [(82.16, 154.52, 177.73, 128.6), (192.94, 265.34, 288.64, 239.42)],
    "migration": (288.64, 391.23, 427.19, 529.92),
    "agile_i": (618.44, 673.81, 683.65, 743.52, 769.49),
    "agile_j": (836.52, 891.93, 900.85, 961.20, 990.30),
}
# Type settings: text, baseline x/y, size, horizontal scale, color, tracking, outline.
LABELS = {
    "basic-balancing": [
        ("(a)", 25.6, 48.3, 33.29, 0.9702, "ink", 0.9, 0.0),
        ("Basic balancing:", 77.75, 51.49, 32.89, 0.974, "ink", -0.5, 0.44),
        ("migration overhead!", 281.05, 82.1, 28.13, 0.9878, "hot", -0.5, 0.33),
        ("decode1", 68.04, 103.59, 26.37, 1.0026, "ink", 0.0, 0.1),
        ("decode n", 179.86, 102.66, 26.2, 1.0049, "ink", 0.0, 0.1),
        ("OLC", 18.0, 137.61, 29.14, 0.9288, "ink", -0.4, 0.23),
        ("ULC", 18.71, 206.63, 29.25, 0.9173, "ink", 0.0, 0.28),
        ("NoI", 37.92, 171.7, 24.75, 0.9477, "ink", -1.1, 0.23),
    ],
    "basic-decode-1": [
        ("SpAt", 93.46, 133.96, 18.11, 1.0323, "paper", 0.4, 0.33),
        ("SpAt", 84.15, 205.65, 18.27, 1.0092, "paper", -0.5, 0.44),
        ("FFN", 159.15, 108.33, 18.81, 1.0122, "ink", 0.0, 0.18),
        ("FFN", 159.0, 180.01, 19.03, 1.0026, "ink", 0.0, 0.23),
    ],
    "basic-decode-2": [
        ("SpAt", 203.96, 133.95, 18.11, 1.0338, "paper", 0.4, 0.38),
        ("SpAt", 194.77, 205.83, 18.64, 0.9904, "paper", -0.5, 0.33),
        ("FFN", 270.33, 108.33, 18.12, 1.05, "ink", 0.0, 0.23),
        ("FFN", 270.1, 179.97, 18.36, 1.0383, "ink", 0.0, 0.18),
    ],
    "basic-block-exchange": [
        ("read", 316.79, 125.96, 21.34, 1.0354, "paper", -0.9, 0.15),
        ("write", 455.03, 125.85, 20.8, 0.9661, "paper", -0.2, 0.51),
        ("read", 316.8, 197.7, 21.45, 1.0295, "paper", -0.9, 0),
        ("write", 455.06, 197.64, 21.1, 0.9506, "paper", -0.21, 0.56),
        ("hot", 293.94, 143.05, 21.26, 0.9753, "hot", -0.21, 0.38),
        ("block", 330.64, 142.97, 21.17, 0.9902, "paper", -0.5, 0.28),
        ("cold", 427.95, 142.93, 20.91, 1.0126, "cold", -0.5, 0.44),
        ("block", 474.75, 142.95, 21.08, 0.9987, "paper", -0.5, 0.33),
        ("cold", 288.78, 214.69, 21.07, 1.0051, "cold", -0.5, 0.38),
        ("block", 335.27, 214.7, 21.09, 1.0069, "paper", -0.5, 0.38),
        ("hot", 433.17, 214.77, 21.37, 0.9758, "hot", -0.4, 0.41),
        ("block", 469.59, 214.79, 21.4, 0.9855, "paper", -0.5, 0.33),
    ],
    "basic-time-and-legend": [
        ("Time", 470.8, 254.4, 29.11, 0.9614, "ink", -0.69, 0.0),
        ("read", 59.26, 261.47, 26.7, 0.9852, "ink", 0.0, 0.05),
        ("write", 155.67, 261.4, 26.58, 0.9564, "ink", 0.4, 0.21),
        ("comm", 262.89, 260.54, 26.63, 0.9833, "ink", 0.0, 0.05),
        ("idle", 377.94, 261.38, 26.21, 0.9871, "ink", 0.2, 0.15),
    ],
    "agile-balancing": [
        ("(b)", 558.58, 45.42, 33.47, 1.0048, "ink", 0.2, 0.0),
        ("Agile balancing:", 615.43, 47.19, 33.47, 0.9685, "ink", -0.7, 0.28),
        ("latency-hidden", 811.36, 76.79, 28.06, 0.9991, "benefit", -0.6, 0.41),
        ("decode i", 643.93, 102.63, 26.28, 1.0037, "ink", 0.0, 0.1),
        ("decode j", 868.06, 99.86, 25.81, 1.0215, "ink", 0.0, 0.13),
        ("OLC", 559.75, 137.65, 29.21, 0.9252, "ink", -1.11, 0.36),
        ("NoI", 578.94, 171.73, 24.9, 0.9615, "ink", -1.3, 0.18),
        ("ULC", 560.41, 208.41, 29.15, 0.9093, "ink", -0.5, 0.44),
        ("ULC", 779.33, 136.63, 28.92, 0.9266, "ink", -0.9, 0.41),
        ("OLC", 778.6, 209.36, 29.18, 0.9294, "ink", -1.1, 0.36),
    ],
    "agile-decode-i": [
        ("FFN", 750.72, 110.14, 18.57, 0.9982, "ink", 0.4, 0.18),
        ("FFN", 750.41, 181.71, 18.87, 0.9894, "ink", 0.4, 0.13),
        ("SpAt", 687.29, 134.94, 18.42, 1.0246, "paper", 0.2, 0.33),
        ("SpAt", 625.65, 205.68, 18.33, 1.003, "paper", -0.5, 0.33),
        ("hot", 698.21, 201.44, 21.45, 0.9437, "hot", -0.5, 0.46),
        ("block", 687.83, 218.25, 21.0, 0.973, "paper", -0.7, 0.38),
    ],
    "agile-decode-j": [
        ("FFN", 969.06, 111.0, 18.88, 0.9959, "ink", 0.2, 0.18),
        ("FFN", 969.24, 181.68, 18.55, 1.0048, "ink", 0.4, 0.18),
        ("SpAt", 908.25, 207.64, 18.47, 1.0093, "paper", 0.4, 0.33),
        ("SpAt", 843.58, 134.91, 18.25, 1.0089, "paper", -0.5, 0.28),
        ("hot", 915.86, 125.07, 21.06, 0.966, "hot", -0.5, 0.43),
        ("block", 905.68, 142.12, 21.44, 0.9692, "paper", -0.9, 0.28),
    ],
    "agile-time-and-legend": [
        ("Time", 948.46, 251.81, 29.03, 0.9851, "ink", -0.9, 0.0),
        ("read", 599.36, 259.64, 26.53, 0.9776, "ink", 0.21, 0.18),
        ("write", 696.02, 259.66, 26.58, 0.9702, "ink", 0.2, 0.18),
        ("comm", 796.7, 258.74, 24.88, 0.9784, "ink", -0.4, 0.13),
        ("idle", 902.66, 258.77, 24.68, 0.9643, "ink", 0.0, 0.18),
    ],
}


def node(parent, tag, **attrs):
    return ET.SubElement(
        parent,
        tag,
        {
            k.replace("_", "-"): (f"{v:.6g}" if isinstance(v, float) else str(v))
            for k, v in attrs.items()
        },
    )


def group(parent, name):
    return node(parent, "g", id=name)


def box(parent, x, y, right, bottom, color, outlined=True, **attrs):
    return node(
        parent,
        "rect",
        x=x,
        y=y,
        width=right - x,
        height=bottom - y,
        fill=PALETTE.get(color, color),
        stroke=PALETTE["ink"] if outlined else "none",
        stroke_width=LAYOUT["stroke"],
        stroke_linejoin="round",
        **attrs,
    )


def typeset(parent):
    for word, x, y, size, stretch, color, tracking, outline in LABELS.get(parent.get("id"), []):
        transform = f"translate({x} {y})"
        if word == "FFN":
            transform += " rotate(90)"
        node(
            parent,
            "text",
            transform=f"{transform} scale({stretch} 1)",
            font_family=FONTS["sans"],
            font_size=size,
            font_weight="normal" if word in ("NoI", "FFN") else "bold",
            font_style="italic" if color == "benefit" or word.endswith("!") else "normal",
            letter_spacing=tracking,
            stroke=PALETTE[color],
            stroke_width=outline,
            stroke_linejoin="round",
            fill=PALETTE[color],
        ).text = word


def arrow(parent, start, tip, color, shaft, head_width, head_length):
    x, y = start
    dx, dy = tip[0] - x, tip[1] - y
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length
    bx, by = tip[0] - ux * head_length, tip[1] - uy * head_length
    node(
        parent,
        "line",
        x1=x,
        y1=y,
        x2=bx + ux,
        y2=by + uy,
        stroke=PALETTE[color],
        stroke_width=shaft,
        stroke_linecap="round",
    )
    node(
        parent,
        "polygon",
        points=" ".join(
            f"{u:.2f},{v:.2f}"
            for u, v in [
                tip,
                (bx - uy * head_width / 2, by + ux * head_width / 2),
                (bx + uy * head_width / 2, by - ux * head_width / 2),
            ]
        ),
        fill=PALETTE[color],
    )


def ffn(parent, x, end, top, bottom):
    box(parent, x, top, end, bottom, "ffn")


def idle(parent, x, y, end, bottom, phase):
    """A clipped 45-degree line family with the measured 7.18 px pitch."""
    pitch = 7.18
    clip_id = f"idle-{round(x)}-{round(y)}"
    clip = node(parent, "clipPath", id=clip_id)
    node(clip, "rect", x=x, y=y, width=end - x, height=bottom - y)
    lines = node(
        parent, "g", clip_path=f"url(#{clip_id})", stroke=PALETTE["hatch"], stroke_width=1.35
    )
    for k in range(int((x + y - phase) / pitch), int((end + bottom - phase) / pitch) + 1):
        crossing = phase + pitch * k
        node(lines, "line", x1=crossing - y, y1=y, x2=crossing - bottom, y2=bottom)
    node(
        parent,
        "rect",
        x=x,
        y=y,
        width=end - x,
        height=bottom - y,
        fill="none",
        stroke=PALETTE["hatch"],
        stroke_width=2.4,
        stroke_dasharray="2.3 4.9",
        stroke_linecap="round",
    )


def dots(parent, x, y, spacing, r):
    for i in range(3):
        node(parent, "ellipse", cx=x + i * spacing, cy=y, rx=r, ry=r * 0.83)


def basic(parent):
    g = group(parent, "basic-balancing")
    node(
        g,
        "path",
        d="M299 104 Q301 97 310 95 H520 Q528 98 530 104 M415.5 95 V86.5",
        fill="none",
        stroke=PALETTE["brace"],
        stroke_width=4.4,
        stroke_linecap="round",
    )
    dots(g, 178.6, 162.5, 5.9, 2.7)
    top, mid = LAYOUT["upper"]
    low, end = LAYOUT["lower"]
    for idx, (x, f, right, short) in enumerate(LAYOUT["iterations"]):
        d = group(g, f"basic-decode-{idx + 1}")
        box(d, x, top, f, mid, "read")
        box(d, x, low, short, end, "read")
        for t, b in [(top, mid), (low, end)]:
            ffn(d, f, right, t, b)
        idle(d, short + 3.9, 183 + idx * 0.9, f - 3.4, 218 + idx * 0.8, 1.1 if idx == 0 else 0.60)
    m = group(g, "basic-block-exchange")
    x, r, w, e = LAYOUT["migration"]
    box(m, x - 0.96, mid, w, low, "comm")
    for t, b in [LAYOUT["upper"], LAYOUT["lower"]]:
        box(m, x, t, r, b, "read")
        box(m, w, t, e, b, "write")
        idle(m, r + 4.2, t + 5.4, w - 3.4, t + 39.5, 0.05)
    for start, tip in [((339.3, 150.5), (427.2, 188.7)), ((339.3, 178.6), (427.2, 140.3))]:
        arrow(m, start, tip, "transfer", 5.8, 18, 18)
    axis_and_key(g, False)


def agile(parent):
    g = group(parent, "agile-balancing")
    dots(g, 777.2, 163.4, 9.1, 4.2)
    for idx, (x, s, w, f, e) in enumerate([LAYOUT["agile_i"], LAYOUT["agile_j"]]):
        d = group(g, "agile-decode-" + ("j" if idx else "i"))
        top, mid, low, end = 107.75, 150.8 + idx * 0.89, 178.60 + idx * 0.91, 222.5 + idx * 0.90
        box(d, x, mid, w - (0.89 if idx == 0 else 0), low, "comm")
        full, short = ((low, end), (top, mid)) if idx else ((top, mid), (low, end))
        box(d, x, full[0], f, full[1], "read")
        box(d, x, short[0], s, short[1], "read")
        box(d, w, short[0], f, short[1], "agile_write")
        for t, b in [(top, mid), (low, end)]:
            ffn(d, f, e, t, b)
        hx, hy = (840.8, 184) if idx else (624.6, 112.6)
        node(
            d,
            "rect",
            x=hx,
            y=hy,
            width=39.5,
            height=34.4,
            rx=1.7,
            fill="none",
            stroke=PALETTE["hot"],
            stroke_width=2.6,
            stroke_dasharray="2 5",
            stroke_linecap="round",
        )
        arrow(
            d,
            (859.8, 183.4) if idx else (644.1, 146),
            (915.7, 145.6) if idx else (685.8, 182),
            "transfer",
            5.7,
            17,
            18,
        )
    axis_and_key(g, True)


def axis_and_key(panel, agile_panel):
    key = group(panel, ("agile" if agile_panel else "basic") + "-time-and-legend")
    arrow(
        key,
        (613 if agile_panel else 78.7, 224),
        (1015.7 if agile_panel else 558.3, 224),
        "ink",
        4.9,
        21.7,
        22,
    )
    if agile_panel:
        swatches = [
            (565.1, 232.8, 599.1, 267.2),
            (659.9, 232.8, 694, 267.2),
            (759.8, 242.1, 794.6, 261.6),
        ]
        hatch = (876.7, 237, 900.7, 265.5)
    else:
        swatches = [
            (24.3, 234.7, 58.4, 269),
            (119.1, 234.7, 153.2, 269),
            (224.5, 243.7, 259.3, 263.5),
        ]
        hatch = (352.1, 238.7, 375.9, 266.8)
    for coords, col in zip(swatches, ["key_read", "key_write", "key_comm"]):
        box(key, *coords, col, False)
    idle(key, *hatch, 5.18 if agile_panel else 0.13)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    node(root, "title").text = "Dynamic KV cache balancing methods"
    node(root, "desc").text = (
        "Basic balancing exchanges hot and cold blocks between decoding iterations. "
        "Agile balancing transfers a hot block during sparse attention and writes it "
        "while the receiving chiplet has spare memory bandwidth."
    )
    defs = node(root, "defs")
    box(root, 0, 0, w, h, "paper", False)
    softness = node(
        defs,
        "filter",
        id="print-softness",
        x="-2%",
        y="-5%",
        width="104%",
        height="110%",
        color_interpolation_filters="sRGB",
    )
    node(softness, "feGaussianBlur", stdDeviation="0.46")
    scene = node(root, "g", id="schedules", filter="url(#print-softness)")
    basic(scene)
    agile(scene)
    for component in list(scene.iter("g")):
        typeset(component)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
