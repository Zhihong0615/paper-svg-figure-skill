"""Editable reconstruction of TeLLMe Figure 4. Run with Python 3."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'white':'#ffffff', 'ink':'#000000', 'port':'#d9e7fb', 'aqua':'#b0e3e6',
    'yellow':'#fff1cc', 'pink':'#f7cdcc', 'green':'#d5e7d4', 'cream':'#f9f6ec',
    'steel':'#b9c7d3', 'gray':'#ededed', 'frame':'#36383c', 'busline':'#666666',
    'signal':'#6b8ebe', 'red':'#b8534f', 'gold':'#d5b556', 'tiles':'#fad9d5',
    'tileline':'#ae4032', 'access':'#c7ffb6', 'before':'#ecf4f9', 'after':'#f9f0f5',
    'peach':'#ffdfc2','blue':'#b0ddf0','violet':'#e1d5e7',
}
FONTS = {'sans':'Liberation Sans', 'serif':'Liberation Serif', 'math':'DejaVu Serif'}
LAYOUT = {'width':1104, 'height':1227, 'port_panel':(25.5,80.45,101,672.7),
          'lookup_panel':(735.8,70.6,267.15,682.55),'fuse_panel':(282.0,236.0,372.8,364.5),
          'stream_origins':(30.7,310.8),'cell_pitch':32.0}
STAGES = [
    ('LOAD',601.7,871.47,139.1,'aqua','#00868a'),
    ('QUANT',631.7,912.8,125.8,'yellow','gold'),
    ('TLMM',665.6,954.46,168.9,'blue','#007fbc'),
    ('DEQUANT',773,995.86,110.6,'green','#78ae58'),
    ('ELEMENTWISE',810.3,1037.35,148.3,'violet','#996eaf'),
    ('WRITE BACK',861.6,1078.8,147.5,'steel','#314f67')]
ROOT = ET.Element('svg', xmlns='http://www.w3.org/2000/svg',
                  width=str(LAYOUT['width']), height=str(LAYOUT['height']), viewBox='0 0 1104 1227')

def color(value):
    return PALETTE.get(value,value)

def node(g,tag,**attrs):
    return ET.SubElement(g,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(g,name):
    return node(g,'g',id=name)

def rect(g,x,y,w,h,fill,stroke='ink',sw=1.7,r=0):
    return node(g,'rect',x=x,y=y,width=w,height=h,rx=r,fill=color(fill),stroke=color(stroke),stroke_width=sw)

def path(g,d,fill='none',stroke='ink',sw=1.7,**attrs):
    return node(g,'path',d=d,fill=color(fill),stroke=color(stroke),stroke_width=sw,**attrs)

def wire(g,d):
    return path(g,d,marker_end='url(#arrowhead)')

def label(g,x,y,value,size,weight='bold',family='sans',angle=0,italic=False):
    e=node(g,'text',x=x,y=y,font_family=FONTS[family],font_size=size,font_weight=weight)
    if angle: e.set('transform',f'rotate({angle} {x} {y})')
    if italic: e.set('font-style','italic')
    e.text=value
    return e

def definitions():
    defs=node(ROOT,'defs')
    for name,first,last in [('bus-fill','#f5f5f5','#b3b3b3'),('quant-fill','#f1e3bd','#ffd966'),
                            ('dequant-fill','#d5e7d4','#99d178')]:
        grad=node(defs,'linearGradient',id=name,x1='0%',y1='0%',x2='0%',y2='100%')
        for offset,c in [(0,first),(1,last)]: node(grad,'stop',offset=offset,stop_color=c)
    marker=node(defs,'marker',id='arrowhead',markerUnits='userSpaceOnUse',markerWidth=12,
                markerHeight=12,refX=10,refY=5,orient='auto',viewBox='0 0 12 12')
    path(marker,'M0 0 L11 5 L0 10 L3 5Z','ink','none')

def operator(g,x,y,r=21.5,kind='times'):
    neg=kind=='minus'
    node(g,'circle',cx=x,cy=y,r=r,fill=color('ink' if neg else 'white'),stroke='black',stroke_width=1.7)
    sym=node(g,'g',transform=f'translate({x} {y+(2.8 if r<16 else 0)}) rotate({45 if kind=="times" else 0})')
    extent=r*(.65 if kind=='times' else .60)
    thickness=extent*(.92 if kind=='plus' and r<16 else .66 if not neg else .59)
    paint='white' if neg else 'ink'
    rect(sym,-extent,-thickness/2,2*extent,thickness,paint,'none')
    if not neg: rect(sym,-thickness/2,-extent,thickness,2*extent,paint,'none')

def bus_arrow(g,x,y,length,angle=0,fill='port',line='signal',head=17,shaft=4):
    arrow=node(g,'g',transform=f'translate({x} {y}) rotate({angle})')
    neck=length-head
    path(arrow,f'M0 {-shaft} H{neck} V-13 L{length} 0 L{neck} 13 V{shaft} H0Z',fill,line)

def buses(g):
    for x,y,w in [(125,108,214),(461,108.7,278),(126,375.8,160),(126,670.7,296),(453.6,671,293)]:
        rect(g,x,y,w,51.9,'url(#bus-fill)','busline')
    for x in (376.3,453.6): rect(g,x,599,45.7,124,'url(#bus-fill)','busline')
    # Flush junctions where the horizontal and vertical channels meet.
    rect(g,370,671.5,51.2,50.3,'url(#bus-fill)','none')
    rect(g,454.5,672,55,50,'url(#bus-fill)','none')
    for x,y,w,h,fill,line in [(143.3,116,37.3,37.4,'port','signal'),(473.3,116,37.3,37.4,'pink','red'),
            (238,383,37.3,37.3,'port','signal'),(143.3,678,37.3,37.3,'port','signal'),
            (378,649.6,42.7,42.5,'port','signal'),(454,649.2,43.7,43.7,'port','signal'),
            (687.1,678.1,36.3,36.4,'peach','gold')]:
        rect(g,x,y,w,h,fill,line)
    for args in [(209.1,133.8,86),(562.8,133.8,117,0,'pink','red',23.2),(217.4,401.7,86,180),
                 (199.4,696.6,169.5,0,'port','signal',18.9,4.8),(399.3,646.2,43,-90,'port','signal',8.8),(476.4,645.5,41.5,-90,'port','signal',8.7),
                 (668.5,697,71,180,'peach','gold',13.4)]: bus_arrow(g,*args)

def ports_quant(g):
    rect(g,*LAYOUT['port_panel'],'port',r=15)
    for box in [(32,118.7,88,88),(32,365.5,85.4,85.4),(33.3,653.9,85.4,85.5)]: rect(g,*box,'aqua')
    rect(g,335,78.6,129.2,117.6,'url(#quant-fill)',r=18)
    rect(g,404.7,106.2,51.7,77.5,'steel','frame')
    operator(g,369.4,144.9)
    rect(g,517.5,647.8,68.6,105.5,'url(#dequant-fill)',r=10)
    operator(g,552.9,722.5)

def fuse(g):
    rect(g,484.2,212.8,4.8,12.2,'gray','none')
    rect(g,*LAYOUT['fuse_panel'],'pink',r=22)
    rect(g,289.9,264.9,48,288.6,'cream','frame')
    rect(g,345.6,253.8,302.8,292,'steel','#355166',1,9)
    rect(g,351.1,259.6,290.4,105.1,'gray','frame')
    for y in [269.2,320.9]:
        for x in [362,422.3,478.2,543.1,594.5]: rect(g,x,y,35.3,35.3,'white',sw=2.55)
        wire(g,f'M414.3 {y+17.2} h-16')
        for x in (460.8,580.3):
            label(g,x,y+24.4,'×',22,'normal','serif')
    for box in [(352.9,375.3,85.9,161),(445.7,373.3,129.8,163),(582.7,373.8,59.3,162.5)]:
        rect(g,*box,'gray','frame')
    path(g,'M349 587.6 L378.7 554.9 H608.5 L638.3 587.6Z','cream','frame')
    for d in ['M463.3 555 V549.7 H395.9 V537.2','M510.7 554 V537.2',
              'M566.2 554 V549 H612.6 V537.2','M516.3 456.7 V432','M612.6 457.4 V440.5']: wire(g,d)
    path(g,'M468.9 474 V456.9 H554.9 V529.3 H510.8 V536.3')
    path(g,'M597.8 535 V457.5 H628.4 V535')
    rect(g,451.7,474.1,34.4,51.6,'white')
    operator(g,516.2,409.3)
    operator(g,612.4,418.5,kind='plus')

def lookup(g):
    rect(g,*LAYOUT['lookup_panel'],'yellow',r=34)
    rect(g,735.1,671.1,11.7,52,'url(#bus-fill)','busline')
    rect(g,733.5,672,3,50.1,'url(#bus-fill)','none')
    for x in (757.3,830.5,899.5):
        for dx,y in [(38.7,91.9),(21.5,109),(0,126.4)]:
            rect(g,x+dx,y,34.5,34.5,'tiles','tileline',1.6)
    path(g,'M753.6 98 V93 Q753.6 88.3 762 88.3 H864 Q869 88.3 869 85 Q869 88.3 874 88.3 H975 Q983.2 88.3 983.2 93 V98',sw=2.7)
    path(g,'M985.5 113.4 Q995 120 988 126 L977 137 Q972 142 976.8 147.8 Q972.5 141.8 967.7 146.2 L954.8 158.6 Q949.4 165.1 942.8 155.7',sw=2.7)
    for y,xs in [(184.0,[768,841.3,914.4]),(230.6,[804.7,877.8]),(277.2,[841.3])]:
        for x in xs:
            operator(g,x,y,15.1,'plus')
            operator(g,x+30.6,y,15.1,'minus')
    path(g,'M850.9 296.1 H862.3 V306 H869.8 L856.4 322.7 L843.4 306 H850.9Z','#a5a5a5','busline')
    path(g,'M749.4 344.7 Q745 337.6 752.8 334.6 L775 327.1 Q784 324.4 781.8 317.5 Q784.1 324.2 791.3 321.8 L813.2 313.1 Q820.9 309.7 822.5 318.4',sw=2.7)
    for x,y in [(770.5,354.2),(797.3,339.5),(819.1,328.3)]: rect(g,x,y,144.4,172.4,'green')
    for x in (855.2,891.3,927.5): path(g,f'M{x} 328.3 V500.8')
    for sy,ex,ey in [(428,770,355),(426,797,340),(425,819,333),(442,819,414.5),
                      (442,796,436),(442,770,450),(454,819,500),(454,797,511),(455,770.5,526.1)]:
        wire(g,f'M730 {sy} L{ex} {ey}')
    rect(g,659.7,413.8,70.6,56.1,'access')
    for d in ['M775.4 526.5 V580','M913.1 672 V546.3 H850.9 V580','M818.5 640.3 V671.4',
              'M757.1 696.5 H724.5']: wire(g,d)
    rect(g,757.1,580.9,125.2,59.4,'gray','frame')
    rect(g,757.1,672.5,220.4,48.1,'cream','frame')
    for x,y,value,size in [(863.7,82.9,'G',13),(978,161,'T',21),(767.2,313.7,'T',21),
                          (823.5,410.6,'N',20),(790,563.1,'T × Q',21),(915,545.6,'Q',21)]:
        label(g,x,y,value,size,'normal','serif',italic=True)
    label(g,838.8,413.3,'TL',13.5,'normal','serif')
    label(g,825,430.0,'· · · ·',15,'normal','serif')
    label(g,483.8,184,'T × G',21,'normal','serif',italic=True)

def rope(g):
    for y,fill in [(848.4,'before'),(992.3,'after')]:
        rect(g,21.1,y,554.5,136 if fill=='before' else 128.1,fill,'frame',.8,16)
    for row,y in enumerate([922.5,1055.5]):
        for stream,x in enumerate(LAYOUT['stream_origins']):
            for i in range(8):
                pink=bool(i%2 if row else stream)
                px=x+i*LAYOUT['cell_pitch']
                rect(g,px,y,32,32,'pink' if pink else 'yellow','red' if pink else 'gold',1.4)
                number=1+(stream*4+i//2 if row else i)
                label(g,px+2.6,y+23.9,f'P{number}',22.4)
    path(g,'M46.7 923.5 V896.7 H326.7 V923.5')
    path(g,'M46.7 1056.4 V1039.9 H86.6 V1056.4')

def schedule(g):
    for name,x,y,w,fill,stroke in STAGES:
        stage=group(g,name.lower().replace(' ','-'))
        rect(stage,x,y,w,41.5,fill,stroke,1.4)
        title=label(stage,x+w/2,y+28.2,name,18.78)
        title.set('text-anchor','middle')

# Baseline positions and type sizes in the reference coordinate system.
LABELS = {
    'lookup': [
        (891.46, 271.4, 'Precompute', 18.1),
        (925.14, 293.81, 'Tree', 18.1),
        (808.68, 703.16, 'Output Buffer', 18.1),
        (798.53, 605.77, 'INT32', 15.51),
        (759.19, 624.73, 'ACCUMULATOR', 15.51),
        (924.06, 638.52, 'Accum', 17.24),
        (915.96, 659.2, '& Output', 17.24),
        (937.29, 542.86, 'Reads', 16.37),
        (664.59, 436.86, 'WBMU', 18.96),
        (664.57, 460.13, 'Access', 18.96, 'normal'),
        (657.45, 294.67, 'TL-table', 19.82),
        (660.21, 318.8, 'Lookup', 19.82),
        (938.88, 372.23, 'a', 20.68),
        (938.59, 396.36, '+', 20.68),
        (938.31, 421.35, 'b', 20.68),
        (938.59, 446.34, '+', 20.68),
        (938.88, 471.34, 'c', 20.68),
        (896.65, 372.23, '-a', 20.68),
        (899.8, 396.36, '+', 20.68),
        (896.08, 421.35, '-b', 20.68),
        (899.8, 446.34, '+', 20.68),
        (896.65, 471.34, '-c', 20.68),
        (868.21, 372.23, 'a', 20.68),
        (870.51, 396.36, '-', 20.68),
        (867.64, 421.35, 'b', 20.68),
        (867.93, 446.34, '+', 20.68),
        (868.21, 471.34, 'c', 20.68),
    ],
    'ports': [
        (50.89, 148.17, 'Input', 18.1),
        (36.79, 169.71, 'Address', 18.1),
        (49.86, 191.26, 'Port 1', 18.1),
        (51.32, 681.61, 'Input', 18.1),
        (37.22, 703.16, 'Address', 18.1),
        (50.29, 724.7, 'Port 2', 18.1),
        (44.57, 393.78, 'Output', 18.1),
        (35.5, 415.32, 'Address', 18.1),
        (48.57, 436.86, 'Port 3', 18.1),
        (407.19, 141.27, 'Stream', 13.79),
        (408.72, 158.51, 'Resize', 13.79),
        (352.58, 99.04, 'INT8 Quant', 18.1),
        (532.68, 666.96, 'FP16', 15.51),
        (522.35, 685.92, 'Dequant', 15.51),
    ],
    'fuse': [
        (455.6, 578.2, 'ARBITER', 17.24),
        (463.87, 480.97, 'SILU', 16.37, 'bold', 'sans', 90),
        (356.07, 462.72, 'BYPASS', 19.82),
        (306.95, 350.25, 'Output Buffer', 18.1, 'bold', 'sans', 90),
        (425.6, 291.22, 'COS', 12.93),
        (480.38, 290.36, 'EVEN', 11.2),
        (428.83, 342.93, 'SIN', 12.93),
        (480.38, 342.07, 'EVEN', 11.2),
        (597.61, 342.93, 'ODD', 12.93),
        (546.25, 342.93, 'COS', 12.93),
        (364.93, 291.22, 'ODD', 12.93),
        (364.04, 342.07, 'EVEN', 11.2),
        (549.48, 291.22, 'SIN', 12.93),
        (597.61, 291.22, 'ODD', 12.93),
        (523.94, 294.67, '-', 21.54),
        (521.23, 346.38, '+', 21.54),
    ],
    'bus': [
        (145.64, 130.93, 'FP16', 13.79),
        (150.23, 148.17, 'Vec', 13.79),
        (143.99, 183.5, '16 FP16 Value', 18.1),
        (477.24, 130.93, 'INT8', 13.79),
        (480.28, 148.17, 'Vec', 13.79),
        (544.66, 184.36, 'INT8 Value', 18.1),
        (239.58, 398.08, 'FP16', 13.79),
        (244.17, 415.32, 'Vec', 13.79),
        (687.44, 693.68, 'INT32', 12.93),
        (693.89, 709.19, 'Vec', 12.93),
        (460.36, 668.68, 'FP16', 12.93),
        (464.65, 684.2, 'Vec', 12.93),
        (143.12, 454.1, '16 FP16 Value', 18.1),
        (146.67, 693.68, 'FP16', 12.93),
        (150.96, 709.19, 'Vec', 12.93),
        (135.37, 661.79, '16 FP16 Value', 18.1),
        (594.27, 662.65, '16 INT32 Value', 18.1),
        (383.66, 668.68, 'FP16', 12.93),
        (387.95, 684.2, 'Vec', 12.93),
    ],
    'captions': [
        (253.72, 829.54, '(a) Detailed Design of TLMM-FUSE Unit', 29.06, 'bold', 'serif'),
        (37.79, 1199.83, '(b) Mem. Dependency of Different RoPE', 29.06, 'bold', 'serif'),
        (640.39, 1199.83, '(c) Dataflow Overlapping', 29.06, 'bold', 'serif'),
    ],
    'rope': [
        (155.94, 1012.67, 'After Weight Reordering: Standard', 16.0, 'normal'),
        (406.73, 1012.67, 'RoPE', 20.0, 'normal'),
        (23.48, 1028.68, 'Consecutive pair, within a single vector', 15.2),
        (93.97, 971.86, 'Stream Vector 0', 15.2),
        (32.25, 894.25, 'Memory dependency between 2 vectors', 16.0),
        (386.04, 971.86, 'Stream Vector 1', 15.2),
        (96.37, 1103.89, 'Stream Vector 0', 15.2),
        (392.44, 1103.89, 'Stream Vector 1', 15.2),
        (151.87, 871.84, 'Before Weight Reordering:', 16.0, 'normal'),
        (345.5, 871.84, 'Llama RoPE', 20.0, 'normal'),
    ],
}

CAPTION_POSITIONS = ['253.72 262.52 277.22 286.38 293.64 314.97 329.18 339.58 354.28 363.64 373.08 387.5 403.8 411.06 432.39 446.6 459.01 468.36 483.5 501.4 508.67 524.68 536.04 543.3 562.25 579.02 605.14 631.26 641.66 658.92 680.19 694.84 712.53 719.8 741.07 758.97 768.33', '37.79 47.29 63.04 72.2 79.46 105.58 119.79 146.09 153.18 160.44 181.77 195.98 213.07 227.28 245.18 261.48 275.69 293.58 306.84 323.05 330.31 346.32 357.69 364.95 386.28 395.63 407.64 416.44 430.65 442.85 457.06 474.96 485.36 492.63 513.43 529.44 547.29', '640.39 649.05 662.3 671.45 678.72 700.05 714.75 725.15 739.86 750.8100000000001 759.61 775.42 798.0 805.26 826.77 841.91 856.11 868.55 877.99 892.7 909.58 926.46 935.82 953.72']

def crop_margins():
    """The reference crop retains the bottom edge of the running page title."""
    clip=node(ROOT.find('defs'),'clipPath',id='page-title-edge')
    rect(clip,20,20,1064,8,'white','none')
    margin=group(ROOT,'page-title-fragment')
    margin.set('clip-path','url(#page-title-edge)')
    title=label(margin,15.38,21,'TeLLMe v2: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Tab',29.06,'normal','serif')
    title.set('x','15.4 29.2 42.4 57.4 72.3 98.1 111.2 118.5 131.9 145.4 151.8 160.3 178.6 194.3 201.5 217.2 234.4 234.4 241.9 254.4 261.9 275.1 290.8 300.6 307.9 323.5 339.2 354.6 364.3 374.1 388.7 398.4 414.0 429.6 445.0 452.3 466.2 479.3 489.6 505.3 519.3 530.0 544.7 552.0 567.0 581.9 607.7 614.9 631.2 641.3 654.4 663.6 671.1 678.4 685.8 693.0 707.0 722.7 738.1 745.3 766.0 779.3 791.8 806.5 821.9 835.1 842.3 860.3 872.7 885.2 898.4 905.7 918.9 929.2 943.1 953.0 967.6 977.9 985.1 1006.1 1013.7 1023.5 1039.5 1046.8 1061.0 1075.0')
    path(margin,'M452.4 27 H479.4 M552.1 27 H607.6',sw=1.4)


def main():
    definitions()
    rect(ROOT,0,0,LAYOUT['width'],LAYOUT['height'],'white','none')
    crop_margins()
    for name,draw in [('bus',buses),('ports',ports_quant),('fuse',fuse),('lookup',lookup),
                      ('rope',rope),('schedule',schedule)]:
        component=group(ROOT,name)
        draw(component)
        text_group=group(component,name+'-labels')
        for spec in LABELS.get(name,()):
            label(text_group,*spec)
    captions=group(ROOT,'captions')
    for spec,positions in zip(LABELS['captions'],CAPTION_POSITIONS):
        label(captions,*spec).set('x',positions)
    ET.indent(ROOT,space='  ')
    ET.ElementTree(ROOT).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
