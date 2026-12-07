"""Draw Figure 5 of HAP. All coordinates are in reference-image pixels."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#FFFFFF",
    "ink": "#000000",
    "array": "#F1F2F1",
    "outline": "#525252",
    "page_panel": "#FFF1CC",
    "gold": "#BE9000",
    "buffer": "#FFE699",
    "scheduler": "#FFD966",
    "controller": "#8496AF",
    "precision": "#A9D18E",
    "logic": "#8FAADC",
    "logic_edge": "#172C51",
    "detail": "#DAE2F3",
    "page": "#DEEBF7",
    "blue": "#2D75B6",
    "address": "#9DC3E6",
    "guide": "#A7A7A7",
}
FONTS = {"sans": "Lato", "block": "DejaVu Sans", "math": "Liberation Serif"}
LAYOUT = {
    "canvas": (781, 397),
    "array_panel": (21.8, 22.1, 364.8, 352.8, 59),
    "register_panel": (400.7, 22.1, 358.1, 175.2, 29.5),
    "pe_panel": (400.35, 206.65, 358.45, 168.35, 28),
    "pe_columns": (171.15, 233.35, 310.6),
    "pe_rows": (97.8, 160.2, 237),
    "pe_size": 46.5,
    "field_top": 69.6,
    "field_height": 25.1,
}
FIELDS = ("Valid", "Precision", "WGT Address", "ACT Address")


def element(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def group(parent, name):
    return element(parent, "g", id=name)


def rect(g, x, y, w, h, r, fill, edge="ink", sw=1.25):
    return element(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        fill=PALETTE[fill],
        stroke=PALETTE[edge],
        stroke_width=sw,
    )


def path(g, d, fill="none", stroke="ink", sw=1.25, **attrs):
    return element(
        g,
        "path",
        d=d,
        fill=PALETTE.get(fill, fill),
        stroke=PALETTE.get(stroke, stroke),
        stroke_width=sw,
        **attrs,
    )


def wire(g, points, arrow=False):
    attrs = {"marker_end": "url(#arrow)"} if arrow else {}
    path(g, "M" + " L".join(f"{x} {y}" for x, y in points), **attrs)


def label(
    g, x, y, value, size=15, width=None, angle=0, math=False, color="ink", family=None
):
    attrs = {"font_style": "italic"} if math else {}
    if width:
        attrs.update(textLength=width, lengthAdjust="spacingAndGlyphs")
    t = element(
        g,
        "text",
        transform=f"translate({x} {y}) rotate({angle})",
        x=0,
        y=0,
        text_anchor="middle",
        font_family=family or FONTS["math" if math else "sans"],
        font_weight="bold",
        font_size=size,
        fill=PALETTE[color],
        **attrs,
    )
    t.text = value


def stack(g, front, offset, fill):
    x, y, w, h, r = front
    rect(g, x + offset[0], y + offset[1], w, h, r, fill)
    rect(g, *front, fill)


def ellipsis(g, x, y, dx, dy):
    """Three square dots centered at (x,y), spaced along the desired axis."""
    for k in (-1, 0, 1):
        element(
            g, "rect", x=x + k * dx - 1.1, y=y + k * dy - 1.1, width=2.2, height=2.2
        )


def array_overview(root):
    g = group(root, "accelerator-overview")
    rect(g, *LAYOUT["array_panel"], "array", "outline", 2.8)
    buses = group(g, "array-data-buses")
    cols, rows = LAYOUT["pe_columns"], LAYOUT["pe_rows"]
    for x in cols:
        for dx in (11.9, 25.1):
            for y0, y1 in ((71.9, 96.7), (144.3, 158.8)):
                wire(buses, [(x + dx, y0), (x + dx, y1)], True)
        wire(buses, [(x + 22.6, 283.4), (x + 22.6, 306)], True)
    for y, offset in zip(rows, (0, -0.45, -0.7)):
        for dy in (11.6 + offset, 20.7 + offset):
            for x0, x1 in ((143.8, 171), (217.5, 233.2)):
                wire(buses, [(x0, y + dy), (x1, y + dy)], True)
    for x in (83.7, 91.6):
        wire(buses, [(x, 298.8), (x, 282)], True)
    for x, y, branch in ((83.7, 42.5, 121.9), (91.6, 49.5, 132.9)):
        wire(buses, [(x, 95.4), (x, y), (169.9, y)], y == 42.5)
        wire(buses, [(branch, y), (branch, 95.6)], y == 42.5)
        element(buses, "circle", cx=branch, cy=y, r=2.4)
    buffers = group(g, "sram-and-control")
    stack(buffers, (170.1, 37.35, 186.7, 28.7, 4.5), (12, 6.2), "buffer")
    label(buffers, 263.4, 58, "Weight Buffer", 15.8, 101.6)
    stack(buffers, (115.05, 95.35, 28.7, 186.8, 4.5), (7.0, 9.2), "buffer")
    label(
        buffers, 123.8, 188.8, "Activation Buffer", 15.8, 123, 90, family=FONTS["block"]
    )
    for x, y, name, fill, width in [
        (39.7, 189.2, "Controller", "controller", 73.3),
        (77.5, 188.9, "Reorder Engine", "scheduler", 112.2),
    ]:
        rect(
            buffers, x, 96.1 if name == "Controller" else 95.35, 28.6, 186.8, 4.5, fill
        )
        label(buffers, x + 8.1, y, name, 15.8, width, 90, family=FONTS["block"])
    stack(buffers, (39.7, 298.8, 111.1, 43.1, 7), (6.3, 7.4), "precision")
    label(buffers, 95.1, 316.1, "Precision", 15.8, 65.4)
    label(buffers, 95.1, 336.9, "Buffer", 15.8, 46)
    rect(buffers, 169.7, 306.35, 186.7, 35.3, 5.7, "buffer")
    label(buffers, 263.2, 330, "Output Buffer", 15.1, 101, family=FONTS["block"])
    # Draw the exposed bus segments across the back sheets of the SRAM stacks.
    g.remove(buses)
    g.append(buses)
    wire(buses, [(244.95, 66.4), (244.95, 72)])
    wire(buses, [(322.5, 66.4), (322.5, 72)])
    for x, y in ((148.3, 94), (358.8, 85.8), (156.7, 359)):
        label(g, x, y, "× L", 14.1, 21, math=True)
    grid = group(g, "processing-array")
    s = LAYOUT["pe_size"]
    for i, x in enumerate(cols):
        for j, y in enumerate(rows):
            y += (-0.18, 0.18, 0.08)[i]
            pe = group(grid, f"pe-{i + 1}-{j + 1}")
            rect(pe, x, y, s, s, 7.7, "logic", "logic_edge")
            label(pe, x + s / 2, y + 29.3, "PE", 15.5, 18.4, family=FONTS["block"])
    for y in rows:
        ellipsis(grid, 295.1, y + 23.65, 4.45, 0)
    for x in cols:
        ellipsis(grid, x + 22.0, 220.6, 0, 4.45)
    ellipsis(grid, 294, 220.1, 3.18, 3.18)


def register_page(root):
    g = group(root, "reorder-engine-detail")
    rect(g, *LAYOUT["register_panel"], "page_panel", "gold", 2.8)
    label(g, 582.7, 46, "Register Page", 15.8, 98)
    rect(g, 415.6, 50.35, 28.6, 127.8, 5, "scheduler")
    label(g, 424.1, 114.6, "Dispatcher", 15.8, 79, 90, family=FONTS["block"])
    for x, y in ((477.4, 69.4), (462.8, 59.9)):
        rect(g, x, y, 236.2, 119.0, 20, "page", "blue", 2.8)
    fields = group(g, "register-entry-fields")
    for i, name in enumerate(FIELDS):
        y = LAYOUT["field_top"] + i * LAYOUT["field_height"]
        for x, w in ((487.4, 114), (635.75, 36.0)):
            rect(
                fields,
                x,
                y,
                w,
                LAYOUT["field_height"],
                0,
                "blue" if i < 2 else "address",
                "white",
                1.25,
            )
        label(
            fields,
            544.4,
            y + (16.6 if i == 0 else 17.35),
            name,
            11.8,
            [26, 48, 73, 69][i],
            color="white",
        )
    label(g, 619.9, 111.2, "× R", 14.1, 21.5, math=True)
    ellipsis(g, 617.6, 132.4, 4.45, 0)
    label(g, 724.1, 186.1, "× L", 14.1, 21, math=True)


def bus_slash(g, x, y):
    wire(g, [(x - 3.7, y - 3.7), (x + 3.7, y + 3.7)])


def plus(g, x, y):
    for dx, dy in ((10, 2.1), (2.1, 10)):
        element(
            g, "rect", x=x - dx * 1.25, y=y - dy * 1.25, width=dx * 2.5, height=dy * 2.5
        )


def processing_element(root):
    g = group(root, "processing-element-detail")
    rect(g, *LAYOUT["pe_panel"], "detail", "blue", 2.8)
    inputs = group(g, "bitwise-inputs")
    for y, idx in ((244.1, "1"), (321.8, "L")):
        path(
            inputs,
            f"M474.6 {y - 12.2} h17.6 C515.5 {y - 12.2} 515.5 {y + 12.2} 492.2 {y + 12.2} H474.6 Z",
            "logic",
        )
        for dy in (-6.7, 5.1) if idx == "1" else (-5.6, 6.0):
            wire(inputs, [(430.4, y + dy), (474.5, y + dy)], True)
        wire(inputs, [(509.5, y), (528.6, y)], True)
        bus_slash(inputs, 515.2, y)
        bus_slash(inputs, 447.5, y + (5.1 if idx == "1" else 6.0))
        ay, wy = (229.9, 265.9) if idx == "1" else (301, 347)
        lane_x = 445.8 if idx == "1" else 442.8
        label(inputs, lane_x, ay, "a", 20, math=True)
        label(inputs, lane_x + 8.7, ay - 7.2, "b", 14, math=True)
        label(inputs, lane_x + 8.8, ay + 4.8, idx, 14, math=True)
        label(inputs, 445.4, wy, "w", 20, math=True)
        label(inputs, 454.8, wy + 3, idx, 14, math=True)
    ellipsis(inputs, 483.3, 283.5, 0, 4.45)
    label(inputs, 496, 282.7, "× L", 14.5, 20, 90, True)
    path(g, "M529.6 226.8 L573.3 280.7 L529.6 334.6 Z", "logic")
    plus(g, 547.4, 280.8)
    wire(g, [(554, 228.8), (554, 255.5)], True)
    label(g, 556.2, 221.1, "Is_Signed", 13.1, 55.3)
    wire(
        g,
        [(573.3, 280.7), (576.2, 280.7), (576.2, 244.6), (606.9, 244.6), (606.9, 268)],
        True,
    )
    wire(g, [(627.4, 241.4), (627.4, 268)], True)
    label(g, 626.8, 236, "Offset", 13.1, 36.1)
    for x in (606.9, 627.4):
        bus_slash(g, x, 251.5)
    rect(g, 595.3, 268.15, 43.55, 25.5, 0, "logic")
    for x in (600.6, 611.7):
        path(g, f"M{x} 280.5 l12 -8.2 h8.8 l-12 8.2 12 8.2 h-8.8 Z", "ink", "none")
    feedback = group(g, "accumulator-feedback")
    path(feedback, "M581.5 333.1 L601.4 315.4 H660.1 L679.4 333.1 Z", "logic")
    wire(
        feedback,
        [
            (595.3, 280),
            (585.5, 280),
            (585.5, 315.6),
            (571.5, 315.6),
            (571.5, 352),
            (593.7, 352),
            (593.7, 333.1),
        ],
        True,
    )
    for x in (617.6, 642.4, 667.3):
        wire(feedback, [(x, 353), (x, 333.1)], True)
    for x in (593.7, 617.6, 642.4, 667.3):
        bus_slash(feedback, x, 346.2)
    ellipsis(g, 656.6, 348.5, 4.45, 0)
    label(g, 597.5, 368.2, "Load Result", 12.4, 66.4, family=FONTS["block"])
    label(g, 696.4, 368.2, "ZP Partial Results", 12.4, 100.7, family=FONTS["block"])
    wire(feedback, [(707.8, 321.5), (667.7, 321.5)], True)
    bus_slash(feedback, 691.3, 322)
    label(g, 727.3, 316.1, "Selection", 13.1, 54)
    wire(
        feedback,
        [
            (630.8, 315.4),
            (630.8, 302.9),
            (657.9, 302.9),
            (657.9, 281.1),
            (679.6, 281.1),
        ],
        True,
    )
    bus_slash(feedback, 665.5, 281.2)
    element(
        feedback,
        "circle",
        cx=698.8,
        cy=281.1,
        r=19,
        fill=PALETTE["logic"],
        stroke="black",
        stroke_width=1.25,
    )
    plus(feedback, 698.8, 281.1)
    rect(feedback, 677.8, 215.8, 42.6, 27.3, 0, "logic")
    path(feedback, "M678 229 l10 5 -10 5.4")
    wire(feedback, [(699.1, 243.5), (699.1, 261.7)], True)
    wire(
        feedback, [(717.9, 281.1), (739.4, 281.1), (739.4, 229.5), (720.5, 229.5)], True
    )
    bus_slash(feedback, 699.1, 250.6)
    bus_slash(feedback, 739.3, 254)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    element(root, "title").text = "HAP architecture overview"
    marker = element(
        element(root, "defs"),
        "marker",
        id="arrow",
        markerUnits="userSpaceOnUse",
        markerWidth=8,
        markerHeight=8,
        refX=8,
        refY=4,
        orient="auto",
    )
    element(marker, "path", d="M0 0 L8 4 L0 8 Z")
    element(root, "rect", width=w, height=h, fill="white")
    array_overview(root)
    guides = group(root, "detail-leaders")
    for d in (
        "M108 132 L404 26",
        "M108 142 L402 193",
        "M357.5 260 L402 209",
        "M357.5 260 L397 371",
    ):
        path(guides, d, stroke="guide", sw=1.8, stroke_dasharray="7.5 5.8")
    register_page(root)
    processing_element(root)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
