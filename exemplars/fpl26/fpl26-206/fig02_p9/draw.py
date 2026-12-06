"""Parametric reconstruction of the SkipOPU architecture overview."""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", low="#f5f5f5", high="#f8cecc",
               host="#eeeeee", stage="#dae8fc", bus="#ffcc99", core="#9ecbe1",
               pe="#fff2cc", port="#d5e8d4", frame="#36393d", gray="#808080",
               coffee="#303846", coral="#ed4b2b", gold="#f8bf3c", orange="#ed8e24", red="#e55b2d")
FONTS = dict(serif="Nimbus Roman", page="Liberation Serif", sans="Liberation Sans")
LAYOUT = dict(width=1823, height=832, host=(110.7,200.9,270.8,591.5),
              high=(718.8,119.6,913.4,182.9), low=(665.6,268.7,1034.2,543.5),
              stage_top=391.6, stage_pitch=83.9, stage_size=(121.8,57.2),
              fifo_pitch=47.3, outline=3.4)
STAGES = [(("Model","Configuration"),("Model","Parameters")),
          (("Graph-level","IR"),("Mix-precision","Quantization")),
          (("Layer","Grouping"),("Matrix","Slicing")),
          (("Operator","Fusion"),("Memory","Allocation")),
          (("Instruction","Generation"),None)]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent,'g',id=name)


def color(key):
    return PALETTE.get(key,key)


def box(g,x,y,w,h,fill='paper',stroke='ink',sw=None,rx=0):
    return node(g,'rect',x=x,y=y,width=w,height=h,rx=rx,fill=color(fill),stroke=color(stroke),
                stroke_width=LAYOUT['outline'] if sw is None else sw)


def path(g,d,fill='none',stroke='ink',sw=1):
    return node(g,'path',d=d,fill=color(fill),stroke=color(stroke),stroke_width=sw)


def line(g,x,y,X,Y,sw=1,stroke='ink'):
    return path(g,f'M{x} {y} L{X} {Y}',stroke=stroke,sw=sw)


def ellipse(g,x,y,rx,ry,fill='paper',stroke='ink',sw=1):
    return node(g,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=color(fill),stroke=color(stroke),stroke_width=sw)


def label(g,x,y,value,size=40.6,face='serif',rotation=0):
    t=node(g,'text',x=x,y=y,font_family=FONTS[face],font_size=size,text_anchor='middle')
    if rotation:
        t.set('transform',f'rotate({rotation} {x} {y})')
    t.text=value
    return t


def directed(g,x,y,X,Y,hollow=False,double=False,shaft=1.5,head=8,length=14):
    """Arrow in a local coordinate system, rotated to the given endpoints."""
    dx,dy=X-x,Y-y
    n=math.hypot(dx,dy)
    a=node(g,'g',transform=f'translate({x} {y}) rotate({math.degrees(math.atan2(dy,dx))})')
    if hollow:
        left=f'L{length} {shaft} L{length} {head} L0 0 L{length} {-head} L{length} {-shaft}' if double else f'L0 {shaft} L0 {-shaft}'
        path(a,f'M{n} 0 L{n-length} {head} V{shaft} H{length if double else 0} {left} H{n-length} V{-head} Z','paper','frame',1)
    else:
        line(a,0,0,n-length*.45,0,shaft)
        path(a,f'M{n} 0 l{-length} {-head} l{length*.27} {head} l{-length*.27} {head} Z','ink','none')


def logos(g):
    cup=group(g,'coffee-mark')
    for d in ['M135 230 H168 V236 C168 258 135 260 135 237 Z','M169 233 Q180 232 174 242 Q172 246 167 245','M130 260.3 H173']:
        p=path(cup,d,'paper' if d.endswith('Z') else 'none',stroke='coffee',sw=4.8)
        p.set('stroke-linecap','round'); p.set('stroke-linejoin','round')
    for x,y in [(148,219),(158,211)]:
        for d in [f'M{x-4} {y} h8',f'M{x} {y-4} v8']:
            path(cup,d,stroke='coffee',sw=3.5).set('stroke-linecap','round')
    verts=[(188,234),(207,208),(232,213),(245,236),(229,263),(199,260),(202,226),(227,248)]
    for i,j in [(0,1),(0,5),(0,6),(1,2),(1,6),(2,3),(2,6),(2,7),(3,4),(3,7),(4,5),(4,7),(5,6),(5,7),(6,7)]:
        line(g,*verts[i],*verts[j],1.8)
    for x,y in verts: ellipse(g,x,y,2.4,2.4,'ink','none')
    path(g,'M288 247 A18.5 18.5 0 1 1 288 222 L302 235',stroke='coral',sw=5.3)
    ellipse(g,293,242.5,2.7,2.7,'coral','none')
    for d,c in [('M311 225 L342 207.5 365 220.7 357 226 342 217 319 231 Z','gold'),
                ('M311 225 L319 230 319 239 311 234 Z','red'),('M319 230 L342 216.5 342 226 334 231 334 237 341 233 349.5 238 342 243 334 239 334 265 326 260 326 235 319 239 Z','orange'),
                ('M326 234 L334 229.5 V265 L326 260 Z','red'),('M342 216.5 L357 225 357 234 342 225 Z','red'),('M357 225 L365 220.7 365 230 357 234 Z','orange'),
                ('M334 231 L342 226 342 234 334 239 Z','orange'),('M334 239 L342 244 342 252 334 247 Z','red'),
                ('M342 244 L349.5 238 349.5 247 342 252 Z','gold'),('M334 247 L342 252 342 260 334 265 Z','orange')]:
        path(g,d,c,'none')


def host_panel(root):
    g=group(root,'cpu-host')
    box(g,*LAYOUT['host'],'host','frame',1.65)
    line(g,111,280.5,381,280.5,1.6)
    logos(group(g,'framework-marks'))
    neural=group(g,'model-network')
    layers=[[(155,y) for y in (304.5,336,364.5)],[(183.6,y) for y in (304.5,324.5,344.5,364.5)],[(212,336)]]
    for left,right in zip(layers,layers[1:]):
        for u in left:
            for v in right: line(neural,*u,*v,.85,'gray')
    for layer in layers:
        for p in layer: ellipse(neural,*p,7.3,7.3,sw=1.6)
    db=group(g,'parameter-store')
    path(db,'M289.4 304.3 V362 C289.4 372 339.5 372 339.5 362 V304.3 Z','paper','frame')
    for y in [319,334,349]: path(db,f'M289.4 {y} c0 10.7 50.1 10.7 50.1 0',stroke='frame')
    ellipse(db,314.4,304.3,25,7.8,stroke='frame')
    ellipse(db,339,352.5,16.8,16.8,stroke='frame')
    path(db,'M339 339.5 V365 M327 352.5 L339 365 L351 352.5',stroke='frame')
    for i,pair in enumerate(STAGES):
        y=LAYOUT['stage_top']+i*LAYOUT['stage_pitch']
        for j,words in enumerate(pair):
            if not words: continue
            x=[116.5,251.8][j]
            block=group(g,f'host-stage-{i+1}-{j+1}')
            box(block,x,y,*LAYOUT['stage_size'],'stage','frame',1)
            ys=[[413,436],[493.5,521],[577,604],[663,690],[748,775]][i]
            if i==0 and j==1: ys=[409,436]
            if i==2 and j==1: ys=[579,605.5]
            if i==2 and j==0: ys=[575,602]
            if i==3 and j==1: ys=[659.6,687]
            for word,base in zip(words,ys): label(block,x+59.3,base-.15,word,20.25)
            if i<4: directed(block,x+60.9,y+57.2,x+60.9,y+84,head=8,length=15)
    sheet=group(g,'instruction-stream')
    for x,y in [(273.2,717.7),(262,725.4)]:
        path(sheet,f'M{x} {y} h74 l27 27 v34 h-101 z','paper','ink',2.6)
        path(sheet,f'M{x+74} {y} v27 h27',sw=2.6)
    for x,y,s in [(300.8,751,'01010'),(297.6,775,'10101')]:
        label(sheet,x,y,s,20,'sans')
    directed(sheet,312.7,701,312.7,725.5)
    directed(g,239,761.3,262,761.3)
    label(g,436,239.7,'CPU'); label(g,436,290.6,'Host')


def memory_interfaces(root):
    g=group(root,'host-memory-interfaces')
    for x,y,c,word in [(388.2,366.8,'host','DDR'),(391.6,499,'bus','MIG')]:
        for i in range(3): box(g,x+i*6.8,y+i*6.8,135.4,67.7,c,'frame' if i==2 else 'gray',1.55)
        label(g,x+78.6, y+59.1,word)
    for a in [(467.6,448,467.6,499),(366,770,408,770),(541,549.6,581,549.6),(544,760,584,760)]:
        directed(g,*a,True,True,3,6.5,11)
    box(g,408.4,725.8,135.7,67.7,'bus','frame',1.5)
    label(g,473,771.5,'PCIe')
    directed(g,560.7,137.3,560.7,752,True,True,3.3,6.7,12.5)
    directed(g,566.5,167.2,752.5,167.2,True,True,3.3,6.7,12.5)
    label(g,642,155,'PCIe')
    label(g,525.2,238.8,'PCIe',40,rotation=90)
    box(g,584.6,199.7,67.7,610.6,'bus','frame',3.4)
    label(g,602.7,502.1,'AXI-based Interconnect',40.65,'sans',90)


def dma_fifos(root):
    g=group(root,'high-frequency-dma')
    box(g,752.6,133.2,847.9,67.8)
    label(g,1175.5,179,'HBM')
    for x,w,s in [(766.2,233.1,'DMA Write'),(1309.8,263.5,'DMA Read')]:
        box(g,x,214.4,w,47.6)
        label(g,x+w/2-1.2,250.1,s,33.4)
    label(g,1163.6,287,'High frequency domain',34)
    for read in [False,True]:
        for i in range(4):
            x=(1363.6 if read else 811.7)+i*LAYOUT['fifo_pitch']
            lane=group(root,f'{"read" if read else "write"}-fifo-{i+1}')
            y,sgn=(394,-1) if read else (289,1)
            path(lane,f'M{x-13.5} {y+102.5*sgn} V{y} h27 v{102.5*sgn}',sw=1.7)
            for n in range(1,4):
                divider_y = y + sgn*27.1*n + (1.6 if read else 0)
                line(lane,x-13,divider_y,x+13,divider_y,.95)
            for a,b in ([(265,292),(394,471)] if read else [(289,263),(410,383)]):
                directed(lane,x,a,x,b,head=7.9,length=15)
    label(g,1275,361.6,'Chunk'); label(g,1274.5,412.6,'FIFO')
    for y,s in [(345,'Low'),(392.5,'frequency'),(442.5,'domain')]: label(g,1627.2,y,s,34)


def accelerator(root):
    g=group(root,'low-frequency-datapath')
    for a in [(652.4,412.5,705,412.5),(701.7,534.4,652.5,534.4),
              (652.4,637.6,705,637.6),(652.4,759.4,705,759.4),
              (1226,526,1192.4,526),(1350.2,527.6,1304.3,527.6)]:
        directed(g,*a,True,shaft=8,head=17,length=12.5)
    for a in [(872.6,482,872.6,452),(766.4,600,766.4,574),(887.6,600,887.6,572),
              (742.5,704,742.5,675),(956,534.4,988.8,534.4),
              (989.4,642.7,956,642.7),(1192.4,641,1222.5,641),(1259.5,678,1259.5,702)]:
        directed(g,*a)
    line(g,766.4,703,766.4,676,1.5)
    for a,b in [(702,676),(677,702)]: directed(g,887.6,a,887.6,b,head=4.3,length=12)
    path(g,'M1439.3 705 V605 H1425.7 L1447.7 581.5 L1469.7 605 H1456.2 V705 Z','paper','ink',1.7)
    path(g,'M1545 520.2 H1606 Q1624 520.2 1624 539 V635.6 H1634 L1615.5 655.7 L1597 635.6 H1607 V540 Q1607 537.6 1604 537.6 H1545 Z','paper','ink',1.7)
    path(g,'M1589.9 753.2 H1570.6 V738.5 L1548.6 759.5 L1570.6 780.5 V765.8 H1589.9 Z','paper','ink',1.7)
    blocks=[('instruction',705.1,375.4,74.4,74.6,'port',['inst'],426),
            ('npe',701.8,482,253.6,91.4,'core',['Tile-based','NPE'],517.2),
            ('input-feature-map',705.1,600.5,74.4,74.4,'port',['ifm'],649.5),
            ('partial-sum',820.1,600.5,135.3,74.4,'port',['psum'],649.5),
            ('pe-array',989.4,339.7,202.9,338.5,'pe',['Mixed-','Precision','PE Array'],473.5),
            ('kernel',1229.6,488.7,74.4,74.5,'port',['ker'],537.8),
            ('bm',1229.6,604,74.4,74.3,'port',['bm'],653),
            ('hbm-buffer',1350.3,471.8,194.9,108.3,'paper',['HBM/','HBM+BUF'],514),
            ('global-buffer',705.1,703.7,622.5,94.8,'paper',['Global Buffer'],764.6)]
    for name,x,y,w,h,c,words,base in blocks:
        block=group(g,name)
        box(block,x,y,w,h,c)
        for i,s in enumerate(words):
            b=base+51*i
            if name=='pe-array' and i: b-=3.5
            label(block,x+w/2-(0 if name=='hbm-buffer' else 1.65),b-.1,s,33.9 if name=='hbm-buffer' else 40.6)
    path(g,'M786.5 410.9 H979.3 L945.4 449.8 H820.4 Z','paper','ink',3.4)
    label(g,876,439.8,'DEMUX',34)
    kv=group(g,'kv-inversion-buffer')
    for i in [2,1,0]: box(kv,1344.7+10.2*i,705.4+6.8*i,185.9,79.6)
    label(kv,1435.5,734,'KV INV',34); label(kv,1435.5,785,'BUF',34)
    box(g,1589.8,666.5,50.8,135.4)
    for x,X in [(1601.6,1628.7),(1628.7,1601.6)]:
        path(g,f'M{x} 678.3 V722.1 L{X} 749.5 V793.3',sw=3.4)
    label(g,1651.6,750.3,'XBar',40,rotation=90)


def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    bg=group(root,'page-and-clock-domains')
    box(bg,0,0,w,h,'paper','none')
    label(bg,88.4,45.8,'SkipOPU',37,'page'); label(bg,1795.5,45.5,'9',32.5)
    box(bg,*LAYOUT['low'],'low','none',rx=39)
    box(bg,*LAYOUT['high'],'high','none',rx=27.5)
    host_panel(root)
    memory_interfaces(root)
    dma_fifos(root)
    accelerator(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
