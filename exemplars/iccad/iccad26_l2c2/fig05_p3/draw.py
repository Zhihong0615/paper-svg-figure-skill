"""Generate the MCM parallelism diagram using only the Python standard library."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "logic": "#e4e4e4",
    "memory": "#7fb1bd",
    "column": "#f1f9fa",
    "row": "#fef7f2",
    "first_row": "#fdf2e9",
    "noi": "#794bb5",
    "hp": "#ea700d",
    "cp": "#31859b",
    "header": "#5393be",
    "panel": "#f2f2f2",
    "guide": "#7f7f7f",
    "grid": "#d8d8d8",
    "key1": "#92cddc",
    "keyx": "#f9c499",
    "cache1": "#d2e6f1",
    "cachex": "#fee599",
    "slice": "#fcebdd",
    "select": "#c00000",
    "orange": "#de700e",
    "cyan": "#3ec8d2",
    "gold": "#f9c472",
    "blue": "#67a7d2",
    "purple": "#7030a0",
    "sage": "#c4d6a0",
    "note": "#a5a5a5",
    "green": "#00b050",
}
FONTS = {"label": "Liberation Sans", "heading": "Liberation Sans", "numeral": "Inter"}
LAYOUT = {
    "canvas": (1025, 480),
    "card_x": 392.5,
    "card_tops": (20.5, 219.5),
    "die_rows": (
        ((89.64, 95.8), (169.07, 95.8), (297.82, 95.8)),
        ((89.61, 176.7), (170.14, 176.7), (298.72, 175.68)),
        ((89.61, 299.64), (170.85, 300.42), (297.36, 299.7)),
    ),
    "htp_rows": (103.61, 141.98, 180.37),
    "cp_rows": (310.74, 352.96, 392.13),
    "segments": (737.28, 763.29, 788.7, 813.77, 839.75, 865.17, 890.42, 915.67, 940.88, 967.36),
}
BLOCK_COLORS = ("cp", "orange", "cyan", "gold", "cache1", "slice", "blue", "purple", "sage")
DIE_LABELS = (("1-1", "1-2", "1-y"), ("2-1", "", ""), ("x-1", "", "x-y"))


def node(parent, tag, **attrs):
    return ET.SubElement(
        parent,
        tag,
        {k.replace("_", "-"): str(PALETTE.get(v, v)) for k, v in attrs.items() if v is not None},
    )


def group(p, name):
    return node(p, "g", id=name)


def rect(p, x, y, w, h, fill="none", stroke=None, sw=None, r=None, dash=None):
    return node(
        p,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        fill=fill,
        stroke=stroke,
        stroke_width=sw,
        stroke_dasharray=dash,
    )


def path(p, d, color, width, dash=None, fill="none"):
    return node(p, "path", d=d, stroke=color, stroke_width=width, stroke_dasharray=dash, fill=fill)


def line(p, x, y, xx, yy, color, width, dash=None):
    return path(p, f"M{x} {y}L{xx} {yy}", color, width, dash)


# Typesetting measurements in local px. Each entry stores origin adjustment,
# horizontal/vertical scale, stroke compensation and glyph origins. The label
# itself stays editable. Unlisted strings use the font's natural advances.
TEXT_METRICS = {
    ("1-1", 132): ((1.29, -0.17, 0.948, 0.908, 0.222), "0.37 13.78 22.56"),
    ("1-2", 132): ((0.517, 0.056, 0.933, 1.007, 0.03), "0.75 14 22.41"),
    ("1-y", 132): ((-0.425, -0.193, 0.96, 0.951, 0.153), "0.75 13.63 20.9"),
    ("2-1", 213): ((0.26, -0.345, 0.978, 1.005, 0.165), "0.13 14.15 22.72"),
    ("x-1", 336): ((2.11, 0.0, 0.979, 1.03, 0.114), "0.08 13.9 22.81"),
    ("x-y", 336): ((-0.26, -2.266, 0.962, 0.96, 0.219), "0 14.38 21.68"),
    ("MCM", 272): ((0.009, -0.34, 0.97, 0.993, 0.426), "0 20.98 39.53"),
    ("HP- group", 56): (
        (-0.159, -0.352, 0.996, 1.027, 0.159),
        "-0.04 22.95 44.87 54.43 62.88 82.08 94.08 113.56 132.75",
    ),
    ("CP- group", 302): (
        (-0.18, -1.14, 0.952, 1.011, 0.546),
        "-0.37 24.04 46.21 56.83 66.25 86.08 98.87 119.29 139.4",
    ),
    ("y=HP", 51): ((0.46, -0.45, 0.978, 1.018, 0.132), "0 11.77 25.64 43.13"),
    ("x=CP", 76): ((0.27, -0.2, 1.005, 1.029, 0.039), "0 11.49 24.84 41.85"),
    ("head 1", 82): ((0.55, -0.065, 0.978, 0.986, 0.141), "0.08 12.83 25.69 38.23 51.3 58.56"),
    ("head HP", 82): ((-0.28, -0.26, 1.004, 0.976, 0.186), "0 12.49 24.94 37.23 49.64 55.24 71.79"),
    ("die", 408): ((-0.015, 0.001, 1.034, 0.989, 0.12), "0 12.14 16.42"),
    ("logic chiplet", 393): (
        (0.404, 0.0, 1.025, 0.999, 0.168),
        "-0.37 4.01 16.28 28.31 32.48 43.36 48.71 59.59 71.66 75.71 88.17 92.23 104.54",
    ),
    ("mem chiplet", 418): (
        (-0.3, -0.19, 1.027, 0.99, 0.213),
        "0 18.79 30.94 49.73 55.33 66 78.28 82.2 94.23 98.56 110.83",
    ),
    ("NoI", 393): ((-0.334, -0.16, 1.011, 1.016, 0.225), "0.12 16.38 28.78"),
    ("interposer", 422): (
        (0.245, -0.45, 1.027, 0.987, 0.195),
        "0.12 4.13 16.41 21.75 33.98 40.69 52.84 64.94 75.78 87.81",
    ),
    ("HP-1 CP-1", 41): (
        (0.272, -0.53, 0.995, 0.969, 0.27),
        "0 18.05 34.77 43.8 56.96 63.4 81.88 99 107.91",
    ),
    ("weight:", 66): (
        (0.13, -0.08, 0.973, 0.976, 0.204),
        "0.08 17.82 31.32 36.76 50.14 64.02 70.44",
    ),
    ("head 1", 66): ((-0.27, -0.065, 1.002, 0.974, 0.3), "0.12 13.51 27 40.8 54.5 62.19"),
    ("Q-", 94): ((-0.375, 0.487, 0.973, 1.007, 0.399), "0.08 18.3"),
    ("group 1", 112): (
        (-0.97, -0.64, 0.983, 0.954, 0.42),
        "0.46 13.83 21.87 35.65 49.36 63.32 69.53",
    ),
    ("K1", 104): ((0.526, -0.288, 1.035, 1.011, 0.054), "-0.04 18.92"),
    ("V1", 104): ((0.08, -0.656, 0.979, 0.974, 0.411), "0 18.05"),
    ("FFN", 152): ((-0.26, -0.527, 0.992, 0.998, 0.063), "0.13 15.27 30.62"),
    ("KV Cache 1-1", 199): (
        (0.435, 0.169, 0.957, 0.995, 0.243),
        "0.5 15.57 29.97 35.79 51.4 63.35 75.98 89.16 101.24 108.17 119.35 127.44",
    ),
    ("HP-x CP-y", 240): (
        (0.35, -0.841, 0.99, 1.024, 0.237),
        "0 18.05 34.9 42.72 56.96 63.65 82.21 99.5 106.71",
    ),
    ("weight:", 265): (
        (0.56, -0.37, 0.976, 0.985, 0.204),
        "0.25 18.06 31.32 36.84 50.26 64.02 70.52",
    ),
    ("head HP", 265): ((-0.04, -0.34, 1.02, 1.003, 0.132), "0 13.11 26.7 39.89 56.8 59.31 76.22"),
    ("Q-", 294): ((0.56, -0.261, 0.987, 1.009, 0.294), "0 18.21"),
    ("group x", 311): (
        (0.465, -0.515, 0.971, 0.971, 0.324),
        "0 13.56 22.25 35.81 49.54 63.24 68.6",
    ),
    ("Kx", 304): ((0.72, -0.376, 1.009, 1.0, 0.411), "0 17.92"),
    ("Vx", 304): ((0.1, -0.365, 0.974, 0.999, 0.459), "0 16.75"),
    ("FFN", 351): ((-0.23, -1.319, 0.968, 0.98, 0.219), "0.37 15.82 31.4"),
    ("KV Cache x-y", 398): (
        (0.269, -0.507, 0.946, 0.993, 0.294),
        "0 15.57 29.97 35.96 51.69 63.6 75.89 89.03 101.24 107.34 119.93 126.94",
    ),
    ("diff. head & seq chunk", 178): (
        (-0.15, -0.54, 0.995, 1.046, 0.138),
        "0.12 12.83 17.55 23.65 30.17 36.68 42.45 55.52 69.48 82.17 94.74 101.14 116.62 122.64 134.24 147.05 160.38 166.03 177.79 190.7 203.69 216.76",
    ),
    ("(a) Architecture and parallel strategy", 452): (
        (0.721, -0.216, 0.969, 1.011, 0.306),
        "-0.67 9.92 28.04 39.13 46.78 70.41 82.94 100.85 120.73 129.33 139.59 157.91 175.79 186.46 206.09 218.17 237.49 245.26 263.09 283.1 303.73 311.38 331.38 349.29 361.65 379.52 388.16 396.52 414.84 424.86 431.75 449.91 460.37 473.69 491.69 501.87 520.36 539.49",
    ),
    ("selected KV block", 49): (
        (0.095, -0.218, 1.005, 0.97, 0.159),
        "-0.29 12.75 25.78 31.41 44.48 57.48 64.42 77.67 91.66 97.79 114.31 130.1 135.99 150.16 156.28 170.24 183.19",
    ),
    ("Rank0", 124): ((0.085, -0.27, 0.963, 1.007, 0.096), "0.37 17.9 31.16 46.03 59.41"),
    ("Rank1", 164): ((0.435, -0.347, 0.958, 0.969, 0.243), "0 17.65 30.96 45.91 60.66"),
    ("Rank2", 201): ((0.32, -1.902, 0.937, 1.003, 0.213), "0.17 18.42 31.96 47.15 61.38"),
    ("fragment !", 75): (
        (-0.055, 0.0, 0.983, 0.966, 0.186),
        "0 7.56 16.85 29.78 43.78 65.36 78.87 93.3 100.81 106.85",
    ),
    ("segment", 86): ((-0.09, -0.065, 0.962, 0.963, 0.3), "0 13.38 27.3 41.71 63.59 77.09 92.24"),
    ("(b) mem access under H-TP", 244): (
        (-0.784, -0.349, 0.991, 1.012, 0.213),
        "0.25 9.11 26.35 34.63 41.89 66.87 82.12 107.19 114.61 129.89 145.1 160.43 175.72 190.96 206.41 213.88 230.59 247.75 264.16 279.54 290.23 297.62 318.13 327.11 343.44",
    ),
    ("Rank0", 332): ((0.45, -0.234, 0.982, 0.997, 0.153), "0 17.45 30.5 44.79 58.1"),
    ("Rank1", 374): ((0.19, -0.345, 0.991, 0.996, 0.063), "0.25 17.5 30.4 44.58 59.13"),
    ("Rank2", 411): ((0.45, -0.446, 0.986, 1.004, 0.156), "0 17.47 30.29 44.56 58.09"),
    ("entire block", 302): (
        (0.156, -0.064, 1.005, 0.995, 0.144),
        "-0.25 12.87 27.16 34.39 40.24 48.96 61.92 68.05 82.09 88.1 102.22 114.92",
    ),
    ("continuous", 296): (
        (-0.28, -0.145, 1.004, 0.979, 0.153),
        "-0.12 12.83 26.82 41.41 48.52 54.52 68.73 82.86 97.22 110.9",
    ),
    ("(c) mem access under CP", 454): (
        (0.046, -0.137, 0.991, 0.969, 0.207),
        "0.13 9.07 24.56 33.04 40.3 65.29 80.49 105.6 113.11 128.22 143.59 158.59 174 189.25 204.83 212 228.92 245.91 262.58 277.96 288.64 295.53 316.16",
    ),
}


def label(p, s, x, y, size, bold=False, color="ink", rotation=0):
    metrics, origins = TEXT_METRICS.get((s, round(y)), ((0, 0, 1, 1, 0), "0"))
    dx, dy, sx, sy, weight = metrics
    transform = f"translate({x + dx:.3f} {y + dy:.3f}) rotate({rotation}) scale({sx} {sy})"
    el = node(
        p,
        "text",
        x=origins,
        y=0,
        transform=transform,
        stroke=color if weight else None,
        stroke_width=weight or None,
        font_family=FONTS["heading" if bold else "label"],
        font_size=size,
        font_weight="bold" if bold else "normal",
        fill=color,
    )
    # Inter supplies the footless numeral used in the original figure.
    runs = s.split("1")
    el.text = runs[0]
    for tail in runs[1:]:
        numeral = node(el, "tspan", font_family=FONTS["numeral"], font_size=size * 0.96)
        numeral.text = "1"
        numeral.tail = tail


def dash_phase(element, offset):
    element.set("stroke-dashoffset", str(offset))


def dashed_frame(p, x, y, w, h, color, width, on, period, phases):
    """A four-sided dashed outline with independently aligned dash starts."""
    edges = ((x, y, x + w, y), (x, y + h, x + w, y + h), (x, y, x, y + h), (x + w, y, x + w, y + h))
    for edge, phase in zip(edges, phases):
        dash_phase(line(p, *edge, color, width, f"{on} {period - on}"), phase)


def mesh(svg):
    g = group(svg, "interposer-mesh")
    rect(g, 83, 85.1, 281.8, 284, "paper", "ink", 2, 17)
    for x in (89.8, 170, 298.8):
        rect(g, x, 95.6, 56.8, 261, "column")
    for y, c in [(95.7, "first_row"), (176.7, "row"), (299.8, "row")]:
        rect(g, 89.6, y, 266.1, 56.8, c)
    # Each triple of dots abbreviates additional rows or columns of dies.
    for left_y, right_y, dot_x, dot_y in [
        (124, 123.5, 251.4, 122.75),
        (205, 203.8, 251.5, 202.5),
        (328.5, 328.5, 250.3, 326.9),
    ]:
        line(g, 145, left_y, 172, left_y + 0.3, "noi", 6)
        line(g, 225, right_y, 242.9, right_y, "noi", 6)
        line(g, 283, right_y + 0.2, 299, right_y + 0.2, "noi", 6)
        for j in range(3):
            node(g, "circle", cx=dot_x + 10.55 * j, cy=dot_y, r=2.8, fill="ink")
    for x in (117.6, 198.1):
        line(g, x, 150, x, 178, "noi", 6)
    for x, lower_x, first_dot in [
        (117.9, 117.7, 253.2),
        (198.65, 198.5, 253.7),
        (326.8, 325.8, 256.1),
    ]:
        line(g, x, 232, x, 246.5, "noi", 6)
        line(g, lower_x, 284.5, lower_x, 301, "noi", 6)
        for i in range(3):
            node(g, "circle", cx=x, cy=first_dot + 10.55 * i, r=2.8, fill="ink")
    call = group(g, "detail-leaders")
    for a, b, c, d, phase in [
        (146.6, 95.8, 392.6, 33.6, 17.4),
        (144.6, 152, 391.5, 214, 10.2),
        (355.1, 298, 392, 232.6, 1.2),
        (354, 356.5, 392, 413.5, 14),
    ]:
        dash_phase(line(call, a, b, c, d, "guide", 3, "9 9.2"), phase)
    for i, row in enumerate(LAYOUT["die_rows"]):
        for j, (x, y) in enumerate(row):
            die = group(g, f"die-{i + 1}-{j + 1}")
            rect(die, x + 37.8, y, 18.75, 56.52, "memory", "ink", 3.08)
            rect(die, x, y, 37.8, 56.52, "logic", "ink", 3.08)
            if DIE_LABELS[i][j]:
                label(die, DIE_LABELS[i][j], x + 2.2, y + 36.6, 25, True)
    groups = group(svg, "parallel-groups")
    dashed_frame(
        groups, 44.1, 89.57, 107.6, 272.57, "cp", 4.1, 4.05, 12.39, (-5.24, -2.83, -3.06, -8.47)
    )
    dash_phase(
        rect(groups, 85.36, 25.52, 274.92, 126.88, stroke="hp", sw=4.19, r=1, dash="3.93 8.37"),
        6.24,
    )
    label(groups, "HP- group", 92, 56.5, 33, True, "hp")
    label(groups, "CP- group", 72.2, 302.5, 33, True, "cp", -90)
    for s, x, y in [
        ("y=HP", 20.5, 51),
        ("x=CP", 20.5, 75.7),
        ("head 1", 89.2, 82.5),
        ("head HP", 268, 82.5),
    ]:
        label(groups, s, x, y, 24.5)
    label(g, "MCM", 237.7, 272, 25, True)


def legend(svg):
    g = group(svg, "chiplet-legend")
    rect(g, 94.6, 375, 22, 20.8, "logic", "ink", 2)
    rect(g, 105.3, 402.8, 11.4, 21.6, "memory", "ink", 2)
    path(g, "M88 378L82 379V421.8L88 423", "header", 3.8)
    line(g, 76, 400.4, 82, 400.4, "header", 3.8)
    label(g, "die", 43, 408.3, 24)
    label(g, "logic chiplet", 119, 393, 24)
    label(g, "mem chiplet", 119, 418.5, 24)
    line(g, 258.3, 384.8, 274, 384.8, "noi", 4)
    label(g, "NoI", 277, 393.2, 24)
    rect(g, 254.2, 403.1, 21.7, 20.5, "paper", "ink", 2, 6)
    label(g, "interposer", 282, 421.8, 24)


def detail_card(svg, index):
    top = LAYOUT["card_tops"][index]
    x = LAYOUT["card_x"]
    g = group(svg, f"die-detail-{index + 1}")
    rect(g, x, top + 14, 199, 179.7, "paper", "guide", 2)
    rect(g, x + 1.4, top + 27.4, 196.1, 120, "panel")
    path(
        g,
        f"M{x - 1} {top + 26}V{top + 14}Q{x - 1} {top} {x + 10} {top}H581.6Q592.6 {top} 592.6 {top + 14}V{top + 26}Z",
        "none",
        0,
        fill="header",
    )
    suffix = "x" if index else "1"
    label(g, "HP-x CP-y" if index else "HP-1 CP-1", 439, top + 20.5, 25, True, "paper")
    label(g, "weight:", 405 if index else 401.4, top + 45.8, 24.5)
    label(
        g,
        "head HP" if index else "head 1",
        487 if index else 483,
        top + 45.8,
        24.5,
        color="hp" if index else "cp",
    )
    base = top + (52.91 if index else 52.41)
    for left, w, c in [
        (397.2, 85.7, "hp" if index else "cp"),
        (491.4, 41.3, "keyx" if index else "key1"),
        (544.96, 40.58, "keyx" if index else "key1"),
    ]:
        rect(g, left, base, w, 46.7, c, "ink", 2.09)
    label(g, "Q-", 427, base + 21.3, 25, True, "paper")
    label(g, "group " + suffix, 400, base + 39, 24.5, True, "paper")
    for s, xx in [("K", 495), ("V", 550)]:
        label(g, s + suffix, xx, base + 31.3, 25, True, "paper")
    fy = top + (103.3 if index else 102.99)
    dashed_frame(
        g, 398.65, fy + 0.12, 186.9, 40.9, "guide", 2.12, 5.76, 12.36, (-3.4, -8.78, -0.3, -2.9)
    )
    for xx in (443.2, 490, 535.4):
        line(g, xx, fy + 1, xx, fy + 39, "grid", 3, "2.6 6.4")
    dash_phase(line(g, 399.5, fy + 19.1, 585, fy + 19.1, "grid", 3, "2.6 6.4"), 6.8)
    rect(
        g,
        539.6 if index else 397.2,
        fy + (21.6 if index else -0.1),
        45.9,
        19.4,
        "slice",
        "ink",
        2.1,
    )
    label(g, "FFN", 462.1, fy + 28.2, 25, True)
    ky = top + (154.14 if index else 153.72)
    dashed_frame(g, 398.65, ky, 186.9, 36.9, "guide", 2.12, 5.7, 12.38, (-8.2, 0, 0, -7.3))
    rect(g, 539.6 if index else 397.2, ky, 45.9, 36.96, "cachex" if index else "cache1", "ink", 2.1)
    label(
        g, "KV Cache " + ("x-y" if index else "1-1"), 402.6 if index else 446.6, ky + 24.5, 21, True
    )


def bar(g, xs, y, h, colors):
    for left, right, c in zip(xs, xs[1:], colors):
        rect(g, left, y, right - left, h, c)
    rect(g, xs[0], y, xs[-1] - xs[0], h, stroke="ink", sw=2.1)
    for x in xs[1:-1]:
        line(g, x, y, x, y + h, "ink", 2.1)


def arrow(g, x, y, x2, y2, points):
    line(g, x, y, x2, y2, "note", 3)
    node(g, "polygon", points=points, fill="note")


def accesses(svg):
    g = group(svg, "head-tensor-parallel-access")
    dashed_frame(g, 665.3, 29.25, 25.2, 26.1, "select", 2.1, 1.77, 6.17, (-0.73, 0.01, -3.73, 0.04))
    label(g, "selected KV block", 695, 48.8, 24.5, True)
    for i, y in enumerate(LAYOUT["htp_rows"]):
        bar(g, LAYOUT["segments"], y, 25.31, BLOCK_COLORS)
        label(g, "Rank" + str(i), 660.1, y + 20.6 if i != 1 else y + 22, 25, True)
    for x, y, w, h, phases in [
        (759.45, 95.22, 31.37, 118.14, (0.16, 0.01, -3.9, 0.72)),
        (810.75, 95.88, 32.12, 115.87, (0.47, -0.15, -4.87, -4.06)),
        (937.88, 96.67, 32.29, 115.9, (0.82, 0.02, -5.03, -4.39)),
    ]:
        dashed_frame(g, x, y, w, h, "select", 2.1, 1.75, 6.17, phases)
    path(g, "M774.1 95.1V83.6H953.4V96M825.1 83.6V96", "select", 3)
    label(g, "fragment !", 808.2, 74.7, 25, True, "select")
    label(g, "segment", 644.1, 85.5, 25, True, "note")
    arrow(g, 743, 81, 757, 97, "747.8,99.2 760.6,86.5 766.8,103.8")
    label(g, "(b) mem access under H-TP", 646.9, 243.6, 29, True)
    g = group(svg, "context-parallel-access")
    for i, y in enumerate(LAYOUT["cp_rows"]):
        x = (737.28, 736.78, 738.02)[i]
        xs = (
            x,
            (813.99, 814.1, 813.82)[i],
            (891.74, 889.66, 891.2)[i],
            (967.79, 966.32, 968.15)[i],
        )
        bar(g, xs, y, (26.09, 25.36, 25.29)[i], BLOCK_COLORS[i * 3 : i * 3 + 3])
        label(g, "Rank" + str(i), 660.1, y + (21.2, 20.6, 18.4)[i], 25, True)
    for x, y, w in [(810.3, 307.8, 82.9), (733.8, 349.6, 82.6), (887.8, 388.2, 82.7)]:
        dashed_frame(
            g, x - 0.1, y, w - 0.1, 31.95, "select", 3.13, 2.72, 9.24, (-0.45, -0.16, -6.1, -0.84)
        )
    label(g, "entire block", 660.1, 302, 24.5, True, "note")
    label(g, "continuous", 803.2, 295.8, 24.5, True, "green")
    arrow(g, 791.1, 295.7, 812.2, 311.5, "802.1,313.6 812.9,299.6 820,317")
    label(g, "(c) mem access under CP", 646.9, 454.5, 29, True)


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
        attrib={"stroke-linejoin": "round", "stroke-linecap": "round"},
    )
    node(svg, "title").text = "MCM architecture and parallel strategies"
    node(
        svg, "desc"
    ).text = "A chiplet mesh and two die layouts accompany a comparison of KV block placement under H-TP and CP."
    rect(svg, 0, 0, w, h, "paper")
    architecture = group(svg, "architecture-and-strategy")
    mesh(architecture)
    legend(architecture)
    for i in range(2):
        detail_card(architecture, i)
    g = group(architecture, "cache-comparison")
    path(g, "M585.1 190.9H603.4V392.2H585.1", "select", 4.2)
    label(g, "diff. head & seq chunk", 612.3, 178.4, 24, False, "ink", 90.8)
    label(architecture, "(a) Architecture and parallel strategy", 56.8, 452.3, 33, True)
    accesses(svg)
    # Indent groups, preserving whitespace inside mixed-font text runs.
    for element in reversed(list(svg.iter())):
        if element.tag in ("g", "svg"):
            children = list(element)
            if children:
                element.text = "\n"
                for child in children:
                    child.tail = "\n"
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
