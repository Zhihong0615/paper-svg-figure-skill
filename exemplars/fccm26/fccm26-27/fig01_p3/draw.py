"""Editable kernel, layer and chip architecture illustration. Run with Python 3."""
import math
import xml.etree.ElementTree as ET
from pathlib import Path

PALETTE = {
    'white': '#ffffff', 'ink': '#000000', 'text': '#333333',
    'outline': '#838383', 'guide': '#666666', 'callout': '#696969',
    'gray': '#f5f5f5', 'gold': '#d5b556', 'cream': '#fff1cc',
    'orange': '#ffe6cc', 'orange_line': '#ddaa2b', 'blue': '#d9e7fb',
    'blue_line': '#6b8ebe', 'pink': '#f7cdcc', 'red': '#b8534f',
    'lilac': '#e1d5e7', 'purple': '#9573a6', 'sky': '#d6e8f6',
    'cyan': '#b0e3e6', 'teal': '#3e9ba1', 'wire': '#330000',
}
FONTS = {'serif': 'Nimbus Roman', 'math': 'Liberation Serif'}
LAYOUT = {
    'canvas': (2244, 672),
    'kernel': (21.6, 52.5, 685.5, 597.8, 89.6),
    'layer': (836.2, 161.6, 542, 372.4, 55.9),
    'chip': (1540.5, 190, 681.4, 361.9, 54.3),
    'tile_columns': (878.1, 1005.5, 1133.1, 1260.6),
    'tile_rows': (205.7, 319.3, 433.0),
    'matrix_pitch': 47.85, 'cell_size': 41.45,
}


def node(parent, tag, **attrs):
    if tag == 'use':
        attrs['{http://www.w3.org/1999/xlink}href'] = attrs['href']
    return ET.SubElement(parent, tag, {
        k.replace('_', '-'): PALETTE.get(v, str(v)) for k, v in attrs.items()
    })


def group(parent, name):
    return node(parent, 'g', id=name)


def box(g, x, y, w, h, fill, stroke='none', sw=1, radius=0):
    return node(g, 'rect', x=x, y=y, width=w, height=h, rx=radius,
                fill=fill, stroke=stroke, stroke_width=sw)


def path(g, d, color, width, **attrs):
    return node(g, 'path', d=d, stroke=color, stroke_width=width, fill='none', **attrs)


def label(g, x, y, value, size, *, italic=False, bold=False, color='ink',
          anchor='middle', **attrs):
    if italic:
        previous = attrs.get('transform', '')
        attrs['transform'] = f'{previous} translate({x} {y}) scale(1.11 1) translate({-x} {-y})'.strip()
    el = node(g, 'text', x=x, y=y, font_family=FONTS['math' if italic else 'serif'],
              font_size=size, font_style='italic' if italic else 'normal',
              font_weight='bold' if bold else 'normal', text_anchor=anchor, fill=color, **attrs)
    el.text = value
    return el


def arrowhead(g, x, y, angle, color, length, half_width, notch=0):
    d = f'M0 0 L{-length} {-half_width} L{-length + notch} 0 L{-length} {half_width} Z'
    node(g, 'path', d=d, fill=color, transform=f'translate({x} {y}) rotate({angle})')


def arrow(g, points, color, width, length=15, half_width=7.5, notch=4):
    x, y = points[-1]
    dx, dy = x-points[-2][0], y-points[-2][1]
    angle = math.atan2(dy, dx)
    base = length - notch - .5
    shaft = points[:-1] + [(x-base*math.cos(angle), y-base*math.sin(angle))]
    path(g, 'M'+' L'.join(f'{a} {b}' for a,b in shaft), color, width)
    arrowhead(g, x, y, math.degrees(angle), color, length, half_width, notch)


def frame(g, key, title, tx, ty):
    x, y, w, h, r = LAYOUT[key]
    d = (f'M{x+r} {y} h{w-2*r} a{r} {r} 0 0 1 {r} {r} v{h-2*r} '
         f'a{r} {r} 0 0 1 {-r} {r} h{-w+2*r} a{r} {r} 0 0 1 {-r} {-r} '
         f'v{-h+2*r} a{r} {r} 0 0 1 {r} {-r} Z')
    path(g, d, 'ink', 3.2, stroke_dasharray='25.5 25.5')
    label(g, tx, ty, title, 28.35, bold=True)


def tensor_label(g, x, baseline, direction, index):
    """Typeset the stacked input/output subscript and stream superscript."""
    label(g, x-1.5, baseline, 'f', 35.8, italic=True, anchor='start')
    label(g, x+19.4, baseline-17, f'({index})', 25.3, anchor='start')
    label(g, x+14, baseline+10, direction, 25, italic=True, anchor='start')


def grid(g, x, y, rows, cols, pitch, size, style):
    for row in range(rows):
        for col in range(cols):
            fill, stroke = style(row, col)
            box(g, x+col*pitch, y+row*pitch, size, size, fill, stroke, .94)


def inset_tile(g, name, bounds, colors, axes, cells):
    panel = group(g, name)
    x,y,w,h = bounds
    box(panel, x,y,w,h,*colors,2.4,min(w,h)*.15)
    top, side, tx, ty, sx, sy = axes
    label(panel, tx, ty, top, 28.7, italic=True, letter_spacing=1.0)
    label(panel, sx, sy, side, 28.7, italic=True, letter_spacing=1.0,
          transform=f'rotate(-90 {sx} {sy})')
    cx,cy,rows = cells
    grid(panel, cx,cy,rows,4,19.93,16.0,lambda r,c: ('white','text'))


def matrix(g, name, x, y, rows, cols, style, entries):
    m = group(g, 'matrix-'+name.lower())
    pitch, size = LAYOUT['matrix_pitch'], LAYOUT['cell_size']
    grid(m, x,y,rows,cols,pitch,size,style)
    for row,col,value in entries:
        el = label(m,x+col*pitch+size/2,y+row*pitch+29,value[0],24.5,italic=True)
        node(el,'tspan',font_style='normal').text = value[1:]
    caption_dx = {'A': 4.6, 'B': 2.7, 'C': 1.0}[name]
    label(m,x+(size+(cols-1)*pitch)/2+caption_dx,y+(rows-1)*pitch+size+(32.6 if name == 'B' else 38),
          'Matrix '+name,34.5,italic=True,letter_spacing=1.0)


def kernel(root):
    g = group(root,'kernel-block')
    frame(g,'kernel','Kernel block',386,39)
    box(g,68.6,78.7,366.7,302.9,'none','guide',1.6)
    guide = group(g,'tile-expansion-guides')
    for start,end in [((426,93),(518,154)),((426,198),(518,154)),
                      ((87,371),(213,478)),((212,364),(233,454)),
                      ((427,289),(518,454)),((308,371),(518,454))]:
        path(guide,f'M{start[0]} {start[1]} L{end[0]} {end[1]}','guide',2.4,
             stroke_dasharray='2.3 7.2')
    for y,t in [(120,'Intrinsic tile'),(154,'multiply with'),(187,'aie::mmul')]:
        label(g,174 if y!=187 else 171,y,t,27.9)
    inset_tile(g,'input-b-tile',(290.5,86.3,135.7,117.2),('cream','gold'),
               ('NTile','KTile',371,113,319.5,150),(333.5,119.5,4))
    inset_tile(g,'input-a-tile',(82.6,279.3,130.4,92.7),('blue','blue_line'),
               ('KTile','MTile',166,308,112.6,325),(126.1,320.4,2))
    inset_tile(g,'accumulator-tile',(296.3,277.7,129.8,92.7),('pink','red'),
               ('NTile','MTile',382,303,325.4,323),(341.2,310.3,2))
    for i in range(3):
        node(g,'circle',cx=364.5,cy=211.8+i*12,r=4.1,fill='gold')
        node(g,'circle',cx=221.4+i*13.2,cy=326.4,r=4.2,fill='blue_line')
    equation = group(g, 'tile-multiply-equation')
    for x, y, value, size, italic in [
        (89,234.4,'C',25,True), (106,238.2,'00',18,False),
        (124,235,'+',27,False), (150,235,'=',27,False),
        (175.5,234.4,'A',25,True), (192,238.2,'0',18,False),
        (203,234.4,'(',24,False), (210,234.4,'t',25,True), (220,234.4,')',24,False),
        (232,235,'·',25,False), (246.5,234.4,'B',25,True), (263,238.2,'0',18,False),
        (274.5,234.4,'(',24,False), (282,234.4,'t',25,True), (291,234.4,')',24,False),
    ]:
        label(equation,x,y,value,size,italic=italic,anchor='start')
    label(g,272,264,'t → K',25,italic=True)
    plain = ('white','text')
    matrix(g,'A',212.9,454.5,3,5,lambda r,c:
           [('blue','blue_line'),('lilac','purple'),plain][r],[(0,0,'A0'),(1,0,'A1')])
    matrix(g,'B',518.5,132.5,5,3,lambda r,c:
           [('cream','gold'),('orange','orange_line'),plain][c],[(0,0,'B0'),(0,1,'B1')])
    matrix(g,'C',518.5,454.0,3,3,lambda r,c:
           ('pink','red') if r<2 and c<2 else plain,
           [(r,c,f'C{r}{c}') for r in range(2) for c in range(2)])
    label(g,177,536,'M',34.5,italic=True)
    for x,y,d in [(311,439,'in'),(462,265,'in'),(570,115,'out')]:
        tensor_label(g,x,y,d,1)


def stipple(defs, name, bounds, origin, pitch=8.77):
    # Define a reusable dot field in local coordinates to retain fractional pitch.
    # Both highlighted tiles clip the same lattice to their rounded outline.
    x0, y0, w, h, r = bounds
    x, y = origin
    clip=node(defs,'clipPath',id=name+'-clip')
    box(clip,x0,y0,w,h,'white',radius=r)
    field=node(defs,'g',id=name,clip_path=f'url(#{name}-clip)')
    for row in range(math.ceil(h/pitch)+1):
        for col in range(math.ceil(w/pitch)+1):
            node(field,'circle',cx=x+col*pitch,cy=y+row*pitch,r=3.9,fill='url(#dot-shading)')


def layer(root):
    g = group(root,'layer-block')
    frame(g,'layer','Layer block',1130,140)
    for c,x in enumerate(LAYOUT['tile_columns']):
        col = group(g,f'layer-column-{c+1}')
        bus = x-20.5
        path(col,f'M{bus} 561 V261.1','blue_line',3.2)
        for r,y in enumerate(LAYOUT['tile_rows']):
            if c<3:
                arrow(col,[(x+70.6,y),(x+70.6,y-22.6),(x+150.9,y-22.6),
                           (x+150.9,y-.1)],'gold',3.2)
            port = (261.1,372.9,477.0)[r]
            arrow(col,[(bus-1.6,port),(x-.4,port)],'blue_line',3.2)
            selected = c==0 and r==0
            box(col,x,y + (0.4 if selected else 0),95.7,79.6,'gray',
                'ink' if selected else 'outline',.95,12)
            if selected:
                node(col,'use',href='#tile-dots')
                box(col,x+6,y+26,84,28,'gray')
            label(col,x+47.6,y+48.0,'AIE tile',23.6,color='text')
            if c==3:
                out_y = (247,360.8,474.6)[r]
                arrow(col,[(x+95.7,out_y),(1407.8,out_y)],'red',3.2)
                tensor_label(col,1423,out_y+9,'out',r+1)
        start = [816,946.5,1075,1203.5][c]
        baseline = (612.6, 614.0, 613.0, 613.0)[c]
        label(col,start,baseline,'M',34.5,italic=True,anchor='start')
        box(col,start+37.8,baseline-15,5.2,5.2,'ink')
        tensor_label(col,start+48.5,baseline-6.8,'in',c+1)


def chip(root):
    g = group(root,'aie-ml-chip')
    frame(g,'chip','AIE-ML Chip',1891.5,170)
    a = group(g,'aie-array')
    box(a,1599.5,205.1,558.1,239,'gray','outline',.95)
    label(a,1890,242,'AIE array',28.7)
    graphs = [(1607.5,261.2,95.7,'cream','ink',14),
              (1726.9,287.9,189.6,'pink','red',23),
              (1942.1,326.3,91.6,'sky','purple',14),
              (2057.5,219.4,92.1,'orange','orange_line',14)]
    for i,(x,y,w,color,stroke,radius) in enumerate(graphs,1):
        panel=group(a,f'graph-{i}')
        box(panel,x,y,w,436.5-y,color,stroke,.95,radius)
        baseline=(436.5+y)/2+7.9
        if i==1:
            node(panel,'use',href='#graph-dots')
            box(panel,x+5,baseline-20,w-10,25,'cream')
        label(panel,x+w/2,baseline,f'Graph {i}',22.4,color='text' if i==1 else 'ink')
    mem=group(g,'memory-tiles')
    box(mem,1559.5,470.5,645.7,39.9,'gray','outline',1)
    for x1,x2,y in [(1615.4,1630.1,461.2),(1740.9,1755.1,460.5),
                     (1958.5,1972.7,460.5),(2065.2,2079.4,460.5)]:
        arrow(mem,[(x1,477.7),(x1,y),(x2,y),(x2,436.5)],'wire',2.3,13,6.3,3)
    for x1,x2 in [(1681,1703.1),(1887.7,1909.7),(2006.2,2028.2),(2124,2146)]:
        arrow(mem,[(x1,436.5),(x1,454.1),(x2,454.1),(x2,478)],'wire',2.3,13,6.3,3)
    for i,x in enumerate([1568.5,1675.7,1783.5,1890.5,1997.9,2104.5]):
        box(mem,x,477.6-(i==5)*.7,91.9,24,'cyan','teal',1)
    label(mem,1890,534,'Memory tiles',28.7)
    plio=group(g,'plio')
    for x,y in [(1613.6,502),(2149.2,510.6)]:
        path(plio,f'M{x} {y} V582','purple',5.6)
    path(plio,'M1559.5 582 H2205.2','purple',5.6)
    label(plio,1884,615.6,'PLIO',31,italic=True,letter_spacing=1)


def main():
    ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),
                    height=str(h),viewBox=f'0 0 {w} {h}')
    defs=node(root,'defs')
    grad=node(defs,'radialGradient',id='dot-shading')
    for offset,opacity in [(0,1),(.38,.90),(.75,.37),(1,0)]:
        node(grad,'stop',offset=offset,stop_color='#b5b5b5',stop_opacity=opacity)
    stipple(defs, 'tile-dots', (878.1, 206.1, 95.7, 79.6, 12), (884.6, 213.65))
    stipple(defs, 'graph-dots', (1607.5, 261.2, 95.7, 175.3, 14), (1612.8, 266.2))
    box(root,0,0,w,h,'white')
    kernel(root)
    layer(root)
    chip(root)
    arcs=group(root,'detail-callouts')
    for d,x,y,a in [('M699.6 103.2 C788 37 866 81 918 190',925.4,205.6,65),
                    ('M1369 187 C1384 149 1432 136 1491 135.2 S1604 164 1647 245',1655,260.6,62)]:
        path(arcs,d,'callout',4.8,stroke_dasharray='4.8 9.6')
        arrowhead(arcs,x,y,a,'callout',20,9.7)
    ET.indent(root)
    for span in root.iter('tspan'):
        span.tail = None
    Path('replica.svg').write_bytes(ET.tostring(root,encoding='utf-8',xml_declaration=True))


if __name__ == '__main__':
    main()
