"""Generate the three editable panels of DAC 2025 Figure 1 in crop pixels."""
from pathlib import Path
from math import atan2, cos, sin, degrees
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", slot="#f1f2f1", header="#bebfbe",
               cyan="#00afef", red="#ff0000", brace="#7e7f7e", neutral="#d7d7d7",
               cool="#dbedf3", warm="#fbebdd", blue_edge="#2e75b5")
FONTS = {"serif": "Nimbus Roman", "key": "Liberation Serif", "caption": "Liberation Serif"}
LAYOUT = dict(width=977, height=753, stroke=1.335, cell=42.744, header=79.08,
              art_slot=37.38, radix_slot=36.74, font_size=23.94)


def element(parent, tag, **attributes):
    attrs = {k.replace("_", "-"): str(v) for k, v in attributes.items()}
    return ET.SubElement(parent, tag, attrs)


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, x, y, width, height, fill="paper", edge="ink", weight=None):
    return element(parent, "rect", x=x, y=y, width=width, height=height,
                   fill=PALETTE[fill], stroke=PALETTE[edge],
                   stroke_width=weight or LAYOUT["stroke"], stroke_linejoin="round")


def path(parent, data, edge="ink", weight=None, **attrs):
    return element(parent, "path", d=data, fill="none", stroke=PALETTE[edge],
                   stroke_width=weight or LAYOUT["stroke"], **attrs)


def head(parent, x, y, angle, color):
    element(parent, "path", d="M0 0 L-10.35 -5.18 Q-7.9 0 -10.35 5.18 Z",
            fill=PALETTE[color], transform=f"translate({x} {y}) rotate({degrees(angle)})")


def arrow(parent, x, y, tip_x, tip_y, color="ink"):
    a = atan2(tip_y-y, tip_x-x)
    end_x, end_y = tip_x-7.84*cos(a), tip_y-7.84*sin(a)
    path(parent, f"M{x} {y} L{end_x} {end_y}", color, stroke_linecap="round")
    head(parent, tip_x, tip_y, a, color)


def array(parent, name, x, y, width, cells, size, header=False):
    """Sparse row with explicit byte positions for occupied slots."""
    row = group(parent, name)
    box(row, x, y, width, size)
    if header:
        box(row, x-LAYOUT["header"], y, LAYOUT["header"], size, "header")
    for left, edge in cells:
        box(row, left, y, size, size, "slot", edge, 2 if edge != "ink" else None)


def leaf(parent, name, x, y, fill, edge):
    element(group(parent, name), "ellipse", cx=x, cy=y, rx=35.55, ry=15.07,
            fill=PALETTE[fill], stroke=PALETTE[edge], stroke_width=.64)


def traditional(parent):
    s = LAYOUT["radix_slot"]
    rows = [
        ("root",158.49,41.29,275.56,[(158.49,"cyan"),(250.34,"ink"),(342.18,"ink")]),
        ("second-byte",157.95,110.43,275.57,[(203.25,"ink"),(249.81,"cyan")]),
        ("third-byte-left",25.31,182.08,245.93,[(209.02,"ink")]),
        ("third-byte-right",287,181.79,245.92,[(470.72,"cyan")]),
        ("last-byte-left",24.4,257.12,245.92,[(116.25,"ink")]),
        ("last-byte-right",286.08,256.82,245.92,[(377.93,"cyan"),(438.55,"red")])]
    for row in rows:
        array(parent, *row, s)
    routes = group(parent, "traditional-routes")
    for args in [(176.86,78.03,295.73,110.44,"cyan"),(221.62,147.17,148.28,182.3),
                 (268.18,147.17,409.96,181.79,"cyan"),(227.4,218.82,147.36,257.13),
                 (489.08,218.53,409.05,256.82,"cyan"),(134.62,293.86,150.77,324.24),
                 (396.29,293.57,332.12,324.24,"cyan"),(456.92,293.57,478.7,324.24,"red")]:
        arrow(routes,*args)
    path(parent,"M21.39 305.87 H549.76",weight=2.67,stroke_dasharray="18.69 13.35",stroke_linecap="round")
    for i,(x,fill,edge) in enumerate([(150.77,"neutral","ink"),(332.13,"cool","blue_edge"),
                                       (478.7,"warm","red")],1):
        leaf(parent,f"traditional-key-{i}",x,339.31,fill,edge)


def adaptive(parent):
    s = LAYOUT["art_slot"]
    array(parent,"node-A",587.67,42.14,280.34,[(681.12,"ink"),(774.55,"ink"),(587.67,"cyan")],s,True)
    array(parent,"node-B",646.85,119.07,213.37,[(721.62,"ink"),(758.99,"cyan")],s,True)
    array(parent,"node-C",656.54,267.5,213.37,[(731.28,"cyan"),(768.65,"red")],s,True)
    routes = group(parent,"adaptive-routes")
    for args in [(606.35,79.53,753.55,119.07,"cyan"),(777.68,156.46,749.97,267.49,"cyan"),
                 (740.3,156.46,670.12,166.93),(749.97,304.88,682.22,322.96,"cyan"),
                 (787.37,304.88,848.5,322.96,"red")]:
        arrow(routes,*args)
    leaf(parent,"adaptive-key-1",670.12,182,"neutral","ink")
    leaf(parent,"adaptive-key-2",682.22,338.02,"cool","blue_edge")
    leaf(parent,"adaptive-key-3",848.5,338.02,"warm","red")
    lock = group(parent,"node-C-lock")
    path(lock,"M767.4 248.2 V245.4 a4.13 4.35 0 0 1 8.26 0 v2.8","cyan",3.3)
    box(lock,763.32,248.24,16.41,13.96,"slot","cyan",2)
    path(lock,"M767.08 252.7 h8.84 M767.08 255.21 h8.84","cyan",2)


def brace(parent, x, y, width, shoulder, peak):
    """Overbrace spanning a contiguous group of fields; y is its lower edge."""
    g = element(parent, "g", transform=f"translate({x} {y})")
    mid = -7.34
    path(g, f"M0 0 Q{shoulder*.5} {mid} {shoulder} {mid} H{peak-7.34} "
            f"q7.34 0 7.34 -7.34 v3.67 q0 3.67 3.67 3.67 H{width-shoulder} "
            f"Q{width-shoulder*.5} {mid} {width} 0", "brace")


def node_formats(parent):
    cell = LAYOUT["cell"]
    for name,x,y,count in [("N4",103.75,509.45,8),("N16",102.64,649.03,8),
                           ("N48",570.63,509.83,9),("N256",571.81,649.21,9)]:
        row = group(parent,"format-"+name)
        box(row,x,y,335.55,cell)
        box(row,x-LAYOUT["header"],y,LAYOUT["header"],cell,"header")
        for i in range(count):
            # The source N256 row compresses the ellipsis cell slightly.
            if name == "N256" and i >= 4:
                left = (742.09, 784.67, 827.44, 870.17, 912.91)[i-4]
            else:
                left = x+i*cell
            box(row,left,y,cell,cell)
    # Width, shoulder and peak distances follow the fields each brace groups.
    for bounds in [(103.75,509.45,170.98,11,84.63),(274.73,509.45,170.98,20,85.49),
                   (102.64,648.48,170.98,20.8,83.46),(273.24,648.95,170.97,20,85.46),
                   (570.63,509.83,213.72,23.3,106.87),(784.35,510.84,170.98,20,88.45),
                   (571.94,648.72,384.48,39.5,196.66)]:
        brace(parent,*bounds)
    for x,y in [(296.91,535.09),(339.65,535.09),(381.56,535.09),(424.72,535.09),
                (294.99,674.4),(338.2,675.43),(422.8,674.4),
                (805.71,535.42),(848.47,535.42),(933.71,534.36)]:
        arrow(parent,x,y,x,y+32.06)
    links = group(parent,"N48-slot-to-pointer")
    curves = [
        ("M592.44 540.78 C612.12 563.48 647.27 579.02 697.65 578.64 S810.48 562.7 842.28 540.23",848.47,535.42,-.66),
        ("M634.83 540.78 C668.12 563.48 692.04 565.35 717.43 563.52 S767.37 556.65 798.9 539.3",805.71,535.42,-.52),
        ("M763.45 521.1 C793.72 513.53 828.48 513.92 858.86 515.1 S907.57 517.71 927.25 529.89",933.71,534.36,.61)]
    for curve,x,y,angle in curves:
        path(links,curve,stroke_dasharray="4 4")
        head(links,x,y,angle,"ink")


# Text runs use their left baseline; mixed-style captions share a baseline.
# (panel, style, size, ink, runs); each run sets its baseline and tracking.
LABELS = [
    ("adaptive", "bold", LAYOUT["font_size"], "cyan", [
        (612.88, 374.93, 'Key2: 541217', 0),
        (614.33, 396.18, '(0x00084221)', 0),
    ]),
    ("adaptive", "bold", LAYOUT["font_size"], "ink", [
        (644.46, 34.03, '...', 0.15),
        (737.74, 34.03, '...', 0.2),
        (812.51, 34.03, '...', 0.05),
        (778.62, 36.95, 'F2', -0.05),
        (594.55, 38.14, '00', 0),
        (688.01, 38.14, '08', 0),
        (837.11, 38.18, 'FF', 0.05),
        (510.22, 68.1, 'Header', 0.08),
        (870.28, 68.04, 'node_A', 0.08),
        (569.43, 145.04, 'Header', 0),
        (657.47, 145.04, 'Meta', 0.2),
        (728.51, 145.04, '02', -0.05),
        (765.93, 145.24, '08', 0.2),
        (871.63, 145.04, 'node_B', 0.1),
        (599.04, 214.88, 'Key1: 148001', 0),
        (600.49, 237.17, '(0x00024221)', 0),
        (605.18, 262.11, 'N4', 0),
        (877.92, 294.11, 'node_C', 0.05),
    ]),
    ("adaptive", "bold", LAYOUT["font_size"], "red", [
        (779.24, 375.03, 'Key3: 541235', 0),
        (780.67, 396.18, '(0x00084233)', 0),
    ]),
    ("adaptive", "bold", LAYOUT["font_size"], "ink", [
        (521.97, 37.09, 'N256', 0.1),
        (595.51, 114.08, 'N4', 0.2),
        (579.1, 293.09, 'Header', 0.1),
        (667.14, 292.99, 'Meta', 0.15),
        (738.0, 293.09, '21', 0.35),
        (775.2, 293.29, '33', 0.25),
    ]),
    ("adaptive", "normal", LAYOUT["font_size"], "ink", [
        (664.68, 344.98, 'KV', 0.3),
        (831.01, 344.98, 'KV', 0.05),
    ]),
    ("adaptive", "normal", LAYOUT["font_size"], "ink", [
        (652.74, 188.99, 'KV', 0.35),
    ]),
    ("adaptive", "normal", 26.65, "ink", [
        (624.72, 427.01, '(b) Adaptive Radix Tree', 0.15),
    ]),
    ("formats", "bold", LAYOUT["font_size"], "ink", [
        (510.54, 504.14, 'N48', 0.15),
        (26.21, 538.09, 'Header', 0.08),
        (113.15, 538.09, '00', 0.35),
        (155.88, 538.09, '01', 0),
        (195.74, 538.29, '3D', 0.35),
        (237.37, 538.09, 'EE', 0.05),
        (493.19, 539.07, 'Header', 0.08),
        (580.14, 539.07, '00', 0.35),
        (622.93, 539.07, '01', -0.05),
        (705.27, 539.07, 'FE', 0.2),
        (748.7, 539.07, 'FF', 0),
        (506.78, 644.0, 'N256', 0.2),
        (44.4, 646.1, 'N16', 0.15),
        (25.06, 678.09, 'Header', 0.1),
        (111.86, 678.09, '12', -0.05),
        (154.79, 678.09, '15', 0.35),
        (236.28, 678.09, 'EE', 0.15),
        (494.62, 678.08, 'Header', 0),
        (581.34, 678.08, '00', 0.2),
        (624.08, 678.08, '01', 0.05),
        (666.87, 678.08, '02', -0.05),
        (709.61, 678.28, '03', -0.05),
        (790.53, 678.08, 'FC', 0.2),
        (833.27, 678.08, 'FD', 0.25),
        (876.65, 678.08, 'FE', 0.08),
        (920.13, 678.08, 'FF', 0.1),
    ]),
    ("formats", "bold", LAYOUT["font_size"], "ink", [
        (49.53, 503.95, 'N4', 0.15),
    ]),
    ("formats", "dots", LAYOUT["font_size"], "ink", [
        (665.59, 539.38, '…', 0),
        (879.38, 539.38, '…', 0),
        (197.52, 678.66, '…', 0),
        (368.53, 678.66, '…', 0),
    ]),
    ("formats", "dots", LAYOUT["font_size"], "ink", [
        (751.65, 678.79, '…', 0),
    ]),
    ("formats", "italic", LAYOUT["font_size"], "ink", [
        (898.72, 465.91, 'child', 0.1),
        (387.23, 466.97, 'child', 0.2),
        (826.34, 490.03, 'pointers', 0.08),
        (131.85, 493.05, 'partial keys', 0),
        (392.23, 603.88, 'child', 0.05),
        (133.02, 627.9, 'partial keys', 0),
        (320.01, 628.05, 'pointers', 0),
        (767.48, 632.03, 'child pointers', 0.05),
    ]),
    ("formats", "italic", LAYOUT["font_size"], "ink", [
        (321.11, 490.99, 'pointers', 0),
    ]),
    ("formats", "normal", 21.46, "ink", [
        (718.66, 484.97, 'slots', 0),
    ]),
    ("formats", "normal", LAYOUT["font_size"], "ink", [
        (784.82, 466.01, '48 (8-byte)', 0.15),
        (285.55, 466.87, '4 (8-byte)', 0.15),
        (140.3, 469.03, '4 (1-byte)', 0.2),
        (592.99, 484.97, '256 (1-byte)', 0.15),
        (135.11, 604.08, '16 (1-byte)', 0.2),
        (278.19, 604.03, '16 (8-byte)', 0.15),
        (641.36, 632.03, '256 (8-byte)', 0.1),
    ]),
    ("formats", "normal", 26.59, "ink", [
        (110.94, 728.04, '(c) Four types of internal nodes (i.e., N4, N16, N48, and N256) in ART', 0),
    ]),
    ("traditional", "bold", LAYOUT["font_size"], "cyan", [
        (249.24, 375.88, 'Key2: 541217', -0.05),
        (250.71, 397.07, '(0x00084221)', 0),
    ]),
    ("traditional", "bold", LAYOUT["font_size"], "ink", [
        (218.6, 33.04, '...', 0.15),
        (310.47, 33.04, '...', 0.05),
        (383.96, 33.04, '...', 0.05),
        (164.91, 37.1, '00', 0.1),
        (256.79, 37.15, '08', 0.35),
        (349.68, 37.1, 'F2', -0.05),
        (403.38, 37.15, 'FF', 0.15),
        (164.34, 106.09, '00', 0.2),
        (256.21, 106.09, '08', 0.35),
        (403.38, 106.09, 'FF', 0.15),
        (209.5, 106.21, '02', 0),
        (39.59, 122.94, 'Node', 0.2),
        (293.44, 177.07, '00', 0.1),
        (477.18, 177.07, '42', 0.05),
        (510.88, 177.07, 'FF', 0.3),
        (30.96, 253.2, '00', 0.25),
        (122.63, 253.05, '21', 0.25),
        (245.0, 253.3, 'FF', 0.25),
        (33.58, 331.99, 'Leaf', 0.15),
        (30.24, 354.09, 'Node', 0.3),
        (82.15, 374.92, 'Key1: 148001', 0),
    ]),
    ("traditional", "bold", LAYOUT["font_size"], "red", [
        (403.23, 375.93, 'Key3: 541235', 0),
        (405.11, 397.27, '(0x00084233)', 0),
    ]),
    ("traditional", "bold", LAYOUT["font_size"], "ink", [
        (24.22, 102.04, 'Internal', 0.05),
        (31.65, 178.11, '00', 0.35),
        (215.46, 178.11, '42', -0.05),
        (247.77, 178.11, 'FF', 0.05),
        (292.53, 252.08, '00', 0),
        (384.21, 252.08, '21', 0.35),
        (444.61, 252.28, '33', 0.05),
        (507.27, 252.23, 'FF', 0.25),
        (83.61, 397.09, '(0x00024221)', 0),
    ]),
    ("traditional", "normal", LAYOUT["font_size"], "ink", [
        (133.21, 346.91, 'KV', 0.35),
        (314.7, 347.06, 'KV', 0),
        (461.08, 347.06, 'KV', 0.35),
    ]),
    ("traditional", "normal", 26.65, "ink", [
        (162.22, 427.01, '(a) Traditional Radix Tree', 0.08),
    ]),
]


def labels(panels):
    for panel, style, size, color, runs in LABELS:
        for x, y, content, tracking in runs:
            if style == "dots":
                for dx in (4, 12, 20):
                    element(panels[panel], "circle", cx=x+dx, cy=y-8.6, r=2.1)
                continue
            face = "serif"
            if content.startswith("Key"):
                face = "key"
            elif content.startswith("(c)"):
                face = "caption"
            attrs = {"font_weight": "bold"} if style == "bold" else {"font_style": style}
            element(panels[panel], "text", x=x, y=y, font_size=size,
                    font_family=FONTS[face], fill=PALETTE[color],
                    letter_spacing=tracking, **attrs).text = content


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                     viewBox=f"0 0 {w} {h}",attrib={"font-family": FONTS["serif"]})
    element(svg,"title").text = "Traditional and adaptive radix trees and four ART node formats"
    element(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    panels = {name: group(svg,name) for name in ("traditional","adaptive","formats")}
    traditional(panels["traditional"])
    adaptive(panels["adaptive"])
    node_formats(panels["formats"])
    labels(panels)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
