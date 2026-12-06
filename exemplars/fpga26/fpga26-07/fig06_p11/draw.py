"""Rebuild the two HLF JSC resource–accuracy panels using SVG primitives."""
from dataclasses import dataclass
from math import cos, sin, pi, log10, floor, ceil
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'Ours': '#000000', 'DWN': '#ff8b00',
    'MetaML-Pro': '#218a21', 'NeuraLUT-Assemble': '#ff0000',
    'DSP-Prune': '#ff00ff', 'SymbolNet': '#8a4513', 'TreeLUT': '#800080',
    'AmigoLUT-NeuraLUT': '#00008a', 'LogicNets': '#daa41f',
    'NeuraLUT': '#546b2e', 'PolyLUT': '#ff1392', 'PolyLUT-Add': '#696969',
    'QKeras': '#0000ff', 'ReducedLUT': '#00ced1',
}
FONTS = {'labels': 'Liberation Sans', 'titles': 'Lato'}
LAYOUT = dict(width=987, height=952, left=104.03, right=645.97,
              legend_x=676.75, legend_y=157, legend_step=48.40,
              frame_width=2.75, radius=11.13, major_tick=16.7, minor_tick=8.4)
# Vertical offsets within legend rows, in display pixels.
LEGEND_ALIGNMENT = {'Ours': .14, 'MetaML-Pro': -.6, 'NeuraLUT-Assemble': -.46,
                    'DSP-Prune': -.7, 'SymbolNet': -.6, 'TreeLUT': -.27,
                    'AmigoLUT-NeuraLUT': .67, 'LogicNets': .44, 'NeuraLUT': .2,
                    'PolyLUT': .46, 'PolyLUT-Add': .27, 'QKeras': -.53}
PENTAGONS = {'DSP-Prune', 'QKeras', 'MetaML-Pro', 'SymbolNet'}

# Entries are (LUT count, accuracy in percent), from Table 2.
DATA = {
    'OpenML': {
        'DWN': [(6302,76.3)], 'MetaML-Pro': [(13042,76.1)],
        'NeuraLUT-Assemble': [(1780,76)], 'DSP-Prune': [(5504,76.3)],
        'SymbolNet': [(177,71)], 'TreeLUT': [(2234,75.6)], 'QKeras': [(63251,76.2)],
        'Ours': [(366,73.2),(1390,74.9),(2298,75.6),(5991,76.6),(10182,76.9)]},
    'CERNBox': {
        'NeuraLUT-Assemble': [(8539,75),(8535,75)], 'NeuraLUT': [(92357,75)],
        'PolyLUT': [(246071,75.1)], 'PolyLUT-Add': [(36484,75)],
        'ReducedLUT': [(58409,74.9),(2786,72.5)], 'QKeras': [(39782,74.8),(9149,72.3)],
        'AmigoLUT-NeuraLUT': [(42742,74.4),(1243,72.9)], 'LogicNets': [(37931,71.8)],
        'Ours': [(623,72.4),(976,73.2),(3152,74.5),(5974,75.1),(10921,75.3)]}
}

@dataclass(frozen=True)
class Panel:
    name: str
    top: float
    bottom: float
    ref_lut: int
    ref_x: float
    decade_width: float
    ref_y: float  # ordinate of 72 percent
    percent_height: float
    tick_step: float
    major_interval: int

    def x(self, lut):
        return self.ref_x + self.decade_width * log10(lut / self.ref_lut)

    def y(self, accuracy):
        return self.ref_y - (accuracy - 72) * self.percent_height

PANELS = (Panel('OpenML',61.58,411.4,100,104.03,186.68,341.65,53.91,.5,2),
          Panel('CERNBox',508.4,858.2,1000,188.15,160.96,824.17,90.84,.2,1))

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): (f'{v:.5f}' if isinstance(v,float)
                        else str(v)) for k,v in attrs.items()})

def group(parent, id):
    return element(parent, 'g', id=id)

# Optical spacing in canvas pixels. Each label remains one editable text node.
# Unlisted labels use the installed font's native advances.
LABEL_SPACING = {
    'Ours': ((0.38, 21.73, 37.34, 46.3), -0.44),
    'DWN': ((0.35, 20.43, 46.47), -1.23),
    'MetaML-Pro': ((0.38, 23.23, 38.76, 46.56, 62.02, 84.9, 100.04, 109.9, 127.99, 137.31), -0.64),
    'NeuraLUT-Assemble': ((0.25, 20.32, 35.56, 50.99, 60.52, 75.49, 91.24, 111.16, 127.99, 137.38, 155.81, 169.64, 183.57, 198.97, 221.99, 237.47, 243.56), -0.79),
    'DSP-Prune': ((-1.03, 18.83, 37.58, 55.89, 65.35, 83.46, 92.85, 108.19, 123.66), -1.3),
    'SymbolNet': ((0.07, 18.53, 32.5, 55.39, 70.99, 86.39, 93.0, 112.78, 128.19), 0.1),
    'TreeLUT': ((0.16, 17.02, 26.42, 41.74, 57.07, 72.77, 92.7), -0.73),
    'AmigoLUT-NeuraLUT': ((0.34, 18.6, 41.97, 47.95, 63.31, 78.83, 94.21, 114.19, 131.01, 140.42, 160.46, 175.86, 191.34, 200.53, 215.9, 231.63, 251.69), 0.86),
    'LogicNets': ((-0.01, 15.53, 31.06, 46.48, 52.47, 66.57, 86.51, 101.86, 109.52), 0.75),
    'NeuraLUT': ((0.35, 20.22, 35.52, 51.0, 60.52, 75.49, 91.39, 111.16), -0.24),
    'PolyLUT': ((0.53, 18.65, 33.98, 40.22, 53.96, 69.6, 89.7), 0.44),
    'PolyLUT-Add': ((0.52, 18.65, 33.98, 40.14, 53.96, 69.61, 89.71, 106.66, 115.9, 134.38, 149.82), 0.49),
    'QKeras': ((0.4, 21.93, 40.29, 55.63, 65.07, 80.26), -0.27),
    'ReducedLUT': ((0.55, 20.38, 35.76, 50.98, 66.45, 80.42, 95.82, 110.99, 126.83, 146.7), -0.5),
    'HLF JSC OpenML': ((-0.64, 30.19, 52.9, 64.9, 88.53, 107.87, 130.56, 142.56, 165.38, 197.61, 222.67, 245.64, 267.28, 303.19), -0.37),
    '72': ((-33.44, -16.48), -0.22),
    '74': ((-33.45, -17.1), -0.11),
    '76': ((-33.48, -16.69), 0.02),
    '10': ((-0.11, 16.19), 0.12),
    '2': ((-0.64,), -0.47),
    '3': ((-0.69,), -0.43),
    '4': ((-1.06,), -0.48),
    'HLF JSC CERNBox': ((-0.64, 30.19, 52.9, 64.9, 88.53, 107.87, 130.56, 142.56, 165.88, 192.23, 216.94, 242.09, 272.82, 299.83, 323.68), 0.72),
    '73': ((-33.4, -16.78), -0.19),
    '75': ((-33.53, -16.49), 0.01),
    '5': ((-0.59,), -0.54),
    'Accuracy (%)': ((0.02, 27.34, 47.99, 69.25, 92.14, 106.42, 128.99, 150.07, 162.07, 182.65, 196.71, 233.02), 0.09),
    'LUT': ((-78.44, -54.67, -24.89), -0.4),
}

# Slightly different proportions reproduce the print lettering with Linux fonts.
TEXT_SCALE = {
    ('titles', 42): (.92, 1.015), ('labels', 42): (.9565, 1.0037),
    ('labels', 28): (.9822, .9622), ('labels', 30): (.9734, .9946),
    ('labels', 21): (1.0265, .9675),
}

# Baseline compensation for the printed capitals and lowercase glyphs.
BASELINE_ADJUST = {
    ('labels', 28): {'O': -0.51, 'r': 0.28, 's': 0.13, 'W': -0.45, 'N': -0.46, 'a': 0.26, 'L': -0.47, '-': -0.51, 'P': -0.7, 'U': 0.13, 'T': -0.7, 'A': -0.36, 'S': -0.36, 'n': 0.39, 'i': 0.48, 'Q': -0.65, 'K': -0.45, 'R': -0.93},
    ('titles', 42): {'F': -0.14, 'J': 0.13, 'S': 0.14, 'O': 0.13, 'p': -0.63, 'e': 0.14, 'n': -0.52, 'M': -1.0, 'N': 0.15, 'o': -0.36, 'x': -0.55},
    ('labels', 30): {'2': -0.25, '4': -0.14, '1': 0.36, '0': -0.36, '5': -0.23},
    ('labels', 42): {'U': 0.66, 'T': -1.08, 'A': -0.76, 'r': 0.13, 'a': 0.22, 'y': -0.27, '(': 0.14, '%': 0.31, ')': 0.13},
}

def label(parent, x, y, value, size, font='labels', **attrs):
    value = str(value)
    offsets, dy = LABEL_SPACING.get(value, ((0,), 0))
    sx, sy = TEXT_SCALE.get((font, size), (1, 1))
    transform = attrs.pop('transform', '')
    if value in LABEL_SPACING:
        attrs.pop('text_anchor', None)
    transform += f' translate({x:.3f} {y + dy:.3f}) scale({sx} {sy})'
    positions = ' '.join(f'{dx/sx:.3f}' for dx in offsets)
    adjust = BASELINE_ADJUST.get((font, size), {})
    baselines = ' '.join(f'{adjust.get(c, 0)/sy:.3f}' for c in value)
    element(parent, 'text', x=positions, y=baselines, transform=transform.strip(),
            font_family=FONTS[font], font_size=size, **attrs).text = value


def line(parent, x1, y1, x2, y2, width, color='#000000'):
    element(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width)

def symbol(parent, method, x, y, legend=False):
    color = PALETTE[method]
    r = LAYOUT['radius']
    # The print figure's legend glyphs are slightly compressed vertically.
    g = element(parent,'g', transform=f'translate({x:.4f} {y:.4f}) scale(1 {0.96 if legend else 1})')
    if method == 'Ours':
        for sign in (1,-1):
            line(g,-10.25,-10.25*sign,10.25,10.25*sign,5.6,color)
    elif method in PENTAGONS:
        pts = [(r*sin(i*2*pi/5), -r*cos(i*2*pi/5)) for i in range(5)]
        element(g,'polygon',points=' '.join(f'{x:.3f},{y:.3f}' for x,y in pts),fill=color)
    else:
        element(g,'circle',cx=0,cy=0,r=r,fill=color)

def axes(parent,p):
    a = group(parent,p.name+'-axes')
    l,r = LAYOUT['left'], LAYOUT['right']
    element(a,'rect',x=l,y=p.top,width=r-l,height=p.bottom-p.top,fill='none',
            stroke='#000000',stroke_width=LAYOUT['frame_width'])
    xmin = log10(p.ref_lut)+(l-p.ref_x)/p.decade_width
    xmax = log10(p.ref_lut)+(r-p.ref_x)/p.decade_width
    for power in range(floor(xmin),ceil(xmax)):
        for digit in range(1,10):
            x = p.x(digit * 10**power)
            if not l-.01 <= x <= r: continue
            major = digit == 1
            length = LAYOUT['major_tick' if major else 'minor_tick']
            for edge, direction in [(p.top,1),(p.bottom,-1)]:
                line(a,x,edge,x,edge+direction*length,1.15 if major else .78)
            if major:
                base = p.bottom+30.1
                label(a,x-22.5,base,'10',30)
                label(a,x+11,base-11.0,power,21)
    ymin = 72+(p.ref_y-p.bottom)/p.percent_height
    ymax = 72+(p.ref_y-p.top)/p.percent_height
    for j in range(ceil(ymin/p.tick_step),floor(ymax/p.tick_step)+1):
        value = j*p.tick_step
        y = p.y(value)
        major = abs(value/p.major_interval-round(value/p.major_interval))<1e-6
        length = LAYOUT['major_tick' if major else 'minor_tick']
        for edge,direction in [(l,1),(r,-1)]:
            line(a,edge,y,edge+direction*length,y,1.15 if major else .78)
        if major:
            label(a,l-4.7,y+10.85,int(value),30,text_anchor='end')

def draw_panel(root,p):
    panel = group(root,'panel-'+p.name)
    label(panel,103,p.top-10.1,'HLF JSC '+p.name,42,'titles')
    axes(panel,p)
    data = group(panel,p.name+'-points')
    for method,points in DATA[p.name].items():
        g = group(data,p.name+'-'+method)
        for lut,accuracy in points:
            symbol(g,method,p.x(lut),p.y(accuracy))

def main():
    w,h = LAYOUT['width'],LAYOUT['height']
    root = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                      viewBox=f'0 0 {w} {h}')
    element(root,'title').text = 'Accuracy versus LUT consumption for the HLF JSC models'
    element(root,'rect',width=w,height=h,fill=PALETTE['paper'])
    for panel in PANELS: draw_panel(root,panel)
    labels = group(root,'axis-labels')
    label(labels,0,0,'Accuracy (%)',42,transform='translate(51.2 292) rotate(-90)')
    label(labels,646,931,'LUT',42,text_anchor='end')
    legend = group(root,'methods-legend')
    for i,method in enumerate(k for k in PALETTE if k!='paper'):
        y = LAYOUT['legend_y']+i*LAYOUT['legend_step']
        row = group(legend,'legend-'+method)
        marker_y = y + LEGEND_ALIGNMENT.get(method, 0)
        symbol(row, method, LAYOUT['legend_x'], marker_y, True)
        label(row,698.7,y+9.8,method,28)
    ET.indent(root,space='  ')
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',
                               xml_declaration=True)

if __name__=='__main__':
    main()
