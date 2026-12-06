"""Draw the NL-DPE architecture and ACAM lookup example using editable SVG."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'white': '#ffffff', 'black': '#000000', 'edge': '#042433', 'blue': '#2b73d2',
    'panel': '#eaf0fb', 'array': '#d6eae8', 'buffer': '#d9d9d9',
    'unit': '#fbe3d6', 'active': '#91d050', 'inactive': '#585858',
    'fail': '#ff0000', 'bus': '#6d95bf', 'input': '#0089ba', 'down': '#689a59',
    'callout': '#f05b10', 'detail': '#156082', 'match': '#008e7a',
    'output': '#8ed973', 'symbol': '#c1e5f5',
}
FONTS = {'sans': 'Liberation Sans', 'serif': 'Liberation Serif'}
LAYOUT = {
    'canvas': (1055, 554), 'processor': (22, 105.7, 326.7, 426.8),
    'array': (386.3, 239.5, 413.7, 212.6), 'matching': (844.7, 234.5, 112.8, 221.8),
    'columns': (460.8, 600.25, 739.25), 'inputs': (452.25, 594.15, 734.6),
    'row_top': (286.2, 343.2, 399.4),
}
# Center, top edge, label and active-path flag for each node.
NODES = {
    'root': (640.6, 22.2, 'V2 ≤5.95', True),
    'split-v1': (560.7, 84.8, 'V1 >1.75', True), 'leaf-one': (717.6, 84.8, 'Y=1', False),
    'split-low': (525.3, 137.5, 'V0 <0.2', False), 'split-high': (727.7, 137, 'V0 > 4.1', True),
    'leaf-a': (436.6, 196.2, 'Y=2.1', False), 'leaf-b': (560.7, 196.2, 'Y=0.3', False),
    'leaf-c': (685.2, 195.2, 'Y=1.2', True), 'leaf-d': (810.7, 196.2, 'Y=1.4', False),
}
BRANCHES = [('root','leaf-one',68.6,False), ('root','split-v1',68.6,True),
            ('split-v1','split-low',126.4,False), ('split-v1','split-high',126.2,True),
            ('split-low','leaf-a',182,False), ('split-low','leaf-b',182,False),
            ('split-high','leaf-c',181.6,True), ('split-high','leaf-d',181.6,True)]
ROWS = [('> 4.1','≤1.75','≤5.95','Y=1.2'), ('X','>1.75','≤2.5','Y=2.3'), ('X','>1.75','X','Y=0')]
INPUTS = ('V0=7.45','V1=0.45','V2=3.25')


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, 'g', id=name, **attrs)


def color(name):
    return PALETTE.get(name, name)


def box(parent, x, y, w, h, fill, stroke='none', sw=0, **attrs):
    return element(parent,'rect', x=x,y=y,width=w,height=h,fill=color(fill),
                   stroke=color(stroke),stroke_width=sw, **attrs)


def path(parent, d, fill='none', stroke='none', sw=0, **attrs):
    return element(parent,'path',d=d,fill=color(fill),stroke=color(stroke),stroke_width=sw,**attrs)


def label(parent, x, y, value, size=25.5, bold=False, family='sans', rotate=False, stretch=1):
    transform = f'translate({x} {y})'
    if rotate:
        transform += ' rotate(-90)'
    if stretch != 1:
        transform += f' scale({stretch} 1)'
    attrs = {'transform': transform}
    el = element(parent, 'text', x=0, y=0, text_anchor='middle',font_family=FONTS[family],
                 font_size=size,font_weight='bold' if bold else 'normal', **attrs)
    # The tree predicates and inclusive bounds use a wider mathematical operator.
    operator = next((op for op in ('≤', '<', '>') if op in value), None)
    if operator and ('V' in value or operator == '≤'):
        before, after = value.split(operator)
        el.text = before
        sign = element(el, 'tspan', font_family='DejaVu Serif')
        sign.text = operator
        sign.tail = after
    else:
        el.text = value


def architecture(svg):
    g = group(svg,'nl-dpe')
    box(g,*LAYOUT['processor'],'panel','edge',2.15)
    label(g,130.45,138,'NL-DPE Block',30.5,True,stretch=.981)
    box(g,28,149.8,46.7,186.6,'buffer','blue',2.1)
    label(g,60,242.7,'Input Buffer',25.5,True,rotate=True)
    for x in (151.5,198.7,268.8):
        path(g,f'M{x} 273 V355',stroke='bus',sw=5.8)
    box(g,134.4,168.3,156.5,104.6,'array','blue',2.1)
    label(g,212.25,230,'Crossbar',25.5,True)
    box(g,126,286.4,181,49,'buffer','blue',2.1)
    label(g,216.2,319.1,'Accumulation',25.5,True,stretch=1.009)
    path(g,'M92.7 217.8 H115.8 V209.6 L132.2 226.2 115.8 242.9 V234.5 H92.7 Z','input')
    for y,t in [(193.6,'V'),(307.4,'I')]:
        label(g,104.5 if t=='V' else 100,y,t,30,True,'serif',stretch=.86)
    bank=group(g,'acam-bank')
    box(bank,121.8,344.1,184.8,92.6,'none','callout',3.25,stroke_dasharray='13 9.5')
    for i,x in enumerate((151.5,198.3,270.9)):
        box(bank,x-16,353.6,32,78.4,'unit','edge',3.25)
        label(bank,x+7.8,392.6,'ACAM',22,True,rotate=True,stretch=.978)
        cx=(152,199,272.8)[i]
        path(bank,f'M{cx-5.4} 442.5 h10.8 v20.5 h5.4 l-10.8 10.9 -10.8 -10.9 h5.4 Z','down')
    label(bank,234,375.5,'···',20,True)
    box(g,108.8,476.8,204.7,46.7,'buffer','blue',2.1)
    label(g,211.2,509.1,'Output Buffer',25.5,True,stretch=1.009)
    path(svg,'M308 389 L372 343',stroke='detail',sw=3.25,stroke_dasharray='13 9.5')
    path(svg,'M378.9 338 L360.4 340.6 369.6 344.7 371.5 351.2 Z','detail')


def decision_tree(svg):
    g=group(svg,'decision-tree')
    for parent,child,y,active in BRANCHES:
        x0,y0,*_=NODES[parent]
        x1,y1,*_=NODES[child]
        col='active' if active else 'black'
        path(g,f'M{x0} {y0+30} V{y} H{x1} V{y1-6}',stroke=col,sw=3.15 if active else 2.15)
        spread=7.1 if parent!='root' else 4.6
        path(g,f'M{x1-spread} {y1-8.4} h{spread*2} L{x1} {y1+1} Z',col)
    for name,(x,y,t,active) in NODES.items():
        n=group(g,name)
        box(n,x-57.7,y,115.4,30.2,'white','active' if active else 'inactive',
            3.2 if active else 2.1, **({} if active else {'stroke_dasharray':'8.5 6.5'}))
        label(n,x,y+(24 if y>130 else 25),t)


def lookup(svg):
    g=group(svg,'acam-lookup')
    box(g,*LAYOUT['array'],'array','blue',2.1)
    box(g,*LAYOUT['matching'],'buffer','blue',2.1)
    label(g,514.4,268,'Analogue CAM Rows',stretch=.988)
    label(g,898.8,265.1,'Matching',22.5)
    for x,tx,t in zip(LAYOUT['inputs'],(463.2,609.4,742.5),INPUTS):
        path(g,f'M{x} 307 V501',stroke='blue',sw=3.15)
        path(g,f'M{x} 449 l-10.8 24.8 10.8 -8.4 10.8 8.4 Z','blue')
        label(g,tx-.3,519,t,stretch=.99)
    for i,(row,top,wire) in enumerate(zip(ROWS,LAYOUT['row_top'],(307,365.7,418.2))):
        r=group(g,f'comparison-row-{i+1}')
        path(r,f'M390.7 {wire} H846',stroke='match' if i==0 else 'fail',sw=3.15)
        for x,t in zip(LAYOUT['columns'],row):
            stroke='active' if i==0 else ('edge' if t=='X' else 'fail')
            if i==2 and t=='X' and x==LAYOUT['columns'][-1]:
                stroke='black'
            box(r,x-49.7,top,99.4,41.5,'white',stroke,3.75 if i==0 else (2.2 if stroke=='edge' else 3.2))
            label(r,x+.15,top+(30.8,30.7,29.8)[i]-(1 if t=='X' and i==1 else 0),t)
        mx=901.2 if i==0 else 900.4
        box(r,mx-48.6,top-.9,97.2,41.7,'white','active' if i==0 else 'fail',3.3)
        label(r,mx-.3,top+(29.3,29.6,29.6)[i],row[-1],stretch=.99)
        if i:
            mark=group(r,f'mismatch-{i}',transform=f'translate(823.1 {370.1 if i==1 else 420.4}) rotate(45)')
            path(mark,'M-13 -3.7 H-3.7 V-13 H3.7 V-3.7 H13 V3.7 H3.7 V13 H-3.7 V3.7 H-13 Z','symbol','fail',2)
        else:
            path(r,'M802.7 311.7 L809 308.1 820.5 317.8 845.8 299.6 850.1 302.4 820.2 324.5 Z','active','black',2.2)
    path(g,'M942.3 302.7 H992',stroke='output',sw=4.25)
    path(g,'M990.1 296.4 L1002.9 302.7 990.1 309.2 Z','output')
    label(g,998.2,337.1,'Digital')
    label(g,998.5,367.1,'output',stretch=1.019)


def main():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    box(svg,0,0,w,h,'white')
    architecture(svg)
    decision_tree(svg)
    lookup(svg)
    ET.indent(svg,space='  ')
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
