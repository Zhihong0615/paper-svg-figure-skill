"""Draw the ARMOR compute engines in reference-image pixel coordinates."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = dict(page='#ffffff', frame='#f5f5f5', conv='#e7eef7', conv_edge='#acbfda',
    pool='#e5eee4', pool_edge='#b3d0a5', gemm='#ebe5ee', gemm_edge='#c0acca',
    buffer='#fff1cc', gold='#d5b556', word='#ffcc99', orange='#d69a00',
    gray='#666666', black='#000000', violet='#56507d', wire='#795d86',
    chip='#e1d5e7', chip_edge='#9573a6', tile='#efe3f6', tile_edge='#ad8abe',
    tree='#eff5e9', add='#d5e7d4', add_edge='#81b366', green='#336600',
    compare='#ecf4ff', cmp_edge='#0f739d', cmp_node='#d9e7fb', navy='#23445c',
    blue='#3b65ac', mac='#cce4ff', mac_edge='#6b8ebe', array='#ddeafa',
    array_edge='#98b1d4', legend='#e8f0fc', mini='#f5eef9', cyan='#bfe8ea',
    teal='#299ca3', none='none')
FONTS = dict(sans='Liberation Sans', math='DejaVu Serif')
LAYOUT = dict(canvas=(1603,961), frame=(20.3,20.3,1562.4,920.4),
    convolution=(481.3,69.4,965.5,387.9), maxpool=(144.4,525.4,413.5,363.2),
    gemm=(760.6,525.4,486.7,363.2), multiplier_layers=[(605.8,96.6),(658,148),(689.6,166.3)],
    multiplier_grid=(5,5), gemm_grid=(5,5), grid_pitch=(52.24,50.7),
    adder_layers=[(970.8,97.9),(1017,139.9),(1041.5,166.5)])

def elem(g,tag,**attrs):
    return ET.SubElement(g,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(g,name):
    return elem(g,'g',id=name)

def rect(g,x,y,w,h,r,fill,edge='none',sw=1.3,**attrs):
    return elem(g,'rect',x=x,y=y,width=w,height=h,rx=r,fill=PALETTE[fill],
                stroke=PALETTE[edge],stroke_width=sw,**attrs)

def route(g,points,c,w,head=0,half=None,notch=0,**attrs):
    """Polyline with an optional filled arrowhead in user-space units."""
    points=list(points)
    if head:
        x,y=points[-1]
        dx,dy=x-points[-2][0],y-points[-2][1]
        d=math.hypot(dx,dy)
        u,v=dx/d,dy/d
        h=half or head*.57
        bx,by=x-head*u,y-head*v
        tipbase=(bx+notch*u,by+notch*v)
        corners=[(x,y),(bx-h*v,by+h*u),tipbase,(bx+h*v,by-h*u)]
        elem(g,'polygon',points=coords(corners),fill=PALETTE[c])
        points[-1]=tipbase
    elem(g,'polyline',points=coords(points),fill='none',stroke=PALETTE[c],stroke_width=w,**attrs)

def coords(points):
    return ' '.join(f'{x:.3f},{y:.3f}' for x,y in points)

def label(g,x,y,s,size=25.12,rotate=False):
    t=elem(g,'text',x=x,y=y,font_family=FONTS['sans'],font_size=size,text_anchor='middle')
    if rotate:
        t.set('transform',f'rotate(-90 {x} {y})')
    t.text=s
    return t

def vertical(g,x,y,lines,size=23.75):
    for i,s in enumerate(lines):
        label(g,x+(i-(len(lines)-1)/2)*29+size*.26,y-0.8,s,size,True)

def buffer(g,x,y,w,h,lines,r=10):
    rect(g,x,y,w,h,r,'buffer','gold')
    vertical(g,x+w/2+(1.0 if len(lines)==2 else 0),y+h/2+(0.8 if h>180 and len(lines)==2 else 0),lines)

def stream(g,x,y,w):
    """Output stream with three illustrated words and continuation dots."""
    pts=[(x,y),(x+w-36,y),(x+w-36,y-15),(x+w,y+30),(x+w-36,y+75),
         (x+w-36,y+60),(x,y+60)]
    elem(g,'polygon',points=coords(pts),fill=PALETTE['buffer'],stroke=PALETTE['gold'],stroke_width=1.3)
    for xx in [x+6,x+27.5,x+w-46]:
        rect(g,xx,y+5,15.5,50.5,3,'word','orange')
    for xx in (x+48.5,x+59.5,x+70):
        if xx<x+w-47:
            rect(g,xx,y+28.5,2.4,2.4,0,'orange')

def shell(g,key,fill,edge):
    rect(g,*LAYOUT[key],58 if key=='convolution' else 54.5,fill,edge,2.7,stroke_dasharray='8.37 8.37')

def node(g,x,y,s,fill,edge,w=2.7):
    rect(g,x-s/2,y-s/2,s,s,3.5,fill,edge,w)

def reduction(g,x,y,kind):
    """Balanced eight-leaf reduction with comparator or adder symbols."""
    pool=kind=='pool'
    dx=[0,42,87,140] if pool else [0,42,87.5,140.5]
    dy=33.5
    xs=[x+d for d in dx]
    color='navy' if pool else 'green'
    levels=[[y+dy*((2**level-1)/2+i*2**level)-(1.5 if level>=2 else 0) for i in range(8>>level)] for level in range(4)]
    for i,ys in enumerate(levels):
        for j,cy in enumerate(ys):
            if i:
                for sy in levels[i-1][2*j:2*j+2]:
                    route(g,[(xs[i-1]+11,sy),(xs[i]-11,cy)],color,3.4,7,3.8,2)
            else:
                route(g,[(x-39,cy),(x-11,cy)],color,3.5,6,4)
            node(g,xs[i],cy,22.1,'cmp_node' if pool else 'add','mac_edge' if pool else 'add_edge')

def multiplier(g,x,y):
    cols,rows=LAYOUT['multiplier_grid']
    sx,sy=LAYOUT['grid_pitch']
    rect(g,x,y,279.2,269.5,40,'tile','tile_edge',1.35,fill_opacity=.92)
    for row in range(rows):
        for col in range(cols):
            xx,yy=x+17.7+col*sx,y+16.8+row*sy
            for k in range(cols-col):
                cy=yy+4.3+min(row,1)*1.5+6.25*k+.15*col
                route(g,[(xx-(10.4 if col==0 else sx-34.7),cy),(xx,cy)],'wire',1.45,
                      3.6 if k==cols-col-1 else 0)
            for k in range(rows-row):
                cx=xx+4.6-.24*col+6.25*k+row*6-.12*row
                route(g,[(cx,yy-(10 if row==0 else sy-34)),(cx,yy)],'wire',1.45,
                      3.6 if k==0 else 0)
            rect(g,xx,yy,34.6,34,4.4,'chip','chip_edge')

def convolution(root):
    g=group(root,'convolution-engine')
    shell(g,'convolution','conv','conv_edge')
    buffer(g,373.2,73.4,86.4,185.2,['Circular K-row','Input Buffer'],13)
    buffer(g,371.9,276.4,89.9,176.3,['Weight/','Bias Buffer'],13)
    for y in (172.4,345.6):
        route(g,[(459.8,y),(505.6,y)],'violet',2.7,17,9,4.5)
    rect(g,506.8,113.6,57.4,289.2,8.2,'frame','gray')
    vertical(g,535.5,257.6,['Interconnection Network'])
    route(g,[(564,263.3),(580.4,263.3)],'violet',2.7)
    route(g,[(580.4,137.8),(580.4,324.2)],'violet',2.2)
    for i,((x,y),(bx,by)) in enumerate(zip(LAYOUT['adder_layers'],[(915.4,96.6),(962.1,139.9),(986.2,166.5)])):
        p=group(g,f'adder-tree-{i+1}')
        rect(p,x,y,183,270.5,27,'tree','gray')
        rect(p,bx,by,41.5,265.3,6,'frame','gray')
        reduction(p,x+25.6,y+16.2,'adder')
    label(g,1178,403,'Adder',21.3)
    label(g,1181,428,'Tree',21.3)
    for i,(x,y) in enumerate(LAYOUT['multiplier_layers']):
        p=group(g,f'convolution-pe-{i+1}')
        multiplier(p,x,y)
    for i in range(5):
        yy=(137.8,185,231.3,282.4,324.2)[i]
        route(g,[(580.4,yy),(605.1,yy)],'violet',2.1,15,7.5,4)
        route(g,[(580.4,yy),(630.3,yy+42.5),(658,yy+42.5)],'violet',2,14.5,7.4,4)
        route(g,[(630.3,yy+42.5),(663.3,yy+69.6),(689.3,yy+69.6)],'violet',2,15,7.5,4)
        ey=(201.8,252.1,302.4,352.5,403.4)[i]
        route(g,[(955.8,ey),(985,ey)],'violet',3.5,6,4)
    for a,b,c in [((885.8,118.5),(914,143.6),'violet'),((625.6,371.4),(656,397),'violet'),
                  ((1153.8,113.5),(1184,141),'add_edge'),((1305.3,223.8),(1324,263),'gray')]:
        route(g,[a,b],c,4,stroke_dasharray='4 13')
    for x,y,bx,by,h,txt in [(1233.9,136.9,1267.4,96.6,120.2,'last'),(1270.1,298.8,1303.6,263.9,83.9,'first')]:
        route(g,[(x-54,y+2),(x-13,y+2)],'green',3.5,6)
        elem(g,'circle',cx=x,cy=y,r=12.4,fill=PALETTE['frame'],stroke=PALETTE['gray'],stroke_width=1.4)
        route(g,[(x-8,y+1),(x+8,y+1)],'black',2.8)
        route(g,[(x,y-7),(x,y+9)],'black',2.8)
        route(g,[(x+13,y+2),(bx,y+2)],'gray',1.4,12.5,6.6,4)
        rect(g,bx,by,30.6,h,4.8,'frame','gray')
        if txt=='last':
            t=label(g,bx+19.5,by+h/2,'Buffer ',16,True)
            elem(t,'tspan',font_style='italic').text='(N'
            elem(t,'tspan',dy=3,font_size=12,font_style='italic').text='pe'
            elem(t,'tspan',dy=-3,font_style='italic').text='-1)'
        else:
            vertical(g,bx+15.4,by+h/2,['Buffer 0'],16)
        ry=236.2 if txt=='last' else 361.6
        route(g,[(bx+15.4,by+h),(bx+15.4,ry),(x,ry),(x,y+13)],'gray',1.4,12,6.3,4)
        middle=155.9 if txt=='last' else 306.6
        route(g,[(bx+31,middle),(1353.3,middle),(1353.3,251),(1380.5,251)],'gray',2.7,16.7,8.8,4)
    label(g,1311,403,'Convolution')
    label(g,1311,434,'Engine')
    stream(g,1382.4,222.5,115.9)

def pooling(root):
    g=group(root,'maxpool-engine')
    shell(g,'maxpool','pool','pool_edge')
    buffer(g,61.1,556.2,51.4,301.2,['Input Buffer'],7)
    pool_ports=[600.5,646.4,698.6,749.4,791.8]
    unroll_ports=[629.4,674.5,728,777.8,821.7]
    for ports,source_y,xx,c in [(pool_ports,697.6,161.6,'cmp_edge'),
                                 (unroll_ports,710.5,193.8,'chip_edge')]:
        route(g,[(112.5,source_y),(128.3,source_y)],c,1.3)
        route(g,[(128.3,ports[0]),(128.3,ports[-1])],c,1.3)
        for yy in ports:
            route(g,[(128.3,yy),(xx,yy)],c,1.3,12.7,6.4,4)
    for i,(x,y,bx,by) in enumerate([(217,547.4,161.6,547.2),(243.5,590.4,193.8,594.6)]):
        p=group(g,f'comparator-tree-{i+1}')
        rect(p,x,y,183 if i==0 else 192.5,271 if i==0 else 283.6,29,'compare','cmp_edge')
        rect(p,bx,by,41.5,265.5,6,'frame','gray')
        reduction(p,x+(25.8 if i==0 else 31.6),y+(15.9 if i==0 else 20.2),'pool')
    vertical(g,213.7,728.6,['Loop Unroll'])
    label(g,363.4,862,'Comparators',21.3)
    for y in unroll_ports:
        route(g,[(128.5,y),(193.8,y)],'chip_edge',1.3,12.7,6.4,4)
    route(g,[(400,563.6),(431,590.5)],'cmp_edge',4,stroke_dasharray='4 13')
    route(g,[(400,582.1),(466,582.1),(466,679.9),(494.1,679.9)],'gray',1.35,13,6.6,4)
    route(g,[(436,732),(494.1,731.3)],'gray',1.35,13,6.6,4)
    route(g,[(473.2,686),(473.2,724)],'gray',2.6,stroke_dasharray='3 8')
    stream(g,494.8,676.7,121.2)
    label(g,493,830,'Maxpool')
    label(g,493,860,'Engine')

def gemm(root):
    g=group(root,'gemm-engine')
    shell(g,'gemm','gemm','gemm_edge')
    for i,(x,y) in enumerate([(801.6,563.5),(814.5,577.4),(828.5,591.2)]):
        rect(g,x,y,278.7,269.1,40,'array','array_edge',1.35,fill_opacity=.6)
    route(g,[(726.6,548.6),(1068,551)],'blue',5.6)
    route(g,[(723.2,778.6),(784.4,778.6)],'blue',5.6)
    route(g,[(784.4,624.4),(784.4,834)],'blue',5.3)
    route(g,[(1134.7,618.4),(1134.7,829.2)],'blue',5.3)
    cols,rows=LAYOUT['gemm_grid']
    sx,sy=LAYOUT['grid_pitch']
    for j in range(cols):
        x=866.2+j*50.5
        route(g,[(x,548.7+j*.35),(x,607.5)],'blue',8.3,10.8,9.4)
    for i in range(rows):
        y=624.3+i*sy
        route(g,[(784.4,y+3.1),(840.9,y+3.1)],'blue',8.3,11,9.4)
        route(g,[(1094.8,y-1.7),(1135,y-1.7)],'blue',8.3)
        for j in range(cols):
            x=862.6+j*sx
            if j+1<cols: route(g,[(x+17.5,y+.5),(x+34.6,y+.5)],'black',4.6,7.3,5.9)
            if i+1<rows: route(g,[(x,y+17),(x,y+34)],'black',4.6,7.4,5.8)
            rect(g,x-17.5,y-17,35,34,4.6,'mac','mac_edge',2.8)
    route(g,[(1135,723.6),(1171.9,723.6)],'blue',8.3,11,9.3)
    stream(g,1172.4,694.3,121.2)
    buffer(g,661.7,524.6,64,161.7,['Weight/ Bias','Buffer'],9)
    buffer(g,658.9,697.5,64,157.5,['Input Buffer'],9)
    label(g,1188,823,'GEMM')
    label(g,1188,853,'Engine')

def legends(root):
    g=group(root,'convolution-key')
    rect(g,115.7,95.9,208.2,339.1,31,'page','gray',2.8,stroke_dasharray='8.37 8.37')
    label(g,220.4,146,'Multiplier Unit')
    rect(g,205.6,165.1,30,27.9,4,'chip','chip_edge')
    label(g,219.3,249,'Adder Unit')
    node(g,219.1,278.3,25.3,'add','add_edge')
    label(g,219.3,336.2,'Convolution PE')
    rect(g,159.5,351.8,122,64.2,10.6,'mini','gemm_edge')
    for i in range(2):
        for j in range(3): rect(g,171.9+j*37.2,358.6+i*29,23.3,21.2,3.5,'chip','chip_edge')
    g=group(root,'gemm-key')
    rect(g,1318.5,550.7,223.4,312.4,34,'page','gray',2.8,stroke_dasharray='8.37 8.37')
    label(g,1431.5,597.2,'MAC Unit')
    rect(g,1335.1,637.3,34.8,33.9,4.6,'mac','mac_edge',2.8)
    for y,z in [(636.7,612.8),(671.3,696.5)]:
        route(g,[(1370,y),(1384,z)],'blue',2.7,stroke_dasharray='8 8')
    rect(g,1382.4,608.7,139.3,94.6,15,'cyan','teal',2.7,stroke_dasharray='8.37 8.37')
    for pts in [[(1386.6,650.1),(1415,650.1)],[(1426.5,612),(1426.5,636.8)],
                [(1437,649.5),(1473.5,649.5),(1473.5,664.1)],
                [(1386.6,677.5),(1463.5,676.8)],[(1484,675.4),(1520.9,675.4)]]:
        route(g,pts,'black',1.25,13,6.3,4)
    for x,y,s in [(1425.6,647.4,'×'),(1473,673.8,'+')]:
        elem(g,'circle',cx=x,cy=y,r=8.9,fill='none',stroke='black',stroke_width=1.5)
        label(g,x,y+6.5,s,20)
    label(g,1430,746,'GEMM PE')
    rect(g,1348,758.3,166,88,13,'legend','array_edge')
    for i in range(2):
        for j in range(4):
            rect(g,[1358.5,1398.8,1435.5,1473.1][j]+(1 if i and j==0 else 0),768.5+i*39,28,28,4,'cmp_node','mac_edge',2.8)

def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    elem(root,'title').text='Convolution, max-pooling and GEMM compute engines'
    rect(root,0,0,w,h,0,'page')
    rect(root,*LAYOUT['frame'],55,'frame')
    convolution(root)
    pooling(root)
    gemm(root)
    legends(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__ == '__main__':
    main()
