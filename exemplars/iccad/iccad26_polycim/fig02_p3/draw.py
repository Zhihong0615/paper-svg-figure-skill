"""Generate the PolyCIM overview. All units are pixels on the reference canvas."""
from math import atan2, cos, sin
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "white": "#ffffff", "black": "#000000", "frame": "#7e7e7e",
    "code_outline": "#aeaaaa", "panel": "#f1f1f1", "flow": "#cfcdcd",
    "code": "#c55910", "statement": "#b5c6e9", "down": "#2d53a0",
    "macro": "#ffe4c9", "memory": "#f4eeea", "input": "#e2f1d8",
    "output": "#ccdeec", "arrow": "#8396af", "label": "#435369",
    "navy": "#162b50", "red": "#ff0000", "reuse_red": "#c00000",
    "green": "#007f00", "yellow": "#ffbf00", "gold": "#be8f00",
    "blue": "#8ea9db", "peach": "#f3b082", "silver": "#c8c8c8",
    "grid": "#64718b", "face": "#f3f3f3", "faint": "#eeeeee",
    "slate": "#d5dbe4", "salmon": "#f7caac", "pale": "#ececec",
    "reuse_gold": "#c6b457", "oblique_gold": "#d4ab51",
    "oblique_fill": "#f4eaeb", "aligned_fill": "#effbfa",
}
FONTS = {"sans": "Liberation Sans", "mono": "Liberation Mono",
         "math": "DejaVu Math TeX Gyre", "serif": "Liberation Serif"}
# Each frame carries its corner radius after its left, top, right, and bottom edges.
LAYOUT = {
    "canvas": (1035, 832),
    "workload": (22.28, 21.93, 440.64, 266.58, 33.7),
    "hardware": (467.14, 21.93, 1012.51, 266.58, 33.7),
    "abstraction": (22.28, 317.32, 1012.51, 385.83, 9.46),
    "pipeline": (22.28, 428.33, 1012.51, 697.70, 37.17),
    "schedule": (22.28, 741.33, 1012.51, 809.84, 9.46),
}

def color(name):
    return PALETTE.get(name, name)

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})

def group(parent, name):
    return element(parent, 'g', id=name)

def rect(g, x, y, w, h, fill, stroke="none", sw=0, r=0, **attrs):
    return element(g,'rect',x=x,y=y,width=w,height=h,rx=r,fill=color(fill),
                   stroke=color(stroke),stroke_width=sw,**attrs)

def path(g,d,fill='none',stroke='none',sw=0,**attrs):
    return element(g,'path',d=d,fill=color(fill),stroke=color(stroke),stroke_width=sw,**attrs)

def dot(g,x,y,r,fill,stroke='none',sw=0,**attrs):
    return element(g,'circle',cx=x,cy=y,r=r,fill=color(fill),stroke=color(stroke),stroke_width=sw,**attrs)

def label(g,x,y,s,size=26,fill='black',bold=False,family='sans',**attrs):
    t=element(g,'text',x=x,y=y,fill=color(fill),font_family=FONTS[family],
              font_size=size,font_weight='bold' if bold else 'normal',text_anchor=attrs.pop('text_anchor','middle'),**attrs)
    t.text=s
    return t

def frame(root, name):
    g=group(root,name)
    x,y,X,Y,r=LAYOUT[name]
    # Start at the left tangent so the dash phase continues around every corner.
    d=(f'M{x} {y+r} A{r} {r} 0 0 1 {x+r} {y} H{X-r} '
       f'A{r} {r} 0 0 1 {X} {y+r} V{Y-r} A{r} {r} 0 0 1 {X-r} {Y} '
       f'H{x+r} A{r} {r} 0 0 1 {x} {Y-r} Z')
    path(g,d,stroke='frame',sw=3.54,stroke_dasharray='14.17 10.63')
    return g

def arrow(g,x,y,X,Y,head=10,half=5,width=2):
    angle=atan2(Y-y,X-x)
    dx,dy=cos(angle),sin(angle)
    a,b=X-head*dx,Y-head*dy
    path(g,f'M{x} {y} L{a} {b}',stroke='black',sw=width)
    path(g,f'M{X} {Y} L{a-half*dy} {b+half*dx} L{a+half*dy} {b-half*dx} Z','black')

def down(g,x,y):
    path(g,f'M{x-13} {y} h26 v16.4 h13 l-26 16.4 -26 -16.4 h13 Z','down')

def workload(root):
    g=frame(root,'workload')
    label(g,74.5,65,'Workload Description',33,bold=True,text_anchor='start')
    f=group(g,'operator-flow')
    for y,Y in [(125,142.5),(165.5,180),(202,218),(240,254.5)]:
        arrow(f,76,y,76,Y,9.5)
    path(f,'M76 132 H124 V173 M124 201 V229 H103',stroke='black',sw=2.4)
    arrow(f,124,162,124,179.5)
    arrow(f,113,229,96,229)
    for x,y,w in [(49,103.3,53.4),(55.4,143,41),(55.4,180.2,41),(103.2,179.4,41),(55.4,218.2,41)]:
        rect(f,x,y,w,22,'flow','black',2.4,2.4)
    c=group(g,'loop-nest')
    path(c,'M192 108.4 L145 190.4 L192 243.2','none','code_outline',2.8,stroke_dasharray='11.6 9.1')
    rect(c,191.8,108.4,225,134.8,'panel','code_outline',2.8,stroke_dasharray='11.6 9.1')
    for i,(x,y) in enumerate([(244.6,119),(261.6,151.8),(276,186.6)]):
        label(c,218+i*12.93,133.91+i*34.01,'for',22,'code',True,'mono')
        rect(c,x,y,102.8,19.3,'frame')
    rect(c,253,216,148.8,19.4,'statement')

def hardware(root):
    g=frame(root,'hardware')
    label(g,553.9,62.0,'Hardware Configuration',33,bold=True,text_anchor='start')
    label(g,796.94,101,'CIM Units',23.59,text_anchor='start')
    for name,xs,shade,symbol in [('input-registers',[485.2,491.8,498.8],'input','I_Reg'),
                                 ('output-registers',[944.6,951.6,958.6],'output','O_Reg')]:
        k=group(g,name)
        for x,y in zip(xs,[105.2,116,126.8]):
            rect(k,x,y,34.3,77.6,shade,'black',3)
        label(k,0,0,symbol,23.59,text_anchor='start',transform=f'translate({507.7 if symbol.startswith("I") else 968.55} {133.91 if symbol.startswith("I") else 128.25}) rotate(90)')
    k=group(g,'cim-units')
    for x,y in [(547.77,103.37),(557.79,113.39),(568.94,122.28)]:
        rect(k,x,y,358.05,82.1,'panel','black',3)
    for x in [581.5,666.8,752.1,837.2]:
        rect(k,x,132.7,75,59.6,'macro','black',3)
        label(k,x+3.55,169.14,'Macro',24.72,text_anchor='start')
    for x,w,s in [(485.2,190,'Local Memory'),(692,300.8,'Global Memory')]:
        rect(g,x,212.9,w,32.3,'memory','black',3)
        label(g,x+(21.04 if s.startswith('Local') else 70.69),238,s,23.59,text_anchor='start')

def lattice(parent,aligned):
    g=group(parent,'aligned-lattice' if aligned else 'oblique-lattice')
    if aligned:
        x,y,sx,sy,ox,oy=434,540.2,41.3,39.3,23,-25
        back=[['white','white','white','blue'],['face','face','face','peach'],['face','face','face','silver']]
        front=[['white','white','white','red'],['white','white','yellow','yellow'],['white','yellow','yellow','yellow']]
    else:
        x,y,sx,sy,ox,oy=74.3,540,39.3,38,25,-25.7
        back=[['arrow','gold','yellow','red'],['silver','silver','gold','yellow'],['peach','arrow','gold','gold']]
        front=[['arrow','oblique_gold','yellow','red'],['blue','arrow','oblique_gold','yellow'],['peach','blue','arrow','oblique_gold']]
    bx,by=x+ox,y+oy
    for px,py in [(bx,by),(x,y)]:
        is_back=px==bx
        rect(g,px,py,3*sx,2*sy,'panel' if is_back else 'face','grid',1.2,
             fill_opacity=1 if is_back else .94)
        if is_back:
            arrow(g,bx,by,bx,by-(27 if aligned else 30),14,7)
            arrow(g,bx+3*sx,by+2*sy,bx+3*sx+32,by+2*sy,14,7)
            path(g,f'M{bx} {by+2*sy} L{x} {y+2*sy}',stroke='black',sw=2)
        else:
            arrow(g,x,y+2*sy,x-21,y+2*sy+22,14,7)
        for row,colors in enumerate(back if is_back else front):
            for col,fill in enumerate(colors):
                dashed=aligned and fill=='white'
                dot(g,px+col*sx,py+row*sy,7 if is_back else 7.6,fill,
                    'black' if dashed else '#404040',1.1,**({'stroke_dasharray':'1 1.6'} if dashed else {}))
    if aligned:
        rect(g,450.6,606.9,135.6,25.9,'aligned_fill','green',2.2,13,fill_opacity=.35)
        for col in range(1,4):
            dot(g,x+col*sx,y+2*sy,7.8,'reuse_gold','#8a927d',1.15)
    else:
        rect(g,-13.3,-13.3,136.5,26.6,'oblique_fill','reuse_red',2.4,13.3,
             transform='translate(113 540) rotate(44.2)',fill_opacity=.10)

def stage(g,n,x,y,s):
    dot(g,x,y,12.5,'label')
    label(g,x,y+8,str(n),24,'white',True,'serif')
    label(g,x+20,y+9,s,26,'label',text_anchor='start')

def right_arrow(g,x,y):
    path(g,f'M{x} {y} h128 m-21 -12.5 22 12.5 -22 12.5',stroke='arrow',sw=7,stroke_linejoin='miter')
    for dy in [-12.5,12.5]:
        dot(g,x+107,y+dy,3.5,'arrow')

def mapping(parent):
    g=group(parent,'register-macro-mapping')
    label(g,791.61,530.61,'Regs',23.59,text_anchor='start')
    label(g,882.91,529.64,'Macro',23.59,text_anchor='start')
    for x,colors in [(778.4,['red','yellow','gold']),(819.5,['blue','peach','silver'])]:
        rect(g,x,542.9,35.3,88.6,'white','navy',2.4)
        for i,c in enumerate(colors):
            a,b=x+17.8,551.7+i*27.4
            path(g,f'M{a} {b} l8 13.7 h-16 Z',c,'navy',1.2)
    rect(g,862.2,542.9,113.4,88.6,'white','navy',2.3)
    colors=[['white','white','white','slate'],['white','white','slate','salmon'],['white','slate','salmon','pale']]
    for i,row in enumerate(colors):
        for j,c in enumerate(row):
            rect(g,868.4+26.5*j,548.7+27.5*i,21.9,22,c,'navy',1.2)

def pipeline(root):
    g=frame(root,'pipeline')
    label(g,280.15,470,'PolyCIM Optimization Pipeline',33,bold=True,text_anchor='start')
    lattice(g,False)
    lattice(g,True)
    for x,y,s,c in [(72.05,657.79,'Non-exploitable','reuse_red'),(130.54,688.97,'Reuse','reuse_red'),(414.94,663.44,'Aligned Reuse','green')]:
        label(g,x,y,s,26.02,c,True,text_anchor='start')
    stage(g,1,256,535.7,'Data Reuse')
    label(g,272.91,576,'Exposure',26.02,'label',text_anchor='start')
    stage(g,2,608.5,535.7,'Computation')
    label(g,635.68,576,'Mapping',26.02,'label',text_anchor='start')
    stage(g,3,641,659.8,'Data Movement Opt.')
    for x in [276,629.5]:
        right_arrow(g,x,596)
    mapping(g)
    path(g,'M905.7 653 V684.8 H504 V730 M491.5 711.5 L504 733 L516.5 711.5',
         stroke='arrow',sw=7)
    for x in [491.5,516.5]:
        dot(g,x,711.5,3.5,'arrow')

def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    rect(root,0,0,w,h,'white')
    workload(root)
    hardware(root)
    for x in [227.2,745.7]:
        down(root,x,275.6)
    g=frame(root,'abstraction')
    label(g,179.0,364,'Polyhedral Abstraction',33,bold=True,text_anchor='start')
    label(g,575.5,364,'<',40,family='math')
    for x,s in [(618.5,'𝒟'),(670.5,'𝒜'),(744.3,'𝒜')]:
        label(g,x,364,s,39,family='math')
    for x in [640,713,787]:
        label(g,x,364,',',36,family='math')
    for x,s in [(698.5,'1'),(772,'2')]:
        label(g,x,373,s,28,family='math')
    label(g,817,364,'...',38,family='sans')
    label(g,859.5,364,'>',40,family='math')
    down(root,496.8,392.6)
    pipeline(root)
    g=frame(root,'schedule')
    k=group(g,'scroll-icon')
    path(k,'M240.5 800.2 Q233.5 800.2 238.2 793.5 H243 V751 Q243 747 247.2 747 H292.8 Q299 747 295 753.8 H289.8 V796.3 Q289.8 800.2 286.2 800.2 Z','input','black',2.3)
    path(k,'M243 754 H292 M247 747 Q253 751 248.3 754 Q244.8 754 245.8 750.5 H249 M243 793.5 V797 Q242.7 801 239.8 797.5','none','black',2.1)
    label(g,307.25,787,'Optimized Mapping & Schedule',33,bold=True,text_anchor='start')
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'), encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
