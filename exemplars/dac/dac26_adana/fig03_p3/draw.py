"""Generate the editable two-panel Adana quantization schematic."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(
    white="#ffffff",
    black="#000000",
    border="#cccccc",
    grid="#b3b3b3",
    integer="#808080",
    fractional="#1f77b4",
    base="#fff1cc",
    window="#f7cdcc",
    rim="#e6e6e6",
)
FONTS = dict(number="Liberation Serif", caption="Nimbus Roman")
LAYOUT = dict(
    size=(1041, 516),
    pitch=57.77,
    left_origin=(41.8, 51.75),
    left_stride=105.94,
    right_origin=(494.17, 90.3),
    right_stride=77.05,
    panel=(407.48, 22.32, 607.5, 405.24),
    points=6,
    window_intervals=2,
    peak_offsets=(0, 1, 2, 3),
    range_origins=(-3, -2, -1, 0),
    selected=1,
)
CAPTIONS = ("(a) Adapt to biased peak positions", "(b) Adapt to asymmetric ranges")


def node(parent, tag, **attrs):
    return ET.SubElement(
        parent,
        tag,
        {
            k.replace("_", "-"): format(v, ".6g") if isinstance(v, float) else str(v)
            for k, v in attrs.items()
        },
    )


def group(parent, name):
    return node(parent, "g", id=name)


def rect(parent, x, y, w, h, color, **attrs):
    return node(
        parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[color], **attrs
    )


def line(parent, x1, y1, x2, y2, color="black", width=2.85, **attrs):
    node(
        parent,
        "line",
        x1=x1,
        y1=y1,
        x2=x2,
        y2=y2,
        stroke=PALETTE[color],
        stroke_width=width,
        **attrs,
    )


def frame(parent, x, y, w, h, radius, selected=True):
    rect(
        parent,
        x,
        y,
        w,
        h,
        "white",
        rx=radius,
        stroke=PALETTE["black" if selected else "border"],
        stroke_width=2.95,
        filter="url(#paper-shadow)",
    )


# Ink bounds of Liberation Serif glyphs in units of 1/1000 em.
REGULAR = dict(
    zip(
        "012345.-",
        [
            (38, -665, 424, 675),
            (87, -660, 353, 660),
            (43, -662, 402, 662),
            (47, -662, 414, 672),
            (19, -658, 466, 658),
            (58, -655, 403, 665),
            (65, -104, 120, 118),
            (37, -273, 260, 75),
        ],
    )
)
ITALIC = dict(
    zip(
        "012345-Z",
        [
            (38, -665, 450, 675),
            (35, -660, 358, 660),
            (0, -662, 479, 662),
            (-2, -662, 468, 672),
            (2, -658, 476, 658),
            (15, -655, 456, 665),
            (37, -273, 260, 75),
            (12, -655, 553, 655),
        ],
    )
)


def glyph(parent, char, x, y, w, h, color, italic=False):
    """Fit a live text glyph to the old-style figure's ascender/descender box."""
    l, t, gw, gh = (ITALIC if italic else REGULAR)[char]
    sx, sy = w / gw, h / gh
    node(
        parent,
        "text",
        transform=f"matrix({sx:.7g} 0 0 {sy:.7g} {x - l * sx:.7g} {y - t * sy:.7g})",
        font_family=FONTS["number"],
        font_style="italic" if italic else "normal",
        font_size=1000,
        fill=PALETTE[color],
    ).text = char


def fraction(parent, x, top, value):
    digit = str(int(abs(value)))
    widths = [15.4, 10.2, 13.8, 13.8, 15.2, 13.8]
    w = widths[int(digit)]
    gap = 4.1 if digit == "0" else 3.5
    total = w + gap + 3.8 + 2.8 + 13.8 + (11 if value < 0 else 0)
    left = x - total / 2
    if value < 0:
        glyph(parent, "-", left, top + 7, 8.5, 2.2, "fractional")
        left += 11
    glyph(parent, digit, left, top, w, 20.8 if digit in "345" else 16.0, "fractional")
    dot = left + w + gap
    glyph(parent, ".", dot, top + 12, 3.8, 4, "fractional")
    glyph(parent, "5", dot + 6.6, top + 0.6, 13.8, 20.2, "fractional")


def strip(parent, x, y, start, offset, integers=False):
    pitch = LAYOUT["pitch"]
    span = (LAYOUT["points"] - 1) * pitch
    rect(parent, x, y + 19.2, span, 1.9, "rim")
    rect(parent, x, y, span, 19.4, "base")
    rect(
        parent,
        x + offset * pitch,
        y,
        LAYOUT["window_intervals"] * pitch,
        19.4,
        "window",
    )
    for i in range(LAYOUT["points"]):
        tick = x + i * pitch
        line(parent, tick, y + 9.65, tick, y + 29.0, "integer")
        if integers:
            widths = [15.5, 10.5, 14, 14, 14.7, 13.9]
            glyph(
                parent,
                str(i),
                tick + [1.4, 4.4, 2.4, 2.2, 2.0, 2.4][i],
                y + 28.7,
                widths[i],
                16 if i < 3 else 20.8,
                "integer",
            )
    for i in range(LAYOUT["window_intervals"]):
        pos = offset + i + 0.5
        tick = x + pos * pitch
        line(parent, tick, y + 9.65, tick, y + 29, "fractional")
        fraction(parent, tick, y - (19.8 if integers else 15.2), start + pos)


def axes(parent):
    first = min(LAYOUT["range_origins"])
    last = max(LAYOUT["range_origins"]) + LAYOUT["points"] - 1
    for val in range(first, last + 1):
        x = 494.0 + (val - first) * LAYOUT["pitch"]
        line(
            parent,
            x,
            41.6,
            x,
            378.7,
            "grid",
            1.8,
            stroke_dasharray="5.78 5.78",
            style="mix-blend-mode:multiply",
        )
        tx = x - 9.5
        if val < 0:
            glyph(parent, "-", tx - 12.5, 404.6, 9.1, 2.4, "black", True)
            tx += -3 if val == -1 else -2
        widths = [16.4, 10.6, 15.7, 15.3, 15.7, 15.6]
        w = widths[abs(val)]
        glyph(
            parent,
            str(abs(val)),
            tx - w / 2 + (6 if val < 0 else 0),
            397.25,
            w,
            16.3 if abs(val) < 3 else 21,
            "black",
            True,
        )
    for val, y in enumerate([330.3, 243, 166.1, 89.2]):
        w = [16.2, 10.6, 15.6, 15.5][val]
        glyph(
            parent,
            str(val),
            426.8 - w / 2,
            y,
            w,
            20.8 if val == 3 else 16.2,
            "black",
            True,
        )
    glyph(parent, "Z", 416.5, 32, 21.5, 20, "black", True)
    line(parent, 426.9, 383.1, 991.4, 383.1)
    line(parent, 446.25, 398.5, 446.25, 46.5)
    for pts in (
        "983.2,378.7 992.4,383.1 983.2,387.5",
        "441.8,54.3 446.25,45.2 450.65,54.3",
    ):
        node(
            parent,
            "polyline",
            points=pts,
            fill="none",
            stroke=PALETTE["black"],
            stroke_width=2.7,
        )


def build():
    w, h = LAYOUT["size"]
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    defs = node(svg, "defs")
    filt = node(
        defs,
        "filter",
        id="paper-shadow",
        x="-10%",
        y="-20%",
        width="120%",
        height="150%",
    )
    node(filt, "feGaussianBlur", stdDeviation=0.51)
    node(
        filt,
        "feDropShadow",
        dx=1.85,
        dy=2.75,
        stdDeviation=2.25,
        flood_color=PALETTE["black"],
        flood_opacity=0.35,
    )
    rect(svg, 0, 0, w, h, "white")
    left = group(svg, "peak-position-sweep")
    ET.SubElement(
        left, "title"
    ).text = "Move the two fractional points along a fixed base grid"
    x, y = LAYOUT["left_origin"]
    for i, offset in enumerate(LAYOUT["peak_offsets"]):
        row = group(left, f"peak-position-{i}")
        top = y + i * LAYOUT["left_stride"]
        frame(row, 22.1, top - 29.5, 337.6, 87.7, 6.8, i == LAYOUT["selected"])
        strip(row, x, top, 0, offset, True)
    links = group(svg, "detail-connectors")
    for y1, y2 in [(128.4, 22.5), (215.9, 427.6)]:
        line(links, 359.8, y1, 407.3, y2, stroke_dasharray="8.6 8.6")
    right = group(svg, "asymmetric-range-sweep")
    ET.SubElement(
        right, "title"
    ).text = "Translate the selected grid by changing the zero point Z"
    frame(right, *LAYOUT["panel"], 12)
    x, y = LAYOUT["right_origin"]
    for i, start in enumerate(LAYOUT["range_origins"]):
        row = group(right, f"zero-point-{-start}")
        tx = x + (start - LAYOUT["range_origins"][0]) * LAYOUT["pitch"]
        ty = y + i * LAYOUT["right_stride"]
        frame(
            row,
            tx - 19.86 + (0.5 if i == 3 else 0.0),
            ty - 24.87 + (0.65 if i >= 2 else 0.0),
            338.2 if i == 0 else 337.5,
            63.1,
            4.8,
        )
        strip(row, tx, ty, start, LAYOUT["peak_offsets"][LAYOUT["selected"]])
    axes(group(right, "coordinate-system"))
    captions = group(svg, "panel-captions")
    # Explicit character advances retain the typeset caption spacing.
    caption_positions = (
        "23 34 49 62 68 93 110 126 144 156 164 174 192 200 217 227 243 256 272 291 298 317 332 348 366 374 392 410 423 433 443 453 471 489",
        "559 571 587 601 607 631 648 664 682 695 702 712 732 738 755 768 786 814 841 856 867 880 890 907 913 926 942 960 978 994",
    )
    for x, s in zip(caption_positions, CAPTIONS):
        node(
            captions, "text", x=x, y=487, font_size=33.25, font_family=FONTS["caption"]
        ).text = s
    ET.indent(svg)
    return ET.ElementTree(svg)


if __name__ == "__main__":
    build().write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )
