"""Draw the bandwidth–capacity comparison in SVG user units (one unit per pixel)."""
from math import cos, sin, pi
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'paper':'#ffffff', 'ink':'#000000', 'legend':'#666666', 'border':'#7f7f7f',
    'guide':'#b1b2b4', 'Oaken':('#fc6212','#af4307'),
    'CXL-PNM':('#50d00e','#50d00e'), 'LPU':('#aca50d','#aca50d'),
    'Tender':('#cca812','#cca812'), 'QServe':('#b7b90f','#b7b812'),
    'Atom':('#9dc80a','#9dc70a'), 'KVQuant':('#09cc64','#0ccc66'),
    'TransPIM':('#0d8aad','#0d8aae'), 'AttAcc':('#0cf80b','#11850e'),
    'NeuPIMs':('#0cf80b','#11850e'), 'DFX':('#0d8aad','#0f89ae'),
    'A100':('#10a690','#10a691'), 'TPUv4':('#0b8aad','#0a6986'),
}
FONTS = {'regular':'Lato', 'bold':'Lato'}
LAYOUT = dict(canvas=(991,533), frame=(80.65,23,795.47,437.68),
              legend=(88.6,31.6,341.6,182.2), bar=(885.42,23,29.4,437.68),
              x_ticks=(152.4,238.1,311.8,370.3,414.9,439.9,459.45,471.5,477.8,
                       561.4,635.3,709.1,767.5,812,837,856.5,868.5),
              y_ticks=(23,29.55,37.25,51.75,80.95,133.4,201.35,285.85,413.55))
# Marker centers and label placements (name x, baseline, name width, citation x).
SYSTEMS = [
 ('Oaken','star',598.9,58.8,622,72,109,None,0),
 ('CXL-PNM','square',460.96,105.86,481,118,141,53,629),
 ('Tender','diamond',656.73,143.82,680,154,103,35,790),
 ('LPU','diamond',460.96,156.47,483.5,167,57,48,548),
 ('QServe','triangle',657.21,180.58,677.5,195,109,41,792),
 ('Atom','triangle',615.28,192.12,630,232,81.5,86,718),
 ('KVQuant','triangle',583.74,246.87,376,258,134,22,517),
 ('TransPIM','square',606.45,284.31,628,296,140,88,775),
 ('AttAcc','square',786.42,351.12,721,327,97,52,824),
 ('NeuPIMs','square',836.7,351.12,674.2,399,137,20,817),
 ('A100','circle',529.4,343.43,552,352,77,49,637),
 ('DFX','diamond',382.02,348.36,249.8,357,58.4,21,315),
 ('TPUv4','diamond',433.79,378.77,453.5,391,96.5,28,557),
]
LEGEND = [('diamond','Dedicated accelerator',281),('circle','GPU',57),
          ('triangle','GPU with quantization',290),('square','PIM/PNM',127),
          ('star','Oaken',82)]
# Samples along the center of the continuous color key, from top to bottom.
BAR_COLORS = [(25,'#fa8107'),(74,'#d49d07'),(124,'#a7b907'),(174,'#75d507'),
              (204,'#4fe507'),(224,'#31f006'),(234,'#1bf506'),(244,'#06f609'),
              (254,'#02ed18'),(284,'#0dd047'),(324,'#09aa78'),(364,'#0483a2'),
              (404,'#095ac9'),(444,'#0535f0'),(458,'#0432fd')]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def rect(parent, bounds, **style):
    x,y,w,h = bounds
    return element(parent,'rect',x=x,y=y,width=w,height=h,**style)


def line(parent, x1,y1,x2,y2, **style):
    return element(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,**style)


def polygon(parent, points, **style):
    return element(parent,'polygon',points=' '.join(f'{x:.3f},{y:.3f}' for x,y in points),**style)


def marker(parent, shape, x, y, radius, color):
    if shape == 'circle':
        element(parent,'circle',cx=x,cy=y,r=radius,fill=color)
    elif shape == 'square':
        rect(parent,(x-radius,y-radius,2*radius,2*radius),fill=color)
    else:
        vertices = {'diamond':[(0,-1),(1,0),(0,1),(-1,0)],
                    'triangle':[(0,-1),(1,1),(-1,1)]}
        if shape == 'star':
            vertices[shape] = [(cos(i*pi/5-pi/2)*r,sin(i*pi/5-pi/2)*r)
                               for i,r in enumerate([1,.38]*5)]
        polygon(parent,[(x+radius*u,y+radius*v) for u,v in vertices[shape]],fill=color)


# Optical text metrics: family, em size, horizontal scale, baseline correction,
# and character origins along the baseline, in displayed SVG units.
TEXT_METRICS = {
    'Oaken-system': ('Liberation Sans', 38.48, 0.9266, 0.55, [0.06, 27.71, 47.95, 66.66, 87.02]),
    'CXL-PNM': ('Lato', 32.0, 0.9807, 0.05, [0.22, 18.4, 39.05, 53.83, 65.4, 84.9, 109.8]),
    '[53]': ('DejaVu Sans', 27.04, 0.7378, 0.75, [0.98, 10.25, 25.75, 40.0]),
    'Tender': ('DejaVu Sans', 32.0, 0.8411, 0.05, [-0.25, 14.59, 32.96, 52.82, 71.99, 90.06]),
    '[35]': ('DejaVu Sans', 27.04, 0.802, 0.6, [0.24, 9.49, 24.37, 39.04]),
    'LPU': ('Lato', 32.0, 0.9469, 0.05, [0.38, 15.63, 35.02]),
    '[48]': ('Liberation Sans', 27.04, 0.9566, -0.25, [1.31, 10.08, 25.19, 40.24]),
    'QServe': ('Lato', 32.0, 0.9773, 0.0, [-0.29, 24.28, 42.7, 60.39, 73.85, 91.15]),
    '[41]': ('Lato', 26.7, 1.0762, 0.4, [0.48, 9.25, 24.25, 40.55]),
    'Atom': ('Liberation Sans', 32.7, 0.9968, 0.2, [-1.4, 20.4, 32.4, 52.01]),
    '[86]': ('Liberation Sans', 27.04, 0.9566, -0.05, [0.71, 10.19, 25.04, 39.59]),
    'KVQuant': ('DejaVu Sans', 31.42, 0.8767, 0.0, [-0.11, 20.0, 41.42, 65.33, 84.74, 103.06, 121.66]),
    '[22]': ('DejaVu Sans', 26.0, 0.7973, 0.25, [0.98, 10.25, 25.25, 39.75]),
    'TransPIM': ('Lato', 32.0, 1.0357, -0.2, [-1.01, 16.14, 28.63, 46.29, 65.38, 79.91, 99.26, 109.11]),
    '[88]': ('Liberation Sans', 27.04, 0.9566, 0.0, [1.31, 10.19, 25.19, 40.24]),
    'AttAcc': ('Lato', 33.28, 0.9707, 0.25, [-0.8, 20.6, 32.0, 44.2, 66.59, 81.34]),
    '[52]': ('Lato', 26.0, 1.0762, 0.2, [0.48, 8.78, 23.55, 40.7]),
    'NeuPIMs': ('Lato', 32.0, 1.036, 0.0, [-0.84, 23.91, 42.74, 61.71, 80.71, 90.91, 121.93]),
    '[20]': ('Lato', 26.0, 1.0762, 0.0, [0.48, 9.2, 24.45, 40.7]),
    'A100': ('Liberation Sans', 33.98, 0.9678, 0.2, [-0.81, 21.99, 40.54, 59.19]),
    '[49]': ('Liberation Sans', 27.04, 0.9566, -0.25, [1.31, 10.08, 25.19, 40.24]),
    'DFX': ('Lato', 32.0, 0.9138, 0.05, [0.01, 22.91, 38.75]),
    '[21]': ('Lato', 26.0, 1.1623, 0.0, [0.29, 7.87, 23.36, 40.24]),
    'TPUv4': ('Liberation Sans', 33.28, 0.9317, 0.0, [-0.44, 18.41, 38.16, 61.1, 78.71]),
    '[28]': ('Liberation Sans', 27.04, 0.9566, -0.05, [0.71, 9.59, 24.79, 39.59]),
    'Dedicated accelerator': ('Lato', 29.0, 1.0084, 0.0, [-0.11, 19.65, 35.25, 52.51, 59.25, 72.99, 87.2, 97.9, 113.9, 131.41, 137.69, 152.65, 166.25, 179.9, 195.59, 202.9, 218.59, 228.99, 243.6, 254.25, 271.14]),
    'GPU': ('Lato', 28.54, 0.9115, -0.45, [0.64, 20.53, 36.84]),
    'GPU with quantization': ('Lato', 29.0, 0.9232, -0.3, [0.43, 20.41, 36.57, 60.14, 65.02, 87.24, 94.65, 105.51, 123.51, 129.75, 146.08, 162.91, 178.16, 194.25, 204.64, 211.48, 224.31, 238.65, 248.99, 256.6, 273.76]),
    'PIM/PNM': ('Lato', 27.84, 0.9718, 0.05, [0.31, 16.31, 25.16, 51.93, 63.96, 80.16, 101.31]),
    'Oaken': ('Lato', 29.0, 0.9128, -0.6, [-0.01, 22.32, 36.93, 50.36, 66.68]),
    'Effective Bandwidth': ('Lato', 35.26, 0.9335, 0.0, [-0.22, 17.4, 28.0, 39.19, 58.39, 74.4, 87.19, 95.8, 113.64, 135.26, 140.43, 162.59, 181.03, 201.64, 221.45, 249.04, 258.04, 277.8, 291.13]),
    'Effective Capacity': ('Lato', 34.56, 1.0001, -0.25, [-1.02, 16.6, 27.35, 38.3, 57.05, 73.75, 86.46, 94.78, 112.3, 133.32, 140.04, 161.07, 179.62, 200.07, 218.05, 234.31, 243.2, 255.78]),
    'Throughput': ('Lato', 36.0, 0.9207, 0.25, [-0.01, 20.32, 40.72, 53.36, 73.93, 93.42, 112.32, 132.32, 152.93, 172.38]),
}


def label(parent, value, x, y, size, width, color, bold=False):
    key = 'Oaken-system' if value == 'Oaken' and bold else value
    if key in TEXT_METRICS:
        family, em, scale, offset, origins = TEXT_METRICS[key]
        node = element(parent, 'text', transform=f'translate({x} {y+offset}) scale({scale} 1)',
                       x=' '.join(f'{v/scale:.3f}' for v in origins), y=0,
                       font_family=family, font_weight=700 if bold else 400,
                       font_size=em, fill=color)
        node.text = value
        return
    node = element(parent,'text',x=x,y=y,font_family=FONTS['bold' if bold else 'regular'],
                   font_weight=700 if bold else 400,font_size=size,fill=color,
                   textLength=width,lengthAdjust='spacingAndGlyphs')
    node.text=value


def draw_frame(root, defs):
    x,y,w,h=LAYOUT['frame']
    style=dict(stroke=PALETTE['ink'],stroke_width=3.41,stroke_linecap='round',
               stroke_linejoin='round',fill='none')
    g=element(root,'g',id='axes',**style)
    rect(g,LAYOUT['frame'])
    for tx in LAYOUT['x_ticks']+(x,x+w):
        line(g,tx,y+h,tx,473.3 if tx==x else 474.35)
    for ty in LAYOUT['y_ticks']:
        line(g,67.45,ty,x,ty)
    clip=element(defs,'clipPath',id='plot-clip')
    rect(clip,LAYOUT['frame'])
    guides=element(root,'g',id='diagonal-guides',clip_path='url(#plot-clip)',
                   stroke=PALETTE['guide'],stroke_width=2.25,stroke_linecap='round',
                   stroke_dasharray='1.6 9.745')
    for start,sy,slope in [(419.16,22.01,.56522),(214.65,23.13,.56807),
                            (80.19,52.07,.59066),(79.60,163.89,.61816)]:
        line(guides,start,sy,900,sy+(900-start)*slope)


def draw_key(root, defs):
    grad=element(defs,'linearGradient',id='throughput-gradient',x1='0%',y1='0%',x2='0%',y2='100%')
    for y,color in BAR_COLORS:
        element(grad,'stop',offset=f'{(y-23)/437.68:.5f}',stop_color=color)
    g=element(root,'g',id='throughput-key')
    rect(g,LAYOUT['bar'],fill='url(#throughput-gradient)',stroke='#000000',stroke_width=3.41,rx=.45)
    line(g,929.35,460.7,929.35,42,stroke='black',stroke_width=3.9)
    polygon(g,[(921.3,45.7),(929.35,24),(937.4,45.7)],fill='black')
    line(g,919.5,460.7,939.4,460.7,stroke='black',stroke_width=3.7)
    label(element(g,'g',transform='translate(944 149) rotate(90)'),'Throughput',0,0,36,186,'black')


def draw():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',dict(xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                               viewBox=f'0 0 {w} {h}'))
    element(root,'title').text='Effective bandwidth and capacity of LLM serving systems'
    defs=element(root,'defs')
    rect(root,(0,0,w,h),fill=PALETTE['paper'])
    draw_frame(root,defs)
    for name,shape,cx,cy,x,y,width,ref,rx in SYSTEMS:
        g=element(root,'g',id='system-'+name)
        fill,ink=PALETTE[name]
        marker(g,shape,cx,cy,17.2 if shape=='star' else 14.75,fill)
        label(g,name,x,y,37 if shape=='star' else 32,width,ink,True)
        if ref:
            label(g,f'[{ref}]',rx,y,26,50,ink,True)
    g=element(root,'g',id='architecture-legend')
    rect(g,LAYOUT['legend'],rx=2,fill='white',stroke=PALETTE['border'],stroke_width=2.2)
    for i,(shape,name,width) in enumerate(LEGEND):
        cy=(57,91,122.75,159.05,192.85)[i]
        legend_marker = element(g, 'g', id='legend-'+shape)
        if shape == 'star':
            legend_marker.set('stroke', PALETTE['legend'])
            legend_marker.set('stroke-width', '2.8')
            legend_marker.set('stroke-linejoin', 'round')
        marker(legend_marker, shape, (110.1,110.1,111.25,110.1,110.15)[i], cy,
               (13.65,13.65,12.65,13.65,13.2)[i], PALETTE['legend'])
        label(g,name,134.25,66+i*33.65,29,width,'black')
    g=element(root,'g',id='axis-titles')
    label(g,'Effective Bandwidth',332,512,36,311,'black')
    label(element(g,'g',transform='translate(47 378) rotate(-90)'),'Effective Capacity',0,0,36,274,'black')
    draw_key(root,defs)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    draw()
