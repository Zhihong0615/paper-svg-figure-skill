"""Editable reconstruction of Morphatron Figure 3. Coordinates are reference pixels."""

from math import cos, sin, pi
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "core": "#919191",
    "inactive": "#b7b7b7",
    "bus": "#00ff00",
    "link": "#00f900",
    "control": "#ff40ff",
    "green_on_white": "#80c680",
    "sky": "#e3f6ff",
    "rose": "#eddad4",
    "mint": "#ecfdea",
    "blue": "#ccd4eb",
    "violet": "#dcd1e9",
    "cream": "#fff7de",
    "sand": "#f7f1db",
    "clay": "#e6d4cf",
    "silver": "#fafafa",
    "gradient_start": "#ffdaff",
    "gradient_mid": "#cdd2ea",
    "gradient_end": "#e1f1d7",
}
FONTS = {"sans": "Lato", "compact": "Inter", "serif": "Nimbus Roman"}
LAYOUT = {
    "canvas": (1982, 535),
    "column_pitch": 279.945,
    "pair_pitch": 178.126,
    # Each transform places the same two-column substrate under a different overlay.
    "substrates": {
        "physical": (0, 0, 1),
        "systolic": (667.83, 6.01, 0.99854),
        "graph": (1337.88, 6.31, 0.99317),
    },
    "services": {
        "physical": (0, 0, 1),
        "systolic": (672.10, 0.365, 0.99854),
        "graph": (1344.74, 2.74, 0.99317),
    },
    "graph_rows": (28.84, 116.76, 205.11, 293.90),
}
GRAPH_COLORS = (("sky", "violet"), ("rose", "cream"), ("mint", "clay"), ("blue", "silver"))
CORE_BOXES = (
    (62.59, 21.22, 338.48, 110.5),
    (342.72, 20.46, 618.61, 110.82),
    (62.59, 115.31, 338.48, 198.73),
    (342.72, 115.63, 618.61, 198.46),
    (62.02, 201.78, 339.06, 287.61),
    (342.72, 199.97, 618.61, 287.29),
    (62.02, 288.89, 339.06, 377.85),
    (342.15, 288.89, 619.18, 377.85),
)
WHITE, BLACK = PALETTE["paper"], PALETTE["ink"]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name=None, **attrs):
    return element(parent, "g", **({"id": name} if name else {}), **attrs)


def rect(g, x, y, w, h, **style):
    return element(g, "rect", x=x, y=y, width=w, height=h, **style)


def path(g, commands, **style):
    return element(g, "path", d=commands, **style)


def line(g, x, y, u, v, **style):
    return element(g, "line", x1=x, y1=y, x2=u, y2=v, **style)


def poly(g, points, **style):
    return element(g, "polygon", points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points), **style)


def disk(g, x, y, radius):
    element(g, "circle", cx=x, cy=y, r=radius)


# Measured baseline advances preserve the original typesetting with substitute fonts.
LABEL_POSITIONS = {
    "Morpha Core": (0, 24.5, 39.6, 49.6, 64.7, 79.8, 93.6, 100, 114.8, 129.9, 139.6, 153.7, 160.1),
    "Morphatron": (0, 21, 34, 42.5, 55.4, 68.4, 80, 88.4, 96.6, 109.6),
    "Controller": (0, 12.7, 25.7, 38.4, 46.7, 54.9, 67.9, 73.8, 79.7, 91.8),
    "DMA": (0, 11.1, 26.5),
    "Data Movement Engine": (
        0,
        14.1,
        25,
        32.6,
        43.7,
        48.8,
        68.4,
        80.4,
        90.8,
        102.1,
        120.4,
        131.7,
        143.5,
        151.3,
        156.4,
        167.4,
        179.4,
        190.1,
        195.6,
        207.6,
    ),
    "Global Buffer 1": (
        0,
        13.3,
        18.4,
        29.6,
        40.8,
        51.1,
        56.2,
        60.9,
        72.6,
        83.8,
        89.8,
        95.9,
        106.4,
        113.8,
        118.6,
    ),
    "Global Buffer 2": (
        0,
        11.2,
        15.6,
        25.1,
        34.5,
        43.2,
        47.5,
        51.5,
        61.4,
        70.9,
        76,
        81.2,
        90.1,
        96.3,
        100.3,
    ),
}


CAPTION_POSITIONS = {
    "(a)": (0, 11.7, 27.3),
    "(b)": (0, 11.7, 29.3),
    "(c)": (0, 11.7, 27.3),
    "Morphatron": (0, 31.2, 48.8, 60.5, 78.0, 95.6, 111.2, 120.9, 132.6, 150.2),
    "Physical": (0, 19.5, 36.9, 54.5, 68.1, 77.9, 93.5, 109.1),
    "Organization.": (
        0,
        25.4,
        36.4,
        53.8,
        69.4,
        86.9,
        96.7,
        112.3,
        127.9,
        137.7,
        147.4,
        165,
        182.5,
    ),
    "Systolic": (0, 19.5, 37.1, 50.7, 60.5, 78.1, 87.8, 97.6),
    "Morpha.": (0, 31.2, 48.8, 60.5, 78, 95.6, 111.2),
    "Graph": (0, 25.4, 37, 52.6, 70.2),
}


def text(g, x, y, string, size, width_scale=1, color=BLACK, serif=False, rotate=0):
    el = element(
        g,
        "text",
        transform=f"translate({x} {y}) rotate({rotate}) scale({width_scale} 1)",
        font_family=FONTS[
            "serif"
            if serif
            else ("compact" if string.startswith(("DMA", "Controller", "Global")) else "sans")
        ],
        font_size=size,
        font_weight="normal" if serif else "bold",
        fill=color,
        stroke="none",
    )
    key = "Morpha Core" if string.startswith("Morpha Core ") else string
    positions = CAPTION_POSITIONS if serif else LABEL_POSITIONS
    if key in positions:
        el.set("x", " ".join(f"{v / width_scale:.3f}" for v in positions[key]))
    el.text = string


def bank(g, x, y, w, h, cols=1, rows=1):
    rect(g, x, y, w, h)
    for c in range(1, cols):
        u = x + w * c / cols
        line(g, u, y, u, y + h)
    for r in range(1, rows):
        v = y + h * r / rows
        line(g, x, v, x + w, v)


def register(g, x, y):
    line(g, x, y - 15.56, x, y + 75.86, stroke_width=0.16)
    rect(g, x - 1.23, y, 2.46, 48.2)
    poly(g, [(x - 0.8, y + 48.2), (x, y + 42.76), (x + 0.8, y + 48.2)])


def frontend(g):
    path(
        g,
        "M90 38H110.6V81.9 M79.8 43.8H110.6 M88.4 63.4H100.4 M76.6 44.7H66.4V86H79.8 M79.8 45.8H90.7V83.1H86.8 M122.4 86.6H124.2V72H134.9 M128 71.7H131V36.1H137.6",
        fill="none",
        stroke_width=0.22,
    )
    rect(g, 66.2, 27.9, 24.22, 11.17)
    rect(g, 68.84, 49.66, 19.58, 27.64)
    rect(g, 99.46, 81.87, 22.9, 11.26)
    rect(g, 73.02, 81.86, 2.93, 8.26)
    path(
        g,
        "M76.66 41l3.05 1.5v4.45l-3.05 1.5Z M86.78 81.2l-6.91 3.13v3.13l6.91 3.13v-3.13l-3.07-1.57 3.07-1.56Z",
    )
    octagon(g, 110.7, 63.25)


def octagon(g, x, y):
    poly(
        g,
        [
            (x + 11.11 * cos((k + 0.5) * pi / 4), y + 11.11 * sin((k + 0.5) * pi / 4))
            for k in range(8)
        ],
    )


def queue(g):
    rect(g, 137.64, 22.57, 28.75, 24.97)
    for x, y in ((143.61, 34.15), (142.44, 35.4), (141.33, 36.47)):
        rect(g, x, y, 13.37, 8.84)
    bank(g, 158.95, 34.15, 3.75, 10.58, rows=3)
    rect(g, 134.88, 50.96, 34.26, 58.52)
    rect(g, 137.64, 102.72, 28.41, 5.14)
    rect(g, 137.64, 79.97, 28.41, 21.32)
    bank(g, 139.53, 84.50, 24.65, 15.01, 5, 3)
    rect(g, 137.81, 63.30, 28.41, 15.24)
    for level, (y, count) in enumerate(((69.4, 1), (72.8, 2), (76.6, 4))):
        xs = [152 + (j - (count - 1) / 2) * 23 / count for j in range(count)]
        for j, x in enumerate(xs):
            if level:
                parent = 152 + (j // 2 - (count / 2 - 1) / 2) * 46 / count
                line(g, parent, y - 3.5, x, y, stroke_width=0.2)
            disk(g, x, y, 1.4)


def pipeline(g):
    # Three illustrated stages, including the representative stage after the ellipsis.
    rect(g, 191.51, 26.20, 107.65, 3.03)
    line(g, 191.51, 27.64, 299.16, 27.64, stroke_width=0.16)
    path(
        g,
        "M166 61.3H189.1V64.4 M189.3 61.3H228.4V64.4 M228.7 61.5H265.1 M269.7 61.6H288.3V65.2 M266 57.2H301.5V53.7",
        fill="none",
        stroke_width=0.16,
    )
    for j, x in enumerate((182.18, 221.59, 283.4)):
        u = x + 12.2
        line(g, u, 27.65, u, 99.25)
        disk(g, u, 27.65, 0.8)
        disk(g, u, 99.25, 0.8)
        rect(g, x + 2.56, 67.75 + 0.7 * (j == 2), 24.46, 26.48 - 0.7 * (j == 2))
        rect(g, x, 64.39 + 0.78 * (j == 2), 24.46, 26.47 - 0.7 * (j == 2))
        rect(g, x, 44.66 + 0.32 * (j == 2), 24.97, 8.77 - 0.32 * (j == 2))
        rect(g, x, 33.53, 24.97, 7.25)
        for delta in (0.99, 7.9, 18.12):
            u = x + delta
            path(g, f"M{u} 35.57h2.3l.65 .95 .65-.95h2.27l-1.5 3.16H{u + 1.5}Z")
    rect(g, 178.97, 96.78, 131.25, 4.89)
    line(g, 172.16, 99.23, 317.03, 99.23, stroke_width=0.16)
    line(g, 244.55, 101.8, 244.55, 109.5)
    for x, y in [
        (194.3, 99.23),
        (233.75, 99.23),
        (295.61, 99.23),
        (317.8, 99.23),
        (171.4, 99.23),
        (244.55, 109.5),
    ]:
        element(g, "circle", cx=x, cy=y, r=0.84, fill=BLACK)


def substrate(panel, name):
    dx, dy, s = LAYOUT["substrates"][name]
    base = group(
        panel,
        name + "-substrate",
        transform=f"translate({dx} {dy}) scale({s})",
        fill=WHITE,
        stroke=BLACK,
        stroke_width=0.32,
    )
    for row in range(4):
        for col in range(2):
            x = col * LAYOUT["column_pitch"]
            y = (row // 2) * LAYOUT["pair_pitch"]
            core = group(base, f"{name}-core-{row * 2 + col}", transform=f"translate({x} {y})")
            odd = row % 2
            front = group(core, transform=f"translate({-0.98 * odd} {88.7 * odd})")
            frontend(front)
            queue(front)
            pipe = group(
                core, transform="translate(.01 218.75) scale(1 -1)" if odd else "translate(0)"
            )
            pipeline(pipe)
            octagon(core, 327.45 + 0.24 * odd, 63.25 + 88.7 * odd)
            for rx in (94.65, 127.08, 176.79, 215.95, 256.84, 314.77):
                ry = 124.39 if odd else (35.69 if rx < 130 else 37.23)
                register(core, rx, ry)
            if col:
                register(core, 60.61, 37.23 + 87.16 * odd)


def shared_services(panel, name):
    dx, dy, s = LAYOUT["services"][name]
    g = group(
        panel,
        name + "-services",
        transform=f"translate({dx} {dy}) scale({s})",
        stroke=BLACK,
        stroke_width=0.4,
        fill=WHITE,
    )
    rect(g, 20.2, 29.23, 27.48, 335.18)
    for dy in (0, 222.79):
        rect(g, 23.73, 31.02 + dy, 20.78, 107.12)
        for y in (37.52, 67.94, 116.7):
            bank(g, 25.97, y + dy, 16.10, 13.35, cols=4)
        if dy == 0:
            for y in (94.55, 97.73, 100.92):
                disk(g, 33.25, y, 0.72)
    text(g, 27.4, 142.17, "Global Buffer 2", 15.85, 0.91, rotate=90)
    rect(g, 20.2, 389.10, 158.66, 78.19)
    text(g, 38.55, 422, "Morphatron", 22.1)
    text(g, 49.32, 451.13, "Controller", 21.1, 0.995)
    for y in (389.1, 431.84):
        rect(g, 199.76, y, 418.85, 34.33)
    for x in (239.59, 530.45):
        rect(g, x, 396.87, 51.94, 21.49)
        text(g, x + 7.35, 413.93, "DMA", 15.2, 1.06)
    text(g, 299.71, 414.16, "Data Movement Engine", 20.8)
    text(g, 344.85, 456.14, "Global Buffer 1", 18.8, 0.91)
    for dx in (0, 278.41):
        rect(g, 202 + dx, 435.8, 133.86, 25.96)
        for x in (210.12, 248.13, 309.07):
            bank(g, x + dx, 438.84, 16.69, 20.13, rows=4)
        if dx == 0:
            for x in (281.4, 285.37, 289.34):
                disk(g, x, 449.86, 0.87)


def physical(panel):
    substrate(panel, "physical")
    g = group(panel, "core-labels")
    for i, (x, y, u, v) in enumerate(CORE_BOXES):
        rect(g, x, y, u - x, v - y, **tint_style("core", 0.7151))
        text(
            g,
            (113.65, 393.78)[i % 2],
            (75.45, 75.23, 166.61, 166.63, 254.28, 253.21, 342.96, 342.96)[i] - 0.3,
            f"Morpha Core {i}",
            25.8,
            0.985,
            WHITE,
        )
    shared_services(panel, "physical")
    g = group(panel, "control-network", stroke=PALETTE["control"], stroke_width=1.8, fill="none")
    path(
        g,
        "M56 389V67H63 M56 158H63 M56 244H63 M56 335H63 M56 383H346V66H357 M346 158H357 M346 246H357 M346 335H357",
    )
    g = group(
        panel, "circuit-switched-interconnect", fill=PALETTE["bus"], stroke=BLACK, stroke_width=0.32
    )
    for y in (96.78, 117.07, 274.91, 295.20):
        for x in (178.97, 458.91):
            rect(g, x, y, 131.25, 4.89)
    for x, y in ((46.8, 96.29), (46.8, 116.60), (45.89, 274.83), (45.89, 295.46)):
        rect(g, x, y, 131.25, 4.89)
    for x, y in ((318.31, 98.42), (318.81, 119.56), (317.43, 277.27), (317.46, 297.72)):
        line(
            g,
            x,
            y,
            x + 132.44,
            y,
            stroke=PALETTE["link"],
            stroke_width=3.21,
            stroke_linecap="round",
        )
    for x, y, u, v in [
        (244.9, 99.3, 245.26, 119),
        (244.55, 277.44, 244.91, 297.14),
        (524.86, 276.9, 525.21, 296.6),
        (525.58, 99.31, 525.94, 119),
        (313.84, 119.6, 314.20, 276.76),
        (597.74, 118.63, 598.1, 277.53),
        (312.32, 297.14, 312.67, 388.3),
        (598.1, 296.84, 598.1, 386),
        (312.67, 424.02, 312.67, 431.28),
        (598.1, 423.44, 598.1, 430.7),
    ]:
        line(g, x, y, u, v, stroke=PALETTE["link"], stroke_width=3.2, stroke_linecap="round")


def tint_style(color, alpha):
    """Recover a translucent pigment from its measured composite on white."""
    rgb = bytes.fromhex(PALETTE[color][1:])
    pigment = bytes(max(0, min(255, round((c - 255 * (1 - alpha)) / alpha))) for c in rgb)
    return {"fill": "#" + pigment.hex(), "fill_opacity": alpha}


def arrow(g, x, y, w, h, head, **style):
    return poly(
        g,
        [(x, y), (x + w - head, y), (x + w, y + h / 2), (x + w - head, y + h), (x, y + h)],
        **style,
    )


def systolic(panel):
    substrate(panel, "systolic")
    shared_services(panel, "systolic")
    g = group(panel, "gated-frontends")
    for x, y, w, h in (
        (730.1, 26.44, 110.84, 356.57),
        (978.95, 26.44, 141.51, 356.57),
        (1263.7, 26.11, 24.99, 357.65),
    ):
        rect(g, x, y, w, h, **tint_style("inactive", 0.45))
    g = group(
        panel,
        "systolic-dataflow",
        stroke=BLACK,
        stroke_width=0.96,
        **tint_style("green_on_white", 0.5),
    )
    for x, y, w, base, tip in [
        (840.49, 26.88, 69.38, 440.56, 466.37),
        (910.47, 27.05, 69.38, 441.2, 467),
        (1121.36, 26.88, 71.12, 438.64, 464.44),
        (1192.98, 26.91, 71.13, 440.4, 466.2),
    ]:
        poly(g, [(x, y), (x + w, y), (x + w, base), (x + w / 2, tip), (x, base)])
    for x, y, h in (
        (692.31, 26.93, 88.41),
        (691.9, 115.73, 90.23),
        (691.62, 205.99, 90.81),
        (691.62, 296.84, 88.42),
    ):
        arrow(g, x, y, 596.38, h, 23.77)


def graph(panel):
    substrate(panel, "graph")
    shared_services(panel, "graph")
    g = group(panel, "graph-instruction-streams", stroke=BLACK, stroke_width=0.96)
    for row, y in enumerate(LAYOUT["graph_rows"]):
        for col, (x, p, q, end) in enumerate(
            ((1400.76, 1461.32, 1516.56, 1676.07), (1676.51, 1738.04, 1793.88, 1955.56))
        ):
            color = GRAPH_COLORS[row][col]
            short = tint_style("sand" if color == "cream" else color, 0.20)
            arrow(g, x, y, p - x - 0.28, 86.49, 23.64, **short)
            arrow(g, p, y + 24.97, q - p, 60.77, 11.37, **short)
            arrow(g, q, y, end - q, 86.49, 25.67, **tint_style(color, 0.2))
            rect(
                g,
                (1471.25, 1748.53)[col],
                (28.75, 115.93, 204.54, 291.89)[row],
                34.41,
                26.78,
                stroke="none",
                **tint_style("inactive", 0.45),
            )
    for key, box in (
        ("vertical", (1362.2, 31.7, 34, 333.3)),
        ("horizontal", (1362.2, 387.4, 599.4, 80.4)),
    ):
        rect(panel, *box, fill=f"url(#{key}-wash)")


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    element(svg, "title").text = "Accelerator polymorphism in Morphatron"
    defs = element(svg, "defs")
    for direction in ("vertical", "horizontal"):
        grad = element(
            defs,
            "linearGradient",
            id=direction + "-wash",
            x2="0" if direction == "vertical" else "1",
            y2="1" if direction == "vertical" else "0",
        )
        for offset, key in [(0, "gradient_start"), (0.5, "gradient_mid"), (1, "gradient_end")]:
            style = tint_style(key, 0.2)
            element(grad, "stop", offset=offset, stop_color=style["fill"], stop_opacity=0.2)
    rect(svg, 0, 0, w, h, fill=WHITE)
    captions = [
        [(45.2, "(a)"), (96.47, "Morphatron"), (276.51, "Physical"), (407.64, "Organization.")],
        [(843.89, "(b)"), (897.13, "Systolic"), (1022.6, "Morpha.")],
        [(1528.74, "(c)"), (1580.01, "Graph"), (1680.06, "Morpha.")],
    ]
    for fn, caption in zip((physical, systolic, graph), captions):
        panel = group(svg, fn.__name__)
        fn(panel)
        g = group(panel, fn.__name__ + "-caption")
        for x, label in caption:
            text(g, x, 506.88, label, 34.82, serif=True)
    ET.indent(svg)
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    draw()
