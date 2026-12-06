"""Editable reconstruction of the two HGQ compilation routes. Coordinates are in pixels."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    'paper':'#ffffff', 'ink':'#1f1f1f', 'black':'#000000', 'frame':'#202020',
    'rtl':'#130692', 'hls':'#920606', 'optimization':'#910707',
    'teal':'#2c6a6d', 'top_rule':'#2b2e5b', 'base_rule':'#2b5b30',
    'forest':'#3e7b42', 'gray':'#444444', 'indigo':'#3c3c7d',
    'matrix':'#39418f', 'wire':'#9195c0', 'chip':'#d6d6d6', 'lead':'#dcdee0',
    'magenta':'#942193','purple':'#531b93','navy':'#011993',
    'cyan':'#58b2e1','vermillion':'#bf3932','red':'#ed0000','maroon':'#830101',
    'sky':'#73c4ee','ocean':'#004a87','pink':'#da3390','blue':'#4a71b7',
    'aqua':'#6dccd7','violet':'#8856a3','olive':'#878b48'
}
FONTS = {'sans':'DejaVu Sans','compact':'Liberation Sans','humanist':'Lato',
         'display':'Inter','serif':'Liberation Serif','math':'DejaVu Math TeX Gyre',
         'mono':'Liberation Mono'}
LAYOUT = {'canvas':(1710,405), 'backend':(853.8,104.3,210.8,233.1),
          'implementation':(1182.9,66.4,214.2,235.6),
          'layer_x':(29.8,94.6,158.9,223.6,287.9),
          'graph_rows':(155.4,174.4,193.3,212.2)}
def color(c):
    return PALETTE.get(c,c)

def element(parent, tag, **attributes):
    return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in attributes.items()})

def group(parent,name):
    return element(parent,'g',id=name)

def path(g,d,fill='none',stroke='none',sw=1,**attrs):
    return element(g,'path',d=d,fill=color(fill),stroke=color(stroke),stroke_width=sw,**attrs)

def line(g,x,y,X,Y,c,w,rounded=False):
    return path(g,f'M{x} {y} L{X} {Y}',stroke=c,sw=w,stroke_linecap='round' if rounded else 'butt')

def rect(g,x,y,w,h,r=0,fill='none',stroke='none',sw=1):
    return element(g,'rect',x=x,y=y,width=w,height=h,rx=r,fill=color(fill),stroke=color(stroke),stroke_width=sw)

def circle(g,x,y,r,fill='paper',stroke='none',sw=1):
    return element(g,'circle',cx=x,cy=y,r=r,fill=color(fill),stroke=color(stroke),stroke_width=sw)

def text(g,s,x,y,size,f='sans',c='black',**attrs):
    node=element(g,'text',x=x,y=y,font_size=size,font_family=FONTS[f],fill=color(c),**attrs)
    node.text=s
    return node

# Label metrics are fitted independently so that substituted fonts retain the original spacing.
LABELS = {
    'da': ('da', 'sans', 'normal', 'normal', [
        ('d', 498.296, 103.916, 0.673469, 0.722581),
        ('a', 540.719, 103.904, 0.713514, 0.730435),
    ]),
    'four': ('4', 'sans', 'normal', 'normal', [
        ('4', 594.715, 105.0, 0.691589, 0.726027),
    ]),
    'ml': ('ml', 'mono', 'normal', 'normal', [
        ('m', 654.597, 104.0, 0.716418, 0.762791),
        ('l', 693.602, 104.0, 0.722892, 0.772414),
    ]),
    'CMVM': ('CMVM', 'serif', 'normal', 'normal', [
        ('C', 436.812, 254.688, 0.296943, 0.312268),
        ('M', 456.207, 254.0, 0.288288, 0.290076),
        ('V', 482.73, 254.552, 0.270463, 0.298507),
        ('M', 503.24, 254.0, 0.276276, 0.290076),
    ]),
    'Adder Graph': ('Adder Graph', 'serif', 'normal', 'normal', [
        ('A', 671.799, 253.0, 0.268551, 0.30303),
        ('d', 690.923, 252.73, 0.307692, 0.269504),
        ('d', 705.923, 252.73, 0.307692, 0.269504),
        ('e', 721.893, 252.729, 0.295302, 0.270833),
        ('r', 734.344, 253.0, 0.327869, 0.255319),
        ('G', 754.835, 253.688, 0.291188, 0.312268),
        ('r', 776.344, 253.0, 0.327869, 0.255319),
        ('a', 786.855, 252.729, 0.327044, 0.270833),
        ('p', 801.531, 253.396, 0.312849, 0.263736),
        ('h', 816.781, 253.0, 0.291667, 0.273381),
    ]),
    'hls': ('hls', 'humanist', 'bold', 'normal', [
        ('h', 458.467, 339.0, 0.755556, 0.697987),
        ('l', 500.5, 339.0, 0.72, 0.697987),
        ('s', 520.247, 338.305, 0.779221, 0.694836),
    ]),
    'hlsml': ('ml', 'humanist', 'bold', 'normal', [
        ('m', 659.516, 339.0, 0.747405, 0.708134),
        ('l', 722.5, 339.0, 0.72, 0.697987),
    ]),
    'XILINX': ('XILINX', 'humanist', 'normal', 'normal', [
        ('X', 940.794, 127.0, 0.206349, 0.264808),
        ('I', 952.3, 127.0, 0.3, 0.264808),
        ('L', 959.024, 127.0, 0.219512, 0.264808),
        ('I', 970.2, 127.0, 0.2, 0.264808),
        ('N', 974.991, 127.0, 0.223176, 0.264808),
        ('X', 991.794, 127.0, 0.206349, 0.264808),
    ]),
    'VITIS': ('VITIS', 'display', 'normal', 'normal', [
        ('V', 935.828, 172.0, 0.46875, 0.522337),
        ('I', 966.395, 172.0, 0.526316, 0.522337),
        ('T', 977.765, 172.0, 0.470588, 0.522337),
        ('I', 1004.474, 172.0, 0.631579, 0.522337),
        ('S', 1017.094, 171.367, 0.528302, 0.506667),
    ]),
    'one': ('one', 'display', 'bold', 'normal', [
        ('o', 968.233, 268.787, 0.204651, 0.213333),
        ('n', 980.75, 269.0, 0.2, 0.217195),
        ('e', 994.282, 268.787, 0.191388, 0.213333),
    ]),
    'API': ('API', 'mono', 'normal', 'normal', [
        ('A', 1006.0, 269.0, 0.216667, 0.228137),
        ('P', 1020.351, 269.0, 0.212766, 0.228137),
        ('I', 1031.833, 269.0, 0.222222, 0.228137),
    ]),
    'Catapult': ('Catapult', 'humanist', 'normal', 'normal', [
        ('C', 874.258, 316.592, 0.366667, 0.408163),
        ('a', 899.538, 316.564, 0.45, 0.436019),
        ('t', 922.152, 316.604, 0.424242, 0.395604),
        ('a', 937.538, 316.564, 0.45, 0.436019),
        ('p', 960.872, 318.75, 0.446927, 0.478261),
        ('u', 986.231, 316.575, 0.426036, 0.425121),
        ('l', 1010.778, 317.0, 0.444444, 0.420339),
        ('t', 1021.152, 316.604, 0.424242, 0.395604),
    ]),
    'HLS Backends': ('HLS Backends', 'sans', 'bold', 'normal', [
        ('H', 808.715, 384.0, 0.365019, 0.410959),
        ('L', 839.885, 384.0, 0.346154, 0.410959),
        ('S', 861.576, 383.406, 0.34632, 0.39604),
        ('B', 895.714, 384.0, 0.365145, 0.410959),
        ('a', 923.468, 383.4, 0.36036, 0.4),
        ('c', 948.423, 383.4, 0.371134, 0.4),
        ('k', 969.988, 384.0, 0.365145, 0.421053),
        ('e', 995.481, 384.374, 0.357447, 0.417391),
        ('n', 1018.864, 384.0, 0.38009, 0.410714),
        ('d', 1046.415, 383.381, 0.372881, 0.412903),
        ('s', 1072.2, 383.4, 0.36, 0.4),
    ]),
    'Quartus': ('Quartus', 'display', 'bold', 'italic', [
        ('Quartus', 1191.821, 176.906, 0.214422, 0.175),
    ]),
    'Prime': ('Prime', 'compact', 'normal', 'italic', [
        ('Prime', 1236.54, 191.85, 0.153242, 0.14966),
    ]),
    'Synthesis': ('Synthesis', 'sans', 'bold', 'normal', [
        ('S', 1192.697, 339.406, 0.329004, 0.39604),
        ('y', 1215.632, 340.695, 0.368, 0.432787),
        ('n', 1238.864, 340.0, 0.38009, 0.410714),
        ('t', 1266.551, 340.0, 0.359551, 0.398577),
        ('h', 1283.864, 340.0, 0.38009, 0.421053),
        ('e', 1311.481, 340.374, 0.357447, 0.417391),
        ('s', 1335.2, 339.4, 0.36, 0.4),
        ('i', 1355.746, 340.0, 0.394366, 0.421053),
        ('s', 1368.2, 339.4, 0.36, 0.4),
    ]),
    'Place & Route': ('Place & Route', 'sans', 'bold', 'normal', [
        ('P', 1154.863, 383.0, 0.348548, 0.410959),
        ('l', 1179.746, 383.0, 0.394366, 0.421053),
        ('a', 1193.468, 382.4, 0.36036, 0.4),
        ('c', 1217.423, 382.4, 0.371134, 0.4),
        ('e', 1239.481, 383.374, 0.357447, 0.417391),
        ('&', 1273.74, 382.406, 0.376623, 0.39604),
        ('R', 1315.727, 383.0, 0.363636, 0.410959),
        ('o', 1343.448, 382.4, 0.365145, 0.4),
        ('u', 1369.054, 382.387, 0.38009, 0.408889),
        ('t', 1395.551, 383.0, 0.359551, 0.398577),
        ('e', 1413.481, 382.4, 0.357447, 0.4),
    ]),
    'RTL': ('RTL', 'humanist', 'normal', 'normal', [
        ('R', 1083.944, 206.0, 0.450704, 0.45993),
        ('T', 1112.333, 206.0, 0.444444, 0.45993),
        ('L', 1137.829, 206.0, 0.463415, 0.45993),
    ]),
    'FPGA': ('FPGA', 'mono', 'bold', 'normal', [
        ('F', 1557.232, 201.0, 0.345946, 0.425856),
        ('P', 1578.374, 201.0, 0.40404, 0.425856),
        ('G', 1603.325, 200.574, 0.446602, 0.426471),
        ('A', 1631.0, 201.0, 0.45, 0.425856),
    ]),
}

def label(g,key,c='black'):
    string,font,weight,style,runs=LABELS[key]
    block=element(g,'g',aria_label=string)
    for letters,x,y,sx,sy in runs:
        text(block,letters,0,0,100,font,c,font_weight=weight,font_style=style,
             transform=f'translate({x} {y}) scale({sx} {sy})')

def arrow(g,x,y,X,Y,c,length=40,width=43,shaft=8.2):
    angle=math.degrees(math.atan2(Y-y,X-x))
    unit=element(g,'g',transform=f'translate({X} {Y}) rotate({angle})')
    line(unit,-math.hypot(X-x,Y-y),0,-length+3,0,c,shaft)
    # Rounded triangular head. The tip sits on the endpoint of the arrow.
    h=width/2
    path(unit,f'M-1.4 -2.3 L{-length+4} {-h} Q{-length} {-h-2} {-length} {-h+3} V{h-3} Q{-length} {h+2} {-length+4} {h} L-1.4 2.3 Q1.9 0 -1.4 -2.3Z',c)

def network(root):
    g=group(root,'hgq-quantized-model')
    layers=[[(116,1.9),(150.2,3.2),(184.6,4.5)],[(150.2,4.4),(184.6,3.4)],
            [(98.5,3),(167.4,4.4),(201.7,3.1)],[(116,5.3),(184.6,1.6)],
            [(116,1.9),(150.2,3.2),(184.6,4.5)]]
    edges=[[(0,1,.65),(1,0,4.1),(2,1,3.8)],[(0,0,.7),(0,1,3.8),(0,2,2.5),(1,0,.7),(1,1,3.8)],
           [(0,0,1.3),(0,1,1.3),(1,0,3.4),(1,1,.65),(2,0,1.4)],
           [(0,0,1.8),(0,1,.7),(0,2,3),(1,1,1.4),(1,2,.8)]]
    xs=LAYOUT['layer_x']
    for k,links in enumerate(edges):
        for i,j,w in links:
            line(g,xs[k],layers[k][i][0],xs[k+1],layers[k+1][j][0],'ink',w)
    for x,nodes in zip(xs,layers):
        for y,w in nodes: circle(g,x,y,6.95,'paper','frame',w)
    for x in (26.9,71.7):
        rect(g,x,221.7,9.7,69.9,fill='ink')
    rect(g,33.5,250.8,41.1,8.6,fill='ink')
    path(g,'M148.1 224.6 V233.1 Q139.4 229.1 130.1 229.1 C111.7 229.1 103.2 240.2 103.2 256.8 C103.2 274.2 111.2 284.3 128.7 284.3 Q136 284.3 141.3 282.4 V265.0 H129.6 V256.6 H150.8 V288.4 Q140.5 293.1 128.3 293.1 C105.1 293.1 92.8 279.3 92.8 257.1 C92.8 234.9 106.1 220.5 129.0 220.5 Q139.9 220.5 148.1 224.6Z','ink')
    # The logo has a diagonal tail crossing the lower-right quarter of its Q.
    element(g,'ellipse',cx=193.3,cy=256.75,rx=29.3,ry=31.7,fill='none',stroke=color('ink'),stroke_width=9.2)
    line(g,197,268,224.9,290.7,'ink',8.1)
    for y in (219.8,281.8):rect(g,248.6,y,44.4,9.4,fill='ink')
    for x in (257.2,276):rect(g,x,225,9.6,61,fill='ink')

def da_logo(root):
    g=group(root,'da4ml-backend')
    for offset in (0,7):
        path(g,f'M{498+offset} 20.7 h4.6 l-41.7 55.4 42.1 56.1 h-5.1 l-41.5 -56.1 Z','teal')
    line(g,493,41,750.2,41,'top_rule',3.2)
    line(g,492.5,113.6,750.2,113.6,'base_rule',3.1)
    # Faint input / adder diagram behind the wordmark.
    miniature=group(g,'da4ml-watermark')
    xs=(495.3,525.4,555.6,585.9)
    ys=[50.7,67.7,84.7,101.7]
    for k in range(3):
        for i,y in enumerate(ys):
            for j in ([i,(i+1)%4] if k<2 else [i]):
                line(miniature,xs[k],y,xs[k+1],ys[j],'#a4a4a4',.55)
    for k,x in enumerate(xs):
        for i,y in enumerate(ys):
            circle(miniature,x,y,4.95,'paper','#888888',.7)
            text(miniature,(f'x{i}' if k==0 else f'y{i}' if k==3 else '+'),x,y+1.9,6.3,'serif','gray',text_anchor='middle')
    for x,w in [(646,61),(717.5,23)]:
        for X,sign in [(x,1),(x+w,-1)]:
            path(g,f'M{X+4*sign} 47.5 h{-4*sign} v59.5 h{4*sign}',stroke='#888888',sw=.8)
    for i,row in enumerate(((1,1,1,1),(2,1,-1,-2),(1,-1,-1,1),(1,-2,2,1))):
        for j,v in enumerate(row):text(g,str(v),653+15.4*j,56.8+15*i,6.8,'serif','gray',text_anchor='middle')
        text(g,'x'+str(i),725,56.8+15*i,6.7,'serif','gray')
    for key,c in [('da','forest'),('four','gray'),('ml','indigo')]:label(g,key,c)

def optimizations(root):
    g=group(root,'constant-matrix-vector-multiplication')
    for x,d in [(428,1),(498.6,-1),(506.8,1),(531.9,-1)]:
        path(g,f'M{x+4.5*d} 150.6 H{x} V221 H{x+4.5*d}',stroke='matrix',sw=3,stroke_linejoin='round')
    for i,row in enumerate(((1,1,1,1),(2,1,-1,1),(1,-1,-1,1),(1,-2,2,1))):
        y=165.3+i*17.8
        for j,v in enumerate(row):
            x=(437.1,454.9,472.8,489.9)[j]
            if v < 0:
                rect(g,x-11,y-6,5.9,1.6,fill='matrix')
            if abs(v)==1:
                path(g,f'M{x-.3} {y-14.0} h1.2 v14.7 h-1.8 v-11 q-1.2 1.4-3.4 1.7 v-1.8 q2.9-.8 4-3.6Z','matrix')
            else:
                text(g,'2',x-.1,y+.4,19.8,'compact','matrix',text_anchor='middle')
        text(g,'x',511.1,y-.9,21.7,'compact','matrix')
        text(g,str(i),521.6,y+3.5,14,'compact','matrix')
    label(g,'CMVM','ink')
    g=group(root,'adder-graph')
    xs=[698.1,728.6,759.3,789.9]
    ys=LAYOUT['graph_rows']
    links=[[(0,0),(0,3),(1,1),(1,2),(2,2),(2,0),(3,1),(3,3)],
           [(0,1),(0,2),(1,0),(1,1),(2,0),(2,2),(2,3),(3,1),(3,3)],
           [(0,3),(1,1),(1,2),(2,1),(3,0),(3,3)]]
    for k,pairs in enumerate(links):
        for i,j in pairs:line(g,xs[k],ys[i],xs[k+1],ys[j],'wire',2.5)
    for k,x in enumerate(xs):
        for i,y in enumerate(ys):
            if k in (0,3):circle(g,x,y,7.1,'paper','matrix',1.9)
            else:
                rect(g,x-7,y-7,14,14,.7,'paper','matrix',1.9)
                text(g,'−' if i<2 else '+',x,y+4,13,'compact','ink',text_anchor='middle',font_weight='bold')
    label(g,'Adder Graph','ink')

def hls_logo(root):
    g=group(root,'hls4ml-backend')
    for x in (584,600,616,631.5):
        for y in (245.5,365.5):rect(g,x-2,y,4.1,14.8,.5,'chip','#bebebe',.7)
    for x,y,w,h,r in [(561.5,266,92.9,94.1,14),(574.8,279.5,66.5,67.1,10)]:
        rect(g,x,y,w,h,r,stroke='#bebebe',sw=5.6)
        rect(g,x,y,w,h,r,stroke='chip',sw=4.4)
    for x,y,X in [(454,352,555),(749,275.7,661)]:
        rect(g,min(x,X),y-2.3,abs(x-X),4.6,.6,'lead','#bebebe',.7)
        circle(g,x,y,8.5,'lead','#bebebe',.7)
        circle(g,x,y,4.4,'paper','#bebebe',.5)
    path(g,'M611.8 287 H620.2 V321.1 H627.6 V328.8 H620.2 V338.8 H610.9 V328.8 H588.7 V321.8 Z M610.9 301.6 L597.3 321.1 H610.9 Z','purple',fill_rule='evenodd')
    label(g,'hls','magenta')
    label(g,'hlsml','navy')

def backend_panel(root):
    g=group(root,'hls-toolchains')
    rect(g,*LAYOUT['backend'],4.6,'paper','frame',2.3)
    for d,c in [('M854.4 124.1 l12.9 -15.8 h19.7 l-13.4 15.8Z','red'),
                ('M887 108.3 h27 l-13.6 16Z','red'),
                ('M854.4 124.1 h19.2 l13.6 15.8 h-19.8Z','maroon'),
                ('M854.4 155.7 l13 -15.8 h19.8 l-13.6 15.8Z','red'),
                ('M854.4 155.7 h19.2 l13.4 15.8 h-19.7Z','maroon'),
                ('M887 171.5 l13.4 -15.9 13.6 15.9Z','maroon')]:path(g,d,c)
    label(g,'XILINX')
    label(g,'VITIS','#848484')
    text(g,'TM',1049,171.6,6.4,'compact','#848484')
    hexagon='M904.8 186.8 Q907 186.6 909 188 L937.6 204 Q940.4 205.2 940.4 208.4 V244 Q940.3 246.5 937.9 247.8 L908.1 265.1 Q905.3 267 902.6 265.3 L871.4 247.7 Q868.6 246 868.6 243.4 V208 Q868.5 205.5 871 204Z'
    path(g,hexagon,'paper','#535353',2.9)
    path(g,hexagon,'cyan',transform='translate(905 226.8) scale(.886) translate(-905 -226.8)')
    path(g,'M882.8 215.9 h11.3 l-2.8 14 q-.8 4.6 5.9 2.4 l3.5-14.8 q2.8-10 12.3-12.2 q8.5-2 14.1 3.8 q4.4 7.9-3.1 16.8 q-4.6 4.4-12.8 4.2 l2.7-13.2 h-3.4 l-3.3 14.6 q-3.1 14.8-17.6 12.7 q-11.2-1.4-8.7-14.1 Z','vermillion')
    for i in range(10):line(g,910-max(0,4-i),206+i*2.6,931,206+i*2.6,'cyan',1.3)
    for y,xs in [(194,[1010.3]),(202,[1001,1010.3]),(210,[992.5,1001,1010.3]),(218,[1001,1010.3]),(226,[1001,1010.3]),(234,[1001,1010.3]),(242,[992.5,1001,1010.3,1019])]:
        line(g,xs[0],y,xs[-1],y,'purple',3.5)
        for x in xs:circle(g,x,y,3.9,'url(#bead)')
    text(g,'™',1016,194.8,5.5,'compact','purple')
    for key in ('one','API','Catapult','HLS Backends'):
        label(g,key)

def implementation(root):
    g=group(root,'synthesis-place-and-route')
    rect(g,*LAYOUT['implementation'],4.8,'paper','frame',2.4)
    circle(g,1233.2,116.6,40.9,'sky','ocean',2.8)
    path(g,'M1216 78 Q1192 77 1195.4 99 Q1198.8 126.6 1247.8 138.3 L1253.7 120.5 Q1221.3 114.5 1203.6 94.3 Q1194.8 81.9 1216 78Z','paper')
    path(g,'M1217.8 78 Q1194.7 76.9 1195.1 94.4 Q1195 98 1197.2 103',stroke='ocean',sw=1.3)
    path(g,'M1247.4 115.8 l5.6-4.5 26.2 4.8 4.3 5.3 -4.5 26.7 -5.4 4.1 -26.4-4.1 -4.4-6.2Z','ocean')
    label(g,'Quartus');label(g,'Prime')
    path(g,'M1313.2 80.9 Q1318.2 80.9 1331.5 103.1 Q1346.6 97.8 1361.7 103.1 L1361.7 127 1353 165.7 Q1347 167.7 1341.3 166.2 L1321 136Z','aqua')
    path(g,'M1313.2 80.9 Q1319.1 81.4 1331.4 102.7 V120.3 Q1331.3 124.7 1335.8 124.7 H1341.3 V166.1 C1328 162.7 1306.6 142.1 1304.5 133.8 Q1303.7 131.5 1305 129.5 L1310.8 119.9 C1300.7 116.7 1311.3 85.7 1313.2 80.9Z','pink')
    path(g,'M1379.4 80.9 Q1374.4 80.8 1361.8 102.7 V120.3 Q1362 124.7 1357.9 124.7 H1353 V166 C1365.5 162.6 1386 143 1388.8 133.6 Q1389.4 131.9 1388.5 129.8 L1382.5 119.8 Q1391.6 116 1379.4 80.9Z','blue')
    rect(g,1343.5,100.8,8.5,17.7,1,'violet')
    for x,y,w,h,r,c in [(1250.5,209.5,83,85.3,6,'black'),(1249,207.8,82.1,84.9,5.2,'olive'),(1253.1,212.1,74,76.7,2.4,'paper')]:
        rect(g,x,y,w,h,r,c)
    text(g,'Vivado™ HLS',1258,226.2,9.9,'compact',font_weight='bold')
    for d,c in [('M1279.6 231.3 l18.5 12.1 2.9 20.7 -18.3-11.1Z','#dcdc64'),
                ('M1282.7 253 l.2 21 -15.5 14 v-21.5Z','olive'),
                ('M1282.7 274 l18.3-10 19.9 9.1 -18.6 9.2Z','#e5e793')]:path(g,d,c)
    label(g,'Synthesis');label(g,'Place & Route')

def fpga(root):
    g=group(root,'fpga-device')
    for i in range(7):
        x=1567.8+13.5*i;y=147.4+13.55*i
        for a,b in [(109.3,120.2),(255.7,266.7)]:line(g,x,a,x,b,'black',5.6,True)
        for a,b in [(1530,1541),(1675.7,1686.7)]:line(g,a,y,b,y,'black',5.6,True)
    path(g,'M1612.7 131.1 H1556.5 Q1551.4 131.1 1551.4 136.5 V239.9 Q1551.4 245 1556.5 245 H1571',stroke='black',sw=5.7,stroke_linecap='round')
    path(g,'M1623.4 131.1 H1659.5 Q1665 131.1 1665 136.5 V239.9 Q1665 245 1659.5 245 H1581.6',stroke='black',sw=5.7,stroke_linecap='round')
    label(g,'FPGA')

def draw():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    defs=element(root,'defs')
    bead=element(defs,'radialGradient',id='bead',cx='.32',cy='.23',r='.8')
    for t,c in [(0,'#f2f2f2'),(.4,'#9970eb'),(1,'#3604a8')]:element(bead,'stop',offset=t,stop_color=c)
    rect(root,0,0,w,h,fill='paper')
    g=group(root,'compilation-routes')
    arrow(g,316.3,127.8,428.8,80,'rtl',42.5,45)
    arrow(g,316.3,246.5,428.8,294.6,'hls',42.5,45)
    path(g,'M772.7 72.7 H1068.9 Q1089.2 72.7 1089.2 93 V108 Q1089.2 125.2 1103.6 128.8 H1130',stroke='rtl',sw=8.4)
    arrow(g,1104.4,128.8,1165.9,128.8,'rtl',41.5,46)
    arrow(g,1079.1,254.5,1165.9,254,'hls',41.5,46)
    arrow(g,753.7,310.8,843.6,310.8,'hls',41.5,46)
    arrow(g,1412,188.7,1515,188.5,'ink',41.4,46)
    path(g,'M570.9 239.4 C545.3 215.4 542.1 177.1 560.9 149.4',stroke='optimization',sw=6.1)
    arrow(g,559.8,151.5,578.1,127,'optimization',30.8,34,6)
    path(g,'M646 131 C672.3 155.5 678.7 191.6 659.5 222.7',stroke='optimization',sw=6.1)
    arrow(g,662.6,218.2,645.4,243.4,'optimization',30.8,34,6)
    label(g,'RTL')
    for component in (network,da_logo,optimizations,hls_logo,backend_panel,implementation,fpga):component(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    draw()
