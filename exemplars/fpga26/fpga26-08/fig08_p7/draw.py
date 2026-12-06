"""Rebuild the dependency-enforcement schematic with editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "label": "#1A1A1A",
    "panel": "#E6E6E6", "delay": "#64E6CF", "ftd": "#54DDFF",
    "join": "#BE8DEC", "logic": "#EDEDA1", "tap": "#56B3E8",
}
FONTS = {"diagram": "DejaVu Sans", "register": "DejaVu Serif"}
LAYOUT = {
    "canvas": (985, 1049), "stroke": 2.58, "tap_radius": 6,
    "ftd": (207.4, 365.3, 756.2, 57.8),
    "address_lanes": (261, 343.4, 432.7),
    "token_lanes": (659.8, 742.2, 824.6, 913.4),
    "delay_banks": ((294.5, 377.8), (692.9, 776.2, 859.5)),
    "comparators": (267.8, 349, 439.7),
    "skip_gates": ((660, 685.8), (742.2, 727.1), (823.4, 766.2)),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): str(v) for k, v in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def rect(g, x, y, w, h, color, **attrs):
    return element(g, "rect", x=x, y=y, width=w, height=h,
                   fill=PALETTE[color], **attrs)


def label(g, x, y, words, size=19, *, anchor="middle", rotate=0,
          font="diagram", color="ink", **attrs):
    if rotate:
        attrs["transform"] = f"rotate({rotate} {x} {y})"
    node = element(g, "text", x=x, y=y, text_anchor=anchor,
                   font_family=FONTS[font], font_size=size, stroke="none",
                   fill=PALETTE[color], **attrs)
    node.text = words


def wire(g, *points, dashed=False, arrow=False, width=None, phase=0):
    attrs = {"stroke_dasharray": "7.75 7.75", "stroke_dashoffset": phase} if dashed else {}
    if arrow:
        attrs["marker_end"] = "url(#arrow)"
    if width:
        attrs["stroke_width"] = width
    element(g, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
            fill="none", **attrs)


def tap(g, x, y):
    element(g, "circle", cx=x, cy=y, r=LAYOUT["tap_radius"], fill=PALETTE["tap"])


def bus_width(g, x, y, value, dx=-8.5, dy=-5.8):
    wire(g, (x-6.6, y+6.6), (x+6.6, y-6.6), width=1)
    label(g, x+dx, y+dy, value, 16.5)


def panel(parent, name, box, words, x, y):
    g = group(parent, name)
    rect(g, *box, "panel", rx=6.2, stroke_width=1,
         stroke_dasharray="2.4 1", stroke=PALETTE["label"])
    for i, line in enumerate(words):
        baseline = y+i*20.5
        label(g, x, baseline, line, 16.5, anchor="start",
              transform=f"translate(0 {baseline}) skewX(-12) translate(0 {-baseline})")
    return g


def producer(root):
    g = group(root, "predecessor")
    banks = [panel(g, "address-delay", (275.3, 145.8, 143.8, 151.3),
                   ["Delay Generator"], 280.8, 139.1),
             panel(g, "completion-delay", (674.1, 145.8, 225.3, 151.3),
                   ["Delay Generator"], 678.6, 139.1)]
    # Put registers and inter-register connections on top of the panel fills.
    for bank, starts in zip(banks, LAYOUT["delay_banks"]):
        for x in starts:
            rect(bank, x, 159.6, 27.5, 123.7, "delay", rx=.6)
            label(bank, x+20.4, 221.5, "INIT", rotate=-90, font="register")
        for left, right in zip(starts, starts[1:]):
            wire(bank, (left+27.5, 221.5), (right-1.4, 221.5), arrow=True)
    wire(g, (535.9, 44.5), (535.9, 109.3), arrow=True)
    wire(g, (535.9, 73), (234.8, 73), (234.8, 223), (292.5, 223), arrow=True)
    label(g, 535.4, 37, "pred addr", 22)
    bus_width(g, 364, 73, "32")
    tap(g, 535.9, 72.1)
    rect(g, 474, 111.5, 123.8, 27.4, "paper", rx=.5)
    label(g, 535.9, 132.1, "PRED MEM")
    wire(g, (535.9, 139), (535.9, 221.5), (691.3, 221.5), dashed=True, arrow=True)
    label(g, 544.8, 207.2, "done", 22, anchor="start")
    for lanes, starts, dashed, value in zip(
            (LAYOUT["address_lanes"], LAYOUT["token_lanes"]),
            LAYOUT["delay_banks"], (False, True), ("32", "0")):
        for i, x in enumerate(lanes):
            if i == len(lanes)-1:
                wire(g, (starts[-1]+27.5, 221.5), (x, 221.5), (x, 364.6), arrow=True)
            else:
                wire(g, (x, 221.5), (x, 364.6), dashed=dashed, arrow=True)
                tap(g, x, 221.5)
            offsets = (-17, -16.5, -18) if value == "32" else (-12.5, -9.2, -11, -11.8)
            bus_width(g, x, 330.2, value, offsets[i], -2.2)


def consumer(root):
    g = group(root, "successor")
    panel(g, "comparison-bank", (223.5, 525.5, 257.5, 144),
          ["Address", "Comparators"], 488.5, 550)
    panel(g, "skip-bank", (605.8, 642.2, 259.5, 164.5), ["Skip"], 611, 634.2)
    c = group(g, "address-comparison")
    wire(c, (914.1, 422.9), (914.1, 456.9), (144.2, 456.9),
         (144.2, 532.7), (169.4, 532.7), dashed=True, arrow=True)
    bus_width(c, 876, 455.5, "0")
    wire(c, (20.5, 903.4), (707.8, 903.4), (707.8, 929), arrow=True)
    wire(c, (144.1, 903.4), (144.1, 557.9), (169.4, 557.9), arrow=True)
    tap(c, 144.1, 903.4)
    label(c, 19.3, 893.1, "succ addr", 22, anchor="start")
    bus_width(c, 246, 903.4, "32")
    rect(c, 171.6, 484.1, 27.5, 123.6, "join", rx=.6)
    label(c, 192, 545.9, "JOIN", rotate=-90, font="register")
    wire(c, (199, 545.9), (446.4, 545.9), (446.4, 612.4), arrow=True)
    gates = LAYOUT["skip_gates"]
    for i, (lane, x, gate) in enumerate(zip(LAYOUT["address_lanes"], LAYOUT["comparators"], gates)):
        wire(c, (lane, 422.9), (lane, 612.4), arrow=True)
        bus_width(c, lane, 504, "32", -17)
        if i < 2:
            branch = x + (6.8 if i == 0 else 8.3)
            wire(c, (branch, 545.9), (branch, 612.4), arrow=True)
            tap(c, branch, 545.3)
        rect(c, x-26.1, 614.7, 52.2, 38.9, "logic", rx=.4)
        label(c, x, 642, "!=", 22, font_weight="bold")
        level = (683.4, 724.7, 766)[i]
        wire(c, (x, 653.8), (x, level), (gate[0]-19.6, level), arrow=True)
        bus_width(c, 550.1, level-2, "1", -5.8, -5.2)
    s = group(g, "token-suppression")
    for lane, (x, y) in zip(LAYOUT["token_lanes"], gates):
        wire(s, (lane, 422.9), (lane, y-18.3), dashed=True, arrow=True,
             phase=4 if lane < 700 else -1)
        bus_width(s, lane, 504, "0", -12.5 if lane < 700 else -10)
        rect(s, x-18.1, y-16.3, 36.2, 32.6, "logic", rx=.4)
        wire(s, (x-18.1,y-16.3), (x+18.1,y+16.3))
        wire(s, (x-18.1,y+16.3), (x+18.1,y-16.3))
        wire(s, (x, y+16.3), (x, 847.5), dashed=True, arrow=True)
    for x, y, w, word, fill in [(640.7,848.5,204.7,"JOIN","join"),
                                (666.4,930.9,123.9,"JOIN","join"),
                                (666.4,999.7,123.9,"SUCC MEM","paper")]:
        rect(s, x, y, w, 27.5, fill, rx=.4)
        label(s, x+w/2, y+20.5, word, font="register" if word == "JOIN" else "diagram")
    wire(s, (742.2, 876.1), (742.2,929), dashed=True, arrow=True)
    wire(s, (728.3, 958.5), (728.3,997.5), arrow=True)


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "General circuit to enforce a potential dependency"
    defs = element(svg, "defs")
    marker = element(defs, "marker", id="arrow", markerUnits="userSpaceOnUse",
                     markerWidth=14, markerHeight=11, refX=14, refY=5.5, orient="auto")
    element(marker, "path", d="M0 0.4 L14 5.5 L0 10.6 L2.7 5.5 Z", fill=PALETTE["ink"])
    rect(svg, 0, 0, w, h, "paper")
    circuit = element(svg, "g", id="circuit", stroke=PALETTE["ink"],
                      stroke_width=LAYOUT["stroke"])
    producer(circuit)
    consumer(circuit)
    bridge = group(circuit, "fast-token-delivery")
    rect(bridge, *LAYOUT["ftd"], "ftd", rx=2.3)
    label(bridge, 556.4, 400.1, "Fast Token Delivery (FTD)", 22.8, color="label")
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
