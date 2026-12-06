"""Editable vector reconstruction of the activation-weight co-quantization diagram."""
from math import atan2, degrees
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'white':'#FFFFFF', 'ink':'#000000', 'weights':'#DAE8FC', 'blue':'#6C8EBF',
    'training':'#F8CECC', 'red':'#B85450', 'indices':'#B1DDF0', 'cyan':'#10739E',
    'weight_book':'#FFE6CC', 'gold':'#D79B00', 'activation_book':'#FFF2CC',
    'ochre':'#D6B656', 'lookup':'#D5E8D4', 'green':'#82B366', 'input':'#FFCC99',
    'charcoal':'#36393D', 'buffer':'#E1D5E7', 'purple':'#9673A6', 'gray':'#666666',
    'light_gray':'#F5F5F5', 'step_blue':'#1F8FFB', 'deep_blue':'#035DD6',
    'step_red':'#F5526B', 'deep_red':'#B00E10'
}
FONTS = {'sans':'Liberation Sans', 'math':'Liberation Serif'}
LAYOUT = {
    'canvas':(1084,589), 'divider':758.7,
    # x, y, width, height, fill, outline
    'panels':{
        'weights':(105.5,188,239.2,127.7,'weights','blue'),
        'training':(464.2,74.9,271.2,127.5,'training','red'),
        'indices':(67.4,334,94.1,159.5,'indices','cyan'),
        'weight-book':(183.5,396.2,241,75.6,'weight_book','gold'),
        'activation-book':(464.2,262.2,271.2,47.9,'activation_book','ochre'),
        'lookup':(464.2,334,271.2,151.6,'lookup','green'),
        'input':(802.9,58.9,127.5,231.3,'input','charcoal'),
        'buffer':(798.8,334,127.7,127.6,'buffer','purple')
    }
}
def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(PALETTE.get(v,v)) for k,v in attrs.items()})

def group(parent, name):
    return el(parent,'g',id=name)

def path(g,d,stroke='ink',width=1.6,fill='none',**attrs):
    return el(g,'path',d=d,fill=fill,stroke=stroke,stroke_width=width,**attrs)

def rect(g,x,y,w,h,fill,stroke='none',sw=1.6):
    return el(g,'rect',x=x,y=y,width=w,height=h,fill=fill,stroke=stroke,stroke_width=sw)

def label(g,x,y,value,size=22,*,math=False,bold=False,anchor='middle',fill='ink',transform=None):
    attrs = {'transform':transform} if transform else {}
    t=el(g,'text',x=x,y=y,font_family=FONTS['math' if math else 'sans'],font_size=size,
         font_style='italic' if math else 'normal',font_weight='bold' if bold else 'normal',
         text_anchor=anchor,fill=fill,**attrs)
    t.text=value
    return t

def grid(g,x,y,widths,rows,h,stroke):
    """Table with configurable column widths and equal row heights."""
    w=sum(widths)
    rect(g,x,y,w,rows*h,'none',stroke)
    xline=x
    for dx in widths[:-1]:
        xline+=dx
        path(g,f'M{xline} {y}v{rows*h}',stroke)
    for r in range(1,rows):
        path(g,f'M{x} {y+r*h}h{w}',stroke)

def brace(g,x,y,length,depth,angle):
    """Brace along local x, with shoulders and central cusp at local +y."""
    b=el(g,'g',transform=f'translate({x} {y}) rotate({angle})')
    m=length/2
    k=min(11,length/7)
    path(b,f'M0 0 Q0 {depth} {k} {depth} H{m-k} Q{m} {depth} {m} {2*depth} Q{m} {depth} {m+k} {depth} H{length-k} Q{length} {depth} {length} 0')

def dotted(g,x,y):
    label(g,x,y,'...',19)

def panels(svg):
    components={}
    for name,(x,y,w,h,fill,stroke) in LAYOUT['panels'].items():
        g=group(svg,name+'-panel')
        rect(g,x,y,w,h,fill,stroke)
        components[name]=g
    return components

def matrices(p):
    for x in (113.5,217.2,280.9):
        grid(p['weights'],x,196,[47.9],4,15.95,'blue')
        dotted(p['weights'],x+23,283)
    dotted(p['weights'],193.2,227.2)
    label(p['weights'],305,212,'1, 3',15)
    for x in (480.1,543.9,671.4):
        grid(p['training'],x,90.8,[47.9],6,15.94,'red')
    dotted(p['training'],631.6,146)
    for x,values in [(81.7,'0110'),(129.6,'0100')]:
        grid(p['indices'],x,350,[15.9],4,15.95,'cyan')
        for i,v in enumerate(values):
            label(p['indices'],x+8,364+i*16,v,15)
        dotted(p['indices'],x+9,434.5)
    dotted(p['indices'],114,372.5)
    for y in (65,130.7,226.5):
        grid(p['input'],818.7,y,[15.95]*6,1,47.9,'charcoal')
    label(p['input'],0,0,'...',19,transform='translate(860.5 203.5) rotate(90)')
    label(p['input'],0,0,'6, 3',16,transform='translate(820 251) rotate(90)')
    grid(p['buffer'],814.9,342,[15.94]*6,1,15.95,'purple')
    dotted(p['buffer'],863.5,380.5)

def codebooks(p):
    for name,xs,y,stroke,values,dotx in [
        ('weight-book',(199.3,263.1,360.7),404,'gold',('2,3','3,5'),339),
        ('activation-book',(480.1,543.9,671.4),270.2,'ochre',('6,2','4,5'),632)]:
        g=p[name]
        for x in xs:
            grid(g,x,y,[9.7,38.2],2,16,stroke)
            for i in range(2):
                label(g,x+4.8,y+14.2+i*16,str(i),14)
                if x==xs[-1]:
                    label(g,x+23,y+14.2+i*16,values[i],15.5)
        dotted(g,dotx,y+19.5)
    for x in (223.5,384.5):
        dotted(p['weight-book'],x,458.4)

def lookup_tables(g):
    for y in (350,421.7):
        for x in (481.9,545.7,664.2):
            # Offset index headers form an L around the 2 by 2 array.
            grid(g,x+12,y,[17.1,17.1],1,14.6,'green')
            grid(g,x,y+14.6,[12,17.1,17.1],2,14.6,'green')
            for i in range(2):
                label(g,x+20.5+17.1*i,y+14,str(i),14)
                label(g,x+5.7,y+28.3+14.6*i,str(i),14)
            if x>660 and y==350:
                for i,val in enumerate(('18','28','23','37')):
                    label(g,x+20.5+(i%2)*17.1,y+28.4+(i//2)*14.6,val,13.5)
                rect(g,x+11,y+11.4,19.6,20.6,'none','red',2)
        dotted(g,623.5,y+28.7)
    for x in (508.7,691):
        dotted(g,x,411+(2 if x>600 else 0))

def flow(g,points,color):
    d='M'+' L'.join(f'{x} {y}' for x,y in points)
    path(g,d,color,3.2,stroke_dasharray='9.57 9.57')
    x,y=points[-1]; u,v=points[-2]
    tip=el(g,'g',transform=f'translate({x} {y}) rotate({degrees(atan2(y-v,x-u))})')
    path(tip,'M0 0 L-17 -9.5 L-12 0 L-17 9.5 Z','none',0,color)

def block_arrow(g,x,y,length,angle,fill,stroke,head=15):
    arrow=el(g,'g',transform=f'translate({x} {y}) rotate({angle})')
    path(arrow,f'M0 -4 H{length-head} V-11 L{length} 0 L{length-head} 11 V4 H0 Z',stroke,1.6,fill)

def connections(svg):
    g=group(svg,'data-flow')
    for pts,c in [
        ([(305,212),(383.5,400.7)],'blue'), ([(379,419.8),(148,358)],'blue'),
        ([(146,357.6),(673.6,357.6)],'red'),
        ([(819,250.2),(768.8,250.2),(768.8,238.3),(695.3,238.3),(695.3,269.2)],'red'),
        ([(671.4,278.1),(632.4,278.1),(632.4,372),(661.3,372)],'red'),
        ([(712.5,368.6),(813.7,349.6)],'red')]:
        flow(g,pts,c)
    for x,y,length,angle,fill,stroke,head in [
        (241.3,330.8,55,90,'light_gray','gray',17),
        (528.3,215.2,38.6,90,'light_gray','gray',17),
        (447.6,281.8,30.6,180,'weights','blue',15.5),
        (392,335,30.5,-90,'weights','blue',15.5),
        (413.2,298.2,62,35.4,'weights','blue',15.5)]:
        block_arrow(g,x,y,length,angle,fill,stroke,head)
    for x,y,r,op in [(392.5,278.4,16,'times'),(784.7,339.3,12,'plus')]:
        el(g,'circle',cx=x,cy=y,r=r,stroke='ink',stroke_width=1.6,fill='white')
        lines=el(g,'g',transform=f'translate({x} {y}) rotate({45 if op=="times" else 0})')
        path(lines,f'M{-r} 0h{2*r} M0 {-r}v{2*r}')

def dimensions(svg):
    g=group(svg,'dimension-annotations')
    for args in [(105.5,188,121.2,7.9,90),(101.7,312,246.7,7.9,0),
                 (328.8,194,64,-7.9,90),
                 (464.2,90.8,95.7,7.9,90),(480.1,90.8,51.8,-7.9,0),
                 (466,262.2,267.2,-6.6,0),(719.4,270.2,31.9,-7.9,90),
                 (408.6,404,31.9,-7.9,90),(818.7,59,95.7,-3.3,0),
                 (930.4,65,225.2,-7.9,90),(926.5,334,127.6,-7.9,90),
                 (806.8,462,119.7,7.7,0)]:
        brace(g,*args)
    for x,y,s in [(73,270,'M'),(225,346.5,'D'),(360,234,'G'),(440.5,147.2,'L'),
                  (506,70,'v'),(616,246,'D'),(867,49,'L'),(963,187,'D'),
                  (958,409,'M'),(867,501.5,'L')]:
        label(g,x,y,s,24,math=True)
    for x,y,sub in [(429,428.2,'w'),(734.3,293.5,'a')]:
        label(g,x,y,'c',23,math=True,anchor='start')
        label(g,x+10,y+3,sub,17,math=True,anchor='start')

def annotations(svg):
    g=group(svg,'process-labels')
    for x,y,s in [(441.75,37.5,'Preprocessing'),(942.25,37.5,'Inference')]:
        label(g,x,y,s,23.93,bold=True)
    blocks=[
        (215.55,155.25,27.1,['Weight','Matrix']),
        (368.5,110.75,27.1,['Training','Activation','Matrix']),
        (456.3,222.15,27,['Activation','Codebooks']),
        (97.75,517.3,27,['Weight centroid','indices']),
        (312.7,488.5,27,['Weight Codebooks']),
        (998.15,215.95,27,['Inference','Activation','Matrix']),
        (998.15,450.3,27.1,['Output','Accumulation','Buffer']),
        (324,526.8,27,['Clustering & find','closest centroid']),
        (608.4,536.25,27.2,['Pre-compute Dot-','product Lookup Table']),
        (913.55,314.65,27,['Find closest centroid']),
        (893.6,536.25,27,['Access Table and','Accumulate'])]
    for x,y,dy,lines in blocks:
        for i,s in enumerate(lines):
            label(g,x,y+dy*i,s,22.33)
    label(g,687.3,223.9,'Differentiable Learning',20.73)
    label(g,0,0,'MD/Gv',24,math=True,transform='translate(576.3 504.4) scale(1.15 1)')
    label(g,659.8,504.6,'Tables',19.8)
    for x,y,n,c in [(209.2,522.6,1,'blue'),(559.7,219.2,1,'blue'),(480.2,535.3,2,'blue'),
                    (786.9,298.3,3,'red'),(783,531.2,4,'red')]:
        el(g,'circle',cx=x,cy=y,r=16,fill=f'url(#badge-{c})')
        label(g,x,y+9,str(n),25,bold=True,fill='white')

def main():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    defs=el(svg,'defs')
    for c in ('blue','red'):
        grad=el(defs,'linearGradient',id='badge-'+c,x1='8%',y1='57%',x2='94%',y2='43%')
        for offset,key in [(0,'step_'+c),(1,'deep_'+c)]:
            el(grad,'stop',offset=offset,stop_color=key)
    rect(svg,0,0,w,h,'white')
    p=panels(svg)
    matrices(p)
    codebooks(p)
    lookup_tables(p['lookup'])
    path(svg,f'M{LAYOUT["divider"]} 62.7v478.5','gold',3.2,stroke_dasharray='9.57 9.57')
    connections(svg)
    dimensions(svg)
    annotations(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
