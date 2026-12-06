"""Rebuild Figure 5 with editable SVG geometry and live text."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper='#FFFFFF', ink='#000000', custom='#A6DBA0', itk='#C2A5CF',
               enclosure='#E69138', divider='#B7B7B7')
FONTS = dict(label='Liberation Serif', legend='Liberation Serif')
LAYOUT = dict(width=1899, height=661, outline=1.75, wire=3.5,
              guides=[(174,22.7),(391.4,23),(643.1,24),(926.4,23.3),
                      (1156,24),(1387.9,24.5),(1635,25.7)])
# id, fill class, bounding rectangle, two label lines, and their baselines
MODULES = [
    ('reader','itk',(33,270.2,124.2,90.7),('Image','Reader'),(308.1,345.2)),
    ('floating-mask','custom',(208.1,40.4,162.5,90.6),('Floating','Mask'),(78,115)),
    ('reference-mask','custom',(208.4,242.1,162.5,90.7),('Reference','Mask'),(280,317)),
    ('intersection','custom',(433.3,141.8,197.7,90.8),('Intersection','Mask'),(180.3,216.1)),
    ('floating-gradient','both',(428,298.6,197.8,90.8),('Floating','Gradient'),(334,370.2)),
    ('reference-gradient','both',(426.8,428.8,198.8,90.8),('Reference','Gradient'),(464.2,501.2)),
    ('score','custom',(969.5,250.1,172.5,118.6),('Score','Compute'),(302.2,339.2)),
    ('extract','itk',(1189,250.1,184.8,118.6),('Subvolume','Extract'),(302.2,339.2)),
]
PREFIXES = [('Float. Mask',40.4,78,115),('Ref. Mask',151,188.9,225.9),
            ('Float. Gradient',262,299.9,337),('Ref.  Gradient',373,410.8,446.8)]
LEVELS = [('L#1 - 64x64',54.6),('L#2 - 128x128',160.4),
          ('L#3 - 192x192',266.2),('dimensions',470.3)]


# Measured letter origins relative to each line anchor preserve the source typesetting.
# Each entry specifies family, font size in pixels, width scale, baseline adjustment, and origins.
LETTER_LAYOUT = {
    'Image': ('Liberation Serif', 31, 1.04, -0.1, (-43.1, -31.1, -5.1, 10.9, 27.9)),
    'Reader': ('Liberation Serif', 31, 0.92, -0.2, (-48.1, -26.1, -11.1, 4.9, 22.9, 37.9)),
    'Floating': ('Nimbus Roman', 31, 0.98, 0.0, (-57.35, -39.35, -29.35, -13.35, 1.65, 12.65, 22.65, 41.65)),
    'Mask': ('Liberation Serif', 31, 1.04, 0.0, (-38.35, -9.35, 6.65, 20.65)),
    'Reference': ('Liberation Serif', 31, 0.98, 0.0, (-68.65, -46.65, -30.65, -19.65, -5.65, 7.35, 22.35, 40.35, 54.35)),
    'Intersection': ('Liberation Serif', 31, 1.04, -0.3, (-83.15, -70.15, -52.15, -42.15, -27.15, -15.15, -1.15, 12.85, 26.85, 36.85, 47.85, 63.85)),
    'Gradient': ('Liberation Serif', 31, 0.98, -0.2, (-62.9, -38.9, -26.9, -10.9, 8.1, 18.1, 33.1, 51.1)),
    'Score': ('Liberation Serif', 31, 1.04, -0.2, (-37.75, -19.75, -5.75, 11.25, 23.25)),
    'Compute': ('Nimbus Roman', 31, 1.04, -0.2, (-64.75, -41.75, -24.75, 2.25, 20.25, 38.25, 49.25)),
    'Subvolume': ('Liberation Serif', 31, 0.98, -0.2, (-79.4, -60.4, -42.4, -23.4, -6.4, 9.6, 20.6, 38.6, 65.6)),
    'Extract': ('Liberation Serif', 31, 0.92, -0.2, (-46.4, -28.4, -13.4, -3.4, 8.6, 23.6, 37.6)),
    'Prefix Sum': ('Liberation Serif', 31, 1.04, 0.0, (-75.3, -57.3, -44.3, -30.3, -20.3, -11.3, 6.7, 11.7, 30.7, 48.7)),
    'Float. Mask': ('Liberation Serif', 31, 1.04, 0.0, (-81.3, -63.3, -53.3, -37.3, -22.3, -12.3, -2.3, 3.7, 32.7, 49.7, 62.7)),
    'Ref. Mask': ('Liberation Serif', 31, 1.04, 0.1, (-71.3, -48.3, -33.3, -22.3, -14.3, -6.3, 22.7, 38.7, 52.7)),
    'Float. Gradient': ('Liberation Serif', 31, 0.98, 0.0, (-104.3, -87.3, -76.3, -61.3, -45.3, -35.3, -25.3, -20.3, 4.7, 16.7, 32.7, 51.7, 61.7, 76.7, 94.7)),
    'Ref.  Gradient': ('Liberation Serif', 31, 1.04, 0.2, (-98.3, -76.3, -60.3, -49.3, -42.3, -34.3, -26.3, -1.3, 9.7, 25.7, 44.7, 54.7, 69.7, 87.7)),
    'Mutual': ('Liberation Serif', 31, 1.04, 0.0, (-51.55, -20.55, -2.55, 7.45, 25.45, 41.45)),
    'Information': ('Nimbus Roman', 31, 1.04, 0.0, (-84.55, -72.55, -53.55, -41.55, -25.55, -13.55, 12.45, 28.45, 39.45, 49.45, 66.45)),
    'L#1 - 64x64': ('Nimbus Roman', 28, 0.98, 0.0, (-68.85, -51.85, -37.85, -22.85, -17.85, -6.85, -0.85, 13.15, 27.15, 41.15, 55.15)),
    'Resize': ('Nimbus Roman', 28, 0.98, -0.1, (-41.85, -20.85, -6.85, 5.15, 15.15, 29.15)),
    'Flatten With': ('Nimbus Roman', 28, 0.98, 0.0, (-78.85, -62.85, -53.85, -39.85, -30.85, -20.85, -6.85, 9.15, 16.15, 44.15, 53.15, 63.15)),
    'Data Layout': ('Liberation Serif', 28, 1.04, -0.1, (-77.85, -55.85, -40.85, -31.85, -17.85, -9.85, 6.15, 21.15, 37.15, 52.15, 68.15)),
    'L#2 - 128x128': ('Nimbus Roman', 27, 1.04, 0.2, (-82.85, -66.85, -51.85, -37.85, -31.85, -20.85, -14.85, -0.85, 13.15, 27.15, 41.15, 55.15, 69.15)),
    'L#3 - 192x192': ('Nimbus Roman', 27, 1.04, -0.6, (-82.85, -66.85, -52.85, -37.85, -31.85, -20.85, -14.85, -0.85, 13.15, 27.15, 41.15, 55.15, 69.15)),
    'L#N: N': ('Nimbus Roman', 28, 1.04, 0.0, (-45.0, -28.0, -13.0, 9.0, 18.0, 25.0)),
    'row': ('Nimbus Roman', 19, 1.04, 0.0, (-17.0, -9.0, 1.0)),
    'x N': ('Nimbus Roman', 28, 1.04, 0.0, (-22.0, -7.0, 0.0)),
    'col': ('Liberation Serif', 19, 1.04, 0.0, (-13.0, -4.0, 6.0)),
    'ITK module': ('Nimbus Roman', 34, 1.04, 0.0, (0.0, 11.0, 31.0, 59.0, 64.0, 93.0, 111.0, 132.0, 150.0, 160.0)),
    'Custom Module': ('Liberation Serif', 34, 1.04, 0.0, (0.5, 24.5, 43.5, 58.5, 68.5, 86.5, 110.5, 122.5, 154.5, 172.5, 192.5, 211.5, 220.5)),
    'Both Modules Available': ('Nimbus Roman', 34, 1.04, -1.0, (-1.0, 20.0, 38.0, 49.0, 69.0, 75.0, 107.0, 125.0, 145.0, 164.0, 174.0, 189.0, 201.0, 210.0, 232.0, 251.0, 267.0, 276.0, 286.0, 302.0, 320.0, 330.0)),
    'N': ('Nimbus Roman', 34, 1.04, 0.6, (0.7,)),
    ': Image Height': ('Liberation Serif', 34, 1.04, -0.4, (0.7, 9.7, 17.7, 29.7, 57.7, 73.7, 91.7, 106.7, 116.7, 142.7, 158.7, 167.7, 186.7, 206.7)),
    ': Image Width': ('Liberation Serif', 34, 1.04, -0.4, (0.3, 10.3, 17.3, 29.3, 57.3, 73.3, 91.3, 107.3, 115.3, 146.3, 156.3, 176.3, 187.3)),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent,'g',id=name)


def rect(parent, x,y,w,h,fill,rx=0,outline=False):
    return element(parent,'rect',x=x,y=y,width=w,height=h,rx=rx,fill=fill,
                   stroke=PALETTE['ink'] if outline else 'none',
                   stroke_width=LAYOUT['outline'])


def label(parent, value, x,y,size=32,role='label',weight='bold',anchor='middle'):
    el=element(parent,'text',x=x,y=y,font_family=FONTS[role],font_size=size,
               font_weight=weight,text_anchor=anchor)
    if value in LETTER_LAYOUT and not (value in ('row','col') and size==23):
        family, fitted_size, scale, adjustment, offsets = LETTER_LAYOUT[value]
        el.set('font-family', family)
        el.set('font-size', str(fitted_size))
        el.set('text-anchor', 'start')
        el.set('transform', f'translate({x} {y+adjustment}) scale({scale} 1)')
        el.set('x', ' '.join(f'{pos/scale:.3f}' for pos in offsets))
        el.set('y', '0')
    el.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    el.text=value
    return el


def module(parent, name, kind, bounds, lines, baselines, size=32):
    g=group(parent,name)
    x,y,w,h=bounds
    fill='url(#gradient-options)' if kind=='both' else PALETTE[kind]
    rect(g,x,y,w,h,fill,min(20,h/6),True)
    for value, baseline in zip(lines,baselines):
        if value=='dimensions':
            for s,c,b,fs in [('L#N: N',1458,508,28),('row',1522,518,20),
                             ('x N',1565,508,28),('col',1600,518,20)]:
                label(g,s,c,b,fs)
        else:
            label(g,value,x+w/2,baseline,size)


def arrow(parent, path, head=True):
    attrs=dict(d=path,stroke=PALETTE['ink'],stroke_width=LAYOUT['wire'],
               fill='none',stroke_linejoin='round')
    if head:
        attrs['marker_end']='url(#arrowhead)'
    element(parent,'path',**attrs)


def definitions(svg):
    defs=element(svg,'defs')
    tip=element(defs,'marker',id='arrowhead',markerUnits='userSpaceOnUse',
                markerWidth=23,markerHeight=17,refX=21.8,refY=8.5,orient='auto')
    element(tip,'path',d='M0 0 L22 8.5 L0 17 L8.4 8.5 Z')
    for name,offset,colors in [('gradient-options','51%',('itk','custom')),
                               ('legend-options','50%',('custom','itk'))]:
        gradient=element(defs,'linearGradient',id=name)
        for color in colors:
            element(gradient,'stop',offset=offset,stop_color=PALETTE[color])


def connectors(svg):
    g=group(svg,'dataflow')
    for path in [
        'M157 315.6 H182.7 V85.6 H207.5','M182.4 315.6 V287.5 H207.8',
        'M182.4 315.6 V343.9 H426.8','M182.4 343.9 V474.4 H426',
        'M370.6 85.6 H665.7','M402 85.6 V157.8 H432.6',
        'M370.9 287.5 H402 V211.3 H432.6','M402 287.5 H638.5 V196.5 H665.7',
        'M626 343.9 H637.3 V307.4 H665.7','M625.6 474.3 H637.4 V418.4 H665.7',
        'M637.4 474.3 V529.3 H665','M904 85.6 H937 V266.6 H969',
        'M904 196.5 H931.7 V286.9 H969','M904 307.4 H969',
        'M904 418.4 H931.6 V332 H969','M904 529.3 H937.5 V350.8 H969',
        'M157 315.6 H165.8 V30.4 H1160.3 V277.9 H1188.5',
        'M165.8 315.6 V582.35 H1161.4 V350.1 H1188.5','M1142 309.4 H1188',
        'M1373.8 309.6 H1406','M1390.4 309.6 V98.2 H1405.9',
        'M1390.4 203.9 H1405.9','M1390.4 309.6 V513.9 H1405.9']:
        arrow(g,path)
    for _,y in LEVELS:
        arrow(g,f'M1619 {y+43.6} H1650')


def draw():
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(LAYOUT['width']),
                   height=str(LAYOUT['height']),viewBox=f"0 0 {LAYOUT['width']} {LAYOUT['height']}")
    definitions(svg)
    rect(svg,0,0,LAYOUT['width'],LAYOUT['height'],PALETTE['paper'])
    g=group(svg,'enclosure')
    element(g,'path',d='M22.7 35.4 V554 A36.1 36.1 0 0 0 58.8 589.9 H1839.5 A36.1 36.1 0 0 0 1875.6 553.8 V20',
            stroke=PALETTE['enclosure'],stroke_width=5.25,stroke_dasharray='21 15.8',fill='none')
    # Two small clipped strokes are visible at the top edge of the source artwork.
    element(g,'path',d='M1688 20.65 h8.8 M1708.1 20.65 h8.8',
            stroke=PALETTE['ink'],stroke_width=1.3)
    connectors(svg)
    g=group(svg,'processing-modules')
    for spec in MODULES:
        module(g,*spec)
    for i,(value,y,b1,b2) in enumerate(PREFIXES):
        module(g,f'prefix-{i+1}','custom',(666.5,y,237.6,90.7),('Prefix Sum',value),(b1,b2))
    module(g,'mutual-information','custom',(665.6,484,237.9,90.6),
           ('Mutual','Information'),(522,558))
    for i,(value,y) in enumerate(LEVELS,1):
        for name,x,kind,lines in [('resize',1406.5,'itk',(value,'Resize')),
                                  ('flatten',1650.5,'custom',('Flatten With','Data Layout'))]:
            module(g,f'{name}-{i}',kind,(x,y,212.7,87.1),lines,(y+37.4,y+70.5),28)
    for x in (1573.3,1634.5,1695.7):
        element(g,'circle',cx=x,cy=412.1,r=12.2)
    guides=group(svg,'stage-dividers')
    for x,y in LAYOUT['guides']:
        element(guides,'path',d=f'M{x} {y} v573',fill='none',stroke=PALETTE['divider'],
                stroke_width=5.25,stroke_dasharray='5.25 15.8')
    g=group(svg,'legend')
    for x,y,w,h,color,value,tx in [
            (57.2,602.7,33.6,34.4,PALETTE['itk'],'ITK module',106),
            (342.5,601.3,33.5,34.4,PALETTE['custom'],'Custom Module',384.5),
            (677,601.7,33.6,34.4,'url(#legend-options)','Both Modules Available',719)]:
        rect(g,x,y,w,h,color,0.6,True)
        label(g,value,tx,631,35,'legend','normal','start')
    for x,sub,caption,dx in [(1169.3,'row',': Image Height',73),(1548.7,'col',': Image Width',63)]:
        label(g,'N',x,628.4,35,anchor='start')
        label(g,sub,x+27,640,23,anchor='start')
        label(g,caption,x+dx,628.4,35,'legend','normal','start')
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    draw()
