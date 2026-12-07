"""Rebuild the COOL overview with native SVG geometry. Run with python3 draw.py."""

from math import sin, cos, pi, sqrt
from pathlib import Path
from typing import NamedTuple
import random
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000",
    "paper": "#ffffff",
    "ochre": "#b4a26e",
    "green": "#528235",
    "navy": "#163d63",
    "blue": "#456c90",
    "material": "#eef4eb",
    "geometry": "#e3ecdf",
    "leaf": "#314a20",
    "feature": "#edf3f8",
    "row": "#d9e3ee",
    "module": "#f8f8f8",
    "dash": "#a5a6a5",
    "loss": "#faf5e6",
    "rust": "#c04f15",
    "metal": "#ad8874",
    "substrate": "#9ec384",
    "silicon": "#d8d9d8",
    "layer": "#c8be93",
    "cream": "#f9ecb8",
    "down": "#4e94d9",
    "up": "#ffaeae",
    "wire": "#adadad",
    "die": "#f4d5c1",
    "solder": "#e6b9a2",
    "hidden": "#f1f2f1",
    "output": "#c2f0c7",
    "package": "#6e78ac",
    "copper": "#fb8044",
    "edge": "#042333",
    "film": "#d6a276",
    "roll": "#7c4401",
}
FONTS = {
    "serif": "Liberation Serif",
    "roman": "Nimbus Roman",
    "dejavu_serif": "DejaVu Serif",
    "liberation_sans": "Liberation Sans",
    "sans": "Lato",
    "mono": "Liberation Mono",
    "math": "DejaVu Math TeX Gyre",
    "symbol": "DejaVu Sans",
    "inter": "Inter",
}
LAYOUT = {
    "size": (2035, 642),
    "dataset": (22, 85.7, 317, 534),
    "preprocessing": (370.4, 85.7, 364.2, 534),
    "encoding": (747.6, 85.7, 305.2, 534),
    "transformer": (1134.4, 86.6, 302.7, 336.8),
    "regression": (1463.5, 85.8, 226.8, 336.8),
    "prediction": (1754.5, 136, 256, 240.2),
    "objective": (1104.6, 520.6, 908.3, 98.3),
}
FEATURES = ["Material Properties", "Geometrical ID", "Tri-channel Power", "Boundary Condition"]
STAGES = [
    (1154, 170, 176, 34),
    (1184, 189, 139, 34),
    (1214.1, 205.6, 104.7, 33),
    (1243.5, 221.1, 73.6, 34),
    (1273.6, 221.1, 73.6, 34),
    (1303.4, 205.6, 104.7, 33),
    (1333.4, 188.7, 138.6, 34),
    (1363.2, 169.9, 176.1, 34),
]


class PrintedRun(NamedTuple):
    """Typesetting measurements. Origins use thousandths of an em."""
    family: str
    weight: str
    size_ratio: float
    em_to_width: float
    baseline_shift: float
    origins: tuple[int, ...]


# Measured advances of the printed labels, expressed independently of panel
# coordinates. The caller controls the baseline, nominal size and final width.
# New labels are laid out by the font's own kerning tables.
PRINTED_LABELS = {
    'COOL': PrintedRun('sans', '900', 1.03135, 0.358165, 0.01567, (3, 678, 1487, 2300)),
    'Framework': PrintedRun('inter', 'bold', 1.00000, 0.179230, 0.00000, (-19, 554, 967, 1615, 2514, 3093, 3939, 4560, 5004)),
    'Sec 4.2:': PrintedRun('symbol', '900', 0.96429, 0.234988, 0.00000, (-29, 676, 1352, 1879, 2193, 2870, 3263, 3927)),
    'Preprocessing': PrintedRun('inter', 'bold', 0.96678, 0.140323, 0.00000, (20, 677, 1129, 1705, 2383, 2816, 3454, 3960, 4521, 5027, 5553, 5871, 6508)),
    'Feature': PrintedRun('inter', 'bold', 0.96610, 0.247676, 0.00000, (41, 610, 1231, 1926, 2324, 3011, 3463)),
    'Representation': PrintedRun('inter', 'bold', 0.93355, 0.132874, 0.00000, (0, 656, 1229, 1866, 2282, 2820, 3331, 3909, 4555, 4939, 5585, 5987, 6272, 6873)),
    'Sec 4.3:': PrintedRun('symbol', '900', 0.96429, 0.234979, 0.00000, (-28, 681, 1363, 1879, 2210, 2894, 3282, 3959)),
    'Network': PrintedRun('inter', 'bold', 1.00000, 0.225169, 0.00000, (40, 794, 1422, 1842, 2745, 3396, 3880)),
    'Architecture': PrintedRun('liberation_sans', 'bold', 0.95017, 0.169611, 0.00000, (4, 676, 1100, 1595, 2196, 2506, 2886, 3451, 3937, 4326, 4935, 5378)),
    'Advanced IC Packaging': PrintedRun('roman', 'bold', 0.98175, 0.091043, 0.00000, (31, 780, 1376, 1903, 2440, 3046, 3499, 3972, 4547, 4804, 5209, 5994, 6246, 6926, 7458, 7936, 8502, 9049, 9595, 9886, 10467)),
    'Point Cloud Dataset': PrintedRun('roman', 'bold', 0.96310, 0.109062, 0.00000, (10, 674, 1219, 1511, 2126, 2426, 2692, 3480, 3767, 4312, 4937, 5473, 5765, 6524, 7084, 7416, 7971, 8388, 8849)),
    'Material Segmentation': PrintedRun('roman', 'bold', 0.98182, 0.095880, 0.00000, (25, 1016, 1570, 1898, 2364, 2829, 3114, 3652, 3959, 4241, 4839, 5285, 5848, 6721, 7176, 7784, 8113, 8666, 9004, 9289, 9843)),
    'Geometric Segmentation': PrintedRun('roman', 'bold', 0.98182, 0.088837, 0.00000, (26, 820, 1291, 1830, 2722, 3178, 3522, 3967, 4271, 4785, 5066, 5664, 6110, 6673, 7547, 8002, 8610, 8939, 9493, 9831, 10116, 10669)),
    'Si': PrintedRun('mono', 'bold', 1.09494, 0.785439, 0.00000, (-42, 621)),
    'SnAgCu': PrintedRun('mono', 'normal', 1.03165, 0.295294, 0.00000, (74, 609, 1080, 1592, 2123, 2609)),
    'EMC': PrintedRun('mono', 'bold', 1.03165, 0.557126, 0.03165, (-52, 556, 1155)),
    'Polyimide': PrintedRun('mono', 'normal', 0.96835, 0.196898, 0.00000, (29, 619, 1127, 1727, 2259, 2857, 3406, 3907, 4489)),
    'Die': PrintedRun('roman', 'bold', 0.97778, 0.692503, 0.00000, (-11, 757, 1025)),
    'Interposer': PrintedRun('roman', 'bold', 1.00000, 0.208935, 0.00000, (22, 452, 1027, 1380, 1853, 2319, 2912, 3438, 3869, 4342)),
    'C4 Bump': PrintedRun('roman', 'bold', 0.97778, 0.244853, 0.00000, (22, 724, 1222, 1537, 2210, 2726, 3529)),
    'with underfill': PrintedRun('roman', 'bold', 1.00000, 0.160351, 0.02222, (49, 822, 1102, 1464, 2010, 2345, 2911, 3477, 4048, 4519, 5011, 5344, 5630, 5916)),
    '(X,Y,Z)': PrintedRun('roman', 'bold', 1.02212, 0.304831, 0.00000, (-1, 326, 1055, 1293, 2023, 2265, 2901)),
    '[feature vectors]': PrintedRun('roman', 'bold', 1.06356, 0.133692, 0.02119, (39, 397, 707, 1183, 1729, 2080, 2676, 3109, 3607, 3893, 4429, 4906, 5365, 5728, 6269, 6702, 7065)),
    'Material Properties': PrintedRun('roman', 'bold', 1.00000, 0.111717, 0.00000, (33, 1044, 1549, 1935, 2385, 2830, 3151, 3678, 3959, 4286, 4906, 5367, 5894, 6497, 6970, 7393, 7762, 8061, 8539)),
    'Geometrical ID': PrintedRun('roman', 'bold', 0.94048, 0.150363, -0.01984, (24, 779, 1231, 1729, 2545, 3002, 3360, 3761, 4043, 4495, 4993, 5287, 5588, 5962)),
    'Tri-channel Power': PrintedRun('roman', 'bold', 1.00000, 0.116987, 0.00000, (13, 709, 1150, 1449, 1815, 2294, 2872, 3412, 3995, 4599, 5057, 5384, 5683, 6304, 6844, 7600, 8069)),
    'Boundary Condition': PrintedRun('roman', 'bold', 1.02110, 0.106502, 0.00000, (28, 736, 1261, 1862, 2446, 3052, 3566, 4009, 4562, 4864, 5648, 6167, 6773, 7340, 7643, 7989, 8309, 8850)),
    'Transition': PrintedRun('roman', 'bold', 0.98141, 0.209048, 0.00000, (12, 655, 1122, 1689, 2288, 2719, 2996, 3362, 3655, 4202)),
    'Down': PrintedRun('roman', 'bold', 1.00000, 0.376355, 0.00000, (26, 802, 1350, 2115)),
    'Up': PrintedRun('roman', 'bold', 0.98141, 0.783226, 0.00000, (5, 732)),
    'Point Transformer': PrintedRun('symbol', '900', 1.00000, 0.097130, 0.00000, (-27, 711, 1414, 1777, 2512, 2955, 3247, 3955, 4443, 5125, 5846, 6421, 6843, 7546, 8070, 9143, 9785)),
    'Regression Head': PrintedRun('symbol', 'bold', 0.96774, 0.105026, 0.00000, (-5, 766, 1445, 2124, 2639, 3290, 3866, 4430, 4822, 5542, 6268, 6584, 7437, 8137, 8817)),
    'Output': PrintedRun('symbol', '900', 1.01786, 0.253444, 0.00000, (47, 890, 1604, 2067, 2808, 3501)),
    'One of the Chiplets': PrintedRun('roman', 'bold', 0.97959, 0.113941, 0.00000, (55, 861, 1463, 1891, 2195, 2743, 3044, 3319, 3706, 4281, 4728, 5030, 5792, 6373, 6674, 7277, 7551, 8008, 8368)),
    'Predicted Thermal': PrintedRun('roman', 'bold', 0.98155, 0.116198, 0.00000, (14, 671, 1129, 1603, 2205, 2491, 2950, 3300, 3774, 4376, 4638, 5363, 5965, 6414, 6902, 7781, 8323)),
    'total': PrintedRun('serif', 'bold', 1.04386, 0.475533, 0.02193, (11, 384, 894, 1247, 1782)),
    'data': PrintedRun('serif', 'bold', 1.00000, 0.490458, 0.00000, (47, 604, 1146, 1528)),
    'BC': PrintedRun('roman', 'bold', 1.02222, 0.749597, 0.02222, (-36, 665)),
    'phys': PrintedRun('roman', 'bold', 1.06667, 0.497625, 0.02222, (7, 526, 1159, 1669)),
    'Rob': PrintedRun('serif', 'bold', 1.00000, 0.564455, 0.00000, (5, 688, 1261)),
    'Neu': PrintedRun('serif', 'bold', 1.00000, 0.546401, 0.00000, (-53, 727, 1272)),
    'Loss Function': PrintedRun('roman', 'bold', 0.98141, 0.156063, 0.00000, (16, 735, 1263, 1674, 2067, 2329, 3014, 3595, 4197, 4672, 5009, 5292, 5845)),
    '(only during training)': PrintedRun('roman', 'bold', 1.00000, 0.100693, 0.00000, (17, 351, 908, 1503, 1799, 2306, 2597, 3198, 3775, 4262, 4533, 5135, 5646, 5913, 6258, 6716, 7277, 7568, 8164, 8454, 9036, 9593)),
}


def color(v):
    return PALETTE.get(v, v)


def el(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None}
    )


def group(p, name, **kw):
    return el(p, "g", id=name, **kw)


def rect(p, x, y, w, h, fill, stroke=None, sw=1, r=0, **kw):
    return el(
        p,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        fill=color(fill),
        stroke=color(stroke),
        stroke_width=sw,
        **kw,
    )


def path(p, d, fill="none", stroke="ink", sw=1, **kw):
    return el(p, "path", d=d, fill=color(fill), stroke=color(stroke), stroke_width=sw, **kw)


def points(p, pts, fill, stroke=None, sw=1, **kw):
    return el(
        p,
        "polygon",
        points=" ".join(f"{x:.2f},{y:.2f}" for x, y in pts),
        fill=color(fill),
        stroke=color(stroke),
        stroke_width=sw,
        **kw,
    )


def ellipse(p, x, y, rx, ry, fill, stroke=None, sw=1, **kw):
    return el(
        p,
        "ellipse",
        cx=round(x, 2),
        cy=round(y, 2),
        rx=round(rx, 2),
        ry=round(ry, 2),
        fill=color(fill),
        stroke=color(stroke),
        stroke_width=sw,
        **kw,
    )


def text(
    p,
    x,
    y,
    s,
    size=26,
    w=None,
    font="serif",
    anchor="middle",
    fill="ink",
    weight="bold",
    italic=False,
    **kw,
):
    run = PRINTED_LABELS.get(s)
    if run and w is not None:
        origin = x - w / 2 if anchor == "middle" else x
        y += size * run.baseline_shift
        size *= run.size_ratio
        scale_x = w * run.em_to_width / size
        kw["transform"] = f"translate({origin:.3f} {y:.3f}) scale({scale_x:.6f} 1)"
        x = " ".join(f"{v * size / 1000:.3f}" for v in run.origins)
        y, w, anchor, font, weight = 0, None, "start", run.family, run.weight
    t = el(
        p,
        "text",
        x=x,
        y=y,
        font_family=FONTS[font],
        font_size=size,
        font_weight=weight,
        font_style="italic" if italic else None,
        text_anchor=anchor,
        fill=color(fill),
        textLength=w,
        lengthAdjust="spacingAndGlyphs" if w else None,
        **kw,
    )
    t.text = s
    return t


def panel(p, key, outline, fill="none", r=18):
    x, y, w, h = LAYOUT[key]
    rect(p, x, y, w, h, fill, r=r)
    # Each side has its own dash origin where the rounded corner ends.
    phases = {
        "dataset": (3.3, 6.2, 13.3, 16.4),
        "preprocessing": (4.9, 6.9, 13.4, 15.4),
        "encoding": (2.9, 17.5, 1.2, 15.9),
        "transformer": (5, 15.9, 13.6, 0.9),
        "regression": (2.2, 10.8, 10.4, 18.2),
        "objective": (7.4, 15.3, 17.4, 1.5),
    }
    sides = [
        f"M{x + r} {y} H{x + w - r} a{r} {r} 0 0 1 {r} {r}",
        f"M{x + w} {y + r} V{y + h - r} a{r} {r} 0 0 1 {-r} {r}",
        f"M{x + w - r} {y + h} H{x + r} a{r} {r} 0 0 1 {-r} {-r}",
        f"M{x} {y + h - r} V{y + r} a{r} {r} 0 0 1 {r} {-r}",
    ]
    for side, phase in zip(sides, phases[key]):
        path(p, side, stroke=outline, sw=3.35, stroke_dasharray="13.52 10.14", stroke_dashoffset=phase)


def arrow(p, x1, y1, x2, y2, width=2, head=10, spread=5, fill="ink"):
    dx, dy = x2 - x1, y2 - y1
    n = sqrt(dx * dx + dy * dy)
    u, v = dx / n, dy / n
    bx, by = x2 - head * u, y2 - head * v
    path(p, f"M{x1} {y1} L{bx + u} {by + v}", stroke=fill, sw=width, stroke_linecap="round")
    points(p, [(x2, y2), (bx - v * spread, by + u * spread), (bx + v * spread, by - u * spread)], fill)


def brace(p, x, y, w):
    m = x + w / 2 + (-2 if x < 500 else 1.2)
    path(
        p, f"M{x} {y} q2 -18 29 -18 H{m - 28} q23 0 28 -17 q3 17 27 17 H{x + w - 29} q27 0 29 18", sw=3.3
    )


def defs(svg):
    d = el(svg, "defs")
    flow = el(d, "linearGradient", id="flow")
    for offset, c in [(0, "#edf6fb"), (1, "#8ab8e5")]:
        el(flow, "stop", offset=offset, stop_color=c)
    rim = el(d, "radialGradient", id="rim")
    for offset, alpha in [(0, 0.90), (0.62, 0.53), (1, 0)]:
        el(rim, "stop", offset=offset, stop_color="white", stop_opacity=alpha)
    for name, sigma in [
        ("point-softness", 0.8),
        ("icon-softness", 0.48),
        ("axis-shadow", 2.6),
        ("field-softness", 1.3),
    ]:
        f = el(d, "filter", id=name, x="-20%", y="-20%", width="140%", height="140%")
        el(f, "feGaussianBlur", stdDeviation=sigma)
    clip = el(d, "clipPath", id="chip-outline")
    points(clip, [(1764, 268), (1883, 197), (2004, 268), (2004, 277), (1883, 356), (1764, 277)], "ink")


def headings(svg):
    p = group(svg, "section-headings")
    for dx, dy, c in [(2, 2, "#b7b7b7"), (1, 1, "#999999"), (0, 0, "ink")]:
        text(p, 29.5 + dx, 48.5 + dy, "COOL", 31.9, 82.8, "sans", "start", c, "900", True)
        text(p, 129.5 + dx, 48.5 + dy, "Framework", 32.5, 176.2, "inter", "start", c, "bold", True)
    for x, s, w, size, slant in [
        (387, "Sec 4.2:", 103.8, 28, False),
        (499.5, "Preprocessing", 190, 30.1, True),
        (697, "&", 21, 29.5, True),
        (723.5, "Feature", 104, 29.5, True),
        (835, "Representation", 208.2, 30.1, True),
        (1212.5, "Sec 4.3:", 103, 28, False),
        (1324, "Network", 115.8, 28.6, True),
        (1446, "Architecture", 166.8, 30.1, True),
    ]:
        text(p, x, 43 if slant else 42.5, s, size, w, "sans", "start", weight="900", italic=slant)
    brace(p, 370, 87, 683)
    brace(p, 1134.5, 86, 556)


def package_input(svg):
    p = group(svg, "packaging-dataset")
    panel(p, "dataset", "ochre")
    g = group(p, "solid-assembly", filter="url(#icon-softness)")
    # Orthographic front view of the heat sink and laminated package.
    d = "M57.5 238 V224 H70 V102"
    for i in range(5):
        x = 70 + 48.55 * i
        d += f" H{x + 24.6} V223"
        if i < 4:
            d += f" H{x + 48.55} V102"
    path(g, d + " H302 V238 Z", "metal", "#827268", 1.2)
    for i in range(5):
        x = 70 + 48.55*i
        points(g,[(x+24.5,102),(x+26.7,103.7),(x+26.7,222.5),(x+24.5,222.5)],"#71645d")

    for x, y, w, h, c in [
        (57.5, 238.5, 244.5, 4, "silicon"),
        (106, 243, 147, 4, "#dd9694"),
        (106, 247, 147, 4, "#ce956d"),
        (82, 251.5, 195, 6, "film"),
        (82, 258, 195, 5, "#858380"),
        (57.5, 265, 244.5, 11, "substrate"),
    ]:
        rect(g, x, y, w, h, c, "#938d86", 0.95)
    for x, y, w in [(106, 246, 147), (106, 250, 147), (82, 257, 195), (82, 262, 195)]:
        path(g, f"M{x} {y} h{w}", stroke="#726257", sw=1)
    for x in range(83, 277, 10):
        rect(g, x, 263, 5.7, 2.5, "#dcb46b")
    for y in [289.7, 298.5]:
        rect(p, 63, y, 235, 4.4, "silicon")
    points(p, [(63, 307.8), (298, 307.8), (298, 311.2), (180, 324), (63, 311.4)], "silicon")
    # Regular point lattices on extruded fins, with a small depth-dependent perspective.
    rng = random.Random(312)
    cloud = group(p, "sampled-assembly", filter="url(#point-softness)")

    def surface(x0, y0, w, h, depth, c, step=3.2):
        # Interior samples project onto overlapping depth slices. The central
        # fin is viewed head on, preserving the vertical sampling columns.
        for k in range(depth):
            t = k / (depth - 1)
            d = []
            for j in range(int(h / step) + 1):
                for i in range(int(w / step) + 1):
                    x = x0 + w * i / max(1, int(w / step))
                    x += (180 - x) * (0.087 if h > 100 else 0.013) * t + rng.uniform(-0.6, 0.6)
                    y = y0 + j * step + depth * t + rng.uniform(-0.48, 0.48)
                    d.append(f"M{x:.1f},{y:.1f}h.15")
            path(
                cloud,
                "".join(d),
                stroke=c,
                sw=2.65,
                stroke_linecap="round",
                opacity=(0.30 if 160 < x0 < 175 else 0.47),
            )

    for fin in range(5):
        x0 = 71.4 + 48.6 * fin
        for depth_index in range(12):
            t=depth_index/11
            samples=[]
            for row in range(32):
                for column in range(7):
                    x=x0+4.05*column
                    x+= (180.5-x)*.087*t
                    y=335.7+row*3.98+t*23
                    samples.append(f"M{x:.2f},{y:.2f}h.12")
            path(cloud,"".join(samples),stroke="metal",sw=2.35,
                 stroke_linecap="round",opacity=.66)
    for x, y, w, h, depth, c in [
        (57, 469, 245, 7, 11, "metal"),
        (57, 485.2, 245, 2, 7, "silicon"),
        (106, 491, 146, 1, 6, "#e49c91"),
        (106, 495, 146, 2, 7, "#f1ac83"),
        (82, 501, 195, 2, 6, "#eea981"),
        (82, 507, 195, 1, 5, "#b7a7a0"),
        (82, 512, 195, 1, 6, "#dbce89"),
        (57, 515.5, 245, 4, 11, "substrate"),
    ]:
        surface(x, y, w, h, depth, c, 2.2)
    text(p, 180.5, 568, "Advanced IC Packaging", 27.4, 278.8)
    text(p, 180.5, 600, "Point Cloud Dataset", 27.1, 231.2)


def badge(p, x, y, rx, ry, s):
    ellipse(p, x, y, rx, ry, "paper", "edge", 2.3)
    text(
        p,
        x,
        y + 5,
        s,
        15.8,
        min(rx * 1.75, len(s) * 9.1),
        "mono",
        weight="bold" if len(s) <= 3 else "normal",
    )


def materials(p):
    g = group(p, "material-icons", stroke_linejoin="round")
    path(
        g,
        "M400.5 170 L447 157 L454 161 L454 190 L472 195 L472 203 L430 219 L400.5 207Z",
        "#f5d58d",
        "ink",
        2.5,
    )
    path(g, "M407 173 L451 160 L451 188 L407 203Z", "copper", "ink", 2)
    path(g, "M408 202 L449 187 L472 195 L430 211Z", "#f9c087", "ink", 2)
    path(g, "M430 211 L472 195 V203 L430 219Z", "copper", "ink", 2)
    for d in [
        "M411 174 q7 5 3 8 l5 3",
        "M422 169 q-1 9 7 8 q3 0 4 8",
        "M438 164 q-1 6 5 10 l1 7",
        "M409 195 q4 -7 10 -4 l6 2",
        "M437 210 l4 5 M452 204 l4 4",
    ]:
        path(g, d, sw=2.3)
    # Each silicon grain has a light fracture face and short interior fissures.
    grain_group = group(g, "silicon-crystals", filter="url(#icon-softness)")
    # Coordinates of fracture faces relative to each crystal centre.
    crystals = [
        (555,207,[(-14,-6),(-7,-14),(6,-13),(22,-3),(18,9),(7,17),(-7,16),(-15,8)]),
        (548,181,[(-12,-7),(-11,-13),(1,-17),(14,-9),(15,1),(10,10),(-3,14),(-12,6)]),
        (523,175,[(-13,-2),(-1,-14),(10,-11),(13,0),(5,12),(-13,11)]),
        (534,187,[(-11,-4),(-5,-16),(1,-15),(12,-3),(8,9),(-1,15),(-13,8)]),
        (518,210,[(-18,-5),(-7,-12),(8,-11),(18,-4),(15,9),(1,13),(-10,8)]),
        (513,195,[(-14,-7),(-7,-11),(2,-11),(9,-15),(16,-5),(15,6),(6,10),(-10,9),(-14,2)]),
        (519,211,[(-18,0),(-11,-8),(-1,-7),(8,-10),(19,-6),(18,5),(12,9),(1,7),(-10,7)]),
        (551,205,[(-14,-3),(-4,-9),(-7,-13),(1,-15),(8,-15),(17,-5),(13,5),(2,17),(-7,15),(-13,7)]),
    ]
    rng=random.Random(78)
    for index,(x,y,face) in enumerate(crystals):
        points(grain_group, [(x+dx,y+dy) for dx,dy in face], "paper", "ink", 2.5)
        if index in (0,1,3,7):
            path(grain_group,f"M{x+2} {y-7} l5 6 -3 6 -6 3",sw=2.5)
        for dx,dy in ([(-6,-1),(1,3),(6,-3)] if index in (2,5,6) else [(-5,1)]):
            path(grain_group,f"M{x+dx} {y+dy} l3.8 {rng.uniform(-1.4,1.4):.2f}",sw=2.45)
    rect(g, 605, 170, 52, 48, "#9c9e98")
    for y in (165.5, 211.5):
        rect(g, 601.5, y, 59, 10.7, "ink", r=5.5)
    rect(g, 618, 183, 27, 22, "ink", r=9)
    ellipse(g, 631, 194, 15.5, 9, "ink")
    path(g, "M398 279 l12 -18 24 20 -21 13Z", "#888a83", "ink", 2.1)
    path(g, "M403 279 l9 -13 18 13 -17 9Z", "#fff9c2", "ink", 1.6)
    points(g, [(412, 266), (430, 279), (404, 279)], "paper", "ink", 1)
    rect(g, 402, 308, 63, 7, "#91999b", "ink", 2)
    rect(g, 406, 309, 54, 2.6, "#e3c789", "ink", 0.7)
    for x, y in [(434, 296), (434, 309)]:
        path(g, f"M{x} {y - 9} q-8 10 -1 10 q8 0 1 -10Z", "#d0b979", "ink", 1.8)
    path(g, "M516 281 Q552 280 572.5 267 V315 Q543 328 516 325Z", "film", None)
    rect(g, 502.5, 264.5, 27, 60, "roll", r=9)
    ellipse(g, 516, 317, 5.6, 3.7, "#4d2800")
    for b in [
        (458.5, 160.5, 14.2, 14.5, "Cu"),
        (562, 159.5, 15, 14.5, "Si"),
        (671.5, 161.6, 30, 14.2, "SnAgCu"),
        (457.5, 259.5, 18.3, 11.6, "EMC"),
        (564.5, 259.5, 40.5, 11.5, "Polyimide"),
    ]:
        badge(g, *b)
    for x in (630, 639, 648):
        ellipse(g, x, 296, 2.2, 2.35, "ink")


def slab(p, x, y, w, dx, dy, c, thickness=0):
    pts = [(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)]
    if thickness:
        points(p, [(x, y), (x + w, y), (x + w, y + thickness), (x, y + thickness)], c, "ink", 1)
        points(
            p,
            [(x + w, y), (x + w + dx, y - dy), (x + w + dx, y - dy + thickness), (x + w, y + thickness)],
            c,
            "ink",
            1,
        )
    points(p, pts, c, "ink", 1.2)


def geometry(p):
    g = group(p, "structural-layers", stroke_linejoin="round")
    for y, c in [(516, "package"), (502, "package"), (480, "#ffb056")]:
        pts = (
            [(389, y), (425, y - 15), (463, y), (444, y + 8), (425, y + 1), (407, y + 8)]
            if c != "package"
            else [(389, y), (425, y - 15), (463, y), (425, y + 15)]
        )
        points(g, pts, c, "#323232", 2)
        if c == "package":
            points(g, [(398, y), (425, y - 10), (452, y), (425, y + 11)], c, "#424761", 1)
        else:
            points(g, [(389, y), (409, y - 8), (425, y), (407, y + 8)], "#ffda65", "#464646", 1)
            points(g, [(425, y), (442, y - 7), (463, y), (444, y + 8)], "#ee566a", "#464646", 1)
    path(g, "M486 411.5 L475 412 V583 H486 M463 497 H475", sw=3.5)
    for i in range(8):
        ellipse(g, 496 + 7.2 * i, 429.7, 2.7, 2.6, "solder", "#666666", 0.45)
    slab(g, 492, 425.5, 58, 32.8, 33, "die", 4.5)
    slab(g, 478.5, 475.7, 60.7, 34.5, 34, "#ebebeb", 6.6)
    for i in range(7):
        for j in range(4):
            ellipse(g, 500 + i * 7.6 + j * 7.5, 421.8 - j * 7.5, 2.6, 2, "#eac5b1", "#cb9f95", 0.3)
    for i in range(14):
        for j in range(8):
            rect(g, 492.3 + i * 2.94 + j * 2.95, 471.2 - j * 3.46, 2.7, 4.6, "#cfc8c2")
    slab(g, 493, 514, 60, 16.5, 16.3, "up", 1.6)
    points(g, [(484, 572), (556, 572), (592.5, 535.5), (592.5, 531.5), (521, 531.5), (484, 567)], "#ded9b9")
    for i in range(12):
        for j in range(7):
            ellipse(g, 494.2 + i * 5.45 + j * 4.05, 564.1 - j * 4.73, 1.83, 1.5, "#b7aab4", "#555555", 0.6)
    for x, y, s, w in [
        (650, 416.5, "Die", 31),
        (649.7, 464, "Interposer", 100),
        (650, 510.5, "TIM", 45),
        (650, 550, "C4 Bump", 91),
        (650, 570, "with underfill", 131),
    ]:
        text(g, x, y, s, 22.5, w)
    for x in (576, 585, 594):
        ellipse(g, x, 593.5, 2.2, 2.35, "ink")


def segmentation(svg):
    p = group(svg, "segmentation")
    panel(p, "preprocessing", "green")
    rect(p, 385, 89.7, 340, 244.5, "material", r=22)
    rect(p, 382.1, 348.3, 340.5, 255.6, "geometry", r=22)
    for y, s, w in [(122.7, "Material Segmentation", 266), (377.6, "Geometric Segmentation", 287)]:
        text(p, 429, y, s, 27.5, w, anchor="start", fill="leaf")
    for y, n in [(114, "1"), (369, "2")]:
        circled(p, 408.5, y, n, 12.2, "leaf")
    materials(p)
    geometry(p)
    for d, pts in [
        ("M339 330 C377 310 349 243 375 222", [(384.5, 213), (377, 233), (366, 225)]),
        ("M339 330 C376 351 348 433 374 463", [(383, 476), (365, 462), (375, 454)]),
    ]:
        path(p, d, sw=3.4)
        points(p, pts, "ink")


def circled(p, x, y, n, r, c="ink"):
    ellipse(p, x, y, r, r, "none", c, 1.7)
    text(p, x, y + r * 0.74, n, r * 1.93, font="serif" if n == "1" else "sans", fill=c, weight="normal")


def encoding(svg):
    points(
        svg,
        [(1045, 181), (1076, 181), (1076, 121), (1132, 283), (1076, 446), (1076, 387), (1045, 387)],
        "url(#flow)",
    )
    p = group(svg, "point-feature-encoding")
    panel(p, "encoding", "blue")
    rect(p, 762.4, 282.6, 282.9, 323, "feature", r=26)
    # An oblique projection of a colored point lattice.
    q = group(p, "spatial-coordinates")
    # Projected sample coordinates in the local frame of the XYZ triad.
    # Each depth band carries one material-property color.
    samples = [
        ("#eae735", [(17.7, -53.7), (0.3, -49.7), (4.7, -45.3), (9.7, -46.0), (13.3, -45.7), (17.7, -45.7), (29.0, -32.0), (26.7, -26.7)]),
        ("#addb43", [(-26.0, -47.3), (-16.7, -40.0), (10.0, -41.0), (35.3, -42.3), (49.7, -46.3)]),
        ("#72cf6e", [(-12.3, -39.0), (18.0, -45.0), (9.0, -35.0), (28.7, -34.3), (36.3, -36.0), (53.7, -33.3), (42.3, -24.0), (15.7, -29.3), (30.0, -28.7), (-3.0, -30.0), (-4.0, -18.0), (2.7, -15.0)]),
        ("#42b38a", [(-21.0, -28.7), (-0.3, -40.7), (-2.3, -24.7), (19.0, -23.7), (26.3, -19.0), (44.7, -15.3), (59.0, -15.3), (26.7, -10.7), (36.3, -7.0), (-28.7, 0.7), (-5.0, -2.0), (-0.7, -7.0), (24.0, -3.3), (-45.3, -6.3), (0.0, 4.0), (-0.3, 10.7)]),
        ("#2b9096", [(-46.0, -15.3), (-51.3, 3.3), (8.0, -25.0), (4.7, -19.7), (18.7, -17.0), (13.7, -8.0), (13.3, -4.0), (35.7, -1.7), (59.3, 3.0), (70.3, 6.0), (64.3, 13.7), (28.3, 3.3), (21.7, 11.0), (-0.3, -13.3), (-4.3, -13.7), (26.7, 7.7), (-22.7, 6.0)]),
        ("#3b6585", [(36.3, -18.3), (51.7, -6.7), (-33.3, 13.0), (-27.0, 13.7), (64.3, 15.7), (17.7, 9.0), (22.3, 15.0), (7.3, 13.0), (-1.0, 12.0), (29.0, 7.3), (38.0, 14.7), (-20.0, 28.3)]),
        ("#4b477f", [(-3.0, 18.3), (2.7, 21.3), (6.0, 15.7), (10.0, 17.3), (12.7, 19.0), (16.0, 20.0), (18.3, 22.0), (23.0, 19.0), (25.3, 23.0), (38.7, 17.3), (39.3, 8.0), (-17.0, 30.0), (-14.0, 25.3), (-4.3, 32.3), (10.3, 36.7), (16.3, 43.7), (-10.3, 47.0)]),
        ("#5f3977", [(10.7, 24.7), (23.7, 24.0), (26.3, 30.7), (18.3, 37.7), (1.7, 44.3)]),
    ]
    for x, y in [(890, 104), (831, 219), (962, 219)]:
        shadow = el(q, "g", filter="url(#axis-shadow)")
        arrow(shadow, 894, 191, x + 4, y + 5, 6, 15, 8, "#aaaaaa")
        arrow(q, 890, 187, x, y, 5.1, 15, 7.5)
    dots = group(q, "colored-points", filter="url(#point-softness)")
    for shade, coordinates in samples:
        for dx, dy in coordinates:
            ellipse(dots, 890+dx, 187+dy, 2.7, 3.35, shade, opacity=.85)
    for x, y, s in [(861, 117, "Z"), (813, 238, "X"), (978, 238, "Y")]:
        text(q, x, y, s, 20.5, font="sans", weight="900")
    ellipse(q, 877, 233, 11.7, 11.7, "none", "ink", 2.5, stroke_dasharray="2 3")
    path(q, "M877 246 V282", sw=2)
    points(q, [(870, 270), (877, 278), (884, 270), (877, 292)], "ink")
    text(q, 922.5, 260, "(X,Y,Z)", 22.6, 78)
    text(p, 902.5, 317.5, "[feature vectors]", 23.6, 172.8)
    for d in [
        "M725 212 H766.8 V401.5 H808 V388",
        "M722 476 H766 V419 H844.7 V388",
        "M902 402 H884.5 V389",
        "M902 402 H961.4 V389",
    ]:
        path(p, d, stroke="wire", sw=4)
    for x in [808, 844.7, 884.5, 961.4]:
        points(p, [(x, 380), (x - 4.7, 390.5), (x + 4.7, 390.5)], "wire")
    for x, w, c in [
        (790.7, 37, "paper"),
        (827.8, 37.7, "#dceaf7"),
        (865.5, 111.7, "down"),
        (977.2, 37.4, "wire"),
    ]:
        rect(p, x, 342.3, w, 37.4, c, "navy", 3.5)
    for x in [902.5, 940]:
        path(p, f"M{x} 342.5 v36", stroke="navy", sw=3.5, stroke_dasharray="5 3")
    for i, x in enumerate([809, 846, 920.5, 996]):
        circled(p, x, 362.8, str(i + 1), 10.6)
    for i, (s, w) in enumerate(zip(FEATURES, [206, 162, 198, 217])):
        y = 429.5 + 44.9 * i
        rect(p, 774.8, y, 263.4, 29.6, "row", r=5)
        circled(p, 793.4, y + 14.3, str(i + 1), 11)
        text(p, 813, y + [22.3, 22.8, 22.3, 21.8][i], s, [24, 25.2, 24.6, 23.7][i], w, anchor="start")


def network(svg):
    p = group(svg, "network-architecture")
    panel(p, "transformer", "dash", "module")
    panel(p, "regression", "dash", "module")
    g = group(p, "transition-stages", stroke_linejoin="round")
    for i, (x, y, h, d) in enumerate(STAGES):
        for shift, w, c in [(0, 8, "down" if i < 4 else "up"), (8, 7.6, "cream")]:
            a = x + shift
            points(g, [(a, y), (a + d, y - d), (a + d + w, y - d), (a + w, y)], c, "#798184", 1.7)
            edge = ("#35658b" if i < 4 else "#906e75") if shift == 0 else "#818573"
            rect(g, a, y, w, h, c, edge, 2.05)
        a = x + 15.6
        points(g, [(a, y), (a + d, y - d), (a + d, y - d + h), (a, y + h)], "layer", "#787f6c", 1.9)
    for x, y, x2, y2 in [
        (1181.3, 152, 1382.3, 153),
        (1212.2, 172.5, 1353.5, 171.5),
        (1242, 189.8, 1323.5, 186.5),
    ]:
        upper = {1181.3: 112.6, 1212.2: 142.8, 1242: 173.3}[x]
        path(g, f"M{x} {y} V{upper} H{x2} V{y2 - 7}", sw=1.6)
        points(g, [(x2 - 5, y2 - 13), (x2, y2 - 8), (x2 + 5, y2 - 13), (x2, y2 + 1)], "ink")
    for x, s, c, w in [
        (1167, "Transition", "ink", 119),
        (1293, "Down", "#2a7bc1", 66),
        (1359, "-", "ink", 10),
        (1369, "Up", "#ff8586", 34),
    ]:
        text(g, x, 387.5, s, 26.9, w, anchor="start", fill=c)
    arrow(p, 1422.5, 237.2, 1485, 237.2, 5, 26, 7.7, "#767676")
    g = group(p, "fully-connected-regressor")
    inputs = [133.7, 196.6, 259.9, 323.3]
    hidden = [168, 231.3, 294.4]
    for y in inputs:
        for z in hidden:
            arrow(g, 1531.8, y, 1583, z, 2.2, 10, 4.6)
    for z in hidden:
        arrow(g, 1614.2, z, 1638.3, 231.2, 2.2, 10, 4.4)
    for x, ys, c in [(1516, inputs, "up"), (1598.4, hidden, "hidden"), (1654, [231.2], "output")]:
        for y in ys:
            ellipse(g, x, y, 16, 16.3, c, "ink", 1.7)
    text(g, 1578, 387.5, "MLP", 26.4, 59.2, "roman", letter_spacing=.25)
    for x, s, w in [(1292, "Point Transformer", 255.2), (1576.5, "Regression Head", 231.2)]:
        text(
            p,
            x,
            469 if x == 1292 else 467,
            s,
            28.6 if x == 1292 else 31,
            w,
            "inter" if x == 1292 else "sans",
            weight="bold" if x == 1292 else "900",
        )


def prediction(svg):
    p = group(svg, "predicted-temperature")
    path(p, "M1690 89 L1755 133 M1690.5 422 L1755 378", sw=3.2, stroke_dasharray="3.3 3.3")
    rect(p, *LAYOUT["prediction"], "paper", "ink", 3.4, stroke_linejoin="round")
    text(p, 1881, 104.5, "Output", 28, 99.8, "inter")
    text(p, 1882.5, 172.5, "One of the Chiplets", 24.5, 204)
    soft = group(p, "thermal-point-surface", filter="url(#field-softness)")
    g = group(soft, "chiplet-field", clip_path="url(#chip-outline)")
    stops = [
        (0, "#8913fa"),
        (0.22, "#6739f6"),
        (0.34, "#387af3"),
        (0.47, "#21c9e6"),
        (0.60, "#81f9bc"),
        (0.73, "#f5b96d"),
        (0.85, "#fa432a"),
        (0.95, "#fa1015"),
        (1, "#ed151c"),
    ]
    rect(g, 1763, 196, 243, 161, stops[-1][1])
    profile = []
    for j in range(80):
        angle = 2 * pi * j / 80
        u, v = cos(angle), sin(angle)
        profile.append((u * abs(u) ** 0.20, v * abs(v) ** 0.20))
    bands = group(g, "temperature-isotherms")
    for level in range(99, -1, -1):
        radius = level / 100
        for (lo, c1), (hi, c2) in zip(stops, stops[1:]):
            if radius <= hi:
                mix = (radius - lo) / (hi - lo)
                left, right = bytes.fromhex(c1[1:]), bytes.fromhex(c2[1:])
                shade = "#" + bytes(round(i + (j - i) * mix) for i, j in zip(left, right)).hex()
                break
        points(bands, [(1884 + 120 * radius * u, 272.6 + 73.4 * radius * v) for u, v in profile], shade)
    # A sparse point cloud tapers to white along the four sloping edges.
    for x, y, angle in [(1823, 233, -31), (1945, 233, 31), (1823, 317, 33), (1945, 317, -33)]:
        ellipse(g, 0, 0, 67, 9, "url(#rim)", transform=f"translate({x} {y}) rotate({angle})")
    # Temperature variation on the sampled chip face.
    rng = random.Random(91)
    for _ in range(8000):
        x = rng.uniform(-1, 1)
        y = rng.uniform(-1, 1)
        if abs(x) + abs(y) > 1.05:
            continue
        ellipse(
            g,
            1884 + 120 * x,
            274 + 78 * y,
            rng.uniform(0.7, 1.8),
            rng.uniform(0.8, 2),
            "paper" if rng.random() < 0.7 else "ink",
            opacity=0.08,
        )
    text(p, 1884.8, 424, "Predicted Thermal", 27.1, 218)


def objective(svg):
    p = group(svg, "training-objective")
    rect(p, 1105.5, 523, 637, 93.7, "loss", r=8)
    panel(p, "objective", "rust", r=4)

    def term(x, y, s, size=30, w=None):
        text(p, x, y, s, size, w, anchor="start", italic=True)

    for x, label in [(1105, "total"), (1223, "data"), (1375, "BC"), (1518, "BC"), (1659, "phys")]:
        glyph = el(p, "g", transform=f"translate({x},558)")
        el(glyph, "title").text = "Script capital L"
        path(
            glyph,
            "M0 20 Q5 18 6.6 7.5 Q8.1 0 13.8 0 Q18.1 -1 19.7 3.3 L17 4.5 Q14.2 -1 12.4 5.3 Q11.4 14.5 7.5 17.3 Q16 21 19 15.4 L20.4 16.3 Q18.6 24.8 11.4 21.1 Q5.2 18.4 1.1 21.9Z",
            "ink",
            None,
        )
        offset, base, size, subwidth = {
            "total": (20.5, 585.3, 22.8, 56),
            "data": (20, 585.3, 22.8, 53),
            "BC": (19.5, 586.8, 22.5, 31.8),
            "phys": (19.5, 585.3, 22.5, 51.2),
        }[label]
        text(p, x + offset, base, label, size, subwidth, anchor="start", italic=True)
    for x, s in [(1192, "="), (1305, "+"), (1447, "+"), (1590, "+")]:
        text(p, x - (1 if s == "=" else .5), 582.5 if s == "=" else 584, s, 36.5 if s == "=" else 41, 23, anchor="start", weight="normal")
    for x, s in [(1336, "R"), (1477, "N"), (1620, "p")]:
        term(x + 0.4, 578.9, "α", 32, 20)
        text(
            p,
            x + 18.5,
            586,
            s,
            22,
            anchor="start",
            italic=s != "p",
            weight="normal" if s == "p" else "bold",
        )
    text(p, 1394.5, 567, "Rob", 23.4, 41.8, anchor="start", italic=True)
    text(p, 1537.5, 567, "Neu", 23.4, 42.8, anchor="start", italic=True)
    text(p, 1878, 560.5, "Loss Function", 26.9, 163.8)
    text(p, 1878, 593, "(only during training)", 27, 252)


def main():
    w, h = LAYOUT["size"]
    svg = ET.Element(
        "svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}"
    )
    el(svg, "title").text = "COOL framework for point-wise thermal prediction"
    defs(svg)
    rect(svg, 0, 0, w, h, "paper")
    for draw in (headings, package_input, segmentation, encoding, network, prediction, objective):
        draw(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
