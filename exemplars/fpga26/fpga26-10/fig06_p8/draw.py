"""Draw the experimental flows and gsum control/data-flow graphs in Figure 6."""

from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", frontend="#808000", backend="#0000FF")
FONTS = dict(code="DejaVu Serif", flow="DejaVu Sans", panel="Liberation Serif")
LAYOUT = dict(
    width=1963,
    height=844,
    flow_spacing=163.41,
    box_width=78.26,
    box_height=41.41,
    flow_stroke=5.106,
    graph_stroke=1.247,
    label_inset=9.96,
    instruction_indent=5.60,
    first_baseline=18.93,
)
# Each block has a frame (left, top, width, height), an optional T/F footer,
# and one instruction per line. The indentation is applied by the renderer.
LEGUP_BLOCKS = {
    0: (
        (776.62, 39.58, 128.26, 47.31),
        False,
        """%0:
br label %1""",
    ),
    1: (
        (601.68, 110.72, 478.15, 188.02),
        True,
        """%1:
1:
%s.02 = phi i32 [ 0, %0 ], [ %s.1, %10 ]
%i.01 = phi i32 [ 0, %0 ], [ %11, %10 ]
%scevgep = getelementptr i32, i32* %a, i32 %i.01
%2 = load i32, i32* %scevgep, align 4
%3 = icmp sgt i32 %2, -1
br i1 %3, label %4, label %10""",
    ),
    4: (
        (602.76, 322.19, 286.39, 159.38),
        False,
        """%4:
4:
%5 = mul nsw i32 %2, %2
%6 = mul nsw i32 %5, %2
%7 = mul nsw i32 %6, %2
%8 = mul nsw i32 %7, %2
%9 = add nsw i32 %s.02, %8
br label %10""",
    ),
    10: (
        (604.57, 506.28, 383.51, 150.66),
        True,
        """%10:
10:
%s.1 = phi i32 [ %9, %4 ], [ %s.02, %1 ]
%11 = add nsw i32 %i.01, 1
%exitcond = icmp eq i32 %11, 1000
br i1 %exitcond, label %12, label %1""",
    ),
    12: (
        (605.45, 678.02, 329.97, 84.67),
        False,
        """%12:
12:
%s.1.lcssa = phi i32 [ %s.1, %10 ]
ret i32 %s.1.lcssa""",
    ),
}

HACE_BLOCKS = {
    2: (
        (1272.18, 21.31, 128.47, 47.40),
        False,
        """%2:
br label %3""",
    ),
    3: (
        (1126.86, 114.86, 419.11, 431.59),
        True,
        """%3:
3:
%4 = phi i10 [ %45, %40 ], [ 0, %2 ]
%5 = phi i32 [ %41, %40 ], [ 0, %2 ]
%6 = zext i10 %4 to i32
%7 = or i32 0, %6
%8 = mul i32 %7, 4
%9 = add i32 %0, %8
%10 = ashr i32 %9, 2
%11 = trunc i32 %10 to i10
%12 = zext i10 %11 to i32
%13 = getelementptr i32, i32* %1, i32 %12
%14 = load i32, i32* %13, align 4
%15 = zext i32 %14 to i64
%16 = icmp sgt i32 %14, 3
%17 = and i1 true, %16
%18 = icmp eq i1 %16, false
%19 = icmp eq i1 %17, false
%20 = and i1 true, %18
%21 = and i1 %19, %20
br i1 %21, label %40, label %22""",
    ),
    40: (
        (1564.92, 432.83, 376.69, 319.32),
        True,
        """%40:
40:
%41 = phi i32 [ %39, %22 ], [ %5, %3 ]
%42 = zext i10 %4 to i11
%43 = or i11 0, %42
%44 = add i11 %43, 1
%45 = trunc i11 %44 to i10
%46 = zext i11 %44 to i32
%47 = icmp eq i32 %46, 1000
%48 = and i1 true, %47
%49 = icmp eq i1 %47, false
%50 = icmp eq i1 %48, false
%51 = and i1 true, %49
%52 = and i1 %50, %51
br i1 %48, label %53, label %3""",
    ),
    22: (
        (1584.62, 26.74, 275.66, 384.18),
        False,
        """%22:
22:
%23 = add i32 %14, 3
%24 = zext i32 %23 to i64
%25 = mul i64 %24, %15
%26 = trunc i64 %25 to i32
%27 = add i32 %26, 5
%28 = zext i32 %27 to i64
%29 = mul i64 %28, %15
%30 = trunc i64 %29 to i32
%31 = add i32 %30, 7
%32 = zext i32 %31 to i64
%33 = mul i64 %32, %15
%34 = trunc i64 %33 to i32
%35 = add i32 %34, 12
%36 = zext i32 %35 to i64
%37 = mul i64 %36, %15
%38 = trunc i64 %37 to i32
%39 = add i32 %5, %38
br label %40""",
    ),
    53: (
        (1401.22, 685.57, 130.97, 66.11),
        False,
        """%53:
53:
ret i32 %41""",
    ),
}


# Each route lists bends in reading order, from its source to its arrow tip.
LEGUP_ROUTES = [
    [(840.75, 86.9), (840.75, 110.5)],
    [(745.96, 298.8), (745.96, 322.1)],
    [(745.96, 481.5), (745.96, 504.9)],
    [(930.65, 297.6), (930.65, 504.9)],
    [(721.21, 656.2), (721.21, 679.4)],
    [(987.9, 642.8), (1009.54, 642.8), (1009.54, 300.4)],
]
HACE_ROUTES = [
    [(1336.41, 68.8), (1336.41, 114.5)],
    [(1231.64, 547.0), (1231.64, 562.4), (1563.3, 562.4)],
    [(1545.4, 530.6), (1553.68, 530.6), (1553.68, 224.6), (1583.6, 224.6)],
    [(1704.8, 411.2), (1704.8, 431.7)],
    [(1565.0, 730.0), (1535.3, 730.0)],
    [(1847.23, 752.1), (1847.23, 762.84), (1144.4, 762.84), (1144.4, 548.3)],
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def frame(parent, x, y, width, height, color, weight):
    element(
        parent,
        "rect",
        x=x,
        y=y,
        width=width,
        height=height,
        fill="none",
        stroke=color,
        stroke_width=weight,
    )


# Advances of the source graph's proportional serif type in em units.
# Keep a whole instruction in a single editable text element.
ADVANCES = {
    " ": 0.319189,
    "%": 0.964713,
    "*": 0.482037,
    ",": 0.319814,
    "-": 0.326594,
    ".": 0.323377,
    "0": 0.641686,
    "1": 0.640787,
    "2": 0.641509,
    "3": 0.641327,
    "4": 0.640328,
    "5": 0.639613,
    "6": 0.64087,
    "7": 0.640264,
    "8": 0.640211,
    "9": 0.64005,
    ":": 0.321692,
    "=": 0.854761,
    "[": 0.375414,
    "]": 0.375254,
    "a": 0.588563,
    "b": 0.643854,
    "c": 0.535781,
    "d": 0.642199,
    "e": 0.587478,
    "f": 0.374288,
    "g": 0.641895,
    "h": 0.641454,
    "i": 0.320236,
    "l": 0.318802,
    "m": 0.964411,
    "n": 0.644309,
    "o": 0.590417,
    "p": 0.642225,
    "q": 0.641021,
    "r": 0.480882,
    "s": 0.534893,
    "t": 0.425463,
    "u": 0.642803,
    "v": 0.595187,
    "w": 0.860012,
    "x": 0.587911,
    "z": 0.531055,
}


def label(parent, x, y, content, face, size, **attrs):
    if face == "code" and len(content) > 1:
        positions = []
        for char in content:
            positions.append(f"{round(x * 4) / 4:.2f}")
            x += ADVANCES.get(char, 0.54) * size
        x = " ".join(positions)
    element(
        parent,
        "text",
        x=x,
        y=y if face == "flow" else round(y),
        font_family=FONTS[face],
        font_size=size,
        **attrs,
    ).text = content


def points(coords):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in coords)


def arrow(parent, route, thick=False):
    x, y = route[-1]
    dx, dy = x - route[-2][0], y - route[-2][1]
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length
    depth, radius = (19.25, 11.11) if thick else (12.46, 4.36)
    bx, by = x - depth * ux, y - depth * uy
    element(
        parent,
        "polyline",
        points=points(route[:-1] + [(bx, by)]),
        fill="none",
        stroke=PALETTE["ink"],
        stroke_width=LAYOUT["flow_stroke"] if thick else 0.935,
    )
    element(
        parent,
        "polygon",
        points=points(
            [(x, y), (bx - uy * radius, by + ux * radius), (bx + uy * radius, by - ux * radius)]
        ),
        stroke=PALETTE["ink"],
        stroke_width=1.28,
    )


def graph(parent, name, blocks, routes, size, leading):
    group = element(parent, "g", id=name)
    edges = element(group, "g", id=name + "-edges")
    for route in routes:
        arrow(edges, route)
    for number, (bounds, conditional, listing) in blocks.items():
        block = element(group, "g", id=f"{name}-block-{number}")
        x, y, w, h = bounds
        frame(block, *bounds, PALETTE["ink"], LAYOUT["graph_stroke"])
        entries = listing.splitlines()
        for i, instruction in enumerate(entries):
            indent = i >= 2 or (i == 1 and len(entries) == 2)
            tx = x + LAYOUT["label_inset"] + indent * LAYOUT["instruction_indent"]
            label(
                block,
                tx,
                y + LAYOUT["first_baseline"] * (leading / 18.679) + i * leading,
                instruction,
                "code",
                size,
            )
        if conditional:
            footer = y + h - 28.68
            for start, end in [
                ((x, footer), (x + w, footer)),
                ((x + w / 2, footer), (x + w / 2, y + h)),
            ]:
                element(
                    block,
                    "line",
                    x1=start[0],
                    y1=start[1],
                    x2=end[0],
                    y2=end[1],
                    stroke=PALETTE["ink"],
                    stroke_width=LAYOUT["graph_stroke"],
                )
            for flag, fraction in [("T", 0.25), ("F", 0.75)]:
                label(
                    block,
                    x + w * fraction,
                    footer + 18.94,
                    flag,
                    "code",
                    size,
                    text_anchor="middle",
                )


def workflow(parent, tool, offset, first_step):
    row = element(parent, "g", id="flow-" + tool.lower(), transform=f"translate(0 {offset})")
    for x, y, color in [
        (134.81, 512.34, "frontend"),
        (267.52, 512.34, "ink"),
        (406.70, 468.33, "backend"),
        (406.70, 555.94, "backend"),
    ]:
        frame(
            row,
            x,
            y,
            LAYOUT["box_width"],
            LAYOUT["box_height"],
            PALETTE[color],
            LAYOUT["flow_stroke"],
        )
    for start, end in [
        ((89.19, 532.84), (126.44, 532.84)),
        ((220.87, 532.84), (258.13, 532.84)),
        ((354.94, 532.84), (396.25, 491.54)),
        ((354.94, 532.84), (396.25, 574.14)),
        ((495.5, 488.83), (553.91, 488.83)),
        ((495.5, 576.85), (553.91, 576.85)),
    ]:
        arrow(row, [start, end], True)
    for x, y, word in [
        (19.75, 524.8, "C/C++"),
        (26.04, 549.56, "code"),
        (142.58 if tool == "LegUp" else 140.19, 539.47, tool),
        (278.7, 539.47, "HACE"),
        (226.15, 567.53, ".v"),
        (411.06, 495.46, "Bambu"),
        (348.29, 598.58, ".mlir"),
        (424.03, 583.07, "Dyn."),
        (503.58, 599.72, ".v"),
    ]:
        label(row, x, round(y + offset) - offset, word, "flow", 19.813)
    for i, cy in enumerate([468.40, 558.12]):
        element(
            row,
            "circle",
            cx=513.23,
            cy=cy,
            r=9.88,
            fill="none",
            stroke=PALETTE["ink"],
            stroke_width=2.55,
        )
        label(row, 507.42, round(cy + 6.10 + offset) - offset, str(first_step + i), "flow", 18.012)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    element(svg, "title").text = "HACE experimental flows and gsum control/data-flow graphs"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    panel = element(svg, "g", id="experimental-flows")
    workflow(panel, "LegUp", 0, 1)
    workflow(panel, "Vivado", LAYOUT["flow_spacing"], 3)
    graph(svg, "legup-cdfg", LEGUP_BLOCKS, LEGUP_ROUTES, 17.433, 18.679)
    graph(svg, "hace-cdfg", HACE_BLOCKS, HACE_ROUTES, 17.463, 18.7105)
    marks = element(svg, "g", id="panel-labels")
    for x, text in [(286.4, "(a)"), (840.1, "(b)"), (1533.8, "(c)")]:
        label(marks, x, 817.28, text, "panel", 33.21, font_weight="bold", text_anchor="middle")
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
