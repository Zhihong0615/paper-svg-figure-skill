"""Generate the editable activation-VQ diagram with Python's standard library."""
from pathlib import Path
import xml.etree.ElementTree as ET
from math import hypot

PALETTE = dict(paper='#ffffff', ink='#000000', training='#f8cecc', red='#b85450',
               weights='#dae8fc', blue='#6c8ebf', codebook='#fff2cc', gold='#d6b656',
               tables='#d5e8d4', green='#82b366', activation='#ffcc99', charcoal='#383b3e',
               buffer='#e1d5e7', purple='#9673a6', divider='#d79b00', gray='#707070',
               light='#f5f5f5', blue1='#2192fd', blue2='#025ad4', red1='#f95670', red2='#af0d0e')
FONTS = dict(sans='Liberation Sans', math='Liberation Serif')
LAYOUT = dict(canvas=(1080,614), training=(369.5,68.4,300.1,141.4),
              weights=(69.7,355.2,264.8,141.4), codebook=(369.5,275.8,300.1,53.1),
              tables=(387.1,355.2,273.8,141.7), activation=(744.5,50.6,141.2,256.3),
              buffer=(740.1,355.2,141.3,141.7), pitch=17.65, division=695.9)

def el(g,tag,**attrs):
    return ET.SubElement(g,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(g,name): return el(g,'g',id=name)
def color(c): return PALETTE.get(c,c)
def rect(g,x,y,w,h,fill,stroke='none',sw=1.75):
    return el(g,'rect',x=x,y=y,width=w,height=h,fill=color(fill),stroke=color(stroke),stroke_width=sw)
def path(g,d,stroke='ink',sw=1.75,fill='none',**attrs):
    return el(g,'path',d=d,stroke=color(stroke),stroke_width=sw,fill=color(fill),**attrs)
def line(g,x,y,X,Y,c='ink',sw=1.75,**attrs):
    return path(g,f'M{x} {y} L{X} {Y}',c,sw,**attrs)
def label(g,x,y,s,size=26.46,anchor='start',math=False,bold=False,fill='ink'):
    node=el(g,'text',x=x,y=y,font_family=FONTS['math' if math else 'sans'],
            font_size=size,text_anchor=anchor,font_style='italic' if math else 'normal',
            font_weight='bold' if bold else 'normal',fill=color(fill))
    node.text=s
    return node
def lines(g,x,y,words,dy=31.8,size=26.46):
    for i,s in enumerate(words): label(g,x,y+i*dy,s,size,'middle')
def grid(g,x,y,widths,rows,pitch,stroke):
    w,h=sum(widths),rows*pitch
    rect(g,x,y,w,h,'none',stroke)
    for i in range(1,rows): line(g,x,y+i*pitch,x+w,y+i*pitch,stroke)
    for width in widths[:-1]:
        x+=width
        line(g,x,y,x,y+h,stroke)
def brace(g,x,y,length,depth,angle=0):
    """A symmetric brace along a local horizontal axis."""
    m=length/2
    d=depth
    k=min(14,length*.23)
    return path(g,f'M0 0 C0 {d*.52} 0 {d*.52} {k} {d*.52} H{m-k} Q{m} {d*.52} {m} {d} Q{m} {d*.52} {m+k} {d*.52} H{length-k} Q{length} {d*.52} {length} 0',transform=f'translate({x} {y}) rotate({angle})')
def block_arrow(g,x,y,X,Y,stem,head,tip,fill,stroke):
    import math
    length=hypot(X-x,Y-y)
    a=length-tip
    d=f'M0 {-stem/2} H{a} V{-head/2} L{length} 0 L{a} {head/2} V{stem/2} H0 Z'
    path(g,d,stroke,1.8,fill,transform=f'translate({x} {y}) rotate({math.degrees(math.atan2(Y-y,X-x))})')
def panel(root,key,fill,stroke):
    g=group(root,key)
    rect(g,*LAYOUT[key],fill,stroke)
    return g
def badge(g,x,y,n,grad):
    el(g,'circle',cx=x,cy=y,r=17.7,fill=f'url(#{grad})')
    label(g,x,y+9.6,str(n),28,'middle',bold=True,fill='paper')

def build():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',dict(xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}'))
    defs=el(root,'defs')
    for name in ('blue','red'):
        grad=el(defs,'linearGradient',id=name+'Step',x2='100%',y2='0%')
        for i in (1,2): el(grad,'stop',offset=i-1,stop_color=color(name+str(i)))
    rect(root,0,0,w,h,'paper')
    p=LAYOUT['pitch']
    g=group(root,'phase-headings')
    label(g,250.2,40.1,'Preprocessing',bold=True)
    label(g,839.2,40.1,'Inference',bold=True)
    line(g,LAYOUT['division'],54.8,LAYOUT['division'],585.2,'divider',3.5,stroke_dasharray='10.6 10.6')
    g=panel(root,'training','training','red')
    for x in (387.2,457.9,599.1): grid(g,x,86,[3*p],6,p,'red')
    label(g,545,146,'...',21)
    brace(g,369.3,86,106,16,90)
    brace(g,387.2,86,57.6,-17)
    label(g,334.5,147.7,'L',27,math=True)
    label(g,409,62.6,'v',25,math=True)
    lines(g,254.15,110.8,['Training','Activation','Matrix'])
    g=panel(root,'weights','weights','blue')
    for x in (78.6,193.4,264): grid(g,x,364.1,[3*p],1,p,'blue')
    label(g,149,375.5,'...',21)
    label(g,271.5,379.0,'1, 3',21.45)
    label(g,280.4,411,'...',21)
    brace(g,69.7,380.6,108.7,16.3,90)
    brace(g,65.2,492.4,273.6,16.5)
    label(g,21.4,444.5,'M',27,math=True)
    label(g,182.7,531,'D',27,math=True)
    lines(g,139.4,310.3,['Weight','Matrix'])
    g=panel(root,'codebook','codebook','gold')
    for x in (387.2,457.9,599.1):
        grid(g,x,284.7,[11.2,41.6],2,p,'gold')
        for i in range(2): label(g,x+0.4,300+i*p,str(i),16)
    for y,s in [(299.4,'6,2'),(317,'4,5')]: label(g,610, y,s,21.1)
    label(g,545.1,305.1,'...',21)
    brace(g,371.4,282.7,296.5,-17.2)
    brace(g,652.2,284.6,35.4,-17,90)
    label(g,517.7,266,'D',27,math=True)
    label(g,667.6,311,'c',24,math=True)
    label(g,679.1,314,'a',16,math=True)
    lines(g,333.5,234.4,['Centroids in','Codebooks'])
    g=panel(root,'tables','tables','green')
    for x in (404.9,475.6,590.2):
        for y in (373.1,443.8):
            grid(g,x,y,[11.2,32.9 if x<590 else 41.6],2,p,'green')
            for i in range(2): label(g,x+.4,y+15+i*p,str(i),16)
    for i,s in enumerate(['12','19']): label(g,611.8,388+i*p,s,21.2)
    for x,y in [(545.1,396.9),(430.6,432.2),(607.1,432.2),(545.1,467.6)]: label(g,x,y,'...',21)
    for x,s in [(448,'M'),(479,'×'),(505,'D'),(525,'/'),(537.2,'v')]:
        label(g,x,538,s,27,math=True)
    label(g,558.7,537.8,'Tables',21.3)
    g=panel(root,'activation','activation','charcoal')
    for y in (57.2,130,236.3): grid(g,762,y,[p]*6,1,3*p,'charcoal')
    label(g,810,201,'...',21).set('transform','rotate(90 810 201)')
    label(g,762,248,'6, 3',17.7).set('transform','rotate(90 762 248)')
    brace(g,762,57.2,106,-19)
    brace(g,886,57.2,250.8,-16.7,90)
    label(g,807.4,38.1,'L',27,math=True)
    label(g,911.6,191.7,'D',27,math=True)
    lines(g,956.2,227.3,['Inference','Activation','Matrix'])
    g=panel(root,'buffer','buffer','purple')
    grid(g,757.8,364.1,[p]*6,1,p,'purple')
    label(g,802,405.8,'...',21)
    brace(g,881.5,355.3,144.2,-16.7,90)
    brace(g,748.8,497.1,132.7,16.5)
    label(g,903.5,437.3,'M',27,math=True)
    label(g,807.4,540,'L',27,math=True)
    lines(g,986.1,444.4,['Output','Accumulation','Buffer'],30,24.7)
    g=group(root,'operations')
    block_arrow(g,440.7,223.9,440.3,266,9.4,25.5,18.2,'light','gray')
    block_arrow(g,351.5,297.6,317.4,297.6,6,23,17.5,'weights','blue')
    block_arrow(g,289.9,350.3,289.9,316.7,6,23,16.7,'weights','blue')
    block_arrow(g,313.1,315.3,368.9,355,5.7,22,17,'weights','blue')
    for x,y,symbol,r in [(290.3,293.7,'times',17.7),(724.2,361.2,'plus',13.3)]:
        el(g,'circle',cx=x,cy=y,r=r,fill=color('paper'),stroke=color('ink'),stroke_width=1.8)
        op=el(g,'g',transform=f'rotate({45 if symbol=="times" else 0} {x} {y})')
        line(op,x-r,y,x+r,y)
        line(op,x,y-r,x,y+r)
    for route,tip in [
        ('M762 262.6 H707 V249.4 H625.6 V268.4','M614.6 262.5 L625.6 268 L636.8 262.5 L625.6 285 Z'),
        ('M599.1 293.4 H581.4 V337.8 H596.8 V357.1','M585.6 350.8 L596.8 356.4 L608 350.8 L596.8 373.1 Z'),
        ('M643 381.8 H700.6 V373.1 H741.3','M735.6 362 L741.2 373.1 L735.6 384.2 L757.8 373.1 Z')]:
        path(g,route,'red',3.6)
        path(g,tip,'none',0,'red')
    g=group(root,'step-annotations')
    for x,y,n,grad in [(475.5,228.2,1,'blue'),(184.4,563,2,'blue'),(726.9,315.8,3,'red'),(722.5,563,4,'red')]:
        badge(g,x,y,n,grad+'Step')
    label(g,500.4,237.9,'Differentiable Learning',23)
    label(g,207.4,573.5,'Pre-compute Dot-product Lookup Table')
    label(g,752.1,333.2,'Find closest centroid',23)
    lines(g,850.3,561.1,['Access Table and','Accumulate'])
    return root

if __name__=='__main__':
    svg=build()
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)
