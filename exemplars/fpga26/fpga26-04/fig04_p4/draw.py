"""Editable KAN-to-FPGA toolflow. Coordinates are in reference-image pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(white='#ffffff', paper='#feffff', ink='#000000', folder='#c0c0c0',
               edge='#5e5e5e', data='#d5d5d5', process='#f1d3d0', red='#b41700',
               flow='#c7dbc4', green='#017000', sample='#f27100', header='#fe9300',
               address='#f8ba00', word='#f9f6e8')
FONTS = dict(sans='Inter', serif='Liberation Serif', digits='Liberation Sans')
LAYOUT = dict(canvas=(999,1329), generation=(23.2,227.4,343.2,114.7),
              training=(32.8,437.3,942.8,234.2), conversion=(29.2,716.3,942.8,250.6),
              simulation=(28.9,1014.1,411,114.7), synthesis=(547.4,1012,410.8,114.7),
              results=(34.1,1191.4,410.8,114.6), bitstream=(547.4,1191.4,410.8,114.6))
# Each line specifies its baseline, size and local horizontal scale.
LABELS = {
 'parameters': [('KAN', 37.84, 80.0, 38.0, 0.98104),('Parameters', 39.2, 126.96, 37.145, 1.01077)],
 'generation':[('KAN Generation', 61.88, 275.95, 34.503, 1.0048),('(PyTorch)', 117.15, 319.08, 34.73, 0.9688)],
 'training-file':[('Training', 437.75, 276.17, 34.699, 0.98187),('parameters', 439.99, 318.96, 34.212, 1.01058)],
 'dataset':[('Dataset', 787.44, 308.02, 34.779, 1.00027)],
 'training':[('Quantization-aware', 45.91, 523.0, 36.0, 0.98435),('training and pruning', 43.92, 569.0, 36.0, 1.00073),('(Pytorch)', 42.97, 615.21, 36.128, 0.98018)],
 'conversion':[('Learned activations', 57.37, 797.97, 35.794, 1.00649),('to lookup tables', 57.7, 843.95, 35.7, 1.02139),('representation', 56.19, 889.0, 36.0, 0.99287)],
 'simulation':[('RTL Testbench', 112.24, 1062.98, 34.489, 0.99511),('(Vivado xsim)', 124.1, 1106.13, 34.481, 1.0072)],
 'synthesis':[('Systhesis and place &', 569.68, 1061.0, 35.0, 0.99517),('route (Vivado)', 639.18, 1104.13, 34.481, 0.97368)],
 'results':[('Functional simulation', 64.12, 1240.1, 34.715, 1.00243),('results', 184.02, 1283.01, 34.216, 0.99736)],
 'bitstream':[('Bitstream', 672.68, 1261.97, 36.138, 0.99069)]}

def el(g, tag, **attrs):
    return ET.SubElement(g, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(g, name):
    return el(g,'g',id=name)

def paint(fill,stroke,width):
    return dict(fill=PALETTE.get(fill,fill),stroke=PALETTE.get(stroke,stroke),stroke_width=width)

def rect(g,x,y,w,h,fill,stroke='none',sw=0,rx=0):
    return el(g,'rect',x=x,y=y,width=w,height=h,rx=rx,**paint(fill,stroke,sw))

def path(g,d,fill='none',stroke='ink',sw=4.4,**attrs):
    return el(g,'path',d=d,**paint(fill,stroke,sw),**attrs)

def circle(g,x,y,r,fill,stroke='none',sw=0):
    el(g,'circle',cx=x,cy=y,r=r,**paint(fill,stroke,sw))

def text(g,s,x,y,size,scale=1,face='sans',color='ink',**attrs):
    el(g,'text',x=0,y=0,transform=f'translate({x} {y}) scale({scale} 1)',
       fill=PALETTE[color],font_family=FONTS[face],font_size=size,
       font_weight=500 if face=='sans' else 400,**attrs).text=s

def labels(g,key):
    for row in LABELS[key]:
        text(g,*row)

def folder(g,name,x,y,w,h,notch,fold):
    f=group(g,name)
    a,b=x+notch,y+fold
    lip=15 if name=="parameters" else 10.8
    for d in [f'M {a+lip} {y} L {x+w} {b-4} H {a+lip} Z',
              f'M {x} {y} H {a} V {b} H {x+w} V {y+h} H {x} Z']:
        path(f,d,'folder','edge',5.7,stroke_linejoin='round')
    labels(f,name)

def panel(g,key,green=False):
    p=group(g,key)
    rect(p,*LAYOUT[key], 'flow' if green else 'process','green' if green else 'red',5.7,24)
    labels(p,key)
    return p

def arrow(g,start,end,shaft=8.6,head=34.4,length=34.3,color='ink'):
    """Straight arrow with independent shaft and triangular head proportions."""
    x,y=start
    dx,dy=end[0]-x,end[1]-y
    dist=(dx*dx+dy*dy)**.5
    u,v=dx/dist,dy/dist
    def point(t,b):
        return f'{x+t*u-b*v:.2f},{y+t*v+b*u:.2f}'
    pts=[(0,shaft/2),(dist-length,shaft/2),(dist-length,head/2),(dist,0),
         (dist-length,-head/2),(dist-length,-shaft/2),(0,-shaft/2)]
    el(g,'polygon',points=' '.join(point(*p) for p in pts),fill=PALETTE[color])

CURVES=['M0 22 Q11 23 12 12 Q13 3 17 8 C20 12 14 21 32 22',
        'M0 19 Q6 18 7 24 Q11 32 14 22 Q16 18 19 17 Q23 7 25 10 Q27 20 32 18',
        'M1 1 C7 8 5 30 17 30 C25 31 26 10 31 2',
        'M1 31 Q3 20 14 18 Q26 17 32 2',
        'M0 2 C13 9 2 30 15 30 C22 30 16 17 32 17',
        'M3 30 Q9 -7 14 11 Q18 29 25 12 L31 1']
def activation(g,x,y,index,dots=None):
    a=el(g,'g',transform=f'translate({x} {y})')
    rect(a,0,0,31.8,31.9,'process','ink',4.4)
    if dots is None:
        path(a,CURVES[index],sw=2.9)
    else:
        for dx,dy in dots:
            circle(a,dx,dy,4.6,'sample')
        for dx,dy in [(10,19),(19,17)]:
            circle(a,dx,dy,1.4,'ink')

def network(parent,sampled=False):
    g=group(parent,'pruned-network' if sampled else 'learned-network')
    xs=(770.2,907.6) if sampled else (476.8,614.2)
    tiles=([726.4,867.4,922.5] if sampled else [433.1,484.5,574,629.2])
    origins=[0,1,1] if sampled else [0,0,1,1]
    destinations=[0,0,1] if sampled else [0,1,0,1]
    patterns=[[(3,29),(15,7),(29,26)],[(3,9),(16,29),(28,9)],[(2,29),(18,16),(31,5)]]
    for i,x in enumerate(tiles):
        entry=([12,12,15] if sampled else [12,18,13,15])[i]
        exit_x=([15,14,16] if sampled else [13,16,17,19])[i]
        path(g,f'M {xs[origins[i]]} 465 L {x+entry} 496 M {x+exit_x} 528 L {xs[destinations[i]]} 561')
        activation(g,x,496,i,patterns[i] if sampled else None)
    for i,x in enumerate(xs):
        tail=([40.7,-37.7] if sampled else [25.5,-35])[i]
        path(g,f'M{x} 562 V626 l{tail} {22 if sampled else 18}')
        circle(g,x,465.1,13.7,'ink')
        circle(g,x,560.7,13.6,'paper','ink',4.4)
        path(g,f'M{x-9.5} 560.7 h19 M{x} 551 v19',sw=2.3)
        activation(g,x-15.9,593.7,4+i,([(2,4),(9,16),(16,27),(28,16)] if not i else
                   [(3,28),(11,7),(22,19),(31,4)]) if sampled else None)
    for x in ([820,838.2,856.4] if sampled else [521,539.2,557.4]):
        rect(g,x,653 if sampled else 651,6,6,'ink')

def conversion(p):
    g=group(p,'activation-plot')
    rect(g,473.6,744.8,165.9,168.8,'none','ink',11.4)
    samples=[(481.6,904.5,'00',497,906),(518.1,841.7,'01',510,826),
             (596.7,814.8,'10',574,802),(636.5,751,'11',653,753)]
    el(g,'polyline',points=' '.join(f'{x},{y}' for x,y,*_ in samples),
       **paint('none','ink',7),stroke_dasharray='7 7')
    for x,y,s,tx,ty in samples:
        circle(g,x,y,12.4,'sample')
        text(g,s,tx,ty,33,face='serif',color='sample')
    for s,x,y in [('x',547,955),('y',440,840)]:
        text(g,s,x,y,52,face='serif',font_style='italic')
    arrow(p,(647.8,830.3),(722.3,830.3),7.2,29,30)
    g=group(p,'lookup-table')
    x,y=723.8,741.8
    h=35.45
    rect(g,x,y,195.9,5*h,'word')
    rect(g,x,y,98.2,5*h,'address')
    rect(g,x,y,195.9,h,'header')
    for i in range(1,5):
        path(g,f'M{x} {y+i*h} h196',sw=1.1)
    path(g,f'M822 {y} v{5*h}',sw=1.1)
    rect(g,x,y,195.9,5*h,'none','ink',7.2)
    for s,cx in [('x',774),('y',872)]:
        text(g,s,cx,768,39,face='serif',text_anchor='middle',font_style='italic')
    for i,(address,word) in enumerate(zip(['00','01','10','11'],['1010','1111','0000','0001'])):
        for s,cx in [(address,774.4),(word,869.8)]:
            baseline=(803.9+i*h if s==address else [803.2,837.8,874.1,909.1][i])
            text(g,s,cx,baseline,21.5,face='digits',text_anchor='middle')

def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    rect(root,0,0,w,h,'white')
    rect(root,20,20,959,1289,'paper')
    folder(root,'parameters',29.1,22.9,343.1,131.3,223.2,35.4)
    folder(root,'training-file',431.2,229.7,251.8,110.1,163.7,29.8)
    d=group(root,'dataset')
    path(d,'M747.7 242.9 H953.5 V326.1 C953.5 344.2 747.7 344.2 747.7 326.1 Z','data','ink',5.7)
    el(d,'ellipse',cx=850.6,cy=242.9,rx=102.9,ry=13.2,**paint('data','ink',5.7))
    labels(d,'dataset')
    panel(root,'generation')
    p=panel(root,'training')
    network(p)
    network(p,True)
    path(p,'M694 444.9 V663.8',sw=2.8)
    arrow(p,(670.9,578.9),(725.7,578.9),5.7,24,24,'sample')
    conversion(panel(root,'conversion'))
    for key in ('simulation','synthesis','results','bitstream'):
        panel(root,key,True)
    edges=group(root,'workflow-arrows')
    arrow(edges,(194.8,153.1),(194.8,229.4),7.2,29.2,29.3)
    for x,y,end in [(194.8,341,431),(557,339.2,438),(850.6,340,437.3),(492.8,673.6,727),
                    (234.5,967.8,1014.4),(756.3,964.6,1019),(234.5,1132.2,1192.2),(760.8,1123.2,1189.6)]:
        arrow(edges,(x,y),(x,end))
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
