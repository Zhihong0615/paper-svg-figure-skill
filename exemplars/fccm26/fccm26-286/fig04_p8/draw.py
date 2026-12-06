"""Editable two-panel CEPC particle-identification architecture, Figure 4."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"paper": "#ffffff", "ink": "#000000", "dimension": "#4c4c4c",
           "continuation": "#898989"}
FONTS = {"sans": "DejaVu Sans", "mono": "DejaVu Sans Mono", "tensor": "Liberation Mono"}
LAYOUT = {"canvas": (1101, 499), "divider": 666.45,
          "windows": (204.11, 293.29, 382.49, 548.92),
          "training_rows": (137.37, 211.46, 272.94, 333.94),
          "registers": (774.20, 830.46, 886.92), "feature_height": 39.70,
          "feature_width": 28, "patch_width": 89.1}


# Font metrics and optical advances in local text coordinates.
TYPESET = {
    'Input: (3000,)': ('DejaVu Sans', 0.92, 0.12, 28.49, 0.9311,
        (0.0, 9.08, 27.97, 47.07, 66.45, 77.89, 77.89, 93.42, 103.04, 120.46, 137.64, 154.83, 173.25, 180.48)),
    'Output: (150,)': ('DejaVu Sans', 0.83, 0.03, 29.14, 0.9026,
        (0.0, 23.86, 43.81, 55.47, 74.83, 94.77, 106.11, 106.11, 122.7, 132.98, 150.82, 168.15, 187.2, 194.56)),
    'Input: (20,) / clock': ('DejaVu Sans', 0.92, 0.08, 28.66, 0.9270,
        (0.0, 9.13, 28.53, 47.28, 66.76, 77.8, 77.8, 93.93, 104.07, 121.0, 139.5, 146.76, 146.76, 165.82, 165.82, 184.25, 199.96, 209.37, 227.4, 243.84)),
    'Output: (1,) / 151 clock': ('DejaVu Sans', 1.14, -0.06, 28.54, 0.9379,
        (0.0, 23.02, 42.21, 53.0, 72.07, 91.26, 102.19, 102.19, 118.12, 128.03, 146.12, 153.27, 153.27, 172.14, 172.14, 189.87, 206.95, 223.99, 223.99, 247.88, 264.0, 272.71, 291.07, 306.76)),
    'Conv': ('DejaVu Sans', -0.18, -0.13, 25.61, 0.9349,
        (0.0, 17.92, 34.49, 50.32)),
    'LUT-Conv': ('Lato', 0.43, 0.09, 26.92, 0.8891,
        (0.0, 15.32, 36.24, 51.08, 61.22, 79.96, 98.07, 114.82)),
    'LUT-Dense': ('Inter', 0.90, -0.07, 26.01, 0.8903,
        (0.0, 14.48, 34.67, 55.36, 60.56, 80.1, 96.87, 113.09, 127.84)),
    'Einsum': ('DejaVu Sans', 0.37, -0.16, 25.57, 0.9549,
        (0.0, 15.67, 22.93, 39.42, 52.1, 68.47)),
    'Dense': ('Inter', 0.93, 0.20, 26.86, 0.8681,
        (0.0, 20.05, 37.47, 53.87, 68.43)),
    'Shift Register': ('Lato', -0.15, 0.18, 22.67, 0.9293,
        (0.0, 12.23, 24.79, 24.19, 36.07, 36.07, 47.44, 60.8, 72.28, 83.66, 89.17, 98.05, 105.46, 117.14)),
    'Pipelined Processing Block': ('DejaVu Sans Mono', 0.29, 0.24, 17.79, 0.9872,
        (0.0, 10.56, 21.19, 31.8, 42.4, 53.11, 63.8, 74.35, 84.95, 84.95, 106.36, 116.92, 127.32, 137.94, 148.49, 159.27, 169.91, 180.54, 191.13, 201.75, 201.75, 223.07, 233.65, 244.42, 254.85, 265.51)),
    'Wire': ('DejaVu Sans Mono', -0.37, 0.05, 18.35, 0.9698,
        (0.0, 10.92, 21.74, 32.54)),
    'Registered Signal': ('DejaVu Sans Mono', -0.08, 1.67, 18.04, 0.9717,
        (0.0, 10.76, 21.64, 32.51, 43.34, 54.06, 64.79, 75.74, 86.41, 97.19, 97.19, 118.73, 129.46, 140.21, 151.03, 161.81, 172.72)),
    'Lookup': ('DejaVu Sans Mono', 0.18, 0.36, 16.62, 0.9973,
        (0.0, 9.99, 20.02, 30.32, 40.27, 50.34)),
    'Counter': ('DejaVu Sans Mono', -0.12, -0.41, 19.79, 0.9891,
        (0.0, 11.81, 23.92, 35.95, 48.0, 59.83, 71.99)),
    '[0,150]': ('DejaVu Sans Mono', -0.17, -0.92, 19.89, 1.0164,
        (0.0, 11.81, 23.68, 35.08, 47.0, 58.55, 70.43)),
    'RST': ('DejaVu Sans Mono', 0.09, -0.10, 19.57, 1.0347,
        (0.0, 11.36, 22.94)),
    'Output': ('DejaVu Sans Mono', -0.05, -0.01, 19.68, 1.0015,
        (0.0, 12.02, 24.04, 35.8, 47.76, 59.49)),
    'Accumlator': ('DejaVu Sans Mono', -0.10, 0.05, 19.80, 1.0108,
        (0.0, 11.87, 23.74, 35.32, 47.19, 58.86, 70.74, 82.61, 94.18, 106.15)),
    '[20]': ('DejaVu Sans Mono', -18.76, -0.17, 15.20, 1.0156,
        (0.0, 8.74, 17.79, 26.84)),
    '[8]': ('DejaVu Sans Mono', -0.26, -13.50, 14.84, 1.0226,
        (0.0, 9.12, 18.15)),
    '[16]': ('DejaVu Sans Mono', -0.16, -18.19, 14.84, 0.9936,
        (0.0, 9.51, 18.58, 27.71)),
    '[1]': ('DejaVu Sans Mono', -14.08, 0.53, 15.41, 0.9751,
        (0.0, 9.59, 18.98)),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def rect(g, x, y, w, h, radius=2, **attrs):
    return element(g, 'rect', x=x, y=y, width=w, height=h, rx=radius,
                   fill=PALETTE['paper'], stroke=PALETTE['ink'], stroke_width=2.04, **attrs)


def path(g, d, dash=None, color=None, width=2):
    attrs = {'stroke_dasharray': dash} if dash else {}
    return element(g, 'path', d=d, fill='none', stroke=color or PALETTE['ink'],
                   stroke_width=width, **attrs)


def label(g, s, x, y, size, role='sans', angle=0, scale=1, anchor='start', color='ink'):
    family = FONTS[role]
    advances = None
    if s in TYPESET:
        family, dx, dy, size, scale, advances = TYPESET[s]
        x, y, anchor = x + dx, y + dy, 'start'
    node = element(g, 'text', transform=f'translate({x} {y}) rotate({angle}) scale({scale} 1)',
                   font_family=family, font_size=size, text_anchor=anchor, fill=PALETTE[color])
    if advances:
        node.set("x", " ".join(map(str, advances)))
    node.text = s
    return node


def head(g, x, y, dx, dy, color=None, length=11, half_width=6.4):
    norm = hypot(dx, dy)
    dx, dy = dx / norm, dy / norm
    bx, by = x-length*dx, y-length*dy
    element(g, 'polygon', points=f'{x},{y} {bx-dy*half_width},{by+dx*half_width} {bx+dy*half_width},{by-dx*half_width}',
            fill=color or PALETTE['ink'])


def arrow(g, x, y, u, v, dash=None, color=None, fraction=1):
    dx, dy = u-x, v-y
    d = hypot(dx, dy)
    inset = 2 if fraction == 1 else 0
    path(g, f'M{x} {y} L{u-inset*dx/d} {v-inset*dy/d}', dash, color)
    head(g, x+fraction*dx, y+fraction*dy, dx, dy, color)


def tensor(g, x, top, value, kind='feature', ghost=False):
    w, h, r = {'feature': (LAYOUT['feature_width'], LAYOUT['feature_height'], 2),
               'patch': (LAYOUT['patch_width'], 28, 3), 'scalar': (28, 20, 1.6),
               'weight': (28, 28, 8.7)}[kind]
    tile = element(g, 'g', opacity=.95 if ghost else 1)
    # Keep subpixel edges visible in quarter-pixel antialiasing renderers.
    def edge(v):
        fraction = v % 1
        if .035 < fraction < .15:
            return int(v) + .15
        if .85 < fraction < .965:
            return int(v) + .85
        return v
    left, right = edge(x-w/2), edge(x+w/2)
    y0, y1 = edge(top), edge(top+h)
    outline = rect(tile, left, y0, right-left, y1-y0, r, **({'stroke_dasharray':'6 2'} if ghost else {}))
    if ghost:
        outline.set('stroke', PALETTE['continuation'])
    cy = top+h/2
    vertical = kind == 'feature'
    label(tile, f'[{value}]', x-4.7 if vertical else x, cy if vertical else cy+4.6,
          16, 'tensor', 90 if vertical else 0, .97, 'middle', 'dimension')


def multiply(g, x, y):
    element(g, 'circle', cx=x, cy=y, r=13.8, fill='white', stroke='black', stroke_width=2)
    path(g, f'M{x-6.2} {y-6.2} l12.4 12.4 M{x-6.2} {y+6.2} l12.4 -12.4', width=3.6)


def adder(g, x, y):
    rect(g, x-14.3, y-14.7, 28.6, 29.4)
    path(g, f'M{x-9.2} {y} h18.4 M{x} {y-9.2} v18.4', width=3.6)


def training(root):
    g = group(root, 'training')
    names = group(g, 'training-labels')
    for s,x,y,size,scale in [('Input: (3000,)',275,48,30,.93),('Conv',18.8,136.1,26,.94),
            ('LUT-Conv',20,208.1,26,.94),('LUT-Dense',20.9,268.1,26,.94),
            ('LUT-Dense',20.9,328.1,26,.94),('Einsum',18.8,382.1,26,.94),
            ('Dense',18.8,410.1,26,.94),('Output: (150,)',277.5,472.1,30,.93)]:
        label(names,s,x,y,size,scale=scale)
    xs = LAYOUT['windows']
    links = group(g,'patch-neighborhoods')
    for left,right in zip(xs[:2],xs[1:3]):
        for a,b in [(left,right),(right,left)]:
            arrow(links,a,177.1,b,211.46,fraction=.435)
    for a,b,col in [(115.4,xs[0],'left'),(639.4,xs[-1],'right'),
                    (466.1,xs[2],'faded-left'),(466.1,xs[-1],'faded-right')]:
        path(links,f'M{a} 178 L{b} 211.46',color=f'url(#{col})')
        head(links,a+.585*(b-a),197.58,b-a,33.46,
             PALETTE['continuation'] if 'faded' in col else '#4c4c4c')
    for x in (115.4,639.4):
        tensor(g,x,137.37,8,ghost=True)
    for i,x in enumerate(xs):
        lane=group(g,f'training-window-{i+1}')
        tensor(lane,x,87.54,20,'patch')
        for y,end in [(115.54,137.37),(177.1,211.46),(251.17,272.94),(312.67,333.94)]:
            arrow(lane,x,y,x,end,fraction=.72 if y==177.1 else 1)
        for y,val,kind in zip(LAYOUT['training_rows'],(8,16,16,1),('feature','feature','feature','scalar')):
            tensor(lane,x,y,val,kind)
        arrow(lane,x,354,x,377,dash='5.5 2.5')
        arrow(lane,x-34,390.6,x-13.8,390.6,dash='6 2')
        tensor(lane,x-48.2,376.64,1,'weight')
        multiply(lane,x,390.6)
        arrow(lane,x,404.4,x,438.8,dash='6 2')
    for y in (101.2,305.6):
        for x in (445.49,466.14,486.79):
            element(g,'circle',cx=x,cy=y,r=3.15)


def inference(root):
    g=group(root,'inference')
    xs=LAYOUT['registers']
    a,x,b=xs
    label(g,'Input: (20,) / clock',717,44,30,scale=.94)
    label(g,'Output: (1,) / 151 clock',679,472.1,30,scale=.93)
    reg=group(g,'shift-register')
    tensor(reg,x-.25,62.13,20,'patch')
    path(reg,'M875 76.1 H882.5 Q886.5 76.1 886.5 80.1 V107')
    head(reg,886.5,115,0,1)
    for l,r in zip(xs,xs[1:]):
        arrow(reg,r-14,134.4,l+14,134.4,dash='2 2')
    for col in xs:
        tensor(reg,col,114.54,8)
        arrow(reg,col,154.26,x,180.05,fraction=.64 if col!=x else .78)
    label(reg,'Shift Register',913,72,21,angle=90,scale=.92)
    layers=group(g,'inference-layers')
    for top,val,kind,end in [(180.05,16,'feature',241.5),(241.5,16,'feature',302.6),(302.6,1,'scalar',342.7)]:
        tensor(layers,x-.26,top,val,kind)
        arrow(layers,x,top+(20 if kind=='scalar' else 39.7),x,end,dash='6 2' if kind=='scalar' else None)
    ctl=group(g,'time-dependent-weight')
    path(ctl,'M733 269.7 H721 Q717 269.7 717 265.7 V241.4 Q717 237.4 721 237.4 H744 Q748 237.4 748 241.4 V247','2 2')
    head(ctl,747.9,255.2,0,1)
    adder(ctl,747.25,269.6)
    path(ctl,'M753 284.3 V353 Q753 356.7 757 356.7 H761','6 2')
    head(ctl,769.1,356.7,1,0)
    tensor(ctl,782.6,342.5,1,'weight')
    arrow(ctl,796.7,356.7,816.7,356.7,'6 2')
    label(ctl,'[0,150]',694.1,222,20,'mono',90,.98)
    label(ctl,'Counter',679.1,222,20,'mono',90,.98)
    label(ctl,'Lookup',767.9,276.5,17.5,'mono',90,.95)
    acc=group(g,'output-accumulator')
    multiply(acc,x,356.7)
    arrow(acc,x,370.5,x,391.5,'6 2')
    path(acc,'M741.5 284.3 V394.3 Q741.5 398.3 745.5 398.3 H809','8 2')
    head(acc,817,398.3,1,0)
    path(acc,'M830.8 419.8 V432 Q830.8 436 826.8 436 H802 Q798 436 798 432 V415.7 Q798 411.7 802 411.7 H809','2 2')
    head(acc,817,411.7,1,0)
    adder(acc,830.65,405.36)
    path(acc,'M845 409.9 H856.5 Q860.5 409.9 860.5 414 V436','7 2')
    head(acc,860.5,444.2,0,1)
    for s,l,y in [('RST',714.7,417),('Output',866.8,410),('Accumlator',866.8,426)]:
        label(acc,s,l,y,20,'mono',scale=.99)
    legend=group(g,'signal-legend')
    for l,s,dash in [(1017.85,'Pipelined Processing Block',None),(1044.84,'Wire','6 2'),(1071.87,'Registered Signal','2.5 2.5')]:
        arrow(legend,l,142.7,l,77.4,dash)
        label(legend,s,l-5.8,150.4,18,'mono',90,.97)


def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    element(root,'title').text='CEPC waveform processing during training and FPGA inference'
    defs=element(root,'defs')
    for name,reverse,faded in [('left',False,False),('right',True,False),('faded-left',True,True),('faded-right',False,True)]:
        grad=element(defs,'linearGradient',id=name,x1='100%' if reverse else '0%',x2='0%' if reverse else '100%')
        for offset,color in [(0,'#ffffff' if faded else '#898989'),(1,'#000000')]:
            element(grad,'stop',offset=offset,stop_color=color)
    element(root,'rect',width=w,height=h,fill=PALETTE['paper'])
    path(root,f'M{LAYOUT["divider"]} 20.7 v457.55','18.5 4.62',width=4.65)
    training(root)
    inference(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
