"""Rebuild Fig. 3 from measured plot coordinates using editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import log

PALETTE = {
    'paper': '#ffffff', 'ink': '#000000', 'aie': '#deecfe', 'pl': '#fee4e4',
    'aie_key': '#dbeafe', 'pl_key': '#fee2e2', 'reuse': '#1f77b4',
    'frame': '#d5d5d5', 'legend': '#fef9f9',
    '64x64': '#ff7f0e', '64x96': '#bcbd22', '64x128': '#8c564b',
    '96x96': '#9467bd', '96x128': '#2ca02c', '128x128': '#d62728',
}
FONTS = {'family': 'DejaVu Sans', 'title': 26.35, 'axis': 22.5,
         'tick': 20.8, 'legend': 18.75, 'minor': 18.45}
LAYOUT = {'canvas': (951, 677), 'plot': (129.2, 52.4, 928.4, 596.3),
          'zero_x': 134.4, 'px_per_percent': 13.235,
          'thousand_y': 62.0, 'log_scale': 296.55,
          'legend_boxes': [(433.4,61.9,190.7,119.2),
                           (629.5,61.9,133.6,175.8),
                           (768.9,61.9,149.9,204.3)]}
# Approximate readings (critical PL usage %, interval ns), ordered by reuse factor.
REUSE = [32, 16, 8, 4, 1]
SERIES = {
    '64x64': [(2.35,948),(4.28,538),(7.96,333),(13.57,308),(15.43,180)],
    '64x96': [(3.45,948),(6.44,538),(11.98,359),(20.23,308),(22.29,180)],
    '64x128': [(4.42,948),(8.46,538),(14.51,385),(26.37,308),(28.31,180)],
    '96x96': [(5.03,948),(9.19,590),(17.9,385),(30.67,308),(33.12,180)],
    '96x128': [(6.52,948),(12.26,617),(23.72,385.5),(39.95,308),(42.01,180)],
    '128x128': [(8.60,948),(16.05,617),(30.98,411),(57.24,308),(56.41,180)],
}
CROSSOVERS = [(15.43,180),(21.15,240),(26.40,299),(28.94,317),
              (22.64,403),(23.4,505)]

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent,'g',id=name)

def line(parent,x1,y1,x2,y2,color,width,**attrs):
    return node(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width,**attrs)

def label(parent,x,y,value,role,anchor='middle',**attrs):
    t=node(parent,'text',x=x,y=y,font_size=FONTS[role],text_anchor=anchor,**attrs)
    t.text=str(value)
    return t

def chain(parent,points,closed=False,**attrs):
    return node(parent,'polygon' if closed else 'polyline',
                points=' '.join(f'{x:.3f},{y:.3f}' for x,y in points),**attrs)

def project(usage,interval):
    return (LAYOUT['zero_x']+usage*LAYOUT['px_per_percent'],
            LAYOUT['thousand_y']-LAYOUT['log_scale']*log(interval/1000))

def marker(parent,x,y,rf,color,r=7.6):
    if rf==1:
        node(parent,'circle',cx=x,cy=y,r=r,fill=color)
    elif rf==4:
        node(parent,'rect',x=x-r,y=y-r,width=2*r,height=2*r,fill=color)
    elif rf==16:
        d=r*1.414
        chain(parent,[(x-d,y),(x,y-d),(x+d,y),(x,y+d)],True,fill=color)
    else:
        dy=r if rf==8 else -r
        chain(parent,[(x,y-dy),(x+r,y+dy),(x-r,y+dy)],True,fill=color)

def cross(parent,x,y,r):
    for direction in [-1,1]:
        line(parent,x-r,y-r*direction,x+r,y+r*direction,PALETTE['ink'],2.15)

def plot(svg):
    l,t,r,b=LAYOUT['plot']
    breaks=[project(*p) for p in CROSSOVERS]
    zones=group(svg,'preference-regions')
    node(zones,'rect',x=l,y=t,width=r-l,height=b-t,fill=PALETTE['pl'])
    chain(zones,[(l,b),(breaks[0][0],b),*breaks,(breaks[-1][0],t),(l,t)],
          True,fill=PALETTE['aie'])
    grid=group(svg,'grid')
    for u in range(0,60,10):
        x,_=project(u,1000)
        line(grid,x,t,x,b,'#000000',1.45,stroke_opacity=.09)
    line(grid,l,62,r,62,'#000000',1.3,stroke_opacity=.09)
    for shape,values in SERIES.items():
        g=group(svg,'layer-'+shape)
        pts=[project(*v) for v in values]
        color=PALETTE[shape]
        chain(g,pts,fill='none',stroke=color,stroke_width=3.85,stroke_linejoin='round')
        for (x,y),rf in zip(pts,REUSE):
            marker(g,x,y,rf,color)
    g=group(svg,'lare-crossovers')
    chain(g,breaks,fill='none',stroke='black',stroke_width=2.75,stroke_dasharray='10 5')
    for x,y in breaks:
        cross(g,x,y,5.3)

def axes(svg):
    l,t,r,b=LAYOUT['plot']
    g=group(svg,'axes')
    node(g,'rect',x=l,y=t,width=r-l,height=b-t,fill='none',stroke='black',stroke_width=1.65)
    for u in range(0,60,10):
        x,_=project(u,1000)
        line(g,x,b,x,b+6.6,'black',1.3)
        label(g,x,624,u,'tick')
    for v in [200,300,400,500,600,700,800,900,1000]:
        _,y=project(0,v)
        line(g,l-(7 if v==1000 else 4.4),y,l,y,'black',1)
        if v in [200,300,400,600,1000]:
            major=v==1000
            base=label(g,115.2 if major else 117.4,y+(8.3 if major else 7),
                       '10' if major else f'{v//100} × 10','tick' if major else 'minor','end')
            node(base,'tspan',dy=-7.5,font_size=14.5 if major else 13.2).text='3' if major else '2'
    label(g,(l+r)/2,40.7,'Micro-benchmarking on Performance and Resource Usage','title')
    label(g,(l+r)/2-1.1,652.55,'Critical PL Resource Usage (%)','axis')
    label(g,0,0,'Interval (ns)','axis',transform='translate(36.8 325.4) rotate(-90)')

def legends(svg):
    for i,title in enumerate(['Preference','Reuse factor','Shape']):
        x,y,w,h=LAYOUT['legend_boxes'][i]
        g=group(svg,'legend-'+title.lower().replace(' ','-'))
        node(g,'rect',x=x,y=y,width=w,height=h,rx=3.8,fill='white',fill_opacity=.80,
             stroke=PALETTE['frame'],stroke_width=1.8)
        label(g,x+w/2-0.55,84.05,title,'legend')
        entries=[['AIE preferred','PL preferred','LARE'],
                 [f'rf={rf}' for rf in reversed(REUSE)],list(SERIES)][i]
        for j,entry in enumerate(entries):
            cy=106.25+j*28.45
            left=x+(12 if i==1 else 5.8)
            right=left+40.5
            if i==0 and j<2:
                node(g,'rect',x=left,y=cy-7,width=38.2,height=14,
                     fill=PALETTE[['aie_key','pl_key'][j]])
            elif i==0:
                line(g,left,cy,right,cy,'black',2.7,stroke_dasharray='10 5')
                cross(g,(left+right)/2,cy,7.7)
            elif i==1:
                line(g,left,cy,right,cy,PALETTE['reuse'],2.8)
                marker(g,(left+right)/2,cy,list(reversed(REUSE))[j],PALETTE['reuse'],8.4)
            else:
                line(g,left,cy,right,cy,PALETTE[entry],3.85)
            label(g,right+12.8,cy+6.25,entry,'legend','start')

def main():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',{'xmlns':'http://www.w3.org/2000/svg','width':str(w),'height':str(h),
                          'viewBox':f'0 0 {w} {h}','font-family':FONTS['family']})
    node(svg,'rect',width=w,height=h,fill=PALETTE['paper'])
    # The supplied bitmap has softly antialiased edges from publication scaling.
    optics=node(node(svg,'defs'),'filter',id='publication-softening',
                x='-2%',y='-2%',width='104%',height='104%',color_interpolation_filters='sRGB')
    node(optics,'feGaussianBlur',stdDeviation=.72)
    figure=node(svg,'g',id='benchmark-figure',filter='url(#publication-softening)')
    plot(figure)
    axes(figure)
    legends(figure)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
