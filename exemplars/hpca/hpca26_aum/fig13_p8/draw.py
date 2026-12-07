"""Rebuild the Fig. 13 page crop using editable SVG geometry (standard library)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", grid="#D8D9D8",
               GenA="#6FAC46", GenB="#FFC000", GenC="#5B9BD4", accent="#FF0000")
FONTS = dict(chart="Lato", roman="Nimbus Roman", italic="Nimbus Roman",
             math="DejaVu Math TeX Gyre", mono="Liberation Mono")
LAYOUT = dict(width=2178, height=772, frame=3.667, curve=5.50,
              legend=(164, 80.16, 889.9, 39.91), column_clip=(1100, 20, 1058, 732))

# Values are reconstructed from printed marker centers. The source draws 15 markers
# for GenA/GenB and 16 for GenC. The x scale is shared by all three series.
PANELS = {
    "prefill": dict(box=(163.72, 140.33, 890.67, 162.25),
        ticks=(.9, 1.2, 1.5, 1.8), xlabel_y=403.70, tick_y=360.84,
        ylabel=(45.41, 370.01, "Normalized TTFT"), note=(373.01, 177.99),
        axis_title_x=296.56, arrow=(192.54,165.20,271.74), percent=(229.25,177.37,"~80%"),
        statement="AU-enabled prefill phase is sensitive to LLC.",
        series={
            "GenA": [.9966,.9917,.9869,.9844,.9942,.9917,.9917,.9991,.9893,.9893,.9893,.9991,.9942,.9917,.9991],
            "GenB": [1.1919,1.1431,1.1065,1.0894,1.0821,1.0601,1.0576,1.043,1.0479,1.0357,1.0332,1.0113,1.0332,1.0186,.9991],
            "GenC": [1.7264,1.4384,1.3334,1.248,1.1797,1.1431,1.1113,1.0723,1.0479,1.0381,1.0284,1.0162,1.004,1.0137,1.0015,.9991]}),
    "decode": dict(box=(167.25, 436.30, 887.70, 190.0),
        ticks=(.9, 1.0, 1.1, 1.2), xlabel_y=721.88, tick_y=684.59,
        ylabel=(47.72,687.93,"Normalized TPOT"), note=(328.42,487.92),
        axis_title_x=298.76, arrow=(196.94,520.15,571.19),percent=(174.94,502.26,"<5%"),
        statement="AU-enabled decode phase is insensitive to LLC.",
        series={
            "GenA": [1.0061,1.0074,1.0005,1.0005,.9991,.9942,1.0012,1.004,1.0005,1.0033,.9963,1.0005,.9949,1.0054,1.0005],
            "GenB": [.9942,.9762,.972,.979,.979,.9831,.9741,.9859,.9942,.9949,.9935,.9894,1.0095,.9922,1.0005],
            "GenC": [1.0575,1.0234,1.022,1.013,1.0081,1.0074,1.0102,1.0081,1.0054,1.0054,1.0033,1.004,1.004,1.0033,.997,1.0005]})
}
X_TITLE = "Last-level caches ways for AU applications"

# Justified word origins preserve the print column's measure and partial boundary lines.
COLUMN_LINES = [
    (19.5, 41.51, [
        (1111.91, 'application', 'roman', [0.0, 18.43, 39.19, 59.94, 71.48, 83.02, 101.45, 119.88, 131.42, 142.96, 163.72]),
        (1312.21, 'P', 'math', [0.0]),
        (1370.35, '.', 'roman', [0.0]),
        (1396.54, 'To', 'roman', [0.0, 22.04]),
        (1455.19, 'reduce', 'roman', [0.0, 13.82, 32.25, 53.01, 73.76, 92.2]),
        (1581.64, 'proﬁling', 'roman', [0.0, 20.76, 34.58, 55.33, 78.41, 89.95, 101.49, 122.25]),
        (1740.5, 'costs,', 'roman', [0.0, 18.43, 39.19, 55.33, 66.87, 83.02]),
        (1849.71, 'we', 'roman', [0.0, 29.97]),
        (1913.93, 'design', 'roman', [0.0, 20.76, 39.19, 55.33, 66.87, 87.63]),
        (2038.17, 'the', 'roman', [0.0, 11.54, 32.3]),
        (2104.73, 'AU', 'italic', [0.0, 23.29]),
    ]),
    (25.72, 29.06, [
        (1338.86, 'N', 'math', [0.0]),
    ]),
    (69.31, 41.51, [
        (1111.91, 'Bucket', 'italic', [0.0, 25.36, 46.12, 63.72, 81.73, 100.17]),
        (1237.24, 'mechanism', 'roman', [0.0, 32.3, 50.73, 69.16, 89.91, 108.34, 129.1, 140.64, 156.79]),
        (1439.19, 'to', 'roman', [0.0, 11.54]),
        (1484.4, 'discretize', 'roman', [0.0, 20.76, 32.3, 48.44, 66.87, 80.7, 99.13, 110.67, 122.21, 140.64]),
        (1656.34, 'the', 'roman', [0.0, 11.54, 32.3]),
        (1719.93, 'continuous', 'roman', [0.0, 18.43, 39.19, 59.94, 71.48, 83.02, 103.78, 124.53, 145.29, 166.04]),
        (1914.99, 'variations.', 'roman', [0.0, 19.72, 38.15, 51.97, 63.51, 81.94, 93.48, 105.02, 125.78, 146.53, 162.68]),
        (2100.96, 'For', 'roman', [0.0, 22.46, 43.21]),
    ]),
    (119.12, 41.51, [
        (1111.91, 'high/low/none', 'roman', [0.0, 20.76, 32.3, 53.05, 73.81, 85.35, 96.89, 116.6, 146.57, 158.11, 178.87, 199.63, 220.38]),
        (1362.26, 'AU', 'roman', [0.0, 27.69]),
        (1431.46, 'usages,', 'roman', [0.0, 20.76, 36.9, 55.33, 76.09, 94.52, 110.67]),
        (1564.04, 'we', 'roman', [0.0, 29.97]),
        (1624.03, 'proﬁle', 'roman', [0.0, 20.76, 34.58, 55.33, 78.41, 89.95]),
        (1743.95, 'three', 'roman', [0.0, 11.54, 32.3, 46.12, 64.55]),
        (1838.47, 'processor', 'roman', [0.0, 20.76, 34.58, 55.33, 73.76, 92.2, 108.34, 124.49, 145.25]),
        (2009.08, 'divisions', 'roman', [0.0, 20.76, 31.26, 52.01, 63.55, 79.7, 91.24, 112.0, 132.75]),
    ]),
    (168.93, 41.51, [
        (1111.91, 'with', 'roman', [0.0, 29.97, 41.51, 53.05]),
        (1205.52, 'ﬁve', 'roman', [0.0, 22.04, 42.18]),
        (1285.88, 'performance-sensitive', 'roman', [0.0, 20.76, 39.19, 53.01, 66.83, 87.59, 101.41, 133.71, 152.14, 172.89, 191.32, 209.75, 223.58, 239.72, 258.16, 278.91, 295.06, 306.6, 318.14, 328.64, 348.77]),
        (1672.89, 'resource', 'roman', [0.0, 13.82, 32.25, 48.4, 69.16, 89.91, 103.74, 122.17]),
        (1833.24, 'conﬁgurations.', 'roman', [0.0, 18.43, 39.19, 59.94, 83.02, 103.78, 124.53, 138.36, 156.79, 168.33, 179.87, 200.62, 221.38, 237.53]),
        (2100.95, 'For', 'roman', [0.0, 22.46, 43.21]),
    ]),
    (218.75, 41.51, [
        (1111.91, 'every', 'roman', [0.0, 17.39, 37.53, 55.96, 69.78]),
        (1221.75, 'bucket,', 'roman', [0.0, 19.93, 40.68, 59.11, 79.45, 97.88, 109.42]),
        (1360.81, 'we', 'roman', [0.0, 29.97]),
        (1428.51, 'record', 'roman', [0.0, 13.82, 32.25, 50.68, 71.44, 85.26]),
        (1553.79, 'the', 'roman', [0.0, 11.54, 32.3]),
        (1623.82, '50%', 'roman', [0.0, 20.76, 41.51]),
        (1719.17, 'average', 'roman', [0.0, 17.6, 37.73, 56.16, 69.99, 88.42, 109.17]),
        (1866.08, 'performance', 'roman', [0.0, 20.76, 39.19, 53.01, 66.83, 87.59, 101.41, 133.71, 152.14, 172.89, 191.32]),
        (2095.11, 'P', 'math', [0.0]),
        (2147.6, ',', 'roman', [0.0]),
    ]),
    (203.68, 29.06, [
        (2127.53, 'a', 'math', [0.0]),
    ]),
    (268.56, 41.51, [
        (1111.91, '90%', 'roman', [0.0, 20.76, 41.51]),
        (1204.23, 'tail', 'roman', [0.0, 11.54, 29.97, 41.51]),
        (1273.51, 'performance', 'roman', [0.0, 20.76, 39.19, 53.01, 66.83, 87.59, 101.41, 133.71, 152.14, 172.89, 191.32]),
        (1499.48, 'P', 'math', [0.0]),
        (1546.51, ',', 'roman', [0.0]),
        (1573.12, 'and', 'roman', [0.0, 18.43, 39.19]),
        (1649.29, 'processor', 'roman', [0.0, 20.76, 34.58, 55.33, 73.76, 92.2, 108.34, 124.49, 145.25]),
        (1824.59, 'power', 'roman', [0.0, 20.76, 40.47, 70.44, 88.87]),
        (1943.52, 'consumption', 'roman', [0.0, 18.43, 39.19, 59.94, 76.09, 96.84, 129.14, 149.9, 161.44, 172.98, 193.73]),
    ]),
    (253.5, 29.06, [
        (1531.89, 't', 'math', [0.0]),
    ]),
    (318.38, 41.51, [
        (1111.91, 'W', 'math', [0.0]),
        (1230.36, '.', 'roman', [0.0]),
        (1251.04, 'The', 'roman', [0.0, 25.36, 46.12]),
        (1325.88, 'variation', 'roman', [0.0, 19.72, 38.15, 51.97, 63.51, 81.94, 93.48, 105.02, 125.78]),
        (1482.71, 'proﬁles', 'roman', [0.0, 20.76, 34.58, 55.33, 78.41, 89.95, 108.38]),
        (1617.53, 'guide', 'roman', [0.0, 20.76, 41.51, 53.05, 73.81]),
        (1720.07, 'the', 'roman', [0.0, 11.54, 32.3]),
        (1781.09, 'runtime', 'roman', [0.0, 13.82, 34.58, 55.33, 66.87, 78.41, 110.71]),
        (1920.56, 'AU', 'roman', [0.0, 27.69]),
        (1988.52, 'controller.', 'roman', [0.0, 18.43, 39.19, 59.94, 71.48, 85.31, 106.06, 117.56, 129.1, 147.53, 159.07]),
    ]),
    (324.6, 29.06, [
        (1151.11, 'CP', 'math', [0.0, 25.83]),
        (1202.54, 'U', 'math', [0.0]),
    ]),
    (396.21, 41.51, [
        (1111.91, 'C.', 'italic', [0.0, 27.69]),
        (1170.73, 'Runtime', 'italic', [0.0, 25.36, 46.12, 66.87, 78.41, 89.95, 119.92]),
        (1323.61, 'AU', 'italic', [0.0, 23.29]),
        (1391.4, 'Controller', 'italic', [0.0, 27.69, 48.44, 69.2, 80.74, 95.02, 115.77, 127.31, 138.85, 157.28]),
    ]),
    (459.1, 41.51, [
        (1153.42, 'To', 'roman', [0.0, 22.04]),
        (1211.86, 'perform', 'roman', [0.0, 20.76, 39.19, 53.01, 66.83, 87.59, 101.41]),
        (1361.18, 'AU-aware', 'roman', [0.0, 27.69, 57.66, 71.48, 89.29, 118.85, 137.28, 151.1]),
        (1546.36, 'processor', 'roman', [0.0, 20.76, 34.58, 55.33, 73.76, 92.2, 108.34, 124.49, 145.25]),
        (1721.08, 'management,', 'roman', [0.0, 32.3, 50.73, 71.48, 89.91, 110.67, 129.1, 161.39, 179.83, 200.58, 212.12]),
        (1959.2, 'AUM', 'mono', [0.0, 24.91, 49.81]),
        (2049.56, 'jointly', 'roman', [0.0, 11.54, 32.3, 43.84, 64.59, 76.13, 87.67]),
    ]),
    (508.91, 41.51, [
        (1111.91, 'considers', 'roman', [0.0, 18.43, 39.19, 59.94, 76.09, 87.63, 108.38, 126.82, 140.64]),
        (1281.88, 'AUV', 'italic', [0.0, 23.29, 53.26]),
        (1373.7, 'Model', 'italic', [0.0, 34.58, 55.33, 76.09, 94.52]),
        (1492.97, 'and', 'roman', [0.0, 18.43, 39.19]),
        (1566.11, 'runtime', 'roman', [0.0, 13.82, 34.58, 55.33, 66.87, 78.41, 110.71]),
        (1708.41, 'information', 'roman', [0.0, 11.54, 32.3, 46.12, 66.87, 80.7, 112.99, 131.42, 142.96, 154.5, 175.26]),
        (1917.63, 'to', 'roman', [0.0, 11.54]),
        (1963.12, 'make', 'roman', [0.0, 32.3, 50.73, 71.07]),
        (2065.78, 'adap-', 'roman', [0.0, 18.43, 39.19, 57.62, 78.37]),
    ]),
    (558.73, 41.51, [
        (1111.91, 'tive', 'roman', [0.0, 11.54, 22.04, 42.17]),
        (1183.81, 'decisions', 'roman', [0.0, 20.76, 39.19, 57.62, 69.16, 85.3, 96.84, 117.6, 138.36]),
        (1349.6, 'as', 'roman', [0.0, 18.43]),
        (1395.47, 'shown', 'roman', [0.0, 16.15, 36.9, 56.62, 86.59]),
        (1514.11, 'in', 'roman', [0.0, 11.54]),
        (1557.69, 'Algorithm', 'roman', [0.0, 29.97, 41.51, 62.27, 83.02, 96.84, 108.38, 119.92, 140.68]),
        (1741.92, '1.', 'roman', [0.0, 20.76]),
        (1784.34, 'Firstly,', 'roman', [0.0, 23.08, 34.62, 48.44, 64.59, 76.13, 87.67, 105.73]),
        (1911.74, 'it', 'roman', [0.0, 11.54]),
        (1946.11, 'analyzes', 'roman', [0.0, 18.43, 39.19, 57.62, 69.16, 89.91, 108.34, 126.77]),
        (2100.32, 'AU', 'roman', [0.0, 27.69]),
    ]),
    (608.54, 41.51, [
        (1111.91, 'performance', 'roman', [0.0, 20.76, 39.19, 53.01, 66.83, 87.59, 101.41, 133.71, 152.14, 172.89, 191.32]),
        (1334.24, 'to', 'roman', [0.0, 11.54]),
        (1379.16, 'update', 'roman', [0.0, 20.76, 41.51, 62.27, 80.7, 92.24]),
        (1502.4, 'requirements.', 'roman', [0.0, 13.82, 32.25, 53.01, 73.76, 85.3, 99.13, 117.56, 149.85, 168.28, 189.04, 200.58, 216.73]),
        (1742.13, 'Secondly,', 'roman', [0.0, 23.08, 41.51, 59.94, 80.7, 101.45, 122.21, 133.75, 151.8]),
        (1916.89, 'it', 'roman', [0.0, 11.54]),
        (1952.59, 'selects', 'roman', [0.0, 16.15, 34.58, 46.12, 64.55, 82.98, 94.52]),
        (2075.83, 'shar-', 'roman', [0.0, 16.15, 36.9, 55.33, 68.33]),
    ]),
    (658.35, 41.51, [
        (1111.91, 'ing', 'roman', [0.0, 11.54, 32.3]),
        (1184.84, 'decisions', 'roman', [0.0, 20.76, 39.19, 57.62, 69.16, 85.3, 96.84, 117.6, 138.36]),
        (1359.23, 'with', 'roman', [0.0, 29.97, 41.51, 53.05]),
        (1452.92, 'maximized', 'roman', [0.0, 32.3, 50.73, 71.48, 83.02, 115.28, 126.82, 145.25, 163.68]),
        (1657.24, 'processor', 'roman', [0.0, 20.76, 34.58, 55.33, 73.76, 92.2, 108.34, 124.49, 145.25]),
        (1836.19, 'efﬁciency.', 'roman', [0.0, 18.43, 31.22, 54.3, 72.73, 84.27, 102.7, 123.45, 141.26, 159.32]),
        (2025.77, 'Thirdly,', 'roman', [0.0, 25.36, 46.12, 57.66, 71.48, 92.24, 103.78, 121.83]),
    ]),
    (708.16, 41.51, [
        (1111.91, 'it', 'roman', [0.0, 11.54]),
        (1159.65, 'adjusts', 'roman', [0.0, 18.43, 39.19, 50.73, 71.48, 87.63, 99.17]),
        (1299.66, 'unexploited', 'roman', [0.0, 20.76, 41.51, 59.32, 80.07, 100.83, 112.37, 133.13, 144.67, 156.2, 174.64]),
        (1519.71, 'resource', 'roman', [0.0, 13.82, 32.25, 48.4, 69.16, 89.91, 103.74, 122.17]),
        (1684.96, 'harvesting', 'roman', [0.0, 20.76, 39.19, 53.01, 73.14, 91.57, 107.72, 119.26, 130.8, 151.56]),
        (1881.98, 'considering', 'roman', [0.0, 18.43, 39.19, 59.94, 76.09, 87.63, 108.38, 126.82, 140.64, 152.18, 172.93]),
        (2100.32, 'AU', 'roman', [0.0, 27.69]),
    ]),
    (757.98, 41.51, [
        (1111.91, 'interference.', 'roman', [0.0, 11.54, 32.3, 43.84, 62.27, 76.09, 89.91, 108.34, 122.17, 140.6, 161.35, 179.78, 198.21]),
        (1331.38, 'Overall,', 'roman', [0.0, 29.97, 50.1, 68.53, 82.36, 100.79, 112.33, 123.87]),
        (1476.5, 'the', 'roman', [0.0, 11.54, 32.3]),
        (1538.1, 'processor', 'roman', [0.0, 20.76, 34.58, 55.33, 73.76, 92.2, 108.34, 124.49, 145.25]),
        (1708.09, 'resource', 'roman', [0.0, 13.82, 32.25, 48.4, 69.16, 89.91, 103.74, 122.17]),
        (1859.56, 'is', 'roman', [0.0, 11.54]),
        (1898.12, 'properly', 'roman', [0.0, 20.76, 34.58, 55.33, 76.09, 94.52, 108.34, 119.88]),
        (2049.64, 'shared', 'roman', [0.0, 16.15, 36.9, 55.33, 69.16, 87.59]),
    ]),
]

# Nominal advances from the original chart typography, at the target scale.
CHART_ADVANCES = [
    {'0': 18.515, '.': 9.203, '9': 18.515, '1': 18.515, '2': 18.515, '3': 18.515, '4': 18.515, '5': 18.515, '6': 18.515, '7': 18.515, '8': 18.515, ' ': 8.253, 'L': 15.338, 'a': 17.492, 's': 14.279, 't': 12.234, '-': 11.175, 'l': 8.399, 'e': 18.186, 'v': 16.506, 'c': 15.447, 'h': 19.172, 'w': 26.111, 'y': 16.543, 'f': 11.138, 'o': 19.245, 'r': 12.745, 'A': 21.144, 'U': 23.445, 'p': 19.172, 'i': 8.399, 'n': 19.172, '<': 18.186, '%': 26.111, 'N': 23.591, 'm': 29.178, 'z': 14.425, 'd': 19.172, 'T': 17.784, 'P': 18.88, 'O': 24.175, 'F': 16.762, 'G': 23.043, 'B': 19.866, 'C': 19.464, '~': 18.186},
    {'A': 21.144, 'U': 23.445, '-': 11.175, 'e': 17.456, 'n': 18.77, 'a': 18.77, 'b': 18.77, 'l': 8.399, 'd': 18.77, ' ': 8.253, 'c': 15.192, 'o': 18.734, 'p': 18.77, 'h': 18.77, 's': 14.206, 'i': 8.399, 't': 12.234, 'v': 16.287, 'L': 15.338, 'C': 19.063, '.': 9.203, 'r': 12.526, 'f': 11.138},
]

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})

def group(parent, name):
    return element(parent, "g", id=name)

def rectangle(parent, box, **style):
    x, y, w, h = box
    return element(parent, "rect", x=x, y=y, width=w, height=h, **style)

def points(coords):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in coords)

# Optical sizes, advances and bearings of the permitted substitute faces.
# Each tuple specifies family, adjusted advance, em size, and baseline offsets.
TYPE_FIT = [
    {
        '0': ('Liberation Sans', 18.28, 33.296, 0.127, 0.022),
        '.': ('Lato', 7.661, 32.46, 0.733, -0.225),
        '9': ('DejaVu Sans', 19.416, 31.158, -0.639, -0.179),
        '1': ('Liberation Sans', 17.138, 33.567, 0.903, 0.0),
        '2': ('DejaVu Sans', 19.477, 31.399, -0.097, 0.0),
        '3': ('DejaVu Sans', 18.981, 31.158, -0.296, -0.179),
        '4': ('DejaVu Sans', 19.916, 31.649, -0.761, 0.0),
        '5': ('DejaVu Sans', 19.532, 31.399, -0.57, -0.182),
        '6': ('DejaVu Sans', 19.416, 31.158, -0.344, -0.179),
        '7': ('DejaVu Sans', 20.542, 31.649, -0.945, 0.0),
        '8': ('Inter', 19.499, 31.74, -0.483, 0.033),
        'L': ('Lato', 15.255, 32.263, 0.361, 0.0),
        'a': ('Inter', 16.981, 30.729, 0.262, -0.173),
        's': ('Lato', 13.726, 33.597, 0.388, 0.02),
        't': ('Inter', 11.404, 31.354, 0.265, 0.036),
        '-': ('Inter', 12.866, 30.432, -0.928, 0.38),
        'l': ('Liberation Sans', 7.535, 34.411, 0.417, 0.0),
        'e': ('DejaVu Sans', 17.913, 30.358, 0.106, -0.168),
        'v': ('DejaVu Sans', 17.121, 30.971, -0.296, 0.0),
        'c': ('Lato', 14.823, 33.597, 0.228, 0.02),
        'h': ('Lato', 18.709, 34.083, 0.208, 0.0),
        'w': ('Inter', 26.595, 30.971, -0.142, 0.0),
        'y': ('Lato', 15.731, 34.282, 0.295, 0.388),
        'f': ('Lato', 12.242, 34.762, -0.221, 0.0),
        'o': ('DejaVu Sans', 19.325, 30.358, -0.014, -0.168),
        'r': ('Lato', 12.028, 33.557, 0.242, 0.0),
        'A': ('DejaVu Sans', 20.347, 31.649, 0.301, 0.0),
        'U': ('DejaVu Sans', 23.101, 31.399, 0.16, -0.182),
        'p': ('Liberation Sans', 18.157, 31.74, 0.496, -0.273),
        'i': ('Inter', 6.982, 31.158, 0.681, 0.0),
        'n': ('Liberation Sans', 18.346, 32.25, 0.474, 0.0),
        '<': ('DejaVu Sans', 20.511, 32.724, -1.536, 0.069),
        '%': ('Lato', 26.175, 33.736, -0.093, 0.527),
        'N': ('Inter', 22.602, 31.649, 0.543, 0.0),
        'm': ('Liberation Sans', 28.332, 32.25, 0.41, 0.0),
        'z': ('Inter', 14.727, 30.971, 0.04, 0.0),
        'd': ('Lato', 18.563, 34.106, 0.14, 0.017),
        'T': ('Inter', 20.08, 31.649, -1.043, 0.0),
        'P': ('DejaVu Sans', 18.137, 31.649, 0.119, 0.0),
        'O': ('DejaVu Sans', 24.344, 31.158, -0.197, -0.179),
        'F': ('Inter', 16.17, 31.649, 0.761, 0.0),
        'G': ('DejaVu Sans', 23.071, 31.158, -0.132, -0.179),
        'B': ('DejaVu Sans', 20.378, 31.649, 0.156, 0.0),
        'C': ('DejaVu Sans', 20.099, 31.158, -0.078, -0.179),
        '~': ('Inter', 21.184, 36.518, -1.431, -6.594),
    },
    {
        'A': ('Liberation Sans', 19.837, 33.567, 0.638, 0.0),
        'U': ('Liberation Sans', 22.487, 33.597, 0.627, 0.02),
        '-': ('Inter', 12.367, 30.432, -0.595, 0.38),
        'e': ('Lato', 17.766, 33.597, 0.237, 0.02),
        'n': ('Liberation Sans', 17.773, 32.25, 0.571, 0.0),
        'a': ('Inter', 18.68, 30.729, 0.0, -0.173),
        'b': ('Liberation Sans', 17.841, 34.431, 0.569, 0.014),
        'l': ('Liberation Sans', 7.399, 34.411, 0.552, 0.0),
        'd': ('Lato', 19.049, 33.788, 0.518, 0.019),
        'c': ('Lato', 15.755, 33.597, 0.305, 0.02),
        'o': ('Lato', 18.661, 33.597, 0.269, 0.02),
        'p': ('Liberation Sans', 17.773, 31.74, 0.634, -0.273),
        'h': ('Liberation Sans', 17.773, 34.411, 0.571, 0.0),
        's': ('Lato', 13.823, 33.597, 0.24, 0.02),
        'i': ('Liberation Sans', 7.399, 32.656, 0.552, 0.0),
        't': ('Inter', 11.982, 31.354, 0.254, 0.036),
        'v': ('Liberation Sans', 14.709, 32.194, 0.599, 0.0),
        'L': ('Liberation Sans', 15.08, 33.567, 0.768, 0.0),
        'C': ('Lato', 19.585, 32.345, 0.504, 0.029),
        '.': ('Inter', 8.846, 32.674, -0.013, -0.227),
        'r': ('Inter', 12.491, 31.04, 0.094, 0.0),
        'f': ('Inter', 12.906, 31.889, -0.427, -0.747),
    },
]

# Print-layout kerning for the fixed annotations. New labels use nominal advances.
LABEL_OFFSETS = {
    'Last-level caches ways for AU applications': [
        0.0, 15.4, 32.89, 47.17, 59.4, 70.4, 78.8, 96.8, 113.09, 131.13, 139.53, 149.15,
        164.6, 182.09, 197.54, 216.86, 234.9, 248.99, 257.83, 283.79, 301.29, 318.08, 332.36,
        340.54, 351.54, 370.85, 383.6, 392.36, 413.51, 436.81, 445.06, 462.74, 482.05, 501.37,
        509.77, 518.17, 533.51, 551.0, 563.38, 571.78, 591.02, 610.42,
    ],
    'AU-enabled decode phase is insensitive to LLC.': [
        0.0, 21.12, 44.44, 55.44, 73.0, 91.88, 110.76, 129.64, 138.04, 155.5, 174.49, 182.15,
        201.03, 218.6, 233.97, 252.85, 271.73, 289.3, 296.34, 315.22, 334.1, 352.98, 367.08,
        384.65, 392.57, 400.97, 414.99, 422.92, 431.32, 450.09, 464.29, 481.82, 500.7, 514.8,
        523.2, 535.43, 543.83, 560.12, 577.68, 585.61, 597.84, 616.79, 625.05, 640.53, 655.87,
        674.93,
    ],
    'Normalized TPOT': [
        0.0, 23.74, 43.05, 55.8, 84.87, 102.36, 110.76, 119.16, 133.66, 151.7, 171.02, 179.27,
        197.05, 215.93, 240.11,
    ],
    'Normalized TTFT': [
        0.0, 23.74, 43.06, 55.8, 84.87, 102.36, 110.76, 119.16, 133.66, 151.7, 171.02, 179.78,
        197.38, 214.98, 231.75,
    ],
    'GenA': [
        0.0, 23.3, 41.34, 60.66,
    ],
    'GenB': [
        0.0, 23.3, 41.34, 60.66,
    ],
    'GenC': [
        0.0, 23.3, 41.34, 60.66,
    ],
    'AU-enabled prefill phase is sensitive to LLC.': [
        0.0, 21.12, 44.44, 55.44, 73.0, 91.88, 110.76, 129.64, 138.04, 155.5, 174.49, 182.15,
        201.03, 213.34, 230.9, 241.9, 250.3, 258.69, 266.98, 274.47, 293.35, 312.23, 331.11,
        345.21, 362.77, 370.7, 379.1, 393.12, 401.04, 415.14, 432.7, 451.58, 465.68, 474.08,
        486.31, 494.71, 511.0, 528.57, 536.82, 549.2, 568.08, 576.0, 591.34, 606.75, 625.67,
    ],
    '~80%': [
        0.0, 18.04, 36.55, 55.07,
    ],
}


def chart_label(parent, x, y, text, italic=False, rotate=0, color="ink"):
    node = element(parent, "text", transform=f"translate({x} {y}) rotate({rotate})",
                   font_style="italic" if italic else "normal", fill=PALETTE[color],
                   aria_label=text)
    pen = 0
    offsets = LABEL_OFFSETS.get(text)
    for i, letter in enumerate(text):
        advance = CHART_ADVANCES[italic].get(letter, 18.5)
        family, width, size, dx, dy = TYPE_FIT[italic].get(letter,
                                               (FONTS["chart"], advance, 32.5, 0, 0))
        left = offsets[i] if offsets else pen
        element(node, "tspan", x=round(left+dx,3), y=dy, font_family=family, font_size=size,
                textLength=width, lengthAdjust="spacingAndGlyphs").text=letter
        pen += advance

def marker(parent, name, x, y):
    style = dict(fill=PALETTE[name], stroke=PALETTE["ink"], stroke_width=LAYOUT["frame"])
    if name == "GenA":
        element(parent, "circle", cx=x, cy=y, r=11, **style)
    elif name == "GenB":
        element(parent, "polygon", points=points([(x,y-11),(x+11,y),(x,y+11),(x-11,y)]), **style)
    else:
        rectangle(parent, (x-9.24,y-9.24,18.48,18.48), **style)

def legend(svg):
    g = group(svg, "legend")
    rectangle(g, LAYOUT["legend"], fill="none", stroke=PALETTE["ink"], stroke_width=LAYOUT["frame"])
    for name, x, label_x in [("GenA",306.5,349.36),("GenB",572.25,615.11),("GenC",836.3,879.54)]:
        element(g, "line", x1=x-35.2, y1=100.12, x2=x+35.2, y2=100.12,
                stroke=PALETTE["ink"], stroke_width=LAYOUT["curve"])
        marker(g, name, x, 99.96)
        chart_label(g, label_x, 110.67, name)

def double_arrow(parent, x, top, bottom):
    color = PALETTE["accent"]
    element(parent, "line", x1=x,y1=top+14.67,x2=x,y2=bottom-14.67,
            stroke=color, stroke_width=5.5, stroke_dasharray="16.5 5.5", stroke_linecap="butt")
    for tip, direction in [(top,1),(bottom,-1)]:
        shoulder = tip + 22*direction
        vertices = [(x,tip),(x+11,shoulder),(x,tip+14.67*direction),(x-11,shoulder)]
        element(parent, "polygon", points=points(vertices), fill=color)

def panel(svg, name, cfg):
    g = group(svg, name)
    axes = group(g, name+"-axes")
    x, y, width, height = cfg["box"]
    ticks = cfg["ticks"]
    def ordinate(value):
        return y + height * (ticks[-1]-value)/(ticks[-1]-ticks[0])
    for val in ticks:
        row = ordinate(val)
        element(axes,"line",x1=x,y1=row,x2=x+width,y2=row,stroke=PALETTE["grid"],stroke_width=2.75)
        chart_label(axes,x-88.65,row+10.58,f"{val:.1f}")
    rectangle(axes,cfg["box"],fill="none",stroke=PALETTE["ink"],stroke_width=LAYOUT["frame"])
    count = max(map(len,cfg["series"].values()))
    centers = [x+(i+.5)*width/count for i in range(count)]
    for i, center in enumerate(centers,1):
        chart_label(axes,center-len(str(i))*9.258,cfg["tick_y"],str(i))
    chart_label(axes,cfg["axis_title_x"],cfg["xlabel_y"],X_TITLE)
    chart_label(axes,*cfg["ylabel"],rotate=-90)
    for series, values in cfg["series"].items():
        curve = group(g,name+"-"+series)
        coords = [(cx,ordinate(v)) for cx,v in zip(centers,values)]
        element(curve,"polyline",points=points(coords),fill="none",stroke=PALETTE["ink"],stroke_width=LAYOUT["curve"])
        for cx,cy in coords:
            marker(curve,series,cx,cy)
    note = group(g,name+"-annotation")
    chart_label(note,*cfg["note"],cfg["statement"],italic=True)
    double_arrow(note,*cfg["arrow"])
    chart_label(note,*cfg["percent"],color="accent")

def column(svg):
    clip = element(element(svg,"defs"),"clipPath",id="column-window")
    rectangle(clip,LAYOUT["column_clip"])
    g = element(svg,"g",id="paper-column",clip_path="url(#column-window)")
    for index,(y,size,words) in enumerate(COLUMN_LINES):
        row = group(g,f"column-line-{index+1}")
        for x,word,style,offsets in words:
            origins = " ".join(str(round(2*(x+dx))/2) for dx in offsets)
            node = element(row,"text",x=origins,y=round(y),font_family=FONTS[style],font_size=size,
                           font_style="italic" if style in ("italic","math") else "normal")
            if style == "math":
                # Mathematical italic Unicode letters use the math face's designed shapes.
                word = "".join(chr(0x1D434 + ord(c) - ord("A")) if c.isupper()
                               else chr(0x1D44E + ord(c) - ord("a")) for c in word)
                node.set("font-style", "normal")
            node.text=word

def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                   viewBox=f"0 0 {w} {h}",attrib={"stroke-linecap":"round","stroke-linejoin":"round"})
    rectangle(svg,(0,0,w,h),fill=PALETTE["paper"])
    legend(svg)
    for name,cfg in PANELS.items():
        panel(svg,name,cfg)
    column(svg)
    ET.indent(svg)
    for text_run in svg.iter("text"):
        if len(text_run):
            text_run.text = None
            for span in text_run:
                span.tail = None
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",xml_declaration=True)

if __name__ == "__main__":
    main()
