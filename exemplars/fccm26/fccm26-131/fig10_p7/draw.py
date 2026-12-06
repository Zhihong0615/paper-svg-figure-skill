"""Reconstruct the ViM-Q implementation summary with editable SVG primitives.

The placement panels are seeded, qualitative site distributions. Their parameters
describe relative module placement, rather than a physical FPGA netlist.
"""
from math import exp, sin
from pathlib import Path
import random
import xml.etree.ElementTree as ET

PALETTE = {
    'paper':'#ffffff', 'ink':'#000000', 'logic':'#00ff00', 'embed':'#149bff',
    'conv':'#ffff00', 'norm':'#8000ff', 'ssm':'#fc0188', 'patch':'#f1b0fb',
    'smooth':'#ba6a29', 'ps':'#248d8e', 'metal':'#31b8bc',
    'groove':'#268d9f', 'light':'#36c8ca', 'dark':'#000037',
    'activation':'#02f990', 'update':'#cefc00', 'buffer':'#00ffff',
    'scaling':'#ff0000', 'index':'#9e2dbe',
    'embed_label':'#0095ff', 'logic_label':'#07f801', 'patch_label':'#fbadff',
    'ssm_label':'#fc0288', 'smooth_label':'#ba6a28', 'frame':'#595959',
}
FONTS = {'table':'Nimbus Roman', 'annotation':'Lato', 'grid':'Liberation Sans'}
LAYOUT = {'width':1061, 'height':1197, 'panel':(20.4,478.26,1020.62,698.68),
          'die':(193.5,499.7,399.5,659.5), 'table_left':89.26, 'table_right':957.01,
          'columns':(112.23,290.30,675.75,862.30), 'scale':300/72}
ROWS = [
    ('Clock Frequency','350 MHz','–',114),('Worst Negative Slack','0.040 ns','–',148.12),
    ('LUTs as Logic','121,721','44.41%',202.58),('LUTs as Memory','27,520','19.11%',237.03),
    ('Flip-Flops','277,278','50.58%',271.49),('Block RAM Tiles','737','80.81%',305.95),
    ('DSP48 Slices','1,377','54.64%',340.40),('Dynamic Power','11.96 W','–',394.86),
    ('Static Power','0.81 W','–',429.32),
]
# Word origins preserve the expanded interword spacing in the typeset table.
WORD_X = [(290.30,374.19),(290.30,373.43,492.88),(290.30,372.48,408.71),
          (290.30,372.48,408.71),(290.30,), (290.30,374.19,454.68),
          (290.30,387.82),(290.30,413.31),(290.30,370.80)]
VALUE_X = [(615.97,672.63),(622.34,701.98),(626.02,),(633.67,),(626.02,),
           (652.82,),(641.33,),(621.52,701.15),(629.17,693.49)]

def color(name):
    return PALETTE.get(name,name)

def node(parent, tag, **attrs):
    return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent,'g',id=name)

def rect(parent,x,y,w,h,fill,**attrs):
    return node(parent,'rect',x=x,y=y,width=w,height=h,fill=color(fill),**attrs)

def line(parent,x,y,xx,yy,paint,width):
    node(parent,'line',x1=x,y1=y,x2=xx,y2=yy,stroke=color(paint),stroke_width=width)

def text(parent,x,y,label,size,font='table',fill='ink',bold=False,anchor='start',length=None):
    el=node(parent,'text',x=x,y=y,font_family=FONTS[font],font_size=size,
            fill=color(fill),font_weight='bold' if bold else 'normal',text_anchor=anchor)
    if length:
        el.set('textLength',str(length))
        el.set('lengthAdjust','spacingAndGlyphs')
    el.text=label

def table(svg):
    g=group(svg,'post-route-metrics')
    left,right=LAYOUT['table_left'],LAYOUT['table_right']
    for y,width in [(22.35,3.06),(77.38,1.91),(166.30,1.91),(358.59,1.91),(448.08,3.06)]:
        line(g,left,y,right,y,'ink',width)
    size=30.628
    for label,x,y in [('Category',112.23,59.20),('Metric',290.30,59.20),('Utilization',606.88,59.20),
                      ('Percentage',790.64,59.20),('Timing',112.23,130.89),
                      ('Resources',112.23,271.49),('Power',112.23,412.09)]:
        text(g,x-.15,y-.15,label,30.76,bold=True)
    for (metric,value,pct,y),xs,vs in zip(ROWS,WORD_X,VALUE_X):
        row=group(g,'metric-'+metric.lower().replace(' ','-'))
        row.set('transform','translate(.15 -.15)')
        for word,x in zip(metric.split(),xs):
            text(row,x,y,word,size)
        for word,x in zip(value.split(),vs):
            text(row,x,y,word,size)
        text(row,862.30,y,pct,size,anchor='middle')

def die_grid(panel):
    g=group(panel,'clock-regions')
    rect(g,*LAYOUT['die'],'ink',stroke=color('frame'),stroke_width=1)
    hues=['#00ad8b','#346194','#a52a9e','#b34b33','#8236ad','#cb278f','#b5008a']
    for row,hue in enumerate(hues):
        top=503+row*93.25
        for col,(x,w) in enumerate([(196.5,149),(345.5,244)]):
            rect(g,x,top,w,93.25,'none',stroke=hue if col==0 else ['#007039','#713e52','#6c157f','#1a1c7b','#b8ba00','#00bab7','#004a69'][row],stroke_width=.9)
            text(g,x+1.5,top+91.8,f'X{col}Y{6-row}',13.6,'grid',hue,True)
        if row<4:
            for x in [211,219,225,560,567,575]:
                for k in range(7):
                    line(g,x,top+9+k*6,x,top+13+k*6,'#aa7304',.65)
    rect(g,313,1081,12,63,'ps',stroke=color('metal'),stroke_width=1)

# Spatial placement model, fitted to broad 16px occupancy blocks.
# Each ellipse is (center x/y, standard deviations x/y, correlation, density).
# These are aggregate densities. Individual site geometry is generated below.
MODULE_CLUSTERS = {
    'main': {
        'logic': [(387, 607, 66.2, 47.2, -0.69, 0.814), (338, 720, 56.2, 20.7, 0.44, 0.794), (518, 638, 17.1, 64.5, 0.11, 1.361), (331, 795, 45.6, 51.1, 0.82, 0.633), (412, 526, 63.9, 16.1, 0.28, 1.301), (454, 655, 35.8, 56.7, 0.06, 1.125)],
        'embed': [(318, 558, 30.1, 26.0, 0.36, 1.076), (271, 588, 17.4, 38.7, 0.12, 0.972), (330, 629, 32.3, 48.6, 0.64, 0.576), (381, 694, 32.7, 19.9, 0.35, 0.663)],
        'conv': [(382, 860, 29.8, 29.6, 0.43, 0.402), (456, 786, 40.6, 35.8, -0.15, 0.996), (527, 836, 11.8, 48.6, 0.19, 0.635), (527, 836, 11.8, 48.6, 0.19, 0.635), (453, 882, 36.9, 21.5, -0.31, 0.979)],
        'norm': [(335, 755, 31.0, 28.2, 0.36, 0.602), (322, 814, 45.1, 29.7, -0.76, 0.309), (263, 664, 14.7, 15.0, 0.18, 1.027), (287, 811, 26.8, 32.9, 0.39, 1.118)],
        'ssm': [(511, 1022, 23.2, 51.4, -0.54, 0.745), (477, 959, 33.6, 33.3, -0.18, 1.243), (463, 854, 29.4, 69.6, 0.16, 0.311), (402, 960, 18.6, 35.8, -0.13, 1.158)],
        'patch': [(370, 819, 94.7, 87.3, 0.7, 0.006), (464, 1045, 47.6, 25.4, 0.28, 0.744), (370, 819, 94.7, 87.3, 0.7, 0.006)],
        'smooth': [(454, 1105, 45.5, 37.2, 0.12, 0.961), (392, 938, 47.7, 123.4, 0.51, 0.055), (492, 839, 33.3, 92.8, 0.27, 0.098)],
        'metal': [(414, 1107, 30.8, 28.2, 0.16, 0.636), (532, 1108, 10.1, 42.1, -0.11, 0.593), (274, 853, 20.3, 11.9, 0.37, 0.566), (401, 1024, 26.4, 49.6, 0.3, 0.205), (352, 729, 61.8, 103.8, 0.44, 0.183)],
    },
    'upper': {
        'activation': [(791, 663, 17.6, 42.9, 0.12, 0.369), (646, 725, 24.8, 27.5, 0.61, 1.048), (711, 778, 18.5, 24.8, 0.47, 1.1), (635, 628, 18.8, 24.4, -0.07, 1.159), (697, 671, 25.1, 37.6, 0.01, 0.836)],
        'update': [(849, 648, 10.6, 43.4, -0.04, 0.599), (849, 648, 10.6, 43.4, -0.04, 0.599), (805, 722, 29.0, 25.8, -0.85, 0.321), (839, 554, 14.2, 26.8, -0.17, 1.237), (808, 623, 24.8, 35.1, 0.15, 0.983)],
        'scaling': [(770, 588, 20.3, 38.2, -0.12, 0.182), (788, 521, 28.9, 13.0, -0.11, 0.351), (732, 567, 25.5, 30.5, -0.73, 0.169)],
        'index': [(628, 736, 15.2, 64.2, -0.53, 0.046), (759, 645, 50.4, 80.5, -0.02, 0.035), (744, 533, 48.7, 19.8, 0.05, 0.937)],
        'embed': [(710, 591, 31.1, 38.3, -0.31, 0.113), (668, 510, 33.0, 4.0, 0.0, 0.85)],
        'buffer': [(781, 709, 33.4, 10.1, 0.41, 0.612), (705, 810, 21.4, 11.6, 0.34, 0.368), (735, 615, 25.9, 40.3, 0.37, 0.601), (770, 607, 24.3, 44.4, -0.36, 0.282), (749, 750, 35.9, 35.5, -0.8, 0.138)],
        'patch': [(743, 606, 41.6, 75.7, -0.59, 0.038), (827, 689, 16.8, 20.8, 0.4, 0.275), (646, 675, 17.1, 11.3, -0.08, 0.908), (719, 703, 13.7, 15.5, -0.07, 0.317)],
        'metal': [(769, 762, 35.2, 30.1, 0.45, 0.992), (837, 765, 19.0, 30.6, 0.19, 1.307), (784, 816, 43.4, 11.8, 0.02, 1.165), (649, 558, 25.7, 27.7, 0.14, 1.415), (640, 719, 25.4, 44.7, 0.15, 0.306), (645, 789, 24.7, 21.3, 0.22, 1.393), (731, 693, 48.0, 48.5, 0.39, 0.325), (724, 574, 57.2, 36.2, -0.52, 0.202)],
    },
    'lower': {
        'update': [(762, 1054, 17.6, 34.5, 0.17, 0.323), (769, 1040, 15.6, 23.0, 0.19, 0.481), (736, 1071, 20.4, 27.3, 0.59, 0.527)],
        'scaling': [(693, 1014, 25.1, 21.8, 0.32, 0.29)],
        'index': [(735, 994, 37.5, 28.4, -0.68, 0.178), (759, 948, 28.2, 57.4, 0.63, 0.086)],
        'buffer': [(763, 901, 14.0, 31.1, 0.47, 0.488), (729, 1023, 31.6, 34.0, -0.62, 0.62), (733, 903, 9.8, 35.3, 0.08, 0.616), (762, 1112, 15.6, 26.2, -0.27, 0.706), (795, 1044, 6.9, 31.7, -0.02, 0.538)],
        'patch': [(707, 978, 16.9, 39.7, -0.69, 0.473), (764, 948, 16.0, 21.0, 0.2, 0.455), (780, 1016, 11.2, 43.3, 0.13, 0.333), (737, 982, 28.9, 30.4, -0.8, 0.236)],
        'metal': [(789, 918, 9.6, 48.7, 0.22, 0.994), (787, 1113, 11.4, 29.7, 0.16, 0.866), (723, 936, 25.5, 42.1, 0.34, 0.575), (717, 1140, 31.8, 12.0, 0.15, 1.176), (735, 869, 33.9, 20.4, 0.01, 0.912), (682, 932, 11.4, 52.5, -0.09, 1.218), (707, 1093, 25.5, 27.8, -0.06, 1.133)],
    },
}


# Local clusters at boundaries between the FPGA subsystems.
PLACEMENT_HOTSPOTS = [
    ('embed',290,568,43,46,.75), ('embed',417,828,12,22,.98),
    ('conv',375,885,16,23,.88), ('ssm',382,946,20,28,.82),
    ('ssm',471,849,25,24,.47), ('ssm',490,1092,22,15,.75),
    ('patch',464,1060,98,5,.74), ('metal',405,1088,31,19,.41),
    ('conv',247,780,4,7,.16), ('logic',380,824,28,16,.58),
]

def module_at(kind,x,y,r):
    """Sample a function from overlapping elliptical placement densities."""
    weights=[]
    for module,ellipses in MODULE_CLUSTERS[kind].items():
        density=0
        for cx,cy,sx,sy,correlation,peak in ellipses:
            u,v=(x-cx)/sx,(y-cy)/sy
            density+=peak*exp(-.5*(u*u+v*v-2*correlation*u*v)/(1-correlation**2))
        if kind=='main':
            for material,cx,cy,sx,sy,boost in PLACEMENT_HOTSPOTS:
                if module==material:
                    density+=boost*exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
        weights.append(density**(1.68 if kind=='main' else 1.20))
    return r.choices(list(MODULE_CLUSTERS[kind]),weights)[0]

def site_array(parent,name,bounds,kind,seed):
    """Lay out vertical site columns, then assign contiguous runs to modules."""
    g=group(parent,name)
    g.set('shape-rendering','crispEdges')
    x0,y0,w,h=bounds
    r=random.Random(seed)
    x=x0
    while x<x0+w-.1:
        pitch=min(r.choice([1.8,2.35,3.1,3.6,4.3]),x0+w-x)
        if kind=='main':
            start=y0+max(0,x-(x0+w-14))*.9+r.choice([0,0,0,2.2])
            stop=y0+h if x>=368 else 871+r.uniform(-3,3)
            if x<252: start+=r.choice([0,0,8,14,30])
            if 368<=x<373: start+=r.uniform(0,4)
            rail=r.choices(['logic','dark','embed'],[.65,.30,.05])[0]
        else:
            start=y0+(max(0,x-836)*.29 if kind=='upper' else 0)
            stop=y0+h-(12 if kind=='upper' and x<712 else 0)
            rail=r.choices(['metal','groove','light','dark'],[.48,.28,.21,.03])[0]
        rect(g,round(x,2),round(start,2),round(pitch+.05,2),round(stop-start,2),rail)
        if kind!='main':
            line(g,x+.3,start,x+.3,stop,'groove',.57)
        y=start
        while y<stop:
            run=min(r.choice([2.5,3.2,3.6,4.5,5.4,7.3,11]),stop-y)
            paint=module_at(kind,x,y+run/2,r)
            if paint=='metal':
                paint=rail if kind!='main' else r.choice(['metal','groove','light'])
                if kind=='main' and y>1020: run=min(2.4*run,stop-y)
            if kind!='main' and paint==rail:
                paint='url(#metal-column)' if rail!='dark' else 'groove'
            if paint:
                rect(g,round(x,2),round(y,2),round(pitch+.09,2),round(run+.1,2),paint)
            y+=run
        if kind=='main':
            for i in range(r.randint(0,2)):
                at=r.uniform(start,stop)
                line(g,x,at,x,min(stop,at+r.uniform(8,67)),'dark',r.choice([.5,.8,1.1]))
        else:
            # Repeated memory and interconnect columns remain visible through
            # the colored logic placements, especially at the device edges.
            for _ in range(r.randint(2,6)):
                at=r.uniform(start,stop)
                line(g,x+.35,at,x+.35,min(stop,at+r.uniform(3,39)),
                     'groove' if r.random()<.72 else 'dark',r.choice([.52,.68,.84]))
            if x<x0+5 or x>x0+w-5:
                for _ in range(16):
                    at=r.uniform(start,stop)
                    rect(g,x,at,pitch,min(stop-at,r.uniform(2,10)),'ink')
        x+=pitch

LABELS=[
    ('Patch Embedding','embed_label',558.2,157,553.5,279,587.7),
    ('Linear Engine','logic_label',651.1,122,646.5,289.8,694.3),
    ('Causal Conv1D','conv',750.1,135,745.5,397.4,812.4),
    ('Norm & Residual','norm',806.3,154,801.5,279,827.7),
    ('Selective SSM','ssm_label',940.9,125,935.9,385.4,969.4),
    ('Patch Operations','patch_label',994.9,155,989.5,378.7,1016.4),
    ('Layer Smoothing','smooth_label',1055,152,1050.7,385.4,1047.8)
]
LEGENDS=[
    ('Dynamic Activation|Quantization','activation',502.2,40.2),
    ('LUT Pre-computation','embed_label',556.1,24.1),
    ('LUT Indexing and|Summation Engine','index',594.0,39.9),
    ('Weight Scaling and|Accumulation','scaling',647.6,40),
    ('De-quantization and|Post-Processing','update',701.2,39.9),
    ('Weight/Bias/Scale|Local Buffer','buffer',754.8,39.9),
    ('Streaming FIFOs','patch_label',808.4,24.1),
    ('State-Space Update','update',913.2,24.1),('State Projection','index',958.2,24.1),
    ('Fused Output Pipeline','scaling',1003.2,24.1),('A/D Local Buffer','buffer',1048.2,24.1),
    ('Streaming FIFOs','patch_label',1093.2,24.1)
]

def annotations(panel):
    g=group(panel,'module-labels')
    ends=[186.5,168.8,175.4,185.3,170.2,185.8,184.2]
    for (label,paint,y,width,ly,tx,ty),end in zip(LABELS,ends):
        text(g,end-width,y,label,19.8,'annotation',paint,True,length=width)
        line(g,187.6,ly,tx,ty,'paper',2.05)
    for label,y,width in [('ARM Processor',1108,138),('(PS)',1129,35)]:
        text(g,108.4,y,label,19.8,'annotation','ps',True,'middle',width)
    line(g,187.6,1113.7,317.1,1113.7,'paper',2.05)
    zones=group(panel,'detail-windows')
    for x,y,w,h in [(231.54,497.63,320.45,371.08),(353.95,883.9,198.04,170.95)]:
        rect(zones,x,y,w,h,'none',stroke='white',stroke_width=3.07,stroke_dasharray='9.21 3.07')
    for xy in [(552,498,599,502.4),(552.2,868.7,601,819.1),
               (552.2,884.3,665.3,839.4),(552.2,1055,665.3,1157.4)]:
        line(zones,*xy,'paper',2.05)
    g=group(panel,'detail-legends')
    for label,paint,y,h in LEGENDS:
        x=870.52 if y<900 else 820.48
        rect(g,x,y,154.86,h,'none',stroke='white',stroke_width=1.36)
        for i,word in enumerate(label.split('|')):
            text(g,x+77.43,y+15.65+15.48*i,word,15.04,'annotation',paint,True,'middle')

def build():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    node(svg,'title').text='ViM-Q post-route utilization and physical floorplan'
    defs=node(svg,'defs')
    gradient=node(defs,'linearGradient',id='metal-column')
    for stop,tone in [(0,'groove'),('.18','metal'),('.68','metal'),(1,'light')]:
        node(gradient,'stop',offset=stop,stop_color=color(tone))
    rect(svg,0,0,w,h,'paper')
    table(svg)
    panel=group(svg,'physical-floorplan')
    rect(panel,*LAYOUT['panel'],'ink')
    die_grid(panel)
    site_array(panel,'accelerator-placement',(241.6,502,304.7,655),'main',167)
    # Major vertical routing channels in the central logic fabric.
    channels=group(panel,'vertical-routing-channels')
    for x,spans in [(391.4,[(503,534),(626,654)]),(426.2,[(503,518),(585,612)]),
                    (452.3,[(503,575),(647,674)]),(472.2,[(503,534)]),
                    (479.1,[(503,623),(657,729)]),(497.4,[(503,682),(702,791)]),
                    (506.3,[(503,715),(795,864)]),(512.9,[(503,529),(740,901)]),
                    (538.0,[(515,715),(757,869)])]:
        for top,bottom in spans:
            line(channels,x,top,x,bottom,'dark',.84)
    site_array(panel,'linear-engine-detail',(604.3,501.7,261.4,332),'upper',133)
    site_array(panel,'selective-ssm-detail',(665.2,839.1,137.8,318.9),'lower',161)
    annotations(panel)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    build()
