"""Editable, standalone reconstruction of the two-row legalization pipeline."""
from math import cos, exp, hypot, pi, sin, sqrt
from pathlib import Path
from random import Random
import xml.etree.ElementTree as ET

PALETTE = dict(ink='#000000', paper='#ffffff', io='#f4f5f4', prep='#edf2f9',
               opt='#ebf5eb', prep_edge='#8daad6', opt_edge='#7db87d',
               prep_text='#6b8dbf', opt_text='#5a9e5a', sub='#656665',
               cycle='#f9faf9', gray='#545554', blue='#90b4d2', pink='#ffc3c3',
               green='#c3ffc3', filler='#f7f7f7', wall='#3f3f3f')
FONTS = dict(sans='DejaVu Sans', math='DejaVu Serif')
LAYOUT = dict(width=2071, height=644, flow_y=444.95, stage_y=371, stage_h=147.9,
              mesh_center=(1521.5,130), mesh_radius=(167.5,71.5), resolution=80)
STAGES = [
    ('preparation',356.2,229.9,['Preparation'],['padding +','shrinking']),
    ('mosaic-construction',648.8,250.7,['Mosaic','Construction'],['incremental','insertion']),
    ('mftb',962.2,209,['MFTB'],['topology','extraction']),
]
MACRO_COLORS = ['#d7d8a5','#aaac60','#b8e9b3','#7fc9bd','#a2bab6',
                '#7391bd','#c8bdad','#72f5bc','#d7e559','#c3946e']
# Screen-space positions of corresponding macro instances in the two placements.
MACROS = [
    [(149.4,55),(99.1,86.6),(145.3,88.6),(190.9,90.4),(50.3,106.9),
     (159.7,122.9),(204.6,129.4),(40.7,141.8),(203.8,167.6),(86.8,174.1)],
    [(1935.7,48.8),(1882.9,85.4),(1933,87.9),(1983.5,88.6),(1832.5,104.4),
     (1940,127.7),(1990.7,127.4),(1822.2,143.6),(1989.8,166.9),(1873.3,173.6)]
]


def el(parent, tag, **attrs):
    def fmt(v):
        return f'{v:.3f}'.rstrip('0').rstrip('.') if isinstance(v,float) else str(v)
    return ET.SubElement(parent,tag,{k.replace('_','-'):fmt(v) for k,v in attrs.items()})


def group(p, name, **attrs):
    return el(p,'g',id=name,**attrs)


def box(p,x,y,w,h,fill,stroke='none',sw=1,**attrs):
    return el(p,'rect',x=x,y=y,width=w,height=h,fill=fill,stroke=stroke,stroke_width=sw,**attrs)


def line(p,x,y,X,Y,c,w):
    el(p,'line',x1=x,y1=y,x2=X,y2=Y,stroke=c,stroke_width=w)


def polygon(p,pts,fill,**attrs):
    el(p,'polygon',points=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts),fill=fill,**attrs)


def label(p,x,y,s,size,color='#000000',font='sans',**attrs):
    el(p,'text',x=x,y=y,font_family=FONTS[font],font_size=size,fill=color,
       text_anchor='middle',**attrs).text=s


def arrow(p,x,y,X,Y,color='#000000',width=1.85,head=10):
    d=hypot(X-x,Y-y); u,v=(X-x)/d,(Y-y)/d
    bx,by=X-u*head,Y-v*head
    line(p,x,y,bx+u,by+v,color,width)
    polygon(p,[(X,Y),(bx-v*head/2,by+u*head/2),(bx+v*head/2,by-u*head/2)],color,
            stroke=color,stroke_width=.7,stroke_linejoin='round')


def workflow(p):
    c=PALETTE
    for name,x,w,title,key in [('preprocessing',308,900.8,'Preprocessing (done once)','prep'),
                               ('optimization',1269.5,493.1,'Iterative Optimization','opt')]:
        g=group(p,name)
        box(g,x,314,w,308.3,c[key],c[key+'_edge'],1.7,rx=14,stroke_dasharray='6.7 3.15')
        label(g,0,0,title,26.45,c[key+'_text'],
              transform=f'translate({x+w/2-2.5:.2f} 593) skewX(-11)')
    for name,x,w,title,sub in STAGES:
        g=group(p,name)
        box(g,x,LAYOUT['stage_y'],w,LAYOUT['stage_h'],c['paper'],c['ink'],2.2)
        for i,s in enumerate(title):
            label(g,x+w/2,(411 if len(title)==2 else 428)+i*35,s,30.95)
        for i,s in enumerate(sub):
            label(g,x+w/2,469+i*30,s,26.4,c['sub'])
    for name,x,s in [('input',21.8,'Analytical'),('output',1808.5,'Legal')]:
        g=group(p,name)
        polygon(g,[(x+21,371),(x+240.3,371),(x+219.3,518.9),(x,518.9)],c['io'],
                stroke=c['ink'],stroke_width=2.2)
        label(g,x+120,436,s,30.95)
        label(g,x+120,471,'Floorplan',30.95)
    g=group(p,'optimization-cycle')
    for x,y,w,h in [(1317.4,345.65,397.1,198.55),(1324,352,384.1,185.8)]:
        box(g,x,y,w,h,c['paper'],c['ink'],2.45)
    for x,y,lines in [(1329.8,358.3,['TBMF','Forward']),(1538.9,358.3,['ℓ² Loss']),
                      (1329.8,468.2,['Adam','Update']),(1538.9,468.2,['Autograd'])]:
        box(g,x,y,163.2,63.4,c['cycle'],c['gray'],1.5)
        if lines == ['ℓ² Loss']:
            label(g,1582.1,396.1,'ℓ',25,font='math')
            label(g,1594.6,387,'2',16.8)
            label(g,1636.2,396.1,'Loss',24.85)
            continue
        for i,s in enumerate(lines):
            label(g,x+81.6,y+(24.4 if len(lines)==2 else 38.4)+28.2*i,s,24.85)
    for coords in [(1499,390,1531.5,390),(1620.5,427.6,1620.5,460.7),
                   (1533.3,499.9,1500.3,499.9),(1411.5,462.4,1411.5,429.2)]:
        arrow(g,*coords,c['gray'],1.5,8.1)
    for x,X in [(271,345.5),(594.8,638),(908.3,951.5),(1179.9,1306.5),(1723.3,1797.8)]:
        arrow(p,x,LAYOUT['flow_y'],X,LAYOUT['flow_y'])


def macro_schematics(p):
    c=PALETTE
    g=group(p,'shrunk-macros')
    box(g,365.7,53.2,211.4,157.5,'none','#85c685',1,stroke_dasharray='1 1.25')
    for x,y,w,h,k in [(377.5,144,40.4,30.2,'blue'),(386.2,111.2,40.3,30.1,'blue'),
        (432,92.1,40.1,30.2,'blue'),(478.7,62.5,40.3,30.2,'blue'),
        (475.2,94,40.5,30.3,'blue'),(518,95.4,40.4,30.4,'pink'),
        (488.3,125.7,40.5,30.3,'pink'),(529.1,132,40.6,30.1,'pink'),
        (529.1,167.8,40.4,30.3,'blue'),(420,174.2,14.5,20.3,'blue'),(439.7,177.1,2.5,9.6,'blue')]:
        box(g,x,y,w,h,c[k],'#909ba2',.95)
    g=group(p,'mosaic-partition')
    box(g,654.3,43.3,239.6,177.3,c['filler'],c['wall'],1.2)
    for x,y,X,Y in [(654,51.1,894,51.1),(654,208.9,894,208.9),(654,89.6,728,89.6),
            (727.6,51,727.6,90),(774.7,51,774.7,124.8),(721.7,86,894,86),
            (674.8,89.5,674.8,146.4),(721.7,89.5,721.7,146.4),(721.7,124.8,894,124.8),
            (654.4,146.3,793.4,146.3),(664.5,146.3,664.5,209),(711.8,146.3,711.8,209),
            (711.8,173.7,893.9,173.7),(711.8,180.8,841,180.8),(730.7,184.8,841,184.8),
            (730.7,196,841,196),(711.8,204.6,841,204.6),(793.4,159.8,793.4,173.7),
            (841,124.8,841,209),(888.4,132.1,888.4,209),(824.9,89.6,894,89.6)]:
        line(g,x,y,X,Y,c['wall'],1.2)
    for x,y,w,h,k in [(782.4,51,46.9,35,'blue'),(727.7,86,46.9,34.4,'blue'),
        (778,87,46.9,35.8,'blue'),(827.8,89.6,46.8,35.1,'green'),
        (674.8,107.9,46.8,35.1,'blue'),(793.4,124.8,47.1,34.9,'green'),
        (841.4,132.2,46.8,35,'green'),(664.5,146.3,47.1,34.8,'blue'),
        (841.2,173.8,46.9,35,'blue'),(714.1,181,16.7,23.6,'blue'),(736.4,184.8,3.6,11.2,'blue')]:
        box(g,x,y,w,h,c[k],c['wall'],1.2)


def twin_trees(p):
    for i,(pts,edges,green) in enumerate([
        ([(1000.6,47.6),(964.4,85.5),(944.5,123.5),(1036.8,85.5),(1016.9,123.5),(1027.9,161.2)],
         [(0,1),(1,2),(0,3),(3,4),(4,5)],{3,4,5}),
        ([(1133.3,47.6),(1097.2,85.5),(1169.6,85.5),(1117,123.5),(1106.1,161.2),(1112.1,199.1)],
         [(0,1),(0,2),(1,3),(3,4),(4,5)],{0,2,3})]):
        g=group(p,['positive-tree','negative-tree'][i])
        for a,b in edges: line(g,*pts[a],*pts[b],'#363636',1.2)
        for j,(x,y) in enumerate(pts):
            el(g,'circle',cx=x,cy=y,r=9.8,fill='#ccf1cc' if j in green else 'white',
               stroke='#159e15' if j in green else '#383838',stroke_width=1.45)
        x=pts[0][0]
        label(g,x-5,235,'τ',22,font='math',font_style='italic')
        label(g,x+8.5,227,['+','−'][i],14,font='math')


def placement(p,index):
    """A repeatable row-based population of standard cells under the macro layer."""
    g=group(p,['analytical-placement','legal-placement'][index])
    x0=[21,1808][index]; width=[242,241][index]
    box(g,x0,43,width,179,'#000000')
    for x in [x0+4,x0+width-5]: line(g,x,45,x,218,'#161617',1.1)
    for x in ([x0,x0+width-5] if not index else [x0]):
        box(g,x,100.5,4.7,117.7,'#9e1845')
    box(g,x0+4.5,218,width-(9 if not index else 32),4,'#20d6fc')
    rng=Random(561+index)
    clusters=[(118,112,55,30,'#981746'),(121,149,18,12,'#c19500'),(161,141,24,18,'#aa5800')]
    if index: clusters=[(98,103,30,26,'#94183d'),(145,126,26,12,'#94183d'),
                        (52,59,36,19,'#821438'),(169,29,28,8,'#821438'),
                        (90,29,32,11,'#a59311'),
                        (160,158,40,13,'#ad6d12'),(63,147,22,12,'#7c172b')]
    cells=group(g,['initial-cells','final-cells'][index])
    pitch = 1.02 if index else 1.56
    for row in range(int(152/pitch)):
        y=20+row*pitch
        for j in range(int((width-15)/pitch)):
            x=8+j*pitch+rng.uniform(-.36,.36)*pitch
            ymin=(20+27*sin(pi*x/233)) if index else (59+19*sin(pi*x/235))
            col='#175b0b' if y>ymin and rng.random()<(.88 if index else .52) else None
            for cx,cy,rx,ry,paint in clusters:
                if abs((x-cx)/rx)**3+abs((y-cy)/ry)**3<1 and rng.random()<.76:
                    col=paint
            if col and 7<x<width-8 and y<171:
                lum=rng.uniform(.43,1.25)
                color='#'+''.join(f'{min(255,round(int(col[k:k+2],16)*lum)):02x}' for k in (1,3,5))
                line(cells,x0+x,43+y,x0+x+pitch*rng.uniform(.55,1.3),43+y,color,pitch*rng.uniform(.7,1.2))
    for i,((x,y),color) in enumerate(zip(MACROS[index],MACRO_COLORS)):
        w,h=(44.6,33.1) if i<9 else (16.2,23.1)
        if index:
            box(g,x-2.4,y-2.4,w+4.8,h+4.8,'#151518')
        box(g,x,y,w,h,color,'#686762',.55)
        label(g,x+w/2,y+h*.56,f'bp_fe_top / macro_{i}',3.45,'#806f5e')
        if i==9: box(g,x+w+4.4,y+3.7,3.6,11.5,color)


# (projected center, standard deviations, height). The same analytic scalar
# field drives the surface mesh, colors and projected level sets.
LOBES = [(1481,110,22.3,11,88.8),(1553,113,22,11,38),(1526,141,13.5,8.5,48.2),
         (1570,144,21,11,-66.8),(1480,140,20,9,-30)]


def elevation(x,y):
    z=sum(h*exp(-.5*(((x-cx)/sx)**2+((y-cy)/sy)**2)) for cx,cy,sx,sy,h in LOBES)
    return z+3.1*sin((x+2.35*y)/24.0)*sin((x-2.35*y)/24.0)


def spectrum(z):
    stops=[(-70,(0,0,114)),(-51,(0,0,245)),(-26,(0,177,249)),
           (-8,(5,239,207)),(0,(83,214,146)),(21,(157,242,93)),
           (41,(245,218,30)),(61,(255,146,0)),(78,(226,17,0)),(88,(139,0,0))]
    for (lo,a),(hi,b) in zip(stops,stops[1:]):
        if z<=hi:
            t=max(0,(z-lo)/(hi-lo))
            return '#'+''.join(f'{round(v+(w-v)*t):02x}' for v,w in zip(a,b))
    return '#890000'


def landscape(p):
    g=group(p,'displacement-landscape')
    levels=group(g,'projected-level-sets',fill='none',stroke_width=.5,opacity=.46)
    mesh=group(g,'objective-surface',stroke_linejoin='round')
    n=LAYOUT['resolution']; cx,cy=LAYOUT['mesh_center']; rx,ry=LAYOUT['mesh_radius']
    def point(i,j):
        u,v=i/n,j/n
        x=cx+rx*(u-v); y=cy+ry*(u+v-1)-3.5*(1-(u+v-1)**2)
        return x,y,elevation(x,y)
    grid=[[point(i,j) for j in range(n+1)] for i in range(n+1)]
    for depth in range(2*n-1):
        for i in range(max(0,depth-n+1),min(n-1,depth)+1):
            j=depth-i
            corners=[grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]]
            zs=[v[2] for v in corners]
            color=spectrum(sum(zs)/4)
            polygon(mesh,[(x,y-z) for x,y,z in corners],color,stroke=color,stroke_width=.45)
            # Two forward edges suffice to draw the wire grid once.
            el(mesh,'polyline',points=' '.join(f'{x:.2f},{y-z:.2f}' for x,y,z in [corners[3], corners[0], corners[1]]),
               fill='none',stroke='#143e36',stroke_width=.43,opacity=.62)
            for level in (-55,-45,-35,-25,-15,-5,0,6,16,26,36,46,56,66,76):
                if not min(zs)<=level<max(zs): continue
                hits=[]
                for (x,y,z),(X,Y,Z) in zip(corners,corners[1:]+corners[:1]):
                    if (z>level)!=(Z>level):
                        t=(level-z)/(Z-z)
                        hits.append((x+t*(X-x),y+t*(Y-y)+90.5))
                if len(hits)>=2 and max(v[1] for v in hits)<274:
                    line(levels,*hits[0],*hits[1],spectrum(level),.48)
    el(g,'path',d='M1493 34 C1504 58 1506 86 1517 103 C1524 115 1538 105 1546 121 Q1554 131 1557 158',
       fill='none',stroke='#000000',stroke_width=3.1)
    el(g,'circle',cx=1493,cy=34,r=5.2)
    polygon(g,[(1549,155),(1564.8,154.7),(1557.4,169.2)],'#000000')


def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    el(svg,'title').text='Topology-preserving legalization of an analytical floorplan'
    box(svg,0,0,w,h,'#ffffff')
    top=group(svg,'placement-sequence')
    placement(top,0)
    macro_schematics(top)
    twin_trees(top)
    landscape(top)
    placement(top,1)
    for x,X in [(271,345.5),(594.8,638),(908.3,930.6),(1179.9,1296.4),(1723.3,1797.8)]:
        arrow(top,x,132.15,X,132.15)
    workflow(group(svg,'framework'))
    ET.indent(svg,space='  ')
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
