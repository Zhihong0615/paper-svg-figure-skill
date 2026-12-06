"""Draw the decode/prefill GQA schedules. All dimensions are in reference pixels."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000", "paper": "#FFFFFF", "decode": "#F8F8F8",
    "prefill": "#F7FAFC", "cache": "#EDEAF1", "query": "#DBEDF3",
    "score": "#F1DCDA", "value": "#FBEBDD", "hatch": "#B2A2C5",
}
FONTS = {"labels": "Inter"}
LAYOUT = {"width": 2140, "height": 351, "slot": 80.21, "height_slot": 40.17,
          "stroke": 2.5, "arrowhead": 7.29, "processor_rows": (90.98,149.01,207.52,267.40)}

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent, "g", id=name)

def box(parent, x, y, w, h, color, outline=True):
    if color == 'chunk':
        # Each hatched window starts its own repeating gradient.
        hatch_id = 'hatch-' + str(round(x))
        defs = parent.find('defs')
        if defs is None:
            defs = node(parent, 'defs')
        phase = 16.2 if w > 100 else 2
        g = node(defs, 'linearGradient', id=hatch_id, gradientUnits='userSpaceOnUse',
                 x1=x+phase, y1=y, x2=x+phase+9.5, y2=y+9.5, spreadMethod='repeat')
        for offset, tone in [(0,'hatch'),(.18,'paper'),(.82,'paper'),(1,'hatch')]:
            node(g,'stop',offset=offset,stop_color=PALETTE[tone])
        color = f'url(#{hatch_id})'
    fill = PALETTE.get(color, color)
    return node(parent, "rect", x=x,y=y,width=w,height=h,fill=fill,
                stroke=PALETTE['ink'] if outline else "none",
                stroke_width=LAYOUT['stroke'], stroke_linejoin="round")

def line(parent, x1,y1,x2,y2, dotted=False):
    attrs = dict(stroke=PALETTE['ink'], stroke_width=1.665 if dotted else LAYOUT['stroke'],
                 stroke_linecap="round")
    if dotted:
        attrs.update(stroke_dasharray="1.665 3.33")
    node(parent,"line",x1=x1,y1=y1,x2=x2,y2=y2,**attrs)

def tip(parent,x,y,dx,dy):
    h = LAYOUT['arrowhead']
    bx, by = x-h*dx, y-h*dy
    node(parent,'polygon',points=f"{x},{y} {bx-h*dy},{by+h*dx} {bx+h*dy},{by-h*dx}")

def arrow(parent,x,y,u,v,both=False):
    distance=math.hypot(u-x,v-y)
    dx,dy=(u-x)/distance,(v-y)/distance
    inset=5.83
    start=inset if both else 0
    line(parent,x+start*dx,y+start*dy,u-inset*dx,v-inset*dy)
    tip(parent,u,v,dx,dy)
    if both:
        tip(parent,x,y,-dx,-dy)

def stack(parent, positions, width, front='paper'):
    """Back-to-front planes of one module's parallel token processors."""
    for i,(x,y) in enumerate(positions):
        box(parent,x,y,width,LAYOUT['height_slot'],front if i==len(positions)-1 else 'paper')

def timeline(parent,x,y,colors):
    for color in colors:
        width=LAYOUT['slot'] * (.5 if color=='chunk' else 1)
        box(parent,x,y,width,LAYOUT['height_slot'],color)
        x += width

def flow(parent, path, x, y):
    node(parent,'path',d=path,stroke=PALETTE['ink'],stroke_width=LAYOUT['stroke'],
         fill='none',stroke_linecap='round')
    tip(parent,x,y,1,0)

def decode(root):
    p=group(root,'decode')
    box(p,20.41,24.08,1119.86,305.76,'decode',False)
    box(p,20.41,19.94,113.24,51.33,'query',False)
    grid=group(p,'decode-module-lanes')
    for y in (143.8,196.65,247.61):
        line(grid,44,y,960,y,True)
    row=group(p,'decode-matmul')
    for x in (705.86,823.51):
        stack(row,[(x,76.74),(x-8,83.44),(x-17.31,90.13)],80.21)
    timeline(row,157.75,96.83,['cache']*2+['query']*4+['chunk','score','chunk','value','query'])
    for x in (317.67,879.18):
        line(row,x,42.96,x,113.84,True)
    stages=group(p,'decode-norm-and-softmax')
    for x in (371.65,451.88,532.08,612.28):
        box(stages,x,150.39,53.47,40.17,'query')
    for x in (500.45,580.65,659.45):
        flow(stages,f'M{x} 173.13 Q{x+3} 165 {x+15} 163.65',x+20.28,163.65)
    stack(stages, [(717.85,183.60),(709.82,190.29),(700.54,196.99),(692.51,203.95)],
          LAYOUT['slot'], 'score')
    stack(stages, [(812.83,237.16),(804.80,243.85),(795.52,250.55),(786.09,257.51)],
          LAYOUT['slot'], 'value')
    flow(stages,'M773.78 222.26 C784.3 222.26 792.82 228.45 792.82 236.07 S784.23 252.79 773.61 252.79 C768.05 252.79 763.56 257.67 763.56 263.7 S768.82 276.05 775.27 276.05 H779.77',785.6,276.05)
    arrow(p,144.54,311.91,968.33,311.91)
    arrow(p,144.54,311.91,144.54,57.31)
    arrow(p,327.11,52.49,869.72,52.49,True)
    box(p,364.86,43.06,103.8,18.87,'decode',False)
    arrow(p,885.47,53.65,915.47,53.65)
    for x,y in [(673.44,92.13),(794.25,92.13),(685.72,198.77)]:
        arrow(p,x,y,x+23.96,y-23.96,True)
    box(p,983.51,96.31,103.81,33.03,'chunk')
    arrow(p,1054.39,190.11,1054.39,208.98)

def prefill(root):
    p=group(root,'prefill')
    box(p,1140.28,24.66,979.54,305.76,'prefill',False)
    box(p,1147.81,24.66,113.24,51.33,'query',False)
    grid=group(p,'prefill-module-lanes')
    for y,end in [(152.06,1883.88),(200.19,1788.4),(248.65,1883.88)]:
        line(grid,1180.83,y,end,y,True)
    stages=group(p,'prefill-norm-and-softmax')
    stack(stages,[(1516.18,138.58),(1510.52,146.13),(1504.86,152.06),(1499.07,156.78)],53.47,'query')
    stack(stages,[(1597.94,186.83),(1591.35,192.11),(1584.26,198.03),(1579.26,203.96)],80.21,'score')
    stack(stages,[(1691.39,237.4),(1685.73,243.06),(1679.57,248.72),(1672.85,253.78)],80.21,'value')
    flow(stages,'M1659.5 216.42 C1671.38 216.42 1681 223.47 1681 232.17 S1671.28 251.23 1659.3 251.23 C1653.04 251.23 1647.98 256.8 1647.98 263.67 S1653.87 277.76 1661.2 277.76 H1667.02',1672.85,277.76)
    row=group(p,'prefill-matmul')
    stack(row,[(1318.16,80.07),(1304.48,88.83),(1294.09,98.27)],565.29)
    for x in (1445.07,1763.67):
        line(row,x,69.01,x,133.19,True)
    timeline(row,1285.17,106.49,['cache','cache','query','chunk','score','chunk','value'])
    box(row,1763.1,106.49,80.21,40.17,'query')
    arrow(p,1271.95,310.64,1904.42,310.64)
    arrow(p,1271.95,310.64,1271.95,43.94)
    arrow(p,1455.05,62.41,1760.37,62.41,True)
    box(p,1492.81,52.97,103.8,18.88,'prefill',False)
    arrow(p,1774.12,62.71,1834.11,62.71)
    arrow(p,1862.54,152.06,1891.71,122.93,True)
    legend=group(p,'processor-cache-allocation')
    box(legend,1924.7,35.29,31.23,18.88,'score')
    for i,y in enumerate(LAYOUT['processor_rows']):
        box(legend,1924.7,y,103.8,31.24,'paper')
        for j in range(4):
            box(legend,2028.5+18.875*j,y,18.875,31.24,'query' if j<=i else 'score')

# Normalized character advances preserve the compact spacing in the source.
ADVANCE = {
    ' ': 0.2190,
    '#': 0.5570,
    '&': 0.6770,
    '(': 0.3190,
    ')': 0.3205,
    '*': 0.4835,
    '-': 0.3435,
    '/': 0.3770,
    '1': 0.5620,
    '2': 0.5589,
    '4': 0.5600,
    'A': 0.6574,
    'B': 0.5987,
    'C': 0.6030,
    'D': 0.6970,
    'H': 0.6985,
    'K': 0.5988,
    'M': 0.8770,
    'N': 0.6985,
    'P': 0.5710,
    'Q': 0.7171,
    'R': 0.5970,
    'S': 0.5390,
    'T': 0.5395,
    'V': 0.6200,
    '^': 0.6770,
    'a': 0.5375,
    'c': 0.4750,
    'd': 0.6000,
    'e': 0.5430,
    'f': 0.3390,
    'g': 0.6030,
    'h': 0.6050,
    'i': 0.2620,
    'k': 0.5370,
    'l': 0.2600,
    'm': 0.9010,
    'n': 0.5980,
    'o': 0.5800,
    'p': 0.6180,
    'q': 0.5980,
    'r': 0.3625,
    's': 0.4290,
    't': 0.3640,
    'u': 0.5970,
    'x': 0.5000,
    'y': 0.5180,
}

# Text, baseline origin, em size, and oblique flag.
LABELS = [
    ('Module', 1290.76, 59.04, 19.97, True),
    ('Module', 163.22, 75.34, 19.97, True),
    ('DMA &', 1180.73, 120.01, 20.05, False),
    ('MatMul', 1180.73, 144.06, 19.97, False),
    ('Norm &', 1181.13, 172.02, 19.97, False),
    ('RoPE', 1181.13, 195.99, 19.97, False),
    ('Softmax', 1181.13, 221.88, 19.97, False),
    ('1st', 1181.13, 245.85, 19.97, False),
    ('Softmax', 1181.13, 277.17, 19.97, False),
    ('2nd', 1181.13, 301.14, 19.97, False),
    ('DMA &', 53.12, 112.66, 20.05, False),
    ('MatMul', 53.12, 136.7, 19.97, False),
    ('Norm &', 53.52, 164.67, 19.97, False),
    ('RoPE', 53.52, 188.64, 20.05, False),
    ('Softmax', 53.52, 217.8, 20.05, False),
    ('1st', 53.52, 241.85, 19.97, False),
    ('Softmax', 53.52, 274.53, 19.97, False),
    ('2nd', 53.52, 298.5, 20.05, False),
    ('Cycles', 1833.51, 290.91, 19.97, True),
    ('Cycles', 912.27, 297.38, 20.05, True),
    ('4x Token', 597.7, 46.58, 19.97, True),
    ('processor', 594.6, 70.55, 19.97, True),
    ('4 Heads', 380.77, 58.56, 19.97, True),
    ('1 Head', 1513.28, 68.47, 19.97, True),
    ('4x Token', 1810.27, 176.65, 20.05, True),
    ('processor', 1807.14, 200.7, 19.97, True),
    ('K0', 1313.86, 136.07, 19.97, False),
    ('V0', 1392.63, 136.07, 19.97, False),
    ('Q0', 1470.2, 136.07, 19.97, False),
    ('QK', 1590.95, 136.07, 19.97, False),
    ('sV', 1713.26, 136.07, 19.97, False),
    ('Q1', 1791.8, 136.07, 19.97, False),
    ('K0', 186.23, 124.56, 20.05, False),
    ('V0', 265.01, 124.56, 20.05, False),
    ('Q0', 342.59, 124.56, 20.05, False),
    ('Q1', 424.42, 124.56, 20.05, False),
    ('Q2', 506.21, 124.56, 20.05, False),
    ('Q3', 583.25, 124.56, 20.05, False),
    ('QK', 705.56, 124.56, 20.05, False),
    ('SV', 825.28, 124.56, 20.05, False),
    ('get max and sum(exp)', 1346.69, 230.35, 19.97, True),
    ('e^(x-max)/sum(exp)', 1402.22, 285.8, 20.05, True),
    ('get max and sum(exp)', 440.46, 229.79, 19.97, True),
    ('e^(x-max)/sum(exp)', 501.59, 285.24, 19.97, True),
    ('Q4', 910.5, 124.56, 20.05, False),
    ('q norm and rope', 1314.0, 183.05, 20.05, True),
    ('q norm and rope', 186.47, 176.34, 20.05, True),
    ('Split the next K V', 981.08, 159.08, 16.86, True),
    ('into multiple', 981.08, 179.13, 16.78, True),
    ('chunks', 981.08, 199.11, 16.78, True),
    ('Schedule into', 981.08, 232.03, 16.86, True),
    ('Attn Pipelines to', 981.08, 252.08, 16.78, True),
    ('hide latency', 981.08, 272.05, 16.78, True),
    ('# Prefill', 1161.32, 44.34, 20.05, True),
    ('Dataflow', 1161.32, 68.39, 19.97, True),
    ('# Decode', 33.7, 39.63, 20.05, True),
    ('Dataflow', 33.7, 63.68, 19.97, True),
    ('Next', 1847.49, 47.3, 20.05, True),
    ('Head', 1844.93, 71.35, 19.97, True),
    ('Next  4', 923.79, 46.74, 20.05, True),
    ('Heads', 926.98, 70.79, 19.97, True),
    ('Processor 0', 1928.93, 83.81, 16.86, True),
    ('Processor 1', 1928.93, 142.46, 16.78, True),
    ('Processor 2', 1928.93, 200.07, 16.78, True),
    ('Processor 3', 1928.93, 260.55, 16.78, True),
    ('History chunk', 1931.22, 110.74, 13.18, True),
    ('History chunk', 1931.22, 168.82, 13.18, True),
    ('History chunk', 1931.22, 229.07, 13.26, True),
    ('History chunk', 1931.22, 288.83, 13.18, True),
    ('Discard', 1968.54, 49.77, 16.78, True),
    ('(A)', 1112.02, 321.11, 20.05, False),
    ('(B)', 1146.21, 321.11, 20.05, False),
    ('q*KCache', 2042.95, 58.8, 13.18, True),
    ('s*VCache', 2042.95, 74.78, 13.18, True),
]

def label(parent, value, x, y, size, oblique):
    positions = []
    sx, sy = (1, 1) if oblique else (.95, 1.04)
    if not oblique:
        y += size * .04
    pen = 0
    for c in value:
        positions.append(f'{pen/sx:.2f}')
        pen += size * ADVANCE.get(c, .52)
    transform = f'translate({x} {y})'
    if oblique:
        transform += ' skewX(-18)'
    transform += f' scale({sx} {sy})'
    node(parent,'text',x=' '.join(positions),y=0,transform=transform,
         font_family=FONTS['labels'],font_size=size).text=value

def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    root=ET.Element('svg',xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f'0 0 {w} {h}')
    root.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    node(root,'title').text='Attention dataflow during prefill and decode stage'
    box(root,0,0,w,h,'paper',False)
    decode(root)
    prefill(root)
    left=group(root,'decode-labels')
    right=group(root,'prefill-labels')
    for value,x,y,size,oblique in LABELS:
        label(left if x<1140 else right,value,x,y,size,oblique)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',
                               xml_declaration=True)

if __name__ == '__main__':
    main()
