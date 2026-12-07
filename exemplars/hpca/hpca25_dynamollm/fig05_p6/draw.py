"""Editable vector reconstruction of DynamoLLM Figure 5 (supplied crop)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000", "paper": "#ffffff", "boundary": "#042433",
    "storage": "#f2cfed", "cluster": "#bfbfbf", "prediction": "#f2f2f2",
    "pool": "#f6c6ad", "pool_profile": "#fbe3d6",
    "instance": "#b4e5a1", "instance_profile": "#d9f2d0",
}
FONTS = {"label": "Liberation Serif", "device": "Liberation Sans"}
LAYOUT = {
    "canvas": (2110, 606), "crop_top": 20, "font_size": 32.6,
    "dash": "13.02 9.77",
    # Pool manager frame, inset profile and its label origin, then heading.
    "managers": [
        ("ss", (320.9,147.1,269.4,116.9), (336.4,164.7), (344,199), (254.5,136)),
        ("mm", (956,145.7,269.4,116.7), (971.5,165), (979.6,197.8), (889,134)),
        ("ll", (1702.7,147.5,269.6,116.9), (1716.7,165), (1726.1,199), (1636.5,137)),
    ],
    "pools": [
        ("SS", (231.3,315,322.4,172.7), (230.9,530)),
        ("MM", (667.4,315,711.2,172.7), (661.4,530)),
        ("LL", (1475.6,294.6,612.5,193.1), (1844,530)),
    ],
    "instances": [
        ("ss", (384.4,358.5,142.5,80.3),455.5,392),
        ("mm-first", (808,360,132,80.5),874,394),
        ("mm-last", (1217.4,360,144,80.5),1289.4,394),
    ],
    # Left top corner of each card, back to front
    "devices": [
        [(282.7,372.1),(261.5,387.8)],
        [(708.8,372.7),(688.7,389.9)],
        [(1130.8,355.9),(1109.9,371.7),(1088.9,388.8),(1067.9,404.9)],
        [(1561.9,332.9),(1540,348.9),(1520,366.9),(1497.9,382.9)],
    ],
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, 'g', id=name, **attrs)


def box(parent, x, y, w, h, fill, width=1.6, **attrs):
    return node(parent,'rect',x=x,y=y,width=w,height=h,fill=PALETTE.get(fill,fill),
                stroke='black' if width else 'none',stroke_width=width,**attrs)


def path(parent, d, width=3.25, fill='none', stroke='black', **attrs):
    return node(parent,'path',d=d,fill=fill,stroke=stroke,stroke_width=width,**attrs)


def label(parent, x, y, value, anchor='start', size=None):
    node(parent,'text',x=x,y=y,text_anchor=anchor,font_size=size or LAYOUT['font_size']).text=value


def profile(parent, x, y, w, h, fill, tx, ty, icon_x, icon_y):
    box(parent,x,y,w,h,fill,1.15)
    label(parent,tx,ty,'Perf-Energy')
    label(parent,tx,ty+40,'Profile')
    chart=node(parent,'g', transform=f'translate({icon_x} {icon_y})')
    path(chart,'M0 5 V48 H43',4.4)
    path(chart,'M-6.8 7 L0 0 L6.8 7 Z M41 41 L48 48 L41 55 Z',0,'black')
    path(chart,'M7 11 Q17 36 38 41 M38 12 Q30 35 7 41',4.2)


def gpu_card(parent,x,y):
    card=node(parent,'g',transform=f'translate({x} {y})',stroke_linejoin='round')
    box(card,-2.3,-2.3,74,44.6,'paper',0)
    # Mounting tab, two connector feet, enclosure, die and fan.
    for bx,by,w,h in [(-5.5,8,6,18),(9.6,39,15.8,5.9),(41.3,39,22,5.9)]:
        box(card,bx,by,w,h,'paper')
    path(card,'M17.4 39 V45 M48 39 V45 M55.5 39 V45',1.45)
    box(card,0,0,68.8,39.8,'paper')
    box(card,8,9.7,28.5,19,'paper')
    node(card,'text',x=22.3,y=24.1,font_size=12.2,font_family=FONTS['device'],
         text_anchor='middle',font_weight='bold',transform='translate(4.46 0) scale(.8 1)').text='GPU'
    fan=node(card,'g',transform='translate(54.3 18.6) scale(.96 1)')
    for r in (9.5,3.2):
        node(fan,'circle',r=r,fill='none',stroke='black',stroke_width=1.7)
    for i in range(6):
        path(fan,'M0 -3.2 Q2 -6.6 -1.6 -9.3',1.65,transform=f'rotate({60*i})')


def cluster(parent):
    g=group(parent,'storage-and-cluster')
    path(g,'M124 -20 H422.9 V69 C422.9 87.4 124 87.4 124 69 Z',1.6,PALETTE['storage'],PALETTE['boundary'])
    box(g,139.8,-30,124.5,93.5,'paper')
    box(g,283.6,-30,124.2,94.4,'paper')
    for x,y,s in [(19,48,'Storage'),(149.5,55,'Weights'),(301.5,55,'Profile'),(488.5,36,'Requests')]:
        label(g,x,y,s)
    path(g,'M628 23.9 H671')
    path(g,'M668.8 16 L685 23.9 L668.8 32 Z',0,'black')
    box(g,690,-50,801.8,115.6,'cluster')
    for x,w,tx,s in [(720.3,230.7,727.5,'Profile'),(977.6,227.5,1024.3,'Prediction'),(1231.6,227.5,1278.5,'Prediction')]:
        box(g,x,-50,w,96.5,'prediction')
        label(g,tx,40,s)
    path(g,'M896.9 13 V26.2 H942',4.5)


def draw():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                   viewBox=f'0 0 {w} {h}')
    box(svg,0,0,w,h,'paper',0)
    clip=node(node(svg,'defs'),'clipPath',id='visible-region')
    node(clip,'rect',x=0,y=LAYOUT['crop_top'],width=w,height=h-LAYOUT['crop_top'])
    scene=group(svg,'architecture',clip_path='url(#visible-region)',font_family=FONTS['label'])
    cluster(scene)
    wires=group(scene,'hierarchy-connections')
    for d in ['M454 147 V95.2 H1837.4 V340','M1090.9 65.8 V146',
              'M455.6 264 V358.5','M1090.9 262.4 V298.5','M874 360 V298.5 H1293.4 L1294.5 360']:
        path(wires,d)
    for name,frame,(x,y),(tx,ty),(hx,hy) in LAYOUT['managers']:
        g=group(scene,'pool-manager-'+name)
        label(g,hx,hy,'Pool Manager')
        box(g,*frame,'pool')
        profile(g,x,y,241.5,82.4,'pool_profile',tx,ty,tx+171.7,ty-19)
    for name,frame,(x,y) in LAYOUT['pools']:
        g=group(scene,'pool-'+name)
        bx,by,bw,bh=frame
        path(g,f'M{bx} {by} h{bw} v{bh} h{-bw} Z',stroke=PALETTE['boundary'],stroke_dasharray=LAYOUT['dash'])
        label(g,x,y,f'Instance Pool ({name})')
    for name,frame,center,y in LAYOUT['instances']:
        g=group(scene,'instance-manager-'+name)
        box(g,*frame,'instance')
        label(g,center,y,'Instance','middle')
        label(g,center,frame[1]+73.5,'Manager','middle')
    for i,stack in enumerate(LAYOUT['devices']):
        g=group(scene,f'gpu-stack-{i+1}')
        for x,y in stack:
            gpu_card(g,x,y)
    g=group(scene,'instance-manager-ll')
    box(g,1649.9,340,375,116.7,'instance')
    label(g,1846.5,330,'Instance Manager')
    profile(g,1661.3,358.9,227.3,80.4,'instance_profile',1666.5,392,1835.6,373)
    path(g,'M1913.4 390.6 H2009.8 V421 H1913.4 M1945.3 390.6 V421 M1967 390.6 V421 M1988.7 390.6 V421',2.1)
    g=group(scene,'configuration-decisions')
    for d in ['M336.4 205.6 H114.5 V466.7 H293.5 V448',
              'M1427.1 50.2 V401.5 H1391','M1747.2 442.4 V545 H1530 V444']:
        path(g,d,stroke_dasharray=LAYOUT['dash'])
    for d in ['M285.5 450.7 L293.5 434.4 L301.6 450.7 Z','M1395 393.4 L1378.8 401.5 L1395 409.6 Z',
              'M1522 445.5 L1530 429.2 L1538 445.5 Z']:
        path(g,d,0,'black')
    for x,y,w,h in [(18,312,193,86.6),(1336,106.6,201,86.6),(1554,500,176,86.6)]:
        box(g,x,y,w,h,'paper',0)
    for x,y,s in [(19.4,349,'Select Model'),(19.9,388,'Parallelization'),(1338.4,143,'Select Instance'),
                  (1338.4,183,'Count'),(1562.7,538,'Select GPU'),(1562.2,578,'Frequency')]:
        label(g,x,y,s)
    for x,y in [(722.7,223.2),(1525.6,224.3),(985.6,408.2)]:
        for dot in range(3):
            node(g,'circle',cx=x+14.4*dot,cy=y,r=2.35)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    draw()
