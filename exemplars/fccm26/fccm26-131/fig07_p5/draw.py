"""Generate the two-panel SSM schematic using only editable SVG primitives."""

from pathlib import Path
import re
import xml.etree.ElementTree as ET
from math import hypot

PALETTE = dict(
    black="#000000",
    white="#ffffff",
    stage1="#f4f8fc",
    stage2="#f0f9ec",
    stage3="#fcefe8",
    blue="#4e95d9",
    navy="#215e9a",
    green="#3b7d22",
    lime="#8ed973",
    rust="#c04e15",
    orange="#e97131",
    teal="#156082",
    outline="#042433",
    ice="#dceaf7",
    mint="#d9f2d0",
    peach="#fbe3d6",
    brown="#a44141",
    rose="#d9b4b3",
    purple="#826e94",
    pink="#f2cfed",
    salmon="#f68a83",
    apricot="#f6c6ad",
    lane="#f8f8f8",
    gray="#bfbfbf",
    darkgray="#7e7e7e",
)
FONTS = dict(sans="Lato", serif="Liberation Serif", math="DejaVu Serif")
LAYOUT = dict(
    width=1058,
    height=852,
    stage_boxes=[
        (32.7, 23.7, 518.8, 332.6),
        (568.6, 23.2, 175.1, 331.4),
        (760.8, 22.1, 245.5, 333.5),
    ],
    matrix_lefts=[61.9, 215.1, 365.6],
    lane_offsets=[(32.2, -24.8), (16.2, -12.45), (0, 0)],
)


def color(c):
    return PALETTE.get(c, c)


def el(parent, tag, **attrs):
    return ET.SubElement(
        parent,
        tag,
        {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None},
    )


def group(p, name):
    return el(p, "g", id=name)


def box(p, x, y, w, h, fill="white", edge="black", sw=2.5, r=0, dash=None, **attrs):
    return el(
        p,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        fill=color(fill),
        stroke=color(edge),
        stroke_width=sw,
        stroke_dasharray=dash,
        **attrs,
    )


def route(p, points, c="black", sw=1.9, arrow=False, dash=None):
    el(
        p,
        "polyline",
        points=" ".join(f"{x},{y}" for x, y in points),
        fill="none",
        stroke=color(c),
        stroke_width=sw,
        stroke_dasharray=dash,
    )
    if arrow:
        (a, b), (x, y) = points[-2:]
        n = hypot(x - a, y - b)
        u, v = (x - a) / n, (y - b) / n
        el(
            p,
            "polygon",
            points=f"{x},{y} {x - 10 * u - 5 * v},{y - 10 * v + 5 * u} {x - 10 * u + 5 * v},{y - 10 * v - 5 * u}",
            fill=color(c),
        )


def block_arrow(p, x, y, length, direction="right", half=2.3):
    pts = [
        (0, -half),
        (length - 4.5, -half),
        (length - 4.5, -5),
        (length, 0),
        (length - 4.5, 5),
        (length - 4.5, half),
        (0, half),
    ]
    g = el(
        p,
        "g",
        transform=f"translate({x} {y}) rotate({90 if direction == 'down' else 0})",
    )
    el(
        g,
        "polygon",
        points=" ".join(f"{a},{b}" for a, b in pts),
        fill="white",
        stroke=color("outline"),
        stroke_width=2.5,
    )


# Optical alignment by (label, nominal pixel size, anchor). Values give the
# installed family, horizontal/vertical scale, and baseline offsets in px.
TYPE_STYLES = {
    ("h_{t-1}", 23, "middle"): ("Lato", 1.081, 1.075, -16.221, 0.069),
    ("N", 14, "middle"): ("Liberation Sans", 0.931, 1.034, -4.71, 0.2),
    ("D", 14, "middle"): ("Liberation Sans", 0.964, 1.034, -4.721, 0.0),
    ("N_{B}", 18, "start"): ("Lato", 1.04, 1.02, 0.4, 0),
    ("A", 23, "middle"): ("Inter", 1.023, 0.96, -7.859, -0.2),
    ("h_{t}", 23, "middle"): ("Liberation Sans", 1.059, 1.045, -9.553, 1.224),
    ("u_{t}", 23, "middle"): ("Lato", 1.102, 1.059, -10.802, 0.353),
    ("D", 14, "start"): ("Liberation Sans", 0.964, 1.034, 0.579, 0.0),
    ("Δ_{t}", 23, "middle"): ("Inter", 1.016, 0.955, -9.661, -1.091),
    ("B_{t}", 23, "middle"): ("Lato", 1.019, 1.0, -8.119, 0.167),
    ("N", 14, "start"): ("Inter", 0.931, 0.968, 0.179, 0.0),
    ("Stage 1", 25, "start"): ("Lato", 1.145, 1.0, -0.7, -0.167),
    ("State Space", 21, "start"): ("Lato", 1.087, 1.0, 0.8, -0.167),
    ("Update Engine", 21, "start"): ("Inter", 0.937, 0.968, 0.051, -0.016),
    ("Stage 2", 25, "start"): ("Inter", 0.957, 0.972, -1.338, -0.183),
    ("State Projection", 21, "start"): ("Lato", 1.09, 0.983, -0.2, -0.603),
    ("Engine", 21, "start"): ("Inter", 0.938, 0.919, -0.013, -0.79),
    ("C_{t}", 23, "middle"): ("Lato", 1.0, 1.0, -8.1, 0.167),
    ("y_{t}", 22, "middle"): ("Lato", 1.116, 1.08, -4.916, 0.24),
    ("Stage 3", 25, "start"): ("Inter", 0.953, 0.972, -1.135, -0.183),
    ("Fused Output Generation", 21, "start"): ("Lato", 1.079, 0.983, -0.719, -0.403),
    ("(uD)_{t}", 23, "start"): ("Inter", 0.987, 1.0, 1.098, 0.067),
    ("z_{t}", 23, "start"): ("Lato", 1.133, 1.059, -1.622, 0.253),
    ("Out_{t}", 22, "middle"): ("Inter", 0.95, 0.923, -19.667, 0.077),
    ("0", 18, "middle"): ("Inter", 1.034, 1.024, -6.034, 0.159),
    ("1", 18, "middle"): ("Liberation Sans", 1.125, 1.054, -5.575, 0.0),
    ("···", 18, "middle"): ("Lato", 1.083, 1.125, -7.483, -1.0),
    ("D", 18, "middle"): ("Inter", 0.943, 1.0, -5.729, 0.0),
    ("Δ_{t}", 24, "start"): ("DejaVu Serif", 0.94, 0.943, -0.04, -0.343),
    ("u_{t}", 26, "start"): ("Liberation Serif", 1.2, 1.0, -0.4, -0.4),
    ("Δ_{t}[d]", 20, "middle"): ("DejaVu Serif", 0.854, 0.85, -21.069, -0.767),
    ("(Δu)_{t}[d]", 19, "middle"): ("DejaVu Serif", 0.919, 0.947, -33.725, -0.321),
    ("A BRAM Slice", 23, "middle"): ("Lato", 1.059, 0.981, -69.194, -0.327),
    ("0", 15.7, "middle"): ("Liberation Sans", 1.0, 1.059, -4.567, 0.147),
    ("1", 15.7, "middle"): ("Liberation Sans", 1.0, 1.091, -4.333, 0.0),
    ("N_{B}", 15.7, "middle"): ("Liberation Sans", 0.981, 1.023, -9.027, 0.25),
    ("B Block", 23, "middle"): ("Lato", 1.066, 0.981, -38.566, -0.327),
    ("PE Lane 0", 20, "start"): ("Inter", 0.951, 1.0, -0.017, 0.167),
    ("B_{t}[n]", 18.6, "end"): ("DejaVu Serif", 0.921, 0.857, -45.721, -0.014),
    ("(Δu)_{t}[d]", 18.6, "end"): ("DejaVu Serif", 0.937, 0.911, -58.549, 0.454),
    ("Δ_{t}[d]", 18.6, "end"): ("DejaVu Serif", 0.921, 0.964, -46.414, 0.321),
    ("A[d,n]", 18.6, "end"): ("DejaVu Serif", 0.888, 0.96, -51.3, 0.66),
    ("eˣ", 18, "middle"): ("Liberation Serif", 1.026, 1.065, -6.784, 0.945),
    ("(B̄u)_{t}[d,n]", 18.6, "middle"): ("DejaVu Serif", 0.973, 0.831, -43.297, 0.0),
    ("Ā_{t}[d,n]", 18.6, "middle"): ("DejaVu Serif", 0.94, 0.81, -29.0, -0.108),
    ("Exp Approximation", 16.5, "middle"): ("Lato", 1.078, 0.933, -70.319, -0.8),
    ("MAC", 19, "middle"): ("Inter", 0.969, 0.907, -19.746, -0.302),
    ("State", 19, "middle"): ("Lato", 1.05, 1.0, -21.85, -0.333),
    ("Register", 19, "middle"): ("Inter", 0.932, 0.927, -34.121, 0.291),
    ("h_{t} Block", 26, "middle"): ("Nimbus Roman", 1.137, 1.0, -47.858, -0.033),
    ("D", 20, "middle"): ("Inter", 0.947, 1.023, -6.747, -0.4),
    ("N_{B}", 20, "start"): ("Liberation Sans", 1.0, 1.091, -0.167, -0.091),
    ("N_{B} PE Lanes", 18.5, "middle"): ("Inter", 0.907, 1.0, -48.504, 0.167),
    ("Broadcast to N_{B} PE Lanes", 23, "start"): (
        "Lato",
        1.089,
        0.985,
        -0.089,
        -0.254,
    ),
    ("Spatial Parallelism", 23, "start"): ("Inter", 0.96, 0.985, -1.34, -0.297),
    ("State Update", 23, "start"): ("Lato", 1.11, 1.048, -0.5, 0.11),
    ("(a) Three-stage macro-pipeline and tiling strategy.", 35.8, "middle"): (
        "Nimbus Roman",
        1.01564,
        0.99955,
        -362.8,
        0.1,
    ),
    ("(b) Micro-architecture of state space update engine.", 35.8, "middle"): (
        "Nimbus Roman",
        1.01685,
        1.00961,
        -373.2,
        -0.4,
    ),
}


def label(
    p,
    x,
    y,
    s,
    size=22,
    font="sans",
    italic=True,
    bold=False,
    c="black",
    anchor="start",
    width=None,
):
    t = el(
        p,
        "text",
        x=x,
        y=y,
        font_family=FONTS[font],
        font_size=size,
        font_style="italic" if italic else "normal",
        font_weight="bold" if bold else "normal",
        fill=color(c),
        text_anchor=anchor,
        textLength=width,
        lengthAdjust="spacingAndGlyphs" if width else None,
    )
    style = TYPE_STYLES.get((s, size, anchor))
    if style:
        family, stretch, rise, dx, dy = style
        t.attrib.update(
            {
                "font-family": family,
                "x": "0",
                "y": "0",
                "text-anchor": "start",
                "transform": f"translate({x + dx} {y + dy}) scale({stretch} {rise})",
            }
        )
        for attr in ("textLength", "lengthAdjust"):
            t.attrib.pop(attr, None)
    # Braced subscripts are independent editable spans.
    last = None
    for chunk in re.split(r"(_\{[^}]+\})", s):
        if chunk.startswith("_{"):
            last = el(t, "tspan", font_size=size * 0.65, dy=size * 0.23)
            last.text = chunk[2:-1]
        elif chunk:
            if last is None:
                t.text = chunk
            else:
                last = el(t, "tspan", dy=-size * 0.23)
                last.text = chunk
    return t


def grid(p, x, y, cols, rows, cw, ch, fills, edge="black", sw=2.5):
    for j in range(rows):
        for i in range(cols):
            box(p, x + i * cw, y + j * ch, cw, ch, fills.get((i, j), "white"), edge, sw)


def op(p, x, y, kind, r=12.8):
    el(p, "circle", cx=x, cy=y, r=r, fill="white", stroke="black", stroke_width=2)
    if kind == "exp":
        label(p, x, y + 5, "eˣ", 18, "serif", anchor="middle")
        return
    if kind == "mul":
        a = d = r * 0.72
        route(p, [(x - a, y - d), (x + a, y + d)])
        route(p, [(x - a, y + d), (x + a, y - d)])
    else:
        route(p, [(x - r, y), (x + r, y)])
        route(p, [(x, y - r), (x, y + r)])


def macro(p):
    """Draw the three pipeline stages and route the selected tiles between them."""
    stages = []
    for i, ((x, y, w, h), edge) in enumerate(
        zip(LAYOUT["stage_boxes"], ["blue", "green", "rust"]), 1
    ):
        g = group(p, f"stage-{i}")
        stages.append(g)
        box(g, x, y, w, h, f"stage{i}", edge, 3.2, dash="9.7 3.2")
    g = stages[0]
    tiles = []
    for i, (x, title) in enumerate(
        zip(LAYOUT["matrix_lefts"], ["h_{t-1}", "A", "h_{t}"])
    ):
        m = group(g, ["prior-state", "transition-matrix", "updated-state"][i])
        y = [49, 49, 49.7][i]
        box(m, x, y, 97.3, 119.2, sw=3.2)
        label(m, x + 48.6, 117.2, title, 23, anchor="middle")
        label(m, x - 9, 126.8, "N", 14, anchor="middle")
        label(m, x + 51, 181, "D", 14, anchor="middle")
        tiles.append(x + 76.1)
        label(m, ([140, 290, 403][i]), 41, "N_{B}", 18, c="green")
    for j, y in enumerate([59.7, 78.4, 97.6]):
        route(g, [(43, y), (tiles[0], y)], "lime", 1.6, True, "5.6 2.2")
        for a, b in zip(tiles, tiles[1:]):
            route(g, [(a + 21.2, y), (b, y)], "green", 1.6, True)
        route(
            g,
            [(tiles[-1] + 21, y + 0.3), (543.6, y + 0.3)],
            "lime",
            1.6,
            True,
            "5.6 2.2",
        )
    for x in tiles:
        grid(
            g, x, 49.7, 1, 3, 21.4, 19, {(0, j): "mint" for j in range(3)}, "green", 3.2
        )
    for x, txt in [(79.6, "u_{t}"), (273.9, "Δ_{t}")]:
        grid(g, x, 202.1, 1, 4, 29.3, 29.3, {(0, 2): "peach"})
        label(g, x + 14.6, 343, txt, 23, anchor="middle")
        label(g, x - 17.5, 313, "D", 14)

    def slice_col(parent, x, fill, edge, txt):
        box(parent, x, 196.9, 21.7, 112.2, sw=3.2)
        grid(
            parent,
            x,
            196.9,
            1,
            3,
            21.7,
            19,
            {(0, k): fill for k in range(3)},
            edge,
            3.2,
        )
        label(parent, x + 10.9, 334 if txt[0] == "B" else 339, txt, 23, anchor="middle")
        label(parent, x - 15.5, 308, "N", 14)
        label(parent, x - 0.5, 189 if txt[0] == "B" else 187, "N_{B}", 18, c="navy")

    slice_col(g, 169.7, "ice", "blue", "B_{t}")
    for j in range(3):
        y = 207 + j * 19
        xx = 229.2 + 6.5 * j
        yy = [59.7, 78.4, 97.6][j]
        route(g, [(192, y), (xx, y), (xx, yy), (290.5, yy)], "blue", 1.6, True)
    for a, b in [(109, 167.3), (273.9, 193.9)]:
        route(g, [(a, 275.5), (b, 275.5)], "teal", 1.8, True, "5.6 2.2")
    route(g, [(288.6, 260), (288.6, 168.7)], "teal", 1.8, True, "5.6 2.2")

    def heading(parent, x, y, s, size, c, width):
        label(parent, x, y, s, size, bold=True, c=c, width=width)

    heading(g, 449.7, 281, "Stage 1", 25, "navy", 86)
    heading(g, 424.7, 311, "State Space", 21, "black", 112)
    heading(g, 396.7, 339, "Update Engine", 21, "black", 141)
    g = stages[1]
    heading(g, 578.7, 63, "Stage 2", 25, "green", 87)
    heading(g, 578.7, 92.5, "State Projection", 21, "black", 154)
    heading(g, 578.7, 120.5, "Engine", 21, "black", 65)
    for j in range(3):
        xx = 498.2 - j * 6.8
        y = 60 + j * 18.9
        yy = 206.1 + j * 19
        route(g, [(463.8, y), (xx, y), (xx, yy), (607.7, yy)], "brown", 1.6, True)
    slice_col(g, 607.7, "rose", "brown", "C_{t}")
    block_arrow(g, 648.9, 241.5, 24.7)

    def vec(parent, x, txt):
        grid(
            parent,
            x,
            195.3,
            1,
            4,
            29.3,
            29.3,
            {(0, 2): "rose" if txt[0] == "y" else "ice"},
        )
        label(parent, x + 14.6, 338, txt, 22, anchor="middle")
        label(parent, x - 15.5, 311, "D", 14)

    vec(g, 687.2, "y_{t}")
    g = stages[2]
    heading(g, 762.5, 63, "Stage 3", 25, "orange", 87)
    heading(g, 762.5, 92.3, "Fused Output Generation", 21, "black", 243)
    for x, y, txt in [(784.6, 122.1, "(uD)_{t}"), (810, 171.1, "z_{t}")]:
        grid(g, x, y, 4, 1, 29.3, 29.3, {(2, 0): "ice"})
        label(g, x + 128, y + 22 if x < 800 else y + 11, txt, 23)
        label(g, x + 103, y + 43, "D", 14)
    for xx, yy, dx, by in [(857.5, 151.4, 798.8, 161.4), (883, 200.4, 860.8, 228.1)]:
        route(g, [(xx, yy), (xx, by), (dx, by), (dx, 255.7)], "teal", 1.8, True)
    for a, b in [(716.5, 785.7), (811.7, 847.9), (873.6, 941.7)]:
        route(g, [(a, 268.7), (b, 268.7)], "teal", 1.8, True)
    op(g, 798.7, 268.7, "add")
    op(g, 860.8, 268.7, "mul")
    vec(g, 941.8, "Out_{t}")


def broadcast(p):
    """Select one channel, compute its product, and broadcast both operands."""
    box(p, 22.6, 510.3, 260.6, 225, "white", "gray", 2.6, 38, "7.6 2.6")
    for y, fill in [(550.5, "ice"), (655.2, "mint")]:
        grid(p, 36.9, y, 4, 1, 29.2, 29.3, {(1, 0): fill})
        for i, s in enumerate(["0", "1", "···", "D"]):
            label(p, 51.5 + 29.2 * i, y + 21.5, s, 18, anchor="middle")
    label(p, 79.6, 542, "Δ_{t}", 24, "serif")
    label(p, 80.8, 713.9, "u_{t}", 26, "serif")
    route(p, [(80.8, 580), (80.8, 588.1), (231.8, 588.1)], arrow=True)
    route(p, [(80.8, 588.1), (80.8, 601.5), (175, 601.5), (175, 623)], arrow=True)
    route(p, [(80.8, 655), (80.8, 636), (161.8, 636)], arrow=True)
    op(p, 175, 636.4, "mul")
    route(p, [(188, 636), (210, 636), (210, 659), (231.8, 659)], arrow=True)
    for y, fill in [(573.4, "ice"), (644.4, "mint")]:
        box(p, 231.9, y, 29.4, 29.4, fill)
    label(p, 246, 625.3, "Δ_{t}[d]", 20, "serif", anchor="middle")
    label(p, 246, 693.4, "(Δu)_{t}[d]", 19, "serif", anchor="middle")
    for y in [593.2, 623.6, 656.4]:
        block_arrow(p, 293.2, y, 29.1)


def micro(p):
    """Expand the state update engine into a broadcast unit and parallel lanes."""
    broadcast(group(p, "broadcast-inputs"))
    for x, title, fill in [
        (438.1, "A BRAM Slice", "pink"),
        (606.2, "B Block", "peach"),
    ]:
        g = group(p, "bram-" + title[0])
        label(g, x + 51.3, 437, title, 23, anchor="middle")
        grid(g, x, 445.6, 4, 1, 25.6, 25.3, {(i, 0): fill for i in range(4)})
        for i, s in enumerate(["0", "1", "···", "N_{B}"]):
            label(g, x + 12.8 + i * 25.6, 464, s, 15.7, anchor="middle")
        block_arrow(g, x + 51.2, 480.7, 19.8, "down")
    g = group(p, "pe-lane-stack")
    for dx, dy in LAYOUT["lane_offsets"]:
        box(
            g,
            333.8 + dx,
            530.7 + dy,
            448.3,
            218.6,
            "white" if dx == 16.2 else "lane",
            sw=2.6,
            r=36.7,
            filter="url(#shadow)",
        )
    g = group(p, "pe-lane-0")
    label(g, 667.2, 564, "PE Lane 0", 20, bold=True, width=92)
    for x, w in [(622.6, 64.8), (698, 61.4)]:
        box(g, x, 587.5, w, 117.1, "none", "darkgray", 1.9, 11, "6 2")
    for y, s, fill in [
        (569, "B_{t}[n]", "apricot"),
        (612.8, "(Δu)_{t}[d]", "mint"),
        (656.2, "Δ_{t}[d]", "ice"),
        (699.8, "A[d,n]", "pink"),
    ]:
        box(g, 406.5, y, 25.6, 25.7, fill)
        label(g, 396.8, y + 21.8, s, 18.6, "serif", anchor="end")
    route(g, [(432.3, 581.9), (461.1, 581.9), (461.1, 625.7), (432.3, 625.7)])
    route(g, [(461.1, 605.4), (490.7, 605.4)], arrow=True)
    route(g, [(432.3, 669.1), (451.7, 669.1), (451.7, 712.7), (432.3, 712.7)])
    route(g, [(451.7, 692.8), (471.5, 692.8)], arrow=True)
    op(g, 503.4, 605.4, "mul")
    op(g, 484.6, 692.8, "mul")
    op(g, 528.6, 693.2, "exp")
    for a, b, y in [(516.2, 557, 605.4), (497.4, 515.4, 692.8), (541.4, 558.3, 693.2)]:
        route(g, [(a, y), (b, y)], arrow=True)
    for x, y, fill in [
        (557, 590.9, "salmon"),
        (558.6, 677.9, "rose"),
        (721, 608, "purple"),
    ]:
        box(g, x, y, 29.4, 29.3, fill, sw=1.9)
    label(g, 563.5, 584.4, "(B̄u)_{t}[d,n]", 18.6, "serif", anchor="middle")
    label(g, 565, 666.6, "Ā_{t}[d,n]", 18.6, "serif", anchor="middle")
    label(g, 530.6, 730.5, "Exp Approximation", 16.5, anchor="middle")
    for x, y, k, yy in [(586.5, 605.5, 614.6, 623.2), (588, 692.5, 615.8, 677.7)]:
        route(g, [(x, y), (k, y), (k, yy), (643, yy)], arrow=True)
    op(g, 655.8, 623.2, "add")
    op(g, 655.8, 677.8, "mul")
    route(g, [(655.8, 665), (655.8, 636)], arrow=True)
    route(g, [(668.6, 622.6), (720.6, 622.6)], arrow=True)
    route(g, [(735.5, 637.4), (735.5, 677.6), (668.7, 677.6)], arrow=True)
    label(g, 657.1, 724, "MAC", 19, anchor="middle")
    label(g, 727, 720.5, "State", 19, anchor="middle")
    label(g, 727, 740, "Register", 19, anchor="middle")
    g = group(p, "state-update")
    for x, y in [(798.9, 570.6), (782.5, 601.2), (767.5, 627.6)]:
        block_arrow(g, x, y, 858.7 - x)
    grid(g, 872.1, 555.9, 4, 3, 29, 28.8, {(1, j): "purple" for j in range(3)})
    label(g, 926.1, 535.7, "h_{t} Block", 26, "serif", anchor="middle")
    for points in [
        [
            (872.7, 650.6),
            (873.5, 656.8),
            (929.8, 656.8),
            (930.3, 662.8),
            (931, 656.8),
            (987.1, 656.8),
            (988, 650.6),
        ],
        [
            (999.6, 558.6),
            (1004.1, 559.5),
            (1004.1, 600.7),
            (1008.8, 601.4),
            (1004.1, 602.2),
            (1004.1, 642.8),
            (999.5, 643.7),
        ],
        [
            (768.2, 749.2),
            (776.1, 757.1),
            (795.6, 743.1),
            (802.2, 751.4),
            (797.2, 741.6),
            (815, 727.8),
            (809.5, 718.2),
        ],
    ]:
        route(g, points, sw=2.5)
    label(g, 930.3, 686.4, "D", 20, anchor="middle")
    label(g, 1015, 609, "N_{B}", 20)
    label(g, 794.4, 776, "N_{B} PE Lanes", 18.5, anchor="middle")
    for x, y, s, w in [
        (20, 773, "Broadcast to N_{B} PE Lanes", 268),
        (475.2, 785.2, "Spatial Parallelism", 200),
        (872, 785.2, "State Update", 142),
    ]:
        label(g, x, y, s, 23, bold=True, width=w)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    defs = el(root, "defs")
    f = el(defs, "filter", id="shadow", x="-8%", y="-12%", width="120%", height="130%")
    el(f, "feGaussianBlur", **{"in": "SourceAlpha"}, stdDeviation=3.6)
    el(f, "feOffset", dx=1.6, dy=1.6)
    el(
        f,
        "feColorMatrix",
        type="matrix",
        values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .45 0",
    )
    m = el(f, "feMerge")
    el(m, "feMergeNode")
    el(m, "feMergeNode", **{"in": "SourceGraphic"})
    box(root, 0, 0, w, h, "white", "none")
    macro(group(root, "macro-pipeline"))
    micro(group(root, "micro-architecture"))
    g = group(root, "panel-captions")
    label(
        g,
        534,
        395.8,
        "(a) Three-stage macro-pipeline and tiling strategy.",
        35.8,
        "serif",
        False,
        anchor="middle",
    )
    label(
        g,
        534,
        824.4,
        "(b) Micro-architecture of state space update engine.",
        35.8,
        "serif",
        False,
        anchor="middle",
    )
    ET.indent(root)
    # XML indentation between math spans would create visible spaces.
    for span in root.iter("tspan"):
        span.tail = None
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
