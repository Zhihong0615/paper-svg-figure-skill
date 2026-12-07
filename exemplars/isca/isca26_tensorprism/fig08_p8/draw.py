"""Editable, pixel-coordinate reconstruction of the TensorPrism system diagram."""
from contextlib import contextmanager
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'panel': '#f2f2f2', 'rear': '#f7f7f7',
    'logic': '#f2e0eb', 'memory': '#fff2cc', 'header': '#ebc4bd',
    'control': '#ffebdf', 'mac': '#d6dcda', 'edge': '#032433',
    'ink': '#000000', 'signal': '#145f81',
}
FONTS = {'label': 'Liberation Sans', 'heading': 'Liberation Sans'}
LAYOUT = {'width': 1947, 'height': 639, 'outline': 1.73, 'frame': 2.59,
          'arrow_length': 10.37, 'arrow_half_width': 5.18}


class Diagram:
    def __init__(self):
        w, h = LAYOUT['width'], LAYOUT['height']
        self.root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg',
                               width=str(w), height=str(h), viewBox=f'0 0 {w} {h}')
        self.layer = self.root
        self.box(0, 0, w, h, 'paper', None)

    def element(self, tag, **attrs):
        return ET.SubElement(self.layer, tag, {
            key.replace('_', '-'): str(value) for key, value in attrs.items()
            if value is not None
        })

    @contextmanager
    def group(self, name):
        parent = self.layer
        self.layer = self.element('g', id=name)
        try:
            yield
        finally:
            self.layer = parent

    def box(self, x, y, w, h, fill, stroke='edge', width=None):
        self.element('rect', x=x, y=y, width=w, height=h, fill=PALETTE[fill],
                     stroke=PALETTE.get(stroke), stroke_width=width or LAYOUT['outline'])

    def label(self, x, y, value, size=24.19, bold=False, angle=0, color='ink'):
        self.element('text', x=x-0.2, y=y, font_size=size, fill=PALETTE[color],
                     stroke=PALETTE[color], stroke_width=0.1,
                     font_family=FONTS['heading' if bold else 'label'],
                     font_weight='bold' if bold else None,
                     transform=f'rotate({angle} {x} {y})' if angle else None).text = value

    def wire(self, points, color='ink', width=2.59, dash=None):
        self.element('polyline', points=coords(points), stroke=PALETTE[color],
                     fill='none', stroke_width=width, stroke_dasharray=dash)

    def polygon(self, points, fill, stroke=None, width=None):
        self.element('polygon', points=coords(points), fill=PALETTE[fill],
                     stroke=PALETTE.get(stroke), stroke_width=width)

    def arrow(self, points, width=2.59, color='ink'):
        """Terminate a routed wire at its tip, with a fixed-size arrowhead."""
        (px, py), (tx, ty) = points[-2:]
        length = hypot(tx - px, ty - py)
        ux, uy = (tx - px) / length, (ty - py) / length
        bx = tx - ux * LAYOUT['arrow_length']
        by = ty - uy * LAYOUT['arrow_length']
        half = LAYOUT['arrow_half_width']
        self.wire([*points[:-1], (bx + ux, by + uy)], color, width)
        self.polygon([(tx, ty), (bx - half * uy, by + half * ux),
                      (bx + half * uy, by - half * ux)], color)

    def bus(self, cx, cy, vertical=False):
        """Bidirectional system bus centered on the boundary between modules."""
        head, neck, half = 19.35, 8.64, 9.675
        side = [(neck + head, 0), (neck, head), (neck, half),
                (-neck, half), (-neck, head)]
        vertices = side + [(-u, -v) for u, v in side]
        if vertical:
            vertices = [(-v, u) for u, v in vertices]
        self.polygon([(cx + u, cy + v) for u, v in vertices],
                     'header', 'edge', LAYOUT['frame'])

    def operator(self, cx, cy, radius, symbol):
        self.element('circle', cx=cx, cy=cy, r=radius, fill=PALETTE['logic'],
                     stroke=PALETTE['ink'], stroke_width=LAYOUT['outline'])
        dx, dy = (radius, 0) if symbol == '+' else (radius / 2**0.5,) * 2
        for a, b in [(dx, dy), (-dy, dx)]:
            self.wire([(cx-a, cy-b), (cx+a, cy+b)], width=LAYOUT['outline'])


def coords(points):
    return ' '.join(f'{x:g},{y:g}' for x, y in points)



def pe_frames(d):
    d.box(463.65, 41.64, 620.07, 555.34, 'rear', 'ink', 2.59)
    d.box(444.82, 61.34, 620.07, 555.34, 'panel', 'edge', 2.59)


def host_and_task_controller(d):
    d.box(23.15, 358.98, 40.7, 253.6, 'control')
    d.label(51.45, 560.82, 'Host', angle=-90.0)
    d.label(51.45, 504.42, 'Interface', angle=-90.0)
    d.box(89.74, 358.98, 40.7, 253.6, 'memory')
    d.label(118.04, 566.62, 'Off-chip DRAM', angle=-90.0)
    d.box(156.33, 358.98, 40.7, 253.6, 'control')
    d.label(184.63, 576.99, 'DRAM Controller', angle=-90.0)
    d.box(23.15, 35.43, 173.87, 292.0, 'rear', 'edge', 2.59)
    d.box(60.48, 51.21, 31.1, 261.25, 'control', 'ink', 1.73)
    d.label(83.97, 287.95, 'Request Dispatcher', angle=-90.0)
    d.box(108.32, 51.21, 31.1, 261.25, 'control', 'ink', 1.73)
    d.label(131.82, 298.32, 'Instruction Dispatcher', angle=-90.0)
    d.box(156.36, 50.68, 31.1, 261.25, 'memory', 'ink', 1.73)
    d.label(179.86, 272.19, 'Instruction Buffer', angle=-90.0)
    d.label(48.46, 259.75, 'Task Controller', bold=True, angle=-90.0)
    d.arrow([(91.58, 181.84), (108.32, 181.84)], width=1.73)
    d.arrow([(139.42, 181.84), (156.36, 181.31)], width=1.73)
    d.arrow([(63.85, 485.78), (89.74, 485.78)])


def global_buffer(d):
    d.box(223.33, 35.43, 123.38, 577.15, 'rear', 'edge', 2.59)
    d.label(252.06, 402.4, 'Global Buffer', bold=True, angle=-90.0)
    d.box(265.31, 398.14, 62.77, 207.78, 'memory')
    d.label(290.13, 599.8, 'Metadata (Tensor)', angle=-90.0)
    d.label(319.5, 533.86, 'Buffer', angle=-90.0)
    d.box(265.31, 280.12, 62.77, 111.38, 'memory')
    d.label(290.13, 369.23, 'Graph', angle=-90.0)
    d.label(319.5, 367.99, 'Buffer', angle=-90.0)
    d.box(265.31, 160.57, 62.77, 111.38, 'memory')
    d.label(290.13, 251.04, 'Dense', angle=-90.0)
    d.label(319.5, 248.14, 'Buffer', angle=-90.0)
    d.box(265.27, 41.58, 62.77, 111.38, 'memory')
    d.label(290.09, 133.27, 'Output', angle=-90.0)
    d.label(319.46, 129.12, 'Buffer', angle=-90.0)


def crossbar(d):
    d.box(373.94, 37.03, 43.25, 577.15, 'header', 'edge', 2.59)
    d.wire([(384.99, 580.25), (405.79, 73.89)], width=1.73)
    d.wire([(405.79, 580.25), (384.99, 73.89)], width=1.73)
    d.wire([(405.54, 580.25), (411.41, 580.25)], width=1.73)
    d.wire([(379.37, 580.0), (385.25, 580.0)], width=1.73)
    d.wire([(405.54, 73.89), (411.41, 73.89)], width=1.73)
    d.wire([(379.12, 74.13), (384.99, 74.13)], width=1.73)


# Three visible lanes stand for the eight pipelines in each PE.
# Each stage uses local baseline offsets and a list of measured block origins.
PE_STAGES = (
    ('Fetch Unit', (112.74, 39.46, 'logic'),
     [('Fetch Unit', 1.4, 27.87)],
     [(478.62, 91.72), (623.17, 92.37), (913.44, 93.82)]),
    ('Contraction', (131.24, 55.57, 'logic'),
     [('Contraction', 3.96, 21.35), ('Engine', 28.04, 50.79)],
     [(472.39, 223.89), (621.91, 223.12), (902.85, 224.52)]),
    ('IR Buffer', (131.24, 25.67, 'memory'),
     [('IR Buffer', 18.21, 20.64)],
     [(472.39, 312.51), (622.73, 312.13), (905.2, 310.34)]),
    ('Multi.', (131.24, 95.2, 'logic'),
     [('Multi.', 36.79, 26.65), ('Address', 21.34, 56.09), ('Generator', 11.41, 85.12)],
     [(472.39, 387.37), (623.17, 386.93), (904.39, 386.89)]),
    ('Commit', (132.69, 62.77, 'logic'),
     [('Commit', 24.77, 24.63), ('Unit', 44.85, 54.07)],
     [(471.29, 518.77), (623.17, 519.75), (904.03, 517.45)]),
)


def processing_element(d):
    for name, (w, h, fill), labels, origins in PE_STAGES:
        for lane, (x, y) in enumerate(origins):
            with d.group(f"pe-{name.split()[0].lower().strip('.')}-{lane + 1}"):
                d.box(x, y, w, h, fill)
                for text, dx, dy in labels:
                    d.label(round(x + dx, 2), round(y + dy, 2), text)
    d.label(810.56, 117.1, '……', size=27.65, bold=True)
    d.label(431.54, 67.33, 'X16', size=27.65, angle=-50.215)
    d.arrow([(591.36, 111.45), (622.46, 110.95)])
    d.arrow([(534.99, 131.18), (534.99, 154.07)], width=1.73)
    d.arrow([(675.47, 133.28), (675.47, 156.2)])
    d.arrow([(976.56, 131.88), (976.56, 154.8)], width=1.73)
    d.arrow([(535.18, 189.63), (535.18, 223.89)])
    d.arrow([(679.54, 184.53), (679.54, 221.77)])
    d.arrow([(971.25, 187.53), (971.25, 224.77)])
    d.arrow([(1026.2, 113.55), (1045.7, 113.55), (1045.7, 141.63), (456.2, 141.63), (456.2, 111.45), (478.62, 111.45)], color='ink')
    d.arrow([(538.01, 281.78), (538.01, 312.62)], width=1.73)
    d.arrow([(680.49, 277.66), (680.5, 311.25)])
    d.arrow([(970.83, 281.78), (970.83, 310.34)])
    d.arrow([(538.01, 482.57), (537.64, 518.77)], width=1.73)
    d.arrow([(688.79, 482.13), (689.52, 519.75)])
    d.arrow([(538.01, 338.17), (538.01, 387.37)])
    d.label(448.35, 65.25, '…', bold=True, angle=-49.471)
    d.label(1067.51, 65.25, '…', bold=True, angle=-49.471)
    d.arrow([(970.01, 340.24), (970.01, 386.89)], width=1.73)
    d.arrow([(537.64, 581.55), (537.64, 613.89)])
    d.arrow([(686.62, 582.85), (686.62, 617.5)])
    d.arrow([(534.99, 63.7), (534.99, 91.72)])
    d.arrow([(672.58, 62.97), (672.58, 94.45)])
    d.arrow([(976.46, 61.77), (976.46, 93.25)])
    d.arrow([(679.54, 339.65), (679.54, 387.37)])
    d.box(472.97, 153.71, 577.15, 37.32, 'header', 'edge', 2.59)
    d.wire([(506.89, 163.25), (1013.26, 181.2)])
    d.wire([(506.89, 181.2), (1013.26, 163.25)])
    d.wire([(506.89, 180.97), (506.89, 186.05)], width=1.73)
    d.wire([(507.14, 158.4), (507.14, 163.47)], width=1.73)
    d.wire([(1013.26, 180.97), (1013.26, 186.05)], width=1.73)
    d.wire([(1013.02, 158.18), (1013.02, 163.25)], width=1.73)
    d.arrow([(966.93, 482.13), (966.93, 519.45)])
    d.arrow([(970.01, 582.03), (970.01, 616.68)])
    d.arrow([(737.36, 111.85), (771.8, 111.45)])
    d.arrow([(880.29, 112.69), (914.73, 112.29)])
    d.label(798.24, 253.53, '……', size=27.65, bold=True)
    d.label(798.24, 325.27, '……', size=27.65, bold=True)
    d.label(798.24, 440.97, '……', size=27.65, bold=True)
    d.label(798.24, 552.11, '……', size=27.65, bold=True)
    d.label(810.37, 89.31, 'PE', size=31.1, bold=True)
    d.label(1070.88, 620.11, '…', bold=True, angle=-49.471)
    d.label(807.4, 236.53, 'X8', size=27.65)
    d.label(807.4, 309.51, 'X8', size=27.65)
    d.label(807.4, 427.29, 'X8', size=27.65)
    d.label(807.4, 537.59, 'X8', size=27.65)


def system_links(d):
    d.wire([(395.56, 28), (395.56, 21.59), (1357.03, 21.59), (1357.03, 32)])
    d.arrow([(395.56, 21.59), (395.56, 37.03)])
    d.arrow([(1357.03, 21.59), (1357.03, 41.12)])
    d.bus(214.72, 182.48)
    d.bus(215.88, 502.76)
    d.bus(435.12, 352.86)
    d.bus(355.57, 354.42)
    d.arrow([(130.44, 478.76), (156.33, 478.76)])
    d.arrow([(157.56, 500.67), (130.19, 500.67)])
    d.bus(43.2, 344.95, vertical=True)


def graph_scheduler(d):
    d.box(1102.56, 42.67, 508.94, 291.42, 'panel', 'edge', 2.59)
    d.box(1102.56, 41.12, 508.94, 41.89, 'header', 'ink', 1.3)
    d.label(1171.39, 69.82, 'Co-occurrence Graph Scheduler', bold=True)
    d.box(1351.83, 89.44, 224.79, 37.32, 'logic')
    d.label(1363.14, 115.85, 'Weight Comp. Unit')
    d.box(1110.07, 90.06, 194.35, 37.32, 'logic')
    d.label(1116.21, 116.68, 'Graph Generator')
    d.arrow([(1160.92, 181.32), (1160.92, 206.21)])
    d.arrow([(1270.24, 181.32), (1270.24, 206.21)])
    d.arrow([(1370.72, 181.32), (1370.72, 206.21)])
    d.arrow([(1271.03, 252.78), (1271.03, 277.66)])
    d.arrow([(1163.29, 252.78), (1163.29, 277.66)])
    d.arrow([(1367.93, 252.78), (1368.35, 277.66)])
    d.box(1407.55, 272.73, 177.2, 50.72, 'memory')
    d.label(1419.04, 291.68, 'Partition Index')
    d.label(1464.17, 320.71, 'Buffer')
    d.arrow([(1584.7, 298.1), (1606.8, 298.1), (1606.8, 171.8), (1474.1, 171.8)], color='signal')
    d.arrow([(1351.83, 108.1), (1304.42, 108.72)])
    d.arrow([(1485.41, 185.69), (1485.41, 208.6)])
    d.box(1440.41, 207.78, 90.4, 50.25, 'memory', 'ink', 1.3)
    d.label(1452.86, 243.58, 'GLB', size=31.1)
    d.arrow([(1207.2, 127.4), (1207.2, 143.4), (1304.9, 143.4), (1304.9, 159.3)], color='ink')
    d.arrow([(1377.89, 298.37), (1407.55, 298.09)])
    d.box(1115.61, 277.43, 262.28, 41.89, 'logic', 'ink', 1.73)
    d.label(1131.08, 305.78, '2-way Adder Tree')
    d.operator(1353.38, 298.38, 14.7, '+')
    d.box(1115.61, 206.15, 100.52, 48.8, 'logic')
    d.label(1133.37, 224.5, 'Reuse', size=22.46)
    d.label(1122.14, 251.87, 'Analyzer', size=22.46)
    d.box(1233.24, 206.15, 85.46, 48.8, 'logic')
    d.label(1239.69, 224.5, 'Comm.', size=22.46)
    d.label(1252.86, 251.87, 'Cost', size=22.46)
    d.box(1335.8, 206.15, 71.74, 50.72, 'logic')
    d.label(1341.01, 225.33, 'Imbal.', size=22.46)
    d.label(1348.57, 253.12, 'Cost', size=22.46)
    d.polygon([(1112.14, 184.23), (1159.36, 159.35), (1450.46, 159.35), (1497.68, 184.23)], 'control', 'ink', 1.73)
    d.label(1269.27, 180.96, 'DMUX')


def weight_calculator(d):
    d.box(1622.36, 42.67, 303.33, 344.23, 'panel', 'edge', 2.59)
    d.box(1646.51, 92.06, 273.37, 30.15, 'logic')
    d.label(1685.35, 115.02, 'Coordinate Parser')
    d.box(1646.98, 142.63, 273.37, 37.32, 'logic')
    d.label(1654.19, 169.35, 'Dimension Pair Selector')
    d.box(1669.72, 202.1, 226.94, 37.32, 'memory')
    d.label(1693.55, 228.65, 'Index Pair Buffer')
    d.box(1689.05, 262.03, 188.76, 55.98, 'logic')
    d.label(1718.42, 283.39, 'Hash-based')
    d.label(1745.85, 312.83, 'Engine')
    d.arrow([(1783.19, 122.21), (1783.67, 142.63)], width=1.73)
    d.arrow([(1783.67, 179.95), (1783.19, 202.1)], width=1.73)
    d.arrow([(1783.19, 239.42), (1783.43, 262.03)])
    d.arrow([(1877.8, 290), (1915.6, 290), (1915.6, 220.8), (1896.7, 220.8)], color='ink')
    d.arrow([(1647, 161.2), (1630.6, 161.2), (1630.6, 290), (1689, 290)], color='ink')
    d.box(1688.81, 340.48, 188.76, 37.32, 'control')
    d.label(1696.04, 367.16, 'Index Scheduler')
    d.wire([(1622.36, 42.67), (1576.62, 93.25)], dash='10.37 7.78')
    d.box(1624.03, 44.02, 298.91, 41.89, 'header', 'ink', 1.3)
    d.label(1664.52, 72.73, 'Weights', bold=True)
    d.label(1764.53, 72.73, 'Calculator', bold=True)
    d.arrow([(1783.19, 340.48), (1783.43, 318.01)], color='signal')


def contraction_engine(d):
    d.box(1101.98, 341.13, 508.94, 271.29, 'panel', 'edge', 2.59)
    d.box(1101.13, 340.98, 508.94, 41.89, 'header', 'ink', 1.3)
    d.label(1244.48, 369.64, 'Contraction Engine', bold=True)
    d.wire([(1576.62, 134.3), (1623.63, 386.89)], dash='10.37 7.78')
    d.box(1611.5, 393.32, 313.69, 219.27, 'panel', 'edge', 2.59)
    d.box(1472.73, 396.97, 313.69, 213.98, 'panel', None)
    d.box(1133.61, 389.69, 409.57, 201.93, 'mac')


def rear_mac_array(d):
    d.operator(1243.38, 411.07, 17.37, '×')
    d.arrow([(1573.81, 498.59), (1501.85, 498.59)], color='signal')
    d.box(1138.58, 561.03, 400.59, 23.97, 'memory', None)
    d.box(1436.0, 531.77, 102.86, 30.17, 'memory', None)
    d.label(1446.5, 554.6, 'Bank#8')
    d.operator(1333.88, 411.07, 17.37, '×')
    d.operator(1509.89, 416.39, 17.37, '×')
    d.label(1386.3, 421.07, 'X8', size=27.65)


def front_mac_array(d):
    d.box(1109.32, 408.6, 409.57, 201.93, 'mac')
    d.operator(1174.78, 470.23, 17.37, '+')
    d.operator(1219.09, 429.99, 17.37, '×')
    d.label(1348.69, 452.58, '……', size=27.65, bold=True)
    d.arrow([(1206.81, 442.27), (1187.06, 457.94)])
    d.arrow([(1174.78, 487.59), (1174.78, 505.98)])
    d.arrow([(1557.25, 517.5), (1477.56, 517.5)], color='signal')
    d.box(1114.29, 579.94, 400.59, 23.97, 'memory')
    d.label(1250.44, 599.8, 'Local Buffer')
    d.box(1113.48, 550.68, 102.86, 29.26, 'memory')
    d.label(1123.98, 573.26, 'Bank#0')
    d.box(1217.06, 550.68, 102.86, 30.17, 'memory')
    d.label(1227.56, 573.67, 'Bank#2')
    d.box(1319.91, 550.68, 91.79, 30.17, 'memory')
    d.label(1351.77, 574.92, '…', size=27.65, bold=True)
    d.box(1411.71, 550.68, 102.86, 30.17, 'memory')
    d.label(1422.21, 573.67, 'Bank#8')
    d.arrow([(1172.43, 521.15), (1172.43, 551.53)])
    d.arrow([(1266.94, 523.08), (1266.94, 553.46)])
    d.arrow([(1454.86, 522.12), (1454.86, 552.49)])
    d.polygon([(1127.06, 528.86), (1149.2, 506.13), (1466.49, 506.13), (1488.63, 528.86)], 'control', 'ink', 1.73)
    d.label(1272.21, 525.98, 'DMUX')
    d.operator(1269.11, 471.6, 17.37, '+')
    d.operator(1309.58, 429.99, 17.37, '×')
    d.arrow([(1297.3, 442.27), (1281.39, 459.31)])
    d.arrow([(1269.11, 488.96), (1269.11, 507.35)])
    d.operator(1452.58, 471.6, 17.37, '+')
    d.operator(1485.59, 435.31, 17.37, '×')
    d.arrow([(1473.31, 447.59), (1464.86, 459.31)])
    d.arrow([(1452.58, 488.96), (1452.58, 507.35)])
    d.label(1362.01, 439.73, 'X8', size=27.65)
    d.label(1523.81, 613.88, '…', bold=True, angle=-49.471)
    d.label(1116.62, 411.93, '…', bold=True, angle=-49.471)
    d.label(1519.54, 414.83, '…', bold=True, angle=-49.471)
    d.label(1545.11, 610.16, 'X8', size=27.65)
    d.label(1542.52, 515.19, '…', bold=True, angle=-49.471)


def engine_io(d):
    d.box(1734.23, 399.99, 179.56, 37.32, 'logic')
    d.label(1763.31, 427.7, 'Feed Unit', size=27.65)
    d.wire([(1636.71, 559.36), (1594.72, 559.36), (1594.72, 516.96), (1552.73, 516.96)], color='signal')
    d.box(1636.71, 518.77, 281.55, 81.18, 'control')
    d.label(1647.57, 568.28, 'Operation', size=27.65)
    d.label(1786.02, 568.28, 'Controller', size=27.65)
    d.arrow([(1734.23, 418.65), (1547.44, 418.47)])
    d.wire([(1618.33, 410.41), (1646.59, 426.16)], color='signal')
    d.label(1639.65, 415.26, '32 bit', color='signal')
    d.wire([(1591.52, 518.77), (1610.19, 500.67)], color='signal')
    d.wire([(1550.82, 499.33), (1611.53, 499.33)], color='signal')
    d.wire([(1577.47, 435.17), (1596.15, 417.07)])
    d.arrow([(1581.47, 434.97), (1519.27, 434.97)])
    d.arrow([(1651.0, 469.81), (1543.21, 469.81)])
    d.box(1651.0, 447.03, 158.84, 45.57, 'memory')
    d.label(1656.44, 478.71, 'Register file', size=27.65)
    d.label(1800.34, 465.01, '…', bold=True, angle=-49.471)
    d.label(1636.47, 458.38, '…', bold=True, angle=-49.471)
    d.box(1636.11, 458.78, 158.84, 45.57, 'memory')
    d.label(1641.56, 490.73, 'Register file', size=27.65)
    d.arrow([(1636.11, 481.57), (1517.82, 481.57)])
    d.arrow([(1830.8, 518.8), (1830.8, 481.6), (1794.9, 481.6)], color='signal')
    d.wire([(1830.3, 481.99), (1848.97, 463.89)], color='signal')
    d.arrow([(1848.24, 464.66), (1807.55, 464.66)], color='signal')
    d.label(1847.92, 460.05, 'Control', size=20.73, color='signal')
    d.label(1852.56, 484.51, 'Signal', size=20.73, color='signal')
    d.wire([(1582.42, 461.54), (1610.67, 477.3)], color='signal')
    d.wire([(1573.84, 475.53), (1602.1, 491.28)], color='signal')
    d.label(1574.76, 453.0, '32 bit', color='signal')


def detail_leaders(d):
    d.wire([(1100.82, 340.24), (1032.5, 223.89)], dash='10.37 7.78')
    d.wire([(1035.63, 282.71), (1096.13, 612.58)], dash='10.37 7.78')


def main():
    d = Diagram()
    for component in (
        pe_frames,
        host_and_task_controller,
        global_buffer,
        crossbar,
        processing_element,
        system_links,
        graph_scheduler,
        weight_calculator,
        contraction_engine,
        rear_mac_array,
        front_mac_array,
        engine_io,
        detail_leaders,
    ):
        with d.group(component.__name__.replace('_', '-')):
            component(d)
    ET.indent(d.root)
    ET.ElementTree(d.root).write(Path(__file__).with_name('replica.svg'),
                                 encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    main()
