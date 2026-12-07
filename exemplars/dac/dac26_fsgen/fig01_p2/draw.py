"""Rebuild FSGen Figure 1 using editable SVG primitives, in reference pixels."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "outline": "#3A3838",
    "attention": "#FBE6D4",
    "softmax": "#FFF1C9",
    "bank": "#FDE694",
    "network": "#C7E4B3",
    "interface": "#E2F1D9",
    "tile": "#DAC8F4",
    "idle": "#F1F1F1",
    "index": "#B6C6EA",
    "predicate": "#F8CDAC",
    "arrow": "#FDD960",
    "valid": "#00AF50",
    "skip": "#E44B5E",
    "if": "#C55F10",
    "output": "#006FC0",
}
FONTS = {"serif": "Liberation Serif"}
LAYOUT = {
    "width": 973,
    "height": 616,
    "dividers": ((286.75, 284.7), (711.1, 709.1)),
    "caption_y": (554, 589),
    "caption_size": 29.16,
    "body_size": 25,
    "pe_width": 41.15,
    "pe_height": 41.2,
}

# Each node specifies its label, two corners, and text baseline.
OPERATIONS = {
    "attention": [
        ("MM", 21.1, 79, 91.9, 112.6, 103.9),
        ("MM", 104.9, 79, 172.9, 112.6, 103.9),
        ("MM", 186, 79, 254.2, 112.6, 103.9),
        ("MM", 63.3, 131, 135.5, 163.6, 156),
        ("Softmax", 45.8, 181.9, 153, 220.1, 210),
        ("MM", 127.6, 238.4, 208.5, 269.4, 262),
    ],
    "softmax": [
        ("Max", 115.2, 331.8, 185.6, 366.5, 358),
        ("Exp", 104.9, 382.8, 185.6, 417.5, 409),
        ("MAdd", 27.3, 433.8, 115.1, 470.2, 461),
        ("Div", 135.6, 486.8, 235.9, 520, 512),
    ],
}
EDGES = {
    "attention": [
        (56.5, 112.7, 99.4, 130.8),
        (139, 112.7, 99.4, 130.8),
        (99.4, 163.7, 99.4, 181.9),
        (99.4, 220.2, 168, 238.3),
        (220, 112.7, 168, 238.3),
    ],
    "softmax": [
        (150.4, 366.5, 145.2, 382.8),
        (145.2, 417.5, 71.2, 434),
        (145.2, 417.5, 185.8, 486.7),
        (71.2, 470.4, 185.8, 486.7),
    ],
}


def element(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, x, y, right, bottom, fill, radius=0, stroke="ink", width=1.1):
    return element(
        g,
        "rect",
        x=x,
        y=y,
        width=round(right - x, 3),
        height=round(bottom - y, 3),
        rx=radius,
        fill=PALETTE[fill],
        stroke=PALETTE.get(stroke, "none"),
        stroke_width=width,
    )


def label(g, x, y, value, size=None, bold=False, center=False, color="ink"):
    t = element(
        g,
        "text",
        x=x,
        y=y,
        font_size=size or LAYOUT["body_size"],
        font_weight="bold" if bold else "normal",
        text_anchor="middle" if center else "start",
        fill=PALETTE[color],
    )
    if isinstance(value, str):
        t.text = value
    else:
        for s, style, shade in value:
            element(t, "tspan", font_style=style, fill=PALETTE[shade]).text = s
    return t


def node(g, name, x, y, r, b, baseline, fill, size, radius=5, stroke="ink"):
    box(g, x, y, r, b, fill, radius, stroke)
    label(g, (x + r) / 2, baseline, name, size, center=True)


def operations(root):
    panel = group(root, "top-level-operations")
    for key, heading, x, y in [
        ("attention", "Fused Attention", 135.3, 50),
        ("softmax", "Fused Softmax", 135.5, 314.05),
    ]:
        g = group(panel, "fused-" + key)
        label(g, x, y, heading, bold=True, center=True)
        for x1, y1, x2, y2 in EDGES[key]:
            element(
                g,
                "line",
                x1=x1,
                y1=y1,
                x2=x2,
                y2=y2,
                stroke=PALETTE["ink"],
                stroke_width=1.05,
            )
        for data in OPERATIONS[key]:
            node(g, *data, key, 25)


def formula(g, x, y, *parts):
    # Tokens carry local italic and syntax color properties, with natural advances.
    tokens = [(p, "normal", "ink") if isinstance(p, str) else p for p in parts]
    return label(g, x, y, tokens)


def italic(char, color="ink"):
    return (char, "italic", color)


def arrow(g, x, y):
    element(
        g,
        "path",
        d=f"M{x} {y} h13.8 v27.4 h6.8 l-13.7 13.8 -13.7 -13.8 h6.8 Z",
        fill=PALETTE["arrow"],
        stroke=PALETTE["outline"],
    )


def check(g, x, y):
    # Rounded, tapered two-stroke silhouette of the original check mark.
    element(
        g,
        "path",
        d=f"M{x} {y} c-1.8 -4 1.3 -7 4.5 -7.1 l1.1 7.2 "
        "q6.3 -7.8 11.6 -11.7 q2 -1.5 2.5 1.2 q0 1.1 -1.2 2.2 "
        "l-12.9 13.2 q-3.4 2.4 -4.8 -1.3 Z",
        fill=PALETTE["valid"],
    )


def pe(g, x, y, fill, status=None, stroke="outline", mark_offset=(25, 8.5)):
    dx, dy = mark_offset
    node(
        g,
        "PE",
        x,
        y,
        x + LAYOUT["pe_width"],
        y + LAYOUT["pe_height"],
        y + 26.85,
        fill,
        18.9,
        6.6,
        stroke,
    )
    if status == "valid":
        check(g, x + dx, y + dy)
    elif status == "skip":
        label(g, x + dx, y + dy, "O", 25, bold=True, color="skip")


def dataflow(root):
    panel = group(root, "dataflow-and-sparsity")
    g = group(panel, "compute-centric-algorithm")
    label(g, 320.5, 48, "Compute-Centric Algorithm", bold=True)
    box(g, 305.5, 60.5, 672.5, 219.5, "idle", stroke="outline", width=1)
    for i, (index, upper) in enumerate(zip("ijk", "DMN")):
        formula(
            g,
            313 + 12.7 * i,
            88 + 30 * i,
            ("for", "normal", "valid"),
            f" {index}<-[0,{upper})",
        )
    formula(g, 350.5, 178, ("if", "normal", "if"), "(", italic("q"), "(i,j) == 0)")
    formula(
        g,
        369.3,
        208,
        italic("S", "output"),
        "(i,j,k)+=",
        italic("q"),
        "(i,j)*",
        italic("k"),
        "(k,j)",
    )
    g = group(panel, "virtual-and-sparsity-tilings")
    arrow(g, 325.8, 238)
    for x, r, c in [
        (389.7, 471.25, "index"),
        (504.7, 581.7, "tile"),
        (597.8, 648, "network"),
    ]:
        box(g, x, 234.4, r, 263.7, c, stroke=None)
    formula(g, 366.4, 256, "θ( ", italic("S"), "(i, j,k) ) = PE(i,j)")
    label(g, 586.8, 256, "|")
    label(g, 599.7, 256, "T(1)")
    for x, y, status, offset in [
        (305.5, 286, "skip", (22.4, 14)),
        (355.2, 286, "valid", (26.2, 8.5)),
        (305.4, 331.5, "valid", (24.8, 8.5)),
        (355.2, 331.5, "skip", (24.8, 13.4)),
    ]:
        pe(g, x, y, "tile" if status == "valid" else "idle", status, mark_offset=offset)
    label(g, 430, 318, "Virtual and", bold=True)
    label(g, 430.25, 348, "Sparsity Tilings", bold=True)
    g = group(panel, "physical-tiling-and-spacetime")
    arrow(g, 325.8, 392)
    box(g, 381.7, 385.25, 432.35, 443.1, "index", stroke=None)
    box(g, 466.8, 385.25, 600, 443.8, "predicate", stroke=None)
    for i, status in enumerate(("skip", "valid")):
        y = 406 + 30 * i
        label(g, 354, y, "Φ(")
        formula(g, 383.5, y, f"0,{i},1) = (", italic("q"), f"(0,{i}) == 0) ({status}")
        if i:
            check(g, 667.2, 431.2)
            label(g, 689, y, ")")
        else:
            label(g, 662.2, y, "O", 25, bold=True, color="skip")
            label(g, 681.8, y, ")")
    for x in [305.5, 355.2]:
        pe(g, x, 458.8, "tile", "valid", stroke="ink", mark_offset=(25.5, 6.4))
    label(g, 430.15, 479, "Physical Tiling and", bold=True)
    label(g, 430.15, 509, "Spacetime Domain", bold=True)


def architecture(root):
    panel = group(root, "architecture-design")
    modules = [
        (
            "controllers",
            736.7,
            21.4,
            80.1,
            "attention",
            9.7,
            [(44, "DMA and"), (74, "Controllers")],
        ),
        ("l1-memory", 735.4, 87.5, 204.2, "softmax", 19, [(115, "L1 Memory")]),
        ("networks", 735.4, 217.5, 325.5, "network", 18, [(243, "Networks")]),
        ("pe-array", 735.4, 338, 520, "tile", 30, [(365, "PE Array")]),
    ]
    for name, x, y, b, fill, r, titles in modules:
        g = group(panel, name)
        box(g, x, y, 951.6, b, fill, r)
        for baseline, title in titles:
            label(
                g,
                849.5 if name == "l1-memory" else (x + 951.6) / 2,
                baseline,
                title,
                bold=True,
                center=True,
            )
        if name == "l1-memory":
            for top, bounds in [
                (129, (742, 806.3, 880.4, 944.4)),
                (168.1, (742, 806.4, 881.2, 944.5)),
            ]:
                for l, right in zip(bounds, bounds[1:]):
                    node(
                        g,
                        "Bank",
                        l,
                        top,
                        right,
                        top + 30.1,
                        round(top + 21.9),
                        "bank",
                        20.8,
                        4.5,
                        "outline",
                    )
        elif name == "networks":
            for top, names in [
                (254.2, ("Crossbar", "Systolic")),
                (290.5, ("Multicast", "Serializer")),
            ]:
                for l, right, title in zip((744, 846.2), (846.2, 944.5), names):
                    node(
                        g,
                        title,
                        l,
                        top,
                        right,
                        top + 30,
                        round(top + 22.3),
                        "interface",
                        20.8,
                        4.5,
                        "outline",
                    )
        elif name == "pe-array":
            for top in [381.7, 427, 472.4]:
                for left in [773.2, 822.9, 872.5]:
                    pe(g, left, top, "idle")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
        attrib={"font-family": FONTS["serif"]},
    )
    box(root, 0, 0, w, h, "paper", stroke=None)
    for top_x, bottom_x in LAYOUT["dividers"]:
        element(
            root,
            "line",
            x1=bottom_x,
            x2=top_x,
            y1=576,
            y2=35,
            stroke=PALETTE["outline"],
            stroke_width=1,
            stroke_dasharray="4.167 3.125",
        )
    operations(root)
    dataflow(root)
    architecture(root)
    g = group(root, "panel-captions")
    for x, lines in [
        (130, ("(a) Top-Level", "Operations")),
        (488.9, ("(b) Dataflow and Sparsity", "Representations")),
        (847.25, ("(c) Architecture", "Design")),
    ]:
        for y, s in zip(LAYOUT["caption_y"], lines):
            label(g, x, y, s, LAYOUT["caption_size"], True, True)
    # Indenting mixed-content text would introduce visible spaces between tokens.
    ET.indent(root)
    for t in root.iter("text"):
        if len(t):
            t.text = None
            for token in t:
                token.tail = None
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
