"""Recreate Oaken Figure 2 with editable SVG shapes and live typography."""

import re
from pathlib import Path
from math import hypot
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "line": "#262626",
    "gray": "#7e7e7e",
    "decoder": "#f2f2f2",
    "weight": "#d8d8d8",
    "ffn": "#a5a5a5",
    "softmax": "#bfbfbf",
    "token": "#ddebf6",
    "token_mid": "#bcd6ed",
    "cache": "#9cc3e4",
    "accent": "#bf0000",
    "generate": "#fbe4d4",
    "attention": "#f8e8e8",
    "projection": "#f2e9f9",
    "left_bg": "#fef7f1",
    "center_bg": "#fdf7f7",
    "right_bg": "#faf8fd",
    "q1": "#ebf0df",
    "q2": "#a8cf8c",
    "q3": "#7eba56",
    "v2_tail": "#a7d08c",
    "e1": "#fff2cc",
    "e2": "#ffd864",
    "e3": "#f2b600",
    "s2": "#fde499",
    "s3": "#ffbf00",
    "kv1": "#eff4fb",
    "k2": "#cde1f2",
    "v2": "#cde0f2",
}
FONTS = {"sans": "Lato", "serif": "Liberation Serif"}
LAYOUT = {
    "canvas": (2138, 600),
    "phase_split": 204.4,
    "decoder_x": (102, 301, 460.4),
    "detail_x": 670.25,
    "request_rows": (217, 319, 420),
    "operation_panels": [
        (802.5, 290, "left_bg"),
        (1104, 713, "center_bg"),
        (1828, 290, "right_bg"),
    ],
}
PROMPT_WORDS = ("Oaken", "means", "made", "of")
GENERATED_WORDS = ("oak", "trees", ".")
Q_COLORS = ("q1", "q2", "q3")
E_COLORS = ("e1", "e2", "e3")


def color(name):
    return PALETTE.get(name, name)


def el(parent, tag, **a):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in a.items()}
    )


def group(parent, name):
    return el(parent, "g", id=name)


def box(g, x, y, w, h, fill="none", radius=0, stroke="ink", sw=0.94):
    return el(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=radius,
        fill=color(fill),
        stroke=color(stroke),
        stroke_width=sw,
    )


def route(g, points, stroke="ink", sw=1.8, dash=None):
    attrs = {"stroke_dasharray": dash, "stroke_linecap": "round"} if dash else {}
    return el(
        g,
        "polyline",
        points=" ".join(f"{x},{y}" for x, y in points),
        fill="none",
        stroke=color(stroke),
        stroke_width=sw,
        stroke_linejoin="round",
        **attrs,
    )


def arrow(g, points, stroke="ink", sw=1.8, head=6.7):
    """Trim the shaft to the base of a triangular arrowhead."""
    (px, py), (x, y) = points[-2:]
    d = hypot(x - px, y - py)
    u, v = (x - px) / d, (y - py) / d
    bx, by = x - head * u, y - head * v
    route(g, [*points[:-1], (bx, by)], stroke, sw)
    el(
        g,
        "polygon",
        points=f"{x},{y} {bx - head * v},{by + head * u} {bx + head * v},{by - head * u}",
        fill=color(stroke),
    )


# Optical metrics of the reference lettering, in baseline coordinates.
# Each entry gives the installed face, center and baseline offsets, and x/y scale.
TYPE_METRICS = {
    "(a)": ("Inter", -0.1, 0.464, 0.977, 0.996),
    "(b)": ("DejaVu Sans", -0.306, 0.442, 0.908, 0.999),
    ")=": ("Lato", 0.177, 1.553, 1.031, 1.114),
    ",": ("DejaVu Sans", -1.117, -1.454, 0.801, 0.801),
    ".": ("Liberation Serif", -0.112, -0.347, 0.93, 0.949),
    "=": ("Inter", -0.522, -1.174, 1.04, 1.024),
    "Activation-Activation": ("Lato", -0.419, 0.05, 1.023, 1.022),
    "Activation-Weight": ("Lato", -0.777, 0.098, 1.033, 1.027),
    "Attention": ("DejaVu Sans", 0.417, -1.999, 0.925, 0.923),
    "C_1": ("DejaVu Sans", 0.148, 0.735, 0.885, 0.966),
    "C_2": ("DejaVu Sans", 0.084, 0.353, 0.876, 0.979),
    "C_3": ("DejaVu Sans", 0.001, 0.22, 0.868, 0.98),
    "Context": ("DejaVu Sans", 0.701, -0.026, 0.942, 0.969),
    "Decoder 1": ("DejaVu Sans", 0.264, -0.045, 0.899, 0.93),
    "Decoder 2": ("DejaVu Sans", 0.225, -0.136, 0.898, 0.934),
    "Decoder N": ("DejaVu Sans", -0.337, -0.169, 0.9, 0.932),
    "E_1": ("Lato", 0.045, 0.186, 0.952, 1.009),
    "E_2": ("Lato", -0.133, 0.21, 0.93, 1.022),
    "E_3": ("Liberation Sans", -0.173, 0.143, 0.832, 1.05),
    "Feed-Forward": ("DejaVu Sans", 0.181, -1.086, 0.923, 0.931),
    "Generate": ("DejaVu Sans", 0.586, 0.09, 0.819, 0.955),
    "Generation Phase": ("DejaVu Sans", 0.894, 0.023, 0.92, 0.952),
    "Hidden": ("DejaVu Sans", 0.231, -0.306, 0.949, 0.967),
    "Input": ("Lato", -0.137, -0.055, 1.083, 1.04),
    "Input Token(s)": ("Inter", 1.406, -0.041, 0.965, 0.94),
    "K": ("Inter", 0.36, 0.437, 0.823, 0.963),
    "KV Cache": ("DejaVu Sans", -0.158, 0.087, 0.842, 1.008),
    "K_1": ("DejaVu Sans", 0.179, 0.815, 0.903, 1.043),
    "K_1^T": ("Lato", 1.536, 0.064, 0.882, 1.043),
    "K_2": ("DejaVu Sans", 0.047, 0.379, 0.892, 1.011),
    "K_2^T": ("Lato", 1.505, 0.105, 0.88, 1.045),
    "K_3": ("DejaVu Sans", -0.021, 0.407, 0.884, 1.002),
    "K_3^T": ("DejaVu Sans", 1.212, 0.043, 0.893, 0.992),
    "LayerNorm": ("Lato", -0.596, 0.084, 1.015, 1.02),
    "Multi-Head": ("DejaVu Sans", 2.484, -2.003, 0.91, 0.926),
    "Network": ("DejaVu Sans", 0.643, -1.02, 0.938, 0.94),
    "Not Shared": ("Inter", 0.081, 0.116, 0.962, 0.991),
    "Oaken": ("Liberation Serif", -0.003, -0.137, 1.018, 1.004),
    "Output": ("DejaVu Sans", 0.454, -0.076, 0.961, 0.972),
    "Output Token": ("Inter", -0.145, -0.112, 1.036, 0.932),
    "Prefill Phase": ("Lato", 0.044, -0.154, 1.041, 1.0),
    "Projection": ("Lato", -0.103, 0.079, 1.028, 0.995),
    "Q": ("Inter", -0.241, 0.917, 0.992, 0.984),
    "Q × K^T": ("DejaVu Sans", 0.705, -0.566, 0.905, 0.996),
    "QKV": ("Lato", 0.173, -0.451, 0.921, 0.968),
    "Q_1": ("DejaVu Sans", 0.185, 0.828, 0.971, 0.996),
    "Q_2": ("Lato", -0.251, 0.574, 0.933, 1.024),
    "Q_3": ("Lato", -0.277, 0.476, 0.935, 1.009),
    "Residual": ("DejaVu Sans", 0.334, -0.494, 0.889, 0.935),
    "S × V": ("DejaVu Sans", -0.878, -0.553, 0.998, 0.944),
    "S_1": ("Lato", -0.009, 0.731, 0.979, 1.015),
    "S_2": ("Lato", -0.081, 0.57, 0.948, 1.02),
    "S_3": ("DejaVu Sans", 0.097, 0.057, 0.829, 0.981),
    "Score": ("Lato", -0.619, -0.008, 1.065, 1.038),
    "Shared": ("DejaVu Sans", -0.882, 0.104, 0.824, 0.978),
    "Softmax": ("Lato", -0.11, 0.046, 1.058, 0.998),
    "Softmax (": ("Lato", -0.579, 0.087, 1.078, 1.025),
    "States": ("Lato", -0.113, -0.045, 1.093, 1.036),
    "V": ("Inter", -0.481, -0.481, 0.919, 0.95),
    "V_1": ("DejaVu Sans", 0.815, 0.586, 0.946, 1.011),
    "V_2": ("Liberation Sans", -0.159, 0.76, 0.969, 1.069),
    "V_3": ("Liberation Sans", -0.258, 0.678, 0.957, 1.05),
    "W_K": ("DejaVu Sans", 0.524, 0.587, 1.006, 0.986),
    "W_Q": ("Inter", 0.064, 0.642, 1.022, 0.992),
    "W_V": ("Liberation Sans", 0.731, 0.548, 1.025, 1.041),
    "W_o": ("Liberation Sans", -0.341, 0.944, 1.073, 1.054),
    "made": ("Liberation Serif", -0.175, 0.001, 1.021, 0.96),
    "means": ("Liberation Serif", 0.015, -0.043, 1.022, 0.964),
    "oak": ("Liberation Serif", 0.028, -0.198, 1.003, 0.975),
    "of": ("Liberation Serif", 0.191, 0.247, 1.028, 0.988),
    "trees": ("Liberation Serif", -0.092, -0.624, 1.008, 0.973),
    "×": ("Inter", 0.095, -0.506, 1.046, 1.037),
}


def label(g, x, y, s, size=25, bold=False, fill="ink", font="sans"):
    """Baseline-centered label. Underscore and caret introduce math indices."""
    face, dx, dy, sx, sy = TYPE_METRICS.get(s, (FONTS[font], 0, 0, 1, 1))
    transform = f"translate({x + dx:.3f} {y + dy:.3f}) scale({sx} {sy})"
    t = el(
        g,
        "text",
        transform=transform,
        text_anchor="middle",
        font_family=face,
        font_size=size,
        font_weight="bold" if bold else "normal",
        fill=color(fill),
    )
    parts = re.split(r"([_^].)", s)
    t.text = parts[0]
    offset = 0
    for mark, tail in zip(parts[1::2], parts[2::2]):
        shift = 4 if mark[0] == "_" else -12
        el(t, "tspan", font_size=size * 0.64, dy=shift - offset).text = mark[1]
        offset = shift
        if tail:
            el(t, "tspan", dy=-offset).text = tail
            offset = 0
    return t


def stack(g, cx, y, w, h, words, token=False):
    x = cx - w / 2
    step = 3 if token else 5.3
    for i, fill in [
        (2, "cache" if token else "weight"),
        (1, "token_mid" if token else "decoder"),
    ]:
        for row in range(len(words)):
            box(g, x + i * step, y - i * step + h * row, w, h, fill)
    for i, word in enumerate(words):
        box(g, x, y + h * i, w, h, "token" if token else "paper")
        label(
            g,
            cx,
            y + h * i + (24 if token and y < 140 else 21.5),
            word,
            26,
            font="serif",
        )


def inference(root):
    g = group(root, "autoregressive-inference")
    box(g, 24.4, 443.8, 500.6, 41.1, "weight", stroke="none")
    route(
        g,
        [(LAYOUT["phase_split"], 38.5), (LAYOUT["phase_split"], 524)],
        "gray",
        2.6,
        "8.1 8.95",
    )
    label(g, 104.5, 54, "Input Token(s)", 24)
    label(g, 96.7, 430, "Output Token", 24)
    stack(g, 98.4, 76.5, 134.4, 26.9, PROMPT_WORDS)
    arrow(g, [(102, 184), (102, 207.6)])
    for i, cx in enumerate(LAYOUT["decoder_x"]):
        step = group(g, f"decode-step-{i}")
        pre = i == 0
        if not pre:
            stack(step, cx, 99, 107.5, 31.6, [GENERATED_WORDS[i - 1]], True)
            arrow(step, [(cx, 131), (cx, 179)])
        y = 198.6 if pre else 164.4
        box(
            step,
            cx - (74.3 if pre else 65.3),
            y,
            148.6 if pre else 130.6,
            197.5 if pre else 248,
            radius=3,
        )
        ys = [207.5, 275.6, 347.5] if pre else [179, 256.1, 352.1]
        w, h = (133.5, 40) if pre else (117.2, 45.4)
        for j, top in enumerate(ys):
            box(step, cx - w / 2, top, w, h, "decoder", 3)
            label(step, cx, top + h / 2 + 8.3, "Decoder " + ["1", "2", "N"][j], 24)
        arrow(step, [(cx, ys[0] + h), (cx, ys[1])])
        for d in range(3):
            el(
                step,
                "circle",
                cx=cx + 1.2 if pre else cx + 5,
                cy=(325.2 if pre else 322.4) + d * 6.5,
                r=1.4,
                fill=color("ink"),
            )
        arrow(step, [(cx, ys[2] + h), (cx, 447.7)])
        stack(
            step, cx, 453.9, 134.4 if pre else 107.5, 26.8, [GENERATED_WORDS[i]], True
        )
        if i < 2:
            side = 221 if pre else 382.5
            nxt = LAYOUT["decoder_x"][i + 1]
            y0 = 467.6 if pre else 469.3
            arrow(
                step,
                [
                    (cx + (73 if pre else 59), y0),
                    (side, y0),
                    (side, 62),
                    (nxt, 62),
                    (nxt, 92.7),
                ],
            )
    label(g, 114.6, 521, "Prefill Phase", 27)
    label(g, 375.4, 521, "Generation Phase", 27)
    label(g, 395, 574, "(a)", 29)


def decoder_detail(root):
    g = group(root, "decoder-layer")
    box(g, 545.9, 61.4, 237.5, 422.2, "paper", 6)
    for pts in [
        [(518.4, 224), (546, 61.5)],
        [(518, 302), (546, 483.5)],
        [(767.5, 141), (802.5, 23)],
        [(767.5, 207.5), (805, 535)],
    ]:
        route(g, pts, sw=1.8, dash="6 6")
    cx = LAYOUT["detail_x"]
    stages = [
        (89.8, 39.8, "weight", ["LayerNorm"]),
        (146.3, 62.2, "line", ["Multi-Head", "Attention"]),
        (224.7, 39.8, "weight", ["Residual"]),
        (292.3, 40, "weight", ["LayerNorm"]),
        (348.6, 61.9, "ffn", ["Feed-Forward", "Network"]),
        (427.3, 40, "weight", ["Residual"]),
    ]
    top = 61.5
    for y, h, fill, words in stages:
        arrow(g, [(cx, top), (cx, y)])
        box(g, 572.8, y, 194.9, h, fill, 5.5)
        for j, word in enumerate(words):
            label(
                g,
                cx,
                y + h / 2 + 8.5 + (j - (len(words) - 1) / 2) * 28,
                word,
                25,
                fill="paper" if fill == "line" else "ink",
            )
        top = y + h
    arrow(g, [(cx, top), (cx, 483.5)])
    for y, end in [(72.5, 244.6), (276, 447.3)]:
        el(g, "circle", cx=cx, cy=y, r=3.9)
        arrow(g, [(cx, y), (559.6, y), (559.6, end), (572.8, end)])


def flow(root):
    g = group(root, "attention-dataflow")
    blocks = [
        (802.8, 63.5, 173.8, 75.1, "generate", 4),
        (1129.3, 64.1, 256, 51.4, "attention", 6),
        (1409.4, 64.1, 107.7, 51.4, "softmax", 2),
        (1540.5, 64.1, 274, 75.2, "attention", 6),
        (1835.4, 64.1, 279, 75.2, "projection", 6),
    ]
    for x, y, w, h, c, r in blocks:
        box(g, x, y, w, h, c, r)
    for x, y, s in [
        (889.8, 93, "Generate"),
        (889.8, 125.5, "QKV"),
        (1257, 100, "Q × K^T"),
        (1463, 98, "Softmax"),
        (1677, 111, "S × V"),
        (1975, 110, "Projection"),
    ]:
        label(g, x, y, s, 24, True)
    for y, word, x2 in [
        (74.4, "Q", 1129.3),
        (100.8, "K", 1129.3),
        (128.5, "V", 1540.5),
    ]:
        arrow(
            g,
            [(977, y - 1 if word == "V" else y), (1035.5, y - 1 if word == "V" else y)],
        )
        label(g, 1049.3, y + 7, word, 24, True)
        arrow(g, [(1066, y), (x2, y)])
    for a, b, y in [
        (1385.3, 1409.4, 89.5),
        (1517, 1540.5, 89.5),
        (1814.5, 1835.4, 101.7),
    ]:
        arrow(g, [(a, y), (b, y)])
    for x, y in [(994, 100.8), (1012.7, 127.5)]:
        arrow(g, [(x, y), (x, 52.2)], "accent", 2.6, 8.8)
        el(g, "circle", cx=x, cy=y, r=4.3, fill=color("accent"))
    for x, y in [(1113.1, 100.8), (1526.3, 128.5)]:
        arrow(g, [(x, 52.2), (x, y)], "accent", 2.6, 9)
    box(g, 802.5, 21, 1312, 31.3, "cache", 6.5)
    label(g, 1458.5, 46, "KV Cache", 26, True)


def matrix_cell(g, x, y, w, h, c, s, baseline=None):
    box(g, x, y, w, h, c)
    label(g, x + w / 2, y + h / 2 + 8.2 if baseline is None else baseline, s, 25)


def vector(g, x, y, w, symbol, colors):
    for i, c in enumerate(colors):
        matrix_cell(g, x, y + 26.9 * i, w, 26.9, c, f"{symbol}_{i + 1}")


def batched_ops(root):
    g = group(root, "batched-attention")
    for x, w, c in LAYOUT["operation_panels"]:
        box(g, x, 147.6, w, 389.5, c, 6, stroke="none")
    for x in [1098.1, 1823]:
        route(
            g,
            [(x, 144.5 if x < 1200 else 147.8), (x, 537.5 if x < 1200 else 532)],
            "gray",
            2.8,
            "8.1 8.95",
        )
    a = group(g, "qkv-linear-transform")
    for j, s in enumerate(["Input", "Hidden", "States"]):
        label(a, 847.5, 217 + j * 24, s, 23, fill="gray")
    vector(a, 807.5, 280.3, 75, "E", E_COLORS)
    label(a, 896, 331, "×", 28)
    for y, vy, s in [(181.6, 179, "Q"), (282.8, 280.3, "K"), (381.5, 377.7, "V")]:
        matrix_cell(a, 909.3, y, 75.2, 75.2, "weight", "W_" + s)
        label(a, 999.4, y + 48.2, "=", 24, True)
        vector(a, 1011.5, vy, 75.2, s, Q_COLORS)
    label(a, 950, 490, "Shared", 27, True, "accent")
    label(a, 955, 522, "Activation-Weight", 27)
    b = group(g, "per-request-attention")
    label(b, 1480.4, 190, "Score", 23, fill="gray")
    label(b, 1771.8, 190, "Context", 23, fill="gray")
    for i, cy in enumerate(LAYOUT["request_rows"]):
        row = group(b, f"request-{i + 1}")
        idx = str(i + 1)
        label(row, 1162, cy + 8, "Softmax (", 23.5, True)
        matrix_cell(row, 1218.2, cy - 13.8, 75.3, 27.2, Q_COLORS[i], "Q_" + idx)
        label(row, 1305.5, cy + 9, "×", 28)
        for key in [True, False]:
            x = 1317.4 if key else 1642.3
            y = ([179.8, 282, 382.3] if key else [168.6, 271.4, 371.8])[i]
            w, h = (96.9, 75.3) if key else (69.7, 91.3)
            div = x + w - 21.8 if key else y + h - 21.5
            c = ("kv1", "k2" if key else "v2", "cache")[i]
            box(row, x, y, w, h, c, stroke="none")
            if key:
                box(row, div, y, x + w - div, h, Q_COLORS[i], stroke="none")
                pts = [(div, y), (div, y + h)]
            else:
                box(
                    row,
                    x,
                    div,
                    w,
                    y + h - div,
                    "v2_tail" if i == 1 else Q_COLORS[i],
                    stroke="none",
                )
                pts = [(x, div), (x + w, div)]
            route(row, pts, "gray", 0.9, "0.4 2")
            box(row, x, y, w, h)
            label(
                row,
                x + w / 2 + (3 if key else 0),
                cy + (9 if key else (6, 2.3, 4.5)[i]),
                ("K_" + idx + "^T") if key else "V_" + idx,
            )
        label(row, 1427.5, cy + 8, ")=", 24, True)
        ey = [201.6, 303.8, 405.2][i]
        for sx in [1441.3, 1537.6] if i == 0 else [1440.4, 1536.8]:
            matrix_cell(row, sx, ey, 80.6, 27, ("e1", "s2", "s3")[i], "S_" + idx)
        label(row, 1530, cy + 14, ",", 27, True)
        label(row, 1630, cy + 6, "×", 28)
        label(row, 1727.6, cy + 7, "=", 23, True)
        matrix_cell(row, 1738.7, ey - 0.4, 75.1, 27, E_COLORS[i], "C_" + idx)
    for x in (1365.8, 1677):
        label(b, x, 490, "Not Shared", 27, True, "accent")
    label(b, 1463.2, 522, "Activation-Activation", 27)
    p = group(g, "output-projection")
    vector(p, 1834.2, 275.6, 75.2, "C", E_COLORS)
    label(p, 1922, 325, "×", 28)
    matrix_cell(p, 1933.6, 279.2, 75.1, 75.2, "weight", "W_o")
    label(p, 2025.8, 324, "=", 23, True)
    vector(p, 2040.9, 274.8, 75.2, "E", E_COLORS)
    for j, s in enumerate(["Output", "Hidden", "States"]):
        label(p, 2077, 214 + j * 23.5, s, 23, fill="gray")
    label(p, 1972.5, 383, "Shared", 27, True, "accent")
    label(p, 1972, 522, "Activation-Weight", 27)
    label(g, 1461.7, 574, "(b)", 29)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    el(
        root, "title"
    ).text = "LLM decoding and multi-head attention for three batched requests"
    box(root, 0, 0, w, h, "paper", stroke="none")
    inference(root)
    batched_ops(root)
    decoder_detail(root)
    flow(root)
    ET.indent(root)
    # Whitespace is visible between consecutive indices in an SVG text run.
    for span in root.iter("tspan"):
        span.tail = None
    Path(__file__).with_name("replica.svg").write_bytes(
        ET.tostring(root, encoding="utf-8", xml_declaration=True)
    )


if __name__ == "__main__":
    main()
