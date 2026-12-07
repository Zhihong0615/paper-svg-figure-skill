"""Reconstruct Figure 7 using editable SVG geometry and live text (stdlib only)."""
from math import log10
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(white='#ffffff', black='#000000', grid='#f3f3f3', edge='#d0d1d0',
               blue='#5b8db8', salmon='#d4806b', sage='#9ab87d',
               navy='#3d6e99', orange='#c2793a', green='#7baa7b',
               base_blue='#aecadf', base_orange='#e8d4bc', hatch='#7f7f7f',
               purple='#9b89b4', tan='#cc9966', red='#c47070',
               ink_blue='#3a5a7f', ink_red='#8a3a2a', ink_sage='#5a7a3a',
               ink_navy='#2a4a78', ink_orange='#8a5620', ink_green='#3a6a3a',
               ink_purple='#5a3a7a', ink_ct='#7a3030')
FONTS = dict(sans='Liberation Sans', serif='Nimbus Roman', title=22.25,
             legend=18.85, tick=18.7, axis=24, small=11.85, cadence=13.7)
LAYOUT = dict(width=1155, height=1004, left=180.7, right=1134.5,
              group_start=261.3, group_pitch=113.13, small_step=24.9,
              cadence_start=307.9, cadence_pitch=232.9, large_step=41.95)
BENCHMARKS = [('tinyRocket',2),('bp_be_top',10),('bp_fe_top',11),('black_parrot',24),
              ('bp_multi_top',26),('swerv_wrapper',28),('ariane133',132),('ariane136',136)]
# Tops are calibrated separately from the rounded duration annotations.
LEGAL = [
    ('blue','ink_blue',[266,233.5,227.7,208.8,204.3,201,171.8,149.3],['0.3',1,2,4,5,6,21,59]),
    ('salmon','ink_red',[290.3,194.3,216.6,182.3,157.9,161,97.9,88.5],[0.1,8,3,13,40,35,602,918]),
    ('sage','ink_sage',[290.3]*6+[275]*2,[0.1]*6+[0.2]*2)]
OPENROAD = [
    ('navy','ink_navy',[526,512.4,522.1,463.1,481.5,488.4,467.2,459],[10,18,12,132,62,47,111,154]),
    ('orange','ink_orange',[523.9,509.7,522.1,459.7,476.8,483.7,400.4,375.9],[11,20,12,151,75,57,1656,4472]),
    ('green','ink_green',[481.6,509.7,520.2,477.7,487,463.3,474.8,470],[62,20,13,73,50,130,82,100])]
COMMON_TOP = [526.5,513.2,526.5,463.7,483.4,491.3,472.1,471]
CADENCE = [
    ('navy','ink_navy',[904.5,855,902.3,852.3],['1m','11m','2m','12m']),
    ('purple','ink_purple',[884,831.7,883.3,832.4],['3m','28m','3m','27m']),
    ('tan','ink_orange',[752.8,753,754.4,757],['12h','11h','11h','10h']),
    ('red','ink_ct',[724.8,710.8,724.8,713],['36h','64h','36h','58h'])]
CADENCE_GROUPS = [('ariane133','NG45'),('bp_quad','NG45'),('ariane133','ASAP7'),('bp_quad','ASAP7')]

def node(parent, tag, **attrs):
    def fmt(v):
        return f'{v:.4f}'.rstrip('0').rstrip('.') if isinstance(v,float) else str(v)
    return ET.SubElement(parent,tag,{k.replace('_','-'):fmt(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent,'g',id=name)

def rect(p,x,y,w,h,fill,**attrs):
    return node(p,'rect',x=x,y=y,width=w,height=h,fill=PALETTE.get(fill,fill),**attrs)

def line(p,x,y,x2,y2,color='black',width=1):
    return node(p,'line',x1=x,y1=y,x2=x2,y2=y2,stroke=PALETTE[color],stroke_width=width)

def text(p,x,y,value,size,anchor='start',color='black',**attrs):
    node(p,'text',x=x,y=y,font_size=size,text_anchor=anchor,fill=PALETTE[color],**attrs).text=str(value)

def hatched_area(p,x,y,w,h,color):
    """Clip parallel 45-degree rules analytically to the common-runtime segment."""
    rect(p,x,y,w,h,color)
    pitch=13.67
    first=int((x+y)/pitch)
    last=int((x+y+w+h)/pitch)
    for i in range(first,last+1):
        intercept=i*pitch+.28
        x1=max(x,intercept-y-h)
        x2=min(x+w,intercept-y)
        if x1<x2:
            line(p,x1,intercept-x1,x2,intercept-x2,'hatch',1.65)

def axes(p,name,title,top,bottom,zero,decade,centers):
    g=group(p,name+'-axes')
    left,right=LAYOUT['left'],LAYOUT['right']
    text(g,left-.5,top-13,title,FONTS['title'],font_weight='bold')
    for e in range(-3,8):
        for m in range(1,10):
            y=zero-(e+log10(m))*decade
            if not top<=y<=bottom:
                continue
            major=m==1
            if major:
                line(g,left,y,right,y,'grid',1.4)
                x=131.7 if e<0 else 138.3
                text(g,x,y+9.8,'10',FONTS['tick'])
                text(g,x+21.3,y-3.7,str(e).replace('-','−'),13.0)
            line(g,left-(5.9 if major else 3.6),y,left,y,width=1.35 if major else 1)
    line(g,left,top,left,bottom,width=1.5)
    line(g,left,bottom,right,bottom,width=1.5)
    for x in centers:
        line(g,x,bottom,x,bottom+5.9,width=1.45)
    cy=(top+bottom)/2
    cx=119 if name=='legal' else 126
    text(g,0,0,'Time (s)',FONTS['axis'],'middle',transform=f'translate({cx} {cy}) rotate(-90)')

def bars(p,name,series,centers,step,bottom,shared=False):
    g=group(p,name+'-bars')
    for j,(color,ink,tops,labels) in enumerate(series):
        s=group(g,name+'-'+color)
        for i,(cx,top,label) in enumerate(zip(centers,tops,labels)):
            x=cx+(j-(len(series)-1)/2)*step
            rect(s,x-step/2+.55,top,step-1.1,bottom-top,color)
            if shared and j<2:
                h=COMMON_TOP[i]
                hatched_area(s,x-step/2,h,step,bottom-h,['base_blue','base_orange'][j])
                line(s,x-step/2,h,x-step/2,bottom,'hatch',1)
                line(s,x-step/2,h,x+step/2,h,'white',1)
            offset=10.4 if name=='cadence' else 8.9
            text(s,x,top-offset,label,FONTS['cadence' if name=='cadence' else 'small'],'middle',ink)

def legend(p,name,y,w,h,items,swatch):
    g=group(p,name+'-legend')
    rect(g,190.1,y,w,h,'white',rx=3.5,fill_opacity=.90,stroke=PALETTE['edge'],stroke_width=1.35)
    for x,base,color,label in items:
        if color=='base_blue':
            hatched_area(g,x,base-12.5,swatch,12.2,color)
            rect(g,x,base-12.5,swatch,12.2,'none',stroke=PALETTE['hatch'])
        else:
            rect(g,x,base-12.5,swatch,12.2,color)
        text(g,x+swatch+15.4,base,label,FONTS['legend'])

def category_labels(p,name,centers,pairs,y,leading,size):
    g=group(p,name+'-benchmarks')
    for x,(a,b) in zip(centers,pairs):
        text(g,x,y,a,size,'middle')
        text(g,x,y+leading,b,size,'middle')

def draw():
    root=ET.Element('svg',{'xmlns':'http://www.w3.org/2000/svg','width':str(LAYOUT['width']),
        'height':str(LAYOUT['height']),'viewBox':f"0 0 {LAYOUT['width']} {LAYOUT['height']}",'font-family':FONTS['sans']})
    defs=node(root,'defs')
    clip=node(defs,'clipPath',id='margin-crop')
    rect(clip,20,0,41,1004,'white')
    rect(root,0,0,LAYOUT['width'],LAYOUT['height'],'white')
    margin=group(root,'cropped-page-text')
    margin.set('clip-path','url(#margin-crop)')
    for suffix,x,y in [('th',53,47),('ed',54,242),('ent',53,287),('e +',59,378),('rs:',60,424),('ee',54,470),('on',53,515),('ne',54,607),('We',55,653),('he',54,698),('ne',55,744),('PA',56,789),('we',53,984)]:
        text(margin,x,y,suffix,37.5,'end',font_family=FONTS['serif'])
    centers=[LAYOUT['group_start']+i*LAYOUT['group_pitch'] for i in range(len(BENCHMARKS))]
    a=group(root,'legalization-openroad')
    axes(a,'legal','(a) Legalization methods (OpenROAD)',65.2,305.15,238.9,50.9,centers)
    bars(a,'legal',LEGAL,centers,LAYOUT['small_step'],306)
    legend(a,'legal',75.4,129.4,85.8,[(198.1,96.1,'blue','Ours'),(198.1,123,'salmon','Greedy'),(198.1,149.8,'sage','LP')],36.5)
    b=group(root,'end-to-end-openroad')
    axes(b,'openroad','(b) End-to-end macro placement (OpenROAD)',360.3,600.3,583,56.9,centers)
    bars(b,'openroad',OPENROAD,centers,LAYOUT['small_step'],601,True)
    category_labels(b,'openroad',centers,[(s,f'({n})') for s,n in BENCHMARKS],625.95,20.2,18.85)
    legend(b,'openroad',370.4,557.2,59.2,[(198.1,391.6,'base_blue','RePlAce (common)'),(198.1,418.3,'green','Hier-RTLMP'),(413.8,391.6,'navy','Our legalization'),(597,391.6,'orange','TritonMP SA')],21.5)
    c=group(root,'end-to-end-cadence')
    centers=[LAYOUT['cadence_start']+i*LAYOUT['cadence_pitch'] for i in range(len(CADENCE_GROUPS))]
    axes(c,'cadence','(c) End-to-end macro placement (Cadence)',690.9,930.4,1014.4,56.75,centers)
    bars(c,'cadence',CADENCE,centers,LAYOUT['large_step'],931.2)
    category_labels(c,'cadence',centers,CADENCE_GROUPS,956.9,21.8,20.45)
    legend(c,'cadence',700.5,468.9,59.7,[(198.1,721.7,'navy','Ours (1 CPU)'),(198.1,748.8,'purple','CMP (8 CPU)'),(402.9,721.7,'tan','SA (80 CPU)'),(402.9,748.8,'red','CT (8 GPU + 576 CPU)')],36.5)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    draw()
