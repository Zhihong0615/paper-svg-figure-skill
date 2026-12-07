"""Draw Figure 3 of CAIS. All dimensions are in reference-image pixels."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(
    paper="#fefefe",
    white="#ffffff",
    ink="#000000",
    navy="#263858",
    gray="#e7e6e6",
    edge="#cdcdcd",
    bus="#7f7f7f",
    blue="#5b9bd4",
    cyan="#47caff",
    ice="#d7f4ff",
    output="#deebf7",
    orange="#ed7d31",
    gold="#ffc000",
    cream="#fff2cc",
    green="#70ad47",
    leaf="#e2f0d9",
    rim="#bf9000",
    switch_face="#fde399",
    switch_top="#fde9ad",
    switch_side="#cbb779",
    port="#b7bdaf",
    column="#747070",
    red="#ff0000",
)
FONTS = dict(serif="Liberation Serif", sans="Liberation Sans")
LAYOUT = dict(
    width=1097,
    height=1078,
    gpu_x=(0, 219.5, 437, 653.2),
    stages=((0, 0), (-4.2, 308.3)),
    board_front=684.4,
    board_depth=164.7,
    board_width=170.2,
    switch_x=207.6,
    switch_y=427.4,
    switch_width=705.5,
)
# Word origins preserve the justified spacing of the typeset text boxes.
WORD_ORIGINS = {
    "(a) Two Comp-Comm Operation in Tensor Parallelism": (
        220.8,
        262.1,
        323.3,
        503.3,
        640.5,
        672.0,
        764.9,
    ),
    "(b) High-Level Workflow of Compute-Aware In-Switch Computing": (
        131.0,
        175.0,
        323.1,
        456.5,
        488.9,
        703.9,
        834.5,
    ),
    "When multiple reduction": (273.6, 334.8, 417.0),
    "requests write the same data, we compute the": (
        90.1,
        169.7,
        222.3,
        256.0,
        308.3,
        357.9,
        390.3,
        473.4,
    ),
    "sum at switch, only transfer the result to GPU": (
        90.0,
        132.5,
        154.3,
        223.3,
        268.3,
        341.5,
        374.1,
        429.1,
        452.1,
    ),
    "When multiple load requests read": (745.7, 805.1, 885.6, 930.1, 1009.8),
    "the same data, we merge load requests at switch,": (
        614.1,
        646.8,
        698.3,
        747.1,
        778.8,
        840.0,
        883.8,
        962.3,
        984.5,
    ),
    "only load from GPU for one time": (613.8, 658.8, 702.6, 751.3, 801.4, 832.5, 870.5),
}
P = PALETTE


def el(g, tag, **attrs):
    return ET.SubElement(g, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(g, name, dx=0, dy=0):
    return el(g, "g", id=name, transform=f"translate({dx} {dy})")


def rect(g, x, y, w, h, fill="none", stroke="none", sw=1, rx=0):
    return el(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=rx,
        fill=P.get(fill, fill),
        stroke=P.get(stroke, stroke),
        stroke_width=sw,
    )


def line(g, pts, c="ink", sw=1):
    return el(
        g,
        "polyline",
        points=" ".join(f"{x},{y}" for x, y in pts),
        fill="none",
        stroke=P[c],
        stroke_width=sw,
        stroke_linejoin="round",
    )


def poly(g, pts, c, edge="none", sw=1):
    return el(
        g,
        "polygon",
        points=" ".join(f"{x},{y}" for x, y in pts),
        fill=P[c],
        stroke=P.get(edge, edge),
        stroke_width=sw,
    )


def oval(g, x, y, rx, ry, fill, stroke="none", sw=1):
    return el(
        g,
        "ellipse",
        cx=x,
        cy=y,
        rx=rx,
        ry=ry,
        fill=P.get(fill, fill),
        stroke=P.get(stroke, stroke),
        stroke_width=sw,
    )


def label(g, x, y, s, size=22.4, style="", color="ink", anchor="start"):
    t = el(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS["serif"],
        font_size=size,
        fill=P[color],
        font_weight="bold" if "b" in style else "normal",
        font_style="italic" if "i" in style else "normal",
        text_anchor=anchor,
    )
    if s in WORD_ORIGINS:
        t.set("text-anchor", "start")
        for word, origin in zip(s.split(), WORD_ORIGINS[s]):
            el(t, "tspan", x=origin).text = word + " "
    else:
        t.text = s
    return t


def arrow(g, pts, c, sw=2.8, head=11):
    import math

    x, y = pts[-1]
    dx, dy = x - pts[-2][0], y - pts[-2][1]
    length = math.hypot(dx, dy)
    u, v = dx / length, dy / length
    bx, by = x - head * u, y - head * v
    line(g, pts[:-1] + [(bx + u, by + v)], c, sw)
    poly(
        g,
        [
            (x, y),
            (bx - 0.43 * head * v, by + 0.43 * head * u),
            (bx + 0.43 * head * v, by - 0.43 * head * u),
        ],
        c,
    )


def tile(g, x, y, w, h, warm=False, slant=0):
    outline, lower, upper = ("orange", "gold", "cream") if warm else ("blue", "cyan", "ice")
    pts = [(x, y), (x + w, y), (x + w - slant, y + h), (x - slant, y + h)]
    poly(g, pts, upper)
    poly(g, [(x - slant / 2, y + h / 2), (x + w - slant / 2, y + h / 2), *pts[2:]], lower)
    el(
        g,
        "polygon",
        points=" ".join(f"{a},{b}" for a, b in pts),
        fill="none",
        stroke=P[outline],
        stroke_width=3.8,
    )


def kernel(g, warm):
    x = 602 if warm else 78
    w = 447
    rect(g, x, 46.5, w, 69.5, "white", "orange" if warm else "blue", 1.9, 12)
    label(
        g,
        819.4 if warm else 296.17,
        39.2,
        "AG-GEMM" if warm else "GEMM-RS",
        27,
        "bi",
        anchor="middle",
    )
    for j, s in enumerate(("GEMM", "Kernel")):
        label(
            g,
            x + (46.65 if j == 0 else 45.88),
            74.2 + j * 26.9,
            s,
            22.55 if j == 0 else 22.24,
            "i",
            anchor="middle",
        )
    for j in range(4):
        tx = ((708.4, 759.25, 809.45, 859.8) if warm else (182.5, 233.42, 283.56, 334.12))[j]
        ty = 71.95 if warm else 70.58
        tile(g, tx, ty, 40.6, 36.95, warm)
        label(
            g,
            tx + (20.1 if warm else 20.7),
            66.2 if warm else 66.85,
            f"TB{j + 4 * warm}",
            22.2,
            anchor="middle",
        )
    for j, s in enumerate(("Comp", "Comm")):
        label(g, x + 346 + j * 0.4, 75.9 + j * 24.3, s, 22.28, anchor="middle")
        rect(
            g,
            x + 389.5,
            (59.5 if warm else 60.2) + j * 25.25,
            40.5,
            17.8,
            ("cream", "gold")[j] if warm else ("ice", "cyan")[j],
            "edge",
            0.6,
        )


# Measured cell boundaries, label centers and baselines for the two matrix products.
# For a column partition the boundaries are x coordinates, for a row partition y.
MATRICES = {
    "A": (
        (79.1, 125.1, 121.95, 120.8),
        "columns",
        (109.3, 139.5, 170.2),
        "paper",
        (94.94, 126.52, 156.5, 187.82),
        (193.6, 193.7, 193.8, 193.5),
        139.86,
    ),
    "B": (
        (236.54, 125.1, 124.26, 121.3),
        "rows",
        (155.24, 185.47, 215.68),
        "white",
        (301.75, 301.75, 301.52, 301.16),
        (149.18, 179.82, 210.18, 240.42),
        300.52,
    ),
    "C": (
        (400.46, 125.1, 124.26, 120.72),
        "rows",
        (155.24, 184.89, 215.68),
        "output",
        (465.28, 465.17, 465.05, 464.93),
        (149.1, 179.2, 209.5, 240.2),
        460.35,
    ),
    "D": (
        (602.02, 123.36, 124.35, 121.27),
        "rows",
        (153.53, 183.75, 213.89),
        "cream",
        (664.43, 664.32, 664.55, 664.2),
        (147.14, 177.81, 208.39, 238.36),
        669.2,
    ),
    "E": (
        (767.82, 123.29, 122.4, 120.77),
        "columns",
        (798.57, 828.78, 859.49),
        "paper",
        (782.96, 814.24, 844.51, 875.84),
        (193.45,) * 4,
        829.25,
    ),
    "F": (
        (929.89, 123.28, 121.95, 120.78),
        "columns",
        (960.06, 990.2, 1020.4),
        "white",
        (944.9, 976.28, 1006.55, 1037.7),
        (193.15, 192.85, 193.45, 193.15),
        987.82,
    ),
}


def matrix(parent, name, spec):
    bounds, axis, dividers, fill, centers, baselines, caption_x = spec
    g = group(parent, "matrix-" + name)
    x, y, w, h = bounds
    stroke = "navy" if axis == "columns" else "ink"
    sw = 1.27 if axis == "columns" else 1.18
    rect(g, x, y, w, h, fill, stroke, sw)
    for pos in dividers:
        points = [(pos, y), (pos, y + h)] if axis == "columns" else [(x, pos), (x + w, pos)]
        line(g, points, stroke, sw)
    for i, (cx, cy) in enumerate(zip(centers, baselines)):
        label(g, cx, cy, name + str(i), 22.2, anchor="middle")
    label(g, caption_x, 268.2, "Mat " + name, 22.28, anchor="middle")


def panel_a(root):
    g = group(root, "tensor-parallel-operations")
    for warm in (False, True):
        kernel(group(g, "ag-gemm" if warm else "gemm-rs"), warm)
    for name, spec in MATRICES.items():
        matrix(g, name, spec)
    for x, s in [(219, "×"), (378, "="), (748, "×"), (909, "=")]:
        label(
            g,
            x + (0 if s == "×" else 0.5),
            197.7 if s == "×" else 196,
            s,
            32 if s == "×" else 29.5,
            "b",
            anchor="middle",
        )
    for i, y in enumerate((141.9, 171.5, 202.3, 232.5)):
        line(g, [(483, y), (529.7, y)], sw=3)
        right_y = (141.37, 171.59, 202.32, 231.91)[i]
        line(g, [(593.5, right_y), (640.7, right_y)], sw=3)
        label(g, 561.5, (147.8, 176.2, 207.2, 235.3)[i], "GPU" + str(i), anchor="middle")
    label(
        g,
        564,
        300.0,
        "(a) Two Comp-Comm Operation in Tensor Parallelism",
        29.65,
        "b",
        anchor="middle",
    )


def callouts(root):
    g = group(root, "merge-explanations")
    specs = [
        (
            79.6,
            318.3,
            430.5,
            "blue",
            "Merge Reduction:",
            274,
            (
                "When multiple reduction",
                "requests write the same data, we compute the",
                "sum at switch, only transfer the result to GPU",
            ),
        ),
        (
            604.2,
            317.6,
            450.2,
            "orange",
            "Merge Load:",
            746,
            (
                "When multiple load requests read",
                "the same data, we merge load requests at switch,",
                "only load from GPU for one time",
            ),
        ),
    ]
    for x, y, w, c, title, tx, lines in specs:
        rect(g, x, y, w, 89.45, "white", c, 3.2, 7)
        by = 344 if c == "orange" else 343
        label(g, x + 10, by - 0.25, title, 22.78 if c == "blue" else 22.4, "b", c)
        for i, s in enumerate(lines):
            label(g, tx if not i else x + 10, by + i * 26.6 - 0.3, s, 22.2)
    for d, c, head in [
        (
            "M139.5 408 C150 462 173 476 216 491",
            "blue",
            [(207, 480), (224, 494), (206, 495), (215, 491)],
        ),
        (
            "M997 407 C986 456 966 474 921 490",
            "orange",
            [(927, 479), (914, 492), (932, 494), (923, 490)],
        ),
    ]:
        el(g, "path", d=d, fill="none", stroke=P[c], stroke_width=3)
        poly(g, head, c)


def slab(g, x, y, w, h, fill, edge="none", sw=1):
    """A horizontal strip in the GPU board's oblique projection."""
    poly(g, [(x, y), (x + w, y), (x + w - h, y + h), (x - h, y + h)], fill, edge, sw)


def board(g, i, merged):
    x, y, w, h = 84.5, LAYOUT["board_front"], LAYOUT["board_width"], LAYOUT["board_depth"]
    rect(g, x, y, w, 7, "white", "navy", 1.2)
    poly(
        g,
        [(x + w, y), (x + w + h, y - h), (x + w + h, y - h + 7), (x + w, y + 7)],
        "edge",
        "navy",
        1.2,
    )
    slab(g, x + h, y - h, w, h, "white", "navy", 1.3)
    for sx, sy, ww, hh, c in [
        (252, 522.6, 156, 64.6, "gray"),
        (185.7, 589.6, 156.2, 20.1, "bus"),
        (162.6, 612.7, 158.6, 66.9, "gray"),
    ]:
        slab(g, sx, sy, ww, hh, c)
    for j, (sx, c, s) in enumerate(
        [(136.7, "output", f"C{i}"), (186.4, "white", "……"), (236.8, "cream", f"D{i}")]
    ):
        sx += (0, 0, -0.25, 0.3)[i]
        slab(g, sx, 644.9, 41.7, 27.4, c, "ink", 1.9)
        if j == 1:
            label(g, sx - 17.65, 666.4, "……", 16.9, "i")
        else:
            tx = ((124.1, 127.1, 124.1, 124.2) if j == 0 else (228, 230.7, 228.1, 228.25))[i]
            label(g, tx, 666.2, s, 22.1, "i")
    # The connector cylinders overlay the SM and terminate on the gray bus.
    label(g, 245.6, 549.35, "SM", 22.9, "i")
    for j, sx in enumerate((294.05, 350.9)):
        sx += ((0, 0.3, 0.1, 5.4) if j == 0 else (0, -2.7, 0.2, 5))[i] + 1.4 * merged
        tile(g, sx, 528.65 + (i == 3) * 0.7, 42, 27.4, bool(j), 27.4)
        tx = ((302.25, 304.1, 303.1, 308.3) if j == 0 else (360.6, 362.2, 360.95, 365.9))[i]
        label(g, tx + 1.45 * merged, 517.65, "TB" + str(i + 4 * j), 22.1, "i")
    label(g, (194.1, 180.65, 180.2, 169.1)[i], 639.4 if i == 0 else 638.35, "Memory", 21.9, "i")
    label(g, 140.5, 710.4, "GPU " + str(i), 22.1)


def connector(g, cx):
    tube = el(g, "g", opacity=".40")
    el(
        tube,
        "path",
        d=f"M{cx - 23} 456 a23 9 0 0 1 46 0 v145 a23 9 0 0 1 -46 0 Z",
        fill=P["column"],
    )
    oval(g, cx, 601.7, 23, 8, "port", "navy", 1.2).set("stroke-dasharray", "32 6 12 5")


def routes(g, i, merged):
    kernel_dx = (0, -4.3, 0, 5.7)[i] + 1.4 * merged
    cx = (246.4, 246, 245.7, 245.8)[i]
    redx = (230.4, 230.3, 229.3, 230.1)[i]
    loadx = (250.4, 247.3, 246.7, 249.1)[i]
    connector(g, cx)
    if i == 0:
        arrow(g, [(287, 556.4), (278.9, 567.1), (215.5, 567.1), (137.5, 645.3)], "ink", 2.5, 14)
    else:
        line(
            g,
            [
                (287 + kernel_dx, 556.4),
                (280 + kernel_dx, 568),
                (269 + kernel_dx, 568),
                (redx, 601.5),
            ],
            "blue",
            2.9,
        )
    if i == 3:
        arrow(g, [(271, 644.5), (363, 556.8)], "ink", 2.5, 14)
    else:
        arrow(
            g,
            [
                (loadx, 602),
                (loadx + 27.5, 574.5),
                (341 + kernel_dx, 574.5),
                (359.3 + kernel_dx, 557),
            ],
            "orange",
            2.8,
            14,
        )
    label(g, 284.8 + kernel_dx, 570.55, "red", 22.4, "bi", "blue")
    label(g, 357.3 + kernel_dx, 574.0, "ld", 22.4, "bi", "orange")


def switch_network(g, merged):
    xs = LAYOUT["gpu_x"]
    for i in range(1, 4):
        x = xs[i] + (230.3, 229.3, 230.1)[i - 1]
        level = (0, 462.7, 455.5, 448.6)[i]
        endx = (0, 241.7, 235.3, 230.4)[i]
        line(g, [(x, 602), (x, level), (endx, level)], "blue", 2.9)
        if not merged:
            tip = 191 - i * 13
            arrow(
                g,
                [
                    (endx, level),
                    (endx, 602),
                    (endx - (21 - (i - 1) * 5), 623 - (i - 1) * 5),
                    (tip + 21, 623 - (i - 1) * 5),
                    (tip - 1, 644.7),
                ],
                "blue",
                2.9,
                13,
            )
    for i, (x, h) in enumerate(zip((250.4, 466.8, 683.7), (421.2, 429.1, 439.6))):
        dest = 911.6 - i * 8.6
        line(g, [(x, 602), (x, h), (dest, h)], "orange", 2.9)
        if not merged:
            yy = 615.1 + i * 4.8
            line(
                g,
                [
                    (dest, h),
                    (dest, 602),
                    (dest - (yy - 602), yy),
                    (943 - i * 17, yy),
                    (913 - i * 11, 644.5),
                ],
                "orange",
                2.9,
            )
    sx, sy, w = LAYOUT["switch_x"], LAYOUT["switch_y"], LAYOUT["switch_width"]
    faces = el(g, "g", opacity=".51")
    poly(faces, [(sx, sy), (sx + 15, sy - 15), (sx + w + 15, sy - 15), (sx + w, sy)], "switch_top")
    rect(faces, sx, sy, w, 44.8, "switch_face")
    poly(
        faces,
        [(sx + w, sy), (sx + w + 15, sy - 15), (sx + w + 15, sy + 29.8), (sx + w, sy + 44.8)],
        "switch_side",
    )
    # A translucent amber chassis leaves the individual internal routes visible.
    for pts in [
        [
            (sx, sy),
            (sx + 15, sy - 15),
            (sx + w + 15, sy - 15),
            (sx + w + 15, sy + 29.8),
            (sx + w, sy + 44.8),
            (sx, sy + 44.8),
            (sx, sy),
            (sx + w, sy),
            (sx + w + 15, sy - 15),
        ],
        [(sx + w, sy), (sx + w, sy + 44.8)],
    ]:
        line(g, pts, "rim", 1.15)
    label(g, 563.8, 445.5, "Switch", 22.24, "bi", anchor="middle")
    label(g, 570.3, 490.6, "Inter-Chip Link", 22.17, "bi", anchor="middle")
    if merged:
        for x, y in [(236.4, 456), (903, 434)]:
            oval(g, x, y, 14.5, 13.7, "leaf", "green", 3.5)
            label(g, x, y + 7.6, "M", anchor="middle")
        arrow(
            g, [(236.4, 470), (236.4, 602), (220, 618), (188, 618), (162.2, 645)], "green", 2.9, 15
        )
        line(g, [(903, 448), (903, 602), (885, 620.7), (925.5, 620.7), (901, 645)], "green", 2.9)
    else:
        for x, y in [(236.3, 494.7), (903.8, 491.7)]:
            oval(g, x, y, 11.7, 4.8, "none", "red", 1.8).set("stroke-dasharray", "7 2")


def workflow(root):
    for stage, (sx, sy) in enumerate(LAYOUT["stages"]):
        g = group(root, ("individual-requests", "merged-requests")[stage], sx, sy)
        for i, dx in enumerate(LAYOUT["gpu_x"]):
            device = group(g, f"stage-{stage}-gpu-{i}", dx, 0)
            board(device, i, bool(stage))
            routes(device, i, bool(stage))
        switch_network(g, bool(stage))
    g = group(root, "workflow-annotations")
    el(
        g,
        "path",
        d="M95 465 C54.5 465 21.8 557.4 21.8 671.8 C21.8 762.5 43.4 839 77 862 L77 872 L95 859 L77 835 L77 845 C44.8 819.3 21.8 750.7 21.8 671.8 C21.8 567.9 54.5 484 95 484 Z",
        fill="url(#turn-fill)",
        stroke=P["green"],
        stroke_width=3.8,
    )
    for x, y, prefix, suffix, c in [
        (40, 559.5, "Reduction", " Inst.", "blue"),
        (50, 586, "(Push", " Mode)", "blue"),
        (59, 612.8, "Write", " Data", "blue"),
        (975, 639.3, "Load", " Inst.", "orange"),
        (970, 666, "(Pull", " Mode)", "orange"),
        (972, 692.8, "Read", " Data", "orange"),
    ]:
        t = label(g, x, y, prefix, 22.4, "bi", c)
        span = el(t, "tspan", fill=P["ink"], font_weight="normal")
        span.set("dx", "4.8")
        span.text = suffix.lstrip()
    label(
        g,
        555,
        1051.3,
        "(b) High-Level Workflow of Compute-Aware In-Switch Computing",
        29.53,
        "b",
        anchor="middle",
    )


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    el(root, "title").text = "The System Architecture of CAIS"
    defs = el(root, "defs")
    shading = el(defs, "linearGradient", id="turn-fill", x1="0", x2="0", y1="0", y2="1")
    for offset, color in [
        ("0%", "#b6c1ae"),
        ("45%", "#b6c1ae"),
        ("55%", P["leaf"]),
        ("100%", P["leaf"]),
    ]:
        el(shading, "stop", offset=offset, stop_color=color)
    rect(root, 0, 0, w, h, "white")
    panel_a(root)
    workflow(root)
    callouts(root)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
