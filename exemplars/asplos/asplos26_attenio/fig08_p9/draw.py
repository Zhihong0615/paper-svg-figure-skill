"""Draw the PE array and the expanded multiply-accumulate datapath."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff", "plate": "#f2f2f2", "frame": "#172b51",
    "black": "#000000", "blue": "#4471c4", "green": "#548234",
    "orange": "#ed7d31", "gold": "#ffc000", "cream": "#fff2cc",
    "label": "#343441",
}
FONTS = {"sans": "Liberation Sans"}
LAYOUT = {
    "canvas": (890, 286), "plate_size": (409.7, 119),
    "layers": [(102.85, 41.05, "p"), (56.75, 85.5, "2"), (22.05, 122.15, "1")],
    "cell_offsets": (19.6, 112.85, 299.45), "cell_size": 75.6,
    "frame": (545.3, 23.03, 323.3, 237.87),
    "cache": (585.75, 42.25, 232.7, 59.2),
    "buffer": (574.55, 135.5, 91.4, 88.0),
    "wire": 3.5, "outline": 2.33,
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def box(g, x, y, w, h, fill, edge, width=None, radius=0):
    return node(g, "rect", x=x, y=y, width=w, height=h, rx=radius,
                fill=PALETTE[fill], stroke=PALETTE[edge],
                stroke_width=width or LAYOUT["outline"])


def points(coords):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in coords)


def wire(g, coords, color, arrow=False, **attrs):
    """Polyline with a fixed-size head aligned to the last segment."""
    coords = list(coords)
    if arrow:
        x, y = coords[-1]
        dx, dy = x - coords[-2][0], y - coords[-2][1]
        length = hypot(dx, dy)
        dx, dy = dx / length, dy / length
        bx, by = x - 10.5 * dx, y - 10.5 * dy
        coords[-1] = (bx + .3 * dx, by + .3 * dy)
        node(g, "polygon", points=points([(x, y), (bx-5.25*dy, by+5.25*dx),
                                          (bx+5.25*dy, by-5.25*dx)]), fill=PALETTE[color])
    node(g, "polyline", points=points(coords), fill="none", stroke=PALETTE[color],
         stroke_width=LAYOUT["wire"], **attrs)


def label(g, x, y, value, size, color="black", **attrs):
    el = node(g, "text", x=x, y=y, font_family=FONTS["sans"], font_size=size,
              fill=PALETTE[color], **attrs)
    el.text = value
    return el


def dots(g, x, y, dx, dy):
    for i in range(3):
        node(g, "circle", cx=x+dx*i, cy=y+dy*i, r=1.55, fill=PALETTE["black"])


def plate(g, x, y, index):
    panel = group(g, f"mac-line-{index}")
    box(panel, x, y, *LAYOUT["plate_size"], "plate", "frame")
    for offset, suffix in zip(LAYOUT["cell_offsets"], ("1", "2", "q")):
        cell = group(panel, f"mac-{index}-{suffix}")
        cx, cy = x + offset, y + 22.3
        size = LAYOUT["cell_size"]
        box(cell, cx, cy, size, size, "white", "black")
        # Only the foremost row of MAC labels is exposed.
        if index == "1":
            el = label(cell, cx+12, cy+45.55, "MAC", 19.4)
            node(el, "tspan", dy=4.1, font_size=13.1).text = suffix
    label_center_y = y + {"1": 62.1, "2": 61.6, "p": 57.45}[index]
    label(panel, 0, 0, f"MAC Line {index}", 18.65, text_anchor="middle",
          transform=f"translate({x+384} {label_center_y}) rotate(90)")
    if index == "1":
        dots(panel, x+233.5, y+63.2, 12.7, 0)
    elif index == "p":
        dots(panel, x+226.5, y+35, 13.1, 0)


def draw_array(svg):
    g = group(svg, "pe-array")
    # Draw rear buses first so that nearer plates mask their left ends.
    for (x, y, index), oy, end_o, gy, end_g in zip(
        LAYOUT["layers"], (170.6, 215.95, 249), (532.1, 485.6, 454.3),
        (180.6, 225.7, 259.65), (541.2, 495.8, 461)
    ):
        plate(g, x, y, index)
        if index == "1":
            for color, yy, end, ports in [
                ("orange", oy, end_o, (78.55, 171.75, 360.35)),
                ("green", gy, end_g, (101.5, 193, 382.15)),
            ]:
                bus = group(g, f"array-bus-{color}")
                wire(bus, [(ports[0]-1.75, yy), (end, yy)], color, color=="green")
                for px in ports:
                    wire(bus, [(px, yy), (px, 215.65)], color, True)
        else:
            wire(g, [(x+295, oy), (end_o, oy)], "orange")
            wire(g, [(x+295, gy), (end_g, gy)], "green", True)
    feed = group(g, "array-blue-feeds")
    wire(feed, [(109.6, 22.7), (520.65, 22.7)], "blue")
    for x in (111.75, 207.7, 394.1):
        wire(feed, [(x, 22.7), (x, 110)], "blue", True)
    for x, back, bend in [(78.45, 160.25, 117), (171.7, 251.65, 117),
                          (359.25, 440.1, 117)]:
        wire(feed, [(x, bend), (back, 35.9), (back, 66)], "blue", True,
             stroke_linejoin="round")
        wire(feed, [(x, bend+.75), (x, 148.1)], "blue", True)
    dots(g, 71.4, 74.2, 9.55, -9.15)
    dots(g, 496.35, 210.45, 9.65, -9.05)


def draw_detail(svg):
    g = group(svg, "mac-detail")
    box(g, *LAYOUT["frame"], "white", "frame")
    routes = group(g, "mac-dataflow")
    for color, route in [
        ("green", [(585,72), (559.35,72), (559.35,243.85), (809.9,243.85), (809.9,202.2)]),
        ("green", [(830,181.05), (851.85,181.05), (851.85,72), (818.6,72)]),
        ("black", [(620,101), (620,134.5)]),
        ("orange", [(724.55,101), (724.55,160.5)]),
        ("blue", [(665.8,182.2), (703,182.2)]),
        ("black", [(745.5,181.85), (787.4,181.85)]),
    ]:
        wire(routes, route, color, True)
    cache = group(g, "on-chip-cache")
    box(cache, *LAYOUT["cache"], "cream", "gold", 2.85, 9.8)
    label(cache, 702, 80, "On-Chip Cache", 23.3, "label", text_anchor="middle")
    buffer = group(g, "kv-buffer")
    box(buffer, *LAYOUT["buffer"], "white", "black", 2.85, 15)
    for value, baseline in [("KV",173.7), ("Buffer",202)]:
        label(buffer, 620.4, baseline, value, 23.4, "label", text_anchor="middle")
    for name, x, y, symbol in [("multiplier",724.45,180.55,"×"), ("adder",809.8,181.25,"+")]:
        unit = group(g, name)
        node(unit, "circle", cx=x, cy=y, r=20.95, fill=PALETTE["white"],
             stroke=PALETTE["frame"], stroke_width=2.33)
        label(unit, x, y+9.1, symbol, 27, text_anchor="middle", font_weight="bold")


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    node(svg, "title").text = "Organization of the PE array"
    node(svg, "rect", width=w, height=h, fill=PALETTE["white"])
    draw_array(svg)
    draw_detail(svg)
    leaders = group(svg, "detail-leaders")
    for a, b in [((397,144.4),(545.4,27)), ((397,220.1),(545.4,256.8))]:
        wire(leaders, [a,b], "black", stroke_dasharray="3.5 3.5")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
