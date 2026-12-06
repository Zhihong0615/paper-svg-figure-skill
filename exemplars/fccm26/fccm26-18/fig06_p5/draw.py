"""Generate Figure 6 of LUT-LLM using editable SVG shapes and labels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'ink': '#000000', 'hbm': '#ffe6cc', 'hbm_edge': '#d79b00',
    'port': '#647687', 'port_edge': '#314354', 'engine': '#e1d5e7',
    'engine_edge': '#9673a6', 'buffer': '#fff2cc', 'buffer_edge': '#d6b656',
    'unit': '#f5f5f5', 'unit_edge': '#666666', 'blue': '#dae8fc',
    'blue_edge': '#6c8ebf', 'green': '#d5e8d4', 'green_edge': '#82b366',
}
FONTS = {'label': 'Liberation Sans', 'math': 'DejaVu Math TeX Gyre'}
LAYOUT = {
    'canvas': (854, 804), 'stroke': 2.54, 'head_length': 23, 'head_width': 23,
    'hbm': (20, 20, 782, 96.3), 'engine': (20, 274, 782, 350.2),
    'buffer': (20, 350.2, 782, 401.1), 'unit_y': (451.5, 781.9),
}

# Each line specifies its text, horizontal center, baseline and size in pixels.
PORTS = [
    ('input', 20, 147, [('Input', 83.5, 164.6, 35.47),('Reader', 83.4, 207.7, 35.53)]),
    ('centroid',172.4,299.4,[('Centroid', 235.9, 164.8, 33.03),('Reader', 235.8, 205.4, 33.03)]),
    ('lookup',324.7,553.3,[('Lookup Table +', 439.0, 146.8, 30.47),('Weight Index', 438.9, 182.5, 30.47),('Reader', 439.0, 220.7, 30.47)]),
    ('output',565.9,667.6,[('Output', 616.8, 164.8, 33.0),('Writer', 616.8, 205.5, 33.0)]),
    ('kv',680.2,782,[('KV', 731.0, 164.7, 33.16),('Access', 731.0, 205.5, 32.97)]),
]
UNITS = {
    'swiglu': (20,223.2,[('SwiGLU Unit', 121.5, 494.9, 33.0)]),
    'layernorm': (248.6,421.4,[('LayerNorm', 334.9, 500.1, 33.0),('Unit', 334.8, 540.8, 33.06)]),
    'attention': (445.4,785,[('Dataflow Attention Engine', 615.5, 482.0, 27.93)]),
}
STAGES = [
    ('swiglu','activations','blue',(45.5,526.8,197.8,616.9),[('Sigmoid', 121.6, 563.6, 33.0),('ReLU', 121.6, 604.1, 33.06)]),
    ('swiglu','product','green',(32.7,662,210.5,752.1),[('Element-wise', 121.6, 697.9, 27.96),('Product', 121.5, 736.0, 27.87)]),
    ('layernorm','rmsnorm','blue',(258.7,548,406,630.6),[('RMSNorm', 332.3, 598.8, 27.96)]),
    ('layernorm','residual','green',(268.9,671.9,395.9,754.4),[('Residual', 332.3, 723.3, 30.47)]),
    ('attention','rope','blue',(455.3,498.1,497.2,588.4),[]),
    ('attention','score','green',(506.1,498.8,752.6,578.8),[('FP32 GEMM/GEMV', 628.3, 530.3, 25.2),('Engine', 578.8, 568.3, 25.4)]),
    ('attention','softmax','blue',(501.9,612.1,756.9,650.1),[('Softmax', 629.4, 642.0, 27.96)]),
    ('attention','weighted-value','green',(506.1,678.2,752.6,772.8),[('FP32 GEMM/GEMV', 628.3, 718.2, 25.2),('Engine', 578.7, 756.3, 25.4)]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def block(parent, name, bounds, role, labels=()):
    group = element(parent,'g',id=name)
    x,y,r,b = bounds
    rect = element(group,'rect',x=x,y=y,width=r-x,height=b-y,fill=PALETTE[role],
                   stroke=PALETTE[role+'_edge'],stroke_width=LAYOUT['stroke'])
    if role == 'unit':
        rect.set('stroke-dasharray','7.62 7.62')
    for row in labels:
        label(group,*row,color='paper' if role=='port' else 'ink')
    return group


def label(parent, value, x, y, size, color='ink', font='label', **attrs):
    t = element(parent,'text',x=x,y=y,text_anchor='middle',font_family=FONTS[font],
                font_size=size,fill=PALETTE[color],**attrs)
    t.text = value
    return t


def wire(parent, points, first=False, last=False):
    """Place notched arrowheads with their tips exactly at the endpoints."""
    import math
    pts = list(points)
    for i, j, enabled in [(0,1,first),(-1,-2,last)]:
        if not enabled:
            continue
        x,y = points[i]
        dx,dy = points[j][0]-x,points[j][1]-y
        angle = math.degrees(math.atan2(dy,dx))
        length, half = LAYOUT['head_length'],LAYOUT['head_width']/2
        notch = length*.77
        element(parent,'polygon',points=f'0,0 {length},{half} {notch},0 {length},{-half}',
                transform=f'translate({x} {y}) rotate({angle})')
        norm = math.hypot(dx,dy)
        pts[i] = (x+notch*dx/norm,y+notch*dy/norm)
    element(parent,'polyline',points=' '.join(f'{x},{y}' for x,y in pts),
            fill='none',stroke=PALETTE['ink'],stroke_width=LAYOUT['stroke'])


def draw():
    w,h = LAYOUT['canvas']
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                     viewBox=f'0 0 {w} {h}')
    element(svg,'rect',width=w,height=h,fill=PALETTE['paper'])
    clip = element(element(svg,'defs'),'clipPath',id='drawing-area')
    element(clip,'rect',x=20,y=20,width=w-20,height=h-20)
    scene = element(svg,'g',clip_path='url(#drawing-area)')
    block(scene,'hbm',LAYOUT['hbm'],'hbm',[('HBM', 400.9, 73.4, 38.13)])
    ports = element(scene,'g',id='memory-interfaces')
    for name,x,r,rows in PORTS:
        block(ports,name,(x,121.6,r,223.2),'port',rows)
    block(scene,'lutlinear',LAYOUT['engine'],'engine',[('LUTLinear Engine', 400.9, 327.3, 38.09)])
    block(scene,'on-chip-buffer',LAYOUT['buffer'],'buffer',[('Global On-chip Buffer', 400.9, 388.4, 35.54)])
    top,bottom = LAYOUT['unit_y']
    units = {name:block(scene,name,(x,top,r,bottom),'unit',rows)
             for name,(x,r,rows) in UNITS.items()}
    for unit,name,role,bounds,rows in STAGES:
        stage = block(units[unit],name,bounds,role,rows)
        if name=='rope':
            label(stage,'RoPE',0,0,27.9,transform='translate(466.2 543.6) rotate(90)')
        if name in ('score','weighted-value'):
            if name == 'score':
                label(stage,'(',640.6,561.3,30,font='math')
                label(stage,'𝑄𝐾',669.2,560.2,26.6,font='math')
                label(stage,'𝑇',699.2,549,19,font='math')
                label(stage,')',713.2,561.3,30,font='math')
            else:
                label(stage,'(',638,748.3,30,font='math')
                label(stage,'𝐴𝑉',662.8,747,26.6,font='math')
                label(stage,')',688.4,748.3,30,font='math')
    links = element(scene,'g',id='data-paths')
    for x,dx,end in [(96.3,-.9,123),(248.6,0,122),(451.6,.2,125),(629.4,.7,122),(731,0,122)]:
        wire(links,[(x,96.3),(x+dx,end)])
    for x in (83.5,235.9,439):
        wire(links,[(x,223.2),(x,273.9)],last=True)
    wire(links,[(627.9,273),(629.4,223.2)],last=True)
    for x,y,dx in [(121.6,401,0),(334.1,395.3,.3),(617.3,398.7,-1.4)]:
        wire(links,[(x,y),(x+dx,451.5)],True,True)
    for x,y,b in [(121.6,617.8,662),(332.3,631.6,671.9),(629.4,579,612.1),(629.4,650.4,678.2)]:
        wire(links,[(x,y),(x,b)],last=True)
    wire(links,[(782,172.3),(832.6,172.3),(832.6,647.5),(785.2,647.5)],True,True)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    draw()
