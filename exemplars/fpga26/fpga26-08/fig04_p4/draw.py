"""Draw the two states of the predecessor address window (Figure 4)."""
from math import atan2, degrees, hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "window": "#E6E6E6",
    "outline": "#808080", "highlight": "#F1F1A5", "purple": "#801FDB",
    "mint": "#44E6CA", "red": "#DB311F", "blue": "#56B3E8",
}
FONTS = {"labels": "DejaVu Sans", "size": 23.0}
LAYOUT = {
    "canvas": (1490, 322), "pitch": 89.96, "radius": 13.65, "stroke": 2.7,
    "count": 7, "window_size": 3, "row_gap": 124.9, "time_y": 293.05,
}
STATES = (
    dict(name="before", origin=(35.65, 108.0), active=3,
         colors=("mint", "red", "blue"), window=(266.6, 53.1), shift=True,
         labels=(604.1, 114.0), time_x=513.5),
    dict(name="after", origin=(849.45, 104.35), active=2,
         colors=("purple", "mint", "red"), window=(985.4, 49.45), shift=False,
         labels=(1418.5, 111.25), time_x=1328.4),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, width, height, **style):
    return element(parent, "rect", x=x, y=y, width=width, height=height, **style)


def label(parent, x, y, value, italic=False):
    node = element(parent, "text", x=0, y=0, font_family=FONTS["labels"],
                   font_size=FONTS["size"], transform=f"translate({x} {y}) skewX(-11)" if italic else f"translate({x} {y})")
    node.text = value
    return node


def arrow(parent, start, tip, head, color="ink", dotted=False):
    """A shaft and a notched arrowhead in local, tip-centered coordinates."""
    dx, dy = tip[0] - start[0], tip[1] - start[1]
    length, half_width = head
    g = element(parent, "g", transform=f"translate({tip[0]} {tip[1]}) rotate({degrees(atan2(dy, dx))})",
                fill=PALETTE[color])
    style = {"stroke_dasharray": "2.71 2.71"} if dotted else {}
    element(g, "line", x1=-hypot(dx, dy), y1=0, x2=-length*.78, y2=0,
            stroke=PALETTE[color], stroke_width=LAYOUT["stroke"], **style)
    element(g, "polygon", points=f"0,0 {-length},{half_width} {-length*.80},0 {-length},{-half_width}")


def window(parent, state, span):
    x, y = state["window"]
    g = group(parent, state["name"] + "-window")
    style = dict(fill=PALETTE["window"], stroke=PALETTE["outline"],
                 stroke_width=LAYOUT["stroke"], stroke_linejoin="round")
    if state["shift"]:
        rect(g, x-95.2, y, 95.2, 103.45, stroke_dasharray="8 8", **style)
    rect(g, x, y, span, 103.45, **style)
    label(g, x+span-71.2, y-7.0, "N", italic=True)
    label(g, x+span-45.3, y-7.0, f"= {LAYOUT['window_size']}")
    if state["shift"]:
        element(g, "path", d="M 486 98 C 443 47 397 23 351 23.3 C 308 23.2 269 41.5 230 78.3",
                fill="none", stroke=PALETTE["outline"], stroke_width=5.4)
        element(g, "polygon", points="220.4,88 227.7,68.9 231.0,75.7 238.5,78.3",
                fill=PALETTE["outline"])


def draw_panel(root, state):
    g = group(root, state["name"])
    x0, y = state["origin"]
    lower = y + LAYOUT["row_gap"]
    pitch = LAYOUT["pitch"]
    n = LAYOUT["window_size"]
    window(g, state, n*pitch-5)
    xs = [x0+i*pitch for i in range(LAYOUT["count"])]
    active = state["active"]
    focus = xs[active]
    for row, cy in (("pred", y), ("succ", lower)):
        lane = group(g, state["name"]+"-"+row)
        link_y = cy + (-.5 if row == "pred" else .9)
        for left, right in zip(xs, xs[1:]):
            arrow(lane, (right-13.45, link_y), (left+15.2, link_y), (10.2, 3.8), dotted=True)
        for i, cx in enumerate(xs):
            color = "ink"
            if active <= i < active+n and (row == "pred" or i == active):
                color = state["colors"][i-active]
            element(lane, "circle", cx=cx, cy=cy, r=LAYOUT["radius"],
                    fill=PALETTE[color], stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])
    links = group(g, state["name"]+"-comparisons")
    for i in range(n):
        sx = focus + i*pitch
        end_offset = (0, -4.6, .7)[min(i, 2)]
        dx, dy = focus+end_offset-sx, lower-y
        norm = hypot(dx, dy)
        ux, uy = dx/norm, dy/norm
        offset = .55 if state["shift"] else 1.25
        arrow(links, (sx+15*ux+(offset if i == 0 else -1.4), y+15*uy), (focus-16*ux+(offset if i == 0 else end_offset), lower-16*uy), (10.6, 3.7))
    for i in range(n):
        bx = focus-32.25+47.6*i + (0 if state["shift"] else .8)
        by = y+60.7
        # About one fifth of the underlying shaft shows through the swatch.
        # Recover its pigment from the measured color over white.
        alpha = .805
        rgb = bytes.fromhex(PALETTE["highlight"][1:])
        pigment = bytes(round((c - 255*(1-alpha))/alpha) for c in rgb)
        rect(links, bx, by, 31.0 if i == 0 else 34.0, 28.6,
             fill="#" + pigment.hex(), opacity=alpha)
        label(links, bx+.85, by+23.4, "=?")
    tx, ty = state["labels"]
    label(g, tx, ty, "pred")
    label(g, tx, ty+LAYOUT["row_gap"], "succ")
    tx, ty = state["time_x"], LAYOUT["time_y"]
    arrow(g, (tx+72.4, ty), (tx, ty), (19.6, 7.3))
    label(g, tx+84.2, ty+8, "Time", italic=True)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    ET.SubElement(root, "title").text = "Predecessor Address Window"
    rect(root, 0, 0, w, h, fill=PALETTE["paper"])
    for state in STATES:
        draw_panel(root, state)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
