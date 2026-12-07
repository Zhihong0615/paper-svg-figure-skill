"""Build the editable HIPPO overview. Coordinates are in reference-image pixels."""
from math import atan2, degrees, hypot
from pathlib import Path
import re
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "input": "#DBDBDB",
    "feature": "#9CC3E3", "training": "#B5C5E7", "model": "#DEEBF6",
    "branch": "#4F86B9",
}
FONTS = {"family": "Lato", "body": 26, "heading": 26}
LAYOUT = {
    "canvas": (1071, 822), "radius": 9.3, "stroke": 2,
    "frame_stroke": 1.55, "dash": "14.0 4.76",
    "branch_shaft": 23.5, "branch_head": 47, "head_length": 23.5,
}

# Reference advances in pixels, for regular and bold type at the original scale.
PRINT_WIDTH = {
    False: {
        ' ': 6.65, '-': 9.0,
        'A': 17.01, 'B': 16.0, 'C': 15.68, 'D': 18.09, 'E': 14.36, 'F': 13.51, 'G': 18.55, 'H': 18.32, 'I': 7.41,
        'J': 9.38, 'K': 15.28, 'L': 12.36, 'M': 25.14, 'N': 18.98, 'O': 19.47, 'P': 15.19, 'Q': 19.79, 'R': 15.97,
        'S': 13.51, 'T': 14.33, 'U': 18.87, 'V': 16.68, 'W': 26.16, 'X': 15.26, 'Y': 14.33, 'Z': 13.77,
        'a': 14.09, 'b': 15.45, 'c': 12.43, 'd': 15.45, 'e': 14.63, 'f': 8.97, 'g': 13.84, 'h': 15.45, 'i': 6.75,
        'j': 7.04, 'k': 13.37, 'l': 6.75, 'm': 23.49, 'n': 15.45, 'o': 15.51, 'p': 15.45, 'q': 15.45, 'r': 10.25,
        's': 11.5, 't': 9.85, 'u': 15.45, 'v': 13.28, 'w': 21.02, 'x': 12.74, 'y': 13.31, 'z': 11.62,
    },
    True: {
        ' ': 6.65, '-': 9.0,
        'A': 17.82, 'B': 16.48, 'C': 15.56, 'D': 18.54, 'E': 14.34, 'F': 13.5, 'G': 18.74, 'H': 18.55, 'I': 7.84,
        'J': 9.74, 'K': 16.08, 'L': 12.43, 'M': 25.7, 'N': 19.37, 'O': 19.89, 'P': 15.65, 'Q': 20.17, 'R': 16.56,
        'S': 13.9, 'T': 14.56, 'U': 19.2, 'V': 17.39, 'W': 26.65, 'X': 16.2, 'Y': 15.28, 'Z': 14.06,
        'a': 14.52, 'b': 15.78, 'c': 12.31, 'd': 15.78, 'e': 14.8, 'f': 9.3, 'g': 13.94, 'h': 15.78, 'i': 7.22,
        'j': 7.51, 'k': 14.11, 'l': 7.22, 'm': 23.92, 'n': 15.78, 'o': 15.81, 'p': 15.78, 'q': 15.78, 'r': 10.45,
        's': 11.73, 't': 10.19, 'u': 15.78, 'v': 13.91, 'w': 21.91, 'x': 13.51, 'y': 13.93, 'z': 11.69,
    },
}

# Each row has top, bottom, and (label, baseline, typographic width) lines.
# Frames and row bounds use left/top/right/bottom coordinates.
PANELS = {
    "input": ("Input", (21, 171, 242.5, 666), 223, 65, "input", (35.3, 228.6), [
        (259.1, 341.5, [("Operation", 293, 121), ("Programs", 322, 114)]),
        (361, 442.9, [("Application", 395, 135), ("Programs", 424, 114)]),
        (462.4, 544.8, [("Testbenches", 511, 150)]),
        (564.2, 646.6, [("Pragma", 599, 91), ("Configurations", 628, 175)])]),
    "design-flow": ("Customized Design Flow", (319.4, 21.6, 744.8, 393.5), 63, 296,
                    "feature", (344, 729.9), [
        (87.5, 164.9, [("Customized CDFG", 119, 212), ("Construction", 148, 153)]),
        (191.9, 268.7, [("Hierarchy-Preserving Power", 223, 333), ("Modeling", 252, 114)]),
        (295.8, 373.2, [("Adaptive Dataflow Coarsening", 342, 361)])]),
    "feature-graph": ("Feature Graph", (773, 21.6, 1049.9, 393.5), 63, 175,
                      "feature", (791.2, 1033.1), [
        (87.5, 164.9, [("HP-CDFG", 133, 108)]),
        (191.9, 268.7, [("Power Features", 238, 188)]),
        (295.8, 373.2, [("Coarsened Loop", 327, 193), ("Structures", 357, 124)])]),
    "eda": ("EDA  Toolflow", (319.3, 428.3, 540.5, 800.5), 469, 173,
            "training", (328, 531.7), [
        (493.5, 553, [("HLS", 531, 45)]),
        (568.3, 627.6, [("Logic Synthesis", 606, 177)]),
        (642.6, 702.2, [("Physical Design", 680, 181)]),
        (717.4, 787.8, [("Measurement", 760, 169)])]),
    "labels": ("Power Labels", (572.6, 428.3, 794.5, 800.5), 469, 162,
               "training", (586.9, 779.2), [
        (493.5, 570.9, [("Operation", 539, 121)]),
        (599.4, 676.9, [("Inner Loop", 646, 128)]),
        (705.8, 782.7, [("Nested Loop", 752, 150)])]),
    "models": ("Power Models", (828.1, 428.3, 1049.9, 800.5), 469, 177,
               "model", (842.9, 1035.2), [
        (493.5, 570.9, [("Analytical", 525, 117), ("Model", 554, 77)]),
        (599.4, 676.9, [("Inner GNN", 631, 125), ("Model", 660, 77)]),
        (705.8, 782.7, [("Outer GNN", 737, 132), ("Model", 766, 77)])]),
}

# Dashes restart at different phases around each frame (top, right, bottom, left).
FRAME_PHASES = {
    "input": (0.8, 13.1, 15.7, 16.9),
    "design-flow": (16.9, 7.1, 18.1, 6.1),
    "feature-graph": (13.9, 5.4, 17.0, 2.4),
    "eda": (12.1, 4.2, 15.6, 0.3),
    "labels": (11.7, 4.2, 15.2, 0.3),
    "models": (12.2, 4.2, 15.3, 0.3),
}


# Thin links join adjacent stages. Thick links mark branch-level transfers.
LINKS = [
    *((536.9, y, 536.9, end) for y, end in [(165, 191.9), (269, 295.8)]),
    *((744.8, y, 773, y) for y in (127.6, 215.2, 334)),
    (540.5, 614.5, 572.6, 614.5),
    *((779.2, y, 842.9, y) for y in (532.2, 638.3, 744.5)),
    *((939, y, 939, end) for y, end in [(571, 599.4), (677, 705.8)]),
]
BRANCHES = [(246.3, 340, 319.8, 207.3), (243, 464, 309.7, 587.5),
            (939, 387.5, 939, 434.5)]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): str(value) for key, value in attrs.items()
    })


def box(parent, bounds, **attrs):
    x, y, right, bottom = bounds
    return element(parent, "rect", x=x, y=y, width=round(right-x, 3),
                   height=round(bottom-y, 3), rx=LAYOUT["radius"], **attrs)


def label(parent, center, baseline, title, width, heading=False):
    advances = [PRINT_WIDTH[heading].get(ch, width/len(title)) for ch in title]
    pen = center-sum(advances)/2
    centers = []
    for advance in advances:
        centers.append(f"{pen+advance/2:.2f}")
        pen += advance
    node = element(parent, "text", x=" ".join(centers), y=baseline, text_anchor="middle",
                   font_family=FONTS["family"], font_size=FONTS["heading" if heading else "body"],
                   font_weight="bold" if heading else "normal")
    node.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    node.text = title


def dashed_frame(parent, bounds, phases):
    left, top, right, bottom = bounds
    radius = LAYOUT["radius"]
    arc = f"a{radius},{radius} 0 0 1"
    sides = [
        f"M{left+radius},{top} H{right-radius} {arc} {radius},{radius}",
        f"M{right},{top+radius} V{bottom-radius} {arc} {-radius},{radius}",
        f"M{right-radius},{bottom} H{left+radius} {arc} {-radius},{-radius}",
        f"M{left},{bottom-radius} V{top+radius} {arc} {radius},{-radius}",
    ]
    frame = element(parent, "g", fill="none", stroke=PALETTE["ink"],
                    stroke_width=LAYOUT["frame_stroke"], stroke_dasharray=LAYOUT["dash"])
    for side, phase in zip(sides, phases):
        element(frame, "path", d=side, stroke_dashoffset=phase)


def panel(svg, name, spec):
    title, bounds, baseline, title_width, role, (left, right), rows = spec
    g = element(svg, "g", id=name)
    dashed_frame(g, bounds, FRAME_PHASES[name])
    label(g, (bounds[0]+bounds[2])/2, baseline, title, title_width, True)
    for top, bottom, lines in rows:
        slug = re.sub(r"[^a-z0-9]+", "-", " ".join(line[0] for line in lines).lower())
        row = element(g, "g", id=f"{name}-{slug}")
        box(row, (left, top, right, bottom), fill=PALETTE[role],
            stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])
        for title, baseline, width in lines:
            label(row, (left+right)/2, baseline, title, width)


def branch(parent, coords):
    x, y, end_x, end_y = coords
    dx, dy = end_x-x, end_y-y
    length = hypot(dx, dy)
    neck = length-LAYOUT["head_length"]
    a, b = LAYOUT["branch_shaft"]/2, LAYOUT["branch_head"]/2
    vertices = [(0,-a), (neck,-a), (neck,-b), (length,0),
                (neck,b), (neck,a), (0,a)]
    element(parent, "polygon", points=" ".join(f"{u:.3f},{v:.3f}" for u,v in vertices),
            transform=f"translate({x} {y}) rotate({degrees(atan2(dy, dx)):.4f})",
            fill=PALETTE["branch"])


def build():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "The overall design flow of HIPPO"
    defs = element(svg, "defs")
    marker = element(defs, "marker", id="flow-tip", orient="auto", refX=10, refY=5,
                     markerWidth=10, markerHeight=10, markerUnits="userSpaceOnUse")
    element(marker, "path", d="M0 0 L10 5 L0 10 Q3 5 0 0Z")
    shadow = element(defs, "filter", id="shadow", x="-30%", y="-30%", width="170%", height="180%")
    element(shadow, "feDropShadow", dx=1.4, dy=3.5, stdDeviation=2.8,
            flood_color=PALETTE["branch"], flood_opacity=0.25)
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    for name, spec in PANELS.items():
        panel(svg, name, spec)
    links = element(svg, "g", id="stage-connectors", stroke=PALETTE["ink"], stroke_width=1.5)
    for x, y, end_x, end_y in LINKS:
        element(links, "line", x1=x, y1=y, x2=end_x, y2=end_y, marker_end="url(#flow-tip)")
    branches = element(svg, "g", id="branch-transfers", filter="url(#shadow)")
    for coords in BRANCHES:
        branch(branches, coords)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    build()
