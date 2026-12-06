"""Rebuild the cropped FCCM Figure 8. All coordinates are in target pixels."""
from dataclasses import dataclass
from math import cos, sin, pi, log10
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    # The printed bars have slightly different fills from their legend keys.
    'bars': ('#166b9b', '#ba611a', '#68aed6', '#dad157', '#999999',
             '#c183a5', '#1d6a37', '#d0c383', '#5c700f', '#bb6155'),
    'keys': ('#0072b2', '#d55e00', '#56b4e9', '#f0e442', '#999999',
             '#cc79a7', '#117733', '#ddcc77', '#667f00', '#cc5544'),
    'ink': '#000000', 'paper': '#ffffff', 'marker': '#424242',
}
FONTS = dict(serif='Nimbus Roman', caption_face='Liberation Serif', legend=21, value=19, axis=27.5)
LAYOUT = dict(width=1072, height=617, left=87.56, right=1051.86, bottom=559.47,
              axis_top=139.5, pitch=96.38, bar_width=77.1, decade=130.08,
              ten_y=448.07, key_start=425.08, key_pitch=136.63, key_width=74.4)
REFERENCE_SECONDS = 1.963

@dataclass(frozen=True)
class Series:
    name: str
    platform: str
    ratio: float
    texture: str
    label_width: float
    platform_width: float

SERIES = [
    Series('ITK', 'U7155H', 800.60, 'rising', 35, 74),
    Series('Hephaestus', 'CPU + U280', 338.55, 'dots', 108, 113),
    Series('Athena', 'A5000', 8.62, 'falling', 67, 57),
    Series('Athena', 'RTX4050', 18.33, 'falling', 67, 80),
    Series('Athena', 'A100', 6.93, 'falling', 67, 47),
    Series('Athena', 'V100', 7.56, 'falling', 67, 46),
    Series('TRILLI', 'VCK5000', 3.06, 'stars', 65, 86),
    Series('TRILLI_PYR', 'VCK5000', 10.15, 'horizontal', 113, 86),
    Series('PeterPan-onlyPyr', 'VCK5000', 2.02, 'solid', 161, 86),
    Series('PeterPan', 'VCK5000', 1, 'solid', 83, 86),
]
# Print tile origins are rounded to whole output pixels at each repeat.
TILE_X = (16, 122, 228, 334, 441, 547, 653, 759, 865, 972, 1078)
TILE_Y = (23, 129, 235, 341, 448, 554, 660)

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(round(v,4) if isinstance(v,float) else v)
                                       for k,v in attrs.items()})

def rect(parent, x,y,w,h, **style):
    return node(parent,'rect',x=x,y=y,width=w,height=h,**style)

def line(parent,x1,y1,x2,y2,width=1,**attrs):
    return node(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,
                stroke=PALETTE['ink'],stroke_width=width,**attrs)

def text(parent,x,y,value,size,width=None,**attrs):
    if width:
        attrs.update(textLength=width,lengthAdjust='spacingAndGlyphs')
    item=node(parent,'text',x=x,y=y,font_family=attrs.pop('font_family', FONTS['serif']),font_size=size,
              text_anchor='middle',**attrs)
    item.text=value
    return item

def hatch(defs,style):
    name=f'hatch-{style}'
    if defs.find(f"./g[@id='{name}']") is not None:
        return name
    tile=107
    p=node(defs,'g',id=name)
    phase={'rising':.18,'falling':-.21,'dots':.2,'stars':.2,'horizontal':4.64}[style]
    step=8.863
    if style in ('rising','falling'):
        d=tile if style=='rising' else -tile
        for j in range(-7,14):
            x=phase+2*step*j
            half_width=.714
            node(p,'polygon',points=f'{x-half_width},0 {x+half_width},0 {x-d+half_width},{tile} {x-d-half_width},{tile}')
    elif style=='horizontal':
        for j in range(13):
            rect(p,0,phase+j*step-.52,tile,1.04)
    else:
        for r in range(-1,14):
            y=phase+r*step
            start=(r%2)*step/2
            for c in range(-1,14):
                x=start+c*step
                if style=='dots':
                    node(p,'circle',cx=x,cy=y,r=1.34)
                else:
                    points=[]
                    for k in range(10):
                        angle=k*pi/5-pi/2
                        radius=3.25 if k%2==0 else 1.46
                        points.append(f'{x+radius*cos(angle):.3f},{y+radius*sin(angle):.3f}')
                    node(p,'polygon',points=' '.join(points),fill='none',stroke='black',stroke_width=.87)
    return name

def textured_box(defs,parent,i,key,x,y,w,h):
    color=PALETTE['keys' if key else 'bars'][i]
    rect(parent,x,y,w,h,fill=color)
    if SERIES[i].texture!='solid':
        tile_id=hatch(defs,SERIES[i].texture)
        for tx,rx in zip(TILE_X,TILE_X[1:]):
            for ty,by in zip(TILE_Y,TILE_Y[1:]):
                left,right=max(tx,x),min(rx,x+w)
                top,bottom=max(ty,y),min(by,y+h)
                if right<=left or bottom<=top:
                    continue
                clip_id=f'{tile_id}-{i}-{int(key)}-clip-{tx}-{ty}'
                clip=node(defs,'clipPath',id=clip_id)
                rect(clip,left,top,right-left,bottom-top)
                g=node(parent,'g',clip_path=f'url(#{clip_id})')
                node(g,'use',href=f'#{tile_id}',transform=f'translate({tx} {ty})')
    rect(parent,x,y,w,h,fill='none',stroke='black',stroke_width=1.55)

def latency_y(seconds):
    return LAYOUT['ten_y']-LAYOUT['decade']*log10(seconds/10)

def axes(root):
    g=node(root,'g',id='axes')
    face=dict(font_family=FONTS['caption_face'])
    left,bottom=LAYOUT['left'],LAYOUT['bottom']
    line(g,left,LAYOUT['axis_top'],left,bottom,1.16)
    line(g,left,bottom,LAYOUT['right'],bottom,1.16)
    for decade in range(4):
        for m in range(1,10):
            y=latency_y(m*10**decade)
            if LAYOUT['axis_top']<y<bottom:
                line(g,left-(5 if m==1 else 2.6),y,left,y,1 if m==1 else .8)
                if m==1:
                    text(g,62,y+7.3,'10',19.5,19,**face)
                    text(g,74.1,y-.1,str(decade),13.5,7.5,**face)
    text(g,0,0,'End-To-End Execution Time [s]',FONTS['axis'],365.5,**face,
         transform='translate(46.3 350) rotate(-90)')
    text(g,(left+LAYOUT['right'])/2-1,589.4,'Complete 3D Registration',FONTS['axis'],301.5,**face)

def draw():
    s=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(LAYOUT['width']),height=str(LAYOUT['height']),
                 viewBox=f"0 0 {LAYOUT['width']} {LAYOUT['height']}")
    node(s,'title').text='End-to-end latency of complete 3D registration'
    defs=node(s,'defs')
    rect(s,0,0,LAYOUT['width'],LAYOUT['height'],fill=PALETTE['paper'])
    clip=node(defs,'clipPath',id='page-crop')
    rect(clip,20,20,1032,12)
    g=node(s,'g',id='preceding-page-line',clip_path='url(#page-crop)')
    for word,x,w in [('efficiency,',17,169),('despite',196,118),('a',325,18),('+4W',353,86),
                     ('higher',450,106),('power',566,101),('consumption',678,214),
                     ('(Table',903,105),('I).',1019,38)]:
        text(g,x+w/2,21.4,word,41.5,w)
    bars=node(s,'g',id='latencies')
    legend=node(s,'g',id='legend')
    for i,series in enumerate(SERIES):
        x=LAYOUT['left']+(i+.5)*LAYOUT['pitch']
        y=latency_y(series.ratio*REFERENCE_SECONDS)
        g=node(bars,'g',id=f'latency-{i+1}')
        textured_box(defs,g,i,False,x-LAYOUT['bar_width']/2,y,LAYOUT['bar_width'],LAYOUT['bottom']-y)
        node(g,'circle',cx=x,cy=y,r=2.05,fill=PALETTE['marker'])
        if i==0:
            rect(g,x-1.75,y-5.1,3.5,10.2,fill=PALETTE['marker'])
        value=f'{series.ratio:.2f}×' if series.ratio!=1 else f'{REFERENCE_SECONDS}s'
        value_width = sum(9.55 if ch.isdigit() else 4.75 if ch=='.' else 9.5 for ch in value)
        text(g,x,y-5.1,value,FONTS['value'],value_width)
        line(g,x,LAYOUT['bottom'],x,LAYOUT['bottom']+5.2,1.05)
        cx=LAYOUT['key_start']+i//2*LAYOUT['key_pitch']
        ky=136.52+(i%2)*64.16
        k=node(legend,'g',id=f'legend-{i+1}')
        face=dict(font_family=FONTS['caption_face'])
        textured_box(defs,k,i,True,cx-LAYOUT['key_width']/2,ky,LAYOUT['key_width'],14.9)
        text(k,cx-(6 if i==9 else .5 if series.name=='Athena' else 0),ky+34.55,series.name,FONTS['legend'],series.label_width,**face)
        if i==9:
            text(k,cx+42.6,ky+38.6,'2',15,7,**face)
        text(k,cx,ky+58.2,series.platform,FONTS['legend'],series.platform_width,**face)
    axes(s)
    ET.indent(s)
    ET.ElementTree(s).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    draw()
