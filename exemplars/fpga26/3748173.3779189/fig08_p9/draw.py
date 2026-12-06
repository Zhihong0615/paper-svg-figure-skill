"""Editable reconstruction of Figure 8. All distances are reference-image pixels."""
from pathlib import Path
from xml.etree import ElementTree as ET
import random

PALETTE = dict(white='#ffffff', ink='#100f10', mask='#34725b', mask_dark='#29574c',
               mask_light='#55897c', module='#5ba061', module_dark='#4a744f',
               socket='#6a6d7c', ceramic='#928978', chrome='#c3bba6',
               shell='#e4dcc9', lid='#cbc7bb', ic='#44454a', ic_dark='#3a3a3a',
               ram_label='#eaeefa', ssd_label='#f7fafe', silk='#c1d1ce',
               pad='#d8ba3f', gold='#f2ce88', hole='#adb297', trace='#42725c')
FONTS = dict(serif='Liberation Serif', sans='Liberation Sans', mono='Liberation Mono')
LAYOUT = dict(width=1038, height=444, table_left=582.5, table_right=1015.1,
              label_x=602, price_x=947.5, notes_x=583.3)
ROWS = [
    ('XCZU3EG-SFVC784-2I', '45', 76.3, 244, '1'),
    ('XCZU2CG-SFVC784-2I', '55', 106.9, 246, '1'),
    ('8GB DDR4 Components', '20', 135.6, 257, ''),
    ('16GB DDR4 SODIMM', '33', 164.4, 234, ''),
    ('128GB SSD', '17', 192.9, 119, ''),
    ('Others', '10', 221.3, 71, ''),
    ('PCB/SMT', '25', 252.6, 106, '2'),
]
NOTES = [
    '[1] The price reflects the actual purchase cost',
    'from our supplier not the public online prices',
    'from Mouser or Digi-Key. [2] Single-run PCB',
    'prototyping is expensive, this cost is an estimated',
    'average assuming a production batch of 100 pcs.',
]
# Measured type origins preserve the printing and justification of the source.
PRINT_LAYOUT = {('Components', 44): ('Nimbus Roman', 24.5, [602.125, 621.75, 636.375, 659.25, 674.75, 689.0, 704.375, 717.5, 733.125, 742.875],
                      0.125, 1.02, 0.05),
 ('Price ($)', 44): ('Nimbus Roman', 24.5, [899.375, 915.25, 927.0, 934.875, 947.0, 949.0, 965.25, 974.0, 986.875], 0.125, 1,
                     0.2),
 ('XCZU3EG-SFVC784-2I', 76): ('Nimbus Roman', 24.867,
                              [602.0, 618.875, 636.125, 650.875, 668.5, 680.625, 695.0, 713.5, 720.875, 733.875, 746.25, 763.375,
                               779.25, 791.75, 804.0, 816.5, 824.625, 836.625],
                              0.125, 1.0, 0.0),
 ('1', 67): ('Liberation Serif', 18.5, [844.75], -0.25, 1, 0.05),
 ('45', 76): ('Nimbus Roman', 23.5, [935.375, 947.0], 0.0, 1.0, 0.15),
 ('XCZU2CG-SFVC784-2I', 107): ('Nimbus Roman', 24.5,
                               [602.125, 619.0, 636.25, 651.0, 668.625, 680.5, 697.375, 715.75, 723.25, 736.375, 748.75, 765.375,
                                781.75, 794.0, 806.125, 818.5, 827.125, 838.75],
                               -0.125, 1.0, 0.0),
 ('1', 98): ('Liberation Serif', 18.5, [847.0], -0.25, 1.0, 0.1),
 ('55', 107): ('Nimbus Roman', 23.5, [935.0, 946.75], 0.0, 1.02, 0.1),
 ('8GB DDR4 Components', 136): ('Nimbus Roman', 25.117,
                                [602.25, 614.625, 631.875, 634.0, 653.875, 672.125, 690.125, 705.5, 707.0, 723.875, 741.0, 754.25,
                                 774.625, 788.125, 801.75, 815.5, 827.25, 841.125, 849.0],
                                -0.25, 1.0, 0.0),
 ('20', 136): ('Liberation Serif', 23.5, [935.375, 946.875], -0.375, 1.0, 0.1),
 ('16GB DDR4 SODIMM', 164): ('Nimbus Roman', 24.867,
                             [602.625, 614.75, 626.875, 644.125, 646.0, 666.125, 684.25, 702.25, 717.5, 720.0, 735.625, 748.75,
                              766.875, 784.625, 792.75, 814.5],
                             0.25, 1.0, 0.0),
 ('33', 164): ('Nimbus Roman', 23.5, [935.25, 947.0], 0.25, 1.02, 0.25),
 ('128GB SSD', 192): ('Nimbus Roman', 24.352, [602.625, 614.5, 626.625, 638.625, 656.125, 658.0, 677.625, 690.0, 703.5], 0.375,
                      1.02, 0.0),
 ('17', 193): ('Liberation Serif', 24.0, [935.125, 946.75], -0.25, 1.02, 0.05),
 ('Others', 221): ('Nimbus Roman', 24.5, [602.5, 621.125, 629.75, 643.375, 655.0, 664.25], 0.125, 1.04, 0.1),
 ('10', 221): ('Liberation Serif', 23.0, [935.25, 947.0], 0.125, 1.02, 0.05),
 ('PCB/SMT', 252): ('Nimbus Roman', 25.25, [602.375, 616.625, 632.875, 649.125, 656.25, 669.375, 691.25], 0.125, 1.0, 0),
 ('2', 242): ('Liberation Serif', 19.277, [707.0], 0.375, 1.0, 0.05),
 ('25', 252): ('Liberation Serif', 23.75, [935.5, 947.125], 0.0, 0.95, 0.15),
 ('Total', 282): ('Nimbus Roman', 25.125, [602.875, 618.75, 632.5, 641.75, 655.375], -0.125, 1.0, 0.0),
 ('150/160', 282): ('Liberation Serif', 24.133, [904.125, 917.0, 929.875, 942.875, 952.0, 964.75, 978.0], 0.0, 1.05, 0.0),
 ('[1] The price reflects the actual purchase cost', 318): ('Nimbus Roman', 21.825,
                                                            [583.75, 591.625, 602.5, 604.0, 617.75, 631.75, 643.75, 646.0, 661.25,
                                                             673.375, 681.125, 687.625, 697.25, 699.0, 715.125, 723.25, 732.75,
                                                             739.125, 745.375, 755.375, 765.25, 772.125, 774.0, 788.75, 796.0,
                                                             808.0, 810.0, 825.375, 835.75, 845.75, 852.75, 864.25, 874.625,
                                                             877.0, 888.5, 900.25, 912.25, 920.25, 930.25, 941.875, 952.125,
                                                             961.125, 963.0, 978.875, 988.0, 999.625, 1008.75],
                                                            -0.25, 1.04, 0.0),
 ('from our supplier not the public online prices', 343): ('Nimbus Roman', 22.163,
                                                           [583.375, 591.0, 598.75, 610.25, 612.0, 635.5, 647.25, 659.25, 661.0,
                                                            674.875, 683.75, 695.375, 707.125, 718.5, 724.75, 731.0, 741.25,
                                                            743.0, 757.125, 768.75, 780.5, 783.0, 795.0, 802.25, 814.25, 816.0,
                                                            831.75, 843.875, 855.125, 866.0, 872.25, 878.375, 881.0, 895.375,
                                                            907.125, 919.0, 925.25, 931.625, 943.5, 946.0, 960.875, 973.0, 980.75,
                                                            987.125, 997.0, 1006.875],
                                                           0.0, 1.03, 0.0),
 ('from Mouser or Digi-Key. [2] Single-run PCB', 368): ('Nimbus Roman', 21.5,
                                                        [583.375, 591.0, 599.0, 610.625, 613.0, 636.0, 655.25, 667.0, 678.875,
                                                         687.5, 697.75, 700.0, 714.25, 725.625, 728.0, 741.75, 757.875, 763.625,
                                                         775.25, 781.125, 788.125, 803.0, 812.5, 822.625, 826.0, 836.25, 843.875,
                                                         855.0, 857.0, 870.125, 881.875, 888.5, 899.75, 911.125, 917.625, 927.125,
                                                         935.5, 943.625, 956.0, 958.0, 975.375, 987.75, 1002.0],
                                                        -0.25, 1.02, 0.05),
 ('prototyping is expensive, this cost is an estimated', 393): ('Nimbus Roman', 21.0,
                                                                [583.75, 595.5, 603.125, 614.0, 620.875, 631.75, 638.375, 649.75,
                                                                 661.0, 667.125, 678.125, 680.0, 693.5, 699.75, 702.0, 712.5,
                                                                 721.625, 732.75, 744.125, 753.875, 765.25, 773.75, 779.125,
                                                                 790.375, 799.125, 801.0, 809.0, 815.75, 827.25, 833.0, 835.0,
                                                                 846.0, 855.125, 866.25, 874.5, 877.0, 885.75, 891.5, 893.0,
                                                                 904.375, 914.875, 917.0, 930.625, 940.0, 948.5, 955.5, 961.25,
                                                                 978.125, 988.25, 995.125, 1004.75],
                                                                0.0, 1, 0.15),
 ('average assuming a production batch of 100 pcs.', 418): ('Nimbus Roman', 21.0,
                                                            [583.75, 593.625, 605.0, 614.875, 622.75, 632.625, 644.25, 646.0,
                                                             659.125, 669.375, 678.0, 687.25, 698.75, 715.5, 722.125, 733.375,
                                                             735.0, 750.0, 752.0, 766.0, 777.625, 785.25, 796.625, 808.0, 819.5,
                                                             829.0, 835.75, 841.5, 853.125, 855.0, 870.25, 881.0, 891.375, 898.25,
                                                             907.75, 910.0, 924.75, 935.5, 938.0, 948.0, 958.375, 968.125, 970.0,
                                                             984.75, 996.375, 1005.5, 1013.875],
                                                            0.25, 1.0, 0.15)}

rng = random.Random(8)

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name, **attrs):
    return node(parent, 'g', id=name, **attrs)

def rect(g,x,y,w,h,fill,r=0,**kw):
    return node(g,'rect',x=x,y=y,width=w,height=h,rx=r,fill=fill,**kw)

def circ(g,x,y,r,fill,**kw):
    return node(g,'circle',cx=x,cy=y,r=r,fill=fill,**kw)

def path(g,d,fill='none',**kw):
    return node(g,'path',d=d,fill=fill,**kw)

def line(g,x,y,X,Y,c,w=1):
    return node(g,'line',x1=x,y1=y,x2=X,y2=Y,stroke=c,stroke_width=w)

def label(g,x,y,value,size,**kw):
    t=node(g,'text',x=x,y=y,font_size=size,**kw)
    t.text=value
    return t

def grad(defs,name,colors,x2='100%',y2='0%'):
    g=node(defs,'linearGradient',id=name,x2=x2,y2=y2)
    for offset,color in colors:
        node(g,'stop',offset=offset,stop_color=color)

def paint(k):
    return 'url(#'+k+')'

def glow(g,x,y,rx,ry,material):
    return node(g,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=paint(material))

def materials(defs):
    for name,color,opacity in [('reflection','#ead9b6',.62),('shadow','#0d201a',.83),('sheen','#ffffff',.74)]:
        grad_el=node(defs,'radialGradient',id=name)
        for pos,strength in [(0,1),(.42,.63),(1,0)]:
            node(grad_el,'stop',offset=pos,stop_color=color,stop_opacity=round(opacity*strength,3))
    print_filter=node(defs,'filter',id='print-softness',x='-5%',y='-25%',width='110%',height='150%',color_interpolation_filters='sRGB')
    node(print_filter,'feGaussianBlur',stdDeviation='0.3')
    optics=node(defs,'filter',id='optics',x='-2%',y='-2%',width='104%',height='104%')
    node(optics,'feGaussianBlur',stdDeviation='.45')
    grad(defs,'pin-silver',[(0,'#929c94'),(.18,'#d1d5c6'),(.42,'#858c8c'),(.72,'#bfc4b8'),(1,'#5f6b62')],'0%','100%')
    grad(defs,'solder-land',[(0,'#707e76'),(.15,'#d0d7c8'),(.4,'#959892'),(.65,'#c4c7b9'),(1,'#758277')],'35%','100%')
    grad(defs,'stamped-rail',[(0,'#343943'),(.24,'#4e515f'),(.7,'#60616f'),(1,'#454b56')],'0%','100%')
    grad(defs,'socket-face',[(0,'#565965'),(.12,'#70727e'),(.4,'#6b6d7b'),(.52,'#555965'),(.68,'#51545f'),(1,'#626574')],'0%','100%')
    grad(defs,'processor-edge',[(0,'#a09c88'),(.02,'#e3dbc9'),(.24,'#ded4c3'),(.85,'#d4cec4'),(.97,'#f6f4ef'),(1,'#bbbaac')])
    grad(defs,'regulator-cap',[(0,'#ccc4ab'),(.19,'#d8c7aa'),(.61,'#d5c5ab'),(1,'#948e7f')],'0%','100%')
    grad(defs,'gold-cap',[(0,'#e1ba8b'),(.27,'#efbd84'),(.81,'#edbd73'),(1,'#c59858')])
    grad(defs,'soldermask',[(0,'#40745b'),(.27,'#306a58'),(.36,'#34735e'),(.56,'#33705c'),(.77,'#397260'),(1,PALETTE['mask_light'])])
    grad(defs,'dimm-mask',[(0,'#5b9c63'),(.5,'#528f59'),(1,'#4d7952')])
    grad(defs,'socket',[(0,'#545763'),(.23,'#70727f'),(1,'#585d6c')],'8%','100%')
    grad(defs,'metal',[(0,'#a69d89'),(.13,'#d4ccbe'),(.56,'#c9bfad'),(.89,'#e2dace'),(1,'#f9f4ee')])
    grad(defs,'lid',[(0,'#d8cebb'),(.08,'#c9c0b0'),(.83,'#cecac1'),(1,'#e4e0d7')],'100%','35%')
    grad(defs,'package',[(0,'#4b4c51'),(.7,'#404146'),(1,'#46474b')],'75%','100%')
    grad(defs,'bore',[(0,'#9a9c87'),(.55,'#c4c5b4'),(1,'#e2dacf')],'90%','65%')
    grad(defs,'jack-metal',[(0,'#dfdacb'),(.62,'#d9d0bb'),(.92,'#cfc2ac'),(1,'#c6b9a6')],'8%','100%')
    grad(defs,'ceramic',[(0,'#b1a99b'),(.2,'#a29887'),(.7,'#8c8370'),(1,'#706b61')],'0%','100%')
    grad(defs,'shade',[(0,'#306c55'),(.83,'#1b4632'),(1,'#133525')])

def smd(g,x,y,w=4,h=2.5,body='#928978',vertical=False):
    """Two solder fillets and a ceramic or resistive body."""
    if w>6 or h>6:
        rect(g,x-.9,y-.8,w+1.7,h+1.6,'none',stroke='#96afa5',stroke_width='.65')
    rect(g,x-.3,y+.45,w+.65,h+.55,'#44554d',.4)
    rect(g,x,y,w,h,paint('solder-land'),.4)
    if vertical:
        rect(g,x+.18,y+h*.22,w-.36,h*.55,body,.35)
        line(g,x+.6,y+h*.21,x+w-.65,y+h*.21,'#e0ddd0',.45)
    else:
        rect(g,x+w*.21,y+.18,w*.58,h-.35,body,.35)
        line(g,x+w*.21,y+.5,x+w*.21,y+h-.55,'#ddd8cd',.44)

def chip(g,x,y,w,h,pins=0):
    if pins:
        lead=3.7 if pins>=18 else 2.0
        for i in range(pins):
            a=(i+.5)/pins
            for yy in (y-lead,y+h-.1):
                rect(g,x+a*w-.52,yy,1.04,lead+.2,paint('pin-silver'))
            for xx in (x-lead,x+w-.1):
                rect(g,xx,y+a*h-.56,lead+.2,1.12,paint('solder-land'))
    rect(g,x-1.25,y-1.25,w+2.5,h+2.5,'none',stroke='#87a096',stroke_width='.58')
    rect(g,x+1,y+1,w,h,'#283c34',1.1)
    rect(g,x,y,w,h,'#373737' if pins>=18 else paint('package'),1.1)
    line(g,x+1,y+1,x+w-2,y+1,'#5d5b59',.65)
    circ(g,x+2.4,y+2.3,.65,'#72706a')

def mounting(g,x,y,r=10.3):
    circ(g,x,y,r,'#bc9b56')
    circ(g,x-.2,y-.35,r-.55,'#efd086')
    circ(g,x+.3,y+.15,r-2.9,paint('bore'))

def board(root):
    g=group(root,'main-pcb',font_family=FONTS['sans'],filter=paint('optics'))
    path(g,'M24 30.5 L547.7 31.4 L546.8 421.9 L21.5 418.9 Z',paint('soldermask'))
    substrate=node(g,'clipPath',id='substrate-bounds')
    path(substrate,'M24 30.5 L547.7 31.4 L546.8 421.9 L21.5 418.9 Z','#fff')
    lighting=group(g,'substrate-reflections',clip_path='url(#substrate-bounds)',opacity='.6')
    for x,y,rx,ry,material in [(405,393,64,28,'reflection'),(525,395,49,25,'shadow'),
                               (404,89,76,65,'shadow'),(143,373,40,18,'shadow'),
                               (329,153,24,22,'reflection'),(428,417,44,35,'reflection'),
                               (103,379,98,16,'shadow'),(475,404,42,36,'shadow'),
                               (374,69,46,51,'shadow'),(441,256,19,113,'shadow')]:
        glow(lighting,x,y,rx,ry,material)
    traces=group(g,'pcb-routing',stroke='#255c4d',stroke_width='.7',opacity='.62')
    for i in range(5):
        path(traces,f'M{27+i*3} 81l{44+i*1.8} -47')
    # DDR4 bus escapes run below the SoC and turn at 45 degrees.
    for i in range(11):
        x=330+2.35*i
        path(traces,f'M310 {247-2.25*i}h8l{x-318} {x-318}v{64-2.25*i}l12 12h{65-2.35*i}l8 -8',
             stroke='#649483',stroke_width='.63')
    for i in range(3):
        path(traces,f'M327 {229+i*4}h5q2 0 2 2v1q0 3 2 3t2 -3q0 -3 2 -3t2 3q0 3 2 3t2 -3q0 -3 2 -3h12',
             stroke='#83a79a')
    for i in range(3):
        path(traces,f'M230 {384+2*i}h121l14 -14h54',stroke='#1f5446')

    for i in range(5):
        path(traces,f'M{40+i*3} 371l27 26h111l9 -9h147')
    # Printed component boundaries and connector orientation marks.
    for d in ['M62 80V66h25l22 8','M61 374v18h25l25 -8h13v-6',
              'M376 32v87h70v-88','M176 119v17h26','M318 153h30v-8',
              'M230 300v-2h39v31h-38','M278 300v-2h35v31h-37']:
        path(g,d,stroke='#a1bdb1',stroke_width='.75')
    for x,y in [(39.6,45),(533,46),(37.6,405.9),(460.4,408.4)]: mounting(g,x,y)
    # Plated through-hole expansion header
    h=group(g,'double-row-header')
    h.set('transform','rotate(.2 194 393)')
    rect(h,194,392.6,213.5,21.2,'#315952',stroke='#a1b6ad',stroke_width=1.2)
    for row in range(2):
        for col in range(20):
            x,y=200.2+10.53*col,397.8+10.55*row
            circ(h,x,y,3.6,'#a18d62')
            circ(h,x,y,3.06,'#e1ba73')
            circ(h,x,y,1.76,'#37493e')
    ports(g)
    memory_module(g)
    processor(g)
    storage(g)
    path(g,'M500 401q1 -7 7 -7h32l9 3v17l-6 4h-36l-7 -4Z','#212724')
    path(g,'M507 394q0 -5 5 -5q5 0 5 5',stroke='#d7c9a6',stroke_width=1.65)
    rect(g,498.7,399.6,8.6,12.4,paint('metal'),3)
    rect(g,501.2,395.6,8.2,18.9,'#1c2524',3)
    rect(g,507,391.7,38,25.8,'#414349',2)
    rect(g,512,397.5,39.4,16.7,'#171e26',1)
    rect(g,517.4,399.4,31.6,14.6,paint('stamped-rail'),2)
    rect(g,519.2,402,28.3,8.8,'#1e232e',1.6)
    line(g,513,394,542.5,394,'#787977',1.2)
    label(g,-542,-378,'DC_IN',11,transform='rotate(180)',fill='#d1dbd3')

def ports(g):
    p=group(g,'ports-and-peripherals')
    for x,w in [(160,35),(318,35),(467,36)]:
        h=45 if x==467 else 30
        rect(p,x-2,32,w+4,h+2,'#324637',2)
        rect(p,x,28,w,h,paint('metal'),2)
        line(p,x+.6,30,x+.6,27+h,'#867d6a',1.5)
        line(p,x+w-2,30,x+w-2,26+h,'#fffaf3',1.4)
        for side in (x-1,x+w-1):
            smd(p,side-1.2,38,2.6,5,'#5f6662',True)
            smd(p,side-1.2,49,2.6,5,'#5f6662',True)
        for dx in (7,w-12):
            rect(p,x+dx,28+h-7,6,5,'#595855',1)
            rect(p,x+dx+1,28+h-5,4,3,'#d2cabb',.6)
            if x==467:rect(p,x+dx,32,3,12,'#756f64',1)
        if x==467:
            for i in range(10):line(p,x+3+3*i,75,x+3+3*i,81.3,'#b0b5b0',1.5)
            label(p,480,54,'J26',4.5,fill='#a8a398')
    # Embossed shield and solder lugs on the upper-right USB receptacle.
    for x in (472,488):
        path(p,f'M{x} 32l1 13h4l1 -13',stroke='#5f5b57',stroke_width='1.75')
        line(p,x+2.5,32,x+2.5,42.3,'#faf6f0',1.35)
    for x in (469,480,491):
        rect(p,x,70.4,3.7,4.2,'#363635',.9)
    smd(p,461.2,43.2,4.2,14,'#383b3b',True)
    smd(p,460.8,60.6,4.8,12,'#444549',True)
    rect(p,374,30,78,90,'#354e40',2)
    rect(p,379.3,21.7,69.7,92.8,paint('metal'),2)
    rect(p,382,22,64.7,90,paint('jack-metal'),1)
    for dx in (1.5,64.9):
        line(p,380+dx,23,380+dx,111,'#eee7d9',1)
    line(p,379,114.2,449,114.2,'#76756a',1.15)
    label(p,-441,-85,'HanRun',14,transform='rotate(180)',fill='#f4ebcf',font_weight='bold',font_style='italic')
    for y,s in [(73,'HR911105AE'),(59,'2416'),(41,'® RU')]:
        label(p,-441 if y==73 else -427,-y,s,10 if y!=41 else 15,fill='#eee5ce',transform='rotate(180)',font_weight='bold')
    label(p,-436,-121,'PS_ETH',12,fill='#c6d5d0',transform='rotate(180)',font_weight='bold')
    for x,y,s in [(151,31,'USB3.0'),(358,31,'JTAG')]:
        label(p,0,0,s,6.8,fill='#d4dad1',transform=f'translate({x} {y}) rotate(90)')
    chip(p,204,40,44,20)
    for i in range(8):
        x=207+i*5.35
        rect(p,x,35.8,2.2,6,'#c0b497')
        rect(p,x,59,2.2,5.7,'#b8b7a8')
        rect(p,x,44,2.7,10,'#30323e')
        rect(p,x,51.5,2.6,2.6,'#d1c9b9')
    for px,py,cols,rows in [(119,34,1,5),(150,44,1,4),(177,67,4,1),(176,91,6,2),
                              (254,45,2,3),(309,73,2,7),(322,125,4,2),(355,79,2,6),
                              (213,132,1,5),(252,130,2,3),(277,159,2,1),(342,159,2,1),
                              (427,156,2,8),(452,129,2,4),(521,127,2,2),(509,116,4,2)]:
        for row in range(rows):
            for col in range(cols):
                smd(p,px+col*4.4,py+row*3.25,3.3,2.2,rng.choice(['#5a5b59','#969082']))
    for x,y,w,h,n in [(126,36,20,19,9),(263,74,43,42,21),(331,80,24,25,12),(177,99,22,20,10),(208,103,13,20,7),(228,103,21,21,10),(463,91,21,24,10),(488,91,19,24,10),(464,127,18,17,8)]:
        chip(p,x,y,w,h,n)
    for i in range(8):
        label(p,207+5.35*i,62.3,str(i+1),3.2,fill='#d0d2c9',font_weight='bold')
    # Test point and ferrites between the QFN devices and the Ethernet jack.
    circ(p,375,90,4.0,'#c09954')
    circ(p,375,90,2.75,'#2e3d2b')
    for x,y,w,h in [(325,118,10,9),(336,119,12,10),(353,116,9,7),
                     (203,108,4,9),(198,123,5,6),(215,125,5,6),
                     (520,127,6,9),(523,142,7,5),(88,44,10,7)]:
        smd(p,x,y,w,h,paint('regulator-cap'))
    chip(p,520,145,10.5,6.5,3)
    rect(p,206,83,44,14,'#316957',stroke='#bdd4c5')
    for i in range(6): circ(p,212+i*6.3,92.9,1.9,'#cfb17c'); circ(p,212+i*6.3,92.9,1,'#404b3c')
    label(p,205,81,'SOM_CFG',4.8,fill='#d4dfd5')
    for x in [218.8,279.4]:
        rect(p,x,129.8,34,36.1,'#bec5ba',1)
        rect(p,x+2,132.3,29.8,31,paint('ceramic'),2)
        for dx in [1.5,28.5]:
            rect(p,x+dx,132.4,3,5,'#8d8c81',.5)
            rect(p,x+dx,155.8,3,5,'#736f64',.5)
        label(p,0,0,'1R0',9.2,fill='#393a31',transform=f'translate({x+13} 140) rotate(90)')
    for x,y,w,h in [(84,33,13,6),(97,40,5,12),(111,34,11,12),(283,35,21,5),(292,50,16,8),(183,124,13,9),(500,128,10,12),(523,84,17,7),(520,71,12,7)]:
        smd(p,x,y,w,h)
    # The small passives occur in groups around regulators and I/O packages.
    for x,y,cols,rows in [(81,42,2,3),(174,70,5,2),(174,86,5,2),(254,38,5,3),(254,61,3,2),(317,111,6,2),(255,149,4,2),(318,148,4,2),(342,147,3,3),(454,119,9,1),(452,149,9,1),(508,99,3,4),(519,68,2,3),(329,73,5,1),(177,187,1,5),(178,217,1,10),(182,205,2,3),(425,321,2,3),(384,136,7,2)]:
        for j in range(rows):
            for i in range(cols):
                smd(p,x+5.5*i,y+4.1*j,4.7,2.9,rng.choice(['#767574','#afa68e','#555758']))
    for x,y in [(257,132),(319,134),(347,132),(287,40)]:
        chip(p,x,y,11,12,4)
    for x,y in [(84.5,33),(522.4,83.5)]:
        smd(p,x,y,14.7,7.5,paint('gold-cap'))
    # The silkscreen frames small groups as well as individual components.
    for d in ['M81 32h24v22H81Z','M174 86h28v12h-28Z','M205 100h18v29h-18Z',
              'M225 101h27v26h-27Z','M257 146h20v9h-20Z','M317 147h24v11h-24Z',
              'M320 104h9v14h-9Z','M330 73h22v6h-22Z','M382 146h35v9h-35Z',
              'M450 148h43v9h-43Z','M516 70h28v21h-28Z']:
        path(p,d,stroke='#b2c5bb',stroke_width='.55')

def memory_module(g):
    m=group(g,'sodimm-and-slot',transform='rotate(.28 135 225)')
    rect(m,27,86,146,289,'#2b4438',2)
    path(m,'M24 82H135V373H23Z',paint('dimm-mask'))
    for i in range(8):
        path(m,f'M25 {215+i*3}l16 {16+i*.25}h8l9 -9h66',stroke='#467c50',stroke_width='.9')
    for i in range(5):
        path(m,f'M25 {235+i*2}l5 -5h4l4 4v{22+i*2}l3 3h{5+i}l2 -2v-16l8 -8',
             stroke='#376c48',stroke_width='.8')
    for i in range(4):
        path(m,f'M57 {331+i*4}h62l10 -10v-18',stroke='#518a59',stroke_width='.8')
    for x in (30,39,126):
        for i in range(21):circ(m,x,90+i*13.6,.9,'#477e51')
    for x,y in [(125,89),(124.5,367)]:
        circ(m,x,y,3.8,'#457448')
        circ(m,x,y,2.6,'#131f18')
    rect(m,24,301,22,42,'#d9bc47',4)
    label(m,0,0,'31-QC',7,fill='#f4e69d',transform='translate(35 341) rotate(-90)')
    label(m,0,0,'PASS 31',4.3,fill='#e9dc8a',transform='translate(42 338) rotate(-90)')
    for y in range(95,369,3):
        rect(m,135,y,5.3,1.7,'#b69e58')
        line(m,166,y,172,y,'#acb7ba',1.3)
    rect(m,140.6,83,26,290,paint('socket-face'))
    # Spring contacts compress the substrate against the molded rail.
    for y in range(88,373,2):
        line(m,167.5,y,171.6,y,'#6c7579',.72)
        line(m,168.7,y+.5,171,y+.5,'#c4cbc5',.64)
    for y in range(93,369,7):
        rect(m,141.8,y,4.8,1.1,'#848592',.45)
    for y in range(89,369,4):
        line(m,152,y,165.7,y,'#5f626f',.5)
    label(m,0,0,'TE   2-2309406',7.3,fill='#7a7c82',transform='translate(155 273) rotate(-90)')
    rect(m,143.5,88,2.1,276,'#71717b')
    for y,sign in [(72,1),(380,-1)]:
        latch=node(m,'g',transform=f'translate(0 {y}) scale(1 {sign})')
        path(latch,'M56 6l80 -3h28v12h-23V9l-3 -2l-67 3v5H56Z','#29312e')
        path(latch,'M61 3.5L139 1h27.4v11.5h-21l-1 -5.5l-3 -1.8L70 7v5H62Z',paint('stamped-rail'))
        rect(latch,58.2,4.2,7.6,7.6,'#282b28',1.3)
        rect(latch,59.1,3.7,5.7,3.1,paint('metal'),.4)
    for y in [118,131,142,157,170,204,276,292,310,327,351]:
        smd(m,126,y,5.7,8,'#dce6e1',True)
    for i in range(6):smd(m,42+i*10.7,96.7,7.7,5.3,'#d4d8ca')
    for y in [118,139,168,190,274,300,322,344]:smd(m,52,y,6,6.4,'#ac9c83')
    r=group(m,'sodimm-label',transform='translate(58 353.8) rotate(-90)')
    rect(r,-.8,-1,242.5,62,'#6c7768',3)
    rect(r,0,0,240.2,60.4,PALETTE['ram_label'],3.3)
    label(r,5.2,15.1,'SK hynix',6.8,textLength=24.2,lengthAdjust='spacingAndGlyphs',fill='#38394b',font_weight='bold')
    line(r,5.2,17.5,29.6,17.5,'#666878',.7)
    label(r,5.3,24.4,'CHINA',5.5,letter_spacing='1.1',fill='#363744')
    for y,t,width in [(15.2,'16GB 1Rx8 PC4 – 3200AA – SA2 – 13',113.7),
                      (26.1,'HMAA2GS6CJR8N – XN N0 AC',94.4),(26.1,'2133',14.2)]:
        label(r,146.8 if t=='2133' else 39.8,y,t,8.1,textLength=width,
              lengthAdjust='spacingAndGlyphs',fill='#383949',font_weight='bold',font_family=FONTS['mono'])
    # Open-sided conformity symbols as stamped on the module label.
    for x in (15.1,34.5):
        path(r,f'M{x} 35.5 a8.7 8.7 0 1 0 0 17.4',stroke='#292d3c',stroke_width=2.7)
    line(r,25.7,44.2,32.9,44.2,'#292d3c',2.6)
    barcode(r,39.2,37.1,173.1,21.7)
    mark=node(r,'g',transform='translate(211.5 6)',stroke='#353847',stroke_width='1.65',fill='none')
    for curve in ['M.5 0v6q0 3 3 3h4q2 0 2 -3V0','M14 0v9m0 -4l8 -5m-8 5l8 4',
                  'M10 13H4q-3 0 -3 3v3q0 2 3 2h6','M14 21v-6q0 -2 2 -2h4q2 0 2 2v6m-8 -3h8']:
        path(mark,curve)
    label(r,215,54,'OKO',2.9,fill='#a7dabe')
    matrix_mark(r,186,9.9,17.7)
    label(r,183,17,'2601 14',3.2,fill='#3b4051',transform='rotate(90 183 17)')
    label(m,176,360,'S1',6,fill='#d5e2de',transform='rotate(90 176 360)')

def barcode(g,x,y,w,h):
    pos=0
    while pos<w:
        width=rng.choice([.42,.55,.78,1.15,1.65])
        rect(g,x+pos,y,min(width,w-pos),h,rng.choice(['#454657','#7e8091','#474856']))
        pos+=width+rng.choice([.45,.75,1.15,1.85])

def matrix_mark(g,x,y,size):
    # Schematic dot-matrix manufacturer mark
    step=size/14
    for row in range(14):
        for col in range(14):
            if col==0 or row==13 or rng.random()<.46:
                rect(g,x+col*step,y+row*step,step*.92,step*.94,'#5a5961')

def processor(g):
    p=group(g,'zynq-soc')
    for x,y,rx,ry in [(231,233,32,65),(272,278,57,19)]:
        glow(p,x,y,rx,ry,'shadow')
    rect(p,228,185,101,99,'#244e38',2)
    rect(p,230.2,184.6,97.4,97.3,paint('processor-edge'),1,stroke='#afb3a0')
    glow(p,311,211,18,25,'sheen')
    rect(p,235.7,191.3,86.5,86.8,'#8f8e85',4.5)
    rect(p,236.5,190.7,85.7,85.1,paint('lid'),4,stroke='#e3dbcd',stroke_width=1.1)
    line(p,239.6,191.3,315.8,191.3,'#e7ded1',1.45)
    path(p,'M314.5 192q6.1 0 6.1 5.8v70.8q0 5.3 -4.5 5.8',
         stroke='#f8f7f2',stroke_width=3.5)
    line(p,318.1,196.2,318.1,271,'#e4e1d8',1.7)
    line(p,238,277.2,321.6,277.2,'#55535a',1.85)
    glow(p,318.5,198.2,5,8,'sheen')
    circ(p,234.7,189.6,1.35,'#454a3f')
    for x,y,s,size in [(251.4,204.2,'XILINX®',7.4),(251.4,215,'ZYNQ™',11.6),(252.6,222.3,'UltraScale+™',5.4),(249,233.5,'XCZU2CG™',4.7),(251,240.5,'SFVC784AZ',4.2),(251,266,'TAIWAN',3.3),(251,271,'ES1M04',3.3)]:
        label(p,x,y,s,size,fill='#979386')
    matrix_mark(p,289.7,241.9,16.8)
    for x in [233,277]:
        chip(p,x,301,35,26,6)
        label(p,x+4,316,'P10H8',4,fill='#7b7a77')
        label(p,x+4,321,'J0187A',3.6,fill='#747575')
    dram=group(g,'soldered-ddr4')
    for y in [155.7,196.9,237.5,278.4]:
        rect(dram,354,y+1.5,66,39,'#2b5644',2.3)
        rect(dram,359.8,y,58.6,37.7,paint('package'),1.7)
        circ(dram,365.2,y+33.7,1.55,'#818182')
        for dy,s in [(13.5,'3L008'),(20.3,'D9ZFW')]:
            label(dram,373,y+dy,s,6.6,fill='#868589',font_family=FONTS['mono'])
        ellipse=node(dram,'ellipse',cx=402.4,cy=y+13.2,rx=5.6,ry=2.3,transform=f'rotate(-39 402.4 {y+13.2})',stroke='#858488',stroke_width='.7',fill='none')
        label(dram,398.5,y+15.7,'m',7.3,fill='#919094',font_style='italic')
        label(dram,377,y+34,'MICRON',3.7,fill='#727276')
        for i in range(3):
            for j in range(2):smd(dram,422+j*7.5,y+1+i*4.6,6.4,3.6)
        for j in range(2):smd(dram,422+j*7.5,y+16,6.6,7)
    # Filter and bypass capacitors in repeating power stages
    bank=group(g,'power-conversion')
    # Four output capacitor pairs. Their footprints step closer together near the jack.
    for x in (232.3,270.1,301.9,333.1):
        smd(bank,x,365.2,4.4,5.2,'#7f7c72',True)
        smd(bank,x,371.6,4.4,6.8,'#626462',True)
        smd(bank,x+7.3,361.9,5.1,8.0,'#aba180',True)
        smd(bank,x+8.2,372.2,4.5,8.0,'#555857',True)
        smd(bank,x+11.6,361.4,13.5,12.1,paint('regulator-cap'))
        smd(bank,x+12.9,376,16.6,7.9,paint('gold-cap'))
        for i in range(3): smd(bank,x+27,361.7+i*4.0,4.1,2.7,'#565a55')
    smd(bank,227.3,335.4,14.8,13.4,paint('ceramic'))
    smd(bank,244.1,334.7,9.4,19.7,paint('regulator-cap'),True)
    for x in (222,254,266,300):
        for j in range(3):
            smd(bank,x,335+j*4.8,4.6,3.6,'#7d7b71')
    for x in (278.2,310.4):
        chip(bank,x,335.8,13.7,13.7,6)
    for x in (265,280,300.5,315.5):
        smd(bank,x,352,12.9,6.2,paint('regulator-cap'))
    for j in range(3):
        for x in [351,360,416,424]:smd(bank,x,335+7*j,6,6,'#b9b7a9')
    for i in range(9):smd(bank,370+i*5.5,334.2,4.6,5.8)
    rect(bank,368,344,22,24,paint('ceramic'),1.3)
    chip(bank,394,344,15,17,6)
    label(bank,372,360,'1R5',7,fill='#c4bdad')

def storage(g):
    s=group(g,'m2-ssd')
    rect(s,446.7,169,95,201,'none',stroke='#ced9ce',stroke_width=1.3)
    rect(s,449,171.4,91.2,189.2,'#253439',1.6)
    rect(s,449.3,170,92,26.5,paint('socket'),1)
    path(s,'M450 197l4 -3h60l3 2h20l3 3v4l-4 -4h-78l-6 6h-3Z','#292930')
    for i in range(32):line(s,455+i*2.45,166.5,455+i*2.45,172.5,'#ddcba1',1)
    rect(s,450,196,90,157.5,'#373940',2)
    for i in range(10):circ(s,454+i*4.7,350.5,1.3,'#766651')
    st=group(s,'ssd-sticker',transform='translate(456.2 345.2) rotate(-90)')
    rect(st,-.8,-1,144.4,81.8,'#989a9f',4)
    rect(st,0,0,143.2,80.2,PALETTE['ssd_label'],3.8)
    label(st,5,12,'SK hynix',7,font_weight='bold',fill='#313747')
    rect(st,49.6,6.4,13.6,6.8,'#88c9a1')
    label(st,50.7,10.7,'GREEN',2.8,fill='#e2f3e5')
    label(st,84,12,'BC501C120',4.8,fill='#88899a')
    rect(st,115.2,5.8,18.7,8.8,'none',1.7,stroke='#b7b8c2',stroke_width='.55')
    label(st,118,12,'128GB',4.9,fill='#777f8e')
    barcode(st,8.9,16,102.3,9.2)
    for xx,y,t,w in [(8.4,31.1,'885S5COK9854KY0K0C3952V2',65),
                     (82,31.1,'BC711 NVMe Pyrite',44),
                     (8.4,37.6,'LEN P/N : 5SS0R48667',62),
                     (70,37.6,'FRU : 5SS0R48656',43),
                     (8.4,44.3,'P/N : HFM128GD3HX015N BA',67),
                     (89,44.3,'WW : 2848',23),
                     (8.4,50.7,'S/N : CY0BN95901230C356',63),
                     (79,50.7,'FW : 41020C31',34),
                     (24.3,58.6,'PSID',10),(74,59.4,'R – R – HNX – BC711M242S',61),
                     (24.2,66.0,'EUI : 8CE42F0D46960E80',56),
                     (107,66,'PCIe Gen3 x 4',31),
                     (24,73.1,'RATED : DC + 3.3V 2.5A',57),(93,73.1,'HW : Rev 1',25)]:
        label(st,xx,y,t,4.9,textLength=w,lengthAdjust='spacingAndGlyphs',
              fill='#838597',font_family=FONTS['mono'])
    matrix_mark(st,117.7,37,15.9)
    matrix_mark(st,8.1,55.9,13.7)
    label(s,517,354,'SK hynix',3.7,fill='#c2c2bf')
    path(s,'M484 359a10.2 10.2 0 0 1 20.3 0',stroke='#b69961',stroke_width=2.4)
    mounting(s,492.9,369.9,10.5)

def fitted(g,x,y,txt,size,width,bold=False):
    for (word,baseline),(family,point_size,origins,dy,scale,stroke_weight) in PRINT_LAYOUT.items():
        if txt==word and abs(baseline-y)<2:
            positions = ' '.join(str(round(p/scale,3)) for p in origins)
            return label(g,positions,baseline+dy,txt,point_size,transform=f'scale({scale} 1)',
                         fill='#080808',stroke='#080808',stroke_width=stroke_weight,filter=paint('print-softness'),
                         font_family=family,font_weight='bold' if bold else 'normal')
    return label(g,x,y,txt,size,textLength=width,lengthAdjust='spacingAndGlyphs',font_weight='bold' if bold else 'normal')

def bom(root):
    g=group(root,'bill-of-materials',font_family=FONTS['serif'],fill=PALETTE['ink'])
    for y in [23.6,53.5,261.3,290.9]:
        line(g,LAYOUT['table_left'],y,LAYOUT['table_right'],y,'#272525',1.15)
    fitted(g,602,44.2,'Components',26.1,151,True)
    fitted(g,899,44.2,'Price ($)',26.1,96,True)
    for name,price,y,width,sup in ROWS:
        fitted(g,602,y,name,25.4,width)
        if sup:fitted(g,602+width-.6,y-9.6,sup,17,8)
        fitted(g,935.4,y,price,24.4,23)
    fitted(g,602,282,'Total',25.7,62,True)
    shared_cost = sum(int(row[1]) for row in ROWS[2:])
    totals = '/'.join(str(shared_cost + int(row[1])) for row in ROWS[:2])
    fitted(g,903.6,282,totals,25.7,88,True)
    notes=group(g,'price-footnotes')
    for i,(s,width) in enumerate(zip(NOTES,[432.4,432.4,432.4,432.4,435.5])):
        fitted(notes,LAYOUT['notes_x'],317.8+25.15*i,s,22.7,width)

def main():
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(LAYOUT['width']),height=str(LAYOUT['height']),viewBox=f"0 0 {LAYOUT['width']} {LAYOUT['height']}")
    node(root,'title').text='Customized FPGA platform and bill of materials'
    materials(node(root,'defs'))
    rect(root,0,0,LAYOUT['width'],LAYOUT['height'],PALETTE['white'])
    rng.seed(8)
    board(root)
    bom(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
