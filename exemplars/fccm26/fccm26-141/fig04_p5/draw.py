"""Rebuild Figure 4 in the supplied page-crop coordinate system."""
from math import atan2, degrees, cos, sin
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(ink='#000000', paper='#ffffff', node='#cfe2f3', legend='#fff2cc',
               software='#f6b26b', boundary='#999999', inner='#b7b7b7',
               parameter='#efefef', dots='#434343', floating='#fce5cd',
               floating_side='#fcead7', floating_base='#c9b7a3', reference='#a6dba0',
               reference_side='#b7e2b3', reference_base='#84af7f', myocardium='#d75d72',
               vein='#85b5cb', artery='#cc4c4d', vessel='#802d3f', board='#6b6c81',
               socket='#55576a', fan='#33333e', blade='#696a7f',
               hub='#c8d2d7', bracket='#cfcfcf')
FONTS = dict(serif='Liberation Serif', roman='Nimbus Roman', slab='DejaVu Serif')
LAYOUT = dict(width=1962, height=595, crop_top=20, node_stroke=1.95, flow_stroke=3.9)
# Node extents and corner radii, in crop pixels.
NODES = {
    'write-bitstream': (468.4,55.6,164.6,65.8,11), 'kernel-create': (665.6,55.6,164.7,63.4,10),
    'setup-args': (468.4,162.8,164.6,63.5,10), 'allocate-buffers': (665.6,162.8,164.7,63.5,10),
    'preprocessing': (414.8,361.3,265,148,24), 'tx': (1203.8,26,164.6,44,7),
    'mi': (1406,26,164.8,44,7), 'optimizer': (1326.5,125.7,164.6,44,7),
    'update-device': (1032.5,224.2,253.1,83.4,14), 'computed-memory': (1383.5,224.2,253.1,83.4,14),
    'gather-volume': (1022.7,366.2,273.3,69.3,11), 'update-level': (1383.5,366.2,253.1,69.3,11),
    'final-transform': (1710.5,366.8,214.7,60,10), 'parameters': (1705.6,-30,223.5,84.3,14)}
def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})
def group(parent, name, **attrs):
    return el(parent,'g',id=name,**attrs)
def rect(g,x,y,w,h,fill='paper',rx=0,sw=None,**attrs):
    return el(g,'rect',x=x,y=y,width=w,height=h,rx=rx,fill=PALETTE.get(fill,fill),
              stroke='#000' if sw!=0 else 'none',stroke_width=LAYOUT['node_stroke'] if sw is None else sw,**attrs)
def path(g,d,fill='none',stroke='#000',sw=1.95,**attrs):
    return el(g,'path',d=d,fill=PALETTE.get(fill,fill),stroke=PALETTE.get(stroke,stroke),stroke_width=sw,**attrs)
def polygon(g,pts,fill):
    el(g,'polygon',points=' '.join(f'{x},{y}' for x,y in pts), fill=PALETTE.get(fill,fill),stroke='#000',stroke_width=1.95,stroke_linejoin='round')
def circle(g,x,y,r,fill,sw=1.95):
    el(g,'circle',cx=x,cy=y,r=r,fill=PALETTE.get(fill,fill),stroke='#000',stroke_width=sw)
def arrow(g,points):
    """Orthogonal connector with a concave, filled arrowhead at the tip."""
    (a,b),(x,y)=points[-2:]
    theta=atan2(y-b,x-a)
    shortened=points[:-1]+[(x-12*cos(theta),y-12*sin(theta))]
    el(g,'polyline',points=' '.join(f'{i},{j}' for i,j in shortened),fill='none',stroke='#000',stroke_width=LAYOUT['flow_stroke'],stroke_linejoin='round')
    path(g,'M0 0 L-25 -9.2 L-17.2 0 L-25 9.2 Z','ink','none',0,transform=f'translate({x} {y}) rotate({degrees(theta)})')
ROUTES=[
 [(42.3,41),(42.3,65),(43.7,67),(43.7,208),(70.8,208)],
 [(313,41.6),(427,41.6),(427,365)],[(208,143.5),(384.5,143.5),(384.5,381.5),(412.5,381.5)],
 [(213,267.3),(367.4,267.3),(367.4,486.9),(416.8,486.9)],
 [(632,87.2),(665.6,87.2)],[(748,119),(748,131.2),(550.6,131.2),(550.6,162.7)],
 [(633,194.9),(665.6,194.9)],[(680,392.4),(727.1,392.4),(727.1,350.8),(772.8,350.8)],
 [(679.9,467.6),(727.1,467.6),(727.1,508.9),(773.8,508.9)],
 [(966,366.3),(994.7,366.3),(994.7,400.9),(1022.8,400.9)],
 [(969,523.3),(1159.3,523.3),(1159.3,435.6)],[(1159.3,366.2),(1159.3,308)],
 [(1033,265.9),(880.8,265.9),(880.8,0)],[(1159,224),(1159,208),(1408.6,208),(1408.6,170)],
 [(1285.6,265.9),(1383.5,265.9)],[(1510,366.2),(1510,308)],[(1383.5,401),(1296,401)],
 [(1753,246.5),(1694.1,246.5),(1694.1,401),(1637,401)],[(1817.5,54.4),(1817.5,185.7)],
 [(1817.5,305.8),(1817.5,366.7)],[(1817.5,427),(1817.5,459.8)],
 [(1087.6,0),(1087.6,48),(1203.8,48)],[(1368.5,48),(1406,48)],
 [(1571,48),(1619.6,48),(1619.6,97.9),(1408.6,97.9),(1408.6,125.7)],
 [(1326.5,147.7),(1286.2,147.7),(1286.2,70)]]

def boundaries(g):
    for d,stroke,sw,dash in [
        ('M454 74.3 A30 30 0 0 1 484 43 H815 A31 31 0 0 1 846 74 V205 A31 31 0 0 1 815 236.2 H485 A31 31 0 0 1 454 205 Z','boundary',5.8,'23.5 17.4'),
        ('M985.7 -16.3 V406 A46 46 0 0 0 1031.7 452.3 H1893.7 A46 46 0 0 0 1939.7 406.3 V-20','boundary',5.8,'23.5 17.4'),
        ('M1163.9 -10 V144 A36 36 0 0 0 1199.9 180 H1606.5 A36 36 0 0 0 1642.5 144 V-10','inner',3.9,None),
        ('M409 21 L463 55 M701 19 L810 43','boundary',3.8,'4 12')]:
        path(g,d,stroke=stroke,sw=sw,**({'stroke_dasharray':dash} if dash else {}))
def pyramid(g,name,blocks,dots):
    p=group(g,name+'-pyramid')
    for x,y,w,h,d in blocks:
        polygon(p,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],name)
        polygon(p,[(x+w,y),(x+w+d,y+d),(x+w+d,y+h+d),(x+w,y+h)],name+'_side')
        polygon(p,[(x,y+h),(x+w,y+h),(x+w+d,y+h+d),(x+d,y+h+d)],name+'_base')
    for y in dots: circle(p,853.9 if name=='floating' else 855.5,y,9.25,'dots')
# One anatomical illustration in local coordinates, reused at each image orientation.
def heart(g,transform,outline=False):
    h=el(g,'g',transform=transform,stroke_linejoin='round',stroke_linecap='round')
    anatomy=[
      ('vein','M9 39 L9 10 Q10 5 6 1 Q4 -2 14 0 Q21 -1 20 7 L20 33 Z M10 51 L20 53 L19 69 Q16 74 11 71 Q8 70 9 64 Z'),
      ('artery','M17 28 Q14 14 22 7 Q23 5 22 2 Q23 -3 26 1 L28 4 Q30 5 30 1 Q33 -2 34 2 L35 5 Q45 7 42 18 L35 29 Z'),
      ('myocardium','M24 21 Q37 14 46 29 C53 39 58 55 55 65 Q53 74 46 73 Q21 73 13 62 Q6 50 14 34 Z'),
      ('vessel','M12 26 Q18 20 25 26 Q28 32 23 37 Q20 43 14 48 Q8 52 7 55 Q4 57 4 48 Q3 34 8 28 Z'),
      ('vein','M22 29 Q21 17 29 15 Q36 12 45 16 Q49 19 46 22 Q45 24 37 23 Q41 32 35 32 Q29 34 22 29 Z')]
    for color,d in anatomy:
        path(h,d,'paper' if outline else color,'ink' if outline else 'none',2.4)
    for d in ['M36 23 Q43 27 40 36 Q38 41 32 37','M40 35 Q47 43 42 49 Q42 54 50 58 M42 48 Q39 52 37 54','M42 50 Q46 57 42 62 Q39 66 38 71 M43 60 L49 65','M23 38 Q22 45 29 48 M18 45 Q16 51 20 55 L22 54']:
        path(h,d,stroke='ink' if outline else 'vessel',sw=2.6)
def images(g):
    f=group(g,'floating-slices')
    for i,(x,y,w,h,a) in enumerate([(104,108,94,94,-1),(112.5,104,94,94,-.8),(121,98.8,89,89.5,0)]):
        s=el(f,'g',transform=f'rotate({a} {x} {y})')
        rect(s,x,y,w,h)
        clip = el(s, 'clipPath', id=f'slice-area-{i}')
        rect(clip, x+1, y+1, w-2, h-2, sw=0)
        interior = el(s, 'g', clip_path=f'url(#slice-area-{i})')
        heart(interior,f'translate({x-4} {y+20}) rotate(-39) scale(.91)')
    r=group(g,'reference-slices')
    for x,y in [(108,236.2),(113.8,227.7),(121.1,219.1)]:
        s=el(r,'g',transform=f'rotate(.8 {x} {y})')
        rect(s,x,y,93.4,94)
        heart(s,f'translate({x+18} {y+10}) scale(.97)',True)
    o=group(g,'registered-output')
    for x,y in [(1771.4,460.8),(1780,469.8),(1791.9,479.7)]:
        rect(o,x,y,94,93.4)
        heart(o,f'translate({x+18} {y+9}) scale(.98 .96)')
def accelerator(g,x,y):
    b=el(g,'g',transform=f'translate({x} {y})',stroke_linejoin='round')
    rect(b,14,25,20,5,'socket',1,1.7)
    rect(b,0,2,50,26,'board',2,1.8)
    rect(b,1,10,49,11,'#a081c5',1,1.5)
    for cx in [13,37]:
        circle(b,cx,15,9.6,'fan',1.6)
        for i in range(8):
            path(b,'M0 -2 Q-5 -4 -2 -8 Q1 -9 3 -8 Q2 -4 0 -2','blade','#000',.9,transform=f'translate({cx} 15) rotate({45*i})')
        circle(b,cx,15,3,'hub',1)
    rect(b,49,0,3,32,'bracket',0,1.2)
    for yy in [0,7,14,22,27]:rect(b,52,yy,3,3,'#adadad',0,1)

def build():
    w, h, crop = (LAYOUT[k] for k in ('width', 'height', 'crop_top'))
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(LAYOUT['width']),height=str(LAYOUT['height']),viewBox=f'0 0 {w} {h}')
    rect(svg,0,0,w,h,sw=0)
    defs=el(svg,'defs')
    rect(el(defs,'clipPath',id='figure-crop'),0,crop,w,h-crop,sw=0)
    g=group(svg,'registration',clip_path='url(#figure-crop)')
    boundaries(group(g,'control-boundaries'))
    flow=group(g,'signal-routes')
    for route in ROUTES: arrow(flow,route)
    path(flow,'M1491 147.7 H1658.4 V0',sw=3.9)
    path(flow,'M111 87.3 Q91 88 91 98 V197 Q91 205 71 208 Q91 210 91 219 V328 Q91 338 111 339.5',sw=1.95)
    for x in (29.3,43.2):rect(g,x,-8,11.8,53,'ink',4,0)
    path(g,'M126.5 65.5 H132 V73.5 H126.5 C121.3 73.5 121.3 65.5 126.5 65.5Z','parameter')
    rect(g,130.8,-32,181.9,105.5,'parameter',3.8)
    shapes=group(g,'processing-stages')
    for name,(x,y,w,h,r) in NODES.items():
        rect(group(shapes,name),x,y,w,h,'software' if name=='preprocessing' else 'node',r)
    polygon(group(shapes,'last-level'),[(1817.5,186.4),(1882.8,246.5),(1817.5,306.5),(1752.4,246.5)],'node')
    pyramid(g,'floating',[(772.8,297.6,43.1,106.5,14.4),(882,319.9,32.1,73.5,10.8),(932.3,337.3,26.2,40.8,8.4)],[328,361.8,395.7])
    pyramid(g,'reference',[(773.8,450.3,43,106.9,14.4),(883.6,473.9,32.2,73.6,10.8),(934.9,494.4,25.8,40.7,8.4)],[481.9,515.9,549.7])
    images(g)
    for name,x in [('transform-accelerator',1188),('mi-accelerator',1387.3)]:
        accelerator(group(g,name),x,59.9)
    legend=group(g,'legend')
    rect(legend,22.9,354.4,337.2,217.2,'legend',0,0)
    el(legend,'rect',x=22.9,y=354.4,width=337.2,height=217.2,fill='none',stroke=PALETTE['boundary'],stroke_width=5.8,stroke_dasharray='5.8 17.6')
    labels(group(g,'labels'), shapes, legend)
    ET.indent(svg,space='  ')
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)
LABELS = [
    ('SubVol. Size', 57.57, 27.569, 1.1647, 0, 'serif', [142.4, 159.65, 176.07, 190.44, 209.11, 225.07, 233.04, 238.37, 246.4, 262.54, 271.12, 284.98]),
    ('Write', 81.52, 30.409, 0.99473, 1, 'roman', [514.35, 542.14, 553.66, 562.61, 572.48]),
    ('Bitstream', 115.68, 27.569, 1.01343, 1, 'serif', [488.59, 507.64, 516.45, 527.01, 538.86, 548.6, 560.1, 573.35, 589.08]),
    ('Kernel', 80.56, 28.348, 1.05808, 1, 'roman', [703.03, 726.47, 740.12, 751.1, 769.04, 783.71]),
    ('Create', 115.46, 27.569, 1.06196, 1, 'roman', [705.75, 726.5, 738.0, 751.49, 766.58, 776.42]),
    ('Setup Args', 204.11, 30.946, 0.93341, 1, 'serif', [478.8, 496.15, 509.91, 520.35, 537.65, 555.21, 562.43, 583.4, 595.26, 610.89]),
    ('Alloc.', 186.55, 28.994, 1.06634, 1, 'roman', [710.14, 732.68, 742.19, 751.23, 766.25, 779.36]),
    ('Buffers', 222.59, 26.372, 0.86538, 1, 'slab', [701.01, 720.75, 738.36, 746.84, 757.04, 771.59, 782.3]),
    ('Pre-Processing', 427.48, 38.27, 0.9432, 1, 'serif', [425.39, 447.47, 462.29, 479.68, 491.94, 513.97, 530.73, 548.87, 565.87, 583.01, 599.97, 615.75, 627.73, 650.1]),
    ('SW Module', 470.27, 37.218, 1.04298, 1, 'roman', [448.59, 467.85, 506.32, 516.02, 552.19, 572.34, 595.14, 617.35, 628.84]),
    ('TX', 60.0, 32.853, 0.97034, 1, 'serif', [1265.44, 1285.63]),
    ('MI', 59.0, 30.454, 1.09382, 1, 'roman', [1467.46, 1497.49]),
    ('Optimizer', 159.09, 32.164, 0.98674, 1, 'serif', [1335.5, 1361.86, 1379.95, 1391.05, 1401.58, 1429.05, 1439.8, 1455.1, 1470.28]),
    ('Params', 42.62, 32.225, 0.9098, 1, 'serif', [1766.32, 1785.04, 1800.25, 1813.05, 1829.64, 1856.55]),
    ('Update device', 259.09, 32.164, 1.04562, 1, 'serif', [1057.28, 1081.94, 1100.22, 1118.85, 1134.45, 1145.65, 1160.32, 1168.73, 1188.09, 1203.31, 1221.41, 1231.01, 1245.08]),
    ('Params', 296.62, 32.225, 0.97746, 1, 'serif', [1107.36, 1125.96, 1141.31, 1153.97, 1170.07, 1197.49]),
    ('Read', 251.64, 30.784, 1.00504, 0, 'roman', [1297.8, 1317.46, 1330.76, 1345.5]),
    ('Computed', 259.06, 32.302, 1.03069, 1, 'serif', [1434.36, 1457.54, 1474.48, 1502.48, 1521.53, 1539.45, 1550.66, 1565.74]),
    ('Params. Mem', 296.5, 32.037, 1.00473, 1, 'serif', [1413.35, 1431.3, 1447.3, 1458.99, 1475.51, 1503.48, 1517.0, 1525.21, 1533.26, 1564.1, 1579.12]),
    ('Write', 345.51, 31.451, 1.02495, 0, 'serif', [1521.98, 1549.7, 1560.55, 1569.75, 1578.05]),
    ('Gather Volume', 394.38, 31.719, 1.04723, 1, 'roman', [1050.88, 1076.16, 1092.05, 1102.93, 1122.06, 1136.79, 1148.75, 1157.05, 1178.22, 1196.13, 1206.12, 1224.29, 1253.06]),
    ('For Level', 431.55, 29.009, 0.83209, 1, 'slab', [1093.01, 1111.21, 1128.35, 1139.78, 1148.18, 1167.09, 1183.94, 1200.09, 1215.28]),
    ('Update Level', 412.06, 32.302, 0.96722, 1, 'serif', [1415.89, 1440.45, 1458.86, 1477.54, 1492.96, 1504.12, 1519.62, 1527.43, 1546.67, 1561.9, 1579.66, 1595.03]),
    ('Final Tx', 407.63, 31.719, 0.95451, 1, 'serif', [1759.17, 1777.54, 1787.81, 1805.97, 1822.52, 1832.9, 1840.47, 1860.86]),
    ('Last', 234.51, 31.183, 0.84127, 1, 'roman', [1793.37, 1810.62, 1825.09, 1837.58]),
    ('Level?', 268.59, 26.475, 0.85827, 1, 'slab', [1777.99, 1795.04, 1810.25, 1825.04, 1839.41, 1848.18]),
    ('No', 233.64, 30.512, 1.13791, 0, 'roman', [1715.6, 1739.88]),
    ('F', 134.0, 38.817, 0.81452, 0, 'roman', [224.55]),
    ('R', 260.0, 38.817, 0.93211, 0, 'roman', [224.47]),
    ('P', 372.0, 35.08, 0.91463, 0, 'slab', [685.3]),
    ('F', 386.0, 25.387, 1.00999, 0, 'serif', [707.31]),
    ('P', 513.0, 35.08, 0.91463, 0, 'slab', [681.32]),
    ('R', 527.0, 25.236, 0.97752, 0, 'roman', [703.78]),
    ('F′', 490.0, 37.333, 0.89011, 1, 'serif', [1734.5, 1754.36]),
    ('Legend', 384.11, 30.96, 1.01818, 1, 'serif', [34.78, 52.96, 67.52, 84.43, 99.37, 117.52]),
    ('F = Floating 3D Image', 420.11, 31.496, 1.08067, 0, 'roman', [34.41, 49.92, 58.43, 75.42, 83.93, 100.24, 109.07, 124.8, 140.87, 149.74, 159.18, 176.03, 191.25, 199.76, 215.0, 237.0, 245.51, 255.67, 281.92, 297.03, 313.99]),
    ('R = Reference 3D Image', 455.87, 32.582, 0.98487, 0, 'roman', [34.46, 53.71, 61.73, 79.44, 87.46, 107.35, 121.23, 131.89, 146.49, 157.34, 172.15, 189.16, 202.34, 215.4, 223.42, 238.83, 261.01, 269.03, 280.22, 305.98, 320.51, 337.88]),
    ('P', 491.0, 31.174, 1.03409, 0, 'roman', [34.57]),
    ('F', 502.0, 20.783, 0.89911, 0, 'roman', [52.78]),
    ('= Float. Pyramid', 491.14, 31.36, 1.03165, 0, 'roman', [71.17, 88.51, 96.6, 112.72, 121.82, 137.98, 153.45, 162.11, 169.49, 177.58, 195.42, 212.94, 223.98, 239.26, 265.3, 274.95]),
    ('P', 527.0, 31.174, 1.03409, 0, 'roman', [34.57]),
    ('R', 538.0, 20.783, 0.94959, 0, 'roman', [52.59]),
    ('= Ref. Pyramid', 527.9, 32.441, 1.00359, 0, 'roman', [72.66, 90.21, 98.35, 118.88, 132.66, 142.65, 149.97, 158.11, 175.75, 192.93, 204.52, 219.26, 245.3, 255.49]),
    ('F′ = Registered Output', 563.14, 31.36, 1.05684, 0, 'roman', [34.42, 51.84, 58.16, 66.45, 83.48, 91.77, 112.22, 126.09, 142.48, 151.32, 164.61, 174.33, 188.94, 200.33, 214.33, 231.45, 239.74, 264.18, 281.83, 291.13, 309.69, 327.43]),
]

def labels(g, stages, legend):
    # Baseline, point size (SVG pixels), aspect, weight, face and glyph origins.
    # Explicit origins preserve the source typesetting while keeping text editable.
    for content,baseline,size,aspect,bold,font,origins in LABELS:
        # A module and its type move together in a vector editor.
        parent = g
        x = origins[0]
        if x < 360 and baseline > 354:
            parent = legend
        elif 1770 < x < 1859 and 213 < baseline < 270:
            parent = stages.find("*[@id='last-level']")
        else:
            for name, (left, top, width, height, _) in NODES.items():
                if left <= x < left + width and top < baseline < top + height:
                    parent = stages.find(f"*[@id='{name}']")
                    break
        el(parent,'text',x=' '.join(f'{value/aspect:.3f}' for value in origins),
           y=baseline,transform=f'scale({aspect} 1)',font_family=FONTS[font],font_size=size,
           font_weight='bold' if bold else 'normal').text=content
    el(g,'text',x=142,y=24,font_family=FONTS['serif'],font_size=30).text='#Levels'

if __name__=='__main__':
    build()
