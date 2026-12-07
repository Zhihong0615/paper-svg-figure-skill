"""Editable reconstruction of I-DGNN, HPCA 2025, Fig. 2 (supplied crop)."""
from pathlib import Path
from math import atan2, degrees
import xml.etree.ElementTree as ET

PALETTE = dict(paper='#ffffff', panel='#f2f2f2', ink='#000000', stack='#b7a9ca',
               layer='#4d6499', flow='#2e74b6', recurrent='#1698a4', gcnbar='#6d80aa',
               rnnbar='#41a9b3', frame='#172b51', matrix='#e7e6e6', rose='#c07a91',
               gray='#7e7e7e', steel='#778bbe', cream='#fbe5d6', peach='#efa484',
               final='#d25858', red='#c00000', state='#70ad47', orange='#ed7d31',
               gold='#ffc000', charcoal='#585858', nodecream='#fce5d6')
FONTS = dict(sans='Lato', math='Liberation Serif')
LAYOUT = dict(width=1075, height=743, crop=(20,20,1035,703),
              stacks=[(36.6,113.8,'1'),(215.8,115.6,'2'),(418,118.6,'T')],
              gates=[(0,'Sigmoid'),(97.5,'Sigmoid'),(198.1,'Tanh'),(298.7,'Sigmoid')])
# Advances in em, measured from the paper's labels. These preserve the original
# typesetting when substituting the available Linux sans families.
ADVANCES = ({' ': 0.23, 'C': 0.535, 'G': 0.636, 'K': 0.523, 'L': 0.42, 'N': 0.646, 'R': 0.545, 'a': 0.477, 'e': 0.5, 'l': 0.227, 'n': 0.523, 'r': 0.349, 'y': 0.455}, {' ': 0.226, '(': 0.312, 'A': 0.601, 'C': 0.534, 'D': 0.636, 'F': 0.463, 'G': 0.637, 'H': 0.625, 'I': 0.263, 'K': 0.534, 'L': 0.425, 'N': 0.658, 'O': 0.675, 'R': 0.562, 'S': 0.472, 'T': 0.5, 'V': 0.588, '[': 0.325, 'a': 0.488, 'b': 0.538, 'c': 0.412, 'd': 0.538, 'e': 0.5, 'g': 0.477, 'h': 0.537, 'i': 0.25, 'm': 0.818, 'n': 0.54, 'o': 0.536, 'p': 0.538, 'r': 0.35, 't': 0.35, 'u': 0.538, 'v': 0.475, 'w': 0.75, 'y': 0.475})

def color(key):
    return PALETTE.get(key,key)

def node(parent,tag,**attrs):
    return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(p,name,**attrs):
    return node(p,'g',id=name,**attrs)

def rect(p,x,y,w,h,fill,stroke='none',sw=0,**extra):
    return node(p,'rect',x=x,y=y,width=w,height=h,fill=color(fill),stroke=color(stroke),
                stroke_width=sw,**extra)

def ellipse(p,x,y,rx,ry,fill,stroke='none',sw=0):
    return node(p,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=color(fill),stroke=color(stroke),stroke_width=sw)

def path(p,d,fill='none',stroke='none',sw=0,**extra):
    return node(p,'path',d=d,fill=color(fill),stroke=color(stroke),stroke_width=sw,**extra)

def wire(p,pts,col='ink',sw=2,head=False,dash=None):
    attrs=dict(stroke_dasharray=dash) if dash else {}
    if head:
        marker='small' if sw<1.1 else col
        attrs['marker_end']=f'url(#head-{marker})'
    node(p,'polyline',points=' '.join(f'{x},{y}' for x,y in pts),
         stroke=color(col),fill='none',stroke_width=sw,**attrs)

def text(p,x,y,s,size=19,bold=True,col='ink',width=None,rotation=0,math=False,italic=False):
    attrs={'font_family':FONTS['math' if math else 'sans'],'font_size':size,
           'font_weight':'bold' if bold else 'normal','fill':color(col)}
    if italic: attrs['font_style']='italic'
    if rotation: attrs['transform']=f'rotate({rotation} {x} {y})'
    if math:
        node(p,'text',x=x,y=y,**attrs).text=s
        return
    # Infer the original nominal point size from the role of the label.
    nominal = 20.833
    if (s in ('GNN Kernel','DG','(a)','(b)','(c)') or s=='RNN Kernel' and bold):
        nominal=25
    elif not bold or s in ('Combination','Aggregation'):
        nominal=22.917
    elif s in ('Tanh','Sigmoid'):
        nominal=18.75
    sx=.95 if bold else .975
    attrs['font-family']='Inter' if bold else 'DejaVu Sans'
    attrs.pop('font_family')
    attrs['font_size']=nominal*(.88 if bold else .84)
    if bold and s=='RNN Kernel':
        attrs['font-family']='DejaVu Sans'
        attrs['font_size']=nominal*.86
        sx=.90
    dx,dy=(.10,.20) if bold else (.1,-.15)
    if s=='GNN Kernel':dx,dy=.35,.5
    attrs['transform']=f'translate({x} {y}) rotate({rotation}) translate({dx} {dy}) scale({sx} 1)'
    starts=[0.]
    for letter in s[:-1]:
        starts.append(starts[-1]+nominal*ADVANCES[bold].get(letter,.5)/sx)
    node(p,'text',x=' '.join(f'{offset:.2f}' for offset in starts),y=0,**attrs).text=s

def formula(p,x,y,base,sup='',sub='',suffix='',col='ink'):
    text(p,x,y,base,21,math=True,italic=True,col=col)
    dx={'X':14.3,'W':20.5,'U':15,'H':16.5,'Z':13.2,'c':10.5,'z':10.7,'h':13.2}[base]
    for s,dy in [(sup,-8),(sub,4.7)]:
        if s:text(p,x+dx,y+dy,s,15,math=True,italic=any(c.isalpha() for c in s),col=col)
    if suffix:text(p,x+dx+(29.4 if '−' in sub else 10.1),y,suffix,19,width=22)

def dots(p,x,y,n=3,step=14.6,r=2.9):
    for i in range(n):ellipse(p,x+step*i,y,r,r,'ink')

def block_arrow(p,x,y,w,h,col='flow',right=False):
    transform=f'translate({x} {y})'+(' rotate(-90)' if right else '')
    shoulder=h-min(h/2,w/2)
    path(p,f'M {-w/4} 0 h {w/2} V {shoulder} H {w/2} L 0 {h} L {-w/2} {shoulder} H {-w/4} Z',col,transform=transform)

def snapshot(p,x,y,name,faded=False,change=False):
    g=group(p,'snapshot-'+name,transform=f'translate({x} {y})',opacity=.52 if faded else 1)
    coords={'A':(0,-76),'B':(-34,-38.3),'D':(-65.2,0),'C':(0,0),'E':(52.7,0),
            'F':(52.9,-38.5 if change else -43.4)}
    for a,b in ('AC','CE','EF','DC','BD','AB','BC'):
        if change and a+b=='BC':
            wire(g,[coords[a],coords[b]],'red',2.4,dash='2.5 4')
        else:wire(g,[coords[a],coords[b]],'ink',3.1)
    if change:wire(g,[(52.9,-76),coords['F']],'red',3,dash='4 3')
    for (label,(cx,cy)),fill in zip(coords.items(),('rose','charcoal','orange','steel','gold','nodecream')):
        ellipse(g,cx,cy,12.55,12.8,fill)
        text(g,cx-6.2,cy+7.5,label,20,False,'paper',width=12.5)
    if change:text(g,-29,-9,'×',26,False,'red',rotation=-34,math=True)

def gnn(p,x,y,t):
    g=group(p,'gnn-'+t,transform=f'translate({x} {y})')
    rect(g,0,0,150.8,256.35,'stack')
    text(g,15,26.8,'GNN Kernel',23)
    for name,bx,by in [('1',7.6,42.3),('2',8.2,99.8),('L',9.5,195.6)]:
        rect(g,bx,by,131.7,25.15,'layer',rx=4.1)
        text(g,bx+8.6,by+19.9,'GCN Layer '+name,20.8,False,'paper')
    for bx,by,fx,fy,layer in [(47.85,68.6,65.1,88.6,'1'),(46.7,125.6,62.8,147.6,'2'),
                               (45.5,163.7,61.7,186.1,'L−1'),(45.55,220.6,61.7,242.6,'L')]:
        block_arrow(g,bx,by,28.9,30.3)
        formula(g,fx,fy,'X',t,layer,'[v]')
    dots(g,29.5,159.3,6,6.8,1.3)

def matrix(p,x,y,t,hidden=False):
    g=group(p,('hidden-' if hidden else 'output-')+t,transform=f'translate({x} {y})')
    rect(g,0,0,79.5 if t=='1' and not hidden else 78.7,100,
         'final' if hidden and t=='T' else 'matrix','frame',2.08)
    left=10.3 if t=='1' and not hidden else 9.5
    for dy,fill in [(6.1,'rose'),(25.6,'gray'),(45.1,'steel'),(77.2,'cream' if t=='1' else 'peach')]:
        for j in range(3):rect(g,left+20.27*j,dy,18.74,17,fill,'ink',2.08)
    dots(g,left+13.5,69.6 if not hidden else (68.4 if t=='1' else 71),6,6.85,1.25)

def panel(p,name,x,y,w,h):
    g=group(p,name)
    rect(g,x,y,w,h,'panel')
    # Register each edge of the dotted frame to the original crop.
    phases={'dgnn-overview':(0.51,3.06,0,2.42),
            'gcn-detail':(3.08,.08,0,2.49),
            'lstm-detail':(2.53,1.84,4.15,.44)}[name]
    edges=[(x,y,x,y+h),(x+w,y,x+w,y+h),(x,y,x+w,y),(x,y+h,x+w,y+h)]
    for (x1,y1,x2,y2),phase in zip(edges,phases):
        node(g,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=color('ink'),
             stroke_width=2.083,stroke_dasharray='2.08333 2.08333',stroke_dashoffset=phase)
    return g

def overview(p):
    g=panel(p,'dgnn-overview',21,-53.8,573.9,776.9)
    for x,y,t,f,c in [(143.6,70.3,'1',True,False),(313.1,71.5,'2',False,False),(507.9,74.9,'T',False,True)]:
        snapshot(g,x,y,t,f,c)
    text(g,43.9,48.4,'DG',23,rotation=-90)
    for x,scale in [(72.3,1),(570.3,-1)]:
        path(g,'M0 110 C-7 110 -12.5 104 -12.5 97 V46 Q-12.5 33 -25.5 33 Q-12.5 33 -12.5 20 V-32',
             stroke='ink',sw=3.1,transform=f'translate({x} 0) scale({scale} 1)')
    for x,y in [(110.1,90.3),(285,91.2),(492.2,92.7),(113.2,372.3),(288.1,373.2),(506.6,376.1),
                (117,495.6),(292,496.6),(508.9,499.3)]:block_arrow(g,x,y,28.9,20.8)
    for x,y,t in LAYOUT['stacks']:gnn(g,x,y,t)
    for t,x,y,hx,hy in [('1',74.2,391.9,76.8,587.7),('2',249.4,394.4,251.2,590.2),('T',464.3,396,466.1,591.7)]:
        matrix(g,x,y,t)
        matrix(g,hx,hy,t,True)
    for t,x,y,tx,ty in [('1',32.2,515.7,41.1,544.4),('2',205.7,517.5,214.6,545.9),('T',445.8,520.5,452.4,548.9)]:
        k=group(g,'rnn-'+t)
        rect(k,x,y,133.7,45.5,'recurrent')
        text(k,tx,ty,'RNN Kernel',22)
    for x,y,w in [(169.7,538.4,33.6),(340.2,543.3,31.1),(412.4,544.9,33.6)]:
        block_arrow(g,x,y,25.7,w,'recurrent',True)
    for x,y in [(120.1,563.6),(295,564.5),(511.9,567.3)]:block_arrow(g,x,y,28.9,20.8,'recurrent')
    for x,y in [(406,36.7),(375.3,237.5),(376.2,448.5),(376.2,544.6),(377.2,634.4)]:dots(g,x,y)
    for x,y,base,t in [(180.5,415.4,'Z','1'),(332.7,451.4,'Z','2'),(552.2,456.9,'Z','T'),
                       (175.9,529.4,'H','1'),(341.9,531.4,'H','2'),(400.3,532.4,'H','T−1'),
                       (159.4,610.4,'H','1'),(330.8,644.4,'H','2'),(434,617.9,'H','T')]:
        formula(g,x,y,base,t,col='red' if base+t=='HT' else 'ink')
    for x,y,s in [(158.7,431.9,'Output'),(159,631.4,'Hidden'),(422.1,638.4,'Final')]:
        for j,word in enumerate((s,'Feature','Vectors')):
            px=([422.1,397.1,398.1][j] if s=='Final' else x)
            text(g,px,y+25*j,word,19,col='red' if s=='Final' else 'ink')
    text(g,302.1,716.4,'(a)',23,width=29)

def operator(p,x,y,s,r=11.8):
    ellipse(p,x,y,r,r,'panel','ink',2.08)
    if s=='o':ellipse(p,x,y,3.1,3.1,'none','ink',1.6)
    else:
        lines=[(-8.5,0,8.5,0),(0,-8.5,0,8.5)] if s=='+' else [(-6,-6,6,6),(-6,6,6,-6)]
        for x1,y1,x2,y2 in lines:wire(p,[(x+x1,y+y1),(x+x2,y+y2)],sw=1.65)

def dense_column(p,x,dy,shade):
    g=group(p,'vertex-'+shade,transform=f'translate({x} {dy})')
    for offset in [-58,0,58]:wire(g,[(offset,-5),(offset/6,28)],head=True)
    operator(g,0,40,'+')
    wire(g,[(0,52),(0,76)],head=True)
    for y,dx in [(76.9,-29.8),(212,-31.8)]:
        for j in range(3):rect(g,dx+20.27*j,y,18.74,17,shade,'ink',2.08)
    wire(g,[(-26,85.9),(29,85.9)],'paper',1.7,dash='7 12.5')
    for col in range(3):
        xx=(col-1)*30.23-1
        wire(g,[((col-1)*20.27+1,94),(xx,111.8-col*.6)],head=True)
        wire(g,[(xx,193),((col-1)*20.27-1,210)],head=True)
    for row in range(3):
        for col in range(3):
            xx=(col-1)*30.23-1
            yy=(121.2,151.85,183.65)[row]-(0,.38,1.35)[col]
            ellipse(g,xx,yy,9.2,9.15,'paper','ink',2.08)
            if row<2:
                for j in range(3):
                    wire(g,[(xx,yy+9.2),((j-1)*30.23-1,(142.7,174.5)[row]-(0,.38,1.35)[j])],sw=.95,head=True)

def gcn_detail(p):
    g=panel(p,'gcn-detail',606.98,-53.8,445.9,328.6)
    rect(g,616.9,-37,30.23,290.7,'gcnbar')
    text(g,639,163.4,'GCN layer 1',21,False,'paper',rotation=-90)
    wire(g,[(647.2,107.7),(1052.9,104.6)],sw=2,dash='8.3 6.25 2.1 6.25')
    dense_column(g,746.9,0,'rose')
    dense_column(g,949.5,-2.9,'peach')
    for x,y in [(837.6,87),(833.6,120),(837.4,222.5)]:dots(g,x,y,3,11.05,2.15)
    for x,y,s in [(674.2,244.9,'Intermediate'),(666.8,269.9,'Feature Vector'),
                  (820.6,167.9,'Layer1'),(815.3,192.9,'weights')]:text(g,x,y,s)
    formula(g,833.6,140.4,'W',sub='1')
    formula(g,652.1,226.9,'X','T','1','[A]')
    formula(g,924.5,252.9,'X','T','1','[G]')
    text(g,1037.1,87.4,'Aggregation',20.8,rotation=-90)
    text(g,1039,247.9,'Combination',20.8,rotation=-90)
    text(g,822.9,265.9,'(b)',23,width=29)

def gate(p,i,dy,activation):
    g=group(p,'gate-'+str(i+1),transform=f'translate(0 {dy})')
    for y,col,base in [(304.2,'layer','U'),(356.9,'peach','W')]:
        rect(g,703.9,y,32.3,28.45,col)
        formula(g,707.9 if base=='U' else 706.1,y+22 if base=='U' else y+21,base,sub='f')
    for x,y,c in [(771.6,315.6,'layer'),(771.25,367.9,'peach')]:
        wire(g,[(736,y+1.8),(759,y+1.8)],c,head=True)
        operator(g,x,y,'×')
    for pts,col in [([(779.5,323.7),(802,335.4)],'layer'), ([(780,360),(802,352.4)],'peach')]:
        wire(g,pts,col,head=True)
    for x0,y0,turn,end,col in [(615.3 if i==0 else 678.8,343.85 if i==0 else 344.9,772.3,326.1 if i==0 else 329.3,'layer'),
                                (618.1 if i==0 else 659.6,396.2 if i==0 else 399.05,771,379.6,'peach')]:
        wire(g,[(x0,y0),(turn,y0),(turn,end)],col,2.08,True)
    operator(g,810.6,343.6,'+')
    wire(g,[(822.6,344.3),(846.4,344.3)],head=True)
    rect(g,846.9,304.9,26.1,74.8,'none','ink',2.08)
    text(g,863.4 if i==0 else 864.8,373.4 if i==0 else (360.3 if i==2 else 372.4),
         activation,16.9,rotation=-90,width=61 if activation=='Sigmoid' else 39)

def rnn_detail(p):
    g=panel(p,'lstm-detail',608.2,284.7,443.5,435.4)
    rect(g,616.6,442.1,30.2,234.4,'rnnbar')
    text(g,638.8,612.9,'RNN Kernel',21,False,'paper',width=108,rotation=-90)
    wire(g,[(677.6,343),(678.8,645.3)],'layer',1.9)
    wire(g,[(658.1,397.4),(659.6,700.1)],'peach',1.9)
    for i,(dy,fn) in enumerate(LAYOUT['gates']):gate(g,i,dy,fn)
    wires=[
        ('state',[(614.1,292.6),(909.5,292.6),(909.5,332.7)]),
        ('ink',[(873,344),(895.6,344)]),('ink',[(873,432),(904.6,432),(904.6,467.3)]),
        ('ink',[(873,541.5),(906.9,541.5),(906.9,491.9)]),
        ('ink',[(920,344.5),(958.1,344.5),(958.1,379.7)]),
        ('ink',[(918.7,480.1),(957.6,480.1),(957.6,403)]),
        ('state',[(969.1,392),(1050.5,392)]),('ink',[(988.3,393.1),(988.3,515.2)]),
        ('ink',[(987.6,544.7),(987.6,627.4)]),('ink',[(873,641),(976.2,641)]),
        ('layer',[(999.4,642.2),(1052.9,643.1)])]
    for col,pts in wires:wire(g,pts,col,1.95,True)
    for x,y,s in [(908.5,344.5,'o'),(906.9,480.1,'o'),(957,392.1,'+'),(987.6,640.5,'o')]:
        operator(g,x,y,s)
    rect(g,950.2,516.8,74.8,26.1,'panel','ink',2.08)
    text(g,970.5,536.4,'Tanh',17)
    for x,y,base,t,col in [(615.1,315.9,'c','T−1','state'),(613.8,369.4,'h','T−1','layer'),
                           (615.8,421.9,'z','T','peach'),(1011.9,385.4,'c','T','state'),
                           (1015.6,635.9,'h','T','layer')]:formula(g,x,y,base,t,'v',col=col)
    text(g,823.5,714.4,'(c)',23,width=27)

def draw():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    node(svg,'title').text='Discrete-time DGNN model with GCN and LSTM kernel details'
    defs=node(svg,'defs')
    for col in ('ink','layer','peach','state'):
        marker=node(defs,'marker',id='head-'+col,markerWidth=13,markerHeight=13,refX=12,refY=6,
                    orient='auto',markerUnits='userSpaceOnUse')
        path(marker,'M0 0 L12 6 L0 12 Z',col)
    small=node(defs,'marker',id='head-small',markerWidth=9,markerHeight=9,refX=8.33,refY=4.17,orient='auto',markerUnits='userSpaceOnUse')
    path(small,'M0 0 L8.33 4.17 L0 8.33 Z','ink')
    clip=node(defs,'clipPath',id='figure-crop')
    rect(clip,*LAYOUT['crop'],'paper')
    rect(svg,0,0,w,h,'paper')
    frame=group(svg,'figure',clip_path='url(#figure-crop)')
    scene=group(frame,'panels',transform='translate(0.35 0.15)')
    overview(scene)
    gcn_detail(scene)
    rnn_detail(scene)
    links=group(scene,'detail-leaders')
    for a,b in [((553.9,159.2),(607.1,-53.1)),((557.9,187.3),(606.7,279.9)),
                ((572.9,520),(607.6,284.7)),((577.8,562.9),(608.1,705.7))]:
        wire(links,[a,b],sw=1,dash='3 1')
    ET.indent(svg,space='  ')
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    draw()
