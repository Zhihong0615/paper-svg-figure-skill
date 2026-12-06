"""Editable reconstruction of TeLLMe Fig. 7. Coordinates are source-image pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(white="#ffffff", ink="#000000", line="#36383c", q="#a1b66b",
               qport="#ccdba6", k="#ffccff", kport="#ffebff", v="#00cccc",
               vport="#ccffff", product="#d4e1f5", mac="#fad9d5", acc="#fff1cc",
               op="#ededed", buf="#cf6e3b", rust="#a1481f", out="#d5e7d4",
               green="#82b366", fifo="#79d3ff")
FONTS = dict(sans="Liberation Sans", serif="Liberation Serif")
LAYOUT = dict(width=1138, height=571, inset=(743.7,21,259.2,414.6),
              output=(745.9,442.1,259.3,67.9),
              mac=[(131.7,82.6),(131.7,172.9),(131.7,263.3),(134.6,364.9)],
              query=[(232.8,48.7,59.3,16.8,31.1),(227.9,139.1,62,8.6,19.2),
                     (230.7,229.5,62,13.5,24.6),(232.8,331.1,56.6,12.9,25.4)],
              products=[(341.6,82.6),(339.4,189.9),(337.2,274.6),(330.2,364.9)],
              rescale=[(540.6,82.6),(529.3,189.9),(520.8,274.6),(523.6,364.9)])

def elem(p,tag,**a):
    return ET.SubElement(p,tag,{k.replace('_','-'):str(v) for k,v in a.items()})
def group(p,name): return elem(p,'g',id=name)
def rect(p,x,y,w,h,color,edge='ink',r=0,**kw):
    return elem(p,'rect',x=x,y=y,width=w,height=h,rx=r,fill=PALETTE[color],
                stroke=PALETTE[edge],stroke_width=1.15,**kw)
def label(p,x,y,s,size=18.06,bold=True,anchor='middle',font='sans',color='ink',**kw):
    t=elem(p,'text',x=x,y=y,font_family=FONTS[font],font_size=size,
           font_weight='bold' if bold else 'normal',text_anchor=anchor,fill=PALETTE[color],**kw)
    t.text=s
    return t
def span(p,s,**kw): elem(p,'tspan',**kw).text=s
def wire(p,d,arrow=True,dash=None,width=1.2):
    attrs={'marker_end':'url(#tip)'} if arrow else {}
    if dash: attrs['stroke_dasharray']=dash
    return elem(p,'path',d=d,stroke=PALETTE['ink'],fill='none',stroke_width=width,**attrs)
def stack(p,x,y,w,h,color,offsets,edge='ink'):
    for dx,dy in reversed([(0,0),*offsets]):
        rect(p,x+dx,y+dy,w,h,color,edge)
def lines(p,x,baseline,strings,size,gap,**kw):
    for i,s in enumerate(strings): label(p,x,baseline+i*gap,s,size,**kw)
def port(p,x,y,w,name,color):
    g=group(p,name.lower()+'-port')
    rect(g,x,y,w,50.9,color,r=7)
    t=label(g,x+w/2-.4,y+20.7,name)
    span(t,'\u00a0INPUT',font_weight='normal')
    label(g,x+w/2-.55,y+43.5,'ADDRESS PORT',bold=False)
def token(p,x,y,symbol,index,size=25,anchor='start'):
    label(p,x,y,symbol,size,anchor=anchor,font='serif')
    # Set italic token indices and upright numerals on their own baseline.
    subx=x+size*.65
    label(p,subx,y+4,'N',size*.77,bold=False,font='serif',anchor='start',font_style='italic')
    if '−' in index:
        label(p,subx+size*.65,y+4,'−'+index[-1],size*.74,bold=False,font='serif',anchor='start')
def main_routes(p):
    g=group(p,'port-and-lane-connections')
    wire(g,'M173 51.7 H202.6 V65.6 H232.8')
    for x,y,end in [(200.6,156,228),(190.5,246.4,231),(179.6,350.1,233)]:
        wire(g,f'M{x} 52 V{y} H{end}',dash='3.3 3.3')
    wire(g,'M98.5 438.4 V335.6 H52.3 V233')
    wire(g,'M83 227 H117.5',False)
    for x,y in LAYOUT['mac']:
        wire(g,f'M117.5 227 V{y+22.6} H{x}')
    for (mx,my),(px,py),(ax,ay),bus,end in zip(LAYOUT['mac'],LAYOUT['products'],LAYOUT['rescale'],[711.2,701.4,688.7,676.4],[459.1,476.1,493.1,505.1]):
        wire(g,f'M{mx+96} {my+22.6} H{px-(4.1 if px>338 else 0)}')
        wire(g,f'M{px+108.7} {py+22.6} H{ax}')
        wire(g,f'M{ax+135.5} {ay} H{bus} V{end} H745.9')
    wire(g,'M473.9 467.7 H527.3')
    for route in ['M558 446.9 V341.6 H577.3 V235.1','M577.3 341.6 V296 H588.6 V127.8',
                  'M558 341.6 H568.8 V319.8','M558 446.9 V423.9 H571.6 V410.1']:
        wire(g,route)
def lanes(p):
    port(p,21.5,26.1,151.5,'QUERY','qport')
    port(p,21.5,438.4,154.1,'KEY','kport')
    port(p,307.1,442.4,166.8,'VALUE','vport')
    for name,x,y,off,color in [('k',21.5,197.9,[(16.6,-8),(29.2,-20.7)],'k'),
                               ('v',527.3,446.9,[(15.9,-5.7),(36.3,-11.3)],'v')]:
        g=group(p,name+'-multicast')
        if name=='v':
            wire(g,'M558 447 V410.1',False)
        stack(g,x,y,61.7 if name=='v' else 61.5,45.1 if name=='v' else 34.9,color,off)
        if name=='v': wire(g,'M558 446.9 V410.8',False)
        token(g,x+1,y+(25 if name=='v' else 20),name,'N−3')
    for i,(q,mac,prod,acc) in enumerate(zip(LAYOUT['query'],LAYOUT['mac'],LAYOUT['products'],LAYOUT['rescale'])):
        g=group(p,f'processing-element-{i+1}')
        x,y,w,b,c=q
        edge='line' if i==0 else 'ink'
        rect(g,x+c,y-(22.6 if i!=2 else 18.5),59.3,33.9,'q',edge)
        rect(g,x+b,y-11.3,59.3,33.9,'q',edge)
        rect(g,x,y,w,33.9,'q',edge)
        idx='N' if i==0 else f'N−{i}'
        token(g,x+(11.7 if i==0 else 1.1),y+19.5,'q',idx)
        x,y=mac;rect(g,x,y,96,45.2,'mac')
        lines(g,x+47.8,y+17.35,['Head-wise','MAC'],18.06,22.7)
        x,y=prod;stack(g,x,y,108.6,45.2,'product',[(18.2,-11.3),(40.8,-22.6)],'line')
        start=x+(11.4 if i==0 else 1.2)
        baseline=y+(24 if i==1 else 28.5)
        token(g,start,baseline,'q',idx,24.1)
        token(g,start+(32 if i==0 else 53),baseline,'k','N−3',24.1)
        x,y=acc;stack(g,x,y,96,45.2,'acc',[(22.6,-11.3),(39.5,-22.6)])
        lines(g,x+47.65,y+17.3,['Rescale &','Accm'],18.06,22.7)
    t=label(p,386.3,36.5,'N',16.8,bold=False,font='serif',anchor='start',font_style='italic')
    span(t,'Head',dy=2.5,font_size=12,font_style='normal')
    wire(p,'M385.1 82.6 C381 68.7 382.7 67.8 395.7 64.4 S414.6 61 410.7 48.4 C413.7 60.7 419 60.3 431 56.5 S448.9 49.2 450.4 65.7',False,width=3.7)

def operator(p,x,y,r,rows,size=13.6):
    elem(p,'circle',cx=x,cy=y,r=r,fill=PALETTE['op'],stroke=PALETTE['line'],stroke_width=1.15)
    gap=16.9
    shift=0.8 if size<12 else (-.65 if rows[0] in ('Sub','Exp') else 0)
    lines(p,x-.35,y+shift+size*.34-(len(rows)-1)*gap/2,rows,size,gap)
def accumulator_detail(p):
    g=group(p,'rescale-and-accumulate-detail')
    wire(g,'M636.7 82.6 L743.7 26.1 M636.7 127.8 L743.7 435.6',False,'2.2 6.7',2.2)
    x,y,w,h=LAYOUT['inset']
    box=rect(g,x,y,w,h,'acc',r=29,stroke_dasharray='2.26 4.518',stroke_dashoffset=1);box.set('stroke-width','2.25')
    routes=['M821.6 43.1 H924.6','M821.6 51.6 H844.8 V75.6 H867.6',
            'M789.5 110.8 V99.6 H867.6','M885 91 H907.6','M941.5 77.1 V60.1',
            'M941.5 105.2 V139.1','M941.5 127.9 H866 V137.3 H821.6',
            'M787.6 156 V161.8 H924.6','M958.4 43.1 H981.3 V178.7 H761 V252.2 H783.5',
            'M941.5 173 V189.9 H766.8 V353.8 H779','M874 207 V194.4 H967.4 V207',
            'M817.4 252.2 H851.1','M907.6 252.2 H930.1 V227.3 H947',
            'M896.4 263.5 V280.4','M916.1 300.1 H924.8 V235.1 H835.7 V274.6',
            'M789.1 302.9 H743.7','M851.3 302.9 H876.5','M970.5 247.7 V285.9',
            'M813 353.8 H827','M863.8 342.4 V336.5 H896.4 V319.9',
            'M900.5 353.8 H913.5 V337.9 H938.7 V350.6','M779.1 398.9 H743.7',
            'M876.4 406.1 H938.7 V392','M958.4 376.5 H970 V325.5',
            'M988 305.7 H991.8 V427.2 H827.7 V415.9']
    for d in routes:wire(g,d)
    rect(g,765.5,34.6,56.1,34,'product'); label(g,793,54.4,'qk',27,font='serif')
    elem(g,'polygon',points='867.9,59.7 884.9,82.6 884.9,99.6 867.9,122.4',fill=PALETTE['op'],stroke=PALETTE['line'],stroke_width=1.15)
    label(g,870.2,91,'>?',17,transform='rotate(90 870.2 91)')
    rect(g,907.6,77.1,67.8,28.1,'op','line');label(g,941.1,96.2,'New_max',13.6)
    for x,y,w,h,strings in [(753.7,110.8,67.9,45.3,['Buffer','Last_max']),
                              (789,274.6,62.3,56.6,['Buffer of','denom','value']),
                              (779.1,382,97.4,33.9,['Buffer of','output vector'])]:
        rect(g,x,y,w,h,'buf','rust')
        lines(g,x+w/2-.45,y+h/2+4.4-(len(strings)-1)*8.3,strings,13.6,16.6,color='white')
    rect(g,841.6,207,39.5,22.5,'v','line');label(g,861.3,220.7,'v',26,font='serif')
    for x,y,w,first,index in [(851.2,240.9,56.4,'s','(i)'),(827,342.4,73.5,'m','(i−1)')]:
        rect(g,x,y,w,22.5,'op','line')
        def math_run(dx,dy,text,size):
            label(g,x+dx,y+dy,text,size,bold=False,font='serif',anchor='start',font_style='italic')
        math_run(1.1,17.6,'e',17.5)
        math_run(8.3,11.5,first,13.3)
        math_run(8.3+(5.3 if first=='s' else 10),7.1,index,9)
        math_run(w-31.1,11.5,'−m',13.3)
        math_run(w-12,7.1,'(i)',9)
    for x,y,r,txt,size in [(941.5,43.1,17,['Sub'],13.6),(941.5,156,17,['Sub'],13.6),
            (800.5,252.2,17,['Exp'],13.6),(796,353.8,17,['Exp'],13.6),
            (896.4,300.1,19.8,['FMA'],13.6),(967.4,227.3,20.3,['Scalar','Mul'],10.2),
            (968.3,305.7,19.8,['Vec','Add'],13.6),(938.7,371.4,20.3,['Scalar','Mul'],10.2)]:
        operator(g,x,y,r,txt,size)
def output(p):
    g=group(p,'division-and-output')
    rect(g,*LAYOUT['output'],'out','green')
    lines(g,801,473.1,['Divde&','Output'],17,20.3)
    operator(g,866.1,476.1,20.9,['Scalar','Div'],11.4)
    wire(g,'M887 476.1 H931')
    rect(g,931.1,459.1,56,34,'fifo')
    lines(g,959.1,473.2,['Output','FIFO'],14.8,17.8)
def draw():
    w,h=LAYOUT['width'],LAYOUT['height']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    defs=elem(root,'defs');marker=elem(defs,'marker',id='tip',viewBox='0 0 11 11',refX=10.7,refY=5.5,markerWidth=11,markerHeight=11,orient='auto',markerUnits='userSpaceOnUse')
    elem(marker,'path',d='M0 .2 L10.7 5.5 L0 10.8 L3 5.5 Z')
    elem(root,'rect',width=w,height=h,fill='white')
    main_routes(root);lanes(root);accumulator_detail(root);output(root)
    # The supplied crop includes a narrow sliver of the neighbouring text column.
    clip=elem(defs,'clipPath',id='page-crop');elem(clip,'rect',x=1108,y=0,width=10,height=h)
    margin=group(root,'page-edge');margin.set('clip-path','url(#page-crop)')
    for y,s,x in [(47,'7',1110.5),(94,'t',1113.5),(139,'t',1113.4),(185,'h',1113),(230,'o',1113.5),(276,'t',1113.3),(320,'l',1113.3),(368,'h',1113.2),(413,'o',1113.6),(459,'h',1113.2),(504,'v',1111.4),(550,'a',1113.4)]:
        label(margin,x,y,s,31,bold=False,font='serif',anchor='start')
    # Indent groups while preserving mixed-content text and tspan spacing.
    ET.indent(root)
    for t in root.iter('text'):
        for run in t:
            run.tail=None
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)
if __name__=='__main__':
    draw()
