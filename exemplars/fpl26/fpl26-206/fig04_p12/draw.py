"""Draw the two SkipOPU datapaths in page-pixel coordinates (standard library only)."""
from pathlib import Path
import re
from xml.etree import ElementTree as ET

PALETTE = dict(ink='#000000', paper='#ffffff', fp='#6c8ebf', vector='#006eaf',
               scalar='#ff9150', op='#ef8a47', cream='#ffe6cc', ocean='#b0e3e6',
               teal='#0e8088', stack='#1ba1e2', hatch='#dae8fc', grid='#ffe6cc',
               dsp='#f1f1f1', light='#f5f5f5', red='#f8cecc', green='#d5e8d4',
               gray='#666666', dash='#808080', tree='#707070')
FONTS = dict(body='Liberation Serif', math='Liberation Serif', header='Liberation Serif')
LAYOUT = dict(width=1822, height=844, dsp=(657.5,450.3,208.6,218),
              exp_tree=(974.4,268.5,236.3,129.8), adder_tree=(1568.9,264.5,130.1,236.5),
              regions=[(951,131.3,553,412.2),(1516,132.3,232.1,411.2),
                       (951,554.8,799,209.5)])
P=PALETTE
def el(parent, tag, **args):
    return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in args.items() if v is not None})
def group(parent,name):
    return el(parent,'g',id=name)
def rect(g,x,y,w,h,fill='white',stroke='black',sw=1.9,r=0,dash=None):
    return el(g,'rect',x=x,y=y,width=w,height=h,rx=r,fill=fill,stroke=stroke,stroke_width=sw,stroke_dasharray=dash)
def path(g,d,color='black',sw=1.9,fill='none',**args):
    return el(g,'path',d=d,stroke=color,stroke_width=sw,fill=fill,**args)
def circ(g,x,y,r,fill,stroke='none',sw=1):
    return el(g,'circle',cx=x,cy=y,r=r,fill=fill,stroke=stroke,stroke_width=sw)
# Optical placement of typeset labels (horizontal/vertical scale and
# baseline offsets, in pixels). Entries are independent of drawing order.
TYPE_METRICS = {
    ('12', 17.9): (1.02, 1.01, -0.75, 0.0),
    ('FP16-FP16 dataflow', 122.0): (1.01, 0.96, 0.0, 0.0),
    ('Shared dataflow', 338.5): (1.01, 0.94, 0.75, 0.25),
    ('FP16-FP16 data', 526.4): (1.015, 0.99, 0.0, 0.25),
    ('FP16-INT4 data', 719.7): (1.01, 0.99, 0.5, 0.25),
    ('MODE', 141.8): (1.0, 0.98, -0.5, -0.75),
    ('W1', 389.8): (1.1, 0.94, -3.0, 0.25),
    ('W0', 508.0): (1.1, 0.94, -3.0, 0.25),
    ('X', 793.4): (0.96, 0.94, -0.75, 0.25),
    ('32 bit', 283.0): (1.035, 0.98, -1.25, 0.0),
    ('16 bit', 687.0): (1.035, 0.98, -1.75, 0.0),
    ('Processing', 468.0): (1.005, 0.97, -0.5, 0.0),
    ('X[15], W[15]', 51.0): (0.93, 0.96, 0.75, 0.0),
    ('X[14:10]', 34.0, 'italic'): (0.96, 0.88, 0.25, -0.75),
    ('X[14:10]', 34.0, 'regular'): (0.975, 0.94, -0.5, -1.0),
    ('W[14:10]', 40.4): (0.965, 0.92, 5.0, 0.0),
    ('FRACLEN', 40.4): (0.985, 0.98, 4.25, -0.5),
    ('W0[4 : 0]', 41.5): (1.015, 0.92, 0.25, -2.25),
    ('X[4:0]', 31.0): (0.99, 0.97, -1.25, -0.25),
    ('{1′b1,W1[9 : 1]}', 60.8): (1.08, 0.92, 0.5, -0.25),
    ('{W0[3 : 0]}', 60.8): (1.0, 0.88, -2.75, -2.0),
    ('{W1[9 : 0],16′h0}', 70.5): (0.98, 0.92, -2.0, 0.0),
    ('{W1[3 : 0],15′h0}', 70.5): (1.055, 0.93, -1.5, -3.0),
    ('{1′b1,X[9 : 0]}', 59.2, 'italic'): (0.99, 0.88, -2.5, 1.25),
    ('{1′b1,X[9 : 0]}', 59.2, 'regular'): (0.975, 0.92, 3.0, 0.25),
    ('−{1′b1,X[9 : 0]}', 70.0): (0.965, 0.95, 3.5, 0.25),
    ('{1′b1,X[9 : 0]}&W0[0]', 90.2): (0.995, 0.93, 2.75, -0.75),
    ('SIGN', 108.4): (1.005, 1.0, -1.25, 0.25),
    ('XOR', 108.4): (0.985, 0.99, -1.25, 0.25),
    ('EXP ADD', 255.9): (1.005, 1.03, -1.0, -0.5),
    ('INT5', 438.9): (1.01, 1.0, -1.0, -0.75),
    ('MUL', 438.9): (1.015, 1.03, -1.0, -0.5),
    ('+', 721.4): (1.06, 1.07, -0.5, 3.25),
    ('/', 733.4): (1.1, 1.01, -1.0, 0.75),
    ('−', 744.4): (0.92, 0.88, 3.0, 1.75),
    ('×', 795.9): (1.055, 1.08, -0.25, 1.25),
    ('+', 711.3): (1.095, 1.1, -0.25, 1.25),
    ('A', 752.0): (1.0, 0.91, 0.0, 0.0),
    ('B', 832.5): (0.975, 1.01, 0.25, 0.0),
    ('D', 675.5): (1.01, 1.02, -0.25, -0.25),
    ('C', 676.0): (1.0, 1.0, 0.0, -0.25),
    ('DSP', 832.5): (0.985, 1.01, 0.25, 0.0),
    ('Pout', 744.0): (1.02, 0.97, -1.25, -1.0),
    ('P[27:15]', 33.0): (1.01, 1.0, -0.75, 1.0),
    ('P[38:24]', 31.8): (1.01, 0.98, -0.75, 0.75),
    ('P[14:0]', 32.0): (1.005, 0.98, -1.0, 0.75),
    ('P[21:7]', 32.2): (1.015, 1.0, -2.0, 1.0),
    ('Mode', 654.0): (1.05, 0.99, 0.75, -0.25),
    ('MUX', 404.3): (0.95, 0.98, 0.25, 0.0),
    ('MUX', 548.9): (0.95, 0.99, -0.75, 0.0),
    ('sign', 115.0): (0.995, 0.94, 0.25, -0.25),
    ('unnormed', 265.5): (1.025, 0.93, 0.25, -0.25),
    ('exponent', 265.5): (1.02, 0.97, 0.25, -0.5),
    ('significand', 480.0): (0.995, 0.94, -0.5, -0.25),
    ('(a)', 832.5): (0.995, 0.97, 0.25, -0.5),
    ('unnormed', 1030.0): (1.005, 0.96, 0.75, -0.25),
    ('exponent', 1030.0): (1.005, 0.91, 0.75, -1.5),
    ('vector', 1030.0): (1.0, 0.96, 0.75, -0.75),
    ('Exp Max', 1160.5): (1.0, 1.0, 0.0, 0.0),
    ('Tree', 1160.5): (0.985, 0.99, 0.0, 0.75),
    ('significand', 1369.7): (1.0, 0.98, -0.5, 0.0),
    ('vector', 1369.7): (1.01, 0.94, -0.5, 0.75),
    ('>>', 1434.0): (0.985, 0.88, 3.5, -0.5),
    ('FP-BFP', 1015.0): (1.005, 1.01, 0.0, -0.5),
    ('Conversion', 1015.0): (1.005, 1.0, -0.25, -0.25),
    ('sign', 1554.0): (1.0, 0.95, -0.75, 0.0),
    ('vector', 1554.0): (1.005, 0.93, -0.75, 0.0),
    ('Fix-point', 1675.5): (1.0, 0.97, 0.0, -0.25),
    ('Summation', 1675.5): (1.005, 0.99, 0.0, 0.0),
    ('Exponent', 1092.7): (1.005, 1.0, -1.0, 0.25),
    ('adjustment', 1092.7): (1.01, 0.96, -1.0, 0.0),
    ('LZC', 1283.5): (0.995, 1.03, -0.75, -0.25),
    ('Norm & Round', 1431.3): (1.005, 0.98, -1.25, -1.0),
    ('Integration', 1344.6): (1.005, 0.97, 0.0, 0.0),
    ('|x|', 1549.5): (1.08, 0.89, -1.5, 0.0),
    ('FP', 1038.8): (0.985, 1.04, 0.0, -0.5),
    ('Renormalization', 1038.8): (1.005, 0.97, -0.25, -0.5),
    ('vector', 1633.0): (1.0, 0.95, 0.25, -0.5),
    ('dataflow', 1633.0): (1.005, 0.97, 0.0, -0.25),
    ('scalar', 1633.0): (1.005, 0.96, 0.0, 1.0),
    ('dataflow', 1633.0): (1.005, 0.97, 0.0, 1.0),
    ('(b)', 1699.5): (1.015, 0.95, -0.5, 0.0),
}

def label(g,x,y,s,size=23.5,anchor='middle',italic=False,bold=False,**args):
    key=(s.replace('_','').replace('_{out}','out'), round(x,1))
    if s=='P_{out}':key=('Pout', round(x,1))
    if s in ('X[14:10]','{1′b1,X[9 : 0]}'):
        key+=('italic' if italic else 'regular',)
    if key in TYPE_METRICS:
        sx,sy,dx,dy=TYPE_METRICS[key]
        args['transform']=f'translate({x+dx} {y+dy}) scale({sx} {sy})'
        x=y=0
    t=el(g,'text',x=x,y=y,font_family=FONTS['math' if italic else 'body'],font_size=size,
         text_anchor=anchor,font_style='italic' if italic else None,font_weight='bold' if bold else None,**args)
    # Underscores introduce a subscript. Braces group a multi-character subscript.
    parts=re.split(r'_(\{[^}]+\}|[0-9])',s)
    t.text=parts[0]
    for sub,tail in zip(parts[1::2],parts[2::2]):
        el(t,'tspan',font_size=size*.67,dy=size*.18).text=sub.strip('{}')
        el(t,'tspan',dy=-size*.18).text=tail
    return t

def arrow(g,d,kind='ink',weight=1.9,head='normal'):
    path(g,d,P[kind],weight,marker_end=f'url(#{kind}-{head})')
def setup(root):
    defs=el(root,'defs')
    soften=el(defs,'filter',id='print-edge',x='-1%',y='-1%',width='102%',height='102%',color_interpolation_filters='sRGB')
    el(soften,'feGaussianBlur',stdDeviation=.26)
    for color,head,length,half in [('ink','normal',18,9),('ink','small',13,6.6),
          ('fp','normal',18,9),('fp','small',16,6.5),('vector','normal',35,12),
          ('scalar','normal',21,7.5),('scalar','small',17,6),('scalar','legend',35,11.8),('hatch','normal',31,15.5)]:
        m=el(defs,'marker',id=f'{color}-{head}',markerUnits='userSpaceOnUse',markerWidth=length,
             markerHeight=2*half,refX=length,refY=half,orient='auto',overflow='visible')
        el(m,'path',d=f'M0 0 L{length} {half} L0 {half*2} L{length*.27} {half} Z',fill=P[color])
    for name,step in [('diagonal',10.7),('square',15.8)]:
        p=el(defs,'pattern',id=name,width=step,height=step,patternUnits='userSpaceOnUse')
        if name=='square':
            path(p,f'M0 {step} V0 H{step}',P['grid'],2.8)
        else:
            for dx in [-step,0,step]:
                path(p,f'M{dx-1} {step+1.2} l{step+2} -{step+2.4}',P['hatch'],2.4)

# The bit-field swatches are cropped sections of two regular lattices.
# Their phase follows the placement of each field in the original diagram.
HATCH_PHASE = {63:2.93,177:1.53,262:-2.29,364:1.82,457:1.83,518:4.14,
               596:1.09,753:2.53,501:1.86,407:2.49,583:1.69,1522:2.28}
GRID_PHASE = {177:(1.89,-.63),262:(8.33,-.51),518:(3.57,.98),596:(.47,.03),
              753:(.44,1.58),329:(1.77,.29),503:(.50,.31)}

def patterned(g,x,y,w,h,typ,s,size=18,italic=False,phase=0):
    tile=el(g,'g',transform=f'translate({x} {y})')
    if typ=='diagonal':
        pitch,slope=10.43,.872
        offset=2.49 if y>600 and x==364 else HATCH_PHASE.get(int(x),0)
        for i in range(-1,int((w+h*slope)/pitch)+2):
            intercept=offset+i*pitch
            top=max(.8,(intercept-w+1)/slope)
            bottom=min(h-.8,(intercept-phase-1)/slope)
            if bottom<=top: continue
            d=f'M{intercept-slope*top} {top} L{intercept-slope*bottom} {bottom}'
            path(tile,d,'#b7b7b7',2.8,stroke_linecap='round')
            path(tile,d,P['hatch'],1.95,stroke_linecap='round')
    else:
        ox,oy=GRID_PHASE.get(int(x),(0,0))
        right=w-7 if int(x) in [518,596] else w
        for i in range(-1,int(w/15.77)+1):
            px=ox+i*15.77
            if phase<=px<=right:
                d=f'M{px} 0 V{h}'
                path(tile,d,'#bababa',2.7)
                path(tile,d,P['grid'],1.95)
        for i in range(-1,int(h/15.77)+2):
            py=oy+i*15.77
            if -1<=py<=h:
                d=f'M{phase} {py} H{right}'
                path(tile,d,'#bababa',2.7)
                path(tile,d,P['grid'],1.95)
    label(tile,w/2,h/2+size*.33,s,size,italic=italic)

def bit_pair(g,x,y,w,h,first,second,phase=0):
    patterned(g,x,y,w,h/2,'diagonal',first,18,True,phase)
    patterned(g,x,y+h/2,w,h/2,'square',second,18,False,phase)
    rect(g,x,y,w,h,'none',P['dash'],2,0,'6 6')

def inputs(parent):
    g=group(parent,'precision-legend')
    rect(g,65,134.8,807,39.2)
    for x,end,kind,s in [(77,116,'fp','FP16-FP16 dataflow'),(293.5,332.5,'ink','Shared dataflow')]:
        arrow(g,f'M{x} 153.8 H{end}',kind)
        label(g,end+6,160.8,s,19.5,'start')
    for x,name,s in [(478.4,'diagonal','FP16-FP16 data'),(667.2,'square','FP16-INT4 data')]:
        tile=el(g,'g',transform=f'translate({x} 134.8)')
        rect(tile,0,0,39.4,39.2,f'url(#{name})')
        label(g,x+(52.5 if name=='square' else 48),160.8,s,19.5,'start')
    g=group(parent,'processing-inputs')
    for x,w,fill,stroke,s in [(82.7,118.2,'white','black','M O D E'),(330.7,118.3,P['red'],'#b85450','W_1'),
          (449,118,P['green'],'#82b366','W_0'),(734.1,118.5,P['light'],P['gray'],'X')]:
        rect(g,x,193.8,w,59.1,fill,stroke)
        label(g,x+w/2,230.5,'MODE' if s.startswith('M') else s,29.5,italic=True,letter_spacing=2 if s.startswith('M') else None)
    label(g,283,231.6,'32 bit',28);label(g,687,231.6,'16 bit',28)
    arrow(g,'M142 253 V272.5')
    path(g,'M447 253 V273 M793 253 V273')
    rect(g,65,272.5,807,39.4)
    label(g,468,298.8,'Processing')
    arrow(g,'M447 312 V370');arrow(g,'M793 312 V350')

def processing(parent):
    g=group(parent,'pe-data-routes')
    # Lay out the multi-input operators first so internal paths sit above the DSP.
    rect(g,*LAYOUT['dsp'],P['dsp'],r=19.5)
    for x in [88.5,111,133.9]:
        arrow(g,f'M{x} 448 V506.7','fp')
    for x in [219.5,297.3]:
        arrow(g,f'M{x} 447 V506.7')
        arrow(g,f'M{x+10.8} 459 V510')
    for x,out in [(399.6,409.2),(488.1,468.6)]:
        mid=(x+out)/2
        arrow(g,f'M{x} 406 V440 Q{x} 459 {mid} 459 Q{out} 459 {out} 478 V511','fp')
    for x,k,y in [(96.4,'fp',591),(136,'fp',591),(227.5,'ink',595),(304,'ink',595)]:
        arrow(g,f'M{x} {y} V823',k)
    arrow(g,'M439 590 V607 Q439 626.7 459 626.7 H595.5','fp',2,'small')
    arrow(g,'M570.4 555 V576 Q570.4 595.2 578 595.2 H595.5','fp',2,'small')
    arrow(g,'M541 656 H595.5','fp',2,'small')
    path(g,'M595.5 579 V678',P['fp'],3.5)
    arrow(g,'M595.5 628.6 H689','fp',2,'small')
    arrow(g,'M665.1 409 V414 Q665.1 430 685 430 H714 Q733.4 430 733.4 450 V487','ink',2,'small')
    arrow(g,'M813 428 V470 Q813 488 805 488 H803 Q795.8 488 795.8 506 V548','ink',2,'small')
    arrow(g,'M570.5 494 V500 Q570.5 508.6 589 508.6 H712','ink',2,'small')
    arrow(g,'M733.4 529 V551 Q733.4 570 753 570 H774','ink',2,'small')
    arrow(g,'M795.9 592 V609 Q795.9 628.7 776 628.7 H734','ink',2,'small')
    arrow(g,'M711.3 650 V687 Q711.3 707.3 691 707.3 H648','ink',2,'small')
    g=group(parent,'bit-fields')
    patterned(g,63,406.6,102,42.8,'diagonal','X[15], W[15]',18.8,True)
    bit_pair(g,177.2,369.5,68,80,'X[14:10]','X[14:10]')
    bit_pair(g,262.5,369.1,80.7,80.4,'W[14:10]','FRACLEN',7)
    patterned(g,364,368.3,83,42.2,'diagonal','W_0[4 : 0]',18,True)
    patterned(g,457.4,368.3,62,42.2,'diagonal','X[4:0]',18)
    bit_pair(g,518,413.5,121.5,80.4,"{1′b1,W_1[9 : 1]}","{W_0[3 : 0]}")
    bit_pair(g,596,328.3,141,80.5,"{W_1[9 : 0],16′h0}","{W_1[3 : 0],15′h0}")
    bit_pair(g,753.6,346.7,118.4,81,"{1′b1,X[9 : 0]}","{1′b1,X[9 : 0]}")
    patterned(g,501,514.1,140,43,'diagonal',"−{1′b1,X[9 : 0]}",18,True)
    patterned(g,364,634.8,180.5,43,'diagonal',"{1′b1,X[9 : 0]}&W_0[0]",18,True)
    g=group(parent,'arithmetic-units')
    for x,y,w,h,lines,depth in [(69,506.6,78.8,78.5,['SIGN','XOR'],8),
          (179,506.6,153.8,78.5,['EXP ADD'],10),(379.9,511.5,118.1,78.5,['INT5','MUL'],0)]:
        if depth: rect(g,x+depth,y+depth,w,h)
        rect(g,x,y,w,h)
        for i,s in enumerate(lines):
            label(g,x+w/2,y+h/2+7.5+(i-(len(lines)-1)/2)*29.7,s)
    for x,y,s in [(733.4,508.6,'+/−'),(795.9,570,'×'),(711.3,628.6,'+')]:
        circ(g,x,y,22.1,P['op'])
        if s=='+/−':
            label(g,x-12,y+7,'+',29,fill='white');label(g,x,y+12,'/',37,italic=True)
            label(g,x+11,y+7,'−',29,fill='white')
        else: label(g,x,y+14,s,42,style='font-family:Liberation Sans',fill='white')
    for x,y,s in [(752,472,'A'),(832.5,472,'B'),(675.5,498,'D'),(676,602,'C')]:
        label(g,x,y,s)
    label(g,832.5,663,'DSP',28)
    label(g,744,703.5,'P_{out}',28,italic=True)

def outputs(parent):
    g=group(parent,'output-selection')
    for x,w,style,s in [(329,66,'square','P[27:15]'),(407,63.5,'diagonal','P[38:24]'),
                          (503.5,64,'square','P[14:0]'),(583,64.5,'diagonal','P[21:7]')]:
        patterned(g,x,685.5,w,43.5,style,s,17.5)
    rect(g,329,685.5,318.8,43.5,'none',P['dash'],2,0,'6 6')
    for x,out in [(362,392.5),(439,417.3),(535.8,535.8),(614,580.3)]:
        arrow(g,f'M{x} 729 V744.8 H{out} V762','ink',1.9,'small')
    arrow(g,'M673.2 773.6 H453.5')
    label(g,654,767,'Mode',22.5)
    for x in [351.5,496.1]:
        path(g,f'M{x} 762.5 h111.6 l-19 22.6 h-73.3 Z',fill='white')
        label(g,x+52.8,779,'MUX',20.7)
        arrow(g,f'M{x+53.5} 785 V822')
    label(g,115,799,'sign',19.7)
    label(g,265.5,789,'unnormed',17.3);label(g,265.5,807,'exponent',17.3)
    label(g,480,812.6,'significand',19.7);label(g,832.5,803,'(a)',29.5)

def binary_tree(g,levels):
    for leaves,parents in zip(levels,levels[1:]):
        for i,(x,y) in enumerate(leaves):
            a,b=parents[i//2]
            path(g,f'M{x} {y} L{a} {b}',P['tree'],.78)
    for level in levels:
        for x,y in level: circ(g,x,y,5.65,'white',P['tree'],.8)

def accumulation(parent):
    frame=group(parent,'bfp-conversion-regions')
    for box,phase,radius in zip(LAYOUT['regions'],[-.7,14.3,0],[20,12,11]):
        boundary=rect(frame,*box,'none','black',1.97,radius,'15.77 15.77')
        boundary.set('stroke-dashoffset',str(phase))
    g=group(parent,'exponent-conversion')
    arrow(g,'M1091.8 133.8 V269','vector',6)
    arrow(g,'M1091.8 153.3 H1259 Q1278.6 153.3 1278.6 173 V229','vector',6)
    circ(g,1091.8,153.3,6,P['vector'])
    arrow(g,'M1434 141.4 V444.5','vector',6)
    for x,y,lines in [(1030,179,['unnormed','exponent','vector']),(1160.5,232,['Exp Max','Tree']),
                       (1369.7,173,['significand','vector'])]:
        for i,s in enumerate(lines):label(g,x,y+i*28.7,s)
    rect(g,*LAYOUT['exp_tree'],r=19.5)
    xs=[[994,1023.8,1049,1078.7,1106.6,1136,1161.6,1191.1],
        [1009.8,1062.9,1122.1,1175],[1037.5,1149.7],[1095.4]]
    binary_tree(g,[[(x,y) for x in row] for y,row in zip([294,321.5,350.8,380.8],xs)])
    rect(g,1241.2,228,76.8,165.6,P['ocean'],P['teal'])
    for x,y in [(1261.9,264.5),(1254,256.8)]:
        rect(g,x,y,39.4,98.7,P['stack'],'#b0e3e6',.9)
        path(g,f'M{x+19.7} {y} v98.7','#b0e3e6',1)
        for i in range(1,5):path(g,f'M{x} {y+i*19.75} h39.4','#b0e3e6',1)
    arrow(g,'M1092.6 398.5 V574','scalar',4.1)
    arrow(g,'M1092.6 450 Q1092.6 473 1111 473 H1233','scalar',4.1)
    for x in [1232.2,1386]:
        rect(g,x,443.8,98.4,58.9,P['ocean'],P['teal'])
    circ(g,1279.5,473.3,30,'white')
    circ(g,1279.5,473.3,25.3,P['cream'],'#ffab00',1.15)
    rect(g,1262,471.1,35.3,4.1,'white','#999999',.8)
    arrow(g,'M1278.8 393.6 V447','vector',6)
    arrow(g,'M1331 472 H1387','vector',6)
    arrow(g,'M1484.2 472 H1570','vector',6)
    label(g,1434,485,'>>',41,letter_spacing=2)
    for i,s in enumerate(['FP-BFP','Conversion']):label(g,1015,502+i*29.4,s,bold=True)
    g=group(parent,'fixed-point-summation')
    patterned(g,1522.5,141.8,63.3,62.6,'diagonal','',18)
    label(g,1554,165,'sign');label(g,1554,194.4,'vector')
    arrow(g,'M1590.8 132.3 V264','hatch',6)
    label(g,1675.5,157.4,'Fix-point',bold=True);label(g,1675.5,187.1,'Summation',bold=True)
    label(g,0,0,'Mantissa Adder Tree',23.5,transform='translate(1545 341) rotate(90)')
    rect(g,*LAYOUT['adder_tree'],r=19.7)
    ys=[[283.8,313.5,338.9,368.5,396.1,425.7,451,480.7],
        [299.6,352.7,411.9,464.9],[325.3,437.5],[380.7]]
    binary_tree(g,[[(x,y) for y in row] for x,row in zip([1594.2,1621.6,1651.4,1680.9],ys)])
    arrow(g,'M1699.9 382.8 H1707 Q1718.2 382.8 1718.2 402 V567.5 Q1718.2 587.1 1698.5 587.1 H1579.3','scalar',4.1)

def renormalize(parent):
    g=group(parent,'floating-point-renormalization')
    for x,y,w,h,labels in [(1023.8,573.6,137.8,78.5,['Exponent','adjustment']),
            (1234.2,565.2,98.6,59.1,['LZC']),(1342.8,626.6,177.1,59.1,['Norm & Round']),
            (1131,707,427.2,42.4,['Integration'])]:
        rect(g,x,y,w,h,P['cream'])
        for i,s in enumerate(labels):label(g,x+w/2,y+h/2+7.6+(i-(len(labels)-1)/2)*29.4,s)
    arrow(g,'M1521 593 L1333 594.6','scalar',4.1)
    arrow(g,'M1234 594.6 H1161.5','scalar',4.1)
    circ(g,1206.9,595,5.1,P['scalar'])
    arrow(g,'M1206.9 595 V636 Q1206.9 656.1 1226.6 656.1 H1343','scalar',4.1)
    arrow(g,'M1549.4 619 V637 Q1549.4 656.1 1540.5 656.1 H1520','scalar',4.1)
    rect(g,1520.1,563.6,58.9,59.1,'none','#dadce0',1.4)
    circ(g,1549.5,593.1,29.35,'white','#666666',1.45)
    circ(g,1549.5,593.1,25.7,P['cream'],'#e79d00',1.25)
    label(g,1549.5,601.2,'|x|',29,italic=True)
    arrow(g,'M1126.9 652 V659 Q1126.9 666 1145 666 H1159 Q1178.8 666 1178.8 685 V710','scalar',4.1,'small')
    arrow(g,'M1431 686 V707','scalar',4.1,'small')
    label(g,1038.8,728.4,'FP',bold=True);label(g,1038.8,757.8,'Renormalization',bold=True)
    rect(g,1579,636.5,156.7,118.1)
    for y,k,s in [(665.9,'vector','vector'),(723.7,'scalar','scalar')]:
        arrow(g,f'M1585.3 {y} H1627',k,6,'normal' if k=='vector' else 'legend')
        label(g,1633,y-6.9,s,23.5,'start');label(g,1633,y+22.7,'dataflow',23.5,'start')
    label(g,1699.5,810.2,'(b)',29.5)

def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    el(root,'title').text='SkipOPU mixed precision PE and FP16 accumulation tree'
    setup(root);rect(root,0,0,w,h,'white','none')
    g=group(root,'running-header')
    label(g,17.9,46,'12',34,'start')
    label(g,0,0,'Zicheng He and Anhao Zhao, et al.',37,'end',transform='translate(1803.3 46) scale(1.033 1)')
    figure=el(root,'g',id='schematic',filter='url(#print-edge)')
    pe=group(figure,'mixed-precision-pe')
    inputs(pe);processing(pe);outputs(pe)
    bfp=group(figure,'fp16-accumulator')
    accumulation(bfp);renormalize(bfp)
    # Preserve mixed-content text and tspan spacing during serialization.
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
