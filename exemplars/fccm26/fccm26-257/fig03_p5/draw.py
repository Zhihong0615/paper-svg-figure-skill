"""Draw the chunk-parallel hyperdimensional encoder using editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import hypot

PALETTE = {
    "white": "#ffffff", "page": "#f1f2f1", "ink": "#000000", "edge": "#172c51",
    "flow": "#4471c4", "xor": "#6fac46", "level": ["#dae2f3", "#b4c6e7", "#8faadc", "#2e5496"],
    "position": ["#fae4d5", "#f8caac", "#f4b083", "#c55a11"],
    "bound": ["#fff1cc", "#ffe699", "#ffd966", "#be9000"],
    "local": "#c5dfb4", "global": "#92d050", "bit": "#00af50",
    "feature_wires": ["#808080", "#595959", "#404040", "#262626"],
}
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif"}
LAYOUT = {
    "canvas": (1135, 562), "panel": (21.7, 21, 1033.3, 520),
    "features": (52.75, 54.5, 48.6, 426), "feature_count": 12,
    "level_table": (188.0, 72.18, 210.23, 177.5),
    "position_table": (188.0, 285.18, 210.23, 177.49),
    "level_chunk": (465.55, 123.32, 223.05, 75.38),
    "position_chunk": (465.95, 336.3, 223, 75.5),
    "table_cols": 8, "rows_per_shade": 5, "lanes": 4,
}
P = PALETTE
EDGE = P["edge"]
FLOW = P["flow"]


def node(parent, name, **attrs):
    return ET.SubElement(parent, name, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent, 'g', id=name)


def rect(g, x, y, w, h, fill='none', stroke=EDGE, sw=1.55, **extra):
    return node(g, 'rect', x=x, y=y, width=w, height=h, fill=fill, stroke=stroke, stroke_width=sw, **extra)


def line(g, x, y, X, Y, color=EDGE, sw=1.79):
    node(g, 'line', x1=x, y1=y, x2=X, y2=Y, stroke=color, stroke_width=sw)


def path(g, d, color=FLOW, width=1.4):
    node(g, 'path', d=d, fill='none', stroke=color, stroke_width=width)


def label(g, x, y, s, size=13.6, anchor='middle', serif=False, italic=False, sub=None, color=P['ink']):
    t=node(g,'text',x=x,y=y,fill=color,text_anchor=anchor,font_size=size,
           font_weight='bold',font_style='italic' if italic else 'normal',
           font_family=FONTS['serif' if serif else 'sans'])
    t.text=s
    if sub is not None:
        node(t,'tspan',dy=size*.19,font_size=size*.72).text=str(sub)


def arrow(g, pts, color=FLOW, head=6, sw=1.4, dash=False):
    """Orthogonal wire with a triangular head terminating exactly at the last point."""
    (x,y),(X,Y)=pts[-2:]
    dx,dy=X-x,Y-y
    length=hypot(dx,dy)
    u,v=dx/length,dy/length
    bx,by=X-head*u,Y-head*v
    def coords(points):
        return ' '.join(f'{a:.3f},{b:.3f}' for a,b in points)
    node(g,'polyline',points=coords([*pts[:-1],(bx+.4*u,by+.4*v)]),
         stroke=color,stroke_width=sw,fill='none',stroke_dasharray='4 2' if dash else 'none')
    half=head*.52
    node(g,'polygon',points=coords([(X,Y),(bx-v*half,by+u*half),(bx+v*half,by-u*half)]),fill=color)


def matrix(g, box, colors, cols, repeat=1):
    x,y,w,h=box
    for i,c in enumerate(colors):
        rect(g,x,y+h*i/len(colors),w,h/len(colors),c,'none')
    rows=len(colors)*repeat
    for i in range(1,rows):
        line(g,x,y+h*i/rows,x+w,y+h*i/rows)
    for i in range(1,cols):
        line(g,x+w*i/cols,y,x+w*i/cols,y+h)
    rect(g,*box)


def dashed(g,x,y,w,h):
    rect(g,x,y,w,h,stroke_dasharray='4.3 2')


def features(root):
    g=group(root,'input-features')
    x,y,w,h=LAYOUT['features']
    n=LAYOUT['feature_count']
    matrix(g,(x,y,w,h),[P['page']]*n,1)
    label(g,83.5,48,'Features x')
    for i in range(n):
        label(g,69.1,y+(i+.5)*h/n+2.95,'x',14,anchor='start',serif=True,italic=True,sub=i)
    rect(g,47.55,192.5,58.8,150.2)
    level_turns = (123.15, 131.55, 140.85, 150.15)
    position_turns = (118.45, 126.55, 133.9, 141.35)
    for i,c in enumerate(P['feature_wires']):
        start=y+(4.5+i)*h/n
        for turn, end in [(level_turns[i],94.4+i*44.37),(position_turns[i],307.6+i*44.3)]:
            arrow(g,[(x+w,start),(turn,start),(turn,end),(187.6,end)],c,9,1.45)
    arrow(g,[(77,480.5),(77,524.85),(764.5,524.85)],head=9)


def memories(root):
    for name,title,symbol in [('level','Level','ℒ'),('position','Position','𝒫')]:
        g=group(root,name+'-lookup')
        box=LAYOUT[name+'_table']
        x,y,w,h=box
        matrix(g,box,P[name],LAYOUT['table_cols'],LAYOUT['rows_per_shade'])
        dashed(g,x-2.8,y-2.6,w/2+6.4,h+5.3)
        baseline=67 if name=='level' else 482
        label(g,235 if name=='level' else 216.3,baseline,title+' Table Buffer',anchor='start')
        label(g,359.5,baseline,symbol,14,serif=True,italic=True)
        chunk=LAYOUT[name+'_chunk']
        cx,cy,cw,ch=chunk
        arrow(g,[(x+w,cy+ch/2),(cx,cy+ch/2)],head=9)
        matrix(g,chunk,P[name],LAYOUT['lanes'])
        label(g,574.1,118 if name=='level' else 455,title+' Table Chunk Buffer')


def bind(root):
    g=group(root,'bitwise-xor')
    rect(g,465.65,227.6,222.65,82.65,stroke=P['xor'],sw=1.45)
    label(g,528,220,'Bitwise XOR')
    for col in range(LAYOUT['lanes']):
        for row in range(4):
            x,y=476.75+col*55.72,234.5+row*18.85
            rect(g,x,y,35.15,11.75)
            cx,cy=x+17.57,y+5.88
            node(g,'ellipse',cx=cx,cy=cy,rx=4.85,ry=4.3,fill='none',stroke=EDGE,stroke_width=1.5)
            for sign in [-1,1]:
                line(g,cx-3.5,cy-sign*3.1,cx+3.5,cy+sign*3.1)
    arrow(g,[(577.1,198.9),(577.1,227.5)],head=9)
    arrow(g,[(577.2,336.2),(577.2,310.6)],head=9)
    arrow(g,[(688.5,278.25),(724.25,278.25),(724.25,109.75),(758,109.75)],head=9)
    path(g,'M463 227.6 Q454.2 227.6 454.2 231 L454.2 265.2 Q454.2 269 445 269 Q454.2 269 454.2 272.6 L454.2 306.7 Q454.2 310 463 310')
    label(g,437,271.4,'p',16,serif=True,italic=True,sub='c')
    matrix(g,(469.7,341.65,48,7.65),[P['position'][0]],4)
    path(g,'M466 337 Q466 332 469 332 H491 Q493.5 332 493.5 329 Q493.5 332 496 332 H518 Q521.3 332 521.3 337')
    label(g,493.7,322.2,'p',16,serif=True,italic=True,sub='b')
    path(g,'M466.6 414.4 Q466.6 419.65 469 419.65 H576 Q579 419.65 579 424.7 Q579 419.65 581 419.65 H685 Q687.7 419.65 687.7 414.4')
    label(g,581,438,'p',16,serif=True,italic=True,sub='w')


def bank(g,box,colors):
    x,y,w,h=box
    matrix(g,box,colors,LAYOUT['lanes'])
    for i in range(LAYOUT['lanes']):
        dashed(g,x+i*w/LAYOUT['lanes']-2.8,y-2.65,w/LAYOUT['lanes']+5.55,h+5.35)


def adder(g,x,y,rx,ry):
    node(g,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=P['page'],stroke=EDGE,stroke_width=1.55)
    line(g,x-rx,y,x+rx,y)
    line(g,x,y-ry,x,y+ry)


def reduction(root):
    g=group(root,'bound-hv-buffer')
    bank(g,(758.4,72.25,222.95,75.5),P['bound'])
    label(g,873.4,64,'Bound HV Chunk Buffer')
    for i in range(LAYOUT['lanes']):
        x=786.25+i*55.75
        arrow(g,[(x,150.5),(x,181)],dash=i>0)
    g=group(root,'adder-tree')
    rect(g,747.2,181,248.6,157.55)
    label(g,955,207,'Adder Tree')
    ys=[194.15,236.05,267,307.9]
    for i,y in enumerate(ys):
        x=760.8-i*.32
        rect(g,x,y,55.8,18.9,P['bound'][i])
        dest=224.5 if i<2 else 296.6
        arrow(g,[(x+55.8,y+9.45),(844.15,y+9.45),(844.15,dest+(-7 if i%2==0 else 7))])
    for y in [224.5,296.6]:
        adder(g,844.15,y,7.3,6.7)
        arrow(g,[(851.45,y),(886.7,y),(886.7,261+(7 if y>261 else -7))])
    adder(g,886.7,261,7.2,6.6)
    arrow(g,[(894,261),(926.3,261)])
    rect(g,926.4,251.45,55.7,18.7,P['local'])
    arrow(g,[(954,270.15),(954,315.2),(871.6,315.2),(871.6,338.3)])


def accumulate(root):
    g=group(root,'chunk-accumulation')
    for i in range(LAYOUT['lanes']):
        x=786+i*55.75
        arrow(g,[(x,338.7),(x,371.9)],dash=i>0)
    bank(g,(758.15,371.95,222.85,19),[P['local']])
    for x,y,s in [(1007,378,'Local'),(1007,394,'Acc'),(1008,464,'Global'),(1010,480,'Acc')]:
        label(g,x,y,s)
    arrow(g,[(785.9,393.9),(785.9,403.4),(868.9,403.4),(868.9,415.8)])
    arrow(g,[(757.3,468.45),(744.45,468.45),(744.45,425.65),(857.8,425.65)])
    adder(g,868.95,425.65,10.95,9.9)
    label(g,923.4,431,'Adder')
    line(g,869,435.6,869,447.15,FLOW,1.45)
    for i in range(LAYOUT['lanes']):
        x=785.3+i*55.7
        arrow(g,[(869,447.15),(x,447.15),(x,458.65)],dash=i in [1,2,3])
    bank(g,(757.4,458.8,222.85,18.95),[P['global']])
    arrow(g,[(869,480.5),(869,487.85)])
    rect(g,853,487.75,32,22.65,rx=3.6)
    path(g,'M861.8 504.45 H868.8 V493.05 H876.45')
    label(g,816,505,'Threshold')
    arrow(g,[(869.5,510.6),(869.5,520.6)])
    g=group(root,'output-hypervector')
    bits=[0,1,1,0,1,0,0,1]
    for i,b in enumerate(bits):
        x=764.6+26.25*i
        rect(g,x,520.45,26.25,9.05,P['global' if i<4 else 'bit'])
        label(g,x+13.125,527.7,str(b),7,color=P['white'])
    label(g,993,529,'HV')
    label(g,442.7,517,'Fully Processing Chunk Along x')


def main():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    rect(svg,0,0,w,h,P['white'],'none')
    rect(svg,*LAYOUT['panel'],P['page'],P['ink'])
    path(svg,'M1114.55 21.7 Q1113.5 23 1113.5 25.3 V465 Q1113.5 467 1114.5 468.4',EDGE,1.3)
    label(svg,538.4,53,'HDC Encoding Unit',22.0)
    features(svg)
    memories(svg)
    bind(svg)
    reduction(svg)
    accumulate(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
