"""Generate HIPPO's three-level modeling diagram using editable SVG primitives."""

import xml.etree.ElementTree as ET
from math import hypot
from pathlib import Path

PALETTE = {
    "white": "#ffffff",
    "ink": "#000000",
    "output": "#deebf7",
    "navy": "#001f5f",
    "gray": "#e7e6e6",
    "arrow": "#a6a6a6",
    "blue": "#4471c4",
    "red": "#ff0000",
    "multiply": "#ffe699",
    "gold": "#ffc000",
    "add": "#a9d18e",
    "green": "#538235",
    "memory": "#f4b083",
    "orange": "#ed7d31",
    "rust": "#c55a11",
    "loop1": "#9dc3e6",
    "loop2": "#f19292",
}
FONTS = {"body": "DejaVu Sans", "title": "Inter", "code": "Liberation Serif", "annotation": "Lato"}
LAYOUT = {
    "canvas": (1079, 406),
    "frame_y": 55.48,
    "frame_h": 247.78,
    "output_y": 325.01,
    "output_h": 59.42,
    # id, heading, heading x, frame left/width, footer left/width, arrow center
    "panels": [
        ("operation", "Operation Level", 61.54, 27.0, 262.36, 21.84, 268.64, 146.5),
        ("inner-loop", "Inner Loop Level", 373.9, 351.65, 246.1, 351.2, 246.1, 479.6),
        ("nested-loop", "Nested Loop Level", 753.3, 664.05, 393.76, 662.93, 393.98, 857.4),
    ],
}
NODE_STYLES = {
    "fmul": ("multiply", "gold"),
    "fadd": ("add", "green"),
    "mem": ("memory", "rust"),
    "loop1": ("loop1", "blue"),
    "loop2": ("loop2", "orange"),
    "plain": ("white", "ink"),
}


def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return el(parent, "g", id=name)


def rect(g, x, y, w, h, radius=0, fill="white", stroke=None, sw=1, **attrs):
    return el(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=radius,
        fill=PALETTE.get(fill, fill),
        stroke=PALETTE.get(stroke, "none"),
        stroke_width=sw,
        **attrs,
    )


def activity_label(g, x, y, index):
    t = el(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS["annotation"],
        font_size=18.3,
        textLength=28.5,
        lengthAdjust="spacingAndGlyphs",
        transform=f"rotate(-18 {x} {y})",
    )
    t.text = "SA" + index


# Normalized source advances retain the spacing of the printed labels while
# allowing a local, editable font substitution. Units are fractions of an em.
ADVANCES = {
    "body": {
        " ": 0.226,
        "&": 0.682,
        "-": 0.304,
        ".": 0.2468,
        "A": 0.578,
        "C": 0.533,
        "F": 0.459,
        "G": 0.628,
        "I": 0.251,
        "L": 0.42,
        "M": 0.854,
        "N": 0.645,
        "O": 0.662,
        "P": 0.516,
        "S": 0.4432,
        "a": 0.479,
        "c": 0.4181,
        "d": 0.525,
        "e": 0.497,
        "f": 0.2947,
        "h": 0.525,
        "i": 0.229,
        "l": 0.229,
        "m": 0.7955,
        "n": 0.525,
        "o": 0.527,
        "p": 0.525,
        "r": 0.348,
        "t": 0.3299,
        "u": 0.525,
        "v": 0.4412,
        "w": 0.714,
        "y": 0.4587,
        "z": 0.372,
    },
    "code": {
        " ": 0.2552,
        "(": 0.323,
        ")": 0.323,
        "+": 0.666,
        "0": 0.509,
        ";": 0.2856,
        "<": 0.666,
        "=": 0.666,
        "N": 0.812,
        "[": 0.323,
        "]": 0.323,
        "f": 0.301,
        "i": 0.284,
        "j": 0.2647,
        "o": 0.541,
        "r": 0.354,
        "x": 0.52,
        "…": 1.0,
    },
    "title": {
        " ": 0.2131,
        "I": 0.266,
        "L": 0.422,
        "N": 0.658,
        "O": 0.676,
        "a": 0.4848,
        "d": 0.536,
        "e": 0.503,
        "i": 0.245,
        "n": 0.536,
        "o": 0.537,
        "p": 0.536,
        "r": 0.3427,
        "s": 0.392,
        "t": 0.3397,
        "v": 0.4621,
    },
}

# Optical bearing corrections for the replacement fonts, in ems.
BEARINGS = {
    "body": {
        ".": -0.01,
        "1": 0.015,
        "2": 0.015,
        "A": 0.005,
        "C": -0.005,
        "F": 0.03,
        "G": -0.01,
        "L": 0.02,
        "M": -0.02,
        "N": 0.005,
        "O": 0.01,
        "S": -0.025,
        "a": -0.02,
        "c": -0.01,
        "d": -0.02,
        "e": -0.02,
        "f": 0.005,
        "g": 0.015,
        "i": 0.01,
        "l": -0.005,
        "o": -0.005,
        "p": 0.015,
        "r": -0.01,
        "t": 0.015,
        "u": 0.005,
        "w": -0.005,
        "y": -0.015,
        "…": -0.025,
    },
    "title": {
        "I": 0.015,
        "L": 0.01,
        "N": 0.015,
        "O": 0.01,
        "a": -0.015,
        "d": -0.01,
        "e": -0.005,
        "l": -0.01,
        "n": 0.005,
        "o": 0.005,
        "p": 0.01,
        "r": 0.01,
        "s": -0.02,
        "t": 0.01,
        "v": -0.04,
    },
    "code": {
        "(": -0.005,
        ")": -0.01,
        "+": 0.045,
        "0": -0.005,
        ";": 0.01,
        "<": 0.03,
        "=": 0.015,
        "N": 0.025,
        "[": 0.01,
        "]": -0.06,
        "f": -0.02,
        "j": -0.005,
        "o": -0.005,
        "r": 0.015,
        "x": -0.01,
        "{": 0.03,
        "}": -0.035,
        "…": -0.05,
    },
}

TYPE_STYLES = {
    # Horizontal and vertical scale for each replacement typeface.
    "body": (0.8225, 0.8575),
    "title": (0.8495, 0.8655),
    "code": (1.105, 1),
}


def label(g, x, y, value, em, style="body", color="ink"):
    sx, sy = TYPE_STYLES[style]
    run = 0
    positions = []
    for char in value:
        origin = run + BEARINGS[style].get(char, 0)
        positions.append(f"{origin * em / sx:.3f}")
        run += ADVANCES[style].get(char, 0.5)
    t = el(
        g,
        "text",
        x=" ".join(positions),
        y=0,
        font_family=FONTS[style],
        font_weight="bold" if style == "title" else "normal",
        font_size=em,
        fill=PALETTE[color],
        transform=f"translate({x:g} {y:g}) scale({sx} {sy})",
    )
    t.text = value
    return t


def poly(g, points, color):
    return el(g, "polygon", points=" ".join(f"{x:g},{y:g}" for x, y in points), fill=PALETTE[color])


def line(g, x1, y1, x2, y2, width=2.4, color="ink", **attrs):
    el(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE[color], stroke_width=width, **attrs)


def arrow(g, start, end, width=2.4, head=10, half=5, color="ink", dashed=False):
    x, y = start
    u, v = end
    length = hypot(u - x, v - y)
    dx, dy = (u - x) / length, (v - y) / length
    bx, by = u - head * dx, v - head * dy
    line(g, x, y, bx + dx, by + dy, width, color, stroke_dasharray="3 2" if dashed else "none")
    poly(g, [(u, v), (bx - half * dy, by + half * dx), (bx + half * dy, by - half * dx)], color)


def node(g, x, y, r, kind, ry=None):
    fill, stroke = NODE_STYLES[kind]
    el(
        g,
        "ellipse",
        cx=x,
        cy=y,
        rx=r,
        ry=ry or r,
        fill=PALETTE[fill],
        stroke=PALETTE[stroke],
        stroke_width=2,
    )


def down(g, x, y, w, h, tip, color):
    poly(
        g,
        [
            (x - w / 4, y),
            (x + w / 4, y),
            (x + w / 4, y + h - tip),
            (x + w / 2, y + h - tip),
            (x, y + h),
            (x - w / 2, y + h - tip),
            (x - w / 4, y + h - tip),
        ],
        color,
    )


def power_transfer(g, x):
    t = group(g, f"power-transfer-{int(x)}")
    for offset, width in [(0, 1.8), (3.1, 3.1)]:
        rect(t, x + offset, 207.3, width, 21.8, fill="ink")
    poly(
        t,
        [
            (x + 7.6, 207.3),
            (x + 34, 207.3),
            (x + 34, 192.4),
            (x + 58.5, 218.2),
            (x + 34, 243.9),
            (x + 34, 229.1),
            (x + 7.6, 229.1),
        ],
        "ink",
    )
    label(t, x + (4.24 if x < 300 else 5.56), 170.53 if x < 300 else 171.42, "Pwr.", 22.872)


def features(g, name, x, y, apex, above=False):
    t = group(g, name)
    w, h = 105.61, 25.67
    edge = y + h if above else y
    for xx in (x, x + w):
        line(t, xx, edge, *apex, 0.45, "arrow", stroke_dasharray="1.3 1.3")
    rect(t, x, y, w, h, fill="gray", stroke="navy", sw=0.4)
    for offset in (42.5, 81.5):
        line(t, x + offset, y, x + offset, y + h, 0.5, "navy")
    label(t, x + 6.9, y + 18.6, "Pwr.", 17.266)
    label(t, x + 55.9, y + 17.0, "…" if name.startswith("operation") else "...", 17.266)
    label(t, x + 87.5, y + 16.9, "…", 17.266)


def operation(g):
    for cx, kind, w in [(70.1, "fmul", 43), (149.56, "fadd", 41.9), (234, "mem", 48)]:
        node(g, cx, 121.7, 21.8, kind, 22)
        label(g, cx - w / 2, 93.61, kind, 22.872)
    label(g, 179.9, 125.22, "…", 22.872, "code")
    for x in (69.55, 149.6, 235.8):
        down(g, x, 148.5, 14, 34.6, 6.8, "ink")
    for x, y, s in [
        (79.4, 169.1, "SA"),
        (159.4, 169.1, "SA"),
        (248.3, 163.565, "Size"),
        (248.3, 182.39, "SA"),
    ]:
        label(g, x, y, s, 19.733)
    t = group(g, "operation-calibration")
    rect(t, 36.6, 187.1, 241, 89.4, 15.6, "gray")
    for x, y, s in [
        (61.98, 211.76, "Pre-Characterization"),
        (149.22, 239.14, "&"),
        (97.87, 266.7, "Curve Fitting"),
    ]:
        label(t, x, y, s, 22.872)


def code_line(g, x, y, outer=False, highlight=False):
    var = "i" if outer else "j"
    statement = f"for ({var} = 0; {var} < N; {var}++){{"
    if highlight:
        label(g, x, y, "for", 22.872, "code", "green")
        label(g, x + 33.65, y, statement[4:], 22.872, "code")
    else:
        label(g, x, y, statement, 22.872, "code")


def loop_box(g, x, y, w, color, highlight=False):
    r, h = 11.3, 67.5
    # Start at the lower left tangent so the dashes align across the code.
    d = (
        f"M{x} {y + h - r} v{2 * r - h} a{r} {r} 0 0 1 {r} {-r} h{w - 2 * r} "
        f"a{r} {r} 0 0 1 {r} {r} v{h - 2 * r} a{r} {r} 0 0 1 {-r} {r} "
        f"h{2 * r - w} a{r} {r} 0 0 1 {-r} {-r} Z"
    )
    el(
        g,
        "path",
        d=d,
        fill="none",
        stroke=PALETTE[color],
        stroke_width=2.47,
        stroke_dasharray="9.85 7.36",
    )
    baseline = y + (27.9 if highlight else (24.25 if color == "blue" else 19.88))
    code_line(g, x + (5.96 if highlight else 9.1), baseline, highlight=highlight)
    label(
        g,
        x + (29.76 if highlight else 32.9),
        baseline + 27.58,
        "x[ i ] = … }" if highlight else "x[i] = … }",
        22.872,
        "code",
    )


def inner(g):
    loop_box(g, 361.44, 71.75, 227.16, "blue", True)
    t = group(g, "operation-dependencies")
    for start, end in [
        ((502.9, 166.6), (423, 164.2)),
        ((422.3, 175.1), (456.6, 211.55)),
        ((475.4, 204.5), (511.12, 175)),
        ((483.1, 224.1), (536.91, 218.3)),
        ((463.6, 230.1), (456.8, 267.3)),
    ]:
        arrow(t, start, end)
    activity_label(t, 400.2, 212.8, "₁")
    activity_label(t, 411.5, 249.7, "₂")
    features(t, "operation-power-vector", 480.18, 267.83, (550, 228))
    for x, y, kind in [
        (409.54, 168.94, "fadd"),
        (517.4, 162, "fadd"),
        (469.6, 217.7, "fmul"),
        (549.7, 224.34, "mem"),
        (450.59, 279.95, "mem"),
    ]:
        node(t, x, y, 14.2, kind, 14.4)


def nested(g):
    code_line(g, 672, 109.2, outer=True, highlight=True)
    for y, col in [(112.4, "blue"), (199.3, "red")]:
        loop_box(g, 686.8, y, 216.7 if col == "blue" else 219, col)
    label(g, 672.1, 274.34, "}", 22.872, "code")
    t = group(g, "nested-dependencies")
    arrow(t, (940, 150), (907, 131), 0.85, 10, 5, "arrow", True)
    arrow(t, (961, 219.2), (912, 219.2), 0.85, 10, 5, "arrow", True)
    features(t, "inner-loop-1-vector", 923.94, 87.77, (947.4, 155), True)
    features(t, "inner-loop-2-vector", 923.94, 248.55, (973, 227))
    arrow(t, (995, 145.7), (955, 146.9), 3.5)
    arrow(t, (955, 162), (972.7, 207.8), 3.5)
    arrow(t, (980.6, 210.7), (1005.3, 157.6), 3.5)
    for x, y, k in [(947.15, 155.38, "loop1"), (972.71, 219.29, "loop2"), (1005.4, 145.8, "plain")]:
        node(t, x, y, 12, k, 12.2)
    label(t, 920.14, 81.28, "Inner Loop 1", 22.872)
    label(t, 921.26, 296.76, "Inner Loop 2", 22.872)


def build():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    rect(svg, 0, 0, w, h)
    outputs = [
        [(56.36, 347.22, "Analytical Power"), (117.13, 375.46, "Model")],
        [(410.66, 347.22, "Inner GNN"), (393.86, 375.46, "Power Model")],
        [(709.79, 361.34, "Outer GNN Power Model")],
    ]
    for panel, draw, rows in zip(LAYOUT["panels"], (operation, inner, nested), outputs):
        key, title, title_x, x, pw, fx, fw, cx = panel
        g = group(svg, key)
        label(g, title_x, 40.90, title, 29.599, "title")
        rect(g, x, LAYOUT["frame_y"], pw, LAYOUT["frame_h"], 19.6, stroke="ink", sw=2)
        draw(g)
        t = group(g, key + "-model")
        rect(t, fx, LAYOUT["output_y"], fw, LAYOUT["output_h"], 9.8, "output", "navy", 2.47)
        down(t, cx, 303.26, 48.44, 24.44, 12.33, "arrow")
        for tx, ty, s in rows:
            label(t, tx, ty, s, 29.599)
    for x in (291.4, 604.0):
        power_transfer(svg, x)
    ET.indent(svg, space="  ")
    return ET.ElementTree(svg)


if __name__ == "__main__":
    build().write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
