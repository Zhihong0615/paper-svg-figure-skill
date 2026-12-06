"""Editable SVG reconstruction of the ImageHD streaming accelerator (Fig. 5)."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff", "black": "#000000", "board": "#dceaf7",
    "navy": "#172c51", "ink": "#042333", "unit": "#163d63",
    "arrow": "#155f82", "peach": "#fae2d5", "op": "#a6c9eb",
    "buffer": "#ebedf1", "bank": "#f1f2f1", "blue": "#4471c4",
    "gradient_top": "#a6b5de", "gradient_bottom": "#8aa0d7",
    "ppe": ["#a9d18e", "#e8b4d4", "#9dc3e6", "#ffd966"],
    "tile_top": ["#b9daa3", "#ecc3dd", "#afcfeb", "#ffdf84"],
    "tile_side": "#cdad52", "tile_gray": "#cdcdcc", "red": "#ff0000",
    "level": ["#95dcf8", "#b4e4a1", "#46b0e0"],
    "position": ["#ffe699", "#c5dfb4", "#8faadc"],
    "prototype": ["#006fc0", "#f1aa84", "#d76dcc", "#ff0000",
                  "#84e191", "#3a7c22", "#ffc000", "#92d050"],
    "hv": "#92d050", "fifo": ["#e49edd", "#a6c9eb", "#dceaf7"],
}
FONTS = {"sans": "Liberation Sans", "math": "Liberation Serif", "label": 22.1}
LAYOUT = {
    "canvas": (1529, 760), "frame": (21.9, 21.9, 1485.1, 715.7),
    "repeat": (49.1, 41.9, 1368.1, 313.9), "pcu_x": (272.2, 1159.1),
    "encoder": (80.3, 502.6, 409.6, 97.5), "learner": (621.5, 415.2, 467.9, 97.7),
    "merger": (1134.7, 412.9, 349.6, 282.9),
    "level": (107.5, 400.4, 353.5, 82.3, 8, 6),
    "position": (106.8, 620.4, 353.2, 82.6, 8, 6),
    "prototype": (623.4, 547.1, 460.4, 127.6, 12, 8),
    "hv": (526.9, 445.5, 37.5, 192.8, 1, 12),
    "fifo": (1348.9, 444.1, 117.8, 204.1, 6, 8),
}

# Small deviations from uniform pitch in the source's memory arrays.
# The two tuples adjust internal dividers in x and y, in canvas pixels.
GRID_OFFSETS = {
    "level": ((-.39,-.29,-.19,-.15,-.52,-.50,-.16),(-.23,-.16,-.11,-.08,-.12)),
    "position": ((-.33,-.31,-.17,-.12,-.49,-.48,-.2),(-.13,-.13,.07,.16,.07)),
    "prototype": ((-.02,-.08,-.02,-.05,-.05,.05,-.08,-.1,-.03,-.13,-.08),
                  (-.21,-.53,-.69,-.63,-.61,-.34,-.15)),
    "fifo": ((.12,.05,.16,.39,.25),(-.28,-.28,-.11,-.18,-.26,-.34,-.17)),
    "hv": ((),(.26,.84,.63,.53,.6,.8,.68,.53,.2,.16,.07)),
}

def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})

def group(parent, name):
    return el(parent, 'g', id=name)

def color(key):
    return PALETTE.get(key, key)

def box(g, x, y, w, h, fill, stroke='none', sw=2.2, r=0, **style):
    return el(g, 'rect', x=x, y=y, width=w, height=h, rx=r, fill=color(fill),
              stroke=color(stroke), stroke_width=sw, **style)

def points(coords):
    return ' '.join(f'{x:.3f},{y:.3f}' for x, y in coords)

def wire(g, coords, stroke='arrow', sw=3.3):
    el(g, 'polyline', points=points(coords), stroke=color(stroke), fill='none', stroke_width=sw)

def face(g, coords, fill, stroke='none', sw=2.2):
    el(g, 'polygon', points=points(coords), fill=color(fill), stroke=color(stroke), stroke_width=sw)

def arrow(g, coords, stroke='arrow', sw=3.3, length=13.2, half=6.6):
    x, y = coords[-1]
    dx, dy = x-coords[-2][0], y-coords[-2][1]
    dist = hypot(dx, dy)
    u, v = dx/dist, dy/dist
    bx, by = x-u*length, y-v*length
    wire(g, [*coords[:-1], (bx+u, by+v)], stroke, sw)
    face(g, [(x,y), (bx-v*half,by+u*half), (bx+v*half,by-u*half)], stroke)

def label(g, x, y, content, size=None, **style):
    el(g, 'text', x=x, y=y, font_size=size or FONTS['label'], **style).text = content

def tensor(parent, name, x, y, depth):
    """Three visible faces of a four-channel tile, projected along the row axis."""
    g = group(parent, name)
    cw, ch, dx, dy = 24.85, 21.95, 15.75, -14.9
    right = x+4*cw
    for j in range(depth):
        xx, yy = x+j*dx, y+j*dy
        for i, c in enumerate(PALETTE['tile_top']):
            a = xx+i*cw
            face(g, [(a,yy),(a+cw,yy),(a+cw+dx,yy+dy),(a+dx,yy+dy)], c,'navy')
        a = right+j*dx
        for i in range(3):
            b = yy+i*ch
            face(g, [(a,b),(a+dx,b+dy),(a+dx,b+dy+ch),(a,b+ch)],
                 'tile_gray' if i else 'tile_side','navy')
    for i,c in enumerate(PALETTE['ppe']):
        for j in range(3):
            box(g,x+i*cw,y+j*ch,cw,ch,c if j==0 else 'white','navy')

def pcu(parent, x, name):
    g = group(parent, name)
    box(g,x,136.5,179.7,195.9,'white','navy')
    box(g,x,70.5,179.7,38.7,'buffer','black',r=7)
    mid = x+89.85
    label(g,mid+.1,98.05,'Weight Buffer')
    arrow(g,[(mid,109.9),(mid,136.5)])
    label(g,mid-.6,161.45,'PCU',24.25,font_weight='bold')
    for i,c in enumerate(PALETTE['ppe']):
        y=167.9+i*40.55
        box(g,x+23.1,y,135.5,26.6,c,'black',r=4.6)
        label(g,mid+1,y+(20.6,21.1,21.45,20.95)[i],f'PPE {i}')

def dcu(parent):
    g = group(parent, 'depthwise-convolution')
    box(g,748.7,118.3,279,223.7,'white','navy')
    box(g,758.5,128.2,138.3,202.8,'white','navy')
    label(g,828.2,158.7,'Weight Buffer')
    label(g,968.3,156.6,'DCU',24.2,font_weight='bold')
    for i in range(4):
        y=170.5+i*40.55
        box(g,778.2,y,103.8,24.7,'bank','blue',1,r=4.6)
        label(g,830.25, y+20.5, f'Bank {i}')
        arrow(g,[(882,y+12.2),(916.2,y+13.3)],'blue',1)
        box(g,916.3,y+1.2,104,24.8,'url(#dpe-fill)','blue',1,r=4.4)
        label(g,968.3,y+(21.05,21.8,21.05,21.55)[i],f'DPE {i}')

def stack(parent,name,x,y,label_x,label_y):
    g=group(parent,name)
    label(g,label_x,label_y,'Buffer')
    for i in range(4):
        box(g,x,y+i*34.45,40.3,34.5,'buffer','navy',r=2.3)

def feature_stage(svg):
    g=group(svg,'residual-feature-extractor')
    box(g,*LAYOUT['repeat'],'white','navy')
    label(g,94.6,72,'Repeat')
    label(g,73.3,98,'×',25,font_family=FONTS['math'])
    label(g,92.3,98,'L',22,font_family=FONTS['math'],font_style='italic')
    arrow(g,[(152.4,154.7),(152.4,55.2),(1388.9,55.2),(1388.9,223.6)])
    label(g,739.35,81.1,'Residual Connection')
    tensor(g,'input-tile',57.7,258.7,4)
    label(g,152.05,184.1,'Input Buffer')
    tensor(g,'row-tile',501.5,266.8,6)
    label(g,642.45,163.95,'Row Buffer')
    box(g,490.6,258.6,92.8,83.2,'none','red',3.2,stroke_dasharray='13.5 9.5')
    label(g,672.3,318.8,'Window',fill=color('red'))
    label(g,672.3,345.2,'Buffer',fill=color('red'))
    for x,name in zip(LAYOUT['pcu_x'],['expansion-pcu','projection-pcu']):
        pcu(g,x,name)
    dcu(g)
    stack(g,'depthwise-output-buffer',1072.2,176.7,1094.75,163.15)
    stack(g,'residual-output-buffer',1435.3,174.1,1455.6,165)
    for x1,x2,y in [(226.8,265.8,242.6),(458.7,497.7,241.4),(702.6,741.7,241.4),
                     (1030.8,1070,245),(1116.3,1155.4,246),(1338.9,1370.3,242),(1407.9,1437.5,242)]:
        arrow(g,[(x1,y),(x2,y)])
    el(g,'circle',cx=1388.9,cy=242,r=18.7,fill='white',stroke='black',stroke_width=2.2)
    wire(g,[(1370.2,242),(1407.6,242)],'black',2.2)
    wire(g,[(1388.9,223.3),(1388.9,260.7)],'black',2.2)

def grid(g, name, colors, columns=False, stroke='ink'):
    x,y,w,h,n,m=LAYOUT[name]
    p=group(g,name+'-memory')
    for i in range(n if columns else m):
        if columns:
            box(p,x+i*w/n,y,w/n+.1,h,colors[i%len(colors)])
        else:
            box(p,x,y+i*h/m,w,h/m+.1,colors[i%len(colors)])
    ox, oy = GRID_OFFSETS.get(name, ((), ()))
    ox = ox if len(ox) == n-1 else (0,)*(n-1)
    oy = oy if len(oy) == m-1 else (0,)*(m-1)
    for i in range(1,n):
        a=x+i*w/n+ox[i-1]
        wire(p,[(a,y),(a,y+h)],stroke,3.45)
    for j in range(1,m):
        b=y+j*h/m+oy[j-1]
        wire(p,[(x,b),(x+w,b)],stroke,3.45)
    box(p,x,y,w,h,'none',stroke,3.3,r=.5)

def op(g, x,y,w,h, text, baseline):
    box(g,x,y,w,h,'op','ink',3.3)
    label(g,x+w/2,baseline,text,22.45 if text in ('XOR Array','Adder Tree') else FONTS['label'])

def unit(parent,key,r):
    g=group(parent,key)
    box(g,*LAYOUT[key],'peach','unit',3.4,r)
    return g

def learning_stage(svg):
    g=group(svg,'hyperdimensional-learning-path')
    arrow(g,[(1455.5,312.6),(1455.5,372.3),(40.4,372.3),(40.4,551.5),(80.2,551.5)])
    grid(g,'level',PALETTE['level'])
    grid(g,'position',PALETTE['position'],stroke='navy')
    label(g,285.35,395.1,'Level Table Buffer',22.5)
    label(g,281,730.1,'Position Table Buffer',22.5)
    arrow(g,[(284.7,471),(284.7,502.4)])
    arrow(g,[(283.3,620.7),(283.3,600.6)])
    e=unit(g,'encoder',5)
    op(e,95.1,514.5,140.7,43.9,'XOR Array',545.1)
    op(e,257.9,514.5,143.9,43.9,'Adder Tree',545.1)
    arrow(e,[(236.6,536.6),(259.5,536.6)])
    arrow(e,[(402.8,536.6),(426.8,536.6)])
    box(e,427.5,516,48.6,39.4,'peach','ink',3.3,7)
    wire(e,[(440.8,544.7),(451.9,544.7),(451.9,525.7),(462.7,525.7)])
    label(e,282,588.05,'Hyperdimensional Encoder Unit (HEU)')
    arrow(g,[(476.5,542.5),(527.2,542.5)])
    grid(g,'hv',[PALETTE['hv']])
    label(g,545.6,438.1,'HV Buffer')
    arrow(g,[(564.4,534.7),(593,534.7),(593,464),(621.5,464)])
    h=unit(g,'learner',4.8)
    op(h,636.4,427.2,140.6,43.9,'XOR Array',457.1)
    op(h,799.2,426.2,144,43.9,'Adder Tree',456.1)
    op(h,967.9,428.7,108.2,44.1,'Arg Min',459)
    arrow(h,[(777.7,449.3),(800.6,449.3)])
    arrow(h,[(943.4,449.8),(967.9,449.8)])
    label(h,852.95,499.2,'Hyperdimensional Learning Unit (HLU)')
    grid(g,'prototype',PALETTE['prototype'])
    label(g,855.65,704.95,'Class Prototype Buffer')
    arrow(g,[(845.9,514.3),(845.5,549.2)])
    arrow(g,[(860.1,547.2),(860.1,514.3)])
    for y,left in [(464,1089.6),(611.8,1082.6)]:
        mid=(left+1134.7)/2
        arrow(g,[(mid+1,y),(left,y)])
        arrow(g,[(mid-1,y),(1134.7,y)])
    c=unit(g,'merger',15)
    box(c,1147.8,430.4,174.7,229.2,'none','ink',3.3,stroke_dasharray='13.5 9.6',stroke_dashoffset=-8.3)
    for i,title in enumerate(['LFSR','Classifier','Adder']):
        y=442.8+80.25*i
        op(c,1163.3,y,140.5,43.9,title,y+29.8)
        if i<2:
            arrow(c,[(1233.6,y+44.6),(1233.6,y+80.0)])
    arrow(c,[(1324.8,554.7),(1348.8,554.7)])
    grid(c,'fifo',PALETTE['fifo'],columns=True)
    label(c,1407.5,439.6,'FIFO')
    label(c,1303.8,683.95,'Cluster Merge Unit (CMU)')

def main():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                   viewBox=f'0 0 {w} {h}',attrib={'font-family':FONTS['sans'],'text-anchor':'middle'})
    el(svg,'title').text='Compute Flow of the ImageHD On-Device Continual Learning Accelerator'
    grad=el(el(svg,'defs'),'linearGradient',id='dpe-fill',x2='0%',y2='100%')
    for offset,key in [('0%','gradient_top'),('100%','gradient_bottom')]:
        el(grad,'stop',offset=offset,stop_color=color(key))
    box(svg,0,0,w,h,'white')
    box(svg,*LAYOUT['frame'],'board','ink',3.3,9)
    feature_stage(svg)
    learning_stage(svg)
    ET.indent(svg)
    Path(__file__).with_name('replica.svg').write_bytes(ET.tostring(svg,encoding='utf-8'))

if __name__=='__main__':
    main()
