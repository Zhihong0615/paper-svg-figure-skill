"""Draw the three panels of the DiTile-DGNN example in reference pixel units."""
from math import atan2, cos, sin
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(black='#000000', white='#ffffff', panel='#f3f2f2', inset='#f1f0f0',
               kernel='#b7a9ca', layer='#4d6499', recurrent='#1697a3', flow='#2d75b6',
               A='#c07992', B='#585958', C='#778abd', D='#ec7c30', E='#ffc000',
               F='#fbe4d5', G='#eea484', mutedA='#d3afbb', mutedB='#9e9e9e',
               mutedC='#aeb7d1', mutedD='#e9b08a', mutedE='#f3d272', mutedF='#f1e4dd',
               mutedEdge='#727272', matrix='#e7e6e6', outline='#172c51', gray='#7e7f7e',
               final='#d25959', red='#c00000', gcn='#61779f', rnn='#19a1a9',
               memory='#5ca741', hidden='#405a8c', input='#f49b7c', aggA='#be6f87',
               aggC='#6980b3', aggF='#fee1d2', aggB='#747375')
FONTS = dict(sans='Liberation Sans', math='Liberation Serif', kernel='Inter',
             caption='Lato', condensed='DejaVu Sans')
LAYOUT = dict(canvas=(1031, 653), overview=(21.07,21.67,586.5,608.01),
              gcn=(618.9,22.65,389.25,267.2), rnn=(619.45,295.2,389.1,334.4))
# Rows correspond to output states at 1, 2, T, then hidden states at 1, 2, T.
MATRICES = [
    (73.66,292.97,79.69,[6.38,25.53,46.27,78.18],365.8,'F'),
    (252.17,296.16,79.69,[4.78,25.52,44.67,78.18],368.3,'G'),
    (470.52,297.75,81.28,[4.79,25.53,44.67,78.19],371.4,'G'),
    (75.26,492.44,81.28,[6.38,27.13,46.28,79.79],565.2,'F'),
    (253.77,495.63,79.69,[6.38,25.53,46.28,78.2],569.9,'G'),
    (472.11,497.23,81.28,[6.38,25.53,46.27,78.19],571.5,'G')]
GATES = [('Sigmoid',318.95,359.0,340.55), ('Sigmoid',393.7,434.15,415.45),
         ('Tanh',470.85,511.2,492.6), ('Sigmoid',548.2,588.3,569.95)]

def color(k):
    return PALETTE.get(k,k)

def el(parent, tag, **attrs):
    return ET.SubElement(parent,tag,{k.replace('_','-'):str(round(v,3) if isinstance(v,float) else v)
                                     for k,v in attrs.items() if v is not None})

def group(parent,name,**attrs):
    return el(parent,'g',id=name,**attrs)

def rect(p,x,y,w,h,fill,edge=None,sw=1,**kw):
    return el(p,'rect',x=x,y=y,width=w,height=h,fill=color(fill),stroke=color(edge),stroke_width=sw,**kw)

def ellipse(p,x,y,rx,ry,fill,edge=None,sw=1):
    return el(p,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=color(fill),stroke=color(edge),stroke_width=sw)

def path(p,d,edge='black',sw=1,fill='none',dash=None):
    return el(p,'path',d=d,fill=color(fill),stroke=color(edge),stroke_width=sw,stroke_dasharray=dash)

def points(coords):
    return ' '.join(f'{x:.3f},{y:.3f}' for x,y in coords)

def line(p,coords,edge='black',sw=1,dash=None):
    el(p,'polyline',points=points(coords),fill='none',stroke=color(edge),stroke_width=sw,stroke_dasharray=dash)

def polygon(p,coords,fill):
    el(p,'polygon',points=points(coords),fill=color(fill))

def arrow(p,coords,edge='black',sw=1.6,head=9,half=5):
    """Route a polyline, placing its arrow tip at the last point."""
    x,y=coords[-1]
    a=atan2(y-coords[-2][1],x-coords[-2][0])
    bx,by=x-head*cos(a),y-head*sin(a)
    line(p,[*coords[:-1],(bx,by)],edge,sw)
    polygon(p,[(x,y),(bx-half*sin(a),by+half*cos(a)),(bx+half*sin(a),by-half*cos(a))],edge)

def label(p,x,y,s,size=20,fill='black',bold=True,math=False,anchor='start',sx=1,angle=0,font=None):
    node=el(p,'text',transform=f'translate({x} {y}) rotate({angle}) scale({sx} 1)',
            text_anchor=anchor,font_family=FONTS[font or ('math' if math else 'sans')],font_size=size,
            font_weight='bold' if bold else 'normal',font_style='italic' if math else None,
            fill=color(fill))
    node.text=s
    return node

# Character advances in reference pixels keep the original compact lettering
# editable as words, including when a replacement font has different kerning.
LETTERING = {
    'GNN Kernel': ('kernel', 22.25, 0.97, (0.0, 16.33, 33.89, 50.42, 55.62, 70.11, 82.86, 90.83, 105.14, 117.89)),
    'GCN Layers': ('condensed', 22.3, 0.913, (0.0, 15.93, 30.94, 46.78, 52.64, 63.25, 74.24, 85.41, 98.51, 106.17)),
    'RNN Kernel': ('kernel', 22.25, 0.971, (0.0, 14.77, 32.31, 48.83, 53.59, 68.08, 81.18, 88.79, 103.11, 116.21)),
    'Feature Vectors': ('kernel', 19.65, 0.959, (0.0, 11.32, 22.31, 32.4, 39.82, 52.73, 60.51, 71.78, 75.82, 89.1, 100.26, 109.99, 117.92, 130.66, 137.57)),
    'Output': ('kernel', 20.0, 0.957, (0.0, 15.97, 27.52, 35.11, 46.49, 59.44)),
    'Feature': ('kernel', 20.0, 0.939, (0.0, 11.18, 22.43, 32.35, 39.95, 52.89, 60.66)),
    'Vectors': ('condensed', 19.65, 0.858, (0.0, 12.79, 24.04, 33.59, 41.88, 54.13, 61.54)),
    'Hidden': ('kernel', 20.35, 0.863, (0.0, 14.02, 18.8, 31.57, 42.78, 54.17)),
    'Final': ('kernel', 20.0, 0.956, (0.0, 11.49, 15.92, 28.65, 38.4)),
    'Aggregation': ('caption', 19.15, 1.061, (0.0, 13.06, 23.16, 33.95, 41.52, 51.46, 62.27, 71.97, 80.25, 85.1, 96.13)),
    'Combination': ('condensed', 18.075, 0.894, (0.0, 11.11, 22.18, 39.05, 50.04, 56.35, 67.29, 77.64, 85.39, 90.65, 101.54)),
    'GCN layer': ('condensed', 18.175, 0.882, (0.0, 12.19, 24.09, 37.06, 42.98, 47.59, 57.7, 67.32, 77.83)),
    'RNN Kernel side': ('condensed', 18.3, 0.768, (0.0, 10.15, 22.44, 33.32, 38.77, 47.94, 57.65, 64.89, 73.9, 83.5)),
    'Sigmoid': ('caption', 14.425, 0.995, (0.0, 7.15, 10.59, 18.67, 30.66, 39.24, 42.88)),
    'weights': ('caption', 18.575, 0.974, (0.0, 14.19, 23.08, 27.11, 36.4, 45.95, 52.24)),
}

def lettering(p,x,y,s,fill='black',angle=0):
    key=s+' side' if s=='RNN Kernel' and angle else s
    family,size,sx,advances=LETTERING[key]
    node=label(p,x,y,s,size,fill,bold=s!='GCN Layers',sx=sx,angle=angle,font=family)
    node.set('x',' '.join(f'{a/sx:.3f}' for a in advances))

def dots(p,x,y,step,r,num=3):
    for i in range(num):
        ellipse(p,x+i*step,y,r,r,'black')

def power(p,x,y,base,exp,size=22.4,fill='black'):
    label(p,x+1.3,y+.15,base,size,fill,math=True,sx=.79 if base=='G' else .93)
    offset={'H':.78,'G':.66,'Z':.63}.get(base,.65)
    digit=exp.isdigit()
    label(p,x+size*offset,y-size*.36,exp,size*(.74 if digit else .72),fill,
          math=not digit,sx=.94,font='math')

def row(p,x,y,w,h,fill,sw=2.13,gap=1.59):
    for i in range(3):
        rect(p,x+i*(w+gap),y,w,h,fill,'black',sw)

def matrix(p,i):
    x,y,w,offsets,dy,last=MATRICES[i]
    g=group(p,['output','hidden'][i//3]+'-'+['first','second','last'][i%3])
    rect(g,x,y,w,102.13,'final' if i==5 else 'matrix','outline',2.13)
    for k,(offset,c) in enumerate(zip(offsets,['A','gray','C',last])):
        row(g,x+9.56,y+offset,19.13,15.96 if (i,k)==(3,1) else 17.55,c)
    for j in range(2):
        dots(g,x+[22,21.7,22.75,22.25,21.9,22.8][i]+j*23,dy,6.6,1.4)

def broad_arrow(p,x,y,w,h,c,side=False):
    if side:
        mid=y+h/2
        polygon(p,[(x,mid-h/4),(x+w-h/2,mid-h/4),(x+w-h/2,y),(x+w,mid),
                   (x+w-h/2,y+h),(x+w-h/2,mid+h/4),(x,mid+h/4)],c)
    else:
        polygon(p,[(x+w/4,y),(x+.75*w,y),(x+.75*w,y+h/2),(x+w,y+h/2),
                   (x+w/2,y+h),(x,y+h/2),(x+w/4,y+h/2)],c)

def snapshot(p,i):
    g=group(p,'graph-'+['first','second','last'][i])
    cx=[146.18,318.3,517.52][i]
    ay=[70.34,71.14,74.34][i]
    cy=[147.75,148.54,151.73][i]
    fx=cx+[52.59,54.19,54.19][i]
    nodes=dict(A=(cx,ay),B=(cx-35.06,ay+38.3),C=(cx,cy),D=(cx-66.94,cy),
               E=(fx,cy),F=(fx,[103.05,103.85,112.64][i]))
    # Edges terminate on node perimeters. The horizontal axis crosses
    # the slightly taller first-snapshot nodes above their centers.
    edge_y=cy-(.8 if i==0 else 0)
    edge_color='black' if i else 'mutedEdge'
    by=nodes['B'][1]
    line(g,[(cx,ay+12.75),(cx,cy-12.35)],edge_color,3.19)
    line(g,[(cx+12.75,edge_y),(fx-12.75,edge_y)],edge_color,3.19)
    line(g,[(fx,nodes['F'][1]+12.8),(fx+.19,cy-13.55)],edge_color,3.19)
    line(g,[(cx-54.19,edge_y),(cx-13.2,edge_y)],edge_color,3.19)
    line(g,[(cx-25.5,by+9.57),(cx-8.89,by+30.24)],edge_color,3.19,
         '2.12 2.12' if i==2 else None)
    line(g,[(cx-57.38,by+30.24),(cx-43.59,by+9.57)],edge_color,3.19)
    line(g,[(cx-25.5,by-10.35),(cx-8.89,ay+8.0)],edge_color,3.19)
    if i:
        nodes['G']=(fx-(.79 if i==1 else 0),ay+(.8 if i==1 else -.8))
        line(g,[nodes['A'],nodes['G']],'red' if i==1 else 'black',3.2)
    if i==2:
        line(g,[nodes['G'],nodes['F']],'red',3.2)
    for k,(x,y) in nodes.items():
        r=13.56 if (i==0 and k in 'CDEF') or (i and k in 'AB') or (i==2 and k=='F') or (i==1 and k=='G') else 12.77
        ellipse(g,x,y,12.75,r,'muted'+k if i==0 else k,'red' if i==1 and k=='G' else None,2.13)
        label(g,x+(1 if i else 0),y+(8.5 if k!='G' else 8),k,21,'white' if i else 'panel',False,anchor='middle',sx=.90)
    if i==2:
        cross=el(g,'g',transform='rotate(10 498.6 131.2)')
        line(cross,[(486.9,131.2),(510.3,131.2)],'red',2.2)
        line(cross,[(498.6,119.5),(498.6,142.9)],'red',2.2)

def panel_frame(p,key):
    """Dash periods in x and y reflect the original panel aspect ratios."""
    x,y,w,h=LAYOUT[key]
    rect(p,x,y,w,h,'panel' if key=='overview' else 'inset')
    horizontal,vertical,phases,sw={
        'overview':(4.2555,4.2555,(.05,-.03,2.04,.81),2.13),
        'gcn':(3.64,3.851,(-.14,2.08,-.14,.49),1.65),
        'rnn':(3.6575,3.80,(-.57,2.09,2.75,1.10),1.6)
    }[key]
    for i,(xx,yy,dx,dy) in enumerate(((x,y,w,0),(x,y+h,w,0),(x,y,0,h),(x+w,y,0,h))):
        half=(horizontal if dx else vertical)/2
        el(p,'line',x1=xx,y1=yy,x2=xx+dx,y2=yy+dy,stroke=color('black'),
           stroke_width=sw,stroke_dasharray=f'{half} {half}',stroke_dashoffset=-phases[i])

def overview(root):
    p=group(root,'dgnn-overview')
    panel_frame(p,'overview')
    for i in range(3):
        snapshot(p,i)
    for x,y,ex in [(137.25,49.56,'1'),(316.56,50.51,'2'),(504.13,52.75,'T')]:
        power(p,x,y,'G',ex,30.4)
    brace='M73.66 188.43 C66.4 188.43 60.51 182.54 60.51 175.27 V122.62 C60.51 115.33 54.63 109.44 47.36 109.44 C54.63 109.44 60.51 103.55 60.51 96.29 V43.61 C60.51 36.34 66.4 30.45 73.66 30.45'
    path(p,brace,sw=3.19)
    path(el(p,'g',transform='translate(654.13 0) scale(-1 1)'),brace,sw=3.19)
    label(p,45.19,128,'DG',26.8,sx=.86,angle=-90,font='condensed')
    lettering(p,158.02,59.115,'Feature Vectors')
    row(p,172.47,64.75,19.13,17.55,'A')
    for y,yy in [(61.56,67.6),(85.26,79.12)]:
        line(p,[(172,y),(159.7,yy)],sw=1,dash='2 1')
    arrows=[(96.77,167.69,28.69,20.74),(275.27,169.28,28.69,20.76),(487.24,170.87,28.69,20.77),
            (96.77,271.41,30.28,22.35),(275.27,273.02,30.28,20.74),(498.4,276.21,30.28,20.74),
            (101.55,397.48,28.69,22.36),(280.05,399.08,28.69,20.76),(501.58,402.27,28.69,20.75),
            (104.74,467.7,28.69,20.75),(283.24,467.7,28.69,22.35),(503.18,470.89,30.28,22.35)]
    for i,box in enumerate(arrows):
        broad_arrow(p,*box,'flow' if i<9 else 'recurrent')
    for i,(x,y,w,lx,tx,ty) in enumerate([(36.21,191.62,154.59,44.18,51.88,220.34),
                        (211.52,190.02,153,219.49,226.87,219.39),(423.49,190.02,153,429.86,438.68,219.24)]):
        g=group(p,f'gnn-kernel-{i+1}')
        rect(g,x,y,w,271.41-y,'kernel')
        rect(g,lx,234.71,135.47 if i==2 else 133.87,25.54,'layer',rx=4.26)
        lettering(g,tx,ty-.35,'GNN Kernel')
        lettering(g,tx+1.28,ty+36.865,'GCN Layers','white')
    for i,(x,y,tx,ty) in enumerate([(29.83,418.23,38.44,449.96),(206.74,419.83,215.72,451.82),(450.58,423.02,458.66,454.8)]):
        g=group(p,f'rnn-kernel-{i+1}')
        rect(g,x,y,137.07 if i==2 else 135.47,46.28,'recurrent')
        lettering(g,tx,ty,'RNN Kernel')
    for box in [(170.08,427.81,33.47,27.13),(343.8,434.19,31.88,25.53),(417.11,435.79,35.07,25.53)]:
        broad_arrow(p,*box,'recurrent',True)
    for x,y in [(412.8,44.1),(411.8,118.1),(374.8,231.1),(377.8,355.1),(377.8,454.1),(378.8,546.1)]:
        dots(p,x,y,17.55,3.65)
    for i in range(6):
        matrix(p,i)
    for x,y,b,e in [(180.28,318.48,'Z','1'),(335.79,355.07,'Z','2'),(562.72,545.53,'Z','T'),
                    (158.66,518.55,'H','1'),(333.71,553.08,'H','2'),(439.17,526.14,'H','T'),
                    (175.45,435.09,'H','1'),(345.03,437.37,'H','2'),(404.11,438.06,'H','T−1')]:
        power(p,x,y,b,e,fill='red' if (b,e)==('H','T') else 'black')
    for x,y,words in [(158.61,335.8,['Output','Feature','Vectors']),(158.93,540.54,['Hidden','Feature','Vectors']),
                       (469.8,547.66,['Final','Feature','Vectors'])]:
        final=x>400
        for k,s in enumerate(words):
            left={'Final':425.57,'Feature':398.69,'Vectors':399.48}[s] if final else x
            baseline_adjust={'Output':.35,'Hidden':.55,'Feature':.175,'Final':.525}.get(s,0)
            lettering(p,left+(.6 if s=='Hidden' else 0),y+k*27.2+baseline_adjust,s,'red' if final else 'black')
    label(p,309.2,627.7,'(a)',28.6,sx=.908,font='kernel')
    for a,b in [((566.14,261.04),(618.42,290.68)),((564.55,239.26),(619.69,21.68)),
                ((585.27,425.85),(620.6,297.76)),((586.86,468.5),(621.5,631.54))]:
        line(p,[a,b],sw=1.06,dash='3.19 1.06')

def operator(p,x,y,s,rx=10,ry=9,sw=1.7):
    ellipse(p,x,y,rx,ry,'inset','black',sw)
    if s=='o':
        ellipse(p,x,y,3,2.8,'inset','black',1.4)
    else:
        dx,dy=(rx*.56,ry*.58) if s=='x' else (rx*.82,0)
        line(p,[(x-dx,y-dy),(x+dx,y+dy)],sw=sw)
        line(p,[(x-dx,y+dy),(x+dx,y-dy)] if s=='x' else [(x,y-ry*.8),(x,y+ry*.8)],sw=sw)

def vector_label(p,x,y,letter,node):
    label(p,x,y,letter,20.7,math=True,sx=.97)
    label(p,x+12.5,y-7.6,'T',14.4,math=True,sx=.94)
    bracket_dx=21.3 if letter=='Z' or node=='C' else 22
    label(p,x+bracket_dx,y-.55,'['+node+']',18.5,sx=.845)

def channel_strip(p,bounds,top,bottom,fill,dividers=(2.43,2.43)):
    left,m1,m2,right=bounds
    rect(p,left,top,right-left,bottom-top,fill,'black',1.68)
    for center,width in zip((m1,m2),dividers):
        line(p,[(center,top),(center,bottom)],sw=width)

def gcn_panel(root):
    p=group(root,'gcn-computation',filter='url(#inset-softening)')
    panel_frame(p,'gcn')
    rect(p,626.8,38,26.8,245.6,'gcn')
    lettering(p,646.925,203.55,'GCN layer','white',angle=-90)
    line(p,[(653.2,161.6),(1004,158.8)],sw=1.7,dash='7.6 5.6 2.4 4.2')
    lettering(p,994.8,154.7,'Aggregation','black',angle=-90)
    lettering(p,996.45,275.56,'Combination','black',angle=-90)
    inputs=[
        ('A','aggB',(658.49,675.85,693.66,710.2),661,50.2),
        ('C','aggC',(715.07,731.68,749.5,766.94),716.3,50.1),
        ('G','input',(770.96,787.52,805.34,822.76),774,51.2),
        ('A','aggA',(860.79,877.33,895.14,912.5),861.8,51.2),
        ('F','aggF',(921.37,938.38,956.17,973.1),925.8,51.1)]
    for index,(node,fill,bounds,lx,ly) in enumerate(inputs):
        top,bottom=(61.04,77.29) if index<3 else (60.16,76.47)
        channel_strip(p,bounds,top,bottom,fill,(3.24,3.24) if node=='F' else (2.43,2.43))
        vector_label(p,lx,ly,'X',node)
    dots(p,831,67,10.4,2.4)
    for i,(cx,ay,vy,col,out) in enumerate([(740,109.6,143.4,'aggA',268),
                                                 (917.3,104.9,140.6,'input',265.4)]):
        g=group(p,'vertex-'+['A','G'][i]+'-convolution')
        inputs=[684,741.5,799.4] if i==0 else [887,947.5]
        tips=[(737.3,98.9),(741.5,99.7),(742.9,98.9)] if i==0 else [(915.7,93.3),(919,93.1)]
        for u,tip in zip(inputs,tips):
            arrow(g,[(u,77.3 if i==0 else 76.5),tip],sw=1.65,head=11.5,half=5.8)
        operator(g,cx,ay,'+',10,10.7,2.6)
        arrow(g,[(cx+1.4,ay+11),(cx+1.4,vy-.8)],head=11,half=5.5)
        vx=cx-25
        bounds=(891.45,908.82,926.64,943.18) if i else (715.07,732.11,749.5,766.94)
        channel_strip(g,bounds,140.72 if i else 143.16,156.15 if i else 159.45,col,
                      (2.43,2.43) if i else (3.24,2.43))
        for cell in range(3):
            for k,ky in enumerate((3.4,7.8,12.2)):
                start=vx+cell*17.7+2+(k%2)*3.2
                line(g,[(start,vy+ky),(vx+cell*17.7+15,vy+ky)],'F',1.35,'3.2 3.8')
        # Each network has three displayed channels in each of three layers.
        xs=([713.5,740.2,766.5],[890.7,917.35,943.25])[i]
        centers=([(184.3,184.35,183.05),(212.5,212.5,211.7),(242.05,241.6,240.8)],
                 [(181.75,181.3,180.45),(209.95,209.45,208.55),(239.05,238.95,238.15)])[i]
        for j,xx in enumerate(xs):
            arrow(g,[(vx+8.7+j*17.25,vy+17),(xx,centers[0][j]-8.3)],head=11,half=5)
        for upper,lower in zip(centers,centers[1:]):
            for j,xx in enumerate(xs):
                for k,ex in enumerate(xs):
                    arrow(g,[(xx,upper[j]+8),(ex,lower[k]-7.7)],sw=.85,head=8,half=3.65)
        for layer,ys in enumerate(centers):
            for j,(xx,yy) in enumerate(zip(xs,ys)):
                rx=7.6 if i==0 and j==2 else 8.05
                ry=8.15 if (i and layer<2 and j>0) or (not i and (layer,j) in [(0,2),(2,0)]) else 8.55
                ellipse(g,xx,yy,rx,ry,'white','black',1.72)
        for j,xx in enumerate(xs):
            arrow(g,[(xx,centers[-1][j]+8.3),(vx+7+18*j,out-1.4)],head=11,half=5.4)
        bounds=(889.9,906.84,924.64,941.68) if i else (712.74,730.11,747.85,764.44)
        channel_strip(g,bounds,265.67 if i else 268.11,281.01 if i else 283.63,col,
                      (3.24,3.24) if i else (2.43,2.43))
        vector_label(g,845.5 if i else 662.75,278 if i else 281.5,'Z','G' if i else 'A')
    for x,y in [(820,151.5),(816,184),(818,246)]:
        dots(p,x,y,10.2,2.3)
    label(p,815,203,'W',21,math=True)
    label(p,834,206,'1',14,math=True)
    lettering(p,800.0,228.0,'weights','black',angle=0)
    label(p,809.9,280.3,'(b)',21.03,sx=.757,font='condensed')

def indexed(p,x,y,b,sup,sub,fill):
    stem=18.8 if b=='h' else 18.4
    label(p,x,y-.5,b,stem,fill,math=True,sx=1.13)
    dx={'h':11,'z':8.5,'c':9}[b]
    label(p,x+dx,y-6.5,'T',13.5,fill,math=True)
    if sup.endswith('−1'):
        label(p,x+dx+9.6,y-6.5,'−1',14.4,fill,font='math')
    label(p,x+dx-.5,y+3.4,sub,15,fill,math=True,sx=1.16)

def rnn_panel(root):
    p=group(root,'lstm-computation',filter='url(#inset-softening)')
    panel_frame(p,'rnn')
    rect(p,626.8,415.6,26.8,180.4,'rnn')
    lettering(p,646.86,549.9,'RNN Kernel','white',angle=-90)
    for x,y,s in [(883.25,341.05,'o'),(925.8,377.5,'+'),(882,445.2,'o'),(952.65,568.45,'o')]:
        operator(p,x,y,s)
    arrow(p,[(625,301.34),(884.3,301.34),(884.3,332)],'memory',1.55,10)
    arrow(p,[(625.5,340.1),(762.6,340.1),(762.6,328)],'hidden',1.4,9)
    line(p,[(680.34,340.06),(681.27,570.57)],'hidden',1.62)
    line(p,[(625.5,380.61),(663.4,380.61),(664.6,613.6)],'input',1.66)
    indexed(p,625.6,319,'c','T−1','v','memory')
    indexed(p,624.6,362.5,'h','T−1','v','hidden')
    indexed(p,626,402,'z','T','v','input')
    for i,(activation,uy,wy,sy) in enumerate(GATES):
        g=group(p,f'lstm-gate-{i+1}')
        for y,c,key in [(uy,'hidden','U'),(wy,'input','W')]:
            bus_y=([340.06,416.45,493.51,570.57] if key=='U' else [380.61,457.5,535.3,612.35])[i]
            if key=='W' or i:
                bus=664.4 if key=='W' else 681.1
                arrow(g,[(bus,bus_y),(762.7,bus_y),(762.7,y+9.4)],c,1.56,9)
            top,bottom=([(309.8,331.92),(384.56,406.69),(462.38,483.76),(539.45,561.56)]
                        if key=='U' else [(350.2,372.34),(425.77,447.12),(502.83,524.17),(579.88,602.01)])[i]
            rect(g,703.97,top,28.36,bottom-top,c)
            label(g,707 if key=='U' else 703.7,y+8,key,18.3,math=True,sx=.93 if key=='U' else 1.15)
            label(g,721.1 if key=='U' else 724.1,y+11.6,'f',15.3,math=True,sx=1.06)
            arrow(g,[(732.5,y),(752,y)],c,1.35,11,4.8)
            operator(g,762.95,y,'x',10.13,9.05,1.65)
            arrow(g,[(772,y+4 if key=='U' else y-4),(788,sy-6 if key=='U' else sy+6)],c,1.35,10,4.7)
        operator(g,797.25,sy,'+',10.05,9.3,1.8)
        arrow(g,[(808,sy),(828.7,sy)],head=10)
        rect(g,829.1,[310.6,385.1,462.3,539.8][i],23,57.6,'inset','black',1.65)
        if activation=='Tanh':
            label(g,845.4,507,'Tanh',14,angle=-90,font='kernel')
        else:
            lettering(g,844.1 if i==0 else 845.1,sy+24.25,'Sigmoid',angle=-90)
    for route in [[(852,341.1),(872.5,341.1)],[(893.2,341.05),(927.05,341.05),(927.05,368.7)],
                  [(852,408.16),(879.58,408.16),(879.58,435.6)],[(852,492),(881.8,492),(881.8,454.3)],
                  [(892.3,444.89),(926.32,444.89),(926.32,387)],[(953.1,378),(953.6,472.5)],
                  [(952.75,494.3),(952.75,558.4)],[(852,568.4),(942.2,568.4)]]:
        arrow(p,route,head=10,half=5.2)
    rect(p,920.3,473.1,64.4,20.7,'inset','black',1.55)
    label(p,952.5,490.4,'Tanh',14.5,anchor='middle')
    arrow(p,[(936,377.6),(1008,377.6)],'memory',1.65,10)
    arrow(p,[(963.2,570.01),(1008,570.01)],'hidden',1.65,10)
    indexed(p,974,374,'c','T','v','memory')
    indexed(p,977.6,566,'h','T','v','hidden')
    label(p,813.3,627.18,'(c)',27.3,sx=.789,font='condensed')

def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    el(root,'title').text='A discrete-time DGNN with GCN and LSTM computation kernels'
    rect(root,0,0,w,h,'white')
    filt=el(el(root,'defs'),'filter',id='inset-softening',color_interpolation_filters='sRGB')
    el(filt,'feGaussianBlur',stdDeviation=.27)
    overview(root)
    gcn_panel(root)
    rnn_panel(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
