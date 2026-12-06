"""Rebuild Figure 6 using editable SVG geometry. Coordinates are in reference pixels."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'ink': '#000000', 'panel': '#f8f8f8',
    'operator': '#f1f2f1', 'blue': '#dbedf3', 'violet': '#edeaf1',
    'rose': '#f1dcda', 'peach': '#fbebdd', 'green': '#ebf0df', 'pointer': '#bfbfbf'
}
FONTS = {'label': 'Inter', 'caption': 'Inter'}
LAYOUT = {
    'canvas': (2131, 528), 'panel': (23, 92, 859, 355),
    'matrix': (929.33, 54.42, 151.94, 33.04, 37.47),
    'resource_x': (1099.35, 1207.9, 1316.4, 1424.9),
    'stages_x': (1628, 1788.8, 1948.1), 'stage_y': 87.05, 'stage_pitch': 30.95,
    'circuit': (1582, 345.5, 514, 162.3),
}
# Center, width and baseline of each label can be adjusted independently.
def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name):
    return el(parent,'g',id=name)

def rect(g,x,y,w,h,color,stroke=0):
    return el(g,'rect',x=x,y=y,width=w,height=h,fill=PALETTE[color],
              stroke='black' if stroke else 'none',stroke_width=stroke,stroke_linejoin='round')

# Advances in ems retain the publication's label spacing with a Linux font.
ADVANCE = {' ': 0.214,
 '(': 0.322,
 ')': 0.322,
 '-': 0.3433,
 '.': 0.2417,
 '0': 0.57,
 '1': 0.57,
 '2': 0.548,
 '3': 0.57,
 '4': 0.57,
 '5': 0.57,
 '6': 0.571,
 '7': 0.57,
 '8': 0.57,
 '9': 0.57,
 'A': 0.666,
 'B': 0.598,
 'C': 0.595,
 'D': 0.69,
 'E': 0.524,
 'F': 0.524,
 'G': 0.681,
 'H': 0.71,
 'I': 0.285,
 'J': 0.4,
 'K': 0.62,
 'L': 0.523,
 'M': 0.857,
 'N': 0.69,
 'O': 0.7271,
 'P': 0.571,
 'Q': 0.737,
 'R': 0.595,
 'S': 0.539,
 'T': 0.524,
 'U': 0.69,
 'V': 0.619,
 'W': 0.95,
 'X': 0.618,
 'Y': 0.58,
 '_': 0.575,
 'a': 0.539,
 'b': 0.606,
 'c': 0.475,
 'd': 0.608,
 'e': 0.543,
 'f': 0.332,
 'g': 0.599,
 'h': 0.601,
 'i': 0.272,
 'k': 0.544,
 'l': 0.272,
 'm': 0.901,
 'n': 0.601,
 'o': 0.594,
 'p': 0.617,
 'q': 0.6,
 'r': 0.36,
 's': 0.436,
 't': 0.364,
 'u': 0.597,
 'v': 0.515,
 'w': 0.789,
 'x': 0.5,
 'y': 0.518}

# Optical spacing for labels with custom tracking in the paper.
TRACKING = {'(A) Interconnect overview of the scalar engine': (0.313, 0.669, 0.313, 0.224, 0.267, 0.595, 0.371, 0.536, 0.371,
                                                    0.461, 0.594, 0.595, 0.595, 0.536, 0.475, 0.368, 0.223, 0.58,
                                                    0.521, 0.55, 0.357, 0.521, 0.265, 0.539, 0.789, 0.228, 0.58,
                                                    0.327, 0.224, 0.369, 0.597, 0.541, 0.223, 0.433, 0.475, 0.521,
                                                    0.267, 0.521, 0.371, 0.208, 0.55, 0.595, 0.595, 0.265, 0.601),
 '(C) Resource': (0.322, 0.617, 0.322, 0.218, 0.599, 0.543, 0.417, 0.599, 0.599, 0.36, 0.479),
 'AXPY Dequant': (0.661, 0.618, 0.58, 0.58, 0.239, 0.7, 0.543, 0.616, 0.58, 0.539, 0.601),
 'AXPY Scale': (0.661, 0.618, 0.58, 0.58, 0.239, 0.539, 0.461, 0.539, 0.26),
 'Analysis': (0.661, 0.601, 0.537, 0.26, 0.518, 0.422, 0.279),
 'Attn-MLP': (0.661, 0.378, 0.36, 0.601, 0.343, 0.879, 0.5),
 'Compute Resources Used': (0.6, 0.599, 0.901, 0.618, 0.58, 0.379, 0.543, 0.217, 0.599, 0.543, 0.436, 0.58, 0.599,
                            0.379, 0.46, 0.543, 0.436, 0.22, 0.699, 0.439, 0.543),
 'DOT Dequant': (0.704, 0.743, 0.541, 0.219, 0.704, 0.559, 0.6, 0.599, 0.52, 0.601),
 'DOTActBuf': (0.697, 0.736, 0.538, 0.657, 0.477, 0.359, 0.598, 0.597),
 'GEMVEngine': (0.681, 0.535, 0.882, 0.619, 0.516, 0.598, 0.617, 0.259, 0.598),
 'MoE Update': (0.857, 0.594, 0.524, 0.214, 0.69, 0.618, 0.595, 0.524, 0.38),
 'Onehot2UInt': (0.727, 0.605, 0.543, 0.608, 0.605, 0.364, 0.575, 0.696, 0.275, 0.634),
 'Quant': (0.714, 0.597, 0.522, 0.595),
 'RMSNorm': (0.599, 0.86, 0.539, 0.72, 0.58, 0.36),
 'ResAdd': (0.595, 0.519, 0.427, 0.661, 0.595),
 'Router TopK': (0.595, 0.572, 0.597, 0.378, 0.524, 0.38, 0.214, 0.524, 0.594, 0.595),
 'Softmax1st': (0.521, 0.59, 0.332, 0.358, 0.901, 0.521, 0.498, 0.568, 0.427),
 'Softmax2nd': (0.524, 0.594, 0.332, 0.358, 0.904, 0.524, 0.5, 0.57, 0.595),
 'UGMul SiLU': (0.69, 0.689, 0.859, 0.597, 0.26, 0.214, 0.547, 0.262, 0.5)}

def text(g,x,y,value,size=15.4,italic=False,weight=400,left=False):
    """Place a live text run at its baseline with measured character advances."""
    advances = [size * ADVANCE.get(c,.55) for c in value]
    if value in TRACKING:
        advances[:-1] = [size*a for a in TRACKING[value]]
    cursor = x - .25 if left else x - sum(advances)/2 - .25
    origins = []
    for advance in advances:
        origins.append(f'{cursor:.2f}')
        cursor += advance
    caption = value.startswith(('(A)', '(B)', '(C)', 'in the scalar', 'Sharing circuits'))
    s = el(g,'text',x=' '.join(origins),y=y+.12,font_size=size,
           font_family=FONTS['caption' if caption else 'label'],font_weight=weight)
    if italic:
        s.set('transform',f'translate(0 {y}) skewX(-18.4) translate(0 {-y})')
    if caption or (italic and size>18 and value!='Compute Resources Used'):
        s.set('stroke','black')
        s.set('stroke-width',str(size*.025))
    s.text=value
    return s

def poly(g,points,closed=False,fill='none',stroke=2.2):
    return el(g,'polygon' if closed else 'polyline',points=' '.join(f'{x},{y}' for x,y in points),
              fill=fill,stroke='black' if stroke else 'none',stroke_width=stroke,
              stroke_linecap='round',stroke_linejoin='round')

def wire(g,*points,arrow=False,width=2.34,head=6.68):
    pts=list(points)
    if arrow:
        (x0,y0),(x,y)=pts[-2:]
        dx=(x>x0)-(x<x0)
        dy=(y>y0)-(y<y0)
        bx,by=x-head*dx,y-head*dy
        pts[-1]=(bx,by)
        poly(g,[(x,y),(bx+dy*head,by-dx*head),(bx-dy*head,by+dx*head)],True,'black',0)
    poly(g,pts,stroke=width)

# Name, frame, fill, baseline and horizontal label inset.
BLOCKS = [
    ('DOTActBuf',(117,29.25,132.6,52.2),'rose',60.79,20.55), ('GEMVEngine',(389.3,29.25,132.6,52.2),'rose',60.79,12.68),
    ('AXPYActBuf',(689.9,29.25,132.6,52.2),'rose',60.79,16.35),
    ('DOT Dequant',(295.6,113.2,143.9,47.2),'blue',142.38,15.65),('AXPY Dequant',(464.7,113.2,150.3,47.2),'blue',142.38,14.54),
    ('RMSNorm',(60.7,205,132.6,51.9),'blue',236.55,24.49),('ResAdd',(219.9,205,132.6,51.9),'blue',236.55,34.82),
    ('MoE Update',(379,205,132.7,51.9),'peach',236.55,15.35),('Softmax',(538.1,205,132.7,51.9),'violet',236.55,31.94),
    ('UGMul SiLU',(697.4,205,132.6,51.9),'peach',236.55,17.33),('RoPE',(60.7,291.4,132.6,51.9),'violet',322.96,45.29),
    ('Router TopK',(379,296.2,132.7,51.9),'peach',327.94,14.87),('AXPY Scale',(538.1,295.6,132.7,51.9),'violet',327.28,20.53),
    ('Quant',(392.5,395,132.7,41.7),'blue',421.53,40.45)
]
def dataflow(root):
    g=group(root,'scalar-engine')
    x,y,w,h=LAYOUT['panel']
    shadow=rect(g,x+7.05,y+7.1,w,h,'ink')
    shadow.set('filter','url(#shadow)')
    shadow.set('opacity','.606')
    rect(g,x,y,w,h,'panel')
    bus=group(g,'interconnects')
    def route(*p,arrow=True): wire(bus,*p,arrow=arrow)
    route((392.5,415.4),(42,415.4),(42,52.3),(114,52.3))
    route((249.6,52.3),(383.7,52.3))
    route((689.9,52.3),(526,52.3))
    route((450,81),(450,101.2),arrow=False)
    route((358,113),(358,101.2),(546.3,101.2),(546.3,113),arrow=False)
    route((358,160.3),(358,178.7))
    route((124.4,180.5),(760.9,180.5),arrow=False)
    for x in (124.4,283.6,442.7,601.8,760.9): route((x,180.5),(x,202.1))
    route((219.9,228.7),(195.5,228.7))
    route((379,228.7),(354.3,228.7))
    route((124.4,256.8),(124.4,289))
    route((145.5,256.9),(145.5,274.1),(241,274.1),(241,373.5),arrow=False)
    route((442.7,296),(442.7,259))
    route((601.7,256.8),(601.7,293.5))
    route((601.7,270.6),(491,270.6),(491,293.5))
    route((124.4,343.3),(124.4,373.5),(847.5,373.5),(847.5,146.2),(615,146.2),arrow=False)
    route((760.9,256.9),(760.9,373.5),arrow=False)
    route((456.8,373.5),(456.8,393))
    route((597.5,347.6),(597.5,415.1),(864.6,415.1),(864.6,52.3),(825.7,52.3))
    for i,(name,frame,color,baseline,label_inset) in enumerate(BLOCKS):
        b=group(g,f'block-{i+1}')
        rect(b,*frame,color,2.35)
        text(b,frame[0]+label_inset,baseline,name,18.31,left=True)
    for label,x,y in zip('ABCDEFGHIJKLMNOP',[143.1,302.8,461.9,620.3,780.8,202.6,359.4,96.6,454.3,513.6,617.3,149.1,212.5,728.4,822.1,615.5],
                          [199]*5+[215]*2+[285,290,290,290]+[367]*4+[409]):
        text(g,x,y,label,15.4,True,left=True)
    text(g,186.8,487.4,'(A) Interconnect overview of the scalar engine',24.60,left=True)

OPERATORS = [
    ('Softmax1st','MUL x1|ADD x3|ACC x1|EXP x2'),('Softmax2nd','ADD x1|DIV x1|EXP x1'),
    ('AXPY Scale','MUL x1'),('RoPE','MUL x2|ADD x1'),('UGMul SiLU','MUL x1|ADD x1|DIV x1'),
    ('MoE Update','MUL x1|ADD x1'),('Router TopK','DIV x1|ACC x1'),
    ('RMSNorm1st','ACC x1|SQRT x1|FP32Mul|FP32Add'),('RMSNorm2nd','MUL x2|DIV x1'),
    ('ResAdd','ADD x2'),('DOT Dequant','MUL x4|ADD x2'),('Quant','DIV x1')]
RESOURCE_COLORS = dict(MUL='blue',ADD='violet',ACC='peach',EXP='green',DIV='rose')

# Text insets from the left edges of matrix cells.
OPERATOR_INSETS = (37.1,34,38,58.7,35.4,33.7,33.4,31,27.9,50,29.3,54.7)
RESOURCE_INSETS = {'MUL':25.15,'ADD':25.15,'DIV':28.85,'ACC':26.6,
                   'EXP':27.9,'SQRT':22.7,'FP32Mul':20.7,'FP32Add':19.6}

def matrix(root):
    g=group(root,'operator-resource-matrix')
    text(g,968.5,35.7,'Operators',18.31,True,left=True)
    text(g,1199.8,35.7,'Compute Resources Used',18.31,True,left=True)
    wire(g,(1169.3,30.2),(1110.4,30.2),arrow=True)
    wire(g,(1440.7,30.2),(1522.6,30.2),arrow=True)
    x,top,w,h,pitch=LAYOUT['matrix']
    for i,(op,resources) in enumerate(OPERATORS):
        row=group(g,f'operator-{i+1}')
        y=top+i*pitch
        rect(row,x,y,w,h,'operator',1.6)
        text(row,x+OPERATOR_INSETS[i],y+21.20,op,left=True)
        for left,value in zip(LAYOUT['resource_x'],resources.split('|')):
            rect(row,left,y,101.3,h,RESOURCE_COLORS.get(value.split()[0],'panel'))
            text(row,left+RESOURCE_INSETS[value.split()[0]],y+21.20,value,left=True)
    poly(g,[(1328.6,409.2),(1351.7,409.2),(1340.3,388)],True,PALETTE['pointer'],0)
    for i,s in enumerate(['(B) Resources used','in the scalar engine']):text(g,(1363.6,1360.3)[i],395.8+i*22,s,18.31,left=True)
    poly(g,[(1515.5,460.8),(1541,471.3),(1515.5,482)],True,PALETTE['pointer'],0)
    for i,s in enumerate(['(C) Resource','Sharing circuits']):text(g,(1386.7,1374.3)[i],464.7+i*22,s,18.31,left=True)

def open_arrow(g,x,y,w,h):
    body=h*.255
    k=h*.23
    poly(g,[(x,y-body),(x+w-k,y-body),(x+w-k,y-h/2),(x+w,y),
            (x+w-k,y+h/2),(x+w-k,y+body),(x,y+body)],True,'white',2.5)

STAGES = [('Before Sharing',(12,11,5,3,4)),('Lv1 Attn-MLP Sharing',(9,6,3,2,2)),('Lv2 Intra-Attn Sharing',(6,5,2,1,2))]
def sharing(root):
    g=group(root,'temporal-resource-sharing')
    for x,y,s in [(1483.7,154.8,'Temporal'),(1477.7,176.9,'Occupancy'),(1489.7,198.8,'Analysis'),(1453.8,263.1,'Resource Sharing'),(1451.5,285,'Among Operators')]:
        text(g,x,y,s,18.31,True,left=True)
    open_arrow(g,1445.3,219.7,152.2,36.6)
    for i,(x,(title,counts)) in enumerate(zip(LAYOUT['stages_x'],STAGES)):
        stage=group(g,f'sharing-stage-{i}')
        for j,word in enumerate(title.split()):
            header_insets=((30.1,25.3),(36.6,11.8,19.1),(38.2,11.8,20.7))
            text(stage,x+header_insets[i][j],45-(11 if i else 0)+22*j,word,18.31,True,left=True)
        values=[f'{op} x{n}' for op,n in zip(('MUL','ADD','DIV','ACC','EXP'),counts)]+['SQRT x1','FP32Mul','FP32Add']
        for j,s in enumerate(values):
            y=LAYOUT['stage_y']+j*LAYOUT['stage_pitch']
            rect(stage,x,y,114.15,27.7,RESOURCE_COLORS.get(s.split()[0],'operator' if i==0 else 'panel'))
            inset=RESOURCE_INSETS[s.split()[0]] + 6.5
            if j<2 and counts[j]>=10: inset-=4.3
            text(stage,x+inset,y+18.72,s,left=True)
            if (i==1 and j<5) or (i==2 and j<4):
                for dx in ([129] if i==1 else [131.5,146.6]):
                    wire(stage,(x+dx,y+4),(x+dx,y+22.6),arrow=True,width=2.4)
        if i<2:open_arrow(stage,x+113.9,48.1,42.4,25.4)
    for y,target in [(286,244),(286,330)]:wire(g,(2070.3,y),(2070.3,target),arrow=True)
    t=text(g,2096,286,'Exclusively used',12.2,True)
    t.set('transform','rotate(-90 2096 286) '+t.get('transform'))

def circuit(root):
    g=group(root,'shared-fp16-circuit')
    rect(g,*LAYOUT['circuit'],'panel')
    def net(*pts,arrow=False):wire(g,*pts,arrow=arrow,width=1.5,head=5.9)
    for i,y in enumerate((373.1,396)):
        net((1574.9,y),(2111,y),arrow=True)
        text(g,1609.4,(366,390.5)[i],f'i_valid_{i}',12.15,True,left=True)
        text(g,2006.5,(366,390.5)[i],f'o_valid_{i}',12.15,True,left=True)
        for x in (1862.2,1890.6,1917.5,1969.2):
            rect(g,x,y-6.6,14.5,19.1,'violet',1.5)
            poly(g,[(x,y+2.4),(x+7.5,y+5.5),(x,y+8.8)],stroke=1.4)
        text(g,1948.1,(381.5,405.3)[i],'...',12.15,True,left=True)
    for x,y in [(1669,396),(1683.2,373.1),(1791.7,396),(1801.4,373.1)]:net((x,y),(x,411))
    for x,w,s in [(1611.1,144.4,'Onehot2UInt'),(1780.2,49.3,'OR')]:
        rect(g,x,410.9,w,22.9,'rose',1.55)
        text(g,1644.5 if s=='Onehot2UInt' else 1795.2,427.4 if s=='Onehot2UInt' else 426.4,s,12.15,True,left=True)
    net((1721.7,434),(1721.7,458))
    for i,y in enumerate((460.1,482.7)):
        net((1574.9,y),(1696,y),arrow=True)
        text(g,1610.3,(451.8,476.3)[i],f'i_data_{i}',12.15,True,left=True)
    poly(g,[(1699.8,447.7),(1734,460.1),(1734,485.4),(1699.8,497.8)],True,PALETTE['rose'],1.55)
    net((1734,473.1),(1847.5,473.1),arrow=True)
    net((1805.6,434),(1805.6,459.4),(1847.5,459.4),arrow=True)
    rect(g,1773.6,463.3,15.4,22.8,'violet',1.55)
    poly(g,[(1773.6,473.4),(1781.7,477.4),(1773.6,481)],stroke=1.45)
    rect(g,1784.2,441.8,31.6,11.5,'violet',1.55)
    poly(g,[(1790.8,442),(1795.5,447.4),(1800.3,442)],stroke=1.4)
    rect(g,1850.9,438.6,144.5,61,'blue',1.55)
    for y,s in [(465.9,'FP16 IP'),(480.7,'Blackbox')]:text(g,1903.3 if s=='FP16 IP' else 1898.4,y,s,12.15,True,left=True)
    net((1995.4,470.5),(2110.2,470.5),arrow=True)
    for y,s in [(445.1,'o_data_0'),(463.2,'o_data_1')]:text(g,2018.7,y,s,12.15,True,left=True)

def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    defs=el(root,'defs')
    blur=el(defs,'filter',id='shadow',x='-5%',y='-10%',width='115%',height='125%')
    el(blur,'feGaussianBlur',stdDeviation=3.6)
    rect(root,0,0,w,h,'paper')
    for panel in (dataflow,matrix,sharing,circuit):panel(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
