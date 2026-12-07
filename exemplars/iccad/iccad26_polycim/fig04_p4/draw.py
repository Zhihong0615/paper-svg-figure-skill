"""Draw PolyCIM Figure 4 with editable lattice planes and computation tiles."""

from pathlib import Path
from xml.etree import ElementTree as ET
import math

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "plane": "#f3f3f3",
    "veil": "#f2f2f2",
    "edge": "#9fa7b6",
    "ring": "#4c4b4e",
    "active_ring": "#454545",
    "invalid": "#c00000",
    "inefficient": "#ee822e",
    "invalid_edge": "#cc3232",
    "inefficient_edge": "#f09a58",
    "steel": "#8396af",
    "green": "#a8d08d",
    "yellow": "#ffd865",
    "blue": "#9cc2e5",
    "gray": "#c8c8c8",
    "peach": "#f3b082",
    "periwinkle": "#8ea9db",
    "ochre": "#be8f00",
    "gold": "#ffbf00",
    "red": "#ff0000",
}
FONTS = {"sans": "Liberation Sans", "math": "Liberation Serif"}
LAYOUT = {
    "canvas": (1030, 459),
    "pitch": (30.18, 28.59),
    "radius": 5.12,
    "planes": ((164.65, 103.25), (142.98, 126.78)),
    "tile_x": (535.9, 666.65, 786.2, 907.15),
    "tile_y": (59.2, 145.45, 231.16, 323.22),
    "frame_left": (
        (534.51, 665.0, 785.14, 904.54),
        (535.94, 666.05, 785.54, 905.30),
        (536.50, 666.45, 786.10, 905.93),
        (536.05, 665.92, 785.75, 906.38),
    ),
    "frame_width": (
        (92.36, 92.12, 91.26, 92.26),
        (91.27, 92.10, 92.41, 92.53),
        (91.30, 92.25, 92.48, 92.11),
        (92.00, 92.12, 92.21, 91.36),
    ),
    "frame_top": ((57.42, 57.42), (144.12, 143.62), (229.52, 229.54), (320.57, 321.12)),
    "frame_bottom": ((118.29, 118.29), (204.34, 204.06), (289.71, 290.06), (381.03, 381.72)),
}
ROW_COLORS = (
    "green",
    "yellow",
    "blue",
    "gray",
    "peach",
    "periwinkle",
    "steel",
    "ochre",
    "gold",
    "red",
)
FRAME_TYPES = (
    ("invalid", "inefficient") * 2,
    ("invalid", "normal") * 2,
    ("normal", "inefficient") * 2,
    ("normal", "invalid") * 2,
)


def el(g, tag, **attrs):
    return ET.SubElement(g, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(g, name):
    return el(g, "g", id=name)


def rectangle(g, x, y, w, h, fill, **attrs):
    return el(g, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[fill], **attrs)


def text(
    g, x, y, s, size, *, family="sans", bold=False, italic=False, color="ink", scale_x=1, **attrs
):
    if scale_x != 1:
        attrs["transform"] = f"translate({x} {y}) scale({scale_x} 1)"
        x, y = 0, 0
    t = el(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS[family],
        font_size=size,
        font_weight="bold" if bold else "normal",
        font_style="italic" if italic else "normal",
        fill=PALETTE[color],
        **attrs,
    )
    t.text = s
    return t


def arrow(g, start, end, shaft, head, length, color="ink"):
    x, y = start
    ex, ey = end
    d = math.hypot(ex - x, ey - y)
    ux, uy = (ex - x) / d, (ey - y) / d
    vertices = [
        (0, -shaft / 2),
        (d - length, -shaft / 2),
        (d - length, -head / 2),
        (d, 0),
        (d - length, head / 2),
        (d - length, shaft / 2),
        (0, shaft / 2),
    ]
    pts = " ".join(f"{x + a * ux - b * uy:.3f},{y + a * uy + b * ux:.3f}" for a, b in vertices)
    el(g, "polygon", points=pts, fill=PALETTE[color])


def point(g, x, y, color):
    empty = color == "paper"
    attrs = {"stroke_dasharray": "1.16 0.45", "stroke_dashoffset": 0.38} if empty else {}
    el(
        g,
        "circle",
        cx=round(x, 3),
        cy=round(y, 3),
        r=LAYOUT["radius"] - 0.04 if empty else LAYOUT["radius"],
        fill=PALETTE[color],
        stroke=PALETTE["ring" if empty else "active_ring"],
        stroke_width=0.76 if empty else 0.93,
        **attrs,
    )


def lattice(g, x, y, cols, rows, color_at):
    dx, dy = LAYOUT["pitch"]
    for r in range(rows):
        for c in range(cols):
            point(g, x + c * dx, y + r * dy, color_at(c, r))


def active_color(column, level):
    # Three consecutive convolution taps contribute to each diagonal band.
    return ROW_COLORS[level] if column <= level < column + 3 else "paper"


def iteration_space(g):
    back, front = LAYOUT["planes"]
    for index, (x, y) in enumerate((back, front)):
        plane = group(g, ("rear-plane", "front-plane")[index])
        rectangle(
            plane,
            x - 0.15,
            y - 2.45,
            211.95,
            259.65,
            "veil" if index else "plane",
            stroke=PALETTE["edge"],
            stroke_width=1.15,
            fill_opacity=0.90 if index else 1,
        )
        if index == 0:
            arrow(plane, (x, y + 257), (x, 78.4), 1.2, 10.3, 10.4)
            arrow(plane, (x, y + 257), (403.6, y + 257), 1.2, 10.3, 10.4)
        else:
            arrow(plane, (x, y + 257), (123.2, 400.1), 1.15, 10, 10.5)
        lattice(plane, x, y, 8, 10, lambda c, r: active_color(c, 9 - r))
    for x, y, s in [(160, 74, "p"), (408, 365, "j"), (111, 414, "i")]:
        text(g, x, y, s, 18, family="math", italic=True)


def indexed_label(g, x, y, sub, value=None, angle=0):
    t = text(
        g,
        0,
        0,
        "p",
        18,
        family="math",
        italic=True,
        transform=f"translate({x} {y}) rotate({angle})",
    )
    el(t, "tspan", dy=3.6, font_size=13.5).text = sub
    if value is not None:
        el(t, "tspan", dy=-3.6, x=19, font_style="normal").text = "="
        el(t, "tspan", x=36, font_style="normal").text = str(value)


def mapped_tiles(g):
    for row, base_y in enumerate(LAYOUT["tile_y"]):
        for col, base_x in enumerate(LAYOUT["tile_x"]):
            tile = group(g, f"tile-po-{3 - row}-pi-{col}")
            kind = FRAME_TYPES[row][col]
            left = LAYOUT["frame_left"][row][col]
            normal = kind == "normal"
            top = LAYOUT["frame_top"][row][normal]
            bottom = LAYOUT["frame_bottom"][row][normal]
            stroke = "edge" if kind == "normal" else kind + "_edge"
            rectangle(
                tile,
                left,
                top,
                LAYOUT["frame_width"][row][col],
                bottom - top,
                "plane",
                stroke=PALETTE[stroke],
                stroke_width=1.15 if kind == "normal" else 2.16,
            )
            if row == 3 and col == 0:
                arrow(tile, (536.1, 381.1), (536.1, 303.1), 1.2, 10.1, 10.4)
                arrow(tile, (536.1, 381.1), (647.5, 381.1), 1.2, 10.1, 10.5)

            def color_at(c, r):
                level = (3 - row) * 3 + 2 - r
                return active_color(4 * (col % 2) + c, level) if level < 10 else "paper"

            if row == 0:
                # The first two rows of the top tiles are offset from the third.
                for r in range(3):
                    x = base_x if r == 2 else (534.96, 665.56, 785.39, 906.98)[col]
                    y = (
                        116.94
                        if r == 2
                        else base_y + LAYOUT["pitch"][1] * r - (1.60 if col == 3 else 0)
                    )
                    for c in range(4):
                        point(tile, x + c * LAYOUT["pitch"][0], y, color_at(c, r))
            else:
                lattice(tile, base_x, base_y, 4, 3, color_at)
    for n, y in enumerate((114.5, 200.5, 285.7, 375.2)):
        indexed_label(g, 514.1, y, "o", 3 - n, -90)
    for n, x in enumerate((559, 688, 808, 934)):
        indexed_label(g, x, 403, "i", n)
    indexed_label(g, 545, 309, "i")
    t = text(g, 635.5, 372, "q", 18, family="math", italic=True)
    el(t, "tspan", dy=3.5, font_size=13.5).text = "i"


def draw():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    el(root, "title").text = "Affine scheduling and computation mapping for a 1D convolution"
    rectangle(root, 0, 0, w, h, "paper")
    iteration_space(group(root, "iteration-space"))
    g = group(root, "scheduling")
    for r, s in enumerate(("Original", "Iteration", "space")):
        text(g, 22.35, (138.0, 163.05, 187.1)[r], s, 20.4, scale_x=1.008)
    for r, s in enumerate(("Affine", "schedule")):
        text(g, 28.4, 227.1 + r * 29.0, s, 24, bold=True, scale_x=1.005)
    rectangle(g, 20.15, 197.5, 5.15, 72.0, "steel")
    arrow(g, (22.6, 267.65), (128.65, 267.65), 5.1, 15.7, 15.8, "steel")
    for x, s in [(419.0, "Computation"), (448.2, "Mapping")]:
        text(g, 0, 0, s, 24, bold=True, transform=f"translate({x} 258.5) rotate(-90)")
    arrow(g, (394.4, 268.7), (477.35, 268.7), 5.15, 15.8, 15.8, "steel")
    mapped_tiles(group(root, "computation-mapping"))
    g = group(root, "headings")
    text(g, 476.14, 39.08, "Invalid Computation", 24, bold=True, color="invalid", scale_x=0.996)
    text(
        g,
        743.24,
        38.08,
        "Inefficient Computation",
        24,
        bold=True,
        color="inefficient",
        scale_x=0.9985,
    )
    for x, s in [(254, "(a)"), (761.5, "(b)")]:
        text(g, x, 434.22, s, 20.9, scale_x=1.01)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    draw()
