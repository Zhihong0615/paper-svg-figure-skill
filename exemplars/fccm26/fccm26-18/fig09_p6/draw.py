"""Draw the three execution schedules in LUT-LLM Figure 9 with editable SVG."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'ink': '#000000', 'projection': '#e1d5e7',
    'projection_edge': '#9876a8', 'compute': '#d5e8d4', 'compute_edge': '#82b366',
    'softmax': '#dae8fc', 'softmax_edge': '#6c8ebf', 'buffer': '#fff2cc',
    'buffer_edge': '#d6b657', 'input': '#f8cecc', 'input_edge': '#b85450',
    'stall': '#ff5035', 'reload': '#ff3e30', 'pressure': '#ff3030',
    'pipeline': '#2a7922', 'savings': '#308826',
}
FONTS = {'sans': 'Liberation Sans', 'serif': 'Nimbus Roman', 'math': 'Nimbus Roman',
         'superscript': 'Liberation Serif', 'annotation': 'Inter'}
LAYOUT = {'canvas': (1084, 467), 'dataflow': (30.5, 145.8),
          'sequential': (418.8, 548.4), 'hybrid': (720.9, 836.3),
          'rows': (165.8, 201.8, 241.6), 'token_columns': (843.3, 861.4, 879.4)}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent, 'g', id=name)


def line(g, x1, y1, x2, y2, color='ink', width=1.45, **attrs):
    return node(g, 'line', x1=x1, y1=y1, x2=x2, y2=y2,
                stroke=PALETTE[color], stroke_width=width, **attrs)


def arrow(g, x1, y1, x2, y2, color='ink', head=13):
    """Draw a shaft ending in a notched, filled arrowhead."""
    angle = math.atan2(y2-y1, x2-x1)
    c, s = math.cos(angle), math.sin(angle)
    line(g, x1, y1, x2-head*.7*c, y2-head*.7*s, color)
    pts = [(0,0),(-head,head*.5),(-head*.73,0),(-head,-head*.5)]
    node(g, 'polygon', points=' '.join(f'{x2+x*c-y*s:.3f},{y2+x*s+y*c:.3f}' for x,y in pts),
         fill=PALETTE[color])


def box(g, x1, x2, y1, y2, kind):
    node(g, 'rect', x=x1, y=y1, width=x2-x1, height=y2-y1,
         fill=PALETTE[kind], stroke=PALETTE[kind+'_edge'], stroke_width=1.45)


def label(g, txt, x, baseline, size=21.9, width=None, color='ink', family='sans',
          bold=False, italic=False, transform=None):
    attrs = dict(x=x, y=baseline, text_anchor='middle', font_family=FONTS[family],
                 font_size=size, fill=PALETTE[color])
    # A light outline reproduces the weight of the rasterized diagram lettering.
    if family in ('sans', 'annotation'):
        attrs.update(stroke=PALETTE[color], stroke_width=round(size*.018, 2))
    if width:
        attrs.update(textLength=width, lengthAdjust='spacingAndGlyphs')
    if bold:
        attrs['font_weight']='bold'
    if italic:
        attrs['font_style']='italic'
    if transform:
        attrs['transform']=transform
    node(g, 'text', **attrs).text = txt


def block(g, span, top, bottom, kind, txt, baseline, width):
    box(g,*span,top,bottom,kind)
    label(g,txt,sum(span)/2+.15,baseline,width=width)


def product(g, x, y):
    label(g,'QK',x+.8,y-.4,26.4,42.5,family='math',italic=True)
    label(g,'T',x+31.3,y-10.6,18,12.3,family='superscript',italic=True)


def sum_symbol(g,x,y):
    node(g,'circle',cx=x,cy=y,r=9.3,fill='none',stroke=PALETTE['ink'],stroke_width=1.5)
    line(g,x-9,y,x+9,y)
    line(g,x,y-9,x,y+9)


def face(g,x,y,r,happy=False):
    f=group(g,'smile' if happy else 'frown-'+str(int(x)))
    node(f,'circle',cx=x,cy=y,r=r,fill='white',stroke='black',stroke_width=3)
    for dx in [-.45,.45]:
        node(f,'circle',cx=x+r*dx,cy=y-r*.25,r=r*.12,fill='black')
    if happy:
        d=f'M{x-r*.55} {y+r*.3} h{r*1.1} C{x+r*.38} {y+r*.80} {x-r*.38} {y+r*.80} {x-r*.55} {y+r*.3}Z'
    else:
        d=f'M{x-r*.44} {y+r*.48} Q{x} {y-r*.10} {x+r*.44} {y+r*.48}'
    node(f,'path',d=d,fill='black' if happy else 'none',stroke='none' if happy else 'black',stroke_width=2.8)


def attention(g,span,ys):
    x=sum(span)/2
    top,bottom,soft,soft_end,av,av_end=ys
    for a,b in [(bottom,soft),(soft_end,av)]:
        arrow(g,x,a,x,b,'compute_edge')
    box(g,*span,top,bottom,'compute')
    product(g,x-11,top+32)
    block(g,span,soft,soft_end,'softmax','Softmax',soft+24,79)
    box(g,*span,av,av_end,'compute')
    label(g,'AV',x+.8,av+29.9,26.5,32.5,family='math',italic=True)


def dataflow(root):
    g=group(root,'dataflow')
    span=LAYOUT['dataflow']
    block(g,span,138.1,210.4,'projection','LUTLinear',183.3,100.5)
    arrow(g,88.2,211,88.2,226.8,'compute_edge')
    attention(g,span,(226.9,270.3,287.8,316.8,334.6,378))
    d=group(g,'hidden-dimension-detail')
    for y,x2,y2 in [(138,191,140),(210,175,299)]:
        line(d,145.9,y,x2,y2,width=2.7,stroke_dasharray='8.6 8.6')
    label(d,'Input',214.8,156,17.7,38.3)
    label(d,'codebook',279.4,156,17,75.3,family='annotation')
    arrow(d,200,169,200,300)
    label(d,'hidden dimension',0,0,17,135.6,family='annotation',transform='translate(191.3 222.9) rotate(-90)')
    for y in LAYOUT['rows']:
        box(d,207.1,221.5,y,y+28.8,'input')
        box(d,239.3,268.2,y,y+28.8,'softmax')
        arrow(d,222,y+14.5,239,y+14.5)
        arrow(d,269,y+14.5,290,y+14.5)
    box(d,289.5,394.8,165.8,266.8,'compute')
    label(d,'Lookup',340.3,212.35,21.8,70.4,family='annotation')
    label(d,'Table',339.85,238.3,21.7,51.1,family='annotation')
    line(d,342.1,267,342.1,284.8)
    sum_symbol(d,360.1,275.7)
    box(d,293.2,394,284.8,299.2,'buffer')
    arrow(d,217.6,327.4,217.6,284,'input_edge')
    line(d,289.6,327.4,253.6,327.4,'input_edge')
    arrow(d,253.6,327.4,253.6,284,'input_edge')
    for txt,x,y,w,col in [('Cannot',223.44,349,65.16,'stall'),('Pipeline',223.38,373.62,71.54,'stall'),
                         ('reload',334.85,321.6,60.4,'reload'),('codebook',334.67,347.34,94.3,'reload')]:
        label(d,txt,x,y,20.2,w,col,family='annotation' if col=='reload' else 'sans')
    face(g,311.4,388.5,21)
    legend=group(g,'legend')
    arrow(legend,30.5,395.8,59.5,395.8,'compute_edge')
    line(legend,30.5,421,59.5,421)
    label(legend,'Streaming',102.7,402.6,14.5,66)
    label(legend,'Seq. Data',100.95,428.5,14.7,64,family='annotation')
    label(g,'(a) Dataflow',209.88,438.47,21.5,123.1,family='annotation',bold=True)


def sequential(root):
    g=group(root,'sequential')
    span=LAYOUT['sequential']
    for x in [451.5,516.5]:
        line(g,x,202.5,x,223.5)
        line(g,x,363.5,x,378.6)
    block(g,span,140.5,177.5,'projection','LUTLinear',167.45,100.5)
    block(g,span,177.5,202.6,'buffer','Buffer',199.08,57.36)
    box(g,*span,223.3,298.4,'compute')
    product(g,448.5,276.7)
    label(g,', AV',511.78,276.78,27,46.5,family='math',italic=True)
    block(g,span,298.4,363.6,'buffer','Buffer',340.55,57.4)
    block(g,span,378.5,407.5,'softmax','Softmax',402.37,79.18)
    for txt,y,w in [('reduced',154.46,77.86),('space and',180.53,100.1),('ports for LUT',206.5,126.08)]:
        label(g,txt,627.6,y,21.8,w,'reload',family='annotation' if txt=='space and' else 'sans')
    for txt,y,w in [('Need larger',271.21,112.82),('memory and',297.12,119.6),('more ports',323.3,104.18)]:
        label(g,txt,635.1,y,20.7,w,'pressure',family='annotation')
    arrow(g,598.9,331,555.5,331,'input_edge')
    face(g,634.9,389.2,21)
    label(g,'(b) Sequential',553.13,438.6,21.67,143.2,family='annotation',bold=True)


def hybrid(root):
    g=group(root,'hybrid')
    span=LAYOUT['hybrid']
    block(g,span,139.5,210.2,'projection','LUTLinear',183.3,100.5)
    block(g,span,210.2,234.9,'buffer','Buffer',230.82,57)
    line(g,778.5,235,778.5,258)
    node(g,'polyline',points='807.4,235 807.4,255.2 850.4,255.2 850.4,381.8 836.3,381.8',fill='none',stroke='black',stroke_width=1.45)
    attention(g,span,(257.8,301.1,315.2,344.4,360.2,403.6))
    d=group(g,'sequence-dimension-detail')
    for y,end in [(139.5,139.5),(235,269.5)]:
        line(d,836.3,y,879.5,end,width=2.7,stroke_dasharray='8.6 8.6')
    label(d,'Input',864.94,155.84,14,31.78)
    label(d,'codebook',926.61,156.03,14.28,63.06,family='annotation')
    for x in LAYOUT['token_columns']:
        box(d,x,x+14.4,165.8,194.7,'input')
    box(d,911.5,937.6,165.8,194.7,'softmax')
    arrow(d,894,180.3,911.5,180.3)
    arrow(d,938,180.3,969.5,180.3)
    arrow(d,839.7,204.8,926,204.8)
    label(d,'sequence',881.4,220.8,14,62.34)
    label(d,'dimension',881.4,238.3,14.23,65.96,family='annotation')
    box(d,969.4,1053.2,143.2,217.6,'compute')
    label(d,'Lookup',1011.5,175.9,21.7,70.4)
    label(d,'Table',1011.42,202,21.3,51.18,family='annotation')
    sum_symbol(d,988.5,232.2)
    arrow(d,1011.2,218,1011.2,248.5)
    box(d,967.9,1055,248.6,269.9,'buffer')
    arrow(g,926.9,269,925.8,214,'compute_edge')
    arrow(g,901.7,336.1,850.6,327.3,'compute_edge')
    for txt,x,y,w,col in [('Can pipeline',979.95,284.45,120,'pipeline'),('across Tokens',979.76,310.38,136.64,'pipeline'),
                          ('Save Memory',933.94,363.35,132.82,'savings'),('w/ Dataflow',933.94,389.4,112.34,'savings')]:
        label(g,txt,x,y,21.6,w,col,family='annotation' if txt in ('across Tokens','w/ Dataflow') else 'sans')
    face(g,1039.2,386.6,22.7,True)
    label(g,'(c) Spatial-Temporal Hybrid',887.15,441.27,21.55,280,bold=True)


def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    node(root,'title').text='Spatial-Temporal Hybrid Design'
    node(root,'rect',width=w,height=h,fill=PALETTE['paper'])
    heading=group(root,'section-heading')
    label(heading,'D.',41.16,49.01,41.5,40.14,family='serif',italic=True)
    for word,x,wid in [('Spatial-',147.8,131.34), ('Temporal',291.45,157.5),
                       ('Hybrid',444.06,117.32), ('Design',575.73,118.52)]:
        label(heading,word,x,49.0,41.5,wid,family='serif',italic=True)
    dataflow(root)
    sequential(root)
    hybrid(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
