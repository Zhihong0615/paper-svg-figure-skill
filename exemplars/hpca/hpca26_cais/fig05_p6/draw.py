"""CAIS switch microarchitecture. Run with python3 draw.py (standard library)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#000000", white="#FFFFFF", port="#FFF2CC", panel="#F4F8FC",
               unit="#DEEBF7", signal="#5B9BD5", border="#4472C4")
FONTS = dict(label="Liberation Serif", heading="Liberation Serif")
LAYOUT = dict(canvas=(1083, 1229), switch=(250.67,22.01,550.1,339.57),
              port=(46.72,381.72,897.55,825.3), merge=(101,575.7,809.2,459))
# Bounds are in reference pixels. Text positions are typographic baselines.
GPU_BOXES = [(22.55,34.09,146.25,79.16),(877.2,32.78,134.16,77.84),
             (22.55,272.98,146.25,79.18),(875.88,275.7,134.17,77.8)]
PORT_BOXES = [(260.02,32.73,140.88,80.56),(654.49,32.73,140.88,80.56),
              (257.34,270.32,142.21,80.49),(651.79,270.32,140.88,80.49)]


# Optical centering offsets (pixels) and width ratios for the reference lettering.
TEXT_METRICS = {
    'GPU 0': (-0.87, 0, 1.025),
    'Port 0': (2.87, -0.25, 0.981),
    'GPU 1': (-2.25, 0.24, 1.022),
    'Port 1': (2, -0.12, 0.994),
    'GPU 2': (-0.88, 0.12, 1.022),
    'Port 2': (-1.12, 0.25, 0.987),
    'GPU 3': (-2.75, -1.37, 1.012),
    'Port 3': (1.25, -0.5, 0.975),
    'Switch': (0.75, 0.12, 1.028),
    'Table': (0.38, -0.25, 1.044),
    'Arbiter': (-0.87, -0.25, 1.006),
    'Port': (-0.5, 0, 1.028),
    'Route': (-1.25, -0.88, 1),
    'Ingress': (-0.375, -0.625, 1.002),
    'RX': (-0.75, -0.62, 1.031),
    'Egress': (-0.62, 0.75, 0.997),
    'Resp': (2, -0.12, 1.009),
    'Merge Unit': (-0.255, -0.125, 1.02),
    'To Merge Unit': (1.245, -0.31, 1.012),
    'miss': (0.5, 0.25, 0.991),
    '3': (0.75, -0.37, 0.978),
    '4': (0.5, -0.5, 1.031),
    '2': (0.12, 0, 0.963),
    'Valid': (0.25, -1, 1.059),
    'Load': (0.5, 0.88, 1),
    'Status': (0.25, -0.88, 0.997),
    'Content Array': (-0.13, -0.25, 1.015),
    'Load-Wait': (-3.5, 1, 1.025),
    'Req0 Info': (-0.87, -0.25, 1.003),
    '…': (-0.5, 0.0, 1.003),
    'Load-Ready': (0.88, -1, 1),
    'Vec. ALU': (0.49, -0.25, 1.044),
    'Lookup': (-0.38, -0.5, 1),
    'Merging': (0, -0.75, 1.01),
    'dout': (-0.5, 0, 1),
    'hit': (1, 0, 0.994),
    'ptr': (0.5, -0.12, 1.003),
    'Is Load': (0.75, -0.12, 1),
    'query': (0.88, -0.5, 1.007),
    'Content': (-0.25, -0.5, 1),
    'Pkt Data': (0.75, -0.12, 1.003),
    '1': (0.5, -0.5, 1.062),
    '5': (0.88, 0, 0.981),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent,'g',id=name)


def box(g, bounds, fill='white', w=4, radius=0, stroke='ink', dash=None):
    x,y,width,height=bounds
    r=element(g,'rect',x=x,y=y,width=width,height=height,rx=radius,
              fill=PALETTE[fill],stroke=PALETTE[stroke],stroke_width=w)
    if dash:
        r.set('stroke-dasharray',dash)
    return r


def label(g, x, baseline, value, size=28, style='label', color='ink'):
    dx, dy, stretch = TEXT_METRICS.get(value, (0, 0, 1))
    x += dx
    baseline += dy
    node=element(g,'text',x=x,y=baseline,text_anchor='middle',font_size=size,
                 font_family=FONTS[style],fill=PALETTE[color])
    if stretch != 1:
        node.set('transform', f'translate({x} 0) scale({stretch} 1) translate({-x} 0)')
    if style=='heading':
        node.attrib.update({'font-weight':'bold','font-style':'italic'})
    node.set('filter','url(#print-softness)')
    node.text=value
    return node


def wire(g, points, color='ink', arrow=True, dash=None, w=2.68):
    attrs=dict(points=' '.join(f'{x},{y}' for x,y in points),
               stroke=PALETTE[color],stroke_width=w,fill='none')
    if arrow:
        attrs['marker_end']=f'url(#arrow-{color})'
    if dash:
        attrs['stroke_dasharray']=dash
    return element(g,'polyline',**attrs)


def polygon(g, points, fill='white', w=4):
    return element(g,'polygon',filter='url(#shape-softness)',points=' '.join(f'{x},{y}' for x,y in points),
                   fill=PALETTE[fill],stroke=PALETTE['ink'],stroke_width=w)


def mux(g, x, top, width, height, wide_left, fill='white'):
    inset=width*.59
    a,b=(0,inset) if wide_left else (inset,0)
    polygon(g,[(x,top+a),(x+width,top+b),(x+width,top+height-b),
               (x,top+height-a)],fill)


def device(g, bounds, name, baseline, radius=10, fill='white', size=28):
    box(g,bounds,fill,radius=radius)
    label(g,bounds[0]+bounds[2]/2,baseline,name,size)


def fabric(root):
    g=group(root,'switch-overview')
    box(g,LAYOUT['switch'],radius=20)
    for idx,(gpu,port) in enumerate(zip(GPU_BOXES,PORT_BOXES)):
        p=group(g,f'gpu-port-{idx}')
        device(p,gpu,f'GPU {idx}',gpu[1]+52.6,13,size=38)
        box(p,port,'port',6.7,14)
        label(p,port[0]+port[2]/2,port[1]+(51 if idx<2 else 50),f'Port {idx}',34)
        left,right=(gpu[0]+gpu[2]+2,port[0]+2) if idx%2==0 else (port[0]+port[2]-2,gpu[0]+5)
        y=[77,73.5,315.4,318][idx]
        polygon(p,[(left,y),(left+15,y-16),(left+15,y-8.5),(right-16,y-8.5),
                   (right-16,y-16),(right,y),(right-16,y+17),(right-16,y+8.5),
                   (left+15,y+8.5),(left+15,y+17)])
    label(g,330,202,'Switch',38,'heading')
    for bounds,lines in [
        ((453.21,34.09,142.22,64.43),[(56,'Routing'),(89,'Table')]),
        ((454.6,125.32,142.21,64.47),[(165,'Arbiter')]),
        ((454.6,217.96,140.83,132.86),[(292,'Crossbar')])]:
        box(g,bounds,radius=11)
        for y,s in lines:
            label(g,bounds[0]+bounds[2]/2,y,s)
    g=group(g,'switch-links')
    for x,sign in [(497.7,-1),(553.4,1)]:
        for y1,y2 in [(99,124.5),(190,217)]:
            wire(g,[(x,y2),(x,y1)] if sign<0 else [(x,y1),(x,y2)],dash='8 4')
    # Port control and data links terminate at both ends.
    for xa,xb,bend,start,end in [(401,454,426.7,88.3,246.8),(652,596,624.8,88.4,248.4),
            (401,454,434.9,60.1,142.3),(652,596,613.8,60.2,142.3),
            (401,454,416.4,295,170.4),(651,596,635,295,170.4)]:
        dash='8 4' if bend not in (426.7,624.8) else None
        wire(g,[(bend,start),(xa,start)],dash=dash)
        wire(g,[(bend,start),(bend,end),(xb,end)],dash=dash)
    for a,b in [(400,454),(596,652)]:
        wire(g,[((a+b)/2,322.5),(a,322.5)])
        wire(g,[((a+b)/2,322.5),(b,322.5)])
    zoom=group(root,'port-detail-leaders')
    r=box(zoom,(630.8,24,182.5,99.3),w=2.5,dash='11.85 7.72')
    r.set('fill','none')
    for a,b,phase in [((46.6,387.23),(631,122.95),15.1),((814.33,123),(943.69,396),16.6)]:
        leader=wire(zoom,[a,b],arrow=False,dash='11.45 8.12')
        leader.set('stroke-dashoffset',str(phase))


def port_shell(root):
    g=group(root,'port-datapath')
    box(g,LAYOUT['port'],radius=27)
    label(g,497,417,'Port',38,'heading')
    links=group(g,'port-links')
    for coords in [[(967,479),(908,479)],[(759,479.5),(719,479.5)],
                   [(684,450.87),(349,451.89)],[(381,507),(349,507)],
                   [(315,479.8),(273.5,479.4)],[(565,524),(565,550)],
                   [(701,550),(701,521)],[(181,1061),(181,1101)],
                   [(24.5,1143.3),(164,1144.3)],[(199,1171.54),(646,1172.24)],
                   [(682,1144.8),(763,1144.8)],[(911,1144.8),(974,1144.8)]]:
        wire(links,coords)
    wire(links,[(24.5,533.1),(198,533.1),(198,506.5)],dash='8 3.5')
    for coords in [[(125,479),(74.81,479),(74.81,1088.6),(24.5,1088.6)],
                   [(684,506),(609,506)],[(199,1116.5),(248,1117.2)],
                   [(290.4,1100),(290.4,1075)],[(333,1117.6),(433.6,1117.6)],
                   [(451.5,1117.8),(646,1117.8)]]:
        wire(links,coords,'signal')
    for x,y,w,h,wide in [(315,428,33.5,106,False),(684,427,34.8,105.5,True),
                           (165,1092.5,33.2,105.4,False),(646.3,1093,35.2,104.6,True)]:
        mux(g,x,y,w,h,wide)
    for bounds,name,y in [((125.85,452.83,147.56,53.67),'Route',488.6),
                          ((759.15,452.83,147.61,53.67),'Ingress',488.6),
                          ((967.12,452.83,88.58,53.67),'RX',488.6),
                          ((763.17,1118.48,147.61,53.68),'Egress',1153),
                          ((973.83,1118.48,87.18,53.68),'TX',1155)]:
        device(g,bounds,name,y,9)
    for bounds,name,y in [((522.3,489.7,85.9,33.5),'Resp',514),
                          ((248.7,1100.3,84.5,33.7),'Req',1123)]:
        box(g,bounds,w=2.68)
        label(g,bounds[0]+bounds[2]/2,y,name)
    for x,y,s in [(421,500.5,'From'),(422,534,'Merge Unit'),(554,566,'To Merge Unit'),
                  (713,566,'CAIS Flag'),(172.2,1069.3,'CAIS Flag'),
                  (337.7,1069.3,'To Merge Unit'),(475.9,1069.3,'miss')]:
        label(g,x,y,s)
    for x,y,n in [(97,459,3),(97,498,4),(648,489,3),(538.5,1098.3,2)]:
        badge(g,x,y,n)
    element(g,'circle',cx=443,cy=1117.5,r=7.5,stroke='black',stroke_width=2.6,fill='white')


def badge(g,x,y,n):
    element(g,'circle',cx=x,cy=y,r=13.3,fill=PALETTE['signal'])
    l=label(g,x,y+5,str(n),22,color='white')
    l.set('font-weight','bold')


def tables(g):
    for name,bounds,rows,cols,texts in [
        ('cam-entry',(164.08,695.06,238.84,61.73),[731.2],[(244,695,731.2),(323.79,695,731.2)],
         [(205,721,'Valid'),(284,721,'Addr'),(365,721,'Load'),(287,750,'……')]),
        ('merging-entry',(457.93,587.68,429.37,171.8),[625,661.7,698.2,734.9],
         [(604.14,587.6,734.9),(690,587.6,734.9),(812.12,661.7,698.2),(852.4,661.7,698.2)],
         [(530,615,'Status'),(647,616,'Count'),(786,616,'Content Array'),
          (530,652,'Reduction'),(786,652,'Data (128B)'),(530,691,'Load-Wait'),
          (749.5,691,'Req0 Info'),(833,684,'…'),(869,684,'…'),(530,725,'Load-Ready'),
          (786,726,'Data (128B)'),(665,750,'……')])]:
        t=group(g,name)
        x,y,w,h=bounds
        box(t,bounds,'port',2.6)
        if name == 'merging-entry':
            # The column partitions have independently ruled horizontal borders.
            for left, right, rules in [
                (x, 604.14, [(625.24,2.7),(660.14,2.7),(697.78,2.7),(734.62,4.02)]),
                (604.14, 690.05, [(623.94,2.7),(661.52,2.7),(697.78,2.7),(734.62,4.02)]),
                (690.05, x+w, [(624.58,4.02),(661.52,2.7),(735.3,2.7)])]:
                for yy, weight in rules:
                    wire(t, [(left,yy),(right,yy)], arrow=False, w=weight)
            wire(t,[(690.05,698.44),(812.12,698.44)],arrow=False,w=4.02)
            wire(t,[(812.12,699.07),(x+w,699.07)],arrow=False)
        else:
            for yy in rows:
                wire(t,[(x,yy),(x+w,yy)],arrow=False)
        for xx,top,bottom in cols:
            wire(t,[(xx,top),(xx,bottom)],arrow=False,w=4.02 if xx==244 else 2.68)
        for xx,yy,s in texts:
            label(t,xx,yy,s)
    for points in [[(164,758),(279,799)],[(402.7,764),(402.7,794)],
                   [(458,764),(458,798)],[(887,764),(582,805)]]:
        wire(g,points,arrow=False,dash='11.45 8.12')


def merge_unit(root):
    g=group(root,'merge-unit')
    x,y,w,h=LAYOUT['merge']
    box(g,(x,y,w,h),'panel',w=0)
    # Each ruled side begins at its measured dash phase.
    for a,b,phase in [((x,y),(x+w,y),0.55),((x,y+h),(x+w,y+h),9.2),
                      ((x,y),(x,y+h),0.0),((x+w,y),(x+w,y+h),7.5)]:
        line=wire(g,[a,b],'border',arrow=False,dash='11.85 7.72')
        line.set('stroke-dashoffset',str(phase))
    label(g,263,645.5,'Merge Unit',38,'heading')
    tables(g)
    links=group(g,'merge-unit-links')
    for coords in [[(246,850.8),(279.5,850.8)],[(199,876),(228.4,876)],
                   [(405,822.6),(456.5,822.6)],[(405,880.8),(456.5,880.8)],
                   [(307.8,910.7),(307.8,970)],[(373.3,971),(373.3,911)],
                   [(249.4,997.3),(279.7,997.3)],[(401.5,980.2),(486.2,980.2),(486.2,911)],
                   [(583,869.6),(621.7,869.6)],[(640.5,860.4),(679.6,860.4)],
                   [(715,831.6),(744.5,831.6)],[(747.4,1002.3),(714.2,1002.3)],
                   [(680,975.2),(539.5,975.2),(539.5,911)],[(630.8,903.2),(630.8,997.5),(401.5,997.5)],
                   [(401.4,1015.7),(442.5,1015.7),(442.5,1109)]]:
        wire(links,coords,'signal')
    for coords in [[(200.2,841.2),(228.4,841.2)],[(715,886.9),(783.3,886.9),(783.3,927)],
                   [(841.6,900.8),(841.6,927)],[(748,947.6),(714.4,947.6)]]:
        wire(links,coords)
    for x,y,w,h,split in [(228.6,814.5,17.4,69.9,868),(621.7,836.1,18.6,66.8,884.5)]:
        box(g,(x,y,w,h),'unit',2.6)
        wire(g,[(x,split),(x+w,split)],arrow=False)
    wire(g,[(260.3,853.6),(260.3,909.6)],arrow=False,dash='6 3',w=1.3)
    mux(g,680,808,34.8,105.7,False,'unit')
    mux(g,680,923.9,33.9,105.8,False,'unit')
    device(g,(748.39,927.91,134.22,40.26),'Vec. ALU',958,7)
    for name,bounds,strings in [
        ('cam-lookup',(280.15,791.02,124.78,119.43),[(340.6,816,'CAM'),(340.6,849.4,'Lookup'),
                                             (340.6,883,'Table'),(374.8,903,'ctrl')]),
        ('merging-table',(457.23,792.33,124.81,118.12),[(520,818.6,'Merging'),(520,852,'Table'),
                           (552,880.2,'dout'),(488.5,905.4,'ctrl'),(544.6,905.4,'din')]),
        ('control-unit',(280.15,970.86,120.75,53.7),[(339.5,1005,'Ctrl Unit')])]:
        block=group(g,name)
        box(block,bounds,'unit',4,5 if name=='control-unit' else 9)
        for x,y,s in strings:
            label(block,x,y,s)
    for x,y,s in [(429.8,809,'hit'),(430.3,903,'ptr'),(167.2,848.2,'Addr'),
                  (153.4,885.6,'Is Load'),(248.6,921.7,'query'),(249.8,955.1,'content'),
                  (204.7,1003.8,'Is Resp'),(628.7,830.7,'Content'),(660,927,'Cnt'),
                  (801,842,'To Route'),(845,899,'Pkt Data'),(804.7,991.6,'From'),
                  (804.7,1025.1,'Ingress')]:
        label(g,x,y,s)
    for x,y,n in [(261,823.2,1),(429.8,841.5,4),(356.8,938.6,2),(393.7,939.6,5),
                  (466.1,939.6,2),(501.7,940.2,5),(593.5,959.6,3),(522.4,1014.5,5),
                  (734.2,856.3,4)]:
        badge(g,x,y,n)


def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                    viewBox=f'0 0 {w} {h}')
    defs=element(root,'defs')
    for color in ('ink','signal'):
        m=element(defs,'marker',id=f'arrow-{color}',orient='auto',refX=15,refY=8.3,
                  markerWidth=15,markerHeight=16.6,markerUnits='userSpaceOnUse',overflow='visible')
        element(m,'path',d='M 0 0 L 15 8.3 L 0 16.6 L 5.8 8.3 Z',fill=PALETTE[color])
    element(root,'rect',width=w,height=h,fill=PALETTE['white'])
    softness=element(defs,'filter',id='print-softness',x='-20%',y='-25%',width='140%',
                     height='150%',color_interpolation_filters='sRGB')
    element(softness,'feGaussianBlur',stdDeviation=0.58)
    edge=element(defs,'filter',id='shape-softness',color_interpolation_filters='sRGB')
    element(edge,'feGaussianBlur',stdDeviation=.44)
    drawing=group(root,'architecture')

    element(drawing,'rect',width=w,height=h,fill=PALETTE['white'])
    fabric(drawing)
    port_shell(drawing)
    merge_unit(drawing)
    for block in drawing.iter('g'):
        if block.get('id') in {'port-links','switch-links','merge-unit-links','port-detail-leaders'}:
            block.set('filter','url(#print-softness)')
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
