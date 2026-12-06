"""Rebuild Figure 5 with editable SVG primitives. Coordinates are in page pixels."""
from pathlib import Path
from math import hypot, atan2, degrees
import xml.etree.ElementTree as ET

PALETTE = dict(paper='#ffffff', ink='#000000', rms='#dae8fc', soft='#d5e8d4',
               swiglu='#ffcc99', rope='#f8cecc', reduction='#fff2cc', module='#b0e3e6',
               vector='#006eaf', scalar='#ff9150', memory='#1ba1e2', exp='#77ced9',
               alu='#0050ef', op='#ffe6cc', register='#fad7ac', module_edge='#0e8088',
               blue_edge='#6c8ebf', red_edge='#b85450', green_edge='#82b366',
               op_edge='#ffab00', share='#ff0000', sigma='#777f91')
FONTS = dict(serif='Liberation Serif', sans='Liberation Sans', math='DejaVu Math TeX Gyre')
LAYOUT = dict(width=1823, height=990, lane_x=77, lane_width=1681.8,
              lanes=[('rms',252.7,459.3,'blue_edge'), ('soft',467,686,'green_edge'),
                     ('swiglu',693.7,796.3,'ink'), ('rope',803.9,968.7,'red_edge')])
SVG = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(LAYOUT['width']), height=str(LAYOUT['height']),
                 viewBox='0 0 {width} {height}'.format(**LAYOUT))


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(PALETTE.get(v,v)) for k,v in attrs.items()})


def group(name, parent=SVG, **attrs):
    return node(parent,'g',id=name,**attrs)


def rect(p,x,y,w,h,fill,edge='none',sw=1,rx=0):
    return node(p,'rect',x=x,y=y,width=w,height=h,fill=fill,stroke=edge,stroke_width=sw,rx=rx)


def path(p,d,color,width=1,fill='none',**attrs):
    return node(p,'path',d=d,fill=fill,stroke=color,stroke_width=width,**attrs)


def circle(p,x,y,r,fill,edge='none',sw=1):
    node(p,'circle',cx=x,cy=y,r=r,fill=fill,stroke=edge,stroke_width=sw)


def label(p,x,y,s,size=18,bold=False,italic=False,font='serif',anchor='start',color='ink',**attrs):
    t=node(p,'text',x=x,y=y,font_family=FONTS[font],font_size=size,font_weight='bold' if bold else 'normal',
           font_style='italic' if italic else 'normal',text_anchor=anchor,fill=color,**attrs)
    t.text=s
    return t


def sub(p,x,y,base,subscript,size=21):
    t=label(p,x,y,base,size,italic=True)
    node(t,'tspan',dy=size*.22,font_size=size*.66).text=subscript


def route(p,points,color='vector',width=4.6,arrow=True,radius=15,head=None):
    """Round polyline corners, reserving the final segment for a concave arrowhead."""
    pts=list(points)
    tip=pts[-1]
    x,y=tip
    dx,dy=x-pts[-2][0],y-pts[-2][1]
    length=hypot(dx,dy)
    ux,uy=dx/length,dy/length
    h=head or ((27 if color=='vector' else 23) if width>3 else 8*width)
    if arrow:
        pts[-1]=(x-.71*h*ux,y-.71*h*uy)
    d='M %g %g'%pts[0]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        l1,l2=hypot(a[0]-b[0],a[1]-b[1]),hypot(c[0]-b[0],c[1]-b[1])
        r=min(radius,l1/2,l2/2)
        before=tuple(b[i]+r*(a[i]-b[i])/l1 for i in (0,1))
        after=tuple(b[i]+r*(c[i]-b[i])/l2 for i in (0,1))
        d+=' L %g %g Q %g %g %g %g'%(*before,*b,*after)
    path(p,d+' L %g %g'%pts[-1],color,width)
    if arrow:
        node(p,'path',d=f'M0 0 L{-h} {-h*.35} L{-h*.76} 0 L{-h} {h*.35} Z',
             transform=f'translate({x} {y}) rotate({degrees(atan2(dy,dx))})',fill=color)


def memory(p,x,y,w=78,h=31,cols=5,rows=2,layers=2,offset=6):
    """A bank of tiled storage. (x,y) is the upper-left of the front layer."""
    for i in reversed(range(layers)):
        xx,yy=x+i*offset,y-i*offset
        rect(p,xx,yy,w,h,'memory','#c0e7f8',.65)
        for j in range(1,cols):
            path(p,f'M{xx+w*j/cols} {yy}v{h}','#c0e7f8',.65)
        for j in range(1,rows):
            path(p,f'M{xx} {yy+h*j/rows}h{w}','#c0e7f8',.65)


def mem_stack(p,x,y):
    for i in range(3):
        rect(p,x+i*4.8,y-i*4.8,69.7,69.7,'memory','paper',.8)
        for j in (1,2):
            path(p,f'M{x+i*4.8+23.2*j} {y-i*4.8}v69.7 M{x+i*4.8} {y-i*4.8+23.2*j}h69.7','paper',.8)


def operator(p,x,y,kind,r=22):
    circle(p,x,y,r,'op','paper',3)
    circle(p,x,y,r-2.4,'op','op_edge',.9)
    if kind=='sqrt':
        path(p,f'M{x-14.5} {y+.5}l4 -2 4.3 11.7 9 -21h13','ink',1.5)
        label(p,x+2,y+8,'x',23,italic=True)
        return
    if kind=='div':
        path(p,f'M{x-16} {y+2}h32','paper',2)
        for offset in (-8.5,12.5):
            circle(p,x,y+offset,3.4,'paper')
        return
    a,b=(15,2.1) if kind=='plus' else (13.8,1.9)
    if kind=='minus':
        d=f'M{-a} {-b}h{2*a}v{2*b}h{-2*a}Z'
    else:
        d=f'M{-b} {-a}H{b}V{-b}H{a}V{b}H{b}V{a}H{-b}V{b}H{-a}V{-b}H{-b}Z'
    path(p,d,'#c7b9a6',.65,'paper',transform=f'translate({x} {y}) rotate({45 if kind=="times" else 0})')


def block(p,x,y,w,h):
    rect(p,x,y,w,h,'module','module_edge',1.5)


def reduction(name,x):
    p=group(name,transform=f'translate({x} 369.2)')
    rect(p,0,0,361.5,175.5,'reduction','#efdcb0',.65,26)
    rect(p,24.2,21.8,69.5,110.3,'paper',rx=11)
    for yy in [43.5,65,86.5,110]:
        right=54 if yy<70 else 97.5
        path(p,f'M36 {yy} L58 {right} L81 76','#888888',.8)
        circle(p,36,yy,4.5,'paper','#888888',.8)
    for cx,cy in [(58,54),(58,97.5),(81,76)]:
        circle(p,cx,cy,4.5,'paper','#888888',.8)
    for pts in [[(93,67.5),(128,67.5)],[(158,86.3),(196,86.3)],[(265,86.3),(305,86.3)],
                [(286,86.3),(286,129.5),(111.5,129.5),(111.5,106.5),(128,106.5)]]:
        route(p,pts,width=1.4,radius=0,head=10)
    path(p,'M127.5 53.8 L158.3 69.3 V100.2 L127.5 117 V96.5 L148 85.6 L127.5 75.3Z','none',0,'alu')
    memory(p,188,72.2)
    rect(p,306,56.8,30.7,61.7,'register','#d79b59',.7)
    path(p,'M306 118.5l15.3 -12 15.4 12Z','#767676',.8,'paper')
    route(p,[(321.3,33.8),(321.3,56.8)],'ink',.5,head=4.5)
    for xx,yy,s,sz,b in [(321,30.5,'done',15,False),(229,125,'FIFO',16,True),(57,162.5,'ALU Tree',15.5,True)]:
        label(p,xx,yy,s,sz,b,anchor='middle')


def draw_wires():
    p=group('vector-dataflow')
    routes=[
        [(95.7,266.8),(994.8,266.1)],[(78.5,391),(234.5,391)],[(148.5,391),(148.5,310.2),(381.1,310.2)],
        [(458,308.5),(790.8,308.5),(790.8,413),(850.5,413)],[(1071.4,277.5),(1463.2,277.5),(1463.2,409.2)],
        [(977,324.3),(977,293)],[(1591.1,290),(1591.1,344.5)],[(1630,349),(1630,402.5)],
        [(1521,430.5),(1567,430.5)],[(1645,429.5),(1733,429.5)],[(77.5,518.3),(114,518.3)],
        [(190,518.3),(234.5,518.3)],[(148.6,534),(148.6,649.6),(354,649.6)],[(483,649.6),(572,649.6)],
        [(650,648.7),(786.4,648.7)],[(1011,650),(1051.6,650),(1051.6,558),(1278,558)],
        [(1051.6,602),(1051.6,558.7),(790.8,558.7),(790.8,501),(850.7,501)],
        [(1408,557.6),(1444,557.6)],[(1521,498),(1736,498)],[(77.6,715.2),(790.7,715.2)],
        [(403,715),(403,759.2),(1201.8,759.2),(1201.8,783.7)],[(77.6,786.9),(1161.8,786.9)],
        [(1010.9,710.8),(1356,710.8),(1356,778.8)],[(1240.3,789),(1288.4,789),(1288.4,735.3),(1444,735.3)],
        [(1412.3,790.6),(1464.7,790.6),(1464.7,762)],[(1521,726.3),(1736,726.3)],
        [(77,855.2),(450,855.2)],[(674,817.9),(1161.8,817.9)],[(1241,817.9),(1332,817.9)],[(1411,817.9),(1736,817.9)],
        [(605,895.6),(713,895.6)],[(835,895.6),(793,895.6)],[(975,895.5),(934,895.5)],[(1055,895.5),(1101,895.5)],
        [(1167,895.7),(1201.8,895.7),(1201.8,830.3)],[(752,919),(752,957.8),(1372.6,957.8),(1372.6,830.3)],
        [(965.8,837.5),(965.8,895.5)],[(1072,837.5),(1072,895.5)]]
    for i,pts in enumerate(routes):
        route(p,pts,head=22 if i in (5,6,37,38) else None)
    for x,y in [(148.5,392.4),(403,715.2)]:
        circle(p,x,y,4.8,'vector')
    s=group('scalar-dataflow')
    routes=[[(680.6,342.9),(727.9,342.9)],[(601.3,431.4),(750.3,431.4),(750.3,366.8)],
            [(773,344.6),(784,344.6)],[(799,344.1),(851.4,344.1),(851.4,342.9),(1012.7,342.9)],[(851.4,343.2),(851.4,298.8),(882.8,298.8)],
            [(966,289.5),(994.8,289.5)],[(1057,342.7),(1281.5,343.6)],[(1323,344.1),(1383,344.5)],
            [(1431.4,344.1),(1455.8,344.1)],[(1471,344.1),(1494.8,344.1)],[(1580,345),(1611.6,345),(1611.6,377.2),(1502,377.2),(1502,407.3)],
            [(1212.5,429.6),(1272,429.6)],[(1384.7,429.6),(1325.6,429.6)],[(1302.5,410.4),(1301,367)],
            [(601.4,497),(650.2,497)],[(609,497),(609,625.4)],[(609,549.2),(732.7,549.2)],
            [(734.5,493.4),(756.4,493.4),(756.4,529.2)],[(756.4,569.3),(756.4,614.2),(788.1,614.2)],
            [(1212,497),(1240.5,497),(1240.5,551)],[(1240.5,565),(1240.5,605.4)],
            [(1011.1,617.5),(1044,617.5)],[(1059,617.5),(1101.4,617.5)],[(1145,626.5),(1218.3,626.5)],
            [(1263.6,626.5),(1288,626.5)],[(1374,623.7),(1443.8,623.7)],
            [(1392.8,623.7),(1392.8,673.8),(1063.9,673.8),(1063.9,635.6),(1101.4,635.6)],[(1391,740.5),(1391,783.8)]]
    for i,pts in enumerate(routes):
        route(s,pts,'scalar',arrow=i not in (2,8,19,21))
    for x,y in [(851.4,343.2),(609,497),(610.4,549.2),(1392.8,623.7)]:
        circle(s,x,y,4.4,'scalar')
    for x,y in [(791,344.6),(1463,344.1),(1051.5,618)]:
        path(s,f'M{x-8} {y}a8 8 0 0 1 16 0','scalar',4.6)
    path(s,'M1240.5 550a8 8 0 0 1 0 16','scalar',4.6)
    path(p,'M1347.8 737a8.2 8.2 0 0 1 16.4 0','vector',4.6)


def rope():
    p=group('rotary-position-embedding')
    for x,y,h in [(449.5,808.4,93.5),(671.3,808.5,62.3),(605,866,62.4),(837.4,864.6,62),(932.2,864.6,62),(1104.2,864.6,62),(1166,864.6,62)]:
        path(p,f'M{x} {y}v{h}','ink',4.6)
    for pts in [[(453,824.2),(667.5,824.2)],[(485,824.2),(485,855.3),(667.5,855.3)],
                [(453,880),(604,880)],[(485,880),(485,911),(604,911)],[(1107,875.2),(1162,875.2)],
                [(1107,912.6),(1162,912.6)],[(930,873.7),(899.5,873.7)],[(873.5,873.7),(839.7,873.7)],
                [(930,915.8),(839.7,915.8)]]:
        route(p,pts,width=2.2,head=17)
    for y in [824.2,880]:
        circle(p,485,y,4.2,'vector')
    path(p,'M899.5 857.7v31.8l-24.5 -15.8Z','ink',1.4,'paper')
    circle(p,874,873.5,4,'paper','ink',1.4)
    mem_stack(p,976.8,858.6)
    label(p,1022,842.4,'bitmask',17,anchor='middle')
    for pts in [[(996,834.5),(965.8,834.5)],[(1048,834.5),(1074,834.5)]]:
        route(p,pts,'ink',1.5,head=15)
    sub(p,504,844.7,'X','even',23); sub(p,517,933,'X','odd',23)
    for x,y,s in [(820,854.5,'−sinθ'),(913,854.5,'sinθ'),(862.5,940,'cosθ'),(1108,862.2,'cosθ'),(1109,940,'sinθ')]:
        label(p,x,y,s,22,italic=True)
    label(p,992,947.4,'ROT MEM',21,italic=True)


def draw():
    rect(SVG,0,0,LAYOUT['width'],LAYOUT['height'],'paper')
    p=group('page-heading')
    label(p,18.6,46,'SkipOPU',37,letter_spacing=.18)
    label(p,1804.7,46,'13',35.8,anchor='end')
    label(p,20,160,'4.3',35.3,True,letter_spacing=1.35)
    label(p,105,160,'Tile-based nonlinear processing engine',37,True,letter_spacing=1.47)
    p=group('operation-lanes')
    for color,y,bottom,edge in LAYOUT['lanes']:
        rect(p,LAYOUT['lane_x'],y,LAYOUT['lane_width'],bottom-y,color,edge,1.5)
    for x,y,s in [(92,445,'RMSNorm'),(98,677.8,'Softmax'),(1652.8,781.7,'SwiGLU'),(101,955.5,'ROPE')]:
        label(p,x,y,s,25,True)
    draw_wires()
    p=group('shared-resources')
    for d,tip,angle in [('M747 869 Q566 746 483 544 Q445 433 437 333',(437,331),-94),
                        ('M1393 527 Q1490 463 1564 442',(1568,441),-20),
                        ('M1325 588 Q1251 667 1221 780',(1221,785),103)]:
        # Left sharing arc ends at both multiplier blocks.
        path(p,d,'share',1.5,stroke_dasharray='4 5')
        path(p,'M0 0l-13 -6 3.5 6 -3.5 6Z','none',0,'share',transform=f'translate{tip} rotate({angle})')
    path(p,'M749 872l-14 -3 7 -2 1 -7Z','none',0,'share')
    label(p,712,841,'share',18,font='sans',color='share')
    label(p,1387,497,'share',18,font='sans',color='share')
    reduction('reduction-unit-1',235.3)
    reduction('reduction-unit-2',849.6)
    p=group('reduction-labels')
    label(p,349,573.8,'Reduction Unit 1',18.5,True)
    label(p,1086,362.5,'Reduction Unit 2',18.5,True)
    for x,y in [(662,343),(1370.7,402)]:
        label(p,x,y-4,'1',16,anchor='middle'); path(p,f'M{x-8.2} {y+2.4}h16.4','ink',1)
        label(p,x,y+17,'D',16,italic=True,anchor='middle')
    sub(p,801,336.6,'x','mean',16)
    p=group('tile-buffers')
    for x,y,w,h in [(352.5,619.3,130.4,60.5),(1278,527.6,130,60.4)]:
        block(p,x,y,w,h); memory(p,x+21.7,y+(17.1 if x>1000 else 20.1))
    for x,y,name in [(651,484,'FIFO1'),(1290,614.3,'FIFO2')]:
        memory(p,x,y);label(p,x+40,y+56.8 if name=='FIFO1' else y+52.8,name,19,True,anchor='middle')
    t=label(p,607.5,485.6,'m',18,italic=True)
    node(t,'tspan',dy=3,font_size=12).text='i'
    label(p,623.5,479.2,'new',12,italic=True)
    sub(p,743,484.9,'m','i',17)
    for x,y,memname in [(882.2,285.4,'μ MEM'),(1496.3,332.1,'σ MEM')]:
        memory(p,x,y)
        label(p,x+(7 if x<1000 else 13),y+(53 if x<1000 else -11),memname,20.5,italic=True)
    mem_stack(p,1619.2,268.6)
    label(p,1658,356.8,'γ MEM',20.5,italic=True)
    label(p,985.2,315.6,'bitmask',18)
    label(p,1551,284.6,'bitmask',18)
    p=group('arithmetic-operators')
    for x,y,w,h,k in [(380.4,285.5,77.5,46.8,'times'),(994,254.2,77.6,46.8,'minus'),(1568,406.5,77.5,46.6,'times'),
                       (572,625.6,77.6,46.6,'minus'),(713,872.3,77.6,46.6,'times'),
                       (1162.9,782.3,77.6,46.6,'times'),(1333.6,783.9,77.6,46.5,'plus')]:
        block(p,x,y,w,h); operator(p,x+w/2,y+h/2,k)
    for x,y,k in [(750.3,344.4,'times'),(1034.8,342.8,'times'),(1301,344.5,'minus'),(1405,344.5,'sqrt'),
                  (1301,429.6,'times'),(756.4,547.6,'minus'),(1122.5,626.9,'times'),(1240.6,626.9,'plus')]:
        operator(p,x,y,k)
    block(p,1443.8,407.9,77.6,357.3); operator(p,1481,591.2,'div',28.5)
    block(p,112.8,502.8,77.8,31.3)
    label(p,120.5,528.3,'÷',29)
    path(p,'M141 519l3.5 -1 4.8 11.5 9.3 -24h23','ink',1.6)
    sub(p,161,526.2,'d','k',21)
    p=group('exponential-unit')
    rect(p,790.6,594.4,217.5,155.3,'exp','blue_edge',1.4,23)
    for x,y in [(790.6,652),(989.5,650.8)]:
        path(p,f'M{x} {y}l18.4 20 -18.4 19Z','ink',1.5)
    label(p,813.5,676.5,'a',21,italic=True); label(p,964,676.5,'e',22,italic=True); label(p,974.5,666.6,'a',15,italic=True)
    path(p,'M880.7 635.7H930l-14 16.4 -13.7 -16.4 -14 16.4 14 16.2 -14 16.3 14 16.1h-21.6l-14 -16.1 14 -16.3 -14 -16.2Z','none',0,'sigma')
    path(p,'M902.3 700.7l13.7 -16.2 14 16.2Z','none',0,'sigma')
    p=group('gate-input-labels'); sub(p,99,734.2,'X','gate',23); sub(p,99,774.6,'X','up',23);label(p,1402.8,763.3,'1',19)
    rope()
    p=group('legend')
    rect(p,1560.1,546.3,175.4,121.1,'paper','ink',1.5)
    for y,c,s in [(570.3,'vector','vector'),(634.6,'scalar','scalar')]:
        route(p,[(1584.2,y),(1642,y)],c,head=27)
        label(p,1649.3,y-6.5,s,18.5,font='sans')
        label(p,1649.3,y+17,'dataflow',18.5,font='sans')


if __name__=='__main__':
    draw()
    ET.indent(SVG)
    ET.ElementTree(SVG).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)
