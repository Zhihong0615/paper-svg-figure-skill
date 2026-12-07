"""Rebuild Oaken Figure 10 from editable table, matrix, and routing primitives."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(
    white="#FFFFFF",
    black="#000000",
    text="#262626",
    head="#3F3F3F",
    light="#F2F2F2",
    gray="#D8D8D8",
    blue="#5B9AD4",
    sky="#9CC3E4",
    orange="#F4B183",
    yellow="#FFD864",
    cream="#FFF2CC",
    peach="#FBE4D4",
    amber="#FDE499",
    salmon="#F6CAAC",
    red="#BF0000",
)
FONTS = dict(body="Lato", title="Inter", number="DejaVu Sans")

# Measured spacing in canvas units. Each text run stays editable as one label.
# The position of a space is included so SVG text selection preserves whole words.
TRACKING = {
    "Dense Management Table": [
        0,
        19.1,
        35.2,
        51.6,
        65.1,
        82,
        89.8,
        116.3,
        132.2,
        149.3,
        164.4,
        180.1,
        196.5,
        222.1,
        238.2,
        256,
        266,
        272.7,
        289.8,
        305.2,
        322.7,
        330.1,
    ],
    "Sparse Management Table": [
        0,
        16.5,
        34,
        49.9,
        58.8,
        73.3,
        90,
        97.6,
        124.5,
        140.4,
        157.5,
        172.6,
        188.3,
        204.8,
        230.3,
        246.4,
        264.3,
        274,
        280.9,
        298,
        313.5,
        330.9,
        338.3,
    ],
    "Memory Layout": [0, 26.7, 43.7, 69, 86.3, 96.7, 112, 119.8, 133.4, 148.2, 164.5, 181.4, 198.7],
    "Token 1": [0, 15.9, 31.8, 45.8, 61.4, 78, 84],
    "Token 2": [0, 15.9, 31.8, 45.8, 61.4, 78, 84.3],
    "Layer 1": [0, 14.1, 27.4, 42.3, 58.1, 68, 74.9],
    "Head 1": [0, 20.1, 36, 50.1, 66, 72.8],
    "Address": [0, 19, 36, 52.4, 64, 79.4, 91.4],
    "Xfer Size": [0, 17.5, 27.6, 43.5, 54, 60.6, 76.1, 83.3, 96.6],
    "Sequence": [0, 14.5, 30, 46.2, 62.5, 78.1, 93.5, 106.5],
    "Length": [0, 13.8, 29.3, 45.4, 59.5, 70.3],
    "Page": [0, 16.6, 31.4, 45.8],
}
LAYOUT = dict(
    size=(1039, 530),
    token_x=[128.7, 152.1, 175.7, 199.3, 223.1],
    register_x=[385.9, 517, 650.2],
    page_x=[748.5, 804.56, 859.56, 916.1, 973.13],
    dense_y=[56.59, 87.2, 118.7, 149.05, 179.18, 209.44, 246.7],
    sparse_y=[318.52, 350, 379.6, 409.24, 438.77, 469.9, 504.8],
)
TOKENS = [
    (
        "sky",
        [152.4, 178, 203.8, 229.3, 254.9],
        {(0, 1): "orange", (1, 3): "orange", (2, 0): "yellow", (3, 2): "yellow"},
    ),
    ("blue", [292.8, 318.7, 344.8, 370.7, 396.7], {(1, 2): "orange", (2, 0): "yellow"}),
]
REGISTERS = [
    ("Dense", ["0x0000", "0x0004", "0x0008", "0x000C"], ["0x04"] * 4),
    ("Sparse", ["0x1000", "0x1002", "0x1004", "0x1005"], ["0x02", "0x02", "0x01", "0x01"]),
]
PAGE_ROWS = ["soss", "ssso", "ysss", "ssys", "bbbb", "bbob", "ybbb", "bbbb", "wwww"]
PAGE_COLORS = dict(s="sky", o="orange", y="yellow", b="blue", w="white")


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(g, x, y, w, h, fill, stroke=None, sw=1.15):
    attrs = dict(x=x, y=y, width=w, height=h, fill=PALETTE.get(fill, "none"))
    if stroke:
        attrs.update(stroke=PALETTE[stroke], stroke_width=sw)
    return element(g, "rect", **attrs)


def line(g, x, y, xx, yy, width=1.15):
    element(g, "line", x1=x, y1=y, x2=xx, y2=yy, stroke=PALETTE["black"], stroke_width=width)


def label(g, value, x, y, size, width=1, kind="body", color="black", rotation=0, tracking=None):
    t = element(
        g,
        "text",
        transform=f"translate({x} {y}) rotate({rotation}) scale({width} 1)",
        font_family=FONTS[kind],
        font_size=size,
        text_anchor="start",
        font_weight="bold" if kind == "title" else "normal",
        fill=PALETTE[color],
    )
    positions = TRACKING.get(value) if tracking is None else tracking
    if positions:
        t.set("x", " ".join(f"{offset / width:.3f}" for offset in positions))
    t.text = value


def cells(g, xs, ys, colors):
    for r, row in enumerate(colors):
        for c, color in enumerate(row):
            rect(g, xs[c], ys[r], xs[c + 1] - xs[c], ys[r + 1] - ys[r], color, "black")


def dots(g, x, y, gap=9):
    for i in range(3):
        element(g, "circle", cx=x, cy=y + i * gap, r=2.05)


def records(g, xs, ys, styles, large=False):
    colors = {
        "warm": ("peach", "orange"),
        "muted": ("salmon", "orange"),
        "pale": ("cream", "amber"),
        "gold": ("cream", "yellow"),
        "soft": ("peach", "salmon"),
    }
    cells(g, xs, ys, [[colors[s][0], colors[s][1], colors[s][1]] for s in styles])
    for r in range(len(styles)):
        for c, value in enumerate(("idx", "g", "s")):
            center = (xs[c] + xs[c + 1]) / 2
            origin = center - ([16.4, 6.35, 5.35] if large else [15.4, 6.5, 4.7])[c]
            baseline = ys[r + 1] - ([3.6, 5.7, 5.8] if large else [4.4, 5.0, 5.3])[c]
            if large and r == 0 and c > 0:
                baseline -= 1.0
            size = ([26.09, 26.9, 26.58] if large else [24.05, 25.06, 25.1])[c]
            scale = ([0.908, 0.94, 0.955] if large else [0.951, 0.924, 0.866])[c]
            offsets = ([0, 7.2, 22.1] if large else [0, 6.7, 19.6]) if c == 0 else None
            label(
                g,
                value,
                origin,
                baseline,
                size,
                scale,
                color="text" if c == 0 else "black",
                tracking=offsets,
            )


def tokens(root):
    for i, (color, ys, marks) in enumerate(TOKENS):
        g = group(root, f"token-{i + 1}")
        cells(
            g,
            LAYOUT["token_x"],
            ys,
            [[marks.get((r, c), color) for c in range(4)] for r in range(4)],
        )
        for j, (name, x) in enumerate(zip((f"Token {i + 1}", "Layer 1", "Head 1"), (20, 29, 31.2))):
            label(g, name, x, (183 if i == 0 else 326) + 28 * j + 0.15, 28.47, 0.951)
        if i == 0:
            records(
                g,
                [236.4, 289.9, 308, 326],
                [152.4, 179, 203.8, 228.4, 253.3],
                ["warm", "warm", "pale", "pale"],
            )
        else:
            records(g, [236.4, 289.9, 307.1, 324.7], [319.8, 345, 370.4], ["muted", "pale"])
            dots(g, 175, 424)


def dimension(g, x, top, bottom, words):
    line(g, x, top, x, bottom, 2.14)
    for y, offset in [(top, 9), (bottom, -9)]:
        element(
            g,
            "path",
            d=f"M{x - 8.5} {y + offset} L{x} {y} l8.5 {offset}",
            fill="none",
            stroke=PALETTE["black"],
            stroke_width=2.2,
        )
    for i, word in enumerate(words):
        if word == "Page":
            label(
                g,
                word,
                x + 26.05,
                206 if top < 100 else 429,
                28.49,
                0.957,
                color="text",
                rotation=-90,
            )
        else:
            offset = 0 if top < 100 else 255.3
            label(
                g,
                word,
                x + 29.85 + 26.3 * i,
                [231.7, 214][i] + offset,
                28.49,
                0.957,
                color="text",
                rotation=-90,
            )


def registers(root):
    xs = LAYOUT["register_x"]
    for i, (name, address, transfers) in enumerate(REGISTERS):
        g = group(root, name.lower() + "-management")
        ys = LAYOUT[name.lower() + "_y"]
        label(
            g,
            name + " Management Table",
            351.9 if i == 0 else 346.6,
            42.15 if i == 0 else 303.15,
            28.02,
            1.018,
            "title",
        )
        cells(g, xs, ys, [["head"] * 2] + [[c] * 2 for c in ("light", "gray", "light", "gray")])
        for c, column in enumerate((["Address"] + address, ["Xfer Size"] + transfers)):
            for r, value in enumerate(column):
                if r == 0:
                    label(g, value, [400.6, 527.5][c], 82.2 + 262 * i, 29.79, 0.931, color="white")
                else:
                    baseline = (
                        [110.7, 140.7, 171.7, 201.7] if i == 0 else [371.7, 401.7, 431.7, 460.7]
                    )[r - 1]
                    offsets = [0, 13.6] + [26 + j * 13.8 for j in range(len(value) - 2)]
                    label(
                        g,
                        value,
                        [411.5, 556.5][c],
                        baseline + 0.4,
                        23.81,
                        0.984,
                        "number",
                        tracking=offsets,
                    )
        rect(g, xs[0], ys[5], xs[2] - xs[0], ys[6] - ys[5], None, "black")
        rect(g, xs[0], ys[1], xs[2] - xs[0], ys[5] - ys[1], None, "black", 3.4 if i == 0 else 3.8)
        dots(g, 516 if i == 0 else 517, 219 if i == 0 else 479.5)
        dimension(g, 664.2, 92 if i == 0 else 351, 243 if i == 0 else 498, ["Sequence", "Length"])


def pages(root):
    xs = LAYOUT["page_x"]
    g = group(root, "memory-layout")
    label(g, "Memory Layout", 756.2, 44.15, 28.02, 1.018, "title")
    ys = [59.1, 74.1, 96.3, 118.1, 139.68, 161.62, 183.57, 205.43, 227.13, 249, 271.7]
    cells(g, xs, ys, [["head"] * 4] + [[PAGE_COLORS[c] for c in row] for row in PAGE_ROWS])
    rect(g, xs[0], ys[1], xs[-1] - xs[0], ys[-1] - ys[1], None, "black", 3.2)
    rect(g, xs[0], 271.7, xs[-1] - xs[0], 37.6, None, "black")
    dots(g, 860, 282.4)
    ys = [309.5, 334.1, 358.95, 382.5]
    records(g, [748.7, 821, 841, 859.5], ys, ["warm", "gold", "soft"], True)
    records(g, [859.5, 933, 953, 973.5], ys, ["warm", "gold", "gold"], True)
    for top, bottom, split in [
        (382.5, 407.4, True),
        (407.4, 449.79, False),
        (449.79, 474.3, True),
        (476.55, 508.95, False),
    ]:
        cols = xs if split else [xs[0], xs[-1]]
        cells(g, cols, [top, bottom], [["white"] * (len(cols) - 1)])
    rect(g, 749.25, 309.5, 224.85, 164.45, None, "black", 3.65)
    dots(g, 860, 420)
    dots(g, 860, 483.5)
    dimension(g, 987.32, 70.6, 285.5, ["Page"])
    dimension(g, 987.32, 319, 477, ["Page"])


def routes(root):
    g = group(root, "selected-transfers")
    for x, y, w, h in [
        (129.5, 152.6, 94.6, 51.2),
        (236.7, 152.5, 90.1, 51.2),
        (386.1, 87.3, 264.1, 31.3),
        (386.1, 350, 264.1, 29.6),
        (748.6, 74, 224.7, 46.77),
        (748.6, 309.5, 224.7, 24.45),
    ]:
        rect(g, x, y, w, h, None, "red", 5.6)
    for path, tip, y in [
        ("M176.9 152.4 V103.7 H376.5", 386, 103.7),
        ("M650 103.7 H739", 748.5, 103.7),
        ("M327 179 H337.8 V364.7 H376.5", 386, 364.7),
        ("M650 364.7 H676.9 V320.9 H739", 748.5, 320.9),
    ]:
        element(
            g,
            "path",
            d=path,
            fill="none",
            stroke=PALETTE["red"],
            stroke_width=4.7,
            stroke_linejoin="round",
        )
        element(g, "path", d=f"M{tip} {y} l-10.6 -10.5 v21 Z", fill=PALETTE["red"])


def main():
    w, h = LAYOUT["size"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    rect(root, 0, 0, w, h, "white")
    tokens(root)
    registers(root)
    pages(root)
    routes(root)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
