"""Regenerate Figure 10 with editable SVG primitives. Uses only the standard library."""
from pathlib import Path
import math
import random
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#050505", "rule": "#9e9e9e", "swatch_edge": "#595959",
    "swiglu": "#ffab40", "attention": "#f65f00", "psum": "#4285f4", "bpcsu": "#ffff00",
    "fabric": "#463c4d", "column": "#463c70", "violet": "#a228fb", "metal": "#a9a9a9",
    "logic": "#0098ff", "logic_top": "#009eff", "placed_attn": "#fe4a00",
    "placed_swiglu": "#ffbd00", "routing": "#00c9c9", "routing_shadow": "#0f9f98", "spine": "#898989", "rail": "#c6c60e", "gold": "#967a3d",
}
FONTS = {"sans": "Liberation Sans", "legend": 23.5, "table": 18.3, "region": 11.5}
LAYOUT = {"size": (969,435), "table_x": (529.82,753.11,946.63), "table_top": 21.66,
          "row_height": 48.89, "floorplan": (28.2,139.7,482.8,269.8), "site_seed": 18}
ROWS = [('Device','AMD V80'),('Frequency (MHz)','250'),('LUT (K)','1358 (52.7%)'),
        ('FF (K)','1204 (26.0%)'),('BRAM','1071 (49.6%)'),('URAM','448 (23.2%)'),
        ('DSP','4930 (45.5%)'),('CLB (K)','258 (80.2%)')]
# Subpixel optical alignment of the two text sizes in the reference.
TEXT_FIT = {
    'SwiGLU &': (1.006, .987, 0), 'RMSNorm': (1.006, 1.005, 0),
    'Dataflow Attention': (1.014, 1, -.22), 'Engine': (1.004, 1.013, 0),
    '2D LUT PSum Engine': (1.007, 1.008, 0), 'BPCSU': (1.010, 1.005, .31),
    'Device': (1.004, 1.005, 0), 'AMD V80': (1.006, .995, 0),
    '250': (1.001, .995, 0), 'LUT (K)': (1.0145, .995, -.19),
    'FF (K)': (1.006, 1.003, 0), 'BRAM': (1.004, 1, 0),
    'URAM': (1.007, 1.01, -.095), 'DSP': (1.004, 1.005, 0),
    'CLB (K)': (1.006, .995, -.095)
}
BASELINE_OFFSETS = (-.08, -.2, -.34, -.34, .19, .12, 0, -.13)
LEGEND = [('swiglu',22.7,29.3,76.6,41.35,['SwiGLU &','RMSNorm']),
          ('attention',212.7,29.3,266.6,41.35,['Dataflow Attention','Engine']),
          ('psum',22.7,73.4,88.4,100.2,['2D LUT PSum Engine']),
          ('bpcsu',335.1,73.4,379.8,100.2,['BPCSU'])]

def el(parent, tag, **attrs):
    def format_value(v):
        return f'{v:.3f}'.rstrip('0').rstrip('.') if isinstance(v,float) else str(v)
    return ET.SubElement(parent,tag,{k.replace('_','-'):format_value(PALETTE.get(v,v)) for k,v in attrs.items()})

def group(parent, name, **attrs):
    return el(parent,'g',id=name,**attrs)

def box(parent,x,y,w,h,color,**attrs):
    return el(parent,'rect',x=x,y=y,width=w,height=h,fill=color,**attrs)

def line(parent,x1,y1,x2,y2,color,width,**attrs):
    return el(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width,**attrs)

def label(parent,x,y,value,size,color='ink',**attrs):
    if size in (FONTS['table'],FONTS['legend']):
        default = (1.008, .997, -.16) if '%' in value else (1.007, 1, 0)
        sx, sy, dx = TEXT_FIT.get(value, default)
        attrs['transform']=f'translate({x+dx:.3f} {y:.3f}) scale({sx} {sy})'
        attrs['filter']='url(#type-softness)'
        x=y=0
    el(parent,'text',x=x,y=y,font_size=size,font_family=FONTS['sans'],fill=color,**attrs).text=value

def oval(parent,x,y,rx,ry,color):
    el(parent,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=color)

def table(svg):
    g=group(svg,'resource-utilization')
    x,divider,end=LAYOUT['table_x']
    y,step=LAYOUT['table_top'],LAYOUT['row_height']
    rules = group(g, 'table-rules')
    bottom = y + len(ROWS)*step
    # Slightly feathered rectangular rules preserve the printed edge profile.
    for xpos in (x, divider, end):
        box(rules,xpos-2.8,y-1.38,5.6,bottom-y+2.76,'url(#vertical-rule)')
    adjustments = (0, .02, .07, -.05, .025, .02, -.04, -.09, -.09)
    for i in range(len(ROWS)+1):
        cy = y + i*step + (adjustments[i] if i < len(adjustments) else 0)
        box(rules,x-1.38,cy-2.8,end-x+2.76,5.6,'url(#horizontal-rule)')
    for i,(key,value) in enumerate(ROWS):
        top=y+i*step
        row=group(g,f'metric-{i+1}')
        offset = BASELINE_OFFSETS[i] if i < len(BASELINE_OFFSETS) else 0
        for origin,txt in [(x,key),(divider,value)]:
            label(row,origin+13.45,top+31+offset,txt,FONTS['table'])

def legend(svg):
    g=group(svg,'module-legend')
    for module,x,y,tx,ty,lines in LEGEND:
        key=group(g,'key-'+module)
        box(key,x,y,34.9,34.9,module,rx=.3,stroke='swatch_edge',stroke_width=4.1,filter='url(#print-softness)')
        for i,txt in enumerate(lines):
            label(key,tx,ty+i*28.5-.15,txt,FONTS['legend'])

def fabric(g):
    box(g,31.5,144,461,263,'fabric')
    for i,x in enumerate((33.2,81.5,129.7,177.9,202.5,250.7,299.0,347.4,395.5,443.8)):
        box(g,x,158.9, x+48.2 < 492 and 47.8 or 46,15,'column',opacity=.45)
        box(g,x,390.7,46,15.4,'column',opacity=.58)
        line(g,x,145,x,406,'metal',.65)
        for j in range(9):
            y=159.1+30*j-(4 if j==8 else 0)
            label(g,x+1.3,y,f'X0Y{i+1}' if not j else f'X{j}Y{i+1}',(11.3 if i<9 else 8.5) if j<8 else 8.1,'metal',font_weight='bold',transform=f'translate(0 {y*.04:.3f}) scale(1 .96)')
    for j in range(9):
        y=145+30.1*j
        line(g,33,y,490,y,'metal',.68)
    for x,w in [(32.6,169.9),(202.5,145),(347.5,144)]:
        box(g,x,144.5,w,262.2,'none',stroke='violet',stroke_width=1.6)
        for y in [145.8,390]:
            label(g,0,0,'SLOT',13.7,'violet',transform=f'translate({x+5} {y}) rotate(90)')
    box(g,31.0,145,3.6,261,'violet',opacity=.77)
    for x in (419,469):
        box(g,x,159.3,5.2,231.2,'none',stroke='gold',stroke_width=.56,opacity=.7)
    box(g,51,160.2,425,230,'none',stroke='gold',stroke_width=1.1)

# The main placed regions are unions of soft-edged rectangular clusters.
# Coordinates describe module banks within the device viewport.
def clusters(parent, color, rectangles=(), ellipses=()):
    for x,y,w,h,r in rectangles:
        box(parent,x,y,w,h,color,rx=r)
    for footprint in ellipses:
        oval(parent,*footprint,color)

def modules(g,rng):
    yel=group(g,'bpcsu-placement')
    clusters(yel,'bpcsu',[(36.4,197,166.1,76,3),(43,191.5,55,24,7),(93,187,109.5,28,10),(177,160.5,25.5,55,2),
          (35.5,288,28,88,6),(53,266,20,8,3),(51,345,26,39,4),(347,286.6,55.5,89.4,2),(368,370,54,21,5),
          (388,327,93,19,6),(365,342,124,42,7),(447,366,34,25,5),(432.7,286.8,47.8,55,4),(348,199,38,48,2),(366,247,26,40,4),(426.8,196,62.5,33,4)],
          [(61,202,18,15),(371,205,23,16),(450,202,20,18),(470,207,18,20),
           (399,372,38,19),(467,376,21,15),(49.8,280.3,6.6,7.3)])
    for x,y,rx,ry in ((77.5,224.8,1.8,5.4),(39,227,2.1,8),(37,193,2.6,4.5)):
        oval(yel,x,y,rx,ry,'fabric')
    blue=group(g,'psum-placement')
    # A rectangular compute partition feeds the wider left-hand banks.
    # Its outer envelope follows the bank transitions across the die.
    box(blue,202.5,187.2,144.8,212,'logic')
    el(blue,'path',fill='logic',d=(
        'M 203 273 L 193 268 L 182 267 L 174 264 L 161 264 L 155 261 '
        'L 153 255 L 145 252 L 135 251 L 132 249 L 125 251 L 122 248 L 103 247.5 '
        'Q 94 247 92 254 L 90 257 L 81 260 L 77 261 L 72 267 L 68 268 L 65 273 '
        'L 56 273 L 56 282 L 53 288 L 53 300 L 50.5 301 L 50.5 314 L 47 316 L 47 326 '
        'L 44.5 329 L 45 340 L 49.5 341 L 50 353 L 55.5 354 L 56 359 L 68 359 L 73 362 L 77 362 '
        'L 78 382 L 75 383 L 76 388 L 88 388 Q 103 398 118 393 L 122 391 '
        'Q 132 397 142 394 L 153 398 Q 174 399 185 398 '
        'L 205 399 Z'))
    box(blue,250.2,160,97,21.5,'logic_top',rx=2)
    box(blue,342.5,174,4.7,21,'logic_top')
    box(blue,202.5,187.3,144.8,106.7,'logic_top')
    route=group(g,'local-routing')
    for x,y,w,h in [(480.4,228,9,119),(464,230,25.4,57),(483.5,173,6,22),(395,183,35,16),(398,299,18,27),(422,266,11,61),(348,248,25,38)]:
        box(route,x,y,w,h,'routing')
        for j in range(int(h/6)):
            box(route,x,y+j*6,w,rng.uniform(.6,1.8),'routing_shadow',opacity=.75)
    for x,y,w,h in [(469,158,8,24),(419,157,48,1),(394,191,36,1)]:
        box(route,x,y,w,h,'none',stroke='gold',stroke_width=.7)
    # Distributed logic sites around the narrow routing columns.
    for x,y,w,h in [(348,247,20,40),(398,299,35,27),(395,182,36,17)]:
        for _ in range(int(w*h/14)):
            bx,by=x+rng.random()*w,y+rng.random()*h
            box(route,bx,by,rng.uniform(1,5),rng.uniform(1,3),
                rng.choice(['column','routing','fabric','logic','routing','bpcsu']))
    box(route,416.2,300,6.2,26.7,'spine')
    red=group(g,'attention-placement')
    # Contiguous groups of attention cells taper over successive device banks.
    el(red,'path',fill='placed_attn',d=(
        'M 394 200 L 427 200 L 428 214 L 438 213 L 442 217 L 460 216 '
        'L 465 222 L 467 227 L 473 229 L 474 236 L 477 240 L 476 248 '
        'L 471 254 L 464.5 256 L 464 267 L 468 272 L 466 277 '
        'L 459 278 L 457 284 L 446 287 L 435 286 L 426 291 L 423 299 '
        'L 417 301 L 416 306 L 399 311 L 393 312 L 392 300 L 386 299 '
        'L 384 289 L 382 286 L 373 286 L 370 274 L 372 267 L 370 257 '
        'L 367 249 L 365.5 247 L 367 239 L 366.5 232 L 370 229 '
        'L 371 223 L 376 221 L 383 219 L 388 215 L 391 209 Z'))
    # Narrow attention runs recur every second half-bank; nearby sites form
    # a denser vertical spine on the partial-sum partition boundary.
    lane_y = (273.5,286.6,300.2,327.4,340.5,353.6)
    starts = (328,281.5,287,290,291,291)
    for left, y in zip(starts, lane_y):
        box(red,left,y-.56,347-left,1.5,'placed_attn')
    for cy, width, count in [(239,27,5),(251,34,18),(267,46,28),(276,40,23),
                              (282,57,22),(289,59,38),(297,60,32),(307,56,35),
                              (319,55,45),(334,47,34),(347,54,50),(360,36,25),
                              (368,25,8)]:
        for _ in range(count):
            px = 347-width*rng.random()**1.28
            py = cy+rng.gauss(0,2.25)
            box(red,px,py,min(347.4-px,rng.uniform(.8,3.3)),rng.uniform(.9,2.9),'placed_attn')
    for x,y,w,h in [(337,270,9.8,13.7),(340.6,281,6.1,9),(342,296,4.8,7),
                      (340.5,316,4.6,11),(342,324,4,14),(341.4,342,4.8,12)]:
        box(red,x,y,w,h,'placed_attn',rx=1.0)
    # Small mixed-colour islands occur within and around the attention bank.
    mixed = group(g, 'mixed-attention-sites')
    for cx,cy,rx,ry in [(424,242,3.6,6),(436,249,3,2.4),(398.5,254,3.3,4.5),
                          (378,280,4,4),(449,279,7,3),(399,224,2,4),(422,228,2.2,6),(414,268,5,4),(429,281,5,5),
                          (369,251,2,7),(442,189,4,6)]:
        tint='routing' if cy==254 else ('placed_attn' if cy==189 else 'placed_swiglu')
        for j in range(16):
            box(mixed,cx+rng.gauss(0,rx*.6),cy+rng.gauss(0,ry*.65),
                rng.uniform(1.25,3.4),rng.uniform(1.4,3.8),tint)
    for i in range(235):
        x=rng.uniform(365,474)
        y=rng.uniform(181,317)
        d=((x-420)/54)**2+((y-249)/62)**2
        if .2<d<.98:
            box(mixed,x,y,rng.uniform(1.5,6),rng.uniform(1.4,5),'placed_swiglu' if rng.random()<.6 else 'placed_attn',rx=.6)
    for x,y in [(185,263),(175,262),(195,267),(46,338),(48,347),(58,358),(72,363),(98,249),(87,259),(202,262),(110,247),(53,293),(74,362),(391,293),(432,304),(447,342),(429,198)]:
        for i in range(21):
            bx=x+rng.gauss(0,4)
            by=y+rng.gauss(0,2.25)
            box(g,bx,by,rng.uniform(1,3),rng.uniform(1,3),'logic' if x<300 and rng.random()<.65 else 'bpcsu')

def channels(g,rng):
    banks=group(g,'horizontal-bank-channels')
    # Long tracks follow bank boundaries. Shorter runs terminate at the
    # edges of occupied logic regions. Each tuple lists a routing row.
    rows=[
        (199,[(36,223),(347,489)]),(220,[(36,213),(347,372),(466,489)]),
        (233.8,[(36,252),(297,347),(347,369),(475,489)]),(246.9,[(36,225),(347,366),(475,489)]),
        (267.8,[(37,53),(75,247),(308,347),(476,489)]),
        (273.6,[(36,94),(107,247),(297,368),(455,489)]),
        (286.9,[(36,90),(150,246),(295,392),(431,489)]),
        (300.2,[(36,84),(160,245),(296,391),(431,481)]),
        (327,[(36,80),(199,251),(289,482)]),
        (340.6,[(36,96),(108,163),(199,245),(291,482)]),
        (353.7,[(36,160),(201,232),(273,488)]),
        (376.3,[(36,243),(347,489)]),(391.6,[(36,242),(251,489)])]
    for y,runs in rows:
        for left,right in runs:
            if left in (287,289,291,295,297,273) and right<=392 and y in (273.6,286.9,300.2,327,340.6,353.7):
                left = max(left,347)
            if left>=right:
                continue
            box(banks,left,y-.65,right-left,1.6,'fabric' if y!=286.9 else 'violet',opacity=.65 if y!=286.9 else .60)
    for y in [207,260.1,313.8,366.9,383.7]:
        box(banks,36,y-.65,453,1.25,'metal',opacity=.52)
        if y in [260.1,313.8,383.7]:
            box(banks,36,y+.26,453,.84,'fabric',opacity=.52)
    for y in (267.8,294.5,320.8,334.4,347.7):
        for _ in range(55):
            x=rng.uniform(36,347)
            box(banks,x,y,rng.uniform(.8,3.4),rng.uniform(.65,1.5),'routing_shadow',opacity=.65)


def floorplan(svg):
    # The placement geometry uses device-local coordinates in the
    # measured viewport. Scale the entire assembly when reusing the panel.
    x, y, width, height = LAYOUT['floorplan']
    frame = (28.2, 139.7, 482.8, 269.8)
    transform = (f'translate({x} {y}) scale({width/frame[2]} {height/frame[3]}) '
                 f'translate({-frame[0]} {-frame[1]})')
    g = group(svg, 'fpga-floorplan', transform=transform, filter='url(#print-softness)')
    box(g, *frame, 'ink')
    box(g,30.3,141.8,467.2,265.4,'none',stroke='metal',stroke_width=.8)
    fabric(group(g,'device-grid',clip_path='url(#fabric-window)'))
    rng=random.Random(LAYOUT['site_seed'])
    modules(group(g,'module-placement'),rng)
    channels(g,rng)
    rail=group(g,'peripheral-columns')
    box(rail,490.3,144.5,1.3,262.4,'violet')
    box(rail,493.7,144.5,.9,262.4,'metal')
    box(rail,508.2,143.2,.85,265,'metal',opacity=.70)
    for y,h in [(144.8,110),(313.2,93.4)]:
        box(rail,494.2,y,12.7,h,'rail')
        box(rail,496.3,y,1.2,h,'gold',opacity=.48)
        box(rail,498.2,y,8.5,h,'bpcsu',opacity=.85)
        for j in range(int(h/3)):
            line(rail,495,y+j*3,506,y+j*3,'gold',.32,opacity=.6)

def main():
    w,h=LAYOUT['size']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    el(svg,'title').text='LUT-LLM implementation layout and resource utilization on AMD V80'
    defs=el(svg,'defs')
    window=el(defs,'clipPath',id='fabric-window')
    box(window,31,143,461.5,264.7,'paper')
    soft=el(defs,'filter',id='print-softness',color_interpolation_filters='sRGB')
    el(soft,'feGaussianBlur',stdDeviation=.37)
    type_soft=el(defs,'filter',id='type-softness',color_interpolation_filters='sRGB')
    el(type_soft,'feGaussianBlur',stdDeviation=.32)
    # Convolve a 2.77 px rule with the measured edge spread of the print.
    for name, vertical in [('vertical-rule', True), ('horizontal-rule', False)]:
        grad=el(defs,'linearGradient',id=name,x2='100%' if vertical else '0%',
                y2='0%' if vertical else '100%')
        for i in range(29):
            d = i*.2-2.8
            coverage = .5*(math.erf((d+1.385)/.69)-math.erf((d-1.385)/.69))
            el(grad,'stop',offset=i/28,stop_color='rule',stop_opacity=coverage)
    box(svg,0,0,w,h,'paper')
    legend(svg)
    floorplan(svg)
    table(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
