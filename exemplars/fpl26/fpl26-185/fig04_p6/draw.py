"""Rebuild the two dot-product datapaths using independent, editable SVG objects."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'black': '#000000', 'white': '#ffffff', 'bus': '#efefef', 'unit': '#ededed',
    'blue': '#6ea8dc', 'blue_ink': '#3d85c6', 'red': '#ea9999', 'red_ink': '#cc0000',
    'green': '#93c47d', 'green_ink': '#6aa84e', 'gold': '#f0c231', 'gold_ink': '#bf9000',
    'teal': '#45818e', 'teal_ink': '#134e5b', 'purple': '#8e7cc3', 'purple_ink': '#674ea7',
}
FONTS = {'sans': 'Liberation Sans'}
LAYOUT = {'width': 1077, 'height': 622, 'stroke': 2.1, 'radius': 23.32,
          'arrow_length': 14, 'arrow_half_width': 5.2, 'label_size': 23.3}
# Lane positions refer to the fixed-point bank. The native bank uses the same pitch.
LANES = [
    (73.94,83.61), (117.04,116.41), (74,148.14), (117.05,180.9),
    (74.7,212.46), (117.04,245.92), (74,277.64), (117.05,310.41),
    (74,343.2), (117.03,375.97), (74.23,409.25), (116.57,442.74),
    (73.53,476.9), (116.57,509.69), (73.52,543.41), (116.56,576.19),
]
CROSS_CENTERS = [(74.2,84.6),(117.3,116.4),(74.1,148.2),(117.2,181.2),
                 (74.7,212.5),(117.2,246.1),(74.1,278.1),(117.6,310.3),
                 (74.2,343.2),(116.9,376.4),(74.3,409.3),(116.9,443),
                 (74.6,476.4),(116.8,510),(73.9,543.7),(116.9,576.1)]
WIRE_Y = [83.44,116.34,147.91,180.8,212.95,245.8,277.44,311.95,342.95,
          375.86,409.74,442.66,476.68,509.62,543.22,576.16]
SHIFT_OUTPUT_Y = [84.32,117.26,148.91,181.68,213.74,244.74,278.44,312.74,
                  343.95,376.05,408.14,445.74,476.59,508.66,540.72,578.38]
BANKS = {'fixed': ['blue']*8+['red']*2+['green']+['gold']*5,
         'native': ['red']*10+['teal']*2+['purple']*4}
# x, y, width, height, fill
REDUCTIONS = {
    'fixed': [(193.3,69.9,45.6,249.2,'blue'),(192.2,334.2,45.8,82.6,'mix-fixed'),
              (192.2,432,45.7,158.1,'gold')],
    'native': [(770.4,70.6,45.8,254.9,'red'),(769.3,336.2,45.7,123.3,'mix-native'),
               (769.3,467.6,45.7,123.5,'purple')],
}


def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def group(parent, name):
    return el(parent, 'g', id=name)


def fill(key):
    return PALETTE.get(key, f'url(#{key})')


def outline(color):
    return dict(fill=fill(color), stroke=PALETTE['black'], stroke_width=LAYOUT['stroke'],
                stroke_linejoin='round')


def box(parent,x,y,w,h,color):
    return el(parent,'rect',x=x,y=y,width=w,height=h,**outline(color))


def points(vertices):
    return ' '.join(f'{x:.3f},{y:.3f}' for x,y in vertices)


def wire(parent, vertices, color='black', arrow=True, width=None):
    """Draw an orthogonal or slightly sloped signal path, with a solid triangular tip."""
    vertices = list(vertices)
    ink = fill(color)
    if arrow:
        (a,b),(x,y) = vertices[-2:]
        length = hypot(x-a,y-b)
        dx,dy = (x-a)/length,(y-b)/length
        u,v = x-LAYOUT['arrow_length']*dx,y-LAYOUT['arrow_length']*dy
        w = LAYOUT['arrow_half_width']
        el(parent,'polygon',points=points([(x,y),(u-w*dy,v+w*dx),(u+w*dy,v-w*dx)]),fill=ink)
        vertices[-1] = (u+dx,v+dy)
    el(parent,'polyline',points=points(vertices),fill='none',stroke=ink,
       stroke_width=width or LAYOUT['stroke'],stroke_linejoin='round')


def label(parent, x, y, value, size=None, color='black', bold=False, vertical=False):
    t = el(parent,'text',x=x,y=y,text_anchor='middle',font_family=FONTS['sans'],
           font_size=size or LAYOUT['label_size'],fill=fill(color),
           font_weight='bold' if bold else 'normal')
    if vertical:
        t.set('transform',f'rotate(-90 {x} {y})')
    t.text=value


def operator(parent,x,y,multiply=False):
    g=el(parent,'g',transform=f'translate({x} {y}) rotate({45 if multiply else 0})')
    for w,h in [(36.3,7.3),(7.3,34.9)]:
        el(g,'rect',x=-w/2,y=-h/2,width=w,height=h,rx=1,fill=fill('black'))


def bank(parent, mode):
    native = mode=='native'
    ox,oy = (504,.8) if native else (0,0)
    for i,((cx,cy),color) in enumerate(zip(LANES,BANKS[mode])):
        lane = group(parent,f'{mode}-multiplier-{i+1}')
        x,y = cx+ox,cy+oy
        sy = WIRE_Y[i]+oy
        tip = (697.6 if native else (193.4 if i<8 else 192.4))
        slope = -.008 if i%2 and i!=7 else 0
        wire(lane,[(x,sy+slope*(cx-151)),(tip,sy+slope*(tip-ox-151))],color+'_ink')
        if native:
            ex=REDUCTIONS[mode][0 if i<10 else 1 if i<12 else 2][0]
            wire(lane,[(734,SHIFT_OUTPUT_Y[i]),(ex+.4,SHIFT_OUTPUT_Y[i])],color+'_ink')
        el(lane,'circle',cx=x,cy=y,r=22.83 if i in (4,10) else LAYOUT['radius'],**outline(color))
        gx,gy = CROSS_CENTERS[i]
        operator(lane,gx+ox,gy+(.6 if native else 0),True)


def reduction(parent,mode):
    for j,(x,y,w,h,c) in enumerate(REDUCTIONS[mode]):
        g=group(parent,f'{mode}-reduction-{j+1}')
        box(g,x,y,w,h,c)
        operator(g,x+w/2,y+h/2-(.8 if mode=='fixed' and j==2 else 0))


def routing(parent, native):
    x,y=(985.2,281.5) if native else (408.2,280.4)
    mid=y+95
    top=198.1 if native else 194.3
    low=529.2 if native else 511
    bend=x-35.2
    first=871 if native else 293.8
    second=first+36.5
    start=815 if native else 237.9
    wire(parent,[(start,top),(bend,top),(bend,y+13.7),(x-1,y+13.7)])
    wire(parent,[(first,top),(first,mid-22.2)])
    wire(parent,[(second,mid),(second,low-22.2)])
    if native:
        wire(parent,[(start,398),(825,398),(825,mid),(first-23.7,mid)])
    else:
        wire(parent,[(start,mid),(first-23.7,mid)])
    wire(parent,[(first,mid),(x,mid)])
    wire(parent,[(start,low),(second-23.7,low)])
    wire(parent,[(second,low),(bend,low),(bend,y+175.5),(x-2,y+175.5)])
    for cx,cy in [(first,mid+.75),(second,low)]:
        el(parent,'ellipse',cx=cx,cy=cy,rx=23.4,ry=22.4,**outline('unit'))
        operator(parent,cx,cy)
    el(parent,'polygon',points=points([(x,y),(x+36.1,y+38),(x+36.1,y+152),(x,y+189.7)]),**outline('unit'))
    wire(parent,[(x+36.1,mid),(x+71.4,mid)])


def annotations(parent, native):
    if native:
        counts=[(642.4,74.6,'16','red',644,84),(656.2,403.8,'14','teal',641,410),(651,472,'4','purple',642,477)]
        widths=[(545.8,234.2,'10 x 8x8','red'),(541.8,411.8,'2x 4x4','teal'),(543,530.8,'4x 2x2','purple')]
        modes=[(922.7,162.4,'MXFP8','dot-8'),(937.2,340.8,'MXFP6','dot-12'),(973,551.7,'MXFP4','dot-16')]
    else:
        counts=[(134.2,73,'20','blue',140,83),(152.4,335.6,'16','red',137,343),
                (152.2,402.8,'14','green',137,409),(152.2,470.8,'10','gold',138,476)]
        widths=[(41,194.4,'8 x 10x10','blue'),(40.8,322.6,'2 x 8x8','red'),
                (39.8,407.4,'7x7','green'),(39,511,'5x 5x5','gold')]
        modes=[(352,159,'E3M2','dot-8'),(364,340,'E2M3','dot-11'),(389,533,'E2M1','dot-16')]
    for x,y,s,c,sx,sy in counts:
        label(parent,x,y,s,26.5 if s=='20' else 25.6,c+'_ink',True)
        wire(parent,[(sx-3.5,sy+5),(sx+3.5,sy-5)],c+'_ink',False,1)
    for x,y,s,c in widths:
        label(parent,x,y,s,26.1,c+'_ink',True,True)
    for x,y,mode,dot in modes:
        label(parent,x,y,mode)
        label(parent,x,y+28,dot)


def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    defs=el(svg,'defs')
    for mode,end in [('fixed','green'),('native','teal')]:
        grad=el(defs,'linearGradient',id=f'mix-{mode}',x1='0%',x2='0%',y1='0%',y2='100%')
        for offset,color in [('0%','red'),('100%',end)]:
            el(grad,'stop',offset=offset,stop_color=fill(color))
    el(svg,'rect',width=w,height=h,fill=fill('white'))
    for mode in BANKS:
        native=mode=='native'
        g=group(svg,mode+'-dot-product')
        bank(group(g,mode+'-lanes'),mode)
        if native:
            shifts=group(g,'exponent-alignment')
            box(shifts,697.9,70.1,36.4,527,'bus')
            label(shifts,725,333.8,'Align Barrel Shifters',26.1,'black',True,True)
            label(shifts,573,37,'Element Exp.')
            wire(shifts,[(654,29.2),(715.6,29.9),(715.6,70.5)])
        routing(group(g,mode+'-output-selection'),native)
        reduction(g,mode)
        annotations(group(g,mode+'-labels'),native)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
