"""Reconstruct the measured 300-dpi page crop with editable SVG primitives."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "route": "#008E00",
    "inactive": "#B7B7B7",
    "blue": "#E3F6FF",
    "clay": "#EDDAD4",
    "mint": "#ECFDEA",
    "indigo": "#CCD4EB",
    "lilac": "#DCD1E9",
    "sand": "#FFF7DE",
    "khaki": "#F7F1DB",
    "rose": "#E6D4CF",
    "silver": "#FAFAFA",
    "pink": "#FFDAFF",
    "lavender": "#CDD2EA",
    "lime": "#E1F2D7",
    "column": "#80C680",
    "row": "#5CA25C",
    "intersection": "#40AA40",
}
FONTS = {"caption": "Liberation Serif", "label": "Liberation Sans", "headline": "Liberation Sans"}
LAYOUT = {
    "canvas": (1111, 917),
    "crop": (20, 20, 1071, 877),
    "core_rows": (22.84, 110.8, 199.1, 287.9),
    "port_centres": (665.52, 743.02, 820.62, 897.99, 975.6),
    "leaf_pairs": 16,
}
BLACK, WHITE = PALETTE["ink"], PALETTE["paper"]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name=None, transform=None, **style):
    if name:
        style["id"] = name
    if transform:
        style["transform"] = transform
    return element(parent, "g", **style)


def rect(g, x, y, w, h, fill="none", **style):
    return element(g, "rect", x=x, y=y, width=w, height=h, fill=fill, **style)


def path(g, d, **style):
    return element(g, "path", d=d, **style)


def wire(g, *points, **style):
    return element(
        g, "polyline", points=" ".join(f"{x:.2f},{y:.2f}" for x, y in points), fill="none", **style
    )


def poly(g, *points, **style):
    return element(g, "polygon", points=" ".join(f"{x:.2f},{y:.2f}" for x, y in points), **style)


def dot(g, x, y, r, color=BLACK):
    element(g, "circle", cx=x, cy=y, r=r, fill=color, stroke="none")


# Measured label advances (em), for preserving the original narrow typesetting.
LABEL_ADVANCES = {
    " ": 0.226,
    "(": 0.3115,
    "3": 0.5068,
    "5": 0.5068,
    "?": 0.6435,
    "A": 0.606,
    "B": 0.5602,
    "C": 0.529,
    "D": 0.63,
    "E": 0.488,
    "G": 0.6372,
    "L": 0.423,
    "M": 0.874,
    "N": 0.659,
    "P": 0.5321,
    "S": 0.473,
    "W": 0.906,
    "_": 0.498,
    "a": 0.4935,
    "b": 0.5362,
    "c": 0.4133,
    "d": 0.5367,
    "e": 0.503,
    "g": 0.474,
    "h": 0.537,
    "i": 0.246,
    "l": 0.2452,
    "m": 0.813,
    "n": 0.5317,
    "o": 0.538,
    "p": 0.537,
    "r": 0.355,
    "s": 0.3988,
    "t": 0.3465,
    "u": 0.5366,
    "v": 0.4639,
    "x": 0.4596,
    "y": 0.4673,
    "ﬀ": 0.5832,
    "f": 0.2916,
}

# Source em sizes paired with the matching cap height of the replacement face.
LABEL_EM = {
    9.4: 10.67,
    13.8: 15.41,
    15: 16.60,
    15.5: 17.19,
    15.6: 17.50,
    16: 17.53,
    17.3: 19.24,
    18.5: 20.71,
    20: 22.31,
    21.6: 23.9,
    27: 29.64,
}


def label(g, text, x, y, size, scale=1, role="label", angle=0):
    t = element(
        g,
        "text",
        transform=f"translate({x} {y}) rotate({angle}) scale({scale} 1)",
        font_family=FONTS[role],
        font_size=size,
        font_weight="normal" if role == "caption" else "bold",
        fill=BLACK,
        stroke="none",
    )
    if role == "label":
        cursor, positions = 0.0, []
        # Preserve the design's Calibri spacing when using installed Linux fonts.
        original_size = LABEL_EM.get(size, size / 0.9)
        for char in text:
            positions.append(f"{cursor / scale:.2f}")
            cursor += LABEL_ADVANCES.get(char, 0.50) * original_size
        t.set("x", " ".join(positions))
    t.text = text


def grid(g, x, y, w, h, cols, rows):
    rect(g, x, y, w, h)
    for i in range(1, cols):
        wire(g, (x + w * i / cols, y), (x + w * i / cols, y + h))
    for j in range(1, rows):
        wire(g, (x, y + h * j / rows), (x + w, y + h * j / rows))


def core_pipeline(g):
    """One three-stage execution pipeline. The adjacent row mirrors its banks."""
    rect(g, 610.1, 26.3, 106.9, 3)
    wire(g, (610.1, 27.8), (717, 27.8))
    rect(g, 597.6, 96.4, 130.4, 4.9)
    wire(g, (589.9, 98.9), (735.5, 98.9))
    wire(g, (662.8, 101.4), (662.8, 108.8))
    for x in (600.8, 640, 701.3):
        c = x + 12.2
        wire(g, (c, 27.8), (c, 98.9))
        dot(g, c, 27.8, 0.8)
        dot(g, c, 98.9, 0.8)
        rect(g, x, 33.6, 24.8, 7.2, WHITE)
        for off in (1, 7.9, 18):
            path(
                g,
                f"M{x + off} 35.6 l1.94 3.14 h1.95 l1.94 -3.14 h-1.94 l-.98 1.4 -.97 -1.4 Z",
                fill=WHITE,
            )
        rect(g, x, 44.7, 24.8, 8.7, WHITE)
        rect(g, x + 2.6, 67.6, 24.3, 26.3, WHITE)
        rect(g, x, 64.3 + (x > 700) * 0.7, 24.3, 26.3 - (x > 700) * 0.7, WHITE)
    wire(g, (584.8, 61.2), (607.8, 61.2), (607.8, 64.3), stroke_width=0.16)
    wire(g, (607.8, 61.2), (706.2, 61.5), (706.2, 65), stroke_width=0.16)
    wire(g, (684, 57), (719.3, 57), (719.3, 53.6), stroke_width=0.16)


def control_unit(g):
    """Instruction memory, address logic and the small queue-manager table."""
    for x, y, w, h in [
        (485.6, 28, 24.1, 11.1),
        (488.3, 49.6, 19.4, 27.5),
        (518.7, 81.6, 22.7, 11.2),
        (492.4, 81.6, 2.9, 8.2),
        (553.8, 50.9, 34.1, 58.1),
        (556.6, 102.3, 28.2, 5.1),
        (556.6, 79.7, 28.2, 21.2),
        (556.7, 63.2, 28.3, 15.1),
        (556.6, 22.7, 28.5, 24.8),
    ]:
        rect(g, x, y, w, h)
    wire(g, (485.9, 85.7), (485.9, 44.7), (496.2, 44.7), (496.2, 39.1))
    wire(g, (509.7, 35.8), (529.7, 35.8), (529.7, 81.6))
    wire(g, (508, 63.2), (519.6, 63.2))
    wire(g, (549.9, 86), (549.9, 36.2), (556.6, 36.2))
    path(g, "M506 81 l-6.9 3 v3 l6.9 3.3 v-3 l-2 -1 2 -1 Z")
    poly(g, (496, 48.4), (496, 41), (499, 42.5), (499, 46.9), fill=WHITE, stroke_width=0.24)
    wire(g, (506, 82.8), (510, 82.8), (510, 45.8), (499.2, 45.8), stroke_width=0.16)
    grid(g, 577.7, 34.2, 3.8, 10.5, 1, 3)
    for i in range(3):
        rect(g, 562.5 - i * 1.15, 34.2 + i * 1.1, 13.3, 8.8, WHITE)
    grid(g, 558.5, 84.2, 24.4, 14.9, 5, 3)
    for level in range(4):
        n = 2**level
        yy = 68.9 + level * 2.5
        for i in range(n):
            xx = 570.8 + (i - (n - 1) / 2) * 19 / n
            if level:
                px = 570.8 + (i // 2 - (n / 2 - 1) / 2) * 38 / n
                wire(g, (xx, yy), (px, yy - 2.5), stroke_width=0.22)
            element(g, "circle", cx=xx, cy=yy, r=0.97, fill=WHITE, stroke_width=0.18)


def octagon(g, x, y):
    poly(
        g,
        *[
            (x + dx, y + dy)
            for dx, dy in [
                (6, 0),
                (14.4, 0),
                (20.4, 6),
                (20.4, 14.4),
                (14.4, 20.4),
                (6, 20.4),
                (0, 14.4),
                (0, 6),
            ]
        ],
        fill=WHITE,
    )


def silicon(g):
    """Repeat two columns of cores across four physical rows."""
    for row, dy in enumerate((0, 88.09, 176.91, 265.0)):
        for col, dx in enumerate((0, 278.03)):
            r = group(
                g,
                f"{g.get('id', 'array')}-r{row + 1}-c{col + 1}",
                transform=f"translate({dx} {dy})",
                stroke_width=0.32,
            )
            logic = group(r, transform=f"translate({-0.94 * (row % 2)} 0)")
            control_unit(logic)
            octagon(logic, 519.6, 52.9)
            octagon(r, 734.9, 52.9)
            banks = group(r, transform="translate(0 129.72) scale(1 -1)" if row % 2 else None)
            core_pipeline(banks)
            for x in (513.9, 546.1, 595.5, 634.4, 675, 732.55):
                wire(r, (x, 20.3), (x, 111.1), stroke_width=0.16)
                y = 35.7 if row % 2 else (35.8 if x < 550 else 37.3)
                rect(r, x - 1.2, y, 2.4, 47.9, WHITE)
                poly(r, (x - 0.8, y + 47.9), (x + 0.8, y + 47.9), (x, y + 42.5))


def chevron(g, x, y, shoulder, tip, h, **style):
    poly(g, (x, y), (shoulder, y), (tip, y + h / 2), (shoulder, y + h), (x, y + h), **style)


def infrastructure(g, gradient=False):
    """DMA, global buffers and controller on a common baseline."""
    if gradient:
        rect(g, 444.3, 381.35, 599.1, 80.25, "url(#control-tint)", stroke="none", opacity=1)
        rect(g, 444.3, 24.9, 35.1, 334, "url(#buffer-tint)", stroke="none", opacity=1)
    for x, y, w, h in [
        (625.1, 383.2, 416, 34.1),
        (664.7, 390.9, 51.6, 21.3),
        (953.6, 390.9, 51.5, 21.3),
        (446.8, 383.2, 157.6, 77.6),
        (625.1, 425.6, 416, 34.1),
        (446.8, 25.8, 27.3, 332.9),
    ]:
        rect(g, x, y, w, h)
    for x in (627.4, 903.9):
        rect(g, x, 429.5, 132.9, 25.8)
        for dx in (8, 45.8, 106.3):
            grid(g, x + dx, 432.6, 16.6, 20, 1, 4)
    for y in (27.5, 248.8):
        rect(g, 450.3, y, 20.6, 106.4)
        for dy in (6.5, 36.7, 85.1):
            grid(g, 452.5, y + dy, 16, 13.3, 4, 1)
    for i in range(3):
        dot(g, 459.8, 90.6 + 3.15 * i, 0.8)
        dot(g, 706.2 + i * 3.95, 443.5, 1)
    for text, x, y, size, scale in [
        ("DMA", 672, 407.54, 16, 0.99),
        ("DMA", 960.86, 407.54, 16, 0.99),
        ("Data Movement Engine", 724.4, 407.76, 20, 0.98),
        ("Global Buffer 1", 769, 449.76, 18.5, 0.95),
        ("Morphatron", 464.78, 415.55, 21.6, 1),
        ("Controller", 475.73, 444.78, 21.6, 0.98),
    ]:
        label(g, text, x, y, size, scale)
    label(g, "Global Buffer 2", 454, 137.93, 15.6, 0.94, angle=90)
    if gradient:
        rect(g, 444.3, 381.35, 599.1, 80.25, "url(#controller-ink)", stroke="none", opacity=0.16)
        rect(g, 444.3, 24.9, 35.1, 334, "url(#buffer-ink)", stroke="none", opacity=0.16)


def morpha_panels(g):
    left = group(g, "systolic-morpha")
    # The adjacent panel uses the same floorplan at 100.54% scale.
    affine = "translate(-672.32 -0.3) scale(1.00541)"
    silicon(group(left, "systolic-cores", transform=affine))
    infrastructure(
        group(left, transform="translate(-674.88 -2.36) scale(1.00541)", stroke_width=0.4)
    )
    for x, w in [(60.9, 141.6), (345.7, 25)]:
        rect(left, x, 20.4, w, 356.6, "#606060", stroke="none", fill_opacity=0.45)
    for x, x2, tip in [(-7.53, 61.85, 461), (203.4, 274.5, 458.4), (275, 346.1, 460.2)]:
        poly(
            left,
            (x, 20.9),
            (x2, 20.9),
            (x2, tip - 25.8),
            ((x + x2) / 2, tip),
            (x, tip - 25.8),
            fill=PALETTE["route"],
            fill_opacity=0.5,
        )
    for y, bottom, xend in [
        (20.9, 109.33, 370.7),
        (109.73, 199.96, 370.28),
        (199.96, 290.84, 370),
        (290.84, 379.26, 370),
    ]:
        chevron(
            left, -226, y, xend - 23.8, xend, bottom - y, fill=PALETTE["route"], fill_opacity=0.5
        )
    graph = group(g, "graph-morpha")
    silicon(group(graph, "graph-cores"))
    for row, y in enumerate(LAYOUT["core_rows"]):
        for col in (0, 1):
            x1, x2, x3, end = (
                (482.76, 543.32, 598.56, 758.07) if col == 0 else (758.5, 820, 875.94, 1037.6)
            )
            name = (("blue", "clay", "mint", "indigo"), ("lilac", "sand", "rose", "silver"))[col][
                row
            ]
            color = PALETTE[name]

            # Opaque sampled pastel on white is equivalent to a 20% source tint.
            def tint(hexcolor):
                return "#" + "".join(
                    f"{max(0, 255 - 5 * (255 - int(hexcolor[i : i + 2], 16))):02x}"
                    for i in (1, 3, 5)
                )

            style = {"fill": tint(color), "fill_opacity": 0.2}
            chevron(graph, x3, y, end - 25.7, end, 86.49, **style)
            if name == "sand":
                style["fill"] = tint(PALETTE["khaki"])
            chevron(graph, x1, y, x2 - 23.9, x2 - 0.28, 86.49, **style)
            chevron(graph, x2, y + 24.97, x3 - 11.5, x3, 60.77, stroke_width=0.72, **style)
            rect(
                graph,
                x2 + 9.9,
                (22.8, 109.9, 198.5, 285.9)[row],
                34.45,
                26.75,
                "#606060",
                fill_opacity=0.45,
                stroke="none",
            )
    infrastructure(group(graph, stroke_width=0.4), True)


def allocator(g):
    g = group(g, "buddy-tree-allocator", stroke_width=1.07)
    levels = [
        [(321.42, 636.48)],
        [(210.27, 667.08), (422, 666.66)],
        [(161.52, 691.86), (266.73, 691.4), (373.01, 691.4), (478.89, 691.4)],
        [(136.62 + 52.79 * i, 717.64) for i in range(8)],
        [(123.46 + 26.395 * i, 747.32) for i in range(LAYOUT["leaf_pairs"])],
    ]
    for depth, level in enumerate(levels):
        row = group(g, f"allocator-level-{depth}")
        for j, (x, y) in enumerate(level):
            gate = group(row, transform=f"translate({x} {y})")
            path(
                gate,
                "M-10.7 16.4 C-10.9 9.7 -7 2.6 0 0 C7 2.6 10.9 9.7 10.7 16.4 Q0 10.9 -10.7 16.4 Z",
            )
            for i, side in enumerate((-1, 1)):
                sx, sy = x + side * (4.8 if depth < 3 else 3.9), y + 14.4
                if depth + 1 == len(levels):
                    wire(row, (x + side * 5.4, y + 14.4), (x + side * 5.4, 773.2))
                else:
                    cx, cy = levels[depth + 1][2 * j + i]
                    bend = (
                        {-1: 662.29, 1: 662.59}[side]
                        if depth == 0
                        else (687.32 if depth == 1 else 711.84 if depth == 2 else 739.95)
                    )
                    if depth in (1, 2) and j:
                        bend -= 0.43
                    offset = (-1.23 if side == -1 else -0.41) if depth == 0 else 0
                    wire(row, (sx, sy), (sx, bend), (cx, bend + offset), (cx, cy))
    rect(g, 110.4, 773.2, 423.6, 41.7)
    for i in range(LAYOUT["leaf_pairs"]):
        for dx in (0, 10.57):
            x = 113.6 + 26.45 * i + dx
            rect(g, x, 777.5, 8.4, 11.1, stroke_width=0.53)
            poly(g, (x, 781), (x + 4.4, 783.1), (x, 785.2), stroke_width=0.53)
    wire(g, (322.18, 815.47), (322.18, 826.73))
    rect(g, 110.4, 827.3, 423.6, 23.5)


def port(g, x):
    """Input mux, parallel four-slot FIFOs, registers and output mux."""
    a = group(g, transform=f"translate({x} 0)")
    for xx in (-11.3, 8.7):
        wire(a, (xx, 601.7), (xx, 609.87))
    wire(a, (0, 621.22), (0, 643.1))
    for xx in (-20, 0):
        wire(a, (xx, 654.45), (xx, 763.58))
    wire(a, (21.91, 654.45), (21.91, 703.7))
    wire(a, (21.91, 716), (21.91, 763.58))
    for y, w, bw, h in [
        (609.87, 35.68, 21.41, 11.35),
        (643.1, 33.4, 55.69, 11.35),
        (763.58, 55.69, 33.4, 11.35),
    ]:
        poly(a, (-w / 2, y), (w / 2, y), (bw / 2, y + h), (-bw / 2, y + h), fill=WHITE)
    for xx in (-27.2, -7.2):
        for slot in range(4):
            rect(a, xx, 680.92 + 14.35 * slot, 14.36, 14.35, WHITE)
    for y in (662, 748.1):
        rect(a, -33.43, y, 46.86, 9.1, WHITE)
        poly(a, (-33.43, y + 1.6), (-26.47, y + 4.6), (-33.43, y + 7.6))
    poly(a, (15.98, 703.73), (27.84, 703.73), (21.91, 712.63))
    element(a, "circle", cx=21.91, cy=714.13, r=1.5)
    wire(a, (0, 775), (0, 798))


ROUTES = {
    "south-to-local": "M732.28 601.24 V615.33 H743.18 V651 H764.39 V767.69 H742.94 V853.21 H1005.02",
    "west-to-systolic": "M809.26 602.88 V620.33 H820.57 V733.28 H842.32 V746.74 H820.49 V765.04 H821 V788.36 H632.07 V867.68 H973.22 V876.01 H1005.02",
    "local-to-south": "M962.81 601.24 V616.37 H977.29 V649.13 H999 V767.15 H977.29 V814.96 H1003.53",
    "systolic-to-east": "M1034.2 602.88 V781.34 H1050.49 V816.88 H1063.72 V830.56 H1078.32",
}


def switch(g):
    g = group(g, "programmable-switch", stroke_width=0.89)
    centres = LAYOUT["port_centres"]
    buses = group(g, "decoder-buses", stroke="#A6A6A6")
    for i, x in enumerate(centres):
        xx = (621.6, 700.78, 778.45, 856.15, 935.58)[i]
        wire(buses, (x, 615.33), (xx, 615.33), (xx, 769), (x, 769))
        for y in (648.6, 666.4, 752.4, 676.9):
            wire(buses, (xx, y), (x if y != 676.9 or i == 4 else centres[i + 1] - 42, y))
            dot(buses, xx, y, 1.78, "#A6A6A6")
        xx = 576.45 + i * 3.78
        yy = 624.59 + i * 3.57
        wire(g, (xx, 651), (xx, yy), (x, yy))
        dot(g, x, yy, 1.78)
        port(group(g, f"port-{('north', 'south', 'west', 'east', 'local')[i]}"), x)
    rect(g, 542, 651, 67.9, 38.2, WHITE)
    rect(g, 538.4, 711.8, 76.1, 66.7, WHITE)
    wire(g, (576.4, 689.2), (576.4, 711.8))
    wire(g, (576.4, 778.5), (576.4, 821.3), (652.5, 821.3))
    rect(g, 652.5, 798.1, 324.8, 46.5, WHITE)
    for y in (798.9, 815, 831.2, 841.3):
        wire(g, (977.3, y), (1060.75 if y > 840 else 1005, y + 0.2))
    for x, y in ((1060.75, 813.42), (967, 857.9)):
        poly(g, (x, y), (x + 11.35, y + 7.14), (x + 11.35, y + 28.54), (x, y + 35.68), fill=WHITE)
    wire(g, (954, 885.3), (967, 885.3))
    tiny = group(g, "controller-logic", stroke_width=0.59)
    for x, y in [(565.4, 744.6), (580.6, 734.4)]:
        poly(tiny, (x - 13.1, y + 5.4), (x - 7, y), (x + 7, y), (x + 13.1, y + 5.4))
    for x in (556, 574.1, 596.7):
        wire(
            tiny,
            (x, 753.4),
            (x, 750),
            (565.4 if x < 586 else 586.6, 750),
            (565.4 if x < 586 else 586.6, 739.8),
        )
        poly(tiny, (x, 753.4), (x + 8.2, 765.4), (x - 8.2, 765.4))
        for dx in (-3.3, 3.3):
            wire(tiny, (x + dx, 765.4), (x + dx, 768.5))
            rect(tiny, x + dx - 2.35, 768.5, 4.7, 5.9)
    for name, d in ROUTES.items():
        path(
            g,
            d,
            id=name,
            stroke=PALETTE["route"],
            stroke_width=4.45,
            stroke_linecap="round",
            stroke_linejoin="round",
        )
    path(g, "M795.77 788.36 H632.07 V867.39 H967 V865.13")
    path(g, "M1034.2 602.88 V781.34 H1050.49 V816.88 H1060.3")


def page_type(g):
    for txt, x in [
        ("Systolic", -20.87),
        ("Morpha.", 104.6),
        ("(c)", 610.74),
        ("Graph", 662.01),
        ("Morpha.", 762.06),
    ]:
        label(g, txt, x, 500.58, 35.12, role="caption")
    # Typeset word anchors preserve the source's narrow inter-word spacing.
    for word, x in [
        ("polymorphism", -241.15),
        ("in", 35.79),
        ("Morphatron,", 79.18),
        ("a", 314.68),
        ("multi-core", 345.08),
        ("accelerator.", 541.59),
    ]:
        label(g, word, x, 552.67, 39.02, role="headline")
    for word, x, y in [
        ("the", -16.84, 615.88),
        ("Vector", -70.26, 662.71),
        ("that", -27.91, 709.53),
        ("patterns", -94.22, 756.35),
        ("tensors,", -86.06, 803.18),
        ("the", -16.86, 850),
        ("in", 0.83, 896.83),
    ]:
        label(g, word, x, y, 39.41, role="caption")


def circuit_labels(g):
    # Coordinates are baseline anchors. Sizes compensate for Calibri's cap height.
    for text, x, y, size, scale in [
        ("(a)", 116.04, 612.21, 27, 0.94),
        ("(b)", 519.9, 612.21, 27, 0.94),
        ("Bit Setter", 285.13, 809.9, 17.3, 0.98),
        ("Priority Encoder", 260.2, 845.69, 17.3, 0.96),
        ("Addr", 559.09, 665.66, 15, 1),
        ("Decode", 550.04, 685.81, 15, 0.97),
        ("Controller", 539.96, 729.87, 15.6, 0.98),
        ("5 x 5 Crossbar", 765.52, 827.08, 15.5, 0.94),
        ("x5", 599.24, 750.87, 9.4, 1),
        ("N_in", 632.12, 599.63, 15, 1),
        ("S_in", 717.73, 599.63, 15, 1),
        ("W_in", 785.69, 601.6, 15, 1),
        ("E_in", 871.79, 601.6, 15, 1),
        ("L_in", 948.67, 599.63, 15, 1),
        ("L_sys_in", 1005.55, 600.45, 15, 1),
    ]:
        label(g, text, x, y, size, scale)
    for text, x, y in [
        ("0", 670.33, 600.15),
        ("0", 747.82, 600.15),
        ("0", 825.6, 601.6),
        ("0", 902.81, 600.15),
        ("0", 980.6, 599.63),
        ("N_out", 1006.5, 804.09),
        ("W_out", 1006.5, 836.6),
        ("S_out", 1006.5, 820.21),
        ("L_out", 1006.5, 858.54),
        ("L_sys_out", 1006.5, 881.08),
        ("E_out", 1053.68, 806.97),
        ("32", 1011.55, 701.87),
        ("0", 944.07, 890.85),
        ("32", 807.42, 881.46),
        ("32", 983.65, 889.48),
    ]:
        label(g, text, x, y, 13.8)


def generate():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    defs = element(root, "defs")
    rect(element(defs, "clipPath", id="page-crop"), *LAYOUT["crop"])
    for name, vertical in [
        ("control-tint", False),
        ("buffer-tint", True),
        ("controller-ink", False),
        ("buffer-ink", True),
    ]:
        grad = element(
            defs,
            "linearGradient",
            id=name,
            x2="0%" if vertical else "100%",
            y2="100%" if vertical else "0%",
        )
        for offset, color in zip(("0%", "50%", "100%"), ("pink", "lavender", "lime")):
            element(
                grad,
                "stop",
                offset=offset,
                stop_color=(
                    {"pink": "#FF27FF", "lavender": "#001DAB", "lime": "#75B444"}[color]
                    if name.endswith("ink")
                    else {"pink": "#FFFCFF", "lavender": "#F4F5F5", "lime": "#F5FEF2"}[color]
                ),
            )
    rect(root, 0, 0, w, h, WHITE)
    page = group(
        root,
        "page-content",
        clip_path="url(#page-crop)",
        stroke=BLACK,
        fill="none",
        stroke_width=0.96,
        stroke_linejoin="round",
    )
    morpha_panels(page)
    page_type(group(page, "page-typography"))
    allocator(page)
    switch(page)
    circuit_labels(group(page, "circuit-labels"))
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    generate()
