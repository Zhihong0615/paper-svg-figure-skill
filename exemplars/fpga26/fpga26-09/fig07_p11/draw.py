"""Rebuild the two-panel eager re-entry experiment using editable SVG primitives."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(
    blue="#1f77b4",
    orange="#ff7f0e",
    green="#2ca02c",
    red="#d62728",
    purple="#9467bd",
    brown="#8c564b",
    pink="#e377c2",
    gray="#7f7f7f",
    olive="#bcbd22",
    cyan="#17becf",
    ink="#000000",
    paper="#ffffff",
    note="#ff0000",
)
FONTS = {"chart": "DejaVu Sans", "note": "DejaVu Sans"}
LAYOUT = dict(
    width=899,
    height=742,
    left=100,
    right=543.5,
    sweep=(29.4, 296.7),
    cost=(392.9, 661.7),
    xmax=20,
    ymax=1.2,
    lut_range=(0.81, 2),
    legend_x=602,
    legend_text=631.2,
    radius=4.35,
)
# Each series specifies its visible polyline knots in (re-entry count, normalized cycles).
# Intermediate collinear samples are omitted.
SERIES = [
    (
        "Single Loop",
        "blue",
        False,
        [(0, 1), (1, 0.50), (2, 0.335), (3, 0.255), (4, 0.209), (19, 0.209)],
    ),
    (
        "Nested Loop",
        "orange",
        True,
        [(0, 1), (1, 0.513), (2, 0.34), (3, 0.269), (4, 0.222), (19, 0.274)],
    ),
    (
        "Fixed Point Dump",
        "green",
        False,
        [(0, 1), (1, 0.51), (2, 0.356), (3, 0.3334), (19, 0.3334)],
    ),
    ("Newton", "red", False, [(0, 1), (1, 0.795), (19, 0.795)]),
    (
        "Subdiagonal",
        "purple",
        False,
        [
            (0, 1),
            (1, 0.51),
            (2, 0.331),
            (3, 0.252),
            (4, 0.207),
            (5, 0.177),
            (6, 0.157),
            (7, 0.139),
            (9, 0.117),
            (11, 0.099),
            (13, 0.0880),
            (19, 0.0880),
        ],
    ),
    (
        "Golden Ratio",
        "brown",
        True,
        [(0, 1), (1, 0.714), (2, 0.714), (2.6, 0.73), (3, 0.75), (8, 1.204)],
    ),
    (
        "Collision",
        "pink",
        False,
        [(0, 1), (1, 0.51), (2, 0.339), (3, 0.255), (4, 0.2066), (19, 0.2066)],
    ),
    ("Bisection", "gray", True, [(0, 1), (1, 0.629), (2, 0.629), (3, 0.635), (12, 1.217)]),
    ("Sparse", "olive", False, [(0, 1.009), (19, 1.009)]),
    (
        "Sparse Transformed",
        "cyan",
        True,
        [
            (0, 1),
            (1, 0.626),
            (2, 0.512),
            (3, 0.465),
            (4, 0.539),
            (8, 0.548),
            (12, 0.57),
            (19, 0.792),
        ],
    ),
]
# Normalized (LUTs, execution cycles) reconstructed from visible marker centers.
MARKS = {
    "blue": [(1.17626, 0.50313), (1.31015, 0.33571), (1.40701, 0.25536), (1.41506, 0.20714)],
    "orange": [(1.34610, 0.51652), (1.51971, 0.26875), (1.65655, 0.22098), (1.66514, 0.34911)],
    "green": [(1.04076, 0.51652), (1.07161, 0.35580), (1.12796, 0.32902)],
    "red": [(0.96724, 0.79152)],
    "purple": [
        (1.03646, 0.50982),
        (1.14862, 0.34196),
        (1.15721, 0.26205),
        (1.22509, 0.21518),
        (1.37052, 0.17455),
        (1.46738, 0.15491),
        (1.47141, 0.14152),
        (1.49958, 0.11473),
        (1.50361, 0.12813),
        (1.60020, 0.10804),
        (1.68070, 0.08795),
        (1.68875, 0.08795),
        (1.69009, 0.10134),
        (1.75341, 0.09464),
    ],
    "brown": [(1.02358, 0.71116)],
    "pink": [(1.21785, 0.50313), (1.37857, 0.33571), (1.43519, 0.25491), (1.49180, 0.20179)],
    "gray": [(1.00426, 0.62455)],
    "olive": [],
    "cyan": [(1.05551, 0.62455), (1.06839, 0.50982), (1.16552, 0.46295)],
}
LEGEND_ROWS = [178, 211, 244, 278.5, 311.5, 344.5, 379, 412, 445.2, 479.7, 513]
LEGEND_BASELINES = [181.7, 216.3, 249.5, 282.6, 317.2, 350.2, 383.2, 417.8, 451, 484.1, 518.6]


CURVE_WIDTH = {"olive": 2.55, "green": 3.35, "purple": 3.5, "red": 3.1, "pink": 3.4}
DASH_PHASE = {"gray": 1.7, "brown": 1.2, "cyan": 0.85}


def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return el(parent, "g", id=name, **attrs)


def line(g, x1, y1, x2, y2, width):
    el(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE["ink"], stroke_width=width)


def label(g, x, y, value, size=20.95, anchor="middle", **attrs):
    el(g, "text", x=x, y=y, text_anchor=anchor, font_size=size, **attrs).text = value


def dot(g, x, y, color):
    el(g, "circle", cx=x, cy=y, r=LAYOUT["radius"], fill=PALETTE[color])


def baseline(g, x, y):
    for s in (-1, 1):
        line(g, x - 6.5, y - s * 6.5, x + 6.5, y + s * 6.5, 2.7)


def axes(g, panel):
    l, r = LAYOUT["left"], LAYOUT["right"]
    t, b = LAYOUT[panel]
    el(
        g,
        "rect",
        x=l,
        y=t,
        width=r - l,
        height=b - t,
        fill="none",
        stroke="black",
        stroke_width=1.65,
    )
    yticks = (
        [296.5, 251.5, 208, 163, 118, 73, 28]
        if panel == "sweep"
        else [661.5, 616.5, 571.5, 526.5, 483, 438, 393]
    )
    for j, y in enumerate(yticks):
        line(g, l - 8, y, l, y, 1.45)
        offsets = (
            [1.2, 1.2, -0.55, -0.55, 1.1, 1.2, 1.2]
            if panel == "sweep"
            else [0, 0, 1.1, 1.1, -0.4, -0.4, -0.4]
        )
        label(
            g,
            69.9 if j < 3 else 68.4,
            y + 7.1 + offsets[j],
            f"{j * 0.2:.1f}",
            20.6,
            letter_spacing="-.65",
        )
    count = panel == "sweep"
    xs = [100, 211.2, 321, 432, 543.5] if count else [170.5, 245.5, 319.5, 394.5, 468.5, 543.5]
    for j, x in enumerate(xs):
        line(g, x, b, x, b + 7.6, 1.45)
        shift = [1.2, 0, -0.45, 0.05, -1.1] if count else [0, -1.1, 0, -1.35, -0.2, -0.9]
        label(
            g,
            x + shift[j],
            b + (30.8 if count else 29.3),
            str(j * 5) if count else f"{1 + j * 0.2:.1f}",
            20.6,
            letter_spacing="-.6",
        )
    label(
        g,
        321.3 if count else 320.2,
        355.8 if count else 720.8,
        "Eager Loop Re-entry Count (n)" if count else "Normalized LUTs",
        20.86,
    )
    label(
        g,
        0,
        0,
        "Normalized Exec. Cycles",
        20.89,
        transform=f"translate(37.4 {(t + b) / 2 + (0.6 if count else -0.2)}) rotate(-90)",
    )


def draw():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    defs = el(root, "defs")
    clip = el(defs, "clipPath", id="sweep-bounds")
    top, bottom = LAYOUT["sweep"]
    left, right = LAYOUT["left"], LAYOUT["right"]
    el(clip, "rect", x=left, y=top + 1, width=right - left, height=bottom - top - 1)
    soft = el(defs, "filter", id="print-softness", x="-5%", y="-5%", width="110%", height="110%")
    el(soft, "feGaussianBlur", stdDeviation=".56")
    detail = el(
        defs,
        "filter",
        id="mark-softness",
        filterUnits="userSpaceOnUse",
        x=0,
        y=0,
        width=w,
        height=h,
    )
    el(detail, "feGaussianBlur", stdDeviation=".47")
    el(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    ink = group(root, "figure", font_family=FONTS["chart"], filter="url(#print-softness)")
    sweep = group(ink, "cycle-sweep")
    axes(group(sweep, "sweep-axes"), "sweep")
    curves = group(sweep, "kernel-curves", clip_path="url(#sweep-bounds)")
    for name, key, dashed, knots in SERIES:
        coords = [
            (
                left + n * (right - left) / LAYOUT["xmax"],
                bottom - v * (bottom - top) / LAYOUT["ymax"],
            )
            for n, v in knots
        ]
        attrs = (
            {"stroke_dasharray": "11.45 5.12", "stroke_dashoffset": DASH_PHASE.get(key, 0)}
            if dashed
            else {}
        )
        el(
            curves,
            "polyline",
            id="curve-" + key,
            points=" ".join(f"{x:.2f},{y:.2f}" for x, y in coords),
            stroke=PALETTE[key],
            fill="none",
            stroke_width=CURVE_WIDTH.get(key, 3.05),
            stroke_linejoin="round",
            **attrs,
        )
    cost = group(ink, "resource-tradeoff")
    axes(group(cost, "cost-axes"), "cost")
    markers = group(cost, "kernel-markers", filter="url(#mark-softness)")
    low, high = LAYOUT["lut_range"]
    cost_top, cost_bottom = LAYOUT["cost"]
    for _, key, _, _ in SERIES:
        series = group(markers, "points-" + key)
        for lut, cycles in MARKS[key]:
            x = left + (lut - low) * (right - left) / (high - low)
            y = cost_bottom - cycles * (cost_bottom - cost_top) / LAYOUT["ymax"]
            dot(series, x, y, key)
    baseline(group(cost, "reference-design"), 170.6, 437.9)
    notes = group(cost, "optimization-directions", fill=PALETTE["note"], font_family=FONTS["note"])
    label(notes, 38, 692.4, "↓ better", 18.8, "start")
    label(notes, 112.5, 719.4, "← better", 18.8, "start")
    legend = group(ink, "legend", filter="url(#mark-softness)")
    for i, (name, key, *_) in enumerate(SERIES + [("Baseline", "baseline")]):
        row = group(legend, "legend-" + key)
        x = LAYOUT["legend_x"]
        if key == "baseline":
            baseline(row, x, LEGEND_ROWS[i])
        else:
            dot(row, x, LEGEND_ROWS[i], key)
        label(
            row,
            LAYOUT["legend_text"],
            LEGEND_BASELINES[i] - 0.4,
            f"{i + 1}. {name}" if key != "baseline" else name,
            20.88,
            anchor="start",
        )
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    draw()
