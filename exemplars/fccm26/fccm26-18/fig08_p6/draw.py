"""Editable SVG reconstruction of LUT-LLM Figure 8. Run with Python 3."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'white':'#ffffff', 'black':'#000000', 'blue':'#dae8fc', 'green':'#d5e8d4',
    'pink':'#f8cecc', 'purple':'#e1d5e7', 'cream':'#ffe6cc', 'gold':'#f0a30a',
    'salmon':'#fad9d5', 'steel':'#bac8d3', 'sky':'#b1ddf0', 'yellow':'#e3c800',
    'lemon':'#ffff88', 'red':'#e51400', 'lime':'#cdeb8b', 'orange':'#fa6800',
    'indigo':'#597cef', 'rose':'#d86f95', 'lavender':'#d0cee2', 'blush':'#ffcccc',
    'peach':'#fad7ac', 'ice':'#cce5ff', 'selected':'#b85450', 'second':'#d6b656',
    'link':'#6c8ebf', 'bad':'#ff3819', 'good':'#44c236'
}
FONTS = {'sans': 'Liberation Sans'}
LAYOUT = {'width':1016, 'height':526, 'cell':29.12, 'table_pitch':72.66, 'edge_softness':.32,
          'bank_origin':(325.97,63.37), 'matrix_origin':(427.67,325.3),
          'register_origin':(558.39,354.5), 'indices_origin':(565.75,289.05)}
# A column's values run from input-centroid index 0 to 3.
TABLES = [('orange','sky','green','pink'), ('gold','salmon','purple','rose'),
          ('yellow','steel','cream','indigo'), ('lavender','white','lemon','pink'),
          ('gold','sky','purple','peach'), ('blush','steel','lime','ice')]
BORDERS = dict(blue='link', pink='selected', green='#82b366', purple='#9673a6',
               cream='#d79b00', gold='#bd7000', salmon='#ae4132', steel='#314354',
               sky='#10739e', yellow='#b09500', orange='#c73500', indigo='#001dbc',
               rose='#a50040', lemon='#36393d', lime='#36393d', ice='#36393d', blush='#36393d', lavender='#56517e', peach='#b46504')
WEIGHT_INDICES = [1,0,1,2,1,0]
PREVIOUS_SUM = ['pink','blue','gold','red','purple','salmon']
C = LAYOUT['cell']

def color(name):
    return PALETTE.get(name, name)

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent,'g',id=name)

def box(g,x,y,w,h,fill='none',stroke='black',sw=1.45):
    return node(g,'rect',x=x,y=y,width=w,height=h,fill=color(fill),stroke=color(stroke),stroke_width=sw)

def label(g,x,y,s,size=21.82,anchor='middle',ink='black'):
    node(g,'text',x=x,y=y,font_size=size,text_anchor=anchor,fill=color(ink)).text=str(s)

def cell(g,x,y,fill='white',value=None):
    box(g,x,y,C,C,fill,BORDERS.get(fill,'black'))
    if value is not None:
        label(g,x+C/2-.75,y+22.75,value)

def strip(g,x,y,fills,values=None,label_drop=0):
    for i,fill in enumerate(fills):
        cell(g,x+i*C,y,fill)
        if values is not None:
            label(g,x+(i+.5)*C-.75,y+22.75+label_drop,values[i])

def arrow(g,points,ink='black',sw=1.45,head=13.1,dash=None):
    """Draw a routed connector with a concave, direction-aligned arrowhead."""
    (x0,y0),(x,y)=points[-2:]
    length=hypot(x-x0,y-y0)
    u,v=(x-x0)/length,(y-y0)/length
    neck=(x-u*head*.75,y-v*head*.75)
    line=node(g,'polyline',points=' '.join(f'{a},{b}' for a,b in [*points[:-1],neck]),
              fill='none',stroke=color(ink),stroke_width=sw)
    if dash:
        line.set('stroke-dasharray',dash)
    corners=[(x,y),(x-head*u-head*.5*v,y-head*v+head*.5*u),neck,
             (x-head*u+head*.5*v,y-head*v-head*.5*u)]
    node(g,'polygon',points=' '.join(f'{a},{b}' for a,b in corners),fill=color(ink))

def fifo(parent,name,dx,dy,heading_offset=(0,0)):
    g=group(parent,name)
    g.set('transform',f'translate({dx} {dy})')
    box(g,20.25,69.8,94.1,50.9,'blue','link',3)
    label(g,67.2,105,'BPCSU',26.2)
    arrow(g,[(115.6,96.2),(158.5,96.2)])
    strip(g,158.7,81.45,['blue','green','pink'],[3,1,2],label_drop=.85)
    label(g,187.4+heading_offset[0],36.5+heading_offset[1],'input centroid')
    label(g,187.4+heading_offset[0],62.6+heading_offset[1],'index FIFO')
    arrow(g,[(144.25,66.9),(260.6,66.9)])
    box(g,211.6,76.35,37.8,37.8,stroke='selected',sw=2.9)
    arrow(g,[(223.55,114.5),(223.55,135.55),(249.7,135.55)],'selected',2.9,18.2)
    cell(g,250.15,121.45,'pink',2)
    arrow(g,[(279.5,135.55),(310.2,135.55)],'selected',2.9,18.2)

def verdict(parent,name,cx,cy,tx,ty,positive):
    g=group(parent,name)
    node(g,'circle',cx=cx,cy=cy,r=15.4,fill='white',stroke='black',stroke_width=2)
    for dx in [-6.7,6.7]:
        node(g,'circle',cx=cx+dx,cy=cy-3.9,r=1.85)
    d=('M -8 4 H 8 Q 0 17 -8 4' if positive else 'M -7 7 Q 0 -2 7 7')
    node(g,'path',d=d,transform=f'translate({cx} {cy})',fill='black' if positive else 'none',
         stroke='black',stroke_width=1.9)
    ink='good' if positive else 'bad'
    label(g,tx,ty,('Low' if positive else 'High')+' memory requirement,',ink=ink)
    label(g,187.9 if positive else 185.75,ty+25.95,('Short' if positive else 'Long')+' access latency',ink=ink)

def plus(g,x,y):
    r=7.3
    node(g,'circle',cx=x,cy=y,r=r,fill='none',stroke='black',stroke_width=1.5)
    node(g,'path',d=f'M{x-r} {y}h{2*r} M{x} {y-r}v{2*r}',stroke='black',stroke_width=1.4)

def naive(root):
    p=group(root,'naive-1d-psum')
    fifo(p,'naive-input',0,0)
    bank=group(p,'one-dimensional-tables')
    x0,y=LAYOUT['bank_origin']
    for i,column in enumerate(TABLES):
        x=x0+i*LAYOUT['table_pitch']
        lut=group(bank,f'table-{i}')
        for r,fill in enumerate(column):
            cell(lut,x,y+r*C,value=r)
            cell(lut,x+C,y+r*C,fill)
    label(bank,528.7,205.45,'1D LUTs')
    for i,(x,top,end,tip,ink,w) in enumerate([
            (310.65,47.95,863,121,'selected',223.3),(543.45,33.4,950.25,81.25,'second',217.4)]):
        g=group(p,f'cycle-{i+1}')
        hy=113.45 if i==0 else 109.8
        box(g,x,hy,w,43.7,stroke=ink,sw=2.9)
        mid=x+w/2
        arrow(g,[(mid,hy),(mid,top),(end,top),(end,tip)],ink,2.9,18.2)
        strip(g,end-1.5*C,tip+.4,[col[2] for col in TABLES[i*3:i*3+3]])
    label(p,804.85,117.75,'1st cycle',18.5)
    label(p,903.1,73.85,'2st cycle',18.5)
    plus(p,863.6,166.6)
    plus(p,952.1,143.4)
    strip(p,820,185.7,PREVIOUS_SUM)
    label(p,903.4,237.45,'partial sum from')
    label(p,903.4,263.6,'previous engine')
    verdict(p,'serial-cost',37.8,189.65,182.5,182.3,False)
    label(p,514,239.15,'(a) Partial sum of naive memory-based compute w/ 1D LUTs')

def optimized(root):
    p=group(root,'two-dimensional-psum')
    fifo(p,'engine-input',72.73,262.0,(-10.6,-2.9))
    g=group(p,'centroid-matrix')
    x,y=LAYOUT['matrix_origin']
    for c,column in enumerate(TABLES[:3]):
        cell(g,x+c*C,y-C,value=c)
        for r,fill in enumerate(column):
            cell(g,x+c*C,y+r*C,fill)
    for r in range(4):
        cell(g,x-C,y+r*C,value=r)
    arrow(g,[(384.1,281.7),(515,281.7)])
    arrow(g,[(384.1,281.7),(384.1,456.9)])
    label(g,475.2,272.2,'weight centroid',17.45)
    label(g,354.4,451.4,'input',17.45)
    label(g,351.8,473.3,'centroid',17.45)
    label(g,456,469.25,'2D LUT',17.45)
    box(g,383.5,375.45,145.2,44,stroke='selected',sw=2.9)
    arrow(g,[(529.5,397.5),(558,397.5)],'selected',2.9,18.2)
    reg=group(p,'lut-row-register')
    rx,ry=LAYOUT['register_origin']
    row=[col[2] for col in TABLES[:3]]
    strip(reg,rx,ry,['white']*3,range(3))
    strip(reg,rx,ry+C,row)
    label(reg,594,437,'LUT Row')
    label(reg,594,463.15,'Register')
    g=group(p,'weight-index-expansion')
    ix,iy=LAYOUT['indices_origin']
    strip(g,ix,iy,['white']*len(WEIGHT_INDICES),WEIGHT_INDICES)
    label(g,655.5,279.6,'weight centroid indices',17.45)
    ox=689.3
    strip(g,ox,ry,[row[i] for i in WEIGHT_INDICES])
    for j,i in enumerate(WEIGHT_INDICES):
        index=(ix+(j+.5)*C,iy+C)
        arrow(g,[(rx+(i+.5)*C,ry),index],'link',1.45,12.3)
        arrow(g,[index,(ox+(j+.5)*C,ry)],'selected',1.45,12.3,'4.4 4.4')
    plus(p,776.5,399.5)
    strip(p,ox,412.8,PREVIOUS_SUM)
    label(p,804.8,464.45,'partial sum from previous engine')
    verdict(p,'parallel-cost',38.1,444.8,187.8,444.35,True)
    label(p,521.1,501.0,'(b) Partial sum in 2D LUT PSum Engine')

def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    root=ET.Element('svg',{'xmlns':'http://www.w3.org/2000/svg','width':str(w),'height':str(h),
                           'viewBox':f'0 0 {w} {h}','font-family':FONTS['sans']})
    box(root,0,0,w,h,'white','none')
    # Light optical softening matches the antialiased edges in the paper image.
    defs=node(root,'defs')
    soft=node(defs,'filter',id='paper-edges',color_interpolation_filters='sRGB')
    node(soft,'feGaussianBlur',stdDeviation=LAYOUT['edge_softness'])
    figure=group(root,'figure-8')
    figure.set('filter','url(#paper-edges)')
    box(figure,0,0,w,h,'white','none')
    naive(figure)
    optimized(figure)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
