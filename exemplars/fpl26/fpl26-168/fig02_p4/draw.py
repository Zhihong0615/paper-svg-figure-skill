"""Draw the hardware/simulation correspondence with editable SVG primitives."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(
    paper='#ffffff', ink='#212121', heading='#000000', secondary='#545454',
    exits='#b8534f', inserts='#5d8b41', software='#6b8ebe', faded='#777070',
    fabric=('#cce8bf','#b9dfa5','#9ac882','#88b86e','#5d8b41'),
    host=('#b0ddf0','#bfd4f0','#a6bfe6','#6b8ebe','#2b84aa'),
    memory=('#e1d5e7','#d3bde3','#bda0d5','#9672b7','#8860ae'),
    active=('#ffe6cc','#fad8b0','#f5c78e','#dba21a','#d69d09'),
    old=('#fbebea','#fbd0d0','#f7c9c9','#edb4b3','#d99a99'),
    new=('#fff1cc','#fae8ab','#f5dd87','#e1bc60','#d6a934'),
    socket='#9ec18f', socket_edge='#94b983', memslot='#ccb1e3', purple='#8860ae', memtext='#6a4a86',
    pin='#ffd9a7', spare='#d9d9d9', pin_edge='#dba21a', spare_edge='#aaaaaa',
)
FONTS = {'sans':'Liberation Sans','serif':'Nimbus Roman'}
LAYOUT = dict(width=1087,height=800, simulation_transform='translate(-.5 366.7) scale(.954)',
              fabric=(228,298,680,34,157,-54),host=(23,302.8,187,29.4,65.5,-24.8),
              modules={'old':(556.5,152,243,11.3,72,-27),
                       'new':(660.5,217.4,243,11.1,72,-27.2),
                       'active':(302.5,268,243,11.1,72,-27.4)},
              memory=(217,746.7,648.5,32.4,149.5,-51.5))

def node(parent,tag,**attrs):
    return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(p,name,**attrs):
    return node(p,'g',id=name,**attrs)

def polygon(p,points,fill,stroke,width):
    return node(p,'polygon',points=' '.join(f'{x:g},{y:g}' for x,y in points),
                fill=fill,stroke=stroke,stroke_width=width)

def plane(p,x,y,w,dx,dy,fill,stroke,width):
    return polygon(p,[(x,y),(x+w,y),(x+w+dx,y+dy),(x+dx,y+dy)],fill,stroke,width)

def block(p,name,geometry,material,thin=False):
    """Oblique block specified at the top left of its front face."""
    x,y,w,h,dx,dy=geometry
    top,front,side,edge,side_edge=PALETTE[material]
    g=group(p,name)
    sw=.65 if thin else 1
    plane(g,x,y,w,dx,dy,top,side_edge,sw)
    polygon(g,[(x+w,y),(x+w+dx,y+dy),(x+w+dx,y+dy+h),(x+w,y+h)],side,side_edge,sw)
    node(g,'rect',x=x,y=y,width=w,height=h,rx=1 if thin else 4.5,
         fill=front,stroke=edge,stroke_width=sw)
    return g

def label(p,x,y,value,size,color='ink',italic=True,family='sans'):
    t=node(p,'text',x=x,y=y,fill=PALETTE[color],font_family=FONTS[family],
           font_size=size,font_style='italic' if italic else 'normal')
    t.text=value
    return t

def dashed(p,x,y,x2,y2,color,dash,width):
    node(p,'line',x1=x,y1=y,x2=x2,y2=y2,stroke=PALETTE[color],
         stroke_width=width,stroke_dasharray=dash)

def chassis(parent,prefix,transform=None):
    g=group(parent,prefix+'-chassis',**({'transform':transform} if transform else {}))
    block(g,prefix+'-controller',LAYOUT['host'],'host')
    block(g,prefix+'-fabric',LAYOUT['fabric'],'fabric')
    for i,x in enumerate([289,613]):
        slot=group(g,f'{prefix}-slot-{i}')
        plane(slot,x,291.4,258,78,-29,PALETTE['socket'],PALETTE['socket_edge'],.7)
    for kind,geo in LAYOUT['modules'].items():
        block(g,prefix+'-'+kind,geo,kind,True)
    for i,x in enumerate([284.5,553.5,609,866.5]):
        pins=group(g,f'{prefix}-contacts-{i}')
        active=i<2
        for y in ([263.5,276,287] if i==1 else [267.3,278.3,289.4]):
            node(pins,'rect',x=x,y=y,width=8.3,height=6.1,rx=.8,
                 fill=PALETTE['pin' if active else 'spare'],
                 stroke=PALETTE['pin_edge' if active else 'spare_edge'],stroke_width=.65)

def memory(p):
    block(p,'shared-memory',LAYOUT['memory'],'memory')
    for i,x in enumerate([277.3,586.3]):
        g=group(p,f'partition-{i}-mapping')
        w,dx=245,73
        plane(g,x,744.5,w,dx,-27.8,PALETTE['memslot'],PALETTE['purple'],1)
        for xx,y in [(x,744.5),(x+w,744.5),(x+dx,716.7),(x+w+dx,716.7)]:
            dashed(g,xx,y,xx,y-100,'purple','2.6 2.6',1.15)
        label(g,x+47.3,739,f'partition_{i}.shm',25.8)
    label(p,849.1,731,'shared memory',25.77,'memtext')
    label(p,884.75,762,"(mmap'd)",25.6,'memtext')

# Baseline coordinates in raster pixels. The two panels use independent text
# positions so long process names can extend across the smaller second layer.
HARDWARE_LABELS=[
    (80.38,300,'PS (ARM)',31.49),(32.44,325,'Python / PYNQ',24.833,'secondary',False),
    (383.81,334,'DFX',26.975,'software'),(345,263,'gaussian3x3.bit',31.581),
    (602.56,147,'laplacian3x3.bit',31.552,'faded'),(724.75,212,'sobel_mag.bit',31.494),
    (435.91,309.25,'Partition 0',31.46),(729.81,292.25,'Partition 1',31.43),(951.56,300,'static',31.49),
    (424.25,93.25,'Old RM ejects',31.46,'exits',False),(843,93.12,'New RM inserts',31.46,'inserts',False)]
SIMULATION_LABELS=[
    (99.19,653,'cocotb',30.112),(21.75,677,'Python test (VPI)',23.582,'secondary',False),
    (344.25,685,'Verilator',25.516,'software'),(337.28,618.25,'gaussian3x3.v',30.056),
    (582.81,507.25,'laplacian3x3.v',30,'faded'),(699,569,'sobel_mag.v',30.056),
    (399.38,661.88,'DPI bridge 0',30.028),(679.19,645.19,'DPI bridge 1',30.112),(907.19,653,'static',30),
    (355.75,456,'Old RM process exits',30,'exits',False),
    (753.91,456,'New RM process starts',30.056,'inserts',False)]

def heading(p,words,positions,y):
    for word,(x,size) in zip(words.split(),positions):
        label(p,x,y,word,size,'heading',False,'serif')

def main():
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(LAYOUT['width']),
                    height=str(LAYOUT['height']),viewBox=f"0 0 {LAYOUT['width']} {LAYOUT['height']}")
    node(root,'rect',width='100%',height='100%',fill=PALETTE['paper'])
    hw=group(root,'physical-dfx')
    heading(hw,'(a) Physical DFX (partition slots on Zynq PL fabric)',
            [(92.0, 41.072), (152.19, 42.862), (307.28, 41.656), (405.56, 40.955), (574.16, 41.422), (664.38, 41.967), (721.5, 42.278), (823.0, 42.161), (886.28, 41.305)],49)
    chassis(hw,'physical')
    dashed(hw,585.4,99,631,139,'exits','10 6',1.6)
    dashed(hw,913,116.5,879,199,'inserts','10 7',1.6)
    for row in HARDWARE_LABELS: label(hw,*row)
    sim=group(root,'simulation')
    heading(sim,'(b) Simulation mapping (DPI-bridge slots and RM processes)',
            [(21.0, 41.033), (83.47, 41.695), (278.81, 41.733), (438.0, 41.733), (652.62, 41.383), (742.0, 41.733), (816.0, 40.605), (893.84, 41.928)],413)
    chassis(sim,'simulation',LAYOUT['simulation_transform'])
    memory(sim)
    dashed(sim,558,461,601,499,'exits','9 6',1.5)
    dashed(sim,869.5,478,838,555,'inserts','10 6',1.5)
    for row in SIMULATION_LABELS: label(sim,*row)
    ET.indent(root)
    Path(__file__).with_name('replica.svg').write_bytes(ET.tostring(root,encoding='utf-8',xml_declaration=True))

if __name__=='__main__':
    main()
