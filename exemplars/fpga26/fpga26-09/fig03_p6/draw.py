"""Editable elastic-circuit rewrite atlas. Run with python3 draw.py."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "ink": "#000000", "white": "#FFFFFF", "suppressor": "#E3ABE7",
    "unit": "#FFF1CC", "data": "#FFE6CC", "green": "#D5E7D4", "pink": "#F7CDCC",
}
FONTS = {"sans": "Liberation Sans", "operator": 16.127, "port": 22.846,
         "caption": 24.19}
LAYOUT = {"width": 2112, "height": 1027, "wire": 4.032, "border": 2.688,
          "dot": 6.72, "head": 9.408, "dash": 8.064}


def element(parent, kind, **attrs):
    return ET.SubElement(parent, kind, {
        key.replace("_", "-"): str(value) for key, value in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, x, y, content, role="operator", bold=True):
    # The reference raster aligns its text baselines to the pixel grid.
    element(parent, "text", x=x, y=round(y), font_size=FONTS[role],
            font_weight="bold" if bold else "normal").text = content


def box(parent, x, y, width, height, radius, color="white", frame=False, dashed=False):
    attrs = {"stroke_dasharray": LAYOUT["dash"]} if dashed else {}
    return element(parent, "rect", x=x, y=y, width=width, height=height, rx=radius,
                   fill=PALETTE[color], stroke=PALETTE["ink"],
                   stroke_width=LAYOUT["wire" if frame else "border"], **attrs)


def operator(parent, x, y, width, height, radius, color, name, tx, ty, dashed=False):
    node_id = f"{parent.get('id')}-{name.rstrip('.').replace(' ', '-')}-{len(parent)}"
    node = element(parent, 'g', id=node_id, aria_label=name)
    box(node, x, y, width, height, radius, color, dashed=dashed)
    label(node, tx, ty, name)


def bubble(parent, x, y):
    element(parent, "circle", cx=x, cy=y, r=LAYOUT["dot"], fill=PALETTE["white"],
            stroke=PALETTE["ink"], stroke_width=LAYOUT["border"])


def wire(parent, route, arrow=True, width=None):
    attrs = {"marker_end": "url(#signal-head)"} if arrow else {}
    element(parent, "path", d=route, fill="none", stroke=PALETTE["ink"],
            stroke_width=width or LAYOUT["wire"], **attrs)


def transition(parent, x, y, tip_y):
    """Broad downward arrow between the two circuit enclosures."""
    size = LAYOUT["wire"]
    wire(parent, f"M{x} {y} V{tip_y - size * 2}", False, 2 * size)
    depth = size * 10 / 3
    half = depth / 2
    element(parent, "path", d=f"M{x} {tip_y} l{-half} {-depth} l{half} {depth/4} "
            f"l{half} {-depth/4} Z", stroke=PALETTE["ink"], stroke_width=2*size)


def divider(parent, x, top, bottom):
    element(parent, "line", x1=x, x2=x, y1=bottom, y2=top, stroke=PALETTE["ink"],
            stroke_width=5.376, stroke_dasharray=16.127)


def rewrite_a(root):
    panel = group(root, "rewrite-A")
    g = group(panel, "A-before")
    box(g, 151.75, 25.47, 276.84, 297.67, 41.53, frame=True)
    wire(g, 'M212.99 264.01 L212.99 274.97')
    wire(g, 'M293.63 264.01 L293.63 274.97')
    operator(g, 172.01, 223.02, 161.27, 40.32, 6.05, 'unit', 'Unit X', 229.91, 248.56)
    wire(g, 'M212.99 154.49 L213.03 196.82 L213.02 209.79')
    wire(g, 'M212.99 69.82 L213.03 73.85 L213.01 100.26')
    operator(g, 185.44, 113.5, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 190.49, 139.7)
    wire(g, 'M293.63 201.52 L293.67 172.63 L293.64 209.79')
    wire(g, 'M293.63 68.48 L294.34 115.51 L293.84 147.3')
    operator(g, 266.08, 160.53, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 271.13, 186.74)
    bubble(g, 245.92, 136.34)
    wire(g, 'M374.26 65.79 L374.3 73.85 L374.3 76.07')
    wire(g, 'M360.82 130.3 L360.86 137.02 L302.36 137.02 C302.36 125.66 284.89 125.66 284.89 137.02 L267.22 137.02')
    wire(g, 'M387.7 130.3 L387.74 181.36 L347.85 181.36')
    operator(g, 346.71, 89.31, 53.76, 40.32, 6.05, 'white', 'Fork', 356.67, 115.51)
    bubble(g, 326.55, 180.69)
    label(g, 204.65, 60.41, 'A', 'port')
    label(g, 365.91, 60.41, 'C', 'port')
    label(g, 285.28, 60.41, 'B', 'port')
    label(g, 204.65, 305.0, 'D', 'port')
    label(g, 285.91, 305.0, 'E', 'port')
    g = group(panel, "A-transition")
    transition(g, 295.19, 327.87, 359.17)
    g = group(panel, "A-after")
    box(g, 145.03, 376.55, 290.28, 287.59, 43.14, frame=True)
    wire(g, 'M294.2 492.12 L294.2 549.44')
    wire(g, 'M213.57 492.12 L213.57 518.95 L213.57 489.38 L213.57 502.41')
    wire(g, 'M214.34 422.24 L213.93 437.9')
    wire(g, 'M294.43 422.24 L294.31 437.9')
    operator(g, 172.58, 451.14, 161.27, 40.32, 6.05, 'unit', 'Unit X', 229.91, 477.02)
    wire(g, 'M379.64 422.24 L379.94 437.9')
    wire(g, 'M366.77 492.12 L366.77 536.42 L302.94 536.45 C302.94 525.09 285.47 525.1 285.47 536.46 L267.8 536.47')
    wire(g, 'M393.65 492.12 L393.65 583.46 L348.43 583.5')
    operator(g, 352.66, 451.14, 53.76, 40.32, 6.05, 'white', 'Fork', 362.05, 477.02)
    wire(g, 'M294.2 603.67 L292.32 603.61 L292.31 609.92')
    operator(g, 266.66, 562.68, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 271.13, 588.56)
    bubble(g, 327.13, 582.84)
    wire(g, 'M213.57 556.63 L213.57 590.17 L213.24 609.92')
    operator(g, 186.02, 515.64, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 190.49, 541.53)
    bubble(g, 246.5, 535.8)
    label(g, 205.99, 412.51, 'A', 'port')
    label(g, 372.63, 412.51, 'C', 'port')
    label(g, 286.62, 412.51, 'B', 'port')
    label(g, 204.65, 640.97, 'D', 'port')
    label(g, 284.57, 640.97, 'E', 'port')
    g = group(panel, "A-notes")
    label(g, 246.24, 692.04, 'Rewrite A', 'caption')
    label(g, 167.1, 721.61, 'Context: #A == #B == #C', 'caption', bold=False)
    label(g, 116.24, 749.83, 'Requires Unit X be side-effect-free', 'caption', bold=False)
    label(g, 18.52, 779.39, 'Requires Unit X to consume one token on each input', 'caption', bold=False)
    label(g, 104.55, 807.62, 'to produce one token on each output', 'caption', bold=False)
    label(g, 60.87, 865.4, 'Allows eager execution of straight data paths', 'caption', bold=False)


def rewrite_b(root):
    panel = group(root, "rewrite-B")
    g = group(panel, "B-before")
    box(g, 682.59, 23.46, 295.66, 335.97, 44.35, frame=True)
    wire(g, 'M911.05 68.48 L911.05 81.45')
    wire(g, 'M790.1 287.53 L790.1 300.5')
    operator(g, 708.79, 246.54, 161.27, 40.32, 6.05, 'data', 'Mux', 773.3, 272.75)
    wire(g, 'M749.78 162.55 L749.78 233.31')
    wire(g, 'M749.78 68.48 L750.45 96.7 L750.15 108.32')
    operator(g, 722.23, 121.56, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 726.71, 147.77)
    wire(g, 'M830.42 227.06 L830.42 233.31')
    wire(g, 'M830.42 68.48 L831.09 128.28 L830.58 172.83')
    operator(g, 802.87, 186.07, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 807.34, 212.27)
    bubble(g, 782.71, 141.72)
    wire(g, 'M897.61 132.98 L897.61 142.39 L804.01 142.39')
    wire(g, 'M911.05 132.98 L911.39 147.3')
    wire(g, 'M924.49 132.98 L924.49 143.74 L951.37 143.74 L951.37 267.37 L884.64 267.37')
    operator(g, 883.5, 92.0, 53.76, 40.32, 6.05, 'white', 'Fork', 892.89, 118.2)
    bubble(g, 863.34, 206.23)
    wire(g, 'M911.72 194.8 L911.72 206.9 L897.61 206.9 L884.64 206.9')
    operator(g, 887.53, 160.53, 47.04, 33.6, 5.04, 'green', 'NOT', 894.02, 182.71)
    label(g, 902.12, 57.73, 'C', 'port')
    label(g, 740.86, 57.73, 'A', 'port')
    label(g, 821.49, 57.73, 'B', 'port')
    label(g, 781.18, 338.6, 'D', 'port')
    label(g, 758.52, 244.53, 'T', 'operator')
    label(g, 808.24, 244.53, 'F', 'operator')
    g = group(panel, "B-transition")
    transition(g, 829.74, 362.79, 394.09)
    g = group(panel, "B-after")
    box(g, 642.27, 415.52, 376.29, 430.04, 56.44, frame=True)
    wire(g, 'M696.03 631.07 L696.03 650.08')
    wire(g, 'M722.91 704.31 L722.91 715.94')
    wire(g, 'M749.78 631.07 L749.78 650.08')
    operator(g, 668.48, 663.32, 107.51, 40.32, 6.05, 'data', 'Mux', 706.11, 689.35)
    wire(g, 'M813.95 538.0 L813.95 610.78')
    wire(g, 'M850.91 538.0 L851.34 548.29')
    wire(g, 'M832.3 473.5 L832.35 483.78')
    operator(g, 794.8, 497.02, 73.91, 40.32, 6.05, 'green', 'Fork', 814.27, 522.71)
    wire(g, 'M832.43 665.0 L832.43 749.29 L778.47 749.32')
    operator(g, 794.8, 624.01, 73.91, 40.32, 6.05, 'green', 'Mux', 815.63, 649.04)
    wire(g, 'M722.91 770.16 V789.18')
    operator(g, 695.36, 729.17, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 699.83, 755.2)
    wire(g, 'M851.92 595.79 L851.39 610.78')
    operator(g, 824.37, 561.52, 53.76, 33.6, 5.04, 'green', 'NOT', 834.22, 583.19)
    bubble(g, 757.17, 748.66)
    wire(g, 'M911.05 631.07 L911.05 644.87 L883.3 644.86')
    wire(g, 'M924.49 631.07 L924.49 684.11 L841.17 684.14 C841.17 672.78 823.7 672.78 823.7 684.14 L790.57 684.15')
    wire(g, 'M937.93 631.07 L937.93 645.01 L970.18 645.01 L970.18 442.08 L925.16 442.08 L925.16 453.72')
    operator(g, 896.94, 590.08, 53.76, 40.32, 6.05, 'pink', 'Fork', 906.32, 615.44)
    wire(g, 'M924.49 569.25 L924.49 576.84')
    operator(g, 896.94, 528.26, 53.76, 40.32, 6.05, 'pink', 'Init. F', 902.31, 553.62)
    wire(g, 'M925.16 501.22 L924.82 515.02')
    operator(g, 900.97, 466.95, 47.04, 33.6, 5.04, 'pink', 'NOT', 907.46, 489.11)
    label(g, 687.1, 620.82, 'A', 'port')
    label(g, 742.2, 620.82, 'B', 'port')
    label(g, 713.98, 821.05, 'D', 'port')
    label(g, 824.18, 464.92, 'C', 'port')
    label(g, 706.11, 661.13, 'T', 'operator')
    label(g, 728.95, 661.13, 'F', 'operator')
    label(g, 821.68, 622.16, 'T')
    label(g, 833.78, 622.16, 'F')
    g = group(panel, "B-notes")
    label(g, 769.23, 872.12, 'Rewrite B', 'caption')
    label(g, 690.55, 901.69, 'Context: #A == #B == #C', 'caption', bold=False)
    label(g, 672.4, 940.66, 'Allows both paths to eagerly', 'caption', bold=False)
    label(g, 718.81, 970.23, 'execute past a mux', 'caption', bold=False)


def rewrite_c(root):
    panel = group(root, "rewrite-C")
    g = group(panel, "C-before")
    box(g, 1162.38, 23.46, 295.66, 295.66, 44.35, frame=True)
    wire(g, 'M1396.22 74.52 L1396.22 87.49')
    wire(g, 'M1271.24 242.51 L1271.24 255.48')
    wire(g, 'M1311.55 77.21 L1312.2 140.38 L1311.7 188.28')
    operator(g, 1189.93, 201.52, 161.27, 40.32, 6.05, 'data', 'Mux', 1254.41, 227.06)
    wire(g, 'M1231.69 171.28 L1231.27 188.28')
    wire(g, 'M1232.27 77.21 L1232.91 105.43 L1232.36 117.07')
    operator(g, 1204.14, 130.3, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 1209.16, 155.83)
    bubble(g, 1264.61, 150.45)
    wire(g, 'M1382.78 139.03 L1382.75 151.13 L1320.29 151.13 C1320.29 139.77 1302.82 139.77 1302.82 151.13 L1285.91 151.13')
    wire(g, 'M1409.66 139.03 L1409.63 222.35 L1365.78 222.35')
    operator(g, 1368.67, 98.04, 53.76, 40.32, 6.05, 'white', 'Fork', 1378.03, 123.58)
    label(g, 1387.27, 63.1, 'C', 'port')
    label(g, 1223.31, 63.1, 'A', 'port')
    label(g, 1302.6, 63.1, 'B', 'port')
    label(g, 1262.29, 292.91, 'D', 'port')
    label(g, 1242.32, 197.49, 'T', 'operator')
    label(g, 1290.7, 198.83, 'F', 'operator')
    g = group(panel, "C-transition")
    transition(g, 1310.88, 333.36, 364.66)
    g = group(panel, "C-after")
    box(g, 1056.89, 380.55, 509.33, 472.22, 56.67, frame=True)
    wire(g, 'M1110.32 633.21 L1110.54 659.61')
    wire(g, 'M1164.08 633.21 L1164.29 659.61')
    wire(g, 'M1137.52 713.84 L1137.52 721.43')
    operator(g, 1083.09, 672.85, 107.51, 40.32, 6.05, 'data', 'Mux', 1121.37, 698.76)
    wire(g, 'M1288.0 427.75 L1288.05 438.03')
    wire(g, 'M1306.61 492.26 L1306.56 505.64 L1365.69 505.64 L1365.7 519.0')
    wire(g, 'M1269.65 492.26 L1269.6 505.64 L1224.58 505.64 L1224.54 619.46')
    operator(g, 1250.5, 451.27, 73.91, 40.32, 6.05, 'white', 'Fork', 1269.85, 477.02)
    wire(g, 'M1243.02 673.68 L1242.99 755.47 L1191.75 755.5')
    operator(g, 1205.39, 632.7, 73.91, 40.32, 6.05, 'green', 'Mux', 1226.86, 658.44)
    wire(g, 'M1479.54 540.64 L1479.51 553.08 L1435.07 553.07')
    operator(g, 1441.91, 499.65, 73.91, 40.32, 6.05, 'pink', 'Init. F', 1458.01, 525.4)
    wire(g, 'M1384.21 573.23 L1384.22 586.21')
    operator(g, 1346.58, 532.24, 73.91, 40.32, 6.05, 'pink', 'Mux', 1367.97, 557.65)
    wire(g, 'M1429.82 492.26 L1429.79 505.64 L1402.64 505.64 L1402.66 519.0')
    operator(g, 1392.19, 451.27, 73.91, 40.32, 6.05, 'pink', 'True', 1412.76, 477.02, dashed=True)
    wire(g, 'M1402.01 640.42 L1401.97 652.13 L1531.25 652.13 L1531.25 474.73 L1479.51 474.73 L1479.53 486.41')
    wire(g, 'M1365.05 640.42 L1365.01 653.47 L1293.88 653.51')
    wire(g, 'M1383.53 640.42 L1383.56 693.65 L1251.75 693.67 C1251.74 682.31 1234.27 682.32 1234.28 693.68 L1205.19 693.68')
    operator(g, 1345.9, 599.43, 73.91, 40.32, 6.05, 'pink', 'Fork', 1365.26, 624.85)
    wire(g, 'M1288.13 600.11 L1288.14 613.15 L1261.54 613.15 L1261.52 619.46')
    operator(g, 1250.5, 559.12, 73.91, 40.32, 6.05, 'green', 'True', 1270.31, 584.53, dashed=True)
    wire(g, 'M1137.52 775.66 L1137.13 802.07')
    operator(g, 1109.97, 734.67, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 1115.09, 760.58)
    bubble(g, 1170.45, 754.83)
    label(g, 1102.36, 622.16, 'A', 'port')
    label(g, 1156.12, 622.16, 'B', 'port')
    label(g, 1279.76, 419.23, 'C', 'port')
    label(g, 1129.24, 834.49, 'D', 'port')
    label(g, 1121.37, 669.2, 'T', 'operator')
    label(g, 1144.21, 669.2, 'F', 'operator')
    label(g, 1231.57, 631.57, 'T')
    label(g, 1243.66, 631.57, 'F')
    label(g, 1372.67, 530.77, 'T')
    label(g, 1384.77, 530.77, 'F')
    g = group(panel, "C-notes")
    label(g, 1274.55, 876.15, 'Rewrite C', 'caption')
    label(g, 1231.5, 905.72, 'Context: #A == #C', 'caption', bold=False)
    label(g, 1172.35, 933.94, 'Context: #B == #(C == False)', 'caption', bold=False)
    label(g, 1203.26, 972.91, 'Allows only one path to', 'caption', bold=False)
    label(g, 1179.74, 1002.48, 'eagerly execute past a mux', 'caption', bold=False)


def rewrite_d(root):
    panel = group(root, "rewrite-D")
    g = group(panel, "D-before")
    box(g, 1706.63, 23.46, 295.66, 295.66, 44.35, frame=True)
    wire(g, 'M1937.11 73.85 L1937.11 86.82')
    wire(g, 'M1812.13 241.84 L1812.13 254.81')
    wire(g, 'M1852.44 76.54 L1853.11 139.7 L1852.59 187.61')
    operator(g, 1730.82, 200.85, 161.27, 40.32, 6.05, 'data', 'Mux', 1796.0, 227.06)
    wire(g, 'M1772.58 170.61 L1772.16 187.61')
    wire(g, 'M1773.15 76.54 L1773.83 104.76 L1773.26 116.4')
    operator(g, 1745.03, 129.62, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 1749.4, 155.83)
    bubble(g, 1805.5, 149.78)
    wire(g, 'M1923.67 138.36 L1923.67 150.45 L1861.18 150.45 C1861.18 139.1 1843.71 139.1 1843.71 150.45 L1826.8 150.45')
    wire(g, 'M1950.55 138.36 L1950.55 152.67')
    operator(g, 1909.56, 97.37, 53.76, 40.32, 6.05, 'white', 'Fork', 1919.62, 123.58)
    wire(g, 'M1950.55 206.9 L1950.55 221.68 L1906.67 221.68')
    operator(g, 1923.0, 165.91, 53.76, 40.32, 6.05, 'data', 'Init. F', 1929.04, 192.12)
    label(g, 1928.86, 63.1, 'C', 'port')
    label(g, 1764.9, 63.1, 'A', 'port')
    label(g, 1844.19, 63.1, 'B', 'port')
    label(g, 1803.87, 292.91, 'D', 'port')
    label(g, 1782.56, 197.49, 'T', 'operator')
    label(g, 1832.28, 198.83, 'F', 'operator')
    g = group(panel, "D-transition")
    transition(g, 1853.11, 327.1, 358.39)
    g = group(panel, "D-after")
    box(g, 1619.28, 386.31, 470.36, 458.27, 54.99, frame=True)
    wire(g, 'M1685.5 615.6 L1685.72 642.01')
    wire(g, 'M1739.26 615.6 L1739.48 642.01')
    wire(g, 'M1712.71 696.23 L1712.71 703.83')
    operator(g, 1658.28, 655.25, 107.51, 40.32, 6.05, 'data', 'Mux', 1696.55, 681.29)
    wire(g, 'M1980.81 494.65 L1980.78 507.12 L1936.34 507.1')
    operator(g, 1943.18, 453.66, 73.91, 40.32, 6.05, 'pink', 'Init. F', 1959.28, 479.71)
    wire(g, 'M1840.02 445.76 L1839.82 473.01')
    wire(g, 'M1867.29 527.24 L1867.29 535.84')
    operator(g, 1811.48, 486.25, 110.28, 40.32, 6.05, 'pink', 'Mux', 1851.1, 511.96)
    wire(g, 'M1931.09 446.27 L1931.06 459.15 L1894.91 459.15 L1894.88 473.01')
    operator(g, 1893.46, 405.28, 73.91, 40.32, 6.05, 'pink', 'True', 1914.03, 431.33, dashed=True)
    wire(g, 'M1885.77 590.07 L1885.77 599.45 L2032.52 599.45 L2032.52 430.12 L1980.78 430.12 L1980.8 440.43')
    wire(g, 'M1848.81 590.07 L1848.81 599.45 L1825.56 599.45 L1825.56 610.09')
    wire(g, 'M1867.29 590.07 L1867.36 737.87 L1766.93 737.89')
    operator(g, 1829.66, 549.08, 73.91, 40.32, 6.05, 'pink', 'Fork', 1849.06, 575.12)
    wire(g, 'M1712.71 758.05 L1712.32 784.46')
    operator(g, 1685.16, 717.06, 53.76, 40.32, 6.05, 'suppressor', 'Supp.', 1690.27, 743.11)
    bubble(g, 1745.63, 737.22)
    wire(g, 'M1825.59 664.32 L1825.56 676.05 L1780.37 676.08')
    operator(g, 1798.04, 623.33, 53.76, 40.32, 6.05, 'data', 'Init. F', 1804.06, 649.04)
    label(g, 1677.55, 604.69, 'A', 'port')
    label(g, 1731.3, 604.69, 'B', 'port')
    label(g, 1832.1, 436.7, 'C', 'port')
    label(g, 1704.43, 818.37, 'D', 'port')
    label(g, 1849.75, 481.05, 'T', 'operator')
    label(g, 1872.6, 481.05, 'F', 'operator')
    label(g, 1695.21, 651.72, 'T', 'operator')
    label(g, 1718.05, 651.72, 'F', 'operator')
    g = group(panel, "D-notes")
    label(g, 1795.31, 869.43, 'Rewrite D', 'caption')
    label(g, 1752.26, 899.0, 'Context: #A == #C', 'caption', bold=False)
    label(g, 1693.11, 927.22, 'Context: #B == #(C == False)', 'caption', bold=False)
    label(g, 1713.48, 968.88, 'Allows eager loop reentry,', 'caption', bold=False)
    label(g, 1693.09, 998.45, 'which can multiply throughput', 'caption', bold=False)


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg",
                      "width": str(width), "height": str(height),
                      "viewBox": f"0 0 {width} {height}", "font-family": FONTS["sans"]})
    element(root, "title").text = "Elastic circuit rewrites for eager execution"
    element(root, "rect", width=width, height=height, fill=PALETTE["white"])
    defs = element(root, "defs")
    head = LAYOUT["head"]
    marker = element(defs, "marker", id="signal-head", markerUnits="userSpaceOnUse",
                     orient="auto", markerWidth=2*head, markerHeight=2*head,
                     refX=0, refY=0, overflow="visible")
    element(marker, "path", d=f"M{head} 0 L0 {head/2} V{-head/2} Z",
            stroke=PALETTE["ink"], stroke_width=LAYOUT["wire"])
    separators = group(root, "column-dividers")
    for x, top in [(614.72, 20.1), (1039.39, 22.79), (1595.76, 22.79)]:
        divider(separators, x, top, 1003.82)
    for draw_panel in (rewrite_a, rewrite_b, rewrite_c, rewrite_d):
        draw_panel(root)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
