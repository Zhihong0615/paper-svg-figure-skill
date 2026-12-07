"""Reconstruct HPCA 2026 AUM Fig. 2 using editable SVG primitives."""
from math import atan2, degrees, hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#000000", paper="#FFFFFF", chip="#ECECEC",
               detail="#DEEBF7", tile="#9DC3E6", accent="#FF0000")
FONTS = dict(label="Lato", size=25.2, width_scale=0.95)
LAYOUT = dict(width=1082, height=425, crop_top=20, stroke=2.01,
              pipeline=(21.70, -52.72, 1060.09, 152.56),
              processor=(22.42, 179.42, 532.46, 347.82),
              detail=(542.35, 178.41, 1060.09, 403.08),
              pe_columns=(559.99, 631.01, 752.81),
              pe_tops=(250.68, 250.96, 249.85))


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, 'g', id=name)


def box(parent, bounds, fill="paper", radius=0, stroke="ink", width=None):
    x, y, right, bottom = bounds
    return node(parent, 'rect', x=x, y=y, width=round(right-x, 3),
                height=round(bottom-y, 3), rx=radius, fill=PALETTE[fill],
                stroke=PALETTE[stroke], stroke_width=width or LAYOUT['stroke'])


def line(parent, start, end, width=3.02, dash=None):
    attrs = dict(stroke_dasharray=dash) if dash else {}
    node(parent, 'line', x1=start[0], y1=start[1], x2=end[0], y2=end[1],
         stroke=PALETTE['ink'], stroke_width=width, **attrs)


def arrow(parent, start, end, both=False, color='ink'):
    dx, dy = end[0]-start[0], end[1]-start[1]
    length = hypot(dx, dy)
    g = node(parent, 'g', fill=PALETTE[color],
             transform=f'translate({start[0]} {start[1]}) rotate({degrees(atan2(dy, dx)):.5f})')
    head = min(12.06, length)
    left = head-2 if both else 0
    node(g, 'rect', x=left, y=-1.51, width=length-head-left+2, height=3.02)
    node(g, 'polygon', points=f'{length},0 {length-head},-6.03 {length-head},6.03')
    if both:
        node(g, 'polygon', points=f'0,0 {head},-6.03 {head},6.03')


def pipeline(parent):
    g = group(parent, 'pipeline')
    box(g, LAYOUT['pipeline'], 'chip')
    front = group(g, 'instruction-flow')
    for bounds in [(46.22,29.64,185.42,69.70), (59.85,86.98,199.05,127.60),
                   (52.99,93.98,192.19,134.60), (46.22,101.10,185.42,141.72),
                   (223.51,100.79,353.23,142.02), (224.37,29.07,352.69,70.30)]:
        box(front, bounds, radius=6.8)
    for a,b in [((115.83,0),(115.83,29.64)), ((115.83,69.70),(115.83,101.10)),
                ((185.42,121.41),(223.51,121.41)), ((288.47,100.79),(288.47,70.30))]:
        arrow(front,a,b)
    line(front,(288.47,0),(288.47,29.07))
    line(front,(372.46,0),(372.46,51.06))
    arrow(front,(372.46,49.55),(391.81,49.55))
    box(g,(391.81,-42.63,550.42,141.72),radius=26.45)
    box(g,(402.25,83.26,541.02,124.49),radius=6.85)
    ports = group(g,'execution-ports')
    for y in (48.48,103.71):
        arrow(ports,(552.07,y),(638.87,y))
    for bounds in [(639.37,28.85,727.89,67.23),(727.39,28.91,815.88,66.02),
                   (815.72,29.37,854.28,66.48),(639.66,86.19,728.17,123.32),
                   (728.15,86.19,816.67,123.32),(816.81,86.19,905.32,123.32),
                   (905.16,86.19,943.72,123.32)]:
        box(ports,bounds,radius=6.2)
    box(ports,(943.29,86.19,1043.25,123.32),'detail',6.2,'accent',3.02)
    arrow(ports,(993.03,47.19),(993.03,84.52),color='accent')
    labels(g, PIPELINE_LABELS)


def processor(parent):
    g = group(parent,'processor-and-memory')
    box(g,LAYOUT['processor'])
    box(g,(187.67,195.85,521.37,274.81),'chip')
    for bounds in [(300.30,195.85,388.01,234.62),(300.10,234.62,387.81,274.81)]:
        box(g,bounds,'chip')
    for bounds in [(36.16,195.85,182.29,275.95),(36.16,300.95,267.68,335.04),
                   (284.69,300.95,521.39,335.04),(21.70,372.66,531.73,403.61)]:
        box(g,bounds)
    for x,y in [(134.29,275.95),(158.63,275.95),(211.42,278.45),(244.61,277.30),
                (137.55,348.70),(170.74,347.55),(204.43,347.55)]:
        arrow(g,(x,y),(x,y+22.81),both=True)
    labels(g, PROCESSOR_LABELS)


def accelerator(parent):
    g = group(parent, 'amx-detail')
    box(g, LAYOUT['detail'], 'detail')
    line(g,(542.35,179.41),(942.73,129.25),dash='9.05 3.02')
    line(g,(1059.36,178.43),(1042.59,131.47),dash='9.05 3.02')
    tmul = group(g, 'tmul')
    box(tmul,(552.07,203.25,819.72,388.48),radius=30.9)
    for x,y in zip(LAYOUT['pe_columns'],LAYOUT['pe_tops']):
        for top in (y,y+41.38):
            box(tmul,(x,top,x+59.36,top+30.42),'tile')
    regs = group(g,'tile-registers')
    box(regs,(888.79,203.25,1049.49,388.48),radius=26.8)
    for top,bottom in [(249.32,280.08),(291.81,321.67)]:
        box(regs,(897.68,top,1042.48,bottom),'tile')
    for y in (265.0,304.01,343.03):
        arrow(g,(820.41,y),(888.79,y),both=True)
    labels(tmul, TMUL_LABELS)
    labels(regs, REGISTER_LABELS)


# Label metrics: advance (em), horizontal and vertical bearing correction (px).
TYPE_METRICS = {
    ' ': (0.2200, -0.75, -0.75),
    '(': (0.2990, 1, 1.75),
    ')': (0.3030, 0.5, 0.75),
    '*': (0.4980, 1.5, 0.25),
    '-': (0.3077, -0.5, 1),
    '.': (0.2520, -0.25, -0.5),
    '/': (0.3780, -0.25, 1.25),
    '0': (0.5070, 0, 0),
    '1': (0.5070, 0, -0.25),
    '2': (0.5070, -0.25, -0.25),
    '4': (0.5020, -0.25, 0.25),
    '5': (0.5070, -0.25, 0.25),
    '6': (0.5070, 0.5, -0.25),
    '8': (0.5070, 0, 0),
    'A': (0.5790, 0, 0.25),
    'B': (0.5450, 0, -0.25),
    'C': (0.5300, 0, 0),
    'D': (0.6150, 0, 0),
    'E': (0.4880, 0, 0),
    'F': (0.4560, 0.25, 0),
    'G': (0.6310, -0.5, 0.25),
    'H': (0.6230, -0.25, -0.25),
    'I': (0.2480, 0.25, 0),
    'K': (0.5200, 0.25, -0.25),
    'L': (0.4200, 0.25, 0.25),
    'M': (0.8550, 1, 0.5),
    'N': (0.6460, 0.25, 0.25),
    'P': (0.5128, 0, 0.25),
    'Q': (0.6730, -0.25, 0.25),
    'R': (0.5300, 0, -0.5),
    'S': (0.4560, 0, 0.25),
    'T': (0.4870, -0.25, 0),
    'U': (0.6420, 0.25, 0.25),
    'V': (0.5400, 0, -0.25),
    'X': (0.5190, -0.5, 0.25),
    'a': (0.4790, 0.5, -0.25),
    'c': (0.4180, 0.25, -0.25),
    'd': (0.5225, 0.75, 0),
    'e': (0.4980, 0.5, 0),
    'g': (0.4680, -0.25, -0.25),
    'h': (0.5205, 0.5, -0.25),
    'i': (0.2300, 0.25, 0),
    'l': (0.2300, 0.25, -0.25),
    'm': (0.7945, 1.25, -0.25),
    'n': (0.5165, 0.5, -0.5),
    'o': (0.5270, 0, 0),
    'p': (0.5160, 1, -0.5),
    'r': (0.3490, 0.25, -0.25),
    's': (0.3910, 0, -0.25),
    't': (0.3320, -0.25, -0.25),
    'u': (0.5200, 0.5, 0),
    'v': (0.4440, -0.25, 0.5),
    'y': (0.4440, 0, 0.75),
    '…': (0.6900, 0.75, 0),
}

PROCESSOR_LABELS = [
    ('Last-level Cache', 60.46, 328.08, 1.0),
    ('HT 0', 318.57, 225.31, 1.0),
    ('HT 1', 318.12, 264.31, 1.0),
    ('Physical', 410.59, 229.01, 1.0),
    ('Core 1', 419.28, 263.05, 1.0),
    ('L1/L2', 211.47, 229.13, 1.002),
    ('Cache', 209.08, 261.96, 1.0),
    ('Physical', 63.73, 228.84, 1.0),
    ('Core 0', 72.18, 262.13, 1.0),
    ('NUMA Memory 0', 175.82, 397.96, 1.002),
    ('DSA Accelerator', 310.87, 327.83, 1.0),
]

PIPELINE_LABELS = [
    ('ALU', 660.98, 113.83, 1.0),
    ('Fetch', 84.27, 58.95, 1.0),
    ('Scheduler', 414.63, 59.06, 1.002),
    ('Decoder', 67.64, 130.98, 1.0),
    ('Port0', 561.49, 133.93, 1.0),
    ('…', 913.53, 115.78, 1.137),
    ('ALU', 660.54, 57.8, 1.0),
    ('AMX', 962.04, 115.78, 1.137),
    ('IDQ', 267.0, 130.98, 1.0),
    ('Port1', 561.49, 80.88, 1.0),
    ('Units (AU)', 911.08, 25.08, 1.0),
    ('Registers', 420.17, 113.15, 1.0),
    ('Rename', 241.71, 58.99, 1.0),
    ('Vec.', 748.23, 114.08, 1.0),
    ('DIV', 841.02, 114.33, 1.0),
    ('Port5', 561.74, 28.12, 1.0),
    ('FPU', 748.93, 56.99, 1.002),
    ('…', 824.09, 58.92, 1.137),
]

TMUL_LABELS = [
    ('TMUL Accelerator', 584.53, 234.03, 1.0),
    ('PE', 575.68, 274.95, 1.002),
    ('…', 678.97, 345.78, 1.137),
    ('1024 BF16 ops/cycle', 577.05, 375.02, 1.0),
    ('PE', 646.7, 275.98, 1.0),
    ('PE', 768.77, 274.94, 1.0),
    ('PE', 575.68, 317.11, 1.0),
    ('PE', 646.7, 316.91, 1.0),
    ('PE', 768.77, 316.04, 1.0),
    ('…', 710.45, 308.89, 1.137),
    ('…', 710.45, 274.98, 1.137),
]

REGISTER_LABELS = [
    ('TILECFG', 923.32, 236.94, 1.0),
    ('2D reg0', 925.7, 274.28, 1.0),
    ('2D reg1', 925.7, 316.09, 1.0),
    ('…', 959.53, 342.74, 1.137),
    ('8 * 1KB', 929.22, 375.27, 1.0),
]


def labels(parent, entries):
    for text, x, y, scale in entries:
        width = FONTS['width_scale']
        pen = 0
        xs, ys = [], []
        for char in text:
            advance, dx, dy = TYPE_METRICS.get(char, (.5, 0, 0))
            xs.append(f'{(pen+dx)/width:.3f}')
            ys.append(str(dy))
            pen += advance * 28.24
        node(parent, 'text', x=' '.join(xs), y=' '.join(ys),
             transform=f'translate({x} {y}) scale({scale*width} {scale})',
             font_family=FONTS['label'], font_size=FONTS['size'],
             font_style='italic' if text=='Units (AU)' else 'normal').text = text


def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                   viewBox=f'0 0 {w} {h}')
    node(svg,'title').text='Processor pipeline, shared resources, and AMX execution unit'
    node(svg,'rect',width=w,height=h,fill=PALETTE['paper'])
    clip=node(node(svg,'defs'),'clipPath',id='reference-crop')
    node(clip,'rect',x=0,y=LAYOUT['crop_top'],width=w,height=h-LAYOUT['crop_top'])
    diagram=node(svg,'g',clip_path='url(#reference-crop)')
    pipeline(diagram)
    processor(diagram)
    accelerator(diagram)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',
                              xml_declaration=True)


if __name__ == '__main__':
    main()
