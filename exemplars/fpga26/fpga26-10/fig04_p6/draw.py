"""Rebuild Figure 4 as editable SVG. All coordinates are in source pixels."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", conditional="#008000",
               independent="#d42aff", dependent="#ff6600", block="#0000ff",
               annotation="#d40000")
FONTS = dict(family="DejaVu Sans", node=21.45, heading=27.22)
LAYOUT = dict(width=441, height=370, output_dx=253.44, divider_x=259.9,
              radius=21.80, stroke=4.13, head_depth=8.6, head_halfwidth=8.7)
# Each operation records its center, outline, glyph, and glyph baseline anchor.
OPERATIONS = [
    ("conditional", 115.18, 44.56, "conditional", "=", 115.6, 51.55),
    ("add", 115.23, 104.47, "ink", "+", 114.6, 111.67),
    ("independent", 43.94, 164.06, "independent", "=", 43.4, 171.45),
    ("dependent", 116.38, 164.06, "dependent", "=", 116.85, 171.45),
    ("multiply", 80.37, 199.50, "ink", "*", 80.1, 207.95),
    ("result", 81.22, 258.91, "block", "=", 81.6, 266.47),
]
BLOCKS = [("B1",188.22,109.27,189.31,116.02),
          ("B2",226.22,149.63,227.30,157.08),
          ("B3",187.18,196.34,188.4,203.1)]
# Polylines end at the open chevron tip. Intermediate vertices are elbows.
AG_EDGES = [
    [(115.18,65),(115.18,81.8)], [(115.18,126),(115.18,140.5)],
    [(43.57,185),(43.57,200.27),(56.85,200.27)],
    [(117.05,185),(117.05,200.27),(103.9,200.27)],
    [(80.12,221),(80.12,235.25)],
]
CFG_EDGES = [[(187.63,130),(187.63,173.1)],
             [(209,109.87),(225.53,109.87),(225.53,126.25)],
             [(226.94,171),(226.94,196.62),(211.2,196.62)]]
# Red labels use local coordinates within their AG panel.
ANNOTATIONS = [("B2",64.39,74.08),("B2",138.91,111.07),("B1",28.35,135.06),
               ("B2",140.94,173.08),("B3",34.34,233.06),("B3",105.63,266.08)]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, 'g', id=name, **attrs)


def label(parent, string, x, y, color='ink', size='node', anchor='start'):
    element(parent, 'text', x=x, y=y, text_anchor=anchor, font_family=FONTS['family'],
            font_size=FONTS[size], fill=PALETTE[color]).text = string


def arrow(parent, points, color='ink', dashed=False):
    coords = ' '.join(f'{x},{y}' for x,y in points)
    style = dict(stroke=PALETTE[color], fill='none')
    shaft = element(parent,'polyline',points=coords,stroke_width=LAYOUT['stroke'],**style)
    if dashed:
        shaft.set('stroke-dasharray','4.12 4.12')
    (px,py),(x,y) = points[-2:]
    length = ((x-px)**2+(y-py)**2)**.5
    dx,dy = (x-px)/length,(y-py)/length
    base_x,base_y = x-dx*LAYOUT['head_depth'],y-dy*LAYOUT['head_depth']
    w = LAYOUT['head_halfwidth']
    element(parent,'polyline',points=f'{base_x-dy*w},{base_y+dx*w} {x},{y} {base_x+dy*w},{base_y-dx*w}',
            stroke_width=2.8,**style)


def node(parent, name, x, y, ring, glyph, tx, ty, glyph_color='ink'):
    g = group(parent, name)
    element(g,'circle',cx=x,cy=y,r=LAYOUT['radius'],fill=PALETTE['paper'],
            stroke=PALETTE[ring],stroke_width=LAYOUT['stroke'])
    label(g,glyph,tx,ty,glyph_color,anchor='middle')


def assignment_graph(root, name, dx, annotated):
    panel = group(root,name,transform=f'translate({dx} 0)')
    edges = group(panel,name+'-edges')
    for points in AG_EDGES:
        arrow(edges,points)
    arrow(edges,[(58.03,44.99),(90.86,44.99)],'annotation',True)
    for key,*spec in OPERATIONS:
        node(panel,name+'-'+key,*spec)
    labels = group(panel,name+'-memberships')
    for string,x,y in ANNOTATIONS if annotated else [('B2',71.77,80.07)]:
        label(labels,string,x,y,'annotation')
    label(panel,'AG',60.20,312.09,size='heading')


def build():
    w,h = LAYOUT['width'],LAYOUT['height']
    root = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                      viewBox=f'0 0 {w} {h}')
    element(root,'title').text = 'Associating operations with basic blocks'
    element(root,'rect',width=w,height=h,fill=PALETTE['paper'])
    assignment_graph(root,'input-ag',0,False)
    cfg = group(root,'input-cfg')
    edges = group(cfg,'cfg-edges')
    for points in CFG_EDGES:
        arrow(edges,points)
    for key,x,y,tx,ty in BLOCKS:
        node(cfg,'cfg-'+key,x,y,'block',key,tx,ty,'block')
    label(cfg,'CFG',165.67,254.05,size='heading')
    assignment_graph(root,'output-ag',LAYOUT['output_dx'],True)
    x = LAYOUT['divider_x']
    element(root,'line',id='panel-divider',x1=x,y1=22.7,x2=x,y2=344,
            stroke=PALETTE['ink'],stroke_width=2.75,stroke_dasharray='2.75 8.24')
    captions = group(root,'panel-captions')
    label(captions,'a) Input',84.49,344.12,size='heading')
    label(captions,'b) Output',270.69,344.12,size='heading')
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    build()
