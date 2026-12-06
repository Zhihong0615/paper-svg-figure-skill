"""Generate the SkipOPU comparison of FP16 fraction packing layouts."""

from pathlib import Path
import re
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "high": "#DAE8FC",
    "low": "#D5E8D4",
    "weight": "#FFF2CC",
    "high_edge": "#6C8EBF",
    "low_edge": "#82B366",
    "weight_edge": "#D6B656",
    "overlap_edge": "#B85450",
    "unused": "#FF0000",
    "overpacking": "#F1A226",
    "truncation": "#98C127",
    "recovery_hatch": "#D2DBE8",
    "overlap_hatch": "#E4C7C6",
    "bit_guide": "#B06507",
}
FONTS = {"text": "Liberation Serif", "heading": "Nimbus Roman"}
LAYOUT = {
    "width": 1821,
    "height": 615,
    "field_height": 31.3,
    "edge_width": 1.55,
    "standard": (172.45, 219.4, 264.65),
    "overpacking": (336.75, 383.65, 430.55, 485.4, 540.05),
    "truncation": (172.45, 219.4, 264.65, 313.2, 360.2, 422.65, 477.5, 540.05),
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def label(
    parent,
    x,
    y,
    value,
    size=22.5,
    color="ink",
    face="text",
    bold=False,
    italic=False,
    anchor="middle",
    math=False,
):
    """Set an editable label by its baseline. Underscores introduce a math subscript."""
    t = node(
        parent,
        "text",
        x=x,
        y=y,
        font_family=FONTS[face],
        font_size=size,
        fill=PALETTE[color],
        text_anchor=anchor,
        font_weight="bold" if bold else "normal",
        font_style="italic" if italic else "normal",
    )
    # Optical width and center corrections for the source's math typesetting.
    sx, sy, dx, dy = 1, 1, 0, 0
    if math:
        sy = 0.96
        if "′" in value:
            sx, sy, dx = 1.065, 1, -1.5 if len(value) == 5 else -0.65
        elif value.startswith("u_"):
            dx = 0.9
        elif " · " in value:
            sx, dx = 0.985, 1
            if value.startswith("−"):
                dx = 2.5
            if size < 20:
                dx, dy = -3, -1.5
        elif value == "0":
            dx = -1.6
        elif value.startswith("−w"):
            dx = 2.5
        elif "bit" in value:
            sx, dx = 1.035, -1
    if value.startswith("DSP."):
        sx, sy, dy = 1.285, 1.04, -0.2
        dx = -1.1
    elif value in ("A × B", "(D − A) × B"):
        sx = 1.10
    elif value.startswith("bit "):
        sx, dx = 1.045, 0.5
    elif value == "SkipOPU":
        sx, sy, dx = 1.035, 1.015, -1.1
    elif value == "$ extension":
        sx, dx = (1.013 if size < 20 else 1.035), -1
        sy, dy = 0.97, (-1 if size < 20 else 0)
    if value in ("+", "−", "="):
        sx, sy, dy = 1.26, 1.24, 0.15
    if value == "11" and not math:
        sx, dx = 1.048, 0.9
    if value == "Unused!!!":
        sx, sy = 1.021, 0.977
    if value.count("[") == 2 and " · " in value:
        sx *= 0.984
        dx += 1.9 if value.startswith("−") else 0.5
    if value == "u_0[0]&w":
        sx, sy, dx = 0.948, 0.90, 0
    if (sx, sy, dx, dy) != (1, 1, 0, 0):
        t.set("transform", f"translate({x + dx} {y + dy}) scale({sx} {sy}) translate({-x} {-y})")
    if not math:
        t.text = value
        return t
    offset = 0
    for token in re.findall(r"_[01]|bit|[uwh]|[^_uwhb]+|.", value):
        sub = token.startswith("_")
        desired = 4.1 if sub else 0
        span = node(
            t,
            "tspan",
            dy=desired - offset,
            font_size=size * (0.74 if sub else 1),
            font_style="italic" if token in ("u", "w", "h", "b", "i", "t", "bit") else "normal",
        )
        span.text = token.lstrip("_")
        offset = desired
    return t


FIELD_STYLES = {
    "zero": ("paper", "ink"),
    "high": ("high", "high_edge"),
    "low": ("low", "low_edge"),
    "weight": ("weight", "weight_edge"),
    "unused": ("paper", "ink"),
    "recover": ("paper", "high_edge"),
    "overlap": ("paper", "overlap_edge"),
}


# Horizontal offset of the first diagonal at the top of each hatched field.
HATCH_PHASE = {
    ("overpack-c", 0): 17.0,
    ("overpack-c", 1): 11.25,
    ("overpack-c", 2): 3.75,
    ("addition-source", 1): 24.0,
    ("injected-c", 3): 8.5,
    ("difference-product", 1): 20.1,
    ("overpack-multiply", 1): 15.45,
}


def row(parent, name, y, left, fields):
    """Draw adjacent fields given (right edge, style, label, optional font size)."""
    g = group(parent, name)
    for field_number, (right, style, value, *options) in enumerate(fields):
        fill, edge = FIELD_STYLES[style]
        node(
            g,
            "rect",
            x=left,
            y=y,
            width=round(right - left, 3),
            height=LAYOUT["field_height"],
            fill=PALETTE[fill],
            stroke=PALETTE[edge],
            stroke_width=LAYOUT["edge_width"] if edge == "ink" else 1.84,
        )
        if style in ("unused", "recover", "overlap"):
            origin = left + HATCH_PHASE.get((name, field_number), 0)
            clip_id = f"{name}-{int(left)}-clip"
            clip = node(g, "clipPath", id=clip_id)
            node(
                clip,
                "rect",
                x=left + 0.8,
                y=y + 0.8,
                width=right - left - 1.6,
                height=LAYOUT["field_height"] - 1.6,
            )
            hatch = node(g, "g", clip_path=f"url(#{clip_id})")
            hatch_color = {"unused": "unused", "recover": "recovery_hatch", "overlap": "overlap_hatch"}[
                style
            ]
            while origin < right + LAYOUT["field_height"]:
                line = node(
                    hatch,
                    "line",
                    x1=origin,
                    y1=y,
                    x2=origin - LAYOUT["field_height"],
                    y2=y + LAYOUT["field_height"],
                    stroke=PALETTE[hatch_color],
                    stroke_width=1.3 if style == "unused" else 2,
                )
                if style == "overlap":
                    line.set("stroke-dasharray", "9 6")
                origin += 25.35
        if value:
            size = options[0] if options else 22.5
            label(g, (left + right) / 2, y + 22, value, size=size, math="extension" not in value)
        left = right


def port(parent, x, y, name, color):
    label(parent, x, y, name, size=22.5, color=color, italic=True, face="text")


def heading(parent, x, y, value):
    label(parent, x, y, value, size=28, face="heading", bold=True)


def guide(parent, x, y1, y2, color):
    node(
        parent,
        "line",
        x1=x,
        x2=x,
        y1=y1,
        y2=y2,
        stroke=PALETTE[color],
        stroke_width=1.5,
        stroke_dasharray="4.6 4.8",
    )


def standard(svg):
    g = group(svg, "standard-dsp-pack")
    a, b, p = LAYOUT["standard"]
    heading(g, 178, 158, "(a)")
    heading(g, 552.5, 158, "Standard DSP Pack")
    port(g, 178, 194, "DSP.A", "unused")
    port(g, 178, 241, "DSP.B", "unused")
    port(g, 857, 272, "DSP.P", "unused")
    row(
        g,
        "standard-a",
        a,
        295.65,
        [(466, "high", "u_1[10 : 0]"), (637.45, "zero", "11′h0"), (808.85, "low", "u_0[10 : 0]")],
    )
    row(g, "standard-b", b, 529.6, [(638.9, "zero", "7′h0"), (810.15, "weight", "w[10 : 0]")])
    row(
        g,
        "standard-p",
        p,
        124.15,
        [(467.25, "high", "(u_1 · w)[21 : 0]"), (810.15, "low", "(u_0 · w)[21 : 0]")],
    )
    guide(g, 387.75, 144.2, 254.5, "unused")
    label(g, 383.5, 234.25, "bit 26", anchor="end")


def overpacking(svg):
    g = group(svg, "overpacking")
    a, b, m, c, p = LAYOUT["overpacking"]
    heading(g, 178, 328.8, "(b)")
    label(g, 552.5, 322, "Overpacking", size=28.2, face="heading", bold=True)
    for name, y in [
        ("DSP.A", 358.2),
        ("DSP.B", 405.1),
        ("A × B", 452),
        ("DSP.C", 506.7),
        ("DSP.P", 561.4),
    ]:
        port(g, 171, y, name, "overpacking")
    label(g, 171, 478.5, "−")
    equals = group(g, "overpack-equals")
    for x in (167.3, 171.0):
        node(equals, "line", x1=x, x2=x, y1=517.3, y2=531.8, stroke=PALETTE["ink"], stroke_width=0.95)
    row(
        g,
        "overpack-a",
        a,
        387.8,
        [
            (403.5, "zero", "0"),
            (575.05, "high", "u_1[10 : 0]"),
            (637.45, "zero", "4′h0"),
            (808.85, "low", "u_0[10 : 0]"),
        ],
    )
    row(g, "overpack-b", b, 529.6, [(638.9, "zero", "7′h0"), (808.85, "weight", "w[10 : 0]")])
    row(
        g,
        "overpack-multiply",
        m,
        233.4,
        [
            (467.25, "high", "(u_1 · w)[21 : 7]"),
            (576.35, "overlap", "7 − bit"),
            (810.15, "low", "(u_0 · w)[14 : 0]"),
        ],
    )
    row(
        g,
        "overpack-c",
        c,
        233.4,
        [
            (467.25, "unused", "15′h0"),
            (576.35, "recover", "(u_1 · w)[6 : 0]", 17.5),
            (810.15, "unused", "15′h0"),
        ],
    )
    label(g, 801, 482.7, "Unused!!!", 18.5, color="unused", anchor="end")
    row(
        g,
        "overpack-p",
        p,
        233.4,
        [(467.25, "high", "(u_1 · w)[21 : 7]"), (810.15, "low", "(u_0 · w)[21 : 0]")],
    )


def truncation(svg):
    g = group(svg, "overpacking-with-truncation")
    d, a, b, m, carry, parts, c, p = LAYOUT["truncation"]
    heading(g, 856.3, 158, "(c)")
    heading(g, 1404, 150.1, "Overpacking with Truncation")
    for name, y in [("DSP.D", 190.8), ("DSP.A", 241.1), ("DSP.B", 287.8)]:
        port(g, 1209, y, name, "truncation")
    port(g, 887, 335.4, "(D − A) × B", "truncation")
    port(g, 875.5, 452, "DSP.C", "truncation")
    port(g, 895.4, 558.3, "DSP.P", "truncation")
    row(g, "truncate-d", d, 1271.6, [(1536.5, "zero", "17′h0"), (1692.4, "low", "u_0[10 : 1]")])
    row(
        g,
        "truncate-a",
        a,
        1271.6,
        [(1287.4, "zero", "0"), (1443, "high", "u_1[9 : 0]"), (1692.4, "zero", "16′h0")],
    )
    row(g, "truncate-b", b, 1411.85, [(1521, "zero", "7′h0"), (1692.4, "weight", "w[10 : 0]")])
    row(
        g,
        "difference-product",
        m,
        1115.6,
        [
            (1365.2, "high", "−(u_1[9 : 0] · w)[5 : 20]"),
            (1443, "overlap", "5 − bit"),
            (1692.4, "low", "(u_0[10 : 1] · w)[15 : 0]"),
        ],
    )
    recovery = group(g, "information-injection")
    node(
        recovery,
        "rect",
        x=919.3,
        y=349.3,
        width=795,
        height=178.3,
        rx=26,
        fill="none",
        stroke=PALETTE["ink"],
        stroke_width=1.5,
        stroke_dasharray="4.68 4.68",
        stroke_dashoffset="-1.5",
    )
    row(
        recovery,
        "addition-source",
        carry,
        944.25,
        [(1365.2, "zero", "27′h0"), (1443, "recover", ""), (1692.4, "zero", "16′h0")],
    )
    for x, t in [(1185.7, "+"), (1407, "(u_1 · w)[4 : 0]"), (1630, "+")]:
        label(recovery, x, 414.6, t, math=True)
    row(recovery, "high-correction", parts, 1100.1, [(1287.2, "high", "−w&u_1[10]")])
    row(recovery, "low-correction", parts, 1536.4, [(1708, "weight", "u_0[0]&w")])
    label(recovery, 1407, 471.2, "(u_1 · w)[4 : 0]", math=True)
    row(
        recovery,
        "injected-c",
        c,
        944.25,
        [
            (1100.1, "zero", "$ extension"),
            (1287.2, "high", "−w&u1[10]"),
            (1365.2, "zero", "5′h0"),
            (1443, "recover", ""),
            (1536.4, "zero", "6′h0"),
            (1692.4, "weight", "(u_0[0]&w)[10 : 1]"),
        ],
    )
    label(g, 886.6, 399.5, "+")
    label(g, 886.6, 504.6, "=")
    row(
        g,
        "truncate-p",
        p,
        944.25,
        [
            (1084.55, "zero", "$ extension", 18.5),
            (1365.2, "high", "−(u_1 · w)[21 : 5]"),
            (1692.4, "low", "(u_0 · w)[21 : 1]"),
        ],
    )
    for x, bit in [(944.25, 47), (1084.55, 38), (1365.2, 20)]:
        guide(g, x, 524.4, 595.2, "bit_guide")
        label(g, x + 4, 592.6, f"bit {bit}", anchor="start")


def main():
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(LAYOUT["width"]),
        height=str(LAYOUT["height"]),
        viewBox=f"0 0 {LAYOUT['width']} {LAYOUT['height']}",
    )
    node(svg, "rect", width="100%", height="100%", fill=PALETTE["paper"])
    running = group(svg, "running-header")
    label(running, 18.1, 46, "SkipOPU", 36, anchor="start")
    label(running, 1803, 46, "11", 34, anchor="end")
    standard(svg)
    overpacking(svg)
    truncation(svg)
    # Indent only structural nodes: whitespace inside text runs affects shaping.
    for element in svg.iter():
        if element.tag in ("svg", "g", "defs", "pattern"):
            element.text = "\n"
            for child in element:
                child.tail = "\n"
    ET.ElementTree(svg).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
