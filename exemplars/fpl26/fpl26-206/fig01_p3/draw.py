"""Recreate the SkipOPU framework and accelerator overview in figure coordinates."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(white='#ffffff', black='#000000', peach='#ffe6cc', pink='#f8cecc',
               green='#d5e8d4', blue='#dae8fc', redline='#b85450', gray='#818181',
               orange='#d79b00', lime='#cbdb2a', load='#93a1ad', store='#fff2cc',
               nonlinear='#ec8f9c', reduction='#00aaad', element='#77ced9',
               active='#1ab0bb', skipped='#b8b8b8', buffer='#f5f5f5')
FONTS = dict(serif='Liberation Serif', sans='Liberation Sans', symbol='DejaVu Serif')
LAYOUT = dict(width=1822, height=1015, flow_x=528.25, card_x=992.5, card_width=279)
svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(LAYOUT['width']), height=str(LAYOUT['height']),
                 viewBox='0 0 {width} {height}'.format(**LAYOUT))
g = svg


def node(tag, parent=None, **attrs):
    return ET.SubElement(g if parent is None else parent, tag,
                         {k.replace('_','-'): str(v) for k,v in attrs.items() if v is not None})


def group(name):
    global g
    g = node('g', svg, id=name)


def color(key):
    return PALETTE.get(key, key)


def box(x,y,w,h,fill='white',stroke='black',sw=1.6,r=0,**style):
    return node('rect',x=x,y=y,width=w,height=h,rx=r,fill=color(fill),stroke=color(stroke),
                stroke_width=sw,**style)


def path(d,stroke='black',sw=1.5,fill='none',**style):
    return node('path',d=d,stroke=color(stroke),stroke_width=sw,fill=color(fill),**style)


def wire(points,arrow=True,sw=1.4,stroke='black'):
    d='M'+' L'.join(f'{x},{y}' for x,y in points)
    path(d,stroke,sw,marker_end='url(#tip)' if arrow else None)


def label(x,y,s,size=19,font='serif',anchor='middle',bold=False,italic=False,fill='black',**attrs):
    t=node('text',x=x,y=y,font_family=FONTS[font],font_size=size,text_anchor=anchor,
           font_weight='bold' if bold else None,font_style='italic' if italic else None,
           fill=color(fill),**attrs)
    if isinstance(s,str):
        t.text=s
    else:
        for part,style in s:
            node('tspan',t,**style).text=part
    return t


def mathsub(x,y,base,sub,size=24):
    label(x,y,[(base,{}),(sub,{'font_size':size*.7,'dy':size*.17})],size,italic=True)


def cell(x,y,w,h,title,r=6,fill='white',stroke='black',size=19):
    box(x,y,w,h,fill,stroke,r=r)
    label(x+w/2-.7,y+h/2+size*.33+(1 if title=='ROPE' else -.65),title,
          size if title=='ROPE' else size*.98)


def setup():
    defs=node('defs')
    marker=node('marker',defs,id='tip',viewBox='0 0 10 8',refX=9,refY=4,
                markerWidth=7,markerHeight=5.6,orient='auto')
    node('path',marker,d='M0 0 L10 4 L0 8 L2.6 4 Z')
    for name,colors,horiz in [('challenge-arrow',['#ffffff','#f36464'],False),
                              ('hardware-arrow',['#f7f7f7','#898989'],True)]:
        grad=node('linearGradient',defs,id=name,x2='100%' if horiz else '0%',
                  y2='0%' if horiz else '100%')
        for i,c in enumerate(colors):
            node('stop',grad,offset=i,stop_color=c)
    box(0,0,LAYOUT['width'],LAYOUT['height'],'white','none')
    group('page-labels')
    label(17.8,46,'SkipOPU',37,anchor='start')
    label(1795,46,'3',34)
    label(98,165,'(a)',37)
    label(976.5,157,'(b)',37)


def framework():
    group('framework-enclosures')
    for y,h,r in [(174.4,99.3,15),(282,541.2,30),(883.5,94.5,12)]:
        box(125.7,y,805.1,h,'none',r=r,stroke_dasharray='12.5 12.3')
    for x,y,s in [(922,200,'Token Embedding'),(922.8,310,'Transformer Block'),(905,908,'LM Head')]:
        label(x,y,s,21.65,bold=True,anchor='end')
    path('M114 289.7 H110 Q104.5 289.7 104.5 304 V536 Q104.5 556 100 556 H96 M100 556 Q104.5 556 104.5 575 V810 Q104.5 823 109 823 H114')
    label(79,563,'N',23,italic=True)
    group('submodule-detail-links')
    for d in ['M400 323 L451 434','M400 797 L451 492','M606 690 L655 323','M606 748 L655 797']:
        path(d,'#b8b8b8',2.2,stroke_dasharray='2.5 5.5',stroke_linecap='round')
    group('routed-transformer')
    x=LAYOUT['flow_x']
    for y,end in [(252,322),(364,378),(419,434),(492,506),(547,578),(620,634),
                  (674,690),(748,762),(803,838),(879,902),(942,993)]:
        wire([(x,y),(x,end)])
    for y,h,title,fill,border in [(323,40.5,'Router','white','black'),(378.8,40.3,'RMSNorm','white','black'),
                                 (434.5,57.6,'MHA','peach','orange'),(507.3,40.2,'Residual','white','black'),
                                 (578.6,40.3,'Router','white','black'),(634.3,40.2,'RMSNorm','white','black'),
                                 (690,57.5,'FFN','pink','redline'),(762.8,40.3,'Residual','white','black')]:
        cell(450.9,y,155,h,title,8 if h>50 else 6,fill,border)
    wire([(x,368),(636.8,368),(636.8,527.5),(606.5,527.5)])
    wire([(x,623.7),(420,623.7),(420,783),(450,783)])
    cell(420,196.2,216.6,55.7,'Text Input',8)
    cell(373.4,838.7,309.7,40.3,'Final RMSNorm',5)
    cell(373.4,902.1,309.7,40.2,'Linear & Softmax',5)
    label(534,963.5,'Token selection',18.55,anchor='start')


def attention():
    group('multihead-attention')
    box(144.1,323,255.9,474,'peach','orange',1.5,14)
    for x,sub in [(193.8,'Q'),(271.2,'K'),(348.8,'V')]:
        wire([(271.2,323),(271.2,337),(x,337),(x,363)])
        box(x-23.2,363.6,46.4,37.5,r=5)
        mathsub(x-1.7,387.6,'W',sub,24.7)
        if sub!='V':
            wire([(x,401.2),(x,415.9)])
            cell(x-23.2,416.2,46.4,26,'ROPE',3,size=15.5)
            wire([(x,442.2),(x,454.8)])
        else:
            wire([(x,401.2),(x,628)])
    for x,y,w in [(152,464,159.5),(202.3,639,155.5)]:
        for dx in [9.4,6.2,3.1,0]:
            box(x+dx,y-dx,w,93,r=14)
    label(229,518.6,[('Q K',{}),('T',{'dy':-10,'font_size':18})],27,italic=True)
    label(278.6,693.5,'SV',27.7,italic=True)
    wire([(232,557),(232,572.6)])
    cell(152,573.1,159.5,39,'Softmax',5)
    wire([(232,612.2),(232,627.6)])
    wire([(280.5,732),(280.5,746.8)])
    box(167.6,747.2,227.7,37.3,r=5)
    mathsub(279,772.6,'W','O')
    path('M325 538 Q331 542 323 547 Q320 549 320 552 Q317 551 315 555 Q310 561 307 556')
    label(333,563,'H',23,italic=True)
    path('M218 626 Q213 622 209 630 Q206 635 203 635 Q205 637 201 640 Q196 644 202 646')
    label(192,636,'H',23,italic=True)


def ffn():
    group('feed-forward-network')
    box(654.5,323,255.6,474,'pink','redline',1.5,13)
    wire([(782.2,324.5),(782.2,405)])
    wire([(782.2,360.2),(680,360.2),(680,501.1),(707.5,501.1)])
    wire([(856,428.5),(890.5,428.5),(890.5,638.3),(868.6,638.3)])
    for y,sub in [(406.7,'up'),(484,'gate'),(688.5,'down')]:
        d='M735 0 H829 Q843 0 852 14 L868 38 Q874 46.5 861 46.5 H704 Q690 46.5 697 36 L712 13 Q721 0 735 0 Z'
        path(d,fill='white',transform=f'translate(0 {y+46.5 if sub=="down" else y}) scale(1 {-1 if sub=="down" else 1})')
        mathsub(781,y+29,'W',sub,24)
    for y,y2 in [(531,558),(593,621.5),(655,688),(735.1,782.4)]:
        wire([(782 if y!=531 else 780.8,y),(782 if y!=531 else 780.8,y2)])
    box(696.8,558.6,170.7,34,r=5)
    label(781,580,'SILU',20,italic=True)
    box(696.8,621.9,170.7,32.5,r=4)
    mathsub(720.2,643,'X','up',20)
    label(761,643,'⊙',18,font='symbol')
    label(815.5,643,[('SILU(X',{}),('gate',{'dy':3,'font_size':13}),
                     (')',{'dy':-3})],20,italic=True)

CHALLENGES = [
    (265.5,'1. Nonlinear OP Inefficiency',['Long latency incurred with much','smaller GFLOPs']),
    (513.5,'2. Hybrid Precision',['Expensive FP arithmetic and','extra cost for hybrid precision']),
    (761.5,'3. Irregular HBM Access',['Cross-layer access for KV','entries not updated in the prefill'])]
SOLUTIONS = [
    (399,[('Nonlinear OP ','Decoupling',' &'),('','Parallelization','')]),
    (646.6,[('DSP ','Overpacking',' with'),('truncation & ','BFP',' Adder Tree')]),
    (894.5,[('KV ','Invariance',' Buffer for'),('Skipped Tokens','','')])]


def broad_arrow(x,y,down=False):
    d=('M-10.5 0 H10.5 V19 H23 L0 46.5 L-23 19 H-10.5 Z' if down else
       'M0 -10.5 H19 V-23 L46.5 0 L19 23 V10.5 H0 Z')
    path(d,'#b8b8b8',.6,'url(#challenge-arrow)' if down else 'url(#hardware-arrow)',
         transform=f'translate({x} {y})')


def comparison_cards():
    group('challenge-solution-headings')
    box(1023.7,179.2,681.3,62.2,'blue','#6c8ebf',1.4,9,stroke_dasharray='1.5 1.5')
    for x,w,bg,s in [(1055,247.5,'peach','Challenges for SkipGPT'),(1426.4,247.6,'green',
                    [('Solutions in ',{}),('SkipOPU',{'font_style':'italic','text_decoration':'underline'})])]:
        box(x,188.5,w,46.5,bg,'none',r=7)
        label(x+w/2-.7,217.4,s,18.62,bold=True)
    x,w=LAYOUT['card_x'],LAYOUT['card_width']
    mid=x+w/2
    for index,((y,title,lines),(sy,solutions)) in enumerate(zip(CHALLENGES,SOLUTIONS),1):
        group(f'challenge-and-solution-{index}')
        broad_arrow(mid,y+87,True)
        for top,bg in [(y,'peach'),(sy,'green')]:
            box(x,top,w,87,bg,'#b8b8b8',.55,13)
        label(mid-.45,y+27.6,title,21.68,bold=True)
        underline_width = [262,180,230][index-1]
        wire([(mid-.7-underline_width/2,y+29.8),
              (mid-.7+underline_width/2,y+29.8)],False,1.45)
        for i,s in enumerate(lines):
            label(mid-.7,y+51.8+i*21.6,s,18.5,'sans',fill='gray')
        for i,(before,emphasis,after) in enumerate(solutions):
            label(mid-(2 if before=='Skipped Tokens' else .65),sy+36.4+i*26.4,[(before,{}),(emphasis,{'fill':'red'}),(after,{})],
                  21.65,bold=True,italic=True)


def sans(x,y,s,size=19,**style):
    return label(x,y,s,size,'sans',**style)


def scheduling():
    group('operation-legend')
    for x,color_,name in [(1302.5,'blue','Router'),(1380,'lime','MM'),(1440.5,'nonlinear','Nonlinear'),
                          (1537.8,'reduction','Reduction'),(1640,'element','Elt-wise')]:
        box(x,247.4,15.4,15.4,color_,'#999999',.35)
        sans(x+16.8,260.4,name,15.45,anchor='start')
    group('execution-schedules')
    for y in [293,409.3]:
        for dy,s in [(0,'DMA'),(34,'PE'),(68,'NPE')]:
            sans(1273.8,y+dy-.25,s,18.65,anchor='start')
    def blocks(y,entries):
        for x,w,c,s in entries:
            box(x,y,w,31,c,'#aaaaaa',.35)
            if isinstance(s,list) or s=='SV':
                label(x+w/2-.5,y+22.6,s,24,italic=True)
            else:
                sans(x+w/2-.65,y+20.7,s,18.65)
    qkt=[('QK',{}),('T',{'dy':-8,'font_size':16})]
    blocks(272,[(1326,34,'load','LD'),(1363,34,'load','LD'),(1400,34,'store','ST'),
                (1437.5,15.5,'load','L'),(1460.5,15.5,'load','L'),(1510,15.5,'load','L'),
                (1592,34,'load','LD')])
    blocks(306.2,[(1326,34,'blue','RT'),(1437.5,96,'lime','QKV GEN'),(1592,34,'blue','RT'),
                  (1630.5,96,'lime','QKV GEN')])
    blocks(340.2,[(1363,34,'nonlinear','NM'),(1592,34,'reduction','R'),(1630.5,15.5,'element','E'),
                  (1654,15.5,'element','E'),(1703.5,15.5,'element','E')])
    blocks(388.4,[(1318,27.7,'load','LD'),(1423.5,27.7,'store','ST')])
    blocks(391.2,[(1454.3,14,'load','L'),(1486.8,14,'load','L'),(1503,28,'store','ST')])
    blocks(389.7,[(1584,28,'load','LD'),(1613.8,14,'store','S'),(1646.5,14,'store','S'),
                  (1665,14,'load','L'),(1697.5,14,'load','L'),(1714.3,28,'store','ST')])
    blocks(422.3,[(1321.1,74.3,'lime',qkt)])
    blocks(423.6,[(1454.3,74,'lime','SV'),(1587.2,74.5,'lime',qkt),(1664.6,74.5,'lime','SV')])
    blocks(456.4,[(1395.4,27.7,'nonlinear','SM')])
    blocks(457.8,[(1612.2,13.6,'reduction','R'),(1644.8,13.6,'reduction','R'),
                  (1666.3,13.6,'element','E'),(1698.9,13.6,'element','E')])
    for x,y in [(1489,301),(1682,369),(1476,419),(1636,419),(1687,419),(1634,459),(1689,459)]:
        sans(x,y,'...',18)
    broad_arrow(1537.5,321.6)
    broad_arrow(1531.3,437.6)
    label(1537,479,'~ 0 runtime',18.6,fill='red')


def rotated(x,y,s,size):
    sans(x,y,s,size,transform=f'rotate(90 {x} {y})')


def dsp(x,y):
    box(x,y,46.4,46.4,r=0)
    sans(x+22.6,y+28.45,'DSP',18.65)


def adder(x,y):
    node('circle',cx=x,cy=y,r=15.5,fill='white',stroke='black',stroke_width=.8)
    path(f'M{x-2} {y-11} h4 v9 h10 v4 h-10 v9 h-4 v-9 h-10 v-4 h10 Z','#777777',.7,'white')


def hybrid_precision():
    group('hybrid-precision-baseline')
    for y in [521.3,642.1]:
        dsp(1348.9,y)
        wire([(1335.9,y+23),(1348.8,y+23)],sw=1)
        path(f'M1323.2 {y-3.5} l12.5 15 v24 l-12.5 15 Z',sw=.9,fill='white')
        for dy,s,ex in [(11,'FP',1323),(34,'INT',1297.8)]:
            wire([(1277,y+dy),(ex,y+dy)],sw=1)
            sans(1274,y+dy-5.65,s,12.4,anchor='start')
        box(1298,y+18.5,15.5,31,sw=.7)
        rotated(1301,y+34,'cast',12.5)
        wire([(1313.5,y+34),(1323,y+34)],sw=1)
        wire([(1371.6,y-20),(1371.6,y)],sw=1)
        sans(1376.5,y-11.5,'FP',13,anchor='start')
        wire([(1372,y+46.4),(1372,y+65)],sw=1)
        adder(1372,y+80.5)
    wire([(1339.7,482.4),(1339.7,601.7),(1355.8,601.7)],sw=1)
    sans(1329,598,'FP',13)
    wire([(1387.7,601.7),(1418.4,601.7),(1418.4,722.5),(1388,722.5)],sw=1)
    sans(1376.5,581,'FP',13,anchor='start')
    broad_arrow(1421.5,622)
    for y,s,sz in [(561,'Section 4.2.3',11),(580,'LUT',17),(600,'57% ↓',19)]:
        label(1401,y,s,sz,anchor='start',fill='red')
    group('overpacked-dsp-pipeline')
    for y in [524.3,598.7,693.1]:
        dsp(1502.1,y)
        for dy in [11.5,34.8]:
            wire([(1471.5,y+dy),(1502,y+dy)],sw=1)
            sans(1476,y+dy+(-8.7 if dy<15 else 14),'FP/INT',12.4)
        wire([(1525.4,y-20),(1525.4,y)],sw=1)
        sans(1538 if y<690 else 1512,y-12,'FP',13)
        for dy in [5.5,38]:
            for offset,c in [(0,'redline'),(3,'#82b366')]:
                wire([(1549,y+dy+offset),(1570,y+dy+offset)],sw=.65,stroke=c)
    sans(1523,658,'...',18)
    for x,w,title in [(1571.8,31,'BFP Converter'),(1616.5,72,''),
                      (1698.9,31,'Exp Adjustment & Norm')]:
        for dx,dy,c,edge in [(4.5,-4.5,'pink','redline'),(0,0,'green','#82b366')]:
            box(x+dx,523.4+dy,w,217.5,c,edge,1.6,10 if not title else 5)
        if title:
            rotated(x+w/2-6.4,632.2,title,18.6)
    for x,y,ey in [(1604,565,565),(1604,640,640),(1604,734,734),(1689,632,632)]:
        for offset,c in [(0,'redline'),(3,'#82b366')]:
            wire([(x,y+offset),(x+11,ey+offset)],sw=.65,stroke=c)
    for dx,c in [(0,'#82b366'),(5,'redline')]:
        path(f'M{1587+dx} {522+dx} v-10 q0 -14 14 -14 h100 q13 0 13 12 v12',
             c,.6,marker_end='url(#tip)',transform=f'translate(0 {-dx})')
    for y in [599.7,621.5,643.8,666]:
        wire([(1631,y),(1652.7,611 if y<632 else 654),(1675.8,632.4)],False,.75,'#888888')
    for x,y in [(1631,599.7),(1631,621.5),(1631,643.8),(1631,666),(1652.7,611),
                (1652.7,654),(1675.8,632.4)]:
        node('circle',cx=x,cy=y,r=4.5,fill='white',stroke='#777777',stroke_width=.8)
    label(1655,511,'e₀ᵐᵃˣ, e₁ᵐᵃˣ',15,italic=True)
    label(1554,689,'e₀, e₁',15,italic=True)
    label(1563,753,'m₀, m₁',15,italic=True)


def memory():
    group('token-storage-legend')
    for x,c,s in [(1312.2,'active',"Unskipped Tokens' KV"),(1515.3,'skipped',"Skipped Tokens' KV")]:
        box(x,761.5 if c=='active' else 762.9,15.4,15.4,c,sw=1)
        sans(x+17,772.8,s,12.35,anchor='start')
    for index,(x,pins,bx,bw,by) in enumerate([
        (1287,[1302.5,1342.5,1424.3],1292.7,159.2,857.5),
        (1500.9,[1517,1556.5,1638.1],1509.2,227,858.8)]):
        group(['irregular-hbm-access','kv-invariance-buffer'][index])
        cell(x,784.5,151.7,24.8,'',3)
        sans(x+75.2,802.1,'HBM',18.6)
        box(bx,by,bw,124.1,'buffer','#666666',1,18,stroke_dasharray='4 3')
        for pin in pins:
            path(f'M{pin-6.4} 809.5 v32 h-9 l15.4 16.1 l15.4 -16.1 h-9 v-32 Z',fill='white')
            rotated(pin-4.2,826,'AXI',12)
        if index:
            sans(1596,847,'...',18)
        for col,c in enumerate([['active','active','skipped','active','skipped'],
                                ['active']*5+['skipped']*3][index]):
            xx=(1316.5 if not index else 1531.7)+col*15.4+(40 if index and col>=5 else 0)
            box(xx,866.2 if not index else 870,15.4,93,c,sw=.9)
        sans(bx+bw-18,by+116.5 if not index else by+118.8,'KER Buffer',15.5,anchor='end')
    group('memory-transfer-annotations')
    box(1662.8,784.6,77.5,21.6,sw=.7)
    box(1658.4,789.2,77.5,21.5,sw=.7)
    sans(1697,805.4,'URAM Cache',10.9)
    path('M1691.7 816.3 C1669 809 1661 832 1671 848.4 M1666.2 845 L1671.4 848.4 L1671.6 842.8 M1678.3 853.2 C1702 859.2 1710.1 836.4 1700.1 821.7 M1700.6 827 L1699.6 821.4 L1705.1 822.9',sw=3.6,stroke_linecap='round',stroke_linejoin='round')
    for y,t in [(833.5,'On-chip'),(847,'transfer')]:
        label(1710,y,t,12.7,anchor='start')
    path('M1353.5 866.3 Q1354 836 1414.8 835.8','redline',.9,marker_end='url(#tip)')
    for y,t in [(821,'break burst'),(833,'locality')]:
        label(1377.5,y,t,13,fill='#cc0000')
    broad_arrow(1456.2,871.2)
    for y,t,sz in [(913,'BW',17),(935,'1.6× ↑',18),(953,'Section 5.5',11)]:
        label(1481,y,t,sz,fill='red')


def main():
    setup()
    framework()
    attention()
    ffn()
    comparison_cards()
    scheduling()
    hybrid_precision()
    memory()
    ET.indent(svg)
    # Mixed text/tspan content must keep its spaces across SVG renderers.
    for t in svg.iter('text'):
        if len(t):
            t.text=None
            for span in t:
                span.tail=None
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',
                              xml_declaration=True)


if __name__=='__main__':
    main()
