"""Rebuild ICCAD 2025 HLSDebugger Fig. 1 with editable SVG primitives."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff", "input": "#e3e0e2", "model": "#deecd6",
    "output": "#f9ebeb", "edge": "#042333", "frame": "#d1d8e5",
    "context": "#ebf1de", "context_edge": "#ced5bb",
    "head": "#d8d8d8", "head_edge": "#612c0e",
    "highlight": "#f3cfcc", "highlight_edge": "#d2aba3",
    "text": "#000000", "code": "#0c0c0c", "bug": "#bf0000",
    "robot": "#0f0f0f", "plus": "#a6caec", "plus_edge": "#a0a6ae",
}
FONTS = {
    "caption": "Nimbus Roman", "serif": "Liberation Serif",
    "bold_serif": "Liberation Serif", "heading": "Lato",
}
LAYOUT = {
    "canvas": (1107, 809),
    # Background regions in reading order (left, top, width, height, fill).
    "bands": [
        (38.2, 20.8, 555.8, 207.45, "input"),
        (596.69, 20.8, 170.01, 207.45, "model"),
        (768.41, 20.8, 292.58, 207.45, "output"),
        (37.12, 364.71, 250.67, 252.79, "input"),
        (292.03, 364.71, 498.76, 252.79, "model"),
        (791.96, 363.77, 268.33, 253.03, "output"),
    ],
    "documents": {
        "traditional-input": (39.3, 32.18, 254.77, 183.37),
        "traditional-prompt": (333.59, 31.69, 255.02, 185.82),
        "traditional-response": (778.32, 31.69, 272.87, 185.82),
        "debugger-input": (38.89, 380.83, 245.37, 222.79),
        "type-output": (796.32, 367.42, 257.36, 94.57),
        "location-output": (797.02, 468.63, 255.49, 80.46),
        "correction-output": (797.02, 555.48, 256.66, 49.87),
        "tool-information": (308.39, 528.41, 128.45, 80.7),
    },
    # tail center, tip, head width, head length
    "arrows": [
        (597.79,133.69,634.46,133.69,27.88,13.94),
        (730.62,133.69,766.56,133.69,27.88,13.94),
        (295.68,453.91,313.79,453.91,20.47,9.05),
        (452.44,454.62,472.43,454.62,20.46,9.99),
        (618.54,438.80,639.57,430.70,25.08,11.26),
        (623.10,467.84,641.50,482.51,27.54,11.77),
        (759.83,414.72,789.48,414.72,24.94,12.47),
        (759.83,507.11,789.48,507.11,25.17,12.59),
        (545.18,490.52,545.18,513.57,29.64,11.52),
        (625.44,580.42,785.41,580.42,31.52,15.76),
        (453.14,564.77,472.9,564.77,20.47,9.88),
        (379.82,526.30,379.82,506.53,20.46,9.88),
    ],
}

# Baseline positions and advances preserve the justified caption typography.
# Each run gives x, baseline, size, font role, color role, advance and content.
LABELS = {
    'traditional-input': [
        (46.26, 57.08, 20.506, 'heading', 'text', 166.2, 'Buggy HLS Code'),
        (53.87, 91.76, 21.506, 'serif', 'code', 183.61, 'int Count10 (int n) {'),
        (53.87, 118.67, 21.256, 'serif', 'bug', 52.78, 'int m;'),
        (53.87, 145.73, 21.506, 'serif', 'code', 185.07, 'for(int i=0;i<10;++i)'),
        (59.48, 172.09, 23.006, 'serif', 'text', 65.67, 'm +=n;'),
        (53.87, 199.3, 22.756, 'serif', 'code', 93.35, 'return m;}'),
    ],
    'traditional-prompt': [
        (349.4, 56.93, 20.506, 'heading', 'text', 75.66, 'Prompt'),
        (349.65, 89.71, 21.006, 'serif', 'text', 180.52, 'Given the following'),
        (349.65, 116.22, 23.006, 'serif', 'text', 204.13, 'buggy code, tell which'),
        (349.65, 143.13, 22.756, 'serif', 'text', 228.93, 'part of the code is wrong,'),
        (349.65, 170.04, 22.506, 'serif', 'text', 195.12, 'and tell the right code'),
        (349.65, 197.1, 22.256, 'serif', 'text', 64.69, 'snippet'),
    ],
    'traditional-llm': [
        (655.89, 75.04, 22.256, 'serif', 'text', 56.12, 'LLMs'),
    ],
    'traditional-response': [
        (791.54, 87.76, 21.256, 'serif', 'text', 243.43, 'The wrong part of the code'),
        (791.54, 114.66, 20.756, 'serif', 'text', 79.41, 'is: int m;'),
        (791.54, 168.08, 22.756, 'serif', 'text', 227.66, 'The right code snippet is:'),
        (791.54, 195.09, 23.006, 'serif', 'text', 76.61, 'int m=0;'),
        (791.79, 57.91, 20.506, 'heading', 'text', 137.18, 'Identification'),
        (791.79, 140.99, 20.506, 'heading', 'text', 109.47, 'Correction'),
    ],
    'traditional-caption': [
        (20.16, 274.14, 33.709, 'caption', 'text', 36.56, '(a)'),
        (69.91, 274.09, 33.959, 'caption', 'text', 146.41, 'Traditional'),
        (228.76, 274.09, 33.959, 'caption', 'text', 156.78, 'LLM-based'),
        (398.22, 274.09, 33.959, 'caption', 'text', 119.95, 'solutions'),
        (531.11, 274.09, 33.959, 'caption', 'text', 38.72, 'for'),
        (581.73, 274.14, 33.959, 'caption', 'text', 139.55, 'debugging'),
        (734.46, 274.09, 33.959, 'caption', 'text', 66.42, 'tasks'),
        (813.81, 274.09, 33.959, 'caption', 'text', 112.48, 'generate'),
        (938.48, 273.99, 33.959, 'caption', 'text', 49.45, 'bug'),
        (1000.56, 274.09, 33.959, 'caption', 'text', 86.71, 'identi-'),
        (19.91, 312.0, 32.959, 'caption', 'text', 99.92, 'fication'),
        (131.16, 311.85, 32.709, 'caption', 'text', 47.95, 'and'),
        (190.73, 311.85, 32.709, 'caption', 'text', 134.63, 'correction'),
        (336.74, 312.0, 32.959, 'caption', 'text', 160.19, 'sequentially'),
        (509.11, 312.0, 32.959, 'caption', 'text', 26.13, 'in'),
        (546.57, 312.0, 32.959, 'caption', 'text', 40.58, 'the'),
        (598.77, 312.0, 32.959, 'caption', 'text', 84.88, 'output'),
        (695.52, 311.85, 32.709, 'caption', 'text', 57.62, 'text.'),
    ],
    'debugger-input': [
        (45.63, 404.92, 19.654, 'heading', 'text', 159.91, 'Buggy HLS Code'),
        (50.45, 437.98, 21.904, 'serif', 'code', 176.66, 'int Count10 (int n) {'),
        (50.7, 464.12, 21.654, 'serif', 'bug', 50.48, 'int m;'),
        (50.45, 490.01, 21.404, 'serif', 'code', 178.06, 'for(int i=0;i<10;++i)'),
        (55.84, 515.9, 20.654, 'serif', 'text', 63.19, 'm +=n;'),
        (50.45, 541.94, 20.904, 'serif', 'code', 79.51, 'return m;'),
        (50.2, 568.58, 20.404, 'serif', 'code', 10.39, '}'),
    ],
    'context': [
        (483.63, 445.98, 21.904, 'serif', 'text', 119.32, 'Code Context'),
        (483.63, 472.12, 21.654, 'serif', 'text', 129.28, 'Representation'),
    ],
    'type-head': [
        (655.13, 407.01, 21.904, 'serif', 'text', 88.52, 'Prediction'),
        (676.57, 433.05, 21.654, 'serif', 'text', 45.33, 'Head'),
    ],
    'location-head': [
        (656.44, 502.72, 20.654, 'serif', 'text', 88.82, 'Prediction'),
        (677.88, 528.76, 20.154, 'serif', 'text', 45.63, 'Head'),
    ],
    'type-output': [
        (804.07, 386.06, 20.036, 'bold_serif', 'text', 169.46, 'Bug Type Prediction'),
        (803.32, 421.75, 19.536, 'bold_serif', 'text', 52.89, "'INIT'"),
        (856.17, 421.75, 18.536, 'serif', 'text', 173.23, ': Read of uninitialized'),
        (803.32, 445.05, 19.286, 'serif', 'text', 62.61, 'variable'),
    ],
    'location-output': [
        (805.4, 486.86, 17.536, 'heading', 'text', 209.18, 'Bug Location Prediction'),
        (812.43, 510.72, 20.654, 'serif', 'code', 176.66, 'int Count10 (int n) {'),
        (812.43, 531.1, 21.904, 'serif', 'bug', 50.79, 'int m;'),
        (868.53, 531.05, 21.404, 'serif', 'text', 42.93, '……'),
    ],
    'encoder': [
        (319.8, 432.02, 19.654, 'heading', 'text', 126.72, 'HLS Encoder'),
    ],
    'decoder': [
        (484.87, 540.93, 19.904, 'heading', 'text', 128.71, 'HLS Decoder'),
    ],
    'correction-output': [
        (806.99, 574.86, 17.536, 'heading', 'text', 191.85, 'Buggy Part Correction'),
        (806.06, 599.69, 20.404, 'serif', 'text', 84.51, 'int m = 0;'),
    ],
    'architecture': [
        (296.88, 389.98, 19.654, 'heading', 'text', 134.09, 'HLSDebugger'),
    ],
    'tool-information': [
        (312.93, 550.94, 19.904, 'heading', 'text', 100.62, 'Additional'),
        (313.93, 577.33, 20.654, 'heading', 'text', 115.68, 'Information'),
        (313.43, 602.97, 20.154, 'heading', 'text', 104.11, 'From tools'),
    ],
    'debugger-caption': [
        (19.91, 668.71, 32.209, 'caption', 'text', 38.72, '(b)'),
        (71.42, 668.71, 32.459, 'caption', 'text', 51.63, 'Our'),
        (135.82, 668.71, 32.209, 'caption', 'text', 151.27, 'customized'),
        (299.36, 668.86, 32.209, 'caption', 'text', 49.15, 'bug'),
        (361.03, 668.71, 32.209, 'caption', 'text', 174.97, 'identification'),
        (548.82, 668.71, 32.209, 'caption', 'text', 115.34, 'solution,'),
        (676.39, 668.71, 32.209, 'caption', 'text', 199.39, 'HLSDebugger,'),
        (888.9, 668.71, 32.459, 'caption', 'text', 101.45, 'directly'),
        (1003.12, 668.71, 31.959, 'caption', 'text', 83.85, 'gener-'),
        (19.91, 705.92, 32.959, 'caption', 'text', 51.64, 'ates'),
        (85.81, 705.92, 32.959, 'caption', 'text', 49.15, 'bug'),
        (149.72, 705.92, 32.959, 'caption', 'text', 107.0, 'location'),
        (271.2, 705.92, 32.959, 'caption', 'text', 47.95, 'and'),
        (333.66, 705.92, 32.959, 'caption', 'text', 114.18, 'provides'),
        (461.8, 705.92, 32.959, 'caption', 'text', 49.15, 'bug'),
        (525.46, 705.92, 32.959, 'caption', 'text', 147.55, 'corrections'),
        (687.77, 705.92, 32.959, 'caption', 'text', 101.49, 'without'),
        (803.74, 705.92, 32.959, 'caption', 'text', 121.74, 'requiring'),
        (939.99, 705.92, 32.959, 'caption', 'text', 14.75, 'a'),
        (969.0, 705.92, 32.959, 'caption', 'text', 118.02, 'carefully'),
        (19.91, 743.18, 33.709, 'caption', 'text', 92.19, 'crafted'),
        (131.26, 743.03, 33.709, 'caption', 'text', 104.24, 'prompt.'),
        (254.41, 743.03, 33.709, 'caption', 'text', 51.94, 'The'),
        (324.71, 743.03, 33.709, 'caption', 'text', 193.01, 'HLSDebugger'),
        (537.63, 743.03, 33.709, 'caption', 'text', 46.1, 'can'),
        (602.92, 743.03, 33.709, 'caption', 'text', 53.8, 'also'),
        (675.58, 743.03, 33.959, 'caption', 'text', 83.02, 'utilize'),
        (778.02, 743.03, 33.709, 'caption', 'text', 156.81, 'information'),
        (953.49, 743.18, 33.959, 'caption', 'text', 59.01, '(e.g,'),
        (1031.66, 743.03, 33.709, 'caption', 'text', 55.36, 'Bug'),
        (19.91, 780.64, 32.209, 'caption', 'text', 118.06, 'Location'),
        (149.59, 780.64, 32.209, 'caption', 'text', 145.72, 'Indication)'),
        (306.93, 780.64, 32.459, 'caption', 'text', 64.56, 'from'),
        (383.11, 780.94, 32.709, 'caption', 'text', 62.73, 'HLS'),
        (457.47, 780.79, 32.209, 'caption', 'text', 64.59, 'tools'),
        (533.68, 780.79, 32.459, 'caption', 'text', 25.84, 'to'),
        (571.14, 780.79, 32.209, 'caption', 'text', 71.96, 'assist'),
        (654.73, 780.64, 32.209, 'caption', 'text', 40.28, 'the'),
        (706.93, 780.94, 32.459, 'caption', 'text', 49.15, 'bug'),
        (767.45, 780.79, 32.459, 'caption', 'text', 134.63, 'correction'),
        (913.7, 780.79, 32.209, 'caption', 'text', 107.9, 'process.'),
    ],
}

# Underlines have independent extents in the typeset figure.
UNDERLINES = [
    ("traditional-input",47.26,57.76,166.11,.48),
    ("traditional-prompt",349.65,57.76,75.34,.48),
    ("traditional-response",791.54,58.63,137.24,.49),
    ("traditional-response",791.54,141.69,109.84,.49),
    ("debugger-input",46.63,405.50,159.82,.47),
    ("type-output",804.07,388.22,169.47,1.88),
    ("location-output",805.90,487.57,209.01,.47),
    ("correction-output",807.99,575.38,191.60,.47),
    ("tool-information",313.93,552.29,101.21,.47),
    ("tool-information",313.93,578.18,115.57,.47),
    ("tool-information",313.93,604.07,105.22,.47),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): str(v) for k, v in attrs.items()
    })


def style(fill, stroke=None, weight=1.62):
    attrs = {"fill": PALETTE[fill] if fill else "none"}
    if stroke:
        attrs.update(stroke=PALETTE[stroke], stroke_width=weight)
    return attrs


def box(parent, x, y, w, h, fill=None, stroke=None, r=0):
    return element(parent, "rect", x=x, y=y, width=w, height=h, rx=r,
                   **style(fill, stroke))


def polygon(parent, points, fill, stroke, weight=1.62):
    coords = " ".join(f"{x:.3f},{y:.3f}" for x,y in points)
    return element(parent, "polygon", points=coords, **style(fill, stroke, weight))


def document(parent, x, y, w, h):
    cut = h / 6
    polygon(parent, [(x,y), (x+w-cut,y), (x+w,y+cut), (x+w,y+h), (x,y+h)],
            None, "edge", 1.68 if y < 300 else 1.62)


def arrow(parent, x, y, tip_x, tip_y, width, head):
    length = math.hypot(tip_x-x, tip_y-y)
    angle = math.degrees(math.atan2(tip_y-y, tip_x-x))
    node = element(parent, "g", transform=f"translate({x} {y}) rotate({angle:.4f})")
    neck = length - head
    half = width/2
    polygon(node, [(0,-half/2), (neck,-half/2), (neck,-half), (length,0),
                   (neck,half), (neck,half/2), (0,half/2)], "white", "edge")


def robot(parent, cx, top, scale):
    """One antenna, open face, two eyes and two ear pieces, scaled as a unit."""
    g = element(parent, "g", transform=f"translate({cx} {top}) scale({scale})")
    ink = PALETTE["robot"]
    element(g, "circle", cx=0, cy=6.5, r=6.5, fill=ink)
    box(g,-3.3,10,6.6,12,"robot")
    element(g, "rect", x=-26, y=23, width=52, height=46, rx=6.6,
            **style(None,"robot",6.5))
    element(g, "path", d="M-13 23 L-8 33 Q-7 36 -4 36 H4 Q7 36 8 33 L13 23",
            stroke_linejoin="round", **style(None,"robot",6.4))
    for side in (-1,1):
        element(g, "circle", cx=side*9.8, cy=49.4, r=3.25, fill=ink)
        box(g,side*36.2-3.2,42.8,6.4,13.3,"robot",r=3.2)


def lettering(parent, runs):
    for x, y, size, role, color, width, content in runs:
        node = element(parent, "text", x=x, y=y, font_family=FONTS[role],
                       font_size=size, font_weight="bold" if role in ("heading","bold_serif") else "normal",
                       fill=PALETTE[color], textLength=width, lengthAdjust="spacingAndGlyphs")
        node.text = content


def build():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg,"title").text = "Traditional LLM debugging and the HLSDebugger architecture"
    bands = element(svg,"g",id="backgrounds")
    box(bands,0,0,w,h,"white")
    for band in LAYOUT["bands"]:
        box(bands,*band)
    groups = {name:element(svg,"g",id=name) for name in LABELS}
    box(groups["tool-information"],297.91,519.59,153.94,93.44,"input")
    for name, bounds in LAYOUT["documents"].items():
        document(groups[name],*bounds)
    for name,bounds in {
        "traditional-llm":(635.95,84.04,93.4,92.42),
        "encoder":(317.57,403.2,131.98,102.33),
        "decoder":(478.33,514.76,140.68,95.98),
    }.items():
        box(groups[name],*bounds,stroke="frame")
    box(groups["context"],474.56,417.08,140.68,68.46,"context","context_edge",11.4)
    box(groups["type-head"],642.85,379.89,113.16,64.46,"head","head_edge",10.74)
    box(groups["location-head"],644.27,477.57,113.15,60.23,"head","head_edge",10.03)
    box(groups["location-output"],805.03,513.59,61.87,25.17,"highlight","highlight_edge",4.19)
    robot(groups["traditional-llm"],683.4,86.23,1)
    robot(groups["encoder"],381.62,436.73,.818)
    robot(groups["decoder"],546.03,549.45,.727)
    links = element(svg,"g",id="flow-arrows")
    for spec in LAYOUT["arrows"]:
        arrow(links,*spec)
    plus = [(295,130.6),(310.7,130.6),(310.7,114.9),(316.4,114.9),
            (316.4,130.6),(332.1,130.6),(332.1,136.4),(316.4,136.4),
            (316.4,152.1),(310.7,152.1),(310.7,136.4),(295,136.4)]
    polygon(links,plus,"plus","plus_edge",.65)
    for name, runs in LABELS.items():
        lettering(groups[name],runs)
    for name, x, y, width, height in UNDERLINES:
        box(groups[name],x,y,width,height,"text")
    ET.indent(svg)
    return ET.ElementTree(svg)


if __name__ == "__main__":
    build().write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
