"""Generate the three-panel L²C² decoding illustration. All units are image pixels."""

from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "inactive": "#f2f2f2",
    "rank0": "#31859b",
    "rank1": "#3ec8d2",
    "rank2": "#d2e6f1",
    "band0": "#4a94a7",
    "band1": "#b7dde8",
    "band2": "#e9f4f8",
    "key0": "#dcedf3",
    "key1": "#9cd2e0",
    "key2": "#d7e9f3",
    "attn": "#92cddc",
    "decode": "#d8d8d8",
    "prob": "#ffecb3",
    "selected": "#ea7717",
    "hot": "#c00000",
    "balanced": "#2ba415",
    "muted": "#a5a5a5",
    "note": "#7f7f7f",
    "decode_band": "#458fa2",
}
FONTS = {"sans": "Liberation Sans", "inter": "Inter", "dejavu": "DejaVu Sans", "lato": "Lato"}
LAYOUT = {
    "canvas": (1037, 426),
    "sequence": (88.4, 57.5, 202.2, 201),
    "head_tail_x": [369.36, 404.25, 439.35, 474.69, 509.56, 544.61, 581.04],
    "interleaved_x": [647.01, 681.94, 716.94, 752.38, 787.11, 822.27, 858.7],
    "rows_y": [54.38, 90.8, 125.75, 160.78, 195.89, 230.8, 265.88],
}
ASSIGNMENTS = {
    "head-tail": ([0, 1, 2, 2, 1, 0], [list(range(i + 1)) for i in range(6)]),
    "interleaved": ([0, 1, 2, 0, 1, 2], [[0], [0, 1], [0, 1, 2], [0, 1, 3], [0, 2, 4], [0, 3, 5]]),
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(p, name):
    return node(p, "g", id=name)


def rect(p, x, y, w, h, fill, **kw):
    return node(p, "rect", x=x, y=y, width=w, height=h, fill=PALETTE.get(fill, fill), **kw)


def path(p, d, color="ink", width=2, fill="none", **kw):
    return node(
        p,
        "path",
        d=d,
        stroke=PALETTE.get(color, color),
        stroke_width=width,
        fill=PALETTE.get(fill, fill),
        **kw,
    )


def line(p, x, y, X, Y, color="ink", width=2, **kw):
    return path(p, f"M{x},{y} L{X},{Y}", color, width, **kw)


@dataclass(frozen=True)
class Label:
    text: str
    x: float
    baseline: float
    size: float
    width_scale: float = 1
    tracking: float = 0
    font: str = "sans"
    bold: bool = False
    color: str = "ink"
    outline: float = 0


# Each block is a set of editable baselines. Tracking and aspect ratio retain
# the tightly spaced typography of the printed figure with available fonts.
TEXT = {
    "sequence-axis": [
        Label("(a)", 34.44, 43.66, 31.093, 0.9665, bold=True),
        Label("KV", 165.19, 40.9, 27.774, 0.9694, tracking=-0.744, bold=True, outline=0.089),
        Label("seq-len order", 138.8, 54.39, 19.882, 0.9378, tracking=-0.398),
        Label("0", 87.64, 55.75, 15.041, 0.7567, font="dejavu", bold=True, outline=0.12),
        Label("L", 283.69, 56.75, 16.938, 0.891, bold=True, outline=0.095),
        Label("0", 78.06, 68.63, 15.355, 0.7811, font="dejavu", bold=True),
        Label("L", 77.05, 251.54, 16.91, 0.9355, bold=True, outline=0.041),
    ],
    "query-axis": [
        Label("Query", 236.25, 60.19, 23.796, 0.9911, tracking=0.476, font="lato", bold=True, outline=0.107),
        Label("seq-len order", 217.23, 81.59, 19.195, 0.9765, tracking=-0.384, outline=0.083),
    ],
    "sequence-notes": [
        Label("vert.", 117.79, 191.81, 19.144, 1.0079, tracking=-0.766, outline=0.153),
        Label("line", 120.84, 211.15, 18.83, 1.0337, tracking=-0.714, outline=0.175),
        Label("diag.", 188.98, 124.03, 18.577, 0.9977, tracking=-0.743, font="inter"),
        Label("slash", 188.38, 143.82, 19.185, 0.966, tracking=-0.384, outline=0.083),
        Label("new", 33.12, 270.08, 19.269, 0.9732, tracking=-0.385, outline=0.133),
        Label("decode", 20.25, 286.05, 19.273, 0.9829, tracking=-0.385, outline=0.108),
    ],
    "hot-cache": [
        Label(
            "hot KV caches are",
            94.33,
            315.0,
            23.505,
            0.9734,
            tracking=-0.47,
            bold=True,
            color="hot",
            outline=0.071,
        ),
        Label("in the same rank !", 96.52, 333.78, 23.375, 1.0202, tracking=-0.935, bold=True, color="hot"),
    ],
    "sequence-legend": [
        Label("Rank 0", 48.75, 359.74, 19.948, 0.949, tracking=-0.399, bold=True),
        Label("Rank 1", 157.05, 359.77, 19.862, 0.9604, tracking=-0.397, bold=True),
        Label("Rank 2", 253.18, 359.78, 20.106, 0.9467, tracking=-0.402, bold=True),
        Label("Area with high", 56.22, 385.59, 19.228, 1.0243, tracking=-0.769, bold=True, outline=0.132),
        Label("attn. prob.", 75.02, 401.68, 19.768, 0.9475, tracking=-0.395, bold=True, outline=-0.003),
        Label("selected", 237.25, 385.47, 19.131, 1.0278, tracking=-0.765, bold=True, outline=0.021),
        Label("attn.", 254.68, 401.24, 19.561, 1.0166, tracking=-0.782, bold=True),
    ],
    "head-tail": [
        Label("(b)", 319.97, 43.47, 30.763, 1.0111, tracking=-0.615, bold=True),
        Label("KV", 361.51, 49.13, 23.158, 0.9578, tracking=-0.09, font="lato", bold=True, outline=0.185),
        Label("1", 392.88, 48.56, 17.476, 1.0455, font="inter", outline=0.098),
        Label("2", 417.4, 47.34, 19.601, 1.0298, outline=0.226),
        Label("3", 454.16, 47.1, 18.335, 0.9558, font="inter", outline=0.235),
        Label("4", 490.1, 46.98, 17.312, 0.9966, font="dejavu", outline=0.258),
        Label("5", 523.35, 47.09, 18.5, 0.9426, font="inter", outline=0.281),
        Label("6", 558.47, 47.12, 18.46, 0.989, font="inter", outline=0.083),
        Label("head-tail", 466.11, 81.51, 27.762, 0.9706, tracking=-0.555, bold=True),
        Label("Q", 583.49, 68.92, 23.911, 1.0375, font="inter", bold=True),
        Label("1", 585.91, 87.5, 17.722, 1.1672, font="inter", color="rank0", outline=0.269),
        Label("2", 585.98, 114.33, 19.732, 1.0392, color="rank1", outline=0.278),
        Label("3", 586.15, 149.01, 18.753, 0.9467, font="inter", color="rank2", outline=1.008),
        Label("4", 585.26, 183.72, 18.699, 1.0377, font="dejavu", color="rank2", outline=0.957),
        Label("5", 586.33, 218.38, 19.083, 0.9466, font="inter", color="rank1", outline=0.198),
        Label("6", 585.51, 253.15, 18.891, 1.0157, font="inter", color="rank0", outline=0.236),
    ],
    "interleaved": [
        Label("(c)", 594.39, 43.15, 30.999, 0.9339, tracking=0.62, bold=True),
        Label("KV", 636.59, 49.3, 22.983, 0.9609, tracking=0.179, font="lato", bold=True, outline=0.397),
        Label("1", 668.25, 47.89, 17.252, 1.0455, font="inter"),
        Label("2", 693.43, 47.92, 19.106, 1.124, font="lato"),
        Label("3", 729.46, 47.93, 18.304, 0.9592, font="inter", outline=0.12),
        Label("4", 762.37, 48.18, 17.985, 0.9574, font="dejavu", outline=0.245),
        Label("5", 798.82, 48.63, 18.88, 0.9703, font="inter", outline=0.106),
        Label("6", 831.56, 48.56, 18.476, 1.034, font="inter", outline=0.068),
        Label("interleaved", 715.84, 81.97, 27.724, 0.97, tracking=-0.554, bold=True, outline=0.067),
        Label("Q", 859.86, 68.87, 23.721, 1.0724, font="inter", bold=True),
        Label("1", 862.83, 87.77, 17.763, 1.1806, font="inter", color="rank0", outline=0.119),
        Label("2", 863.12, 114.3, 19.67, 1.0475, color="rank1", outline=0.205),
        Label("3", 863.18, 148.83, 18.327, 0.98, font="inter", color="rank2", outline=0.249),
        Label("4", 863.32, 183.59, 18.869, 0.9185, font="dejavu", color="rank0", outline=0.329),
        Label("5", 863.42, 218.41, 19.125, 0.9433, font="inter", color="rank1", outline=0.153),
        Label("6", 862.7, 253.11, 18.882, 1.0011, font="inter", color="rank2", outline=0.106),
    ],
    "row-callouts": [
        Label(
            "Trivial for",
            910.49,
            92.56,
            23.323,
            0.9952,
            tracking=-1.399,
            bold=True,
            color="note",
            outline=0.086,
        ),
        Label(
            "long context",
            894.11,
            112.32,
            23.052,
            1.0059,
            tracking=-1.383,
            bold=True,
            color="note",
            outline=0.026,
        ),
        Label("Same", 918.67, 186.42, 24.022, 0.9901, tracking=-1.441, bold=True, color="hot"),
        Label("comp.", 915.68, 209.74, 22.858, 1.0423, tracking=-1.371, bold=True, color="hot"),
        Label("load !", 919.63, 233.54, 23.17, 0.9799, tracking=-0.927, font="inter", bold=True, color="hot"),
    ],
    "matrix-legend": [
        Label("Rank 0", 397.11, 293.18, 19.705, 0.9592, tracking=-0.394, bold=True, outline=0.158),
        Label("Rank 1", 498.34, 292.77, 19.048, 1.0073, tracking=-0.381, font="inter", bold=True),
        Label("Rank 2", 599.1, 292.91, 19.897, 0.9577, tracking=-0.398, bold=True),
        Label("attn", 727.35, 294.24, 22.626, 1.003, tracking=-0.905, font="inter", bold=True),
        Label("no attn", 801.49, 294.24, 23.229, 1.03, tracking=-0.929, bold=True),
    ],
    "workload": [
        Label(
            "Full At.", 340.42, 358.97, 23.313, 1.1207, tracking=-0.933, font="lato", bold=True, color="muted"
        ),
        Label("SpAt.", 348.2, 389.41, 24.161, 0.9869, tracking=-1.45, bold=True),
        Label("comp", 434.79, 337.4, 22.903, 1.045, tracking=-1.374, bold=True),
        Label("mem-acc", 513.6, 337.47, 23.169, 1.0228, tracking=-0.463, bold=True),
        Label("comp", 707.76, 337.88, 22.903, 1.0394, tracking=-1.374, bold=True),
        Label("mem-acc", 790.66, 337.92, 23.03, 1.0289, tracking=-0.461, bold=True),
        Label("balance", 430.22, 360.19, 22.93, 1.05, tracking=-1.376, color="muted"),
        Label("balance", 515.04, 360.16, 22.942, 1.0485, tracking=-1.377, color="muted"),
        Label("imbalance", 685.32, 360.68, 23.127, 1.0374, tracking=-1.388, color="muted"),
        Label("imbalance", 793.45, 360.66, 23.083, 1.0445, tracking=-1.385, color="muted"),
        Label("balance", 430.16, 390.2, 22.647, 1.0643, tracking=-1.359, color="balanced"),
        Label("imbalance", 541.35, 390.22, 22.25, 1.0135, tracking=-1.335, font="inter", color="hot"),
        Label("balance", 698.41, 390.71, 22.677, 1.0619, tracking=-1.361, color="balanced"),
        Label("balance", 817.1, 391.19, 22.735, 1.0613, tracking=-1.364, color="balanced", outline=0.127),
    ],
}


def labels(parent, block):
    for item in TEXT[block]:
        paint = PALETTE[item.color]
        text = node(
            parent,
            "text",
            transform=f"translate({item.x} {item.baseline}) scale({item.width_scale} 1)",
            font_family=FONTS[item.font],
            font_size=item.size,
            font_weight="bold" if item.bold else "normal",
            letter_spacing=item.tracking,
            fill=paint,
        )
        if item.outline:
            text.set("stroke", paint)
            text.set("stroke-width", str(item.outline))
        text.text = item.text


def brace(p, x, y1, y2, color):
    mid = (y1 + y2) / 2
    path(
        p,
        f"M{x},{y1} Q{x + 10},{y1 + 3} {x + 11},{y1 + 9} V{y2 - 10} Q{x + 11},{y2 - 4} {x},{y2}",
        color,
        4,
        stroke_linecap="round",
    )
    line(p, x + 11, mid, x + 21, mid, color, 4, stroke_linecap="round")


def arrow(p, start, end, triangle, color):
    line(p, *start, *end, color, 1.4)
    path(p, "M" + " L".join(f"{x},{y}" for x, y in triangle) + " Z", "none", 0, color)


def sequence_panel(svg):
    p = group(svg, "sequence-attention")
    x, y, w, h = LAYOUT["sequence"]
    arrow(p, (94, 52), (269, 52), [(267, 45.5), (280.5, 52), (267, 58.5)], "muted")
    arrow(p, (81.5, 70), (81.5, 228), [(74.5, 226), (88.5, 226), (81.5, 239)], "muted")
    vert = node(p, "g", transform="translate(0 426) rotate(-90)")
    labels(p, "sequence-axis")
    labels(vert, "query-axis")
    rect(p, 20.3, 259.4, 301, 31.3, "decode")
    bands = group(p, "kv-rank-bands")
    edges = [x, 120.8, 155, 189.7, 224.2, 258.5, x + w]
    for l, r, rank in zip(edges, edges[1:], [0, 1, 2, 2, 1, 0]):
        rect(bands, l, y, r - l, h, "band" + str(rank))
    for l, r in [(x, 120.8), (258, 291)]:
        rect(bands, l, y + h, r - l, 23, "decode_band")
    path(p, f"M{x},{y + 1} V{y} H{x + w - 0.6} V{y + h} H{x}", width=2)
    line(p, 285, 55.6, 292.3, 55.6, width=1.9)
    marks = group(p, "selected-attention")
    for sx, sy, ex, ey in [
        (89.3, 61, 89.3, 281),
        (93.3, 68.7, 93.3, 281),
        (100.2, 71.8, 100.2, 281),
        (154.5, 123, 154.5, 258),
        (89, 61.6, 315.5, 281.6),
        (89, 64.8, 307.2, 281.6),
        (89, 77.5, 298.2, 281.6),
        (89, 90.7, 284.6, 281.6),
        (89, 117.4, 230.9, 258),
        (89, 212.2, 134.3, 258),
    ]:
        line(marks, sx, sy, ex, ey, "selected", 1.8, stroke_dasharray="15.3 8.2")
    path(p, "M88.5,60 L317.5,282 H272 L104.6,115.5 V282 H87.6 Z", "none", 0, "#fff2cc", opacity=0.50)
    arrow(p, (121, 196), (107, 196), [(111, 189), (97, 196), (111, 203)], "ink")
    arrow(p, (208, 145), (201, 157), [(196.8, 149.5), (209, 156.9), (195, 166)], "ink")
    labels(p, "sequence-notes")
    hot = group(p, "hot-kv-cache")
    for d in ["M84,257 H106 V281 H84 Z", "M247,257 H292 L317,282 H274 Z"]:
        path(hot, d, "hot", 3, stroke_dasharray="3 6", stroke_linecap="round", stroke_linejoin="round")
    path(
        hot,
        "M96,283 Q104,290 110,290.5 H274 Q283,289 289,283 M192.5,290.5 v9",
        "hot",
        4,
        stroke_linecap="round",
    )

    labels(hot, "hot-cache")
    g = group(p, "sequence-legend")
    for xx, swatch in [(20.8, "key0"), (128.8, "key1"), (225.3, "band0")]:
        rect(g, xx, 342.2, 24, 24, swatch)
    rect(g, 21.1, 372.4, 30.3, 24, "prob")
    line(g, 51.4, 372.4, 51.4, 396.4, "muted", 1)
    for yy in [383.2, 387.6]:
        line(g, 212, yy, 234, yy, "selected", 3.2, stroke_dasharray="3 5.5", stroke_linecap="round")

    labels(g, "sequence-legend")


def matrix(svg, name, xs):
    p = group(svg, name + "-assignment")
    ys = LAYOUT["rows_y"]
    ranks, mask = ASSIGNMENTS[name]
    inter = name == "interleaved"
    x = xs[0]
    rect(p, x, ys[0], xs[-1] - x, ys[-1] - ys[0], "inactive")
    for i, active in enumerate(mask):
        for j in active:
            rect(p, xs[j], ys[i], xs[j + 1] - xs[j], ys[i + 1] - ys[i], f"rank{ranks[i]}")
    for xx, thickness in zip(xs[1:-1], [1.95, 2.1, 2.42, 2.05, 2.1]):
        line(p, xx, ys[0], xx, ys[-1], width=thickness)
    for yy, thickness in zip(ys[1:-1], [1.85, 2.09, 2.12, 2.07, 2]):
        line(p, x, yy, xs[-1], yy, width=thickness)
    rect(
        p,
        x,
        ys[0],
        xs[-1] - x,
        ys[-1] - ys[0],
        "none",
        stroke="#000000",
        stroke_width=4.8,
        stroke_linejoin="round",
    )
    tx = 716.5 if inter else 467
    rect(p, tx - 3, 58, 137 if inter else 111, 28, "paper", opacity=0.8)
    for a, b, dx, rank in (
        [(73, 183, 39, 0), (106, 216, 39, 1), (141, 251, 39, 2)]
        if inter
        else [(73, 251, 45, 0), (108, 218, 30, 1), (143, 183, 15, 2)]
    ):
        path(p, f"M{x},{a} A{dx * 0.75},{(b - a) / 2} 0 0 0 {x},{b}", f"rank{rank}", 2.9)
    labels(p, name)
    if inter:
        labels(p, "row-callouts")
        brace(p, 880, 54.5, 123.5, "note")
        brace(p, 880, 131.5, 265.8, "hot")


def face(p, x, y, happy):
    color = "balanced" if happy else "hot"
    node(p, "circle", cx=x, cy=y, r=11.9, fill="none", stroke=PALETTE[color], stroke_width=1.8)
    for xx in [-4.1, 4.1]:
        node(p, "circle", cx=x + xx, cy=y - 2.1, r=1.45, fill=PALETTE[color])
    yy = y + (2 if happy else 7)
    path(p, f"M{x - 6.1},{yy} Q{x},{yy + (10 if happy else -7.5)} {x + 6.1},{yy}", color, 1.7)


def workload(svg):
    p = group(svg, "matrix-legend")
    for x, color in [(369.5, "rank0"), (471.2, "rank1"), (571, "key2")]:
        rect(p, x, 275.3, 24, 24, color)
    for x, color in [(699.2, "attn"), (775, "inactive")]:
        rect(p, x, 275.3, 24, 24, color, stroke="#000000", stroke_width=1.9)
    labels(p, "matrix-legend")
    p = group(svg, "workload-summary")
    for x, y, X, Y, phase in [
        (339, 367.9, 898.3, 367.9, -0.6),
        (339, 398.8, 898.3, 398.8, 1.3),
        (339, 367.9, 339, 398.8, 0),
        (898.3, 367.9, 898.3, 398.8, 0),
    ]:
        line(
            p,
            x,
            y,
            X,
            Y,
            "rank0",
            2.8,
            stroke_dasharray="3 5.822",
            stroke_dashoffset=phase,
            stroke_linecap="round",
        )
    labels(p, "workload")
    face(p, 528.5, 383.3, False)
    face(p, 805.3, 383.3, True)


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}"
    )
    defs = node(svg, "defs")
    soft = node(defs, "filter", id="print-edge", color_interpolation_filters="sRGB")
    node(soft, "feGaussianBlur", stdDeviation=0.46)
    drawing = node(svg, "g", id="figure", filter="url(#print-edge)")
    rect(drawing, 0, 0, w, h, "paper")
    sequence_panel(drawing)
    for name, xs in [("head-tail", "head_tail_x"), ("interleaved", "interleaved_x")]:
        matrix(drawing, name, LAYOUT[xs])
    workload(drawing)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="UTF-8", xml_declaration=True)


if __name__ == "__main__":
    main()
