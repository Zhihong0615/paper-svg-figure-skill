"""Recreate the SORCERI architecture with editable SVG geometry and text."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#FFFFFF', 'ink': '#000000', 'bus': '#FFE37C',
    'lane': '#FAD9D5', 'lane_edge': '#AE4032', 'lane_title': '#6F2920',
    'note': '#4D4D4D', 'basis': '#006600', 'quartet': '#0066CC',
    'quartet_stream': '#004B99', 'result': '#CC0000',
}
FONTS = {'sans': 'Liberation Sans', 'stage_size': 30.6, 'label_size': 28.1}
LAYOUT = {
    'canvas': (1038, 733), 'fpga': (21.64, 22.2, 995.04, 523.0),
    'host': (21.64, 596.24, 995.04, 114.82), 'pcie': (21.64, 545.3, 995.04, 51.2),
    'hbm': (21.7, 443.2, 229.7, 102.1), 'panel': (401.24, 68.13, 564.42, 318.95),
    'copies': 3, 'offset': 12.76, 'stroke': 2.55, 'radius': 15.3,
}
# Each label uses its own typographic center and baseline(s).
STAGES = [
    ('dispatch', (89.93,103.86,202.3,102.05),190,[(164,'Dispatch')]),
    ('start', (89.9,251.8,204.3,102.1),191.25,[(312,'Start')]),
    ('rys', (457.36,124.25,200.23,102.03),557.5,[(166,'Rys'),(205,'Polynomial')]),
    ('coefficients', (721.68,124.25,204.15,102.03),821.5,[(184,'Aux. Coeffs')]),
    ('vertical', (721.68,262,204.15,102.13),821.5,[(322,'Vertical RRs')]),
    ('quadrature', (457.36,262,200.23,102.13),557.5,[(304,'Gaussian'),(342,'Quadrature')]),
    ('contraction', (276.8,415.1,204.2,102.1),377.6,[(475,'Contraction')]),
    ('horizontal', (531.97,417.72,204.13,99.45),632.75,[(460,'Horizontal'),(497.63,'RRs')]),
    ('store', (787.1,415.1,204.14,102.1),887.86,[(475,'Store')]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def rect(parent, bounds, fill='paper', edge='ink', radius=0):
    x,y,w,h = bounds
    return element(parent, 'rect', x=x, y=y, width=w, height=h, rx=radius,
                   fill=PALETTE[fill], stroke=PALETTE[edge] if edge else 'none',
                   stroke_width=LAYOUT['stroke'])


def label(parent, x, y, content, size=None, bold=False, color='ink', anchor='middle'):
    t = element(parent, 'text', x=x, y=y, text_anchor=anchor, fill=PALETTE[color],
                font_size=size or FONTS['stage_size'], font_family=FONTS['sans'],
                font_weight='bold' if bold else 'normal')
    t.text = content
    return t


def line(parent, points, color='ink', width=3.85):
    element(parent, 'polyline', points=' '.join(f'{x},{y}' for x,y in points),
            fill='none', stroke=PALETTE[color], stroke_width=width)


def arrow(parent, points, color='ink', width=3.85, length=26.7, half=9.1):
    """Place a solid head exactly at the last waypoint of a routed stream."""
    x,y = points[-1]
    dx,dy = x-points[-2][0], y-points[-2][1]
    norm = hypot(dx,dy)
    ux,uy = dx/norm,dy/norm
    bx,by = x-length*ux,y-length*uy
    line(parent, [*points[:-1], (bx+ux,by+uy)], color, width)
    corners = [(x,y), (bx-half*uy,by+half*ux), (bx+half*uy,by-half*ux)]
    element(parent, 'polygon', points=' '.join(f'{a},{b}' for a,b in corners), fill=PALETTE[color])


def draw():
    w,h = LAYOUT['canvas']
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(w),
                      height=str(h), viewBox=f'0 0 {w} {h}')
    element(root, 'title').text = 'SORCERI streaming architecture'
    frame = group(root,'system-domains')
    rect(frame,(0,0,w,h),edge=None)
    rect(frame,LAYOUT['fpga'])
    rect(frame,LAYOUT['pcie'],'bus',None)
    rect(frame,LAYOUT['host'])
    label(frame,51.69,71.4,'FPGA',33.2,anchor='start')
    label(frame,517.75,579.9,'PCIe',FONTS['label_size'])
    label(frame,518.09,671.46,'HOST',33.2)

    rear = group(root,'parallel-streams')
    for end in [(425,107.2),(414,139.9)]:
        line(rear,[(292.4,153.4),end])
    for x,y in [(326.6,286.2),(350.5,311.8)]:
        arrow(rear,[(410,y),(x,y),(x,415.1)])
    panels = group(root,'primitive-eri-engines')
    x,y,pw,ph = LAYOUT['panel']
    for i in reversed(range(LAYOUT['copies'])):
        d = i*LAYOUT['offset']
        rect(panels,(x+d,y-d,pw,ph),'lane','lane_edge')
    label(panels,682.45,100.06,'Primitve ERI Calculation',30.6,color='lane_title')
    note = group(root,'parallelism-annotation')
    for y,s in [(52,'Parallelism'),(87,'Factor')]:
        label(note,317.65,y,s,FONTS['label_size'],color='note')
    element(note,'path',d='M390 76.8 C383 70 382 69 389 61 L395 55 Q401 49 393 43.7 Q398 50.6 404 45.7 L414 36.1 Q418 32 422 36.1 L426 40.2',
            fill='none',stroke=PALETTE['note'],stroke_width=2.55)

    streams = group(root,'kernel-streams')
    for route in [
        [(190.8,251.8),(190,203.3)], [(292.4,153.4),(457.4,174)],
        [(657.7,174),(721.8,174)], [(822.5,226.4),(822.5,262)],
        [(721.7,311.8),(655,311.8)], [(457.4,337.3),(377.6,337.3),(377.6,415.1)],
        [(481,465),(532,465)], [(736.2,466.1),(787,466.1)],
    ]:
        arrow(streams,route)
    arrow(streams,[(167.3,443.2),(167.3,351.7)],'basis')
    arrow(streams,[(209.2,443.2),(208.6,352.2)],'quartet_stream')

    stages = group(root,'kernel-stages')
    for name,bounds,cx,labels in STAGES:
        stage = group(stages,name)
        rect(stage,bounds,radius=LAYOUT['radius'])
        for baseline,s in labels:
            label(stage,cx,baseline,s,bold=True)

    hbm = group(root,'high-bandwidth-memory')
    rect(hbm,LAYOUT['hbm'])
    for y,s in [(485,'High Bandwidth'),(521,'Memory (HBM)')]:
        label(hbm,135.2,y,s,FONTS['label_size'])
    io = group(root,'host-io')
    rect(io,(44,609,382.8,51))
    rect(io,(608.5,609,382.8,51))
    for x,s,c in [(67.85,'Basis Set','basis'),(205.8,',','ink'),(223,'Quartet Idxs','quartet')]:
        label(io,x,643,s,bold=True,color=c,anchor='start')
    label(io,798.5,646,'Contracted ERIs',bold=True,color='result')
    label(io,237.31,692,'Inputs',FONTS['label_size'],True)
    label(io,801.22,692,'Outputs',FONTS['label_size'],True)
    arrow(io,[(135.1,609),(135.1,544.6)],width=5.1,length=28,half=14.4)
    arrow(io,[(887.9,516.3),(888.5,607.7)],'result',5.1,28.7,14.4)

    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    draw()
