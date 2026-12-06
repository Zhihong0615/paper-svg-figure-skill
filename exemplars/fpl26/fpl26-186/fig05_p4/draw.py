"""Generate the editable Figure 5 schematic in its original pixel coordinates."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import hypot

PALETTE = dict(panel="#f2f2f2", paper="#ffffff", case="#f7f5f2",
               outline="#042433", crossbar="#3a6a94", acam="#9c5a3b",
               trim="#5a6771", ink="#000000", charcoal="#2d3435",
               signal="#47d45a", formula="#ff0000", operator="#7f7f7f",
               leader="#747474", link="#156082")
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif",
         "math": "DejaVu Math TeX Gyre"}
LAYOUT = {"canvas": (1077, 669), "attention": (21.8, 99.8, 482.9, 403.2),
          "dimm1": (517, 26.8, 536.4, 132.4),
          "softmax": (517, 165.9, 538.6, 336.8),
          "dimm2": (21.9, 514.2, 684, 132.9),
          "legend": (731, 526.4, 245.2, 119.5)}
PROJECTIONS = [('Q',167.4,116.7,88.2), ('K',169.8,174.1,83.8),
               ('V',169.8,235.3,83.8)]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v)
                                       for k,v in attrs.items() if v is not None})


def group(parent, name):
    return element(parent, 'g', id=name)


def box(g, x, y, w, h, fill, stroke='outline', sw=2.55, radius=0, dash=None):
    return element(g,'rect',x=x,y=y,width=w,height=h,rx=radius,
                   fill=PALETTE[fill],stroke=PALETTE.get(stroke,'none'),
                   stroke_width=sw,stroke_dasharray=dash)


def panel(svg, name):
    g = group(svg, name)
    box(g,*LAYOUT[name],'panel',dash='10.2 7.65')
    return g


def label(g,x,y,value,size=24,face='sans',bold=False,italic=False,
          color='ink',anchor='start',spacing=None):
    node=element(g,'text',x=x,y=y,font_size=size,font_family=FONTS[face],
                 font_weight='bold' if bold else None,
                 font_style='italic' if italic else None,fill=PALETTE[color],
                 text_anchor=anchor,letter_spacing=spacing)
    node.text=value


def mathtext(g,x,y,value,size=24,color='ink',italic=True,spacing=1):
    label(g,x,y,value,size,'serif',True,italic,color,spacing=spacing)


def log_term(g,x,y,argument,color='ink'):
    """Typeset an italic operator with upright delimiters."""
    mathtext(g,x,y,'log',color=color,spacing=2.45)
    label(g,x+37.8,y,'(',26,'serif',color=color)
    mathtext(g,x+47,y,argument,color=color)
    label(g,x+63.8,y,')',26,'serif',color=color)


def line(g,points,color='ink',width=2.55,dash=None):
    element(g,'polyline',points=' '.join(f'{x},{y}' for x,y in points),
            fill='none',stroke=PALETTE[color],stroke_width=width,stroke_dasharray=dash)


def arrow(g,*points,color='ink'):
    """Orthogonal connector with a constant-size triangular arrowhead."""
    (x,y),(tx,ty)=points[-2:]
    length=hypot(tx-x,ty-y)
    dx,dy=(tx-x)/length,(ty-y)/length
    bx,by=tx-10.2*dx,ty-10.2*dy
    line(g,[*points[:-1],(bx+dx,by+dy)],color)
    coords=[(tx,ty),(bx-5.1*dy,by+5.1*dx),(bx+5.1*dy,by-5.1*dx)]
    element(g,'polygon',points=' '.join(f'{u},{v}' for u,v in coords),fill=PALETTE[color])


def imc(parent,name,x,y,mode,projection=False,tile_offset=(0,0)):
    """Paired crossbar and ACAM, with labels editable independently."""
    g=group(parent,name)
    w,h=(144,56) if projection else (147,59)
    box(g,x,y,w,h,'case',sw=1.7,radius=4.7)
    tile_y=y+9.6+tile_offset[1]
    for offset,fill,txt in [(8,'crossbar','W' if projection else 'I'),
                            (79 if projection else 80.4,'acam',mode)]:
        offset+=tile_offset[0]
        tw,th=(60,38.5) if projection else (61,40.4)
        box(g,x+offset,tile_y,tw,th,fill,'trim',1.35)
        cx=x+offset+tw/2
        if projection and txt=='W':
            label(g,cx-7,tile_y+28.5,txt,25.5,color='paper',anchor='middle')
            label(g,cx+5,tile_y+34,'Q',16,color='paper')
        else:
            label(g,cx,tile_y+(28.5 if projection else 29.8),txt,25.5,color='paper',anchor='middle')


def operator(g,x,y,plus):
    element(g,'circle',cx=x,cy=y,r=18.95,fill=PALETTE['panel'],
            stroke=PALETTE['operator'],stroke_width=3.3)
    line(g,[(x-10,y),(x+10,y)],'operator',3.4)
    if plus:
        line(g,[(x,y-10),(x,y+10)],'operator',3.4)


def attention(svg):
    g=panel(svg,'attention')
    inset=group(svg,'projection-detail')
    for a,b in [((118.4,83.2),(164,118.3)),((312.7,82.5),(258.2,117.6))]:
        line(inset,[a,b],'leader',2.55,'10.2 7.65')
    label(inset,72.4,56.2,'X',24,bold=True,color='charcoal')
    arrow(inset,(94.2,49.1),(132.7,49.1))
    imc(inset,'query-imc',134,21.1,'log',True,(0,-.65))
    arrow(inset,(280.1,49.6),(318.8,49.6))
    mathtext(inset,322.7,57.3,'log(',24,'ink',False)
    mathtext(inset,367.3,57.4,'Q')
    label(inset,385.2,57.4,')',24,'serif')
    label(g,52.2,199.1,'X',28,bold=True,color='charcoal')
    routes=[[(61.5,172),(61.5,131.7),(167.7,131.7)],[(85.2,188.9),(169.8,188.9)],
            [(61.5,206),(61.5,252),(169.8,252)],[(255.6,133.3),(353.5,133.3),(353.5,150.7)],
            [(253.6,191),(276.8,191),(276.8,230),(353.4,230),(353.4,199.3)],
            [(253.6,252),(317.5,252),(317.5,386.4),(381.7,386.4)],
            [(406.4,175.2),(434.6,175.2),(434.6,260.4)],
            [(434.6,308.7),(434.6,362.2)],[(433.1,411),(433.1,477.7)]]
    for route in routes:
        arrow(g,*route)
    for symbol,x,y,w in PROJECTIONS:
        box(g,x,y,w,33.7,'panel')
        label(g,191,y+24.5,'W',24,'serif',italic=True)
        label(g,211.4,y+29,symbol,16.8,'serif',italic=True)
    for x,y,title in [(300.4,151.1,'DIMM1'),(381.7,260.4,'Softmax'),(381.7,362.3,'DIMM2')]:
        box(g,x,y,106,48.5,'panel')
        label(g,x+53,y+33,title,23.8,anchor='middle')
    for x,y,v in [(406,231,'M'),(405.5,338,'E′'),(399,450,'S')]:
        mathtext(g,x,y,v,20,'signal')
    label(g,47,435.3,'Attention',27.2,bold=True)
    label(g,47,467.1,'Computation',27.2,bold=True)


def dimm1(svg):
    g=panel(svg,'dimm1')
    label(g,751.6,61.1,'DIMM1',27.2,bold=True)
    for x,y,v in [(531,56,'Q'),(527.6,142.4,'K')]:
        mathtext(g,x,y,'log(',21.5,italic=False)
        mathtext(g,x+38,y,v,21.5)
        mathtext(g,x+54,y+4,'i,k' if v=='Q' else 'j,k',15)
        if v=='K':
            mathtext(g,x+52,y-9,'T',14)
        label(g,x+72,y,')',21.5,'serif')
    arrow(g,(613.9,49.7),(640.4,49.7),(640.4,70.8))
    arrow(g,(613.9,139.2),(640.4,139.2),(640.4,119))
    operator(g,640.4,95,True)
    arrow(g,(664.5,95),(689.6,95))
    imc(g,'dimm1-exp',691.2,65.7,'exp',tile_offset=(.3,.55))
    arrow(g,(839.6,94.1),(865.8,94.5))
    label(g,863.8,104.5,'∑',44,'serif')
    mathtext(g,895.5,99.2,'Q',20)
    mathtext(g,910,103,'i,k',15)
    mathtext(g,933.5,100.2,'* K',20)
    mathtext(g,962,90,'T',14)
    mathtext(g,962,104,'j,k',15)
    arrow(g,(980,92.1),(1007.4,92.1))
    mathtext(g,1016,102,'M',23,'signal')
    mathtext(g,986.5,145.2,'QK',24,'formula')
    mathtext(g,1021.5,135.8,'T',16,'formula')


def softmax(svg):
    g=panel(svg,'softmax')
    label(g,780.7,196.2,'Softmax',27.2,bold=True)
    mathtext(g,548.6,230,'M')
    arrow(g,(569.5,223.4),(620,223.1))
    imc(g,'softmax-exp',620,193.6,'exp')
    arrow(g,(770.3,220.5),(802,220.5))
    mathtext(g,808,229,'e')
    mathtext(g,821.1,219.7,'(S',16)
    mathtext(g,838.4,223,'i,j',13)
    mathtext(g,851,219.7,')',16)
    arrow(g,(859.8,219.3),(900.5,220))
    mathtext(g,911.5,227,'E')
    label(g,933.5,229.5,'=',27,'serif')
    label(g,956,232.7,'∑',52,'serif')
    mathtext(g,993.5,227,'e')
    mathtext(g,1007,216.7,'(S',16)
    mathtext(g,1023.2,220,'i,j',13)
    mathtext(g,1036,216.7,')',16)
    arrow(g,(978.5,252),(978.5,267.7),(872,267.7),(872,283.5))
    imc(g,'softmax-log',798.5,289.6,'log',tile_offset=(-.8,-.95))
    arrow(g,(871.7,349),(871.7,398.5),(794.1,398.5))
    log_term(g,883.5,382,'E')
    arrow(g,(594.8,223.6),(594.8,398.3),(746.1,398.3))
    mathtext(g,668.6,382,'S')
    mathtext(g,682,386,'i,j',16)
    operator(g,770,398,False)
    arrow(g,(770.1,422.7),(769.5,466.9))
    mathtext(g,729.5,483,'E′',26,'signal')
    mathtext(g,747.5,490,'i,j',17,'signal')
    mathtext(g,783.2,444.4,'S',24,'formula')
    mathtext(g,798,449,'i,j',16,'formula')
    label(g,820,444.4,'−',26,'serif',color='formula')
    log_term(g,844.7,444.4,'E','formula')
    label(g,923.5,445.8,'=',28,'serif',color='formula')
    mathtext(g,949.2,444.4,'log',24,'formula',spacing=2.45)
    label(g,986.8,444.4,'(',26,'serif',color='formula')
    mathtext(g,996.8,426.7,'e',24,'formula')
    mathtext(g,1010,416,'S',16,'formula')
    mathtext(g,1019.7,420,'i,j',13,'formula')
    line(g,[(996.5,437.5),(1035.2,437.5)],'formula',1.7)
    mathtext(g,1008.5,460,'E',24,'formula')
    label(g,1036.4,444.4,')',24,'serif',color='formula')


def dimm2(svg):
    g=panel(svg,'dimm2')
    label(g,307,551.1,'DIMM2',27.2,bold=True)
    mathtext(g,42.5,552.2,'log',spacing=2.45)
    label(g,80.3,552.2,'(',26,'serif')
    mathtext(g,90.2,552.2,'e')
    mathtext(g,103,542.2,'S',16)
    mathtext(g,112.5,546,'i,j',13)
    mathtext(g,133,552.2,'− E)')
    mathtext(g,87.4,635.8,'log(',24,italic=False)
    mathtext(g,130.6,635.8,'V')
    mathtext(g,147.3,640,'k,j',16)
    label(g,170.6,635.8,')',24,'serif')
    arrow(g,(185.8,543),(219.6,543),(219.6,561.8))
    arrow(g,(188.8,629.8),(219.6,629.8),(219.6,609.5))
    operator(g,219.5,585.3,True)
    arrow(g,(243.5,585.4),(282.7,585.4),color='link')
    imc(g,'dimm2-exp',282.5,555.7,'exp')
    arrow(g,(447.1,580.5),(478.9,580.5))
    label(g,480.8,602.8,'∑',52,'serif')
    mathtext(g,517.5,577.8,'e')
    mathtext(g,530.5,567.9,'E',16)
    mathtext(g,542,571,'i,j',13)
    mathtext(g,556.4,577.8,'V')
    mathtext(g,573.3,583,'k,j',16)
    line(g,[(517.5,590.4),(595.3,590.4)],width=1.65)
    mathtext(g,549,613,'E')
    arrow(g,(604.8,577.6),(636.5,577.6))
    mathtext(g,646.3,585,'S',24,'signal')
    mathtext(g,514.7,632.1,'softmax',24,'formula',spacing=2.75)
    label(g,614.4,632.1,'(',27,'serif',color='formula')
    mathtext(g,625.2,632.1,'QK',24,'formula')
    mathtext(g,660.9,622.5,'T',16,'formula')
    label(g,672.5,632.1,')',27,'serif',color='formula')
    mathtext(g,682.7,632.1,'V',24,'formula')


def legend(svg):
    g=group(svg,'hardware-legend')
    box(g,*LAYOUT['legend'],'case',sw=1.7,radius=9)
    label(g,855.5,560.2,'IMC Block',27.2,bold=True,anchor='middle',color='charcoal')
    for x,w,title,fill in [(744.4,110.6,'Crossbar','crossbar'),(862.8,100,'ACAM','acam')]:
        box(g,x,568.8,w,60.5,fill,sw=1.7)
        label(g,x+w/2,608.3,title,23.8,bold=True,anchor='middle',color='paper')


def main():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),
                   height=str(h),viewBox=f'0 0 {w} {h}')
    box(svg,0,0,w,h,'paper',stroke=None)
    for draw in (attention,dimm1,softmax,dimm2,legend):
        draw(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
