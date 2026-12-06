"""Generate the latency sweep and its AIE column-placement schematics."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(white='#ffffff', ink='#000000', shade='#e8e8e8', grid='#f2f2f2', grid_line='#788990',
               peach='#f4d5c5', tile_grid='#cab1a3', outline='#042433',
               arrow='#a02b93', red='#d62728', pink='#ff9896', badge='#ff0000',
               total='#7f7f7f', pk='#1f77b4', pn='#9ecae1', axis='#393939',
               guide='#d3d3d3')
FONTS = dict(plot='DejaVu Serif', diagram='Nimbus Roman', math='DejaVu Sans')
LAYOUT = dict(canvas=(1078,1039), latency=(68.2,75,367.4,458.3),
              bars=(97.6,606.1,338,351.4), grid_origin=(451,20.45),
              cell=(19.571,31.185), columns=31, layers=8)
TILINGS = [(2,6),(3,4),(4,3),(6,2)]
LATENCY = [(3.914,3.770,3.884,4.421),(.56,.485,.452,.46)]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent,'g',id=name)


def rect(g,x,y,w,h,fill,**attrs):
    return node(g,'rect',x=x,y=y,width=w,height=h,fill=fill,**attrs)


def line(g,x,y,u,v,color,width=1,**attrs):
    return node(g,'line',x1=x,y1=y,x2=u,y2=v,stroke=color,stroke_width=width,**attrs)


def label(g,x,y,s,size=18,width=None,font='plot',anchor='middle',rotate=0,**attrs):
    if width:
        attrs.update(textLength=width,lengthAdjust='spacingAndGlyphs')
    if rotate:
        attrs['transform']=f'rotate({rotate} {x} {y})'
    t=node(g,'text',x=x,y=y,font_size=size,font_family=FONTS[font],text_anchor=anchor,**attrs)
    t.text=str(s)
    return t


def math_pair(g,x,y,size,vertical=False):
    t=label(g,x,y,'(',size,font='math',rotate=-90 if vertical else 0,font_style='italic')
    for sub,tail in [('K',', '),('N',')')]:
        node(t,'tspan').text='P'
        node(t,'tspan',dy=size*.21,font_size=size*.7).text=sub
        node(t,'tspan',dy=-size*.21).text=tail
    if vertical:
        node(t,'tspan',font_style='normal',font_family=FONTS['plot']).text=' tiling'


def latency_plot(svg):
    g=group(svg,'latency-sweep')
    x,y,w,h=LAYOUT['latency']
    base=y+h
    xs=[x+w*(i+.5)/4 for i in range(4)]
    rect(g,x+w/2,y,w/2,h,P['shade'])
    for i in range(6):
        yy=base-i*90.04
        line(g,x,yy,x+w,yy,P['guide'],.6,opacity=.64)
        line(g,x-4,yy,x,yy,P['axis'])
        label(g,54.3,yy+6.5,i,18.1)
    for xx,pair in zip(xs,TILINGS):
        line(g,xx,base,xx,base+4,P['axis'])
        label(g,xx,556,str(pair).replace(' ',''),18.7)
    rect(g,x,y,w,h,'none',stroke=P['axis'],stroke_width=1.15)
    line(g,x+w/2,y+2,x+w/2,base,P['ink'],1.6,stroke_dasharray='2 2.6')
    for i,values in enumerate(LATENCY):
        series=group(g,('eight-layers','single-layer')[i])
        col=(P['red'],P['pink'])[i]
        pts=list(zip(xs,[base-v*90.04 for v in values]))
        node(series,'polyline',points=' '.join(f'{a},{b}' for a,b in pts),fill='none',
             stroke=col,stroke_width=(2.5,2.1)[i],stroke_dasharray=('none','9 3.5')[i])
        for xx,yy in pts:
            node(series,'circle',cx=xx,cy=yy,r=(4.65,4)[i],fill=col)
    label(g,227.5,51.8,'The Cost of exhausting AIE columns',22.3,406)
    label(g,39.4,305.2,'latency (us)',18.6,110,rotate=-90)
    math_pair(g,252,583.7,19)
    for i in range(2):
        xx=x+w*(.25+i*.5)
        label(g,xx,328.7,'placement',18.7)
        label(g,xx,350,'bands = '+str(i+1),18.7)
    rect(g,76,82.8,143.3,48.6,P['white'],rx=2.5,stroke=P['guide'])
    for i,(s,col) in enumerate(zip(['8 layers','single layer'],[P['red'],P['pink']])):
        yy=95+i*21.8
        line(g,81,yy,113.5,yy,col,2.4,stroke_dasharray=('none','8 4')[i])
        node(g,'circle',cx=97.3,cy=yy,r=(4.5,3.9)[i],fill=col)
        label(g,124.3,yy+5.4,s,15.4,anchor='start')


def bar_plot(svg):
    g=group(svg,'parallelism-factors')
    x,y,w,h=LAYOUT['bars']
    rect(g,x,y+h/2,w,h/2,P['shade'])
    unit=26.85
    for k in (0,2,3,4,6,12):
        xx=x+k*unit
        line(g,xx,y,xx,y+h,P['guide'],.65,opacity=.6)
        line(g,xx,y+h,xx,y+h+4,P['axis'])
        label(g,xx,977.3,k,15)
    for i,(k,n) in enumerate(TILINGS):
        cy=y+h*(i+.5)/4
        label(g,89.3,cy+6.8,f'({k},{n})',18.7,anchor='end')
        line(g,x-4,cy,x,cy,P['axis'])
        for j,(value,col) in enumerate(zip((k*n,k,n),('total','pk','pn'))):
            rect(g,x,cy+(j-1.5)*13.4,unit*value,13.4,P[col])
    line(g,x,y+h/2,x+w,y+h/2,P['ink'],1.6,stroke_dasharray='2 2.6')
    rect(g,x,y,w,h,'none',stroke=P['axis'],stroke_width=1.1)
    label(g,266.4,999,'Parallelism factor',18.6)
    math_pair(g,36.1,782,18.6,True)
    rect(g,327,613.8,101.5,72.5,P['white'],fill_opacity=.8,stroke=P['guide'],rx=3)
    for i,(col,subs) in enumerate(zip(('total','pk','pn'),('KN','K','N'))):
        yy=631.6+i*22.6
        rect(g,333.1,yy-10.9,30,10.9,P[col])
        t=label(g,375.3,yy,'',14.5,font='math',anchor='start',font_style='italic')
        for j,sub in enumerate(subs):
            node(t,'tspan',dy=(-3 if j else 0)).text=('×' if j else '')+'P'
            node(t,'tspan',dy=3,font_size=11).text=sub


def arrow(g,x,end,y):
    c=P['arrow']
    line(g,x+4,y,end-4,y,c,2.25)
    for tip,dx in ((x,7),(end,-7)):
        node(g,'polygon',points=f'{tip},{y} {tip+dx},{y-3.7} {tip+dx},{y+3.7}',fill=c)


# Measured word centers (relative to label center) and advance widths.
WORD_LAYOUT = {
    '8 layers,': ((-34.8, 9), (9.7, 60)),
    'each (8,192,192) always tiled into 12 compute tiles': ((-227.3, 42), (-143.3, 106), (-49.8, 63), (11.2, 41), (60.2, 37), (98.7, 20), (159.2, 83), (228.7, 40)),
    '16 columns used': ((-69.0, 20), (-11.0, 80), (58.0, 42)),
    '24 columns used': ((-69.7, 21), (-10.7, 79), (58.8, 42)),
    '31 columns available': ((-91.4, 19), (-30.9, 80), (58.6, 83)),
    '4 columns used in': ((-90.1, 12), (-36.1, 79), (33.4, 42), (71.9, 17)),
    'the second band': ((-80.1, 31), (-23.6, 64), (41.4, 46)),
    '32 columns needed': ((-82.3, 21), (-22.8, 80), (58.7, 67)),
    '28 columns used in the first band': ((-154.3, 21), (-94.8, 80), (-25.8, 42), (13.7, 17), (46.2, 30), (89.2, 38), (140.7, 47)),
    '48 columns needed': ((-81.7, 22), (-22.7, 80), (58.8, 67)),
    '30 columns used in the first band': ((-153.7, 22), (-94.7, 80), (-24.7, 42), (13.8, 17), (46.3, 30), (88.3, 36), (141.3, 46)),
    '18 columns used in the 2nd band': ((-151.2, 18), (-93.8, 79), (-24.2, 42), (14.8, 16), (47.8, 30), (88.8, 34), (138.2, 47)),
}


def callout(g,box,rows):
    x,y,w,h=box
    rect(g,x,y,w,h,P['white'],rx=4,fill_opacity=.70)
    for baseline,s,width in rows:
        positions=WORD_LAYOUT.get(s)
        if positions:
            row=node(g,'g',aria_label=s)
            for word,(offset,advance) in zip(s.split(),positions):
                label(row,x+w/2+offset,baseline,word,19.5,advance,font='diagram',stroke=P['ink'],stroke_width=.38)
        else:
            label(g,x+w/2,baseline,s,20,width,font='diagram')


def badge(g,cx,cy,s,vertical=False):
    b=node(g,'g',transform=f'translate({cx} {cy}) rotate({-90 if vertical else 0})')
    rect(b,-39,-15.7,78,31.4,P['white'],rx=2.7,fill_opacity=.7,stroke=P['badge'],stroke_width=1.6)
    label(b,0,6.3,s,20.5,56,font='diagram',fill=P['badge'])


def placement(svg):
    g=group(svg,'column-placement')
    x,y=LAYOUT['grid_origin']
    dx,dy=LAYOUT['cell']
    cols=LAYOUT['columns']
    X=lambda i:x+i*dx
    # Raster reference has small row-position variations at panel joins.
    row_y=(20.7,51.31,82.48,113.64,145.1,176.15,207.48,238.51,269.51,
           300.6,331.77,363.1,394.24,425.5,456.76,487.9,519.39,
           550.58,581.56,612.96,644.05,675.36,706.74,737.7,768.7,
           799.75,831,862.31,893.48,924.64,956.11,987.15,1018.13)
    Y=lambda i:row_y[i]
    rect(g,451.5,y,X(cols)-451.5,dy*32,P['grid'])
    for i in range(1,cols):
        line(g,X(i),y,X(i),Y(32),P['grid_line'],1.02)
    for j in range(1,32):
        line(g,x,Y(j),X(cols),Y(j),P['grid_line'],1.02)

    def band(layer,k,n,row,count):
        """Place a run of adjacent k-column by n-row layer footprints."""
        wide=k*count
        rect(layer,x,Y(row),wide*dx,Y(row+n)-Y(row),P['peach'])
        for i in range(1,wide):
            boundary=i%k==0
            line(layer,X(i),Y(row),X(i),Y(row+n),
                 P['outline'] if boundary else P['tile_grid'],1.8 if boundary else 1)
        for j in range(1,n):
            line(layer,x,Y(row+j),X(wide),Y(row+j),P['tile_grid'],1)
        rect(layer,x+.5,Y(row),wide*dx-.5,Y(row+n)-Y(row),'none',stroke=P['outline'],stroke_width=1.65)

    for index,(k,n) in enumerate(TILINGS):
        layer=group(g,f'tiling-{k}x{n}')
        fit=min(cols//k,LAYOUT['layers'])
        bottom=8*(index+1)
        band(layer,k,n,bottom-n,fit)
        if fit<LAYOUT['layers']:
            band(layer,k,n,bottom-2*n,LAYOUT['layers']-fit)
        if index<3:
            line(g,x,Y(bottom),X(cols),Y(bottom),P['outline'],2.4)
    rect(g,451.5,20.6,606,997.6,'none',stroke=P['outline'],stroke_width=1.15)
    a=group(g,'column-dimensions')
    for stop,yy in [(16,114.6),(24,415.7),(31,536.5),(4,622.1),(28,689.5),
                    (31,802),(18,904.9),(30,966.9)]:
        arrow(a,x,X(stop),yy)
    callout(g,(473.5,24.4,564.6,54.4),[(47.1,'8 layers,',81),(70.7,'each (8,192,192) always tiled into 12 compute tiles',499)])
    callout(g,(503,117.6,217,36.2),[(142.7,'16 columns used',162)])
    callout(g,(574.1,419,217.2,36.3),[(444.2,'24 columns used',162)])
    for yy in (541,806.5):
        callout(g,(780.7,yy,249.3,36.4),[(yy+25,'31 columns available',202)])
    callout(g,(532.8,606.6,208.7,63.9),[(633.7,'4 columns used in',178),(657.1,'the second band',160)])
    for yy,xx,needed,used in [(695.8,574.3,32,28),(970.9,617.1,48,30)]:
        base=(723.1 if needed==32 else 988.1)
        callout(g,(xx,yy,382.1,64.2 if needed==32 else 43.8),
                [(base,f'{needed} columns needed',186),(base+23.5,f'{used} columns used in the first band',330)])
    callout(g,(453.5,909.1,348.5,43.2),[(937.7,'18 columns used in the 2nd band',327)])
    for (k,n),(cx,cy,vertical) in zip(TILINGS,[(470.5,224.6,True),(481,468.8,True),(490.4,724,False),(509.8,994.5,False)]):
        badge(g,cx,cy,f'({k}×{n})',vertical)


P=PALETTE
def main():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    rect(svg,0,0,w,h,P['white'])
    latency_plot(svg)
    bar_plot(svg)
    placement(svg)
    # Indenting mixed text/tspan content would introduce visible spaces.
    def indent_groups(element, depth=0):
        if len(element) and element.tag != 'text':
            element.text='\n'+'  '*(depth+1)
            for child in element:
                indent_groups(child, depth+1)
                child.tail=element.text
            element[-1].tail='\n'+'  '*depth
    indent_groups(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
