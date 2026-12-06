"""Editable recreation of FPGA '26 Figure 1. Run with Python 3.9+."""
from math import sin, cos, pi
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'side': '#f7fafc', 'center': '#fcfcfc', 'ink': '#000000',
    'layer': '#dbedf3', 'highlight': '#f1dcda', 'neutral': '#f1f2f1',
    'positive': '#ebf0df', 'purple': '#ab9ac0', 'blue': '#4aacc5',
    'purple_zone': '#eeedf3', 'blue_zone': '#e0eff4', 'star': '#c05046',
    'substrate': '#268988', 'chip': '#dcdbdb',
}
FONTS = {'sans': 'Liberation Sans', 'italic': 'Liberation Sans', 'serif': 'DejaVu Serif'}
LAYOUT = {'width': 2129, 'height': 433, 'top': 20, 'bottom': 413,
          'panels': (20, 800.75, 1497, 2109),
          'board': ((902,150), (1125,197), (1073,352), (827,285))}
# Normalized character advances preserve the source lettering's spacing with Linux fonts.
ADVANCES = {
    'italic': {' ': 0.219, '+': 0.677, '-': 0.3416, '0': 0.575, '2': 0.545, '3': 0.575, '5': 0.575, ':': 0.24, '<': 0.696, 'A': 0.661, 'B': 0.592, 'C': 0.6, 'E': 0.544, 'F': 0.537, 'G': 0.677, 'H': 0.693, 'K': 0.635, 'L': 0.514, 'M': 0.878, 'N': 0.697, 'O': 0.727, 'P': 0.578, 'R': 0.595, 'S': 0.547, 'T': 0.544, 'U': 0.727, 'W': 0.939, 'X': 0.606, 'a': 0.539, 'b': 0.618, 'c': 0.477, 'd': 0.6, 'e': 0.543, 'f': 0.338, 'g': 0.605, 'h': 0.601, 'i': 0.261, 'k': 0.539, 'l': 0.26, 'm': 0.901, 'n': 0.601, 'o': 0.597, 'p': 0.617, 'r': 0.36, 's': 0.42, 't': 0.369, 'u': 0.597, 'w': 0.797, 'x': 0.5, 'y': 0.5236},
    'serif': {' ': 0.278, '$': 0.559, '+': 0.6, '-': 0.3333, '.': 0.283, '/': 0.283, '0': 0.559, '1': 0.556, '2': 0.559, '3': 0.556, '4': 0.559, '5': 0.559, '6': 0.559, '7': 0.548, '8': 0.559, '9': 0.545, '<': 0.595, '=': 0.6, 'A': 0.722, 'B': 0.715, 'C': 0.714, 'D': 0.778, 'F': 0.667, 'G': 0.785, 'I': 0.421, 'L': 0.68, 'M': 0.929, 'N': 0.8, 'O': 0.762, 'P': 0.667, 'Q': 0.778, 'R': 0.711, 'S': 0.619, 'T': 0.679, 'a': 0.563, 'c': 0.439, 'd': 0.583, 'e': 0.5, 'f': 0.339, 'g': 0.518, 'i': 0.319, 'k': 0.599, 'l': 0.319, 'm': 0.881, 'n': 0.6, 'o': 0.5, 'p': 0.574, 'r': 0.456, 's': 0.452, 't': 0.381, 'u': 0.604, 'w': 0.781, 'x': 0.537, 'z': 0.481, '~': 0.6},
    'sans': {' ': 0.214, '-': 0.3433, '0': 0.57, '2': 0.5713, '3': 0.548, '7': 0.5476, ':': 0.238, 'A': 0.666, 'B': 0.595, 'D': 0.69, 'E': 0.524, 'L': 0.5, 'M': 0.857, 'Q': 0.714, 'T': 0.5333, 'V': 0.619, 'a': 0.524, 'e': 0.547, 'i': 0.262, 'l': 0.264, 'm': 0.904, 'n': 0.595, 'o': 0.594, 's': 0.429, 'w': 0.809},
}

LABELS = {
    'comparison': [
        ('FPGA Resource Needed', 1804.6, 405.06, 'italic', 21.53),
        ('LLM Scale', 1530.8, 297.66, 'italic', 21.53),
        ('FlightLLM', 1954.9, 214.96, 'italic', 16.91),
        ('EdgeLLM', 1941.1, 251.26, 'italic', 16.91),
        ('AccLLM', 1880.4, 214.96, 'italic', 16.91),
        ('ChatOPU', 1911.4, 317.46, 'italic', 16.91),
        ('Chen et al.', 1811.2, 301.06, 'italic', 16.91),
        ('MambaOPU', 1906.1, 283.46, 'italic', 16.91),
        ('Hummingbird', 1656.3, 206.36, 'italic', 17.02),
        ('Li et al.', 1622.8, 258.56, 'italic', 16.91),
        ('TeLLMe', 1652.7, 307.36, 'italic', 16.91),
        ('Xiang et al.', 1643.5, 338.06, 'italic', 16.91),
        ('Hummingbird+', 1602.9, 116.86, 'italic', 21.53),
        ('<200K LUT<', 1726.7, 154.36, 'italic', 16.91),
        ('Looplynx', 1824.8, 340.96, 'italic', 17.02),
        ('50K LUT', 1569.9, 400.46, 'italic', 16.91),
        ('30B', 1508.6, 125.86, 'italic', 16.91),
        ('Comparison between Existing Works', 1591.6, 57.76, 'italic', 25.63),
    ],
    'solution': [
        ('Hummingbird+ Solution:', 1013.8, 54.46, 'italic', 25.63),
        ('Large RAM+Lost-Cost FPGA+ Lightweight Accelerator', 847.4, 85.26, 'italic', 25.73),
    ],
    'specifications': [
        ('LLM', 1149.0, 178.76, 'serif', 25.73),
        ('Quant', 1149.0, 209.56, 'serif', 25.63),
        ('Decode', 1149.0, 240.36, 'serif', 25.73),
        ('Prefill', 1149.0, 271.16, 'serif', 25.63),
        ('FPGA', 1149.0, 301.96, 'serif', 25.63),
        ('RAM', 1149.0, 332.66, 'serif', 25.73),
        ('BOM', 1149.0, 363.56, 'serif', 25.63),
        ('Qwen3-30B-A3B', 1262.0, 177.56, 'serif', 25.63),
        ('GPTQ INT4', 1262.0, 208.36, 'serif', 25.63),
        ('~18 token/s', 1262.0, 239.06, 'serif', 25.73),
        ('~50 token/s', 1262.0, 269.96, 'serif', 25.63),
        ('xczu2cg/xczu3eg', 1262.0, 300.66, 'serif', 25.73),
        ('8+16=24GB', 1262.0, 331.56, 'serif', 25.63),
        ('~$150', 1262.0, 362.36, 'serif', 25.63),
        ('Specifications', 1148.4, 130.56, 'serif', 25.63),
    ],
    'workloads': [
        ('LLM era: New Workload Characteristics,', 180.4, 54.46, 'italic', 25.63),
        ('New Opportunities for FPGA', 244.2, 85.26, 'italic', 25.73),
        ('MemRead', 277.2, 297.56, 'serif', 21.63),
        ('MemSpace', 277.2, 323.26, 'serif', 21.53),
        ('Compute', 277.2, 348.86, 'serif', 21.53),
        ('Dense LLM: Llama2-7B', 258.3, 133.16, 'sans', 21.53),
        ('MoE LLM: Qwen3-30B-A3B', 519.4, 133.16, 'sans', 21.53),
        ('MemRead', 530.9, 297.56, 'serif', 21.63),
        ('MemSpace', 530.9, 323.26, 'serif', 21.53),
        ('Compute', 530.9, 348.86, 'serif', 21.53),
        ('3.5GB/tk', 394.4, 297.56, 'serif', 21.63),
        ('4GB', 394.4, 323.26, 'serif', 21.53),
        ('7GOPs/tk', 394.4, 348.86, 'serif', 21.53),
        ('1.5GB/tk', 661.1, 297.56, 'serif', 21.63),
        ('16GB', 661.1, 323.26, 'serif', 21.53),
        ('3GOPs/tk', 661.1, 348.86, 'serif', 21.53),
        ('ViT-Base', 93.3, 133.16, 'sans', 21.53),
        ('90MB', 155.2, 297.56, 'serif', 21.63),
        ('<1GB', 155.2, 323.26, 'serif', 21.53),
        ('33GOPs', 155.2, 348.86, 'serif', 21.53),
        ('MemRead', 35.8, 297.56, 'serif', 21.63),
        ('MemSpace', 35.8, 323.26, 'serif', 21.53),
        ('Compute', 35.8, 348.86, 'serif', 21.53),
        ('Compute-Bound', 74.2, 392.66, 'italic', 21.63),
        ('Bandwidth-Bound', 339.9, 392.66, 'italic', 21.63),
        ('Capacity-Bound', 613.1, 392.66, 'italic', 21.63),
    ],
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, 'g', id=name, **attrs)


def rect(g,x,y,w,h,color,**attrs):
    return element(g, 'rect', x=x,y=y,width=w,height=h,fill=color,**attrs)


def line(g,x,y,u,v,width=2.35,**attrs):
    return element(g, 'line', x1=x,y1=y,x2=u,y2=v,stroke='black',stroke_width=width,
                   stroke_linecap='round',**attrs)


def path(g,d,fill='none',**attrs):
    return element(g,'path',d=d,fill=fill,**attrs)


def polygon(g, points, color):
    return element(g,'polygon',points=' '.join(f'{x:.2f},{y:.2f}' for x,y in points),fill=color)


def circle(g,x,y,r,fill,**attrs):
    return element(g,'circle',cx=x,cy=y,r=r,fill=fill,**attrs)


def arrow(g,x,y,end):
    line(g,x,y,end-7,y,3.2)
    polygon(g,[(end,y),(end-9.3,y-9.4),(end-9.3,y+9.4)],'black')


def layer(g,x,y,w=60.5,h=19.8,fill=None):
    rect(g,x,y,w,h,fill or PALETTE['layer'],stroke='black',stroke_width=2.35,rx=.25)


def stack(g,x,y):
    line(g,x+30.25,y,x+30.25,y+88.9)
    for offset in (0,33.6,69.2):
        layer(g,x,y+offset)


def workloads(root):
    g=group(root,'workload-diagrams')
    vit=group(g,'vision-transformer')
    line(vit,137.7,141.1,137.7,261)
    stack(vit,107.4,156)
    dense=group(g,'dense-transformer')
    path(dense,'M318.5 148.5 V263.3 H363.4 V149.5 H409.3 V155',stroke='black',stroke_width=2.45,stroke_linejoin='round',stroke_linecap='round')
    polygon(dense,[(401,153.9),(417.6,153.9),(409.3,162.2)],'black')
    for x in (288.2,379):
        stack(dense,x,163.55)
    moe=group(g,'mixture-of-experts')
    stack(moe,525.8,161.8)
    for y,u,v in [(195.4,632.4,151),(215.3,634.8,261.9)]:
        line(moe,586.4,y,u,v,2.1,stroke_dasharray='2.1 4.3')
    line(moe,687.3,149,687.3,163)
    line(moe,687.3,250,687.3,263.7)
    branches=[
        'M687.3 172.6 C687.3 180.2 663.5 186.4 634 186.4 Q621.9 186.4 621.9 194',
        'M687.3 172.6 C687.3 177.7 706.8 181.8 730.9 181.8 Q755.1 181.8 755.1 194',
        'M687.3 172.6 C687.3 181.1 692.7 187.9 699.4 187.9 C706.1 187.9 711.5 190.6 711.5 194'
    ]
    for d in branches:
        path(moe,d,stroke='black',stroke_width=2.35)
        path(moe,d,transform='translate(0 409.3) scale(1 -1)',stroke='black',stroke_width=2.35)
    for i,x in enumerate((608.3,649.1,693.1,743)):
        layer(moe,x,194,27.25,19.8,PALETTE['neutral' if i%2 else 'layer'])
    for y in (159.6,238.2):
        layer(moe,661.3,y,54.5,12.9)
    for x,y,w in [(147.7,327.3,96.3),(386.9,275.2,101.1),(653,301.8,99.7)]:
        rect(g,x,y,w,26.7,PALETTE['highlight'])
    for x,mood,color in [(54.2,-1,'highlight'),(313.3,0,'neutral'),(589,1,'positive')]:
        face=group(g,'face-'+color,transform=f'translate({x} 385.4)')
        circle(face,0,0,13.3,PALETTE[color],stroke='black',stroke_width=1.3)
        for eye in (-4,4):
            circle(face,eye,-4,2,'none',stroke='black',stroke_width=1.3)
        path(face,f'M-7 5 Q0 {5+7*mood} 7 5',stroke='black',stroke_width=1.3)
    arrow(g,252.4,384.9,285)
    arrow(g,530.9,384.9,563.5)


def comparison(root):
    g=group(root,'resource-comparison')
    for x,y,u,v in [(1584.1,118.2,1547.8,118.2),(1582.9,120.6,1582.9,374.5),(1774.8,154.2,1774.8,374.5)]:
        line(g,x,y,u,v,2.1,stroke_dasharray='1.6 4.6')
    for x,y,rx,ry,angle,color in [(1698.25,250.2,130.9,79.5,-55,'purple_zone'),(1950.25,253.7,159,71,-38,'blue_zone')]:
        # Translucency also softens the portions of the resource guides inside a cluster.
        tone='#eceaf1' if color=='purple_zone' else '#daecf2'
        element(g,'ellipse',cx=x,cy=y,rx=rx,ry=ry,transform=f'rotate({angle} {x} {y})',fill=tone,opacity=.8)
    arrow(g,1547.8,374.8,2073.2)
    line(g,1547.8,374.8,1547.8,98.2,3.2)
    polygon(g,[(1547.8,90.7),(1538.5,100),(1557.2,100)],'black')
    for color,points in [('purple',[(1644,199.9),(1681.6,233.7),(1736.1,302.4),(1711.9,352.4)]),
                         ('blue',[(1934,186.2),(1966.2,186.2),(2029.1,229.5),(2017,278),(1996.4,310),(1898.3,310),(1913.5,343.9)])]:
        for x,y in points:
            circle(g,x,y,7.88,PALETTE[color])
    polygon(g,[(1583.5+sin(i*pi/5)*r,117.6-cos(i*pi/5)*r)
               for i in range(10) for r in [15.2 if i%2==0 else 5.8]],PALETTE['star'])


def board(root):
    """Project a component floorplan onto the four measured PCB corners."""
    defs=element(root,'defs')
    soft=element(defs,'filter',id='photo-softness')
    element(soft,'feGaussianBlur',stdDeviation=.70)
    for name, colors in [
        ('solder-mask', ('#358e86', '#268988', '#217c80')),
        ('heat-spreader', ('#e1dfdd', '#d7d5d4', '#e4deda')),
        ('memory-package', ('#41424a', '#504b56', '#3d414d')),
        ('io-housing', ('#bcbbb2', '#d0cbc3', '#aaa89f')),
    ]:
        gradient = element(defs, 'linearGradient', id=name, x2='100%', y2='65%')
        for offset, color in zip(('0%', '60%', '100%'), colors):
            element(gradient, 'stop', offset=offset, stop_color=color)
    assembly=group(root,'custom-pcb',filter='url(#photo-softness)')
    pcb=group(assembly,'board-carrier')
    corners=LAYOUT['board']
    def point(u,v):
        s,t=u/250,v/160
        weights=((1-s)*(1-t),s*(1-t),s*t,(1-s)*t)
        return tuple(sum(p[k]*w for p,w in zip(corners,weights)) for k in (0,1))
    def part(x,y,w,h,color):
        polygon(pcb,[point(x,y),point(x+w,y),point(x+w,y+h),point(x,y+h)],color)
    def pad(x,y,r,color):
        polygon(pcb,[point(x+r*cos(i*pi/10),y+r*sin(i*pi/10)) for i in range(20)],color)
    def package(x,y,w,h,body):
        part(x-1,y+1,w+2,h+1,'#406a70')
        part(x,y,w,h,body)
        part(x+.6,y+.5,w-1.2,1,'#839295')
    part(0,0,250,160,'url(#solder-mask)')
    part(0,158,250,2,'#59918c')
    # Copper tracks beneath the sockets and at the edges of the carrier.
    for i in range(9):
        pts=[point(5+i*2,134),point(22+i*2,148),point(65+i*2,148)]
        element(pcb,'polyline',points=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts),
                fill='none',stroke='#58938d',stroke_width=.55)
    for x,y in [(4,4),(244,5),(5,153),(209,153),(224,137)]:
        pad(x,y,5,'#68948c');pad(x,y,3.8,'#d5c791');pad(x,y,1.8,'#a08c66')
    # SO-DIMM and its socket, label and contact fingers.
    pcb=group(assembly,'dimm-socket-and-module')
    part(1,9,66,132,'#374b59')
    part(50,9,16,129,'#677485')
    part(51,12,4,123,'#737a8e')
    part(2,10,47,125,'#29896d')
    part(5,16,40,111,'#329c73')
    for y in range(14,135,3):
        part(44.5,y,1.8,1.7,'#a6ab89')
    part(13,25,27,97,'#e6edf0')
    part(14,26,25,94,'#eff5f8')
    for y in range(28,116,2):
        part(30,y,7 if y%3 else 5,.7,'#afb8cd')
        part(23,y,2,.8,'#bbc6d3')
    for y in (38,109,117):
        part(30,y,4,1.6,'#7c8491')
    part(1,99,7,16,'#f0bb50')
    # Memory packages and the FPGA with its silver heat spreader.
    pcb=group(assembly,'logic-and-dram')
    for y in (46,62,78,94):
        package(155,y,27,16,'url(#memory-package)')
        part(156,y+3,24,1,'#56545d')
    package(91,55,49,41,'#b9c1c1')
    part(93,55,46,39,'url(#heat-spreader)')
    part(95,56,41,1.5,'#ece4da')
    part(122,79,6,7,'#ced9cf')
    for x,y,w,h in [(97,103,15,13),(115,103,16,13),(70,24,9,8),(82,25,9,8),(94,25,8,8),(111,14,17,16),(138,14,15,15),(204,23,22,7),(217,142,27,13)]:
        package(x,y,w,h,'#44515a')
    # Top-edge I/O housings and their visible front faces.
    pcb=group(assembly,'board-edge-ports')
    for x,w,depth,metal in [(24,21,6,'#717e8c'),(56,16,10,'#c2bdb0'),(75,21,7,'#636d76'),(97,12,7,'#526775'),(132,14,9,'#c1c1b8'),(158,33,20,'url(#io-housing)'),(207,14,11,'#e7e4dc')]:
        y=7-depth*.93
        part(x,y+depth,w,7,'#55666b')
        part(x,y,w,depth,metal)
        part(x+1,y+1,w-2,1.6,'#c7cbcb')
        part(x+2,y+depth-3,w-4,1.5,'#9a9993')
    # Right-side module, socket and printed white identification sticker.
    pcb=group(assembly,'right-module')
    part(197,43,50,95,'#527377')
    package(198,48,47,83,'#343e47')
    part(198,49,46,10,'#535d73')
    part(201,61,41,61,'#f2f5f5')
    for x in (204,207,212,216,222,235):
        part(x,66,1,48 if x%2 else 31,'#ccd7df')
    for i in range(6):
        part(187,50+12*i,5,6,'#8b9e9b')
        part(188,50+12*i,2,3,'#bbc1b9')
    for x,y in [(223,133),(244,18),(207,153)]:
        pad(x,y,5,'#8c8a62');pad(x,y,3.3,'#dbc698');pad(x,y,1.9,'#ac956f')
    # SMD passives, regulators and front-edge dual-row pin header.
    pcb=group(assembly,'discrete-components')
    for x,y,n in [(60,28,11),(63,36,9),(119,29,12),(144,35,10),(74,119,12),(70,131,13),(135,124,12),(185,18,11)]:
        for i in range(n):
            u=x+i*3.5
            part(u,y+(i%3)*1.3,2.7,3.1,'#b5bab3' if i%3 else '#576270')
    for x,y,w,h in [(90,36,11,9),(117,35,13,10),(153,121,14,9),(94,133,15,7),(116,125,7,15),(132,125,8,15)]:
        package(x,y,w,h,'#a79d8e')
    pcb=group(assembly,'pin-header')
    part(76,146,102,10,'#637d6a')
    for row in (148,153):
        for i in range(23):
            part(77+4.35*i,row,2.6,3,'#c5bf96')


# Optical corrections in em units for the substitute installed typefaces.
# (width, height, left bearing, baseline adjustment, oblique shear)
OPTICAL_METRICS = {
    'serif': {
        '$': [0.94, 1.1325, 0, 0, 0],
        '+': [0.86, 1.0363, -0.0525, 0, 0],
        '-': [0.78, 1.1737, 0.035, -0.05, 0],
        '.': [0.9, 0.9125, 0, 0.025, 0],
        '/': [0.96, 1.0363, 0, -0.0688, 0],
        '0': [0.9, 0.9537, 0, 0.0125, 0],
        '1': [0.92, 0.9125, 0, 0.0, 0],
        '2': [0.94, 0.9262, 0, 0.0125, 0],
        '3': [0.9, 0.9262, 0, 0.025, 0],
        '4': [0.9, 0.8987, 0.0175, -0.0063, 0],
        '5': [0.9, 0.8987, 0.0088, -0.0063, 0],
        '6': [0.92, 0.9262, 0, 0.0188, 0],
        '7': [0.9, 0.9675, 0.0088, 0.0313, 0],
        '8': [0.92, 0.9262, 0, 0.0125, 0],
        '9': [0.92, 0.9262, 0, 0.0125, 0],
        '<': [0.94, 1.0913, -0.035, -0.0125, 0],
        '=': [0.86, 1.0913, -0.0525, 0.0125, 0],
        'A': [0.98, 0.9812, 0.0088, 0.0125, 0],
        'B': [1.04, 1.0088, 0, 0.025, 0],
        'C': [0.94, 0.9812, 0.0263, 0.0125, 0],
        'D': [0.96, 0.995, 0.0175, -0.0125, 0],
        'F': [1.08, 0.995, 0, 0, 0],
        'G': [0.92, 0.9813, 0.0088, 0, 0],
        'I': [1.08, 1.0225, 0, 0, 0],
        'L': [1.04, 1.0088, -0.0175, 0.0125, 0],
        'M': [0.94, 1.0225, -0.0175, 0.0188, 0],
        'N': [0.94, 0.9813, 0, -0.0188, 0],
        'O': [0.94, 0.995, 0, 0.0188, 0],
        'P': [1.02, 1.0088, 0, 0, 0],
        'Q': [0.9, 0.9675, 0.0263, 0, 0],
        'R': [0.96, 1.0088, 0, 0.0188, 0],
        'S': [0.96, 0.9812, 0, -0.0063, 0],
        'T': [1, 1.0225, 0, 0, 0],
        'a': [0.92, 0.8987, 0.0088, 0.0313, 0],
        'c': [0.8, 0.8987, 0, 0.0188, 0],
        'd': [0.9, 0.94, 0, 0.0125, 0],
        'e': [0.86, 0.8987, 0, 0.0, 0],
        'f': [0.9, 0.9675, 0, 0.0125, 0],
        'g': [0.82, 0.9125, 0.0175, 0.0188, 0],
        'i': [1, 0.9675, 0, 0.0188, 0],
        'k': [1, 0.9537, 0, 0.0188, 0],
        'l': [1.06, 0.9675, 0, -0.0063, 0],
        'm': [0.94, 0.8987, 0.0088, 0.0125, 0],
        'n': [0.96, 0.9125, 0, 0.0188, 0],
        'o': [0.9, 0.9262, -0.0175, 0.0125, 0],
        'p': [0.9, 0.8987, 0.0088, 0.0188, 0],
        'r': [0.9, 0.8987, 0.0088, 0.0063, 0],
        's': [0.92, 0.9125, 0, 0.0188, 0],
        't': [0.96, 0.8987, 0, 0.0063, 0],
        'u': [0.96, 0.8987, 0, 0.0125, 0],
        'w': [0.86, 0.9125, 0.0263, 0.025, 0],
        'x': [0.96, 0.8987, 0, 0.0125, 0],
        'z': [0.96, 0.9125, -0.0175, 0.0188, 0],
        '~': [0.86, 1.0912, -0.0525, 0, 0],
    },
    'italic': {
        '+': [1.08, 0.8987, 0.0263, 0.0625, 0.27],
        ',': [0.92, 1.0088, 0, 0.0063, 0.27],
        '-': [1.02, 1.0363, 0.0088, 0, 0.33],
        '.': [0.92, 0.995, 0, 0, 0.31],
        '0': [1, 1.0225, 0.0088, 0, 0.33],
        '2': [1.04, 1.0225, -0.0175, -0.0125, 0.37],
        '3': [1, 1.0363, 0, 0, 0.35],
        '5': [0.98, 1.0638, 0, 0.0125, 0.37],
        ':': [1.02, 0.9812, 0, 0, 0.33],
        '<': [0.98, 0.9125, 0.0, 0.05, 0.47],
        'A': [1, 1.0637, 0, 0, 0.33],
        'B': [0.92, 1.05, 0, 0, 0.33],
        'C': [0.84, 1.0363, 0, 0, 0.33],
        'E': [0.82, 1.05, 0, 0.0063, 0.33],
        'F': [0.98, 1.0225, 0, -0.025, 0.33],
        'G': [0.9, 1.0638, 0, 0, 0.33],
        'H': [0.98, 1.0363, 0, 0.0063, 0.33],
        'K': [0.96, 1.0637, 0, 0, 0.33],
        'L': [0.96, 1.05, 0, 0, 0.33],
        'M': [1.08, 1.0088, 0, -0.025, 0.33],
        'N': [1, 1.0637, 0, 0, 0.33],
        'O': [0.94, 1.05, -0.0175, 0, 0.37],
        'P': [0.88, 1.0637, 0.0088, -0.0063, 0.33],
        'R': [0.84, 1.0638, 0.0088, -0.0063, 0.33],
        'S': [0.86, 1.0088, -0.0088, -0.0063, 0.33],
        'T': [0.9, 1.0363, 0, -0.0125, 0.33],
        'U': [0.96, 1.0637, 0, 0.0125, 0.33],
        'W': [1, 1.105, 0, 0, 0.33],
        'X': [0.92, 1.05, 0, 0, 0.33],
        'a': [0.96, 1.0088, 0, 0.0125, 0.33],
        'b': [1.1, 0.9812, -0.0088, 0, 0.33],
        'c': [0.96, 0.9813, 0, 0, 0.33],
        'd': [1.12, 0.995, 0, 0, 0.33],
        'e': [0.98, 0.9812, 0, 0, 0.35],
        'f': [1.08, 1.0225, 0, 0, 0.33],
        'g': [1.08, 0.9813, 0, 0.0063, 0.33],
        'h': [1.08, 0.995, 0, 0.0063, 0.33],
        'i': [1.14, 1.0225, 0, 0.025, 0.33],
        'k': [1.06, 1.0088, 0, -0.0188, 0.33],
        'l': [1.04, 0.9813, 0.035, -0.025, 0.33],
        'm': [1.08, 0.9675, 0, -0.0063, 0.35],
        'n': [1.08, 0.9812, 0, 0, 0.35],
        'o': [1.04, 0.9675, 0, 0, 0.33],
        'p': [1.1, 0.9812, -0.0088, 0, 0.33],
        'r': [1.1, 0.9812, 0, 0, 0.33],
        's': [0.84, 1.0225, 0, 0.0188, 0.33],
        't': [1.14, 1.0088, 0.035, 0.0125, 0.33],
        'u': [1.08, 0.9812, 0, 0.0063, 0.33],
        'w': [1.08, 1.0088, 0, 0, 0.33],
        'x': [0.98, 0.9813, 0, 0.0063, 0.35],
        'y': [1, 0.995, 0.0088, 0, 0.31],
    },
    'sans': {
        '-': [1.02, 1.0775, 0, 0, 0],
        '0': [1, 1.0362, 0.0088, 0, 0],
        '2': [1.04, 1.0088, 0, -0.0125, 0],
        '3': [1, 1.0363, 0, 0, 0],
        '7': [1, 1.0362, 0, 0, 0],
        ':': [1.04, 0.9812, 0, -0.0125, 0],
        'A': [0.98, 1.0775, 0.0088, -0.0063, 0],
        'B': [0.92, 1.0363, 0, -0.0125, 0],
        'D': [0.96, 1.0638, 0.0088, -0.0063, 0],
        'E': [0.86, 1.0638, 0, -0.0063, 0],
        'L': [0.96, 1.0638, 0, -0.0063, 0],
        'M': [1.06, 1.0775, 0, 0.0125, 0],
        'Q': [0.94, 1.0638, 0, 0, 0],
        'T': [0.9, 1.0913, 0, 0.0188, 0],
        'V': [0.94, 1.1462, 0, -0.0063, 0],
        'a': [0.96, 0.995, 0, 0, 0],
        'e': [0.98, 0.995, 0, 0, 0],
        'i': [1.22, 0.995, 0, -0.0063, 0],
        'l': [1.16, 1.0088, 0, -0.0063, 0],
        'm': [1.08, 1.0088, 0, 0, 0],
        'n': [1.08, 1.0088, 0, 0, 0],
        'o': [1.06, 0.9812, 0, -0.0063, 0],
        's': [0.86, 0.9812, 0, 0, 0],
        'w': [1.06, 1.0088, 0.0175, -0.0063, 0],
    },
}

# Source-specific changes to interletter spacing, indexed within each label.
KERNING = {
    'FPGA Resource Needed': {1: -0.0122, 4: 0.0116, 7: -0.024},
    'LLM Scale': {1: -0.0124, 3: -0.0125, 7: -0.0217},
    'FlightLLM': {2: -0.0105, 3: 0.011, 6: 0.0276},
    'EdgeLLM': {6: 0.0449},
    'AccLLM': {3: 0.0172},
    'ChatOPU': {2: 0.0113, 5: 0.0267},
    'Chen et al.': {4: 0.0441, 8: 0.0161, 10: -0.0125},
    'MambaOPU': {3: 0.012, 7: 0.0217},
    'Hummingbird': {4: 0.0102, 8: 0.0184},
    'Li et al.': {2: 0.0115, 4: 0.0245, 6: -0.0143, 8: 0.017},
    'Xiang et al.': {3: 0.0133, 6: 0.0297, 9: -0.0133, 11: 0.0171},
    'Hummingbird+': {4: -0.0219, 7: -0.0178, 11: 0.0188},
    '<200K LUT<': {5: -0.0278},
    'Looplynx': {3: -0.0217, 4: 0.0116, 5: 0.0103, 6: -0.0124},
    '50K LUT': {2: -0.0323, 6: -0.0371},
    '30B': {2: -0.0323},
    'Comparison between Existing Works': {5: -0.0156, 6: 0.0185, 14: -0.0112, 16: 0.0178, 24: 0.0194, 29: -0.0226, 32: -0.0212},
    'Hummingbird+ Solution:': {7: 0.0177, 8: -0.0172, 10: 0.0189, 18: -0.0111},
    'Large RAM+Lost-Cost FPGA+ Lightweight Accelerator': {2: -0.0192, 3: 0.017, 5: -0.0131, 9: -0.0211, 14: 0.0114, 18: 0.0119, 24: -0.0135, 29: 0.0132, 31: -0.0139, 39: -0.0102, 44: -0.0108, 45: 0.017, 46: -0.0221},
    'LLM': {1: -0.0193},
    'Quant': {4: 0.0262},
    'Prefill': {4: -0.0151},
    'FPGA': {2: 0.0121},
    'RAM': {1: 0.0119},
    'BOM': {2: 0.029},
    'Qwen3-30B-A3B': {7: 0.012},
    'GPTQ INT4': {2: -0.0123, 4: -0.0173},
    '~18 token/s': {7: -0.0101},
    'xczu2cg/xczu3eg': {4: 0.0105, 5: -0.0226, 6: 0.0196},
    'Specifications': {2: 0.0126, 13: 0.0109},
    'LLM era: New Workload Characteristics,': {7: -0.0126, 9: 0.0209, 15: -0.0151, 19: -0.0159, 23: 0.0202, 28: -0.019, 32: 0.0238, 34: 0.0108},
    'New Opportunities for FPGA': {2: 0.0153, 7: -0.0271, 11: -0.0147, 13: 0.0163, 14: -0.0114, 16: 0.0122, 23: -0.0239, 24: 0.0205},
    'MemRead': {3: -0.0123, 6: -0.0218},
    'Compute': {5: -0.0124, 6: 0.0231},
    'Dense LLM: Llama2-7B': {7: 0.0219, 11: 0.021},
    'MoE LLM: Qwen3-30B-A3B': {5: 0.0235, 7: 0.0225, 12: -0.0232, 14: 0.0228},
    '3.5GB/tk': {1: -0.0105, 3: -0.0144, 4: -0.0268},
    '4GB': {1: -0.0109},
    '1.5GB/tk': {1: -0.0105, 3: -0.0144, 4: -0.0268},
    '16GB': {2: -0.0189},
    '90MB': {2: -0.0175, 3: 0.0187},
    '33GOPs': {2: -0.0159},
    'Compute-Bound': {2: -0.0135, 4: -0.0247, 6: -0.0182, 12: -0.0169},
    'Bandwidth-Bound': {2: -0.0214, 4: 0.0103, 5: -0.0157, 7: -0.0104, 8: 0.0101, 10: -0.0133, 12: -0.0101},
    'Capacity-Bound': {3: -0.0269, 4: -0.0166, 7: -0.0159, 11: -0.0108},
}


# Natural em widths of the installed fonts, used by SVG textLength.
FONT_WIDTHS = {
    'DejaVu Serif': {' ': 0.3179, '$': 0.6362, '+': 0.8379, '-': 0.3379, '.': 0.3179, '/': 0.3369, '0': 0.6362, '1': 0.6362, '2': 0.6362, '3': 0.6362, '4': 0.6362, '5': 0.6362, '6': 0.6362, '7': 0.6362, '8': 0.6362, '9': 0.6362, '<': 0.8379, '=': 0.8379, 'A': 0.7222, 'B': 0.7349, 'C': 0.7651, 'D': 0.8018, 'F': 0.6938, 'G': 0.7988, 'I': 0.395, 'L': 0.6641, 'M': 1.0239, 'N': 0.875, 'O': 0.8198, 'P': 0.6729, 'Q': 0.8198, 'R': 0.7529, 'S': 0.6851, 'T': 0.667, 'a': 0.5962, 'c': 0.5601, 'd': 0.6401, 'e': 0.5918, 'f': 0.3701, 'g': 0.6401, 'i': 0.3198, 'k': 0.606, 'l': 0.3198, 'm': 0.9483, 'n': 0.644, 'o': 0.602, 'p': 0.6401, 'r': 0.478, 's': 0.5132, 't': 0.4019, 'u': 0.644, 'w': 0.856, 'x': 0.564, 'z': 0.5269, '~': 0.8379},
    'Liberation Sans': {' ': 0.2778, '+': 0.584, ',': 0.2778, '-': 0.333, '.': 0.2778, '0': 0.5562, '2': 0.5562, '3': 0.5562, '5': 0.5562, '7': 0.5562, ':': 0.2778, '<': 0.584, 'A': 0.667, 'B': 0.667, 'C': 0.7222, 'D': 0.7222, 'E': 0.667, 'F': 0.6108, 'G': 0.7778, 'H': 0.7222, 'K': 0.667, 'L': 0.5562, 'M': 0.833, 'N': 0.7222, 'O': 0.7778, 'P': 0.667, 'Q': 0.7778, 'R': 0.7222, 'S': 0.667, 'T': 0.6108, 'U': 0.7222, 'V': 0.667, 'W': 0.9438, 'X': 0.667, 'a': 0.5562, 'b': 0.5562, 'c': 0.5, 'd': 0.5562, 'e': 0.5562, 'f': 0.2778, 'g': 0.5562, 'h': 0.5562, 'i': 0.2222, 'k': 0.5, 'l': 0.2222, 'm': 0.833, 'n': 0.5562, 'o': 0.5562, 'p': 0.5562, 'r': 0.333, 's': 0.5, 't': 0.2778, 'u': 0.5562, 'w': 0.7222, 'x': 0.5, 'y': 0.5},
}


def draw_labels(root):
    for section, labels in LABELS.items():
        g = group(root, section + '-labels')
        for string, x, y, style, size in labels:
            transform = f'translate({x} {y})'
            if string == 'LLM Scale':
                transform += ' rotate(-90)'
            shear = .33 if style == 'italic' else 0
            transform += f' matrix(1 0 {-shear} 1 0 0)'
            label = element(g, 'text', transform=transform, aria_label=string,
                            font_family=FONTS[style], font_size=size)
            cursor = 0
            kerning = KERNING.get(string, {})
            for index, char in enumerate(string):
                cursor += kerning.get(index, 0)
                sx, sy, dx, dy, slant = OPTICAL_METRICS[style].get(
                    char, (1, 1, 0, 0, shear))
                left = cursor + dx + (slant - shear) * .3 + shear * dy
                width = FONT_WIDTHS[FONTS[style]].get(char, .55) * size * sx
                element(label, 'tspan', x=round(left*size, 3), y=round(dy*size, 3),
                        font_size=round(sy*size, 3), textLength=round(width, 3),
                        lengthAdjust='spacingAndGlyphs').text = char
                cursor += ADVANCES[style].get(char, .55)


def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    element(root,'title').text='Hummingbird+ solution for MoE-based LLM deployment'
    panels=group(root,'panel-backgrounds')
    rect(panels,0,0,w,h,PALETTE['paper'])
    for i,(x,u) in enumerate(zip(LAYOUT['panels'],LAYOUT['panels'][1:])):
        rect(panels,x,LAYOUT['top'],u-x,LAYOUT['bottom']-LAYOUT['top'],PALETTE['center' if i==1 else 'side'])
    workloads(root)
    board(root)
    rules=group(root,'specification-rules')
    for y in (142.65,376.85):
        line(rules,1149.2,y,1464,y,3.5)
    comparison(root)
    draw_labels(root)
    ET.indent(root)
    for label in root.iter("text"):
        label.text = None
        for span in label:
            span.tail = None
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
