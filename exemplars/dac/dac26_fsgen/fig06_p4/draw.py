"""Generate the editable FSGen hardware-generation flow at the reference scale."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'white':'#ffffff', 'ink':'#000000', 'outline':'#3a3838', 'input':'#fbe6d4',
    'analysis_panel':'#fff1c9', 'analysis':'#fde694', 'flow':'#b6c6ea',
    'flow_edge':'#44536a', 'generator_panel':'#c7e4b3', 'generator':'#e2f1d9',
    'cache':'#d3f4f1', 'hardware':'#dae2f5', 'signal':'#fdd960',
    'key':'#ee939e', 'query':'#acd68e', 'score':'#91acdf', 'adder':'#4c78cb',
}
FONTS = {'serif':'Liberation Serif'}
LAYOUT = {'canvas':(1020,561), 'analysis':(20.9,107,524.5,168.6,28),
          'generator':(20.9,369.7,896.7,170.4,28), 'detail':(576.4,153.4,414,213.1,35)}
# Stage entries contain box geometry, text lines and first baseline.
ANALYSIS = [
    ('fused',(45.3,116,168,90.4,15),['Fused Operator','Dataflow','Analysis'],143),
    ('sparse',(45.3,214.4,168,50,8),['Sparse Set','Analysis'],234),
    ('tiling',(262.7,131,106.9,125.2,17),['Tiling','Analysis'],188),
    ('topology',(411.1,131,124.7,125.2,21),['PE,','Network,','Memory','Topologies'],163),
]
GENERATORS = [
    ('pe-array',(28,385.9,148.7,50.3,8),['PE Array','Generation'],406),
    ('memory',(225.6,376.2,134,50.2,8),['Memory','Generation'],396),
    ('sparsity',(408.1,376.2,134,50.2,8),['Sparsity','Generation'],396),
    ('controller',(588.9,376.2,134,50.2,8),['Controller','Generation'],396),
    ('top-level',(771.9,376.2,122.3,50.2,8),['Top-Level','Generation'],396),
]
TEMPLATES = [
    ('pe',(31.1,473.5,148.7,63.6,10),['PE Array','Templates'],500),
    ('sram',(228.8,473.5,134,63.6,10),['SRAM IP /','Templates'],500),
    ('sparse',(411.2,473.5,134,63.6,10),['Sparse','Templates'],500),
    ('dma',(582.4,473.5,134,63.6,10),['DMA','Templates'],500),
    ('testbench',(775.1,473.5,122.2,57.7,9),['Testbench','Generation'],497),
]

def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name):
    return el(parent,'g',id=name)

def rect(p,x,y,w,h,r,fill,edge='outline',sw=1.05):
    return el(p,'rect',x=x,y=y,width=w,height=h,rx=r,fill=PALETTE[fill],
              stroke=PALETTE[edge],stroke_width=sw)

def label(p,x,y,value,size=20.84,anchor='middle',bold=False):
    t=el(p,'text',x=x,y=y,font_family=FONTS['serif'],font_size=size,text_anchor=anchor,
         font_weight='bold' if bold else 'normal')
    t.text=value

def box(p,name,geom,lines,y,fill,edge='outline',size=20.84,leading=25,bold=False):
    g=group(p,name)
    rect(g,*geom,fill,edge)
    for i,s in enumerate(lines):
        label(g,geom[0]+geom[2]/2,y+i*leading,s,size,bold=bold)

def poly(p,pts,fill,edge,sw=1.05):
    return el(p,'polygon',points=' '.join(f'{x},{y}' for x,y in pts),
              fill=PALETTE[fill],stroke=PALETTE[edge],stroke_width=sw)

def arrow(p,x,y,length,width,angle=0,head=None,fill='flow',edge='flow_edge'):
    """Block arrow with its tail centered at (x,y)."""
    h=width/2
    neck=length-(head if head is not None else h)
    pts=[(0,-h/2),(neck,-h/2),(neck,-h),(length,0),(neck,h),(neck,h/2),(0,h/2)]
    poly(p,pts,fill,edge).set('transform',f'translate({x} {y}) rotate({angle})')

def path(p,d,**attrs):
    return el(p,'path',d=d,fill='none',stroke=PALETTE['ink'],stroke_width=1,**attrs)

def analysis(p):
    g=group(p,'specifications')
    for name,geo,s in [('specs',(20.9,20.9,261.9,43.4,7),'High-Level Specs'),
                       ('constraints',(343.3,20.9,159,43.4,7),'Constraints')]:
        box(g,name,geo,[s],51,'input','ink',25.0,bold=True)
    for x in (149.7,424.1):
        arrow(g,x,71.8,24.6,32.8,90,12.3)
    g=group(p,'design-analysis')
    rect(g,*LAYOUT['analysis'],'analysis_panel','ink')
    for item in ANALYSIS:
        box(g,*item,'analysis')
    for x,y in [(221.6,161.3),(221.6,235),(374.7,194.2)]:
        arrow(g,x,y,32.8,32.8)
    for x,y,tx,s in [(80.2,290.1,115.3,'PE Array'),(253.8,290.1,290.6,'Sparsity'),(427.6,289.6,451.8,'L1/Cache')]:
        arrow(g,x,y,353.8-y,33.3,90)
        for j,line in enumerate([s,'Config']):
            label(g,tx,312+j*22,line,18.75,'start')

def generation(p):
    g=group(p,'rtl-generation')
    rect(g,*LAYOUT['generator'],'generator_panel','ink')
    for item in GENERATORS:
        box(g,'generate-'+item[0],*item[1:],'generator')
    for item in TEMPLATES:
        box(g,'template-'+item[0],*item[1:],'generator' if item[0]=='testbench' else 'cache')
    for x in (186.4,367.6,552.3,732.8):
        arrow(g,x,419.4,33,33)
    for x in (113.1,291.7,480.1,647.7):
        arrow(g,x,466.4,32.9,32.9,-90)
    plus=[(-4.6,-14.5),(4.6,-14.5),(4.6,-4.6),(14.5,-4.6),(14.5,4.6),(4.6,4.6),(4.6,14.5),(-4.6,14.5),(-4.6,4.6),(-14.5,4.6),(-14.5,-4.6),(-4.6,-4.6)]
    poly(g,plus,'flow','flow_edge').set('transform','translate(833.4 446.7)')
    poly(g,[(937.7,494.1),(975,494.1),(975,404.8),(967.6,404.8),(982.3,390.1),(997,404.8),(989.7,404.8),(989.7,508.9),(937.7,508.9)],'flow','flow_edge')

def overview(p):
    g=group(p,'attention-datapath')
    for s,y in [('V',46.8),('K',76.1),('Q',109.1)]:
        label(g,589.5,y,s,20.84,'start')
    for d in ['M614.5 39.2H698.6 M787.5 39.6H913.8','M614.5 71.2H707.5V90','M614.5 102H646',
              'M690 122.8H749','M788.1 111V74.8H794','M897 75H905.5V43H914']:
        path(g,d)
    for x,y in [(688.8,39.2),(688.8,71.2),(913,39.6),(913,43),(746.5,122.8),(793.7,74.8)]:
        path(g,f'M{x-7} {y-3.7}l7 3.7 -7 3.7')
    for name,geom,lines,y,col in [
        ('v-cache',(698.6,27,88.9,24.5,4),['VCache'],46,'cache'),
        ('kq-cache',(646.1,89.6,94.3,33.2,5.5),['KQCache'],113,'cache'),
        ('score',(749.2,110.6,77.8,24.5,4),['Score'],130,'hardware'),
        ('softmax',(794.1,51.4,103.2,47.1,8),['Online','Softmax'],70,'hardware'),
        ('out',(913.8,27,60.2,32.2,5),['Out'],50,'hardware'),
        ('s-cache',(903.4,68.3,94.2,24.6,4),['SCache'],88,'cache'),
        ('dma-controller',(893.4,102.6,106.1,46.1,8),['DMA &','Controller'],120,'hardware')]:
        box(g,name,geom,lines,y,col,'ink',18.75 if name=='kq-cache' else 20.84)
    path(g,'M749 122.8L658 143.5 M827 122.8L893.4 141 M923 149L940 153.4',stroke_dasharray='4 3')

def detail(p):
    g=group(p,'pe-array-detail')
    rect(g,*LAYOUT['detail'],'white','ink')
    for s,y,col in [('K',192,'key'),('Q',215,'query'),('S',237,'score')]:
        label(g,590.8,y,s,18.75,'start')
    def token(x,y,col,w=12.4,h=6.3):
        rect(g,x,y,w,h,0,col)
    for x,y,col in [(619.4,179.2,'key'),(620,205.2,'query'),(620,226.9,'score')]:
        token(x,y,col)
    def signal(x,y,l=15,w=13,angle=0):
        arrow(g,x,y,l,w,angle,fill='signal',edge='outline')
    for y in [179.7,196.7,211.6,226.8]:
        for i in range(2):
            for j in range(2):
                token(657+i*12.5,y+j*6.1,'query',12.5,6.1)
        signal(685.5,y+4.6 if y in (196.7,211.6) else y+5.6, w=14.8)
    for y in [192.6,209.1,223.1,240]:
        token(749.8,y,'query')
        signal(765.2,y+3)
    for x,y,w,h in [(700.6,164.6,15.2,95.3),(783.5,165.8,16.4,114.7)]:
        rect(g,x,y,w,h,2.7,'white')
        label(g,x+w/2,y+h/2+7,'X',21)
    signal(720,216.1)
    for y,tip in [(171.2,192.3),(265.7,283.4)]:
        for x in [942.8,876.8]:
            poly(g,[(799.9,y),(x+3.1,y),(x+3.1,tip-4.7),(x+5.6,tip-4.7),(x,tip),(x-5.6,tip-4.7),(x-3.1,tip-4.7),(x-3.1,y+5.8),(799.9,y+5.8)],'signal','outline')
        path(g,f'M813.8 {y}v5.8')
    for row,y in enumerate([192.2,283.6]):
        for col,x in enumerate([852.4,919.5]):
            dy=-0.5 if col else 0
            box(g,f'pe-{row}-{col}',(x,y+dy,50,50,8),['PE',f'({row},{col})'],y+21.7+dy,'hardware',size=14.6,leading=17.2)
        cy=218 if row==0 else 312.5
        token(821.5,cy-3.2,'key')
        signal(836,cy)
        signal(904.5,cy,l=14)
        outy=257 if row==0 else 356.2
        signal(924.5,outy,l=33,w=11)
        token(959.1,outy-3.1,'score')
        branch_y = 245.2 if row == 0 else 337.8
        signal(887.7 if row == 0 else 885.3,branch_y,13.7,14,50)
        signal(934.8 if row == 0 else 932.9,branch_y,13.7,14,132)
        cx,ay=(910,253.1) if row==0 else (909,355.7)
        el(g,'circle',cx=cx,cy=ay,r=10.5,fill='none',stroke=PALETTE['adder'])
        path(g,f'M{cx-5.6} {ay}h11.2 M{cx} {ay-5.6}v11.2')
    for i,s in enumerate(['K - Systolic','S - Multicast Reduce','Q - Multicast-Cbar','Group Sparsity:','PHI(nn) = {f(Q(nn,n))}']):
        label(g,596.3,259+i*25,s,20.84,'start')

def main():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    el(svg,'title').text='FSGen hardware generation flow'
    rect(svg,0,0,w,h,0,'white','white',0)
    analysis(svg)
    generation(svg)
    overview(svg)
    detail(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
