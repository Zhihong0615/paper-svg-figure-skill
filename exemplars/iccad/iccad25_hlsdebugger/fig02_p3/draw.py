"""Draw Figure 2 of HLSDebugger using editable native SVG geometry."""
from math import atan2, cos, sin
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'collection': '#ddedd6', 'generation': '#f9f0cc',
    'data': '#f0f0f0', 'operation': '#f8e0d1', 'outline': '#585858',
    'icon': '#1c274c', 'chatgpt': '#0ea982', 'ink': '#000000',
    'collection_title': '#3b7d22', 'generation_title': '#c04e15',
}
FONTS = {'body': 'Liberation Serif', 'heading': 'Lato', 'emphasis': 'Nimbus Roman', 'number': 'Liberation Sans'}
LAYOUT = {'size': (1963, 355), 'field': (20.4, 20, 1922, 314.5),
          'split_upper': 1198.4, 'split_lower': 769.5, 'split_y': 191.5,
          'body_size': 26.54, 'heading_size': 32, 'dash': '6.63 2.21'}
# Coordinates are left, top, width, height, corner radius, dash phase and palette key.
BOXES = {
    'benchmark': (34.99, 81.21, 400.7, 97.87, 16.3, -1.03, 'data'),
    'raw-code': (35.23, 206.99, 400.7, 87.24, 15.3, -2.63, 'data'),
    'deduplicate': (470.9, 80.3, 288.6, 97.74, 16.2, -1.2, 'operation'),
    'filter': (468.67, 207.9, 292.54, 84.56, 14.7, -3.5, 'operation'),
    'functional-code': (791.33, 81.23, 400.6, 96.94, 16.1, -1.2, 'data'),
    'language-model': (793.63, 202.61, 398.3, 89.6, 15.0, -3.29, 'collection'),
    'function-analysis': (1206.07, 85.07, 119.4, 96.9, 16.33, -0.87, 'operation'),
    'bug-insertion': (1346.57, 85.07, 171.33, 96.9, 16.4, -1.04, 'operation'),
    'debugging-strategy': (1537.97, 85.07, 167.2, 96.9, 16.24, -0.96, 'operation'),
    'output': (1712.96, 50.76, 219.97, 259.9, 37.2, -3.47, 'data'),
}
# Baseline anchors, independent of box padding because the icons vary in width.
LABELS = {
    'benchmark': [('Code in Test Benchmark',152,138)],
    'raw-code': [('Crawled Raw Code Base',155.8,269)],
    'deduplicate': [('Remove Similar Designs',478.8,135.2)],
    'filter': [('Filter Extractor',558.1,261.1)],
    'functional-code': [('Functional Level Code',912.1,134.1)],
    'language-model': [('ChatGPT-3.5',905.5,259.1)],
    'output': [('Bug Identification',1730.5,95.2),('Correction Data',1730.5,158.1)],
}
# Badge centre, text anchor and two (text, baseline, underline length) rows.
STEPS = {
    'function-analysis': (1267.4,59.4,1213.1,[('Function',130.1,101.7),('Analysis',161.4,96)]),
    'bug-insertion': (1433.9,59.4,1355.9,[('Bug Insertion',130.1,155.9),('Procedure',161.4,117.2)]),
    'debugging-strategy': (1626.9,59.9,1563.6,[('Debugging',131.4,128.9),('Strategy',163.1,95.9)]),
}


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return add(parent, 'g', id=name, **attrs)


def rect(parent, x, y, w, h, color, **attrs):
    return add(parent,'rect',x=x,y=y,width=w,height=h,fill=PALETTE[color],**attrs)


def label(parent, value, x, y, font='body', size=None, color='ink', **attrs):
    if font == 'heading':
        attrs['transform'] = f'translate({x} {y}) scale(1.1046 1.006)'
        x = y = 0
    node = add(parent,'text',x=x,y=y,font_family=FONTS[font],
               font_size=size or LAYOUT['body_size'], fill=PALETTE[color],**attrs)
    node.text = value


def stroke(parent, d, width, color='icon', **attrs):
    return add(parent,'path',d=d,fill='none',stroke=PALETTE[color],stroke_width=width,
               stroke_linejoin='round',stroke_linecap='round',**attrs)


def arrow(parent, start, end, width, length, spread):
    x,y = end
    angle = atan2(y-start[1], x-start[0])
    dx,dy = cos(angle),sin(angle)
    a,b = x-length*dx, y-length*dy
    stroke(parent, f'M{start[0]} {start[1]} L{x} {y} M{a-spread*dy} {b+spread*dx} '
           f'L{x} {y} L{a+spread*dy} {b-spread*dx}', width,'ink')


def code_icon(parent, x, y):
    g = group(parent,parent.get('id')+'-icon',transform=f'translate({x} {y})')
    stroke(g,'M77 26 C76 4 70 3 49 3 H31 C6 3 3 6 3 32 V53 '
           'C3 76 6 79 31 79 H51 C74 79 78 77 78 53 V41',5.8)
    stroke(g,'M27 30 Q19 38 19 41 T27 52 M45 23 L35 59 M53 30 Q61 38 61 41 T53 52',5.8)


def draw_icons(nodes):
    code_icon(nodes['benchmark'],57.4,87.4)
    code_icon(nodes['functional-code'],816.6,87.7)
    add(nodes['raw-code'],'path',id='github-mark',transform='translate(58.9 217.1) scale(.696 .707)',
        fill=PALETTE['ink'],d=GITHUB_PATH)
    stroke(nodes['filter'],'M500 228.6 H540.1 Q543 228.6 543 231 V238.9 L525.1 258 V266 '
           'L515 276 V258.4 L496.8 239 V232 Q496.8 228.6 500 228.6 Z',5.1,'ink')
    g = group(nodes['language-model'],'chatgpt-mark',transform='translate(812 211)')
    rect(g,0,0,72,72,'chatgpt')
    for angle in range(0,360,60):
        stroke(g,'M42.2 18.9 C37.8 10.3 25.4 12.8 25 21.8 V36.3 L35.9 42.6',
               2.75,'paper',transform=f'translate(0 -1.5) scale(1 1.042) rotate({angle} 35.9 36.25)')
    g = group(nodes['output'],'file-icon',transform='translate(1786 190)')
    stroke(g,'M3 17 Q4 3 19 2.7 H40 Q45 2.7 51 8.9 L72 29 Q77 34 77 40 V47 '
           'M76.8 62 Q76 77.3 59 77.3 H25 C5 77.3 2.8 75 2.8 55 V32.5 '
           'M43.5 4 V21 Q43.5 32.2 55 32.2 H73',5.8)
    stroke(g,'M20.8 47.6 L17.4 51.2 L21 55 M33.6 47.5 L28 62 M38.8 55 L42 58.4 L38.7 62',5.3)


def draw():
    w,h = LAYOUT['size']
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                     viewBox=f'0 0 {w} {h}')
    x,y,fw,fh = LAYOUT['field']
    fields = group(svg,'collection-fields')
    rect(fields,0,0,w,h,'paper')
    rect(fields,x,y,fw,fh,'generation')
    u,l,m = (LAYOUT[k] for k in ('split_upper','split_lower','split_y'))
    add(fields,'path',d=f'M{x} {y} H{u} V{m} H{l} V{y+fh} H{x} Z',fill=PALETTE['collection'])
    label(fields,'Unsupervised dataset collection',359.0,62.7,'heading',LAYOUT['heading_size'],'collection_title')
    label(fields,'Supervised dataset collection',1232.6,308.8,'heading',LAYOUT['heading_size'],'generation_title')
    nodes = {}
    for name,(x,y,w,h,r,phase,color) in BOXES.items():
        nodes[name] = g = group(svg,name)
        rect(g,x,y,w,h,color,rx=r,stroke=PALETTE['outline'],stroke_width=2.21,
             stroke_dasharray=LAYOUT['dash'], stroke_dashoffset=phase)
        for value,tx,ty in LABELS.get(name,[]):
            label(g,value,tx,ty)
    draw_icons(nodes)
    for i,(name,(cx,cy,tx,rows)) in enumerate(STEPS.items(),1):
        g = nodes[name]
        add(g,'circle',cx=cx,cy=cy,r=17.55,fill=PALETTE['ink'])
        label(g,str(i),cx,cy+7.6,'number',22,'generation',text_anchor='middle')
        for value,ty,uw in rows:
            label(g,value,tx+.2,ty-.15,'emphasis',26.66,font_weight='bold')
            rect(g,tx,ty+(2.65 if ty>155 else 1.9),uw,2.8,'ink')
    g = group(svg,'flow-connectors')
    for start,end in [((436.4,130),(465.7,125.4)),((436.4,261),(465.7,261)),
                      ((614.9,207.3),(614.9,180.1)),((760.6,125.5),(788.3,128.6)),
                      ((991.8,179.5),(991.8,200.1))]:
        arrow(g,start,end,3.2,11.3,5.7)
    for a,b in [(1326.8,1344.2),(1519,1536.6)]:
        arrow(g,(a,133.4),(b,133.4),2.1,8.5,5.2)
    for x,y in [(1265.3,226.6),(1431.1,229),(1626,229)]:
        arrow(g,(x,186.6),(x,y),2.1,9.4,5.2)
    arrow(g,(1194.5,229.5),(1710.9,231.2),2.1,9.1,5.4)
    label(g,'Multi-Step Prompting',1326.1,257.1)
    ET.indent(svg,space='  ')
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


# Standard GitHub mark in its original 98 by 96 coordinate system.
GITHUB_PATH = 'M48.854 0C21.839 0 0 22 0 49.217c0 21.756 13.993 40.172 33.405 46.69 2.427.49 3.316-1.059 3.316-2.362 0-1.141-.08-5.052-.08-9.127-13.59 2.934-16.42-5.867-16.42-5.867-2.184-5.704-5.42-7.17-5.42-7.17-4.448-3.015.324-3.015.324-3.015 4.934.326 7.523 5.052 7.523 5.052 4.367 7.496 11.404 5.378 14.235 4.074.404-3.178 1.699-5.378 3.074-6.6-10.839-1.141-22.243-5.378-22.243-24.283 0-5.378 1.94-9.778 5.014-13.2-.485-1.222-2.184-6.275.486-13.038 0 0 4.125-1.304 13.426 5.052a46.97 46.97 0 0 1 12.214-1.63c4.125 0 8.33.571 12.213 1.63 9.302-6.356 13.427-5.052 13.427-5.052 2.67 6.763.97 11.816.485 13.038 3.155 3.422 5.015 7.822 5.015 13.2 0 18.905-11.404 23.06-22.324 24.283 1.78 1.548 3.316 4.481 3.316 9.126 0 6.6-.08 11.897-.08 13.526 0 1.304.89 2.853 3.316 2.364 19.412-6.52 33.405-24.935 33.405-46.691C97.707 22 75.788 0 48.854 0z'


if __name__ == "__main__":
    draw()
