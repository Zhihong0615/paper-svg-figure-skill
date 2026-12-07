"""Draw Neo's three-frame sorting example with editable SVG primitives."""
from pathlib import Path
from math import atan2, cos, sin
from random import Random
import xml.etree.ElementTree as ET

PALETTE = dict(ink='#000000', paper='#ffffff', point='#f2a209',
               stable='#d7f3db', swap='#f9e0df', bronze='#48424d',
               foliage='#304d25', pavement='#aba7b8', stone='#d6d2de')
FONTS = dict(sans='Liberation Sans', serif='Liberation Serif')
LAYOUT = dict(width=1038, height=684, frames=(22,352.4,682.8), y=108.3,
              frame_width=289.8, frame_height=161.6, cell_width=43.4, pitch=50.6)
ORDERS = [('ABCDE',), ('ABCDE','ABCDE'), ('ABCDE','ACBDE')]
# Ellipse centers, projected depth points, and label baselines in the first view.
GAUSSIANS = [('A',129,382,17,42.5,0), ('B',186,320.3,34.8,34.8,0),
             ('C',211,412,48.7,19.8,30), ('D',252.7,339.8,24.9,24.9,0),
             ('E',294.2,368,18.0,42.0,30)]
LINKS = [
    [(128.5,381.5,137.8,350),(182.6,327,173.3,358.2),(213.7,406,224.6,373.6),
     (250,344,240.6,375.2),(288.7,387.5,294.6,366)],
    [(444,377.8,444.5,390),(499,327,499.4,387),(528,410.5,527.5,389.4),
     (566.5,345,565.4,385),(611,366.5,609.7,385.3)],
    [(769.7,389.2,781.7,414),(827.4,327,851.8,387.4),(839.7,396.8,847.9,413),
     (893.7,344,903.5,369.3),(931.8,360.8,935,368.7)]]

def elem(g, tag, **attrs):
    return ET.SubElement(g,tag,{k.replace('_','-'):str(v) for k,v in attrs.items() if v is not None})

def group(g,name,**kw): return elem(g,'g',id=name,**kw)
def rect(g,x,y,w,h,c,**kw): return elem(g,'rect',x=x,y=y,width=w,height=h,fill=c,**kw)
def ellipse(g,x,y,rx,ry,c,**kw): return elem(g,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=c,**kw)
def path(g,d,c,**kw): return elem(g,'path',d=d,fill=c,**kw)
def poly(g,pts,c): return elem(g,'polygon',points=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts),fill=c)
def line(g,x,y,x2,y2,c='#000000',w=2.8,dash=None):
    return elem(g,'line',x1=x,y1=y,x2=x2,y2=y2,stroke=c,stroke_width=w,stroke_dasharray=dash)
def label(g,x,y,s,size=32,bold=False,anchor='middle',c='black'):
    e=elem(g,'text',x=x,y=y,font_family=FONTS['sans'],font_size=size,font_weight=700 if bold else 400,text_anchor=anchor,fill=c)
    e.text=s
    return e

def frame_label(g,x,y,n,size=32,c='black',prefix=False):
    t=label(g,x,y,'Frame: ' if prefix else '',size,False if prefix else True,c=c)
    elem(t,'tspan',font_weight='bold').text='F'
    elem(t,'tspan',font_weight='bold',font_size=size*.69).text=str(n)

def arrow(g,x,y,u,v,length=19,width=14):
    angle=atan2(v-y,u-x); a,b=cos(angle),sin(angle)
    h,k=u-a*length,v-b*length
    line(g,x,y,h,k)
    poly(g,[(u,v),(h-b*width/2,k+a*width/2),(h+b*width/2,k-a*width/2)],'black')

def camera(g,x,y,n,angle,active):
    g=group(g,f'camera-{n}-at-{int(x)}',transform=f'translate({x} {y}) rotate({angle})')
    c='black' if active else 'white'
    # Two reels are seated behind a rounded rectangular camera body.
    path(g,'M 13 3 L 30 -5 L 30 12 L 13 5 Z',c,stroke='black',stroke_width=3)
    for u in [-10,9]:
        ellipse(g,u,-12,8,8,'white',stroke='black',stroke_width=4.8 if active else 2.8)
        if not active: ellipse(g,u,-12,4.5,4.5,'black')
    rect(g,-19,-5,37,25,c,rx=3,stroke='black',stroke_width=2.9)
    frame_label(g,-.5,17.3,n,29,'white' if active else 'black')

def diagram(svg,i):
    g=group(svg,f'geometry-frame-{i+1}')
    rays=[[(81,338,300,311),(81,338,258,437)],[(396,387,597,312),(396,387,609,443)],
          [(728,431,891,310),(728,431,948,431)]]
    for ray in rays[i]: line(g,*ray,dash='5.4 6.2')
    start,end=[((81,338),(334,397.3)),((396,387.8),(662.2,386.3)),((728,431),(993,340.4))][i]
    arrow(g,*start,*end,29.5,21.5)
    arrow(g,end[0]-(end[0]-start[0])*.9,end[1]-(end[1]-start[1])*.9,*start,15,15)
    for j,(s,x,y,rx,ry,rot) in enumerate(GAUSSIANS):
        x+=[0,315,640][i]
        if i==2 and s=='B': x-=.5
        if s=='E' and i: x+=0.5 if i==1 else -.7
        gg=group(g,f'gaussian-{s}-{i+1}')
        ellipse(gg,x,y,rx,ry,'white',stroke='black',stroke_width=2.8,transform=f'rotate({rot} {x} {y})')
        p=LINKS[i][j]
        line(gg,*p,PALETTE['point'],4.6)
        for px,py in [p[:2],p[2:]]: ellipse(gg,px,py,6.9,6.9,PALETTE['point'])
        tx,ty=[[(128,402),(186,326),(222,432),(259.5,344),(302,365.5)],
               [(443.5,370),(500,326),(536.5,432),(574,344),(617.8,365.5)],
               [(768.5,369),(825.2,326),(861.5,432),(899.5,344),(941.5,365.5)]][i][j]
        label(gg,tx,ty,s,bold=True)
    for x,y,n,r,active in [[(64,325,1,14,1)],[(386,328,1,15,0),(383,380,2,0,1)],
                              [(706,328,1,15,0),(703,381,2,0,0),(707,431,3,-14,1)]][i]:
        camera(g,x,y,n,r,active)

def order_panel(svg,i):
    x=[61.6,390.5,725.1][i]
    g=group(svg,f'depth-order-{i+1}')
    label(g,x+118.5,490,'Depth Order');arrow(g,x,499.5,x+247.5,499.5)
    for row,order in enumerate(ORDERS[i]):
        y=[513.3,578.8][row]+(.6 if i==2 else 0)
        left=x-row*.45
        frame_label(g,left-25.2,y+34.4,[1,1,2][i]+row)
        for j,s in enumerate(order):
            u=left+LAYOUT['pitch']*j
            rect(g,u,y,LAYOUT['cell_width'],43.6,PALETTE['swap' if i==2 and s in 'BC' else 'stable'],stroke='black',stroke_width=2.9)
            label(g,u+21.7,y+32.8,s)
    if i==2:
        arrow(g,822,567.6,777.7,567.6);arrow(g,819,567.6,869.4,567.6)
    if i: label(g,[0,503,845][i],658.4,['','Reuse without swap','Reuse with one swap'][i],bold=True)

def gradients(defs):
    ramps={'wall':['#fffbe7','#efe7d5','#dad4c8'],'walk':['#e2eafa','#bacbe2'],
           'brick':['#c0b9cc','#a19aaa','#89869b'],'wood':['#5a5045','#8e7c66','#635d53'],
           'metal':['#8293ad','#4f505f','#302f39','#706b78'],'face':['#8793a5','#555665','#302e37'],
           'cloth':['#44434f','#808292','#4b4650','#30313d','#6a697a'],
           'seat':['#706972','#413b42','#93909c'],'base':['#89abba','#627c90','#595866'],
           'lawn':['#47662f','#77945f'],'arch':['#45341b','#6c4f22','#bb9859']}
    for name,colors in ramps.items():
        vertical=name in ['wall','walk','lawn','arch','face']
        grad=elem(defs,'linearGradient',id=name,x2='15%' if vertical else '100%',y2='100%' if vertical else '25%')
        for j,c in enumerate(colors):elem(grad,'stop',offset=j/(len(colors)-1),stop_color=c)
def paint(key): return f'url(#{key})'

def foliage(g,r,x,y,w,h,n):
    """Layer small leaf clusters over a bank of shadow."""
    ellipse(g,x,y,w/2,h/2,'#36522c')
    for _ in range(n):
        a=r.uniform(-1,1);b=r.uniform(-1,1)
        if a*a+b*b>1:continue
        ellipse(g,x+a*w/2,y+b*h/2,r.uniform(1.2,4),r.uniform(.8,2.7),
                r.choice(['#233d24','#395631','#516740','#647647','#2c492e','#77865b']))

def bench(g,x,y,scale,tilt):
    g=elem(g,'g',transform=f'translate({x} {y}) rotate({tilt}) scale({scale})')
    for j in range(3,57,3):
        line(g,j,-11-2*sin(j/56*3.14),j+.5,-1,'#a9a798',1.45)
    path(g,'M0 1 L0 -11 Q28 -18 57 -11 L57 1', 'none',stroke='#bbb4a4',stroke_width=2)
    for j in [0,56]:line(g,j,-1,j,10,'#826d58',2.5)
    rect(g,-1,-.8,59,3,'#9d8466');line(g,1,5,56,5,'#a99a82',1.7)

def background(g,i,r):
    rect(g,0,0,290,162,'white')
    horizon=[81,57,52][i]; wall=[91,176,239][i]
    rect(g,0,0,wall,horizon+10,paint('wall'))
    # Recessed window bays and column reveals.
    for x,w in [[(8,42)],[(0,17),(30,25),(100,31)],[(11,18),(51,21),(87,7),(166,28)]][i]:
        rect(g,x,0,w,horizon-1,paint('arch') if (i!=1) else '#879792')
        if i==0:
            poly(g,[(10,10),(49,16),(49,39),(11,32)],'#645957')
            rect(g,12,0,36,8,'#9fb4c9')
        for k in range(1,5):
            line(g,x+w*k/5,0,x+w*k/5,horizon,'#d8cdb1',1 if i==1 else .5)
        for yy in range(8,horizon,15):line(g,x,yy,x+w,yy+1,'#beb6a3',.7)
    for x in [wall-11,wall-4]:rect(g,x,0,4,horizon,'#fffcea')
    if i==0:
        poly(g,[(216,69),(290,55),(290,82),(210,82)],'#dddada')
        rect(g,237,68,17,12,'#736958');rect(g,194,71,21,5,'#b88b96')
        line(g,65,18,65,79,'#575b59',1.3);poly(g,[(60,22),(65,15),(71,22),(68,28),(63,28)],'#54606b')
        rect(g,63,21,4,4,'#c5d6cf')
    else:
        for x in range(wall+8,300,8):
            hh=r.uniform(2,10)
            rect(g,x,horizon-hh,9,hh,'#cdcecc');ellipse(g,x+2,horizon-hh,3,2,'#9da47b')
    rect(g,0,horizon,290,162-horizon,paint('walk'))
    if i<2:
        path(g,f'M{wall+6} {horizon+5} Q220 {horizon+1} 290 {horizon+7} L290 {horizon+20} Q245 {horizon+16} 239 {horizon+10} Q220 {horizon+11} {wall+6} {horizon+5}Z',paint('lawn'))
    for j in range(5):
        line(g,wall+j*5,horizon+2,300+j*23,115+j*8,'#cbd9e9',.65)
    # Perspective brick court clipped to its curved concrete edge.
    edge=[(134,106,143),(101,81,127),(96,72,122)][i]; l,m,h=edge
    court=f'M-5 {l} Q128 {m-23} 295 {h} L295 166 H-5 Z'
    cp=elem(g,'clipPath',id=f'court-{i}');path(cp,court,'white')
    bricks=elem(g,'g',clip_path=f'url(#court-{i})')
    rect(bricks,0,70,290,100,paint('brick'))
    for row in range(12):
        yy=m+row*4+row**2*.26
        for col in range(-7,38):
            ww=5+row*.95;xx=135+(col-15+(row%2)*.5)*ww
            poly(bricks,[(xx,yy),(xx+ww-.4,yy),(xx+ww-.4+(col-15)*.45,yy+3.8+row*.5),
                         (xx+(col-15)*.45,yy+3.8+row*.5)],r.choice(['#a5a0b4','#aba6b8','#aaa4b3','#a99cae','#b1a8b9','#a49eae']))
    path(g,f'M-2 {l} Q128 {m-23} 292 {h}','none',stroke='#d8d6e0',stroke_width=1.5)
    bank=[(119,82),(95,54),(184,43)][i]
    for j in range(0,bank[0],10):
        yy=bank[1]+(1-j/bank[0])*8
        foliage(g,r,j,yy,30+(j%8),[29,27,38][i]*(1-j/bank[0]*.5),95)
    if i==2:
        path(g,'M78 47 Q69 13 75 -2 M74 19 Q78 10 88 6 M73 14 L62 0','none',stroke='#817967',stroke_width=2.6)
        for j in range(14):foliage(g,r,r.uniform(-5,45),r.uniform(-7,26),21,12,38)
    # A tapered palm with bark scars, rooted in a planting bed.
    tx,ty,bx=[(124,89,127),(194,77,187),(257,86,244)][i]
    if i:foliage(g,r,bx,ty-1,72,16,200)
    path(g,f'M{tx-5} -3 L{tx+10} -3 Q{bx+6} {ty*.7} {bx+10} {ty-1} Q{bx} {ty+3} {bx-9} {ty-1} Q{bx-4} {ty*.65} {tx-5} -3Z',paint('wood'))
    for j in range(1,ty,2):
        cx=tx+(bx-tx)*j/ty
        line(g,cx-4,j,cx+7,j+r.uniform(-2,2),'#837769',.55)
    if i==0:
        for j in range(45):
            x=r.uniform(79,169);path(g,f'M{x} -2 q-1 6 -3 {r.uniform(3,16)} q-1 -6 0 -14Z',r.choice(['#344226','#67714c','#9d8547']))
        ellipse(g,244,83,1.7,2,'#46404c');path(g,'M242 85 Q242 83 246 84 L248 91 L246 93 L246 105 H244 L242 94Z','#383440')
    for b in [[(33,111,.99,-5)], [(-16,87,1.2,-5),(92,82,.68,-4)],[(38,78,1.01,-2),(130,78,.83,3)]][i]:bench(g,*b)

def plinth(g,i):
    cx,cy,rx,ry=[(124,165,82,31),(127,159,89,49),(125,155,84,59)][i]
    ellipse(g,cx,cy,rx,ry,PALETTE['stone'])
    ellipse(g,cx,cy-7,rx*.84,ry*.84,'#ded7dc')
    corners=[[(72,139),(113,120),(172,128),(142,151)],
             [(82,114),(140,100),(183,120),(116,143)],
             [(93,101),(152,94),(177,120),(93,129)]][i]
    a,b,c,d=corners
    def side(p,q,h,color):
        poly(g,[p,q,(q[0],q[1]+h),(p[0],p[1]+h)],color)
    h=[14,17,15][i]
    poly(g,corners,paint('base'))
    for p,q,col in [(a,d,'#474550'),(d,c,'#574f4f')]:
        side(p,q,h,col)
        if abs(q[0]-p[0])<4:continue
        plate=elem(g,'g',transform=f'matrix({(q[0]-p[0])/100} {(q[1]-p[1])/100} 0 1 {p[0]} {p[1]})')
        for k,w in [(4,59),(65,31)]:
            rect(plate,k,1,w,h-2,'#37343c',stroke='#9a8469',stroke_width=.8)
            for row in range(4):
                for l in range(4):
                    xx=k+w*.12+l*w*.19+row%2*1.3
                    line(plate,xx,3+row*2,xx+w*.14,3+row*2,'#ac9883',.42)

def sculpted_head(g,x,y,scale,angle,r):
    face=elem(g,'g',transform=f'translate({x} {y}) rotate({angle}) scale({scale})')
    path(face,'M-7 -2 Q-9 -11 0 -12 Q9 -11 8 -3 L7 1 L8 3 L6 4 Q5 11 1 11 L-4 8 L-7 3Z',paint('face'))
    path(face,'M-7 1 Q-12 -4 -7 -10 Q-2 -17 5 -12 Q10 -10 8 -4 Q3 -7 -1 -3 L-5 -1 L-6 4Z',paint('metal'))
    for j in range(30):
        x=r.uniform(-7,7);y=r.uniform(-11,-4)
        if (x/8)**2+((y+7)/6)**2<1:
            ellipse(face,x,y,r.uniform(.65,1.5),.9,r.choice(['#656471','#7b8090','#595967','#4a4a58']))
    path(face,'M1 0 Q4 -2 6 0 L4 1Z M3 6 Q5 5 6 5 L5 7Z','#393943')

def standing(g,i,r):
    x,y,sx,sy=[(111,36,1,1),(121,13,1.08,1.12),(131,6,-.91,1.0)][i]
    g=elem(g,'g',transform=f'translate({x} {y}) scale({sx} {sy})')
    path(g,'M-6 5 Q-14 6 -16 13 Q-19 22 -19 37 L-26 64 Q-22 78 -15 84 Q-12 90 -13 95 L-7 96 L-4 86 Q2 69 10 53 L8 30 Q18 25 10 12 L4 5Z',paint('cloth'))
    path(g,'M-12 14 Q-6 20 -12 40 Q-16 61 -17 80 Q-23 69 -20 58Z',paint('metal'))
    path(g,'M0 9 Q4 22 0 35 Q-5 50 -8 76 Q-1 50 7 40 Q12 25 8 15Z',paint('seat'))
    sculpted_head(g,0,-4,.7,7,r)
    path(g,'M-13 -1 Q-23 1 -20 11 L-17 19 L-11 25 L-9 36 L-5 37 L-6 21 Q-2 17 -3 12 L0 9 L-3 6Z',paint('metal'))
    sculpted_head(g,-6,-1,.52,-12,r)
    path(g,'M-18 5 Q-19 18 -7 17 L2 11 L5 12 Q1 19 -6 21 Q-18 24 -20 12Z',paint('face'))

def seated(g,i,r):
    x,y,sx,sy=[(143,60,1,1),(136,47,1.09,1.02),(124,37,1.02,1.01)][i]
    g=elem(g,'g',transform=f'translate({x} {y}) scale({sx} {sy})')
    # Raised arm, ribcage, and the fabric cascading over the support.
    path(g,'M-5 8 Q-12 7 -18 9 Q-27 6 -36 8 Q-42 7 -43 3 L-47 7 Q-44 15 -37 18 Q-32 20 -27 20 Q-30 38 -35 49 Q-38 61 -41 67 Q-42 72 -33 71 L-22 68 L-4 57 L10 42 Q17 33 12 17 Q11 10 3 9Z',paint('cloth'))
    path(g,'M-9 8 Q-22 10 -25 16 Q-22 25 -24 32 Q-22 43 -18 47 Q-8 51 1 41 Q8 31 8 18 Q6 12 -1 10Z',paint('face'))
    path(g,'M-32 15 Q-28 18 -30 27 L-35 53 Q-40 65 -39 69 Q-33 70 -30 65 Q-29 49 -23 37 L-21 21Z',paint('metal'))
    path(g,'M-4 9 L-5 4 L-1 0 L5 3 L3 11Z','#574f58')
    sculpted_head(g,0,-3,1.12,23,r)
    path(g,'M8 11 Q13 8 15 19 Q16 41 17 49 Q25 51 18 58 Q11 62 10 70 Q7 76 2 76 L-21 78 Q-27 77 -28 72 Q-31 60 -24 48 Q-16 57 -6 53 Q2 43 5 29Z',paint('cloth'))
    path(g,'M12 16 Q15 38 10 48 Q6 64 -15 74 Q-5 74 2 65 Q13 54 14 41Z','#76717c')
    path(g,'M-23 49 Q-21 56 -12 56 L0 52 Q-10 64 -18 60 Q-23 58 -23 49Z','#3d3a44')
    path(g,'M-24 55 Q-27 69 -18 73 Q-10 73 0 60 Q-15 84 -25 73Z',paint('metal'))
    path(g,'M13 50 Q21 47 20 53 Q24 58 15 62 L10 65 Q10 72 15 76 L10 77 Q5 75 5 65 Q4 61 9 58Z',paint('seat'))

def scene(svg,i):
    x=LAYOUT['frames'][i];y=LAYOUT['y']; w=LAYOUT['frame_width'];h=LAYOUT['frame_height']
    g=group(svg,f'courtyard-frame-{i+1}',transform=f'translate({x} {y})')
    cp=elem(g,'clipPath',id=f'frame-clip-{i}');rect(cp,0,0,w,h,'white')
    interior=elem(g,'g',clip_path=f'url(#frame-clip-{i})')
    r=Random(101+i)
    background(group(interior,f'courtyard-{i+1}'),i,r)
    plinth(group(interior,f'pedestal-{i+1}'),i)
    standing(group(interior,f'standing-figures-{i+1}'),i,r)
    seated(group(interior,f'seated-figure-{i+1}'),i,r)
    rect(g,0,0,w,h,'none',stroke='black',stroke_width=2.8)

def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}',
                   attrib={'stroke-linejoin':'round','stroke-linecap':'round'})
    elem(svg,'title').text='Reuse opportunities in 3D Gaussian depth sorting'
    gradients(elem(svg,'defs'));rect(svg,0,0,w,h,'white')
    time=group(svg,'timeline')
    label(time,495.6,43,'Timeline')
    arrow(time,22,62.3,1017.8,62.3)
    for i,x in enumerate([161,497.2,832.9]):
        line(time,x,53.1,x,70.3)
        frame_label(time,LAYOUT['frames'][i]+145,96,i+1,prefix=True)
        scene(svg,i);diagram(svg,i);order_panel(svg,i)
    ET.indent(svg)
    for node in svg.iter('text'):
        if len(node):
            if not (node.text or '').strip(): node.text=None
            for span in node: span.tail=None
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
