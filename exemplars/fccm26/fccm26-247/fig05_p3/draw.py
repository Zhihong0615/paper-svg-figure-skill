"""Rebuild TransDot Figure 5 with editable SVG geometry (Python stdlib only)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#000000", white="#ffffff", panel="#f3f3f3", field="#cccccc",
               product="#d9d9d9", gate="#f4cccc", shift="#ff0000",
               magnitude="#4a86e8", outline="#b7b7b7")
FONTS = dict(sans="Liberation Sans", title=26, port=18.2, product=23.3, operation=21)
LAYOUT = dict(width=968, height=615, frame=(22.85, 22.27, 802.42, 562.25),
              grid_start=57.9, grid_pitch=48.15, mux_x=687, bus_x=661.4)
# Label, left edge, right edge, top, bottom, wire height, label baseline.
PRODUCTS = [
    ("a0*b0",347,443.2,128.5,151.6,139.9,148.1),
    ("a0*b1",298.8,395.2,156.4,179.4,167.9,176),
    ("a1*b0",298.8,395.2,184.2,207.3,195.9,204),
    ("a1*b1",250.6,347,212,235.1,223.3,232),
    ("{a3,a2}*{b1,b0}",154.1,347,250.5,306.6,277.8,287),
    ("{a1,a0}*{b3,b2}",154.1,347,322.2,378,349.95,357.8),
    ("a2*b2",154.1,250.6,397,420.1,408.7,417),
    ("a3*b2",106,202.5,424.9,448.1,436.5,445),
    ("a2*b3",106,202.5,452.8,475.9,464.4,473),
    ("a3*b3",57.9,154.1,480.6,503.8,492.3,501),
]
# Index of product feeding each gate, left edge, center height.
GATES = [(1,407.1,167.8),(2,406.3,197.1),(4,403.9,277.9),
         (5,402.9,350.4),(7,405.7,436.4),(8,405.6,464.6)]
# Shift center, negate center, common height, final mux entry height, elbow x.
DPA_LANES = [(495.5,565,115.9,147.6,610.8),(559.4,628.9,182.2,182.4,None),
             (494,563.3,250.8,251,None),(495.4,565,381.8,381.8,None),
             (559.8,629.3,450.9,450.8,None),(495.1,564.7,517.2,485.7,610.5)]

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent,'g',id=name)

def rect(g,x,y,r,b,fill,sw=0,**extra):
    return node(g,'rect',x=x,y=y,width=round(r-x,3),height=round(b-y,3),
                fill=PALETTE[fill],stroke=PALETTE['ink'] if sw else 'none',
                stroke_width=sw,stroke_linejoin='round',**extra)

def label(g,x,y,value,size,bold=True,anchor='middle'):
    node(g,'text',x=x,y=y,font_family=FONTS['sans'],font_size=size,
         font_weight=700 if bold else 400,text_anchor=anchor).text=str(value)

def points(p):
    return ' '.join(f'{x:.3f},{y:.3f}' for x,y in p)

def line(g,p,color='ink',sw=1.9,**attrs):
    node(g,'polyline',points=points(p),stroke=PALETTE[color],stroke_width=sw,
         fill='none',stroke_linejoin='round',**attrs)

def arrow(g,p,color='ink',length=12.5,half=4.8,sw=1.9):
    """Orthogonal wire with a triangular head on the final horizontal segment."""
    x,y=p[-1]
    base=x-length*(1 if x>p[-2][0] else -1)
    line(g,[*p[:-1],(base+0.01,y)],color,sw)
    node(g,'polygon',points=points([(base,y-half),(x,y),(base,y+half)]),fill=PALETTE[color])

def field(g,x,y,r,b):
    rect(g,x,y,r,b,'field')
    line(g,[(x,y),(r,y),(r,b),(x,b),(x,y)],'outline',1.9,stroke_dasharray="7 6")

def operand_table(svg):
    g=group(svg,'operand-segments')
    rect(g,38.4,67.7,327.5,141,'white',2.2)
    edges=[124.3+48*i for i in range(5)]
    rect(g,edges[0],94.3,edges[-1],133.8,'white',1.7)
    line(g,[(edges[0],114.2),(edges[-1],114.2)],sw=1.7)
    for j,x in enumerate(edges):
        label(g,x+[3,0,2,0,-3][j],87,24-6*j,15)
        if 0<j<4:
            line(g,[(x,94.3),(x,133.8)],sw=1.7)
    for name,y,baseline in [('A',106,111),('B',131,130)]:
        label(g,80.5,y,name+'[23:0]',20.8)
        for j in range(4):
            label(g,edges[j]+24,baseline,name.lower()+str(3-j),19.1)

def product_array(svg):
    grid=group(svg,'bit-position-grid')
    field(grid,250.6,127.3,443.2,235.1)
    field(grid,57.9,396.5,250.6,505.6)
    for i in range(9):
        x=LAYOUT['grid_start']+i*LAYOUT['grid_pitch']
        line(grid,[(x,79.5),(x,526 if i==8 else 518)],sw=2.85,stroke_dasharray='2.95 8.73')
        label(grid,[59.4,107,154.6,206.2,253.8,301.4,349,392.6,440.2][i],541,48-i*6,15.6)
    g=group(svg,'partial-products')
    gate_dict={i:x for i,x,_ in GATES}
    for i,(name,x,r,t,b,y,baseline) in enumerate(PRODUCTS):
        part=group(g,f'product-{i+1}')
        rect(part,x,t,r,b,'product',2.95)
        label(part,(x+r)/2,baseline,name,FONTS['product'],False)
        if i in [4,5]:
            arrow(part,[(r,y),(gate_dict[i],y)])
        arrow(part,[(gate_dict.get(i,r),y),(687 if i in (4,5) else 477,y)])
    for idx,x,y in GATES:
        gate=group(g,f'gate-{idx+1}')
        if idx not in [4,5]:
            line(gate,[(PRODUCTS[idx][2],PRODUCTS[idx][5]),(x,PRODUCTS[idx][5])])
        rect(gate,x,y-11.5,x+30.4,y+11.5,'gate',4)
        label(gate,x+15.2,y+7.3,'G',21.2)

def reduction(svg):
    g=group(svg,'local-adders')
    for x,t,b,y in [(476.6,133.3,231.4,182.3),(478.1,400.5,498.8,450.7)]:
        rect(g,x,t,511.5,b,'white',4)
        for text,dy,size in [('24',-21.4,18.6),('bit',1.7,18.6),('+',32.1,28)]:
            label(g,494.6,y+dy-(1.3 if t>200 else 0),text,size)
        h=163.2 if t<200 else 470.8
        arrow(g,[(511.6,y),(522.9,y),(522.9,h),(687,h)])
    d=group(svg,'alignment-and-conditional-negation')
    for i,(sx,nx,y,dest,jog) in enumerate(DPA_LANES):
        lane=group(d,f'alignment-{i+1}')
        tap=[(453.2,139.9),None,(452,223.3),(457.4,408.7),None,(455.9,492.3)][i]
        origin=[tap,(tap[0],y)] if tap else [(511.6,y)]
        arrow(lane,[*origin,(sx-17.6,y)],'shift')
        arrow(lane,[(sx+17.6,y),(nx-21.8,y)],'shift')
        path=[(nx+21.8,y)]
        if jog:
            path.extend([(jog,y),(jog,dest)])
        arrow(lane,[*path,(687,dest)],'shift')
        for cx,w,op in [(sx,35.2,'>>'),(nx,43.6,'neg')]:
            rect(lane,cx-w/2,y-11.5,cx+w/2,y+11.5,'gate',4)
            label(lane,cx-(0.5 if op=='>>' else 0),y+(6.6 if op=='>>' else 8),op,FONTS['operation']-0.6 if op=='>>' else FONTS['operation'])

def output_stage(svg):
    g=group(svg,'magnitude-input')
    bx=LAYOUT['bus_x']
    line(g,[(bx,571.2),(bx,194.6)],'magnitude')
    for y in [194.6,263.7,365.4,438.3]:
        arrow(g,[(bx,y),(687,y)],'magnitude')
    label(g,672.3,591.1,'FP4_DP_mag[3:0][8:0]',18.2)
    g=group(svg,'output-multiplexers')
    for top,bot,y,right in [(137.5,198.6,163,704),(235,293.4,260.1,704.6),
                            (342,392.9,367.4,704.6),(433.1,495.6,464.4,703.8)]:
        x=LAYOUT['mux_x']
        node(g,'polygon',points=points([(x,top),(right,top+7.5),(right,bot-7.5),(x,bot)]),
             fill=PALETTE['gate'],stroke=PALETTE['ink'],stroke_width=1.9,stroke_linejoin='round')
        arrow(g,[(right,y),(732,y)])
    g=group(svg,'final-adder')
    rect(g,732,147.7,775.3,480.8,'white',4)
    for txt,y,size in [('50',284,25),('bit',315,25.7),('+',357.7,37)]:
        label(g,753.8,y,txt,size,bold=txt!='+')
    arrow(g,[(775.3,314.2),(869,314.2)],length=25.5,half=9.3,sw=4)
    label(g,869.1,320.2,'Out[49:0]',18.2,anchor='start')

def draw():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',dict(xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f'0 0 {w} {h}'))
    g=group(svg,'enclosure')
    rect(g,0,0,w,h,'white')
    rect(g,*LAYOUT['frame'],'panel',3.88)
    label(g,31.7,55.9,'TransDot multi-mode multiplier',FONTS['title'],anchor='start')
    product_array(svg)
    operand_table(svg)
    reduction(svg)
    output_stage(svg)
    g=group(svg,'mode-controls')
    for a,b,y,lx in [('To Mux_sel','Mode[1:0]',46.4,729.3),('To Mux_sel/Gate','Format[1:0]',72,730.3),
                     ('To Shifter','sh0,1,2,3[5:0]',99.5,723),('To neg','sign[3:0]',123.3,709)]:
        arrow(g,[(823,y),(733,y)],'shift')
        label(g,lx,{'To Shifter':104.3,'To neg':130.4}.get(a,y+6.8),a,FONTS['port'],anchor='end')
        label(g,826.5,{'To Shifter':104.3,'To neg':128.2,'To Mux_sel/Gate':78.1}.get(a,y+6.6),b,FONTS['port'],anchor='start')
    ET.indent(svg,space='  ')
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    draw()
