"""Editable reconstruction of LUT-LLM Fig. 1. Coordinates are reference pixels."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import atan2, degrees, hypot

PALETTE = {
    'white':'#ffffff','ink':'#000000','gpu':'#1f77b4','fpga':'#ff7f0e','newgpu':'#2ca02c',
    'green':'#d5e7d4','green-edge':'#81b366','red':'#f7cdcc','red-edge':'#b8534f',
    'blue':'#d9e7fb','blue-edge':'#6b8ebe','gray':'#f5f5f5','gray-edge':'#666666',
    'gold':'#fff1cc','gold-edge':'#d5b556','purple':'#e1d5e7','purple-edge':'#9573a6',
    'orange':'#fa6700','orange-edge':'#c73400','unused':'#fa9966','smile':'#40c057',
    'cry':'#fa5252','axis':'#323232',
}
FONTS = {'sans':'Liberation Sans','plot':'DejaVu Sans','math':'Liberation Serif'}
LAYOUT = {'width':955,'height':995,'unit':25.256,'stroke':2.526,
          'goal':(36.79,312.40,858.77,101.02),'challenge-1':(36.79,645.78,413.12,50.52),
          'challenge-2':(44.14,916.03,413.12,55.56),'contribution-1':(502.74,601.58,404.11,50.52),
          'contribution-2':(510.42,921.08,404.10,50.51)}
U, PEN = LAYOUT['unit'], LAYOUT['stroke']

def element(parent, tag, **attrs):
    def fmt(value):
        return f'{value:.3f}'.rstrip('0').rstrip('.') if isinstance(value,float) else str(value)
    return ET.SubElement(parent,tag,{k.replace('_','-'):fmt(PALETTE.get(v,v)) for k,v in attrs.items() if v is not None})

def group(parent, name):
    return element(parent,'g',id=name)

def rect(g,x,y,w,h,fill,edge='none',sw=PEN,r=None,dash=None):
    return element(g,'rect',x=x,y=y,width=w,height=h,rx=r,fill=fill,stroke=edge,stroke_width=sw,stroke_dasharray=dash)

def line(g,x,y,xx,yy,col='ink',sw=PEN):
    element(g,'line',x1=x,y1=y,x2=xx,y2=yy,stroke=col,stroke_width=sw)

def path(g,d,fill='none',edge='ink',sw=PEN):
    element(g,'path',d=d,fill=fill,stroke=edge,stroke_width=sw)

def circle(g,x,y,r,fill,edge,sw=PEN):
    element(g,'circle',cx=x,cy=y,r=r,fill=fill,stroke=edge,stroke_width=sw)

def label(g,s,x,y,size,style='',angle=0,font='sans',anchor='start'):
    t=element(g,'text',x=x,y=y,font_size=size,font_family=FONTS[font],fill='ink',
              font_weight='bold' if 'b' in style else None,font_style='italic' if 'i' in style else None,
              transform=f'rotate({angle} {x} {y})' if angle else None,text_anchor=anchor)
    t.text=s

def arrow(g,start,end,kind='solid',fill='gray',edge='ink'):
    """Draw arrows in a local coordinate frame, with head geometry in pixels."""
    x,y=start
    dx,dy=end[0]-x,end[1]-y
    length=hypot(dx,dy)
    a=element(g,'g',transform=f'translate({x} {y}) rotate({degrees(atan2(dy,dx))})')
    if kind=='open':
        line(a,0,0,length,0)
        path(a,f'M {length-17.68} -8.84 L {length} 0 l -17.68 8.84')
    elif kind=='solid':
        line(a,0,0,length-13.26,0)
        path(a,f'M {length} 0 l -17.68 8.84 4.42 -8.84 -4.42 -8.84 Z','ink')
    elif kind=='double':
        h=length-12.47
        path(a,f'M 0 0 L 12.47 -10.96 V -4 H {h} V -10.96 L {length} 0 {h} 10.96 V 4 H 12.47 V 10.96 Z','white')
    else:
        path(a,f'M 0 -5.96 H {length-16.27} V -15.74 L {length} 0 {length-16.27} 15.74 V 5.96 H 0 Z',fill,edge)

def block(g,x,y,style,w=U,h=U):
    rect(g,x,y,w,h,style,{'white':'ink'}.get(style,style+'-edge'))

def grid_memory(g,x,y,core,bank):
    """Four connected cores next to a three-unit memory bank."""
    for row in range(2):
        cy=y+U*(.5+2*row)
        line(g,x+U,cy,x+2*U,cy,core+'-edge')
        line(g,x+3*U,cy,x+4*U+.53,cy+(.35 if row else .78),'ink' if bank=='white' else bank+'-edge')
    for col in range(2):
        xx=x+2*U*col
        line(g,xx+U/2,y+U,xx+U/2,y+2*U,core+'-edge')
        for row in range(2):block(g,xx,y+2*U*row,core)
    block(g,x+4*U,y,bank,U,3*U)

def face(g,x,y,r,good):
    col='smile' if good else 'cry'
    circle(g,x,y,r,'none',col,3.1)
    if good:
        for dx in (-.38,.38):
            element(g,'ellipse',cx=x+r*dx,cy=y-r*.17,rx=r*.135,ry=r*.24,fill=col)
        path(g,f'M {x-r*.59} {y+r*.23} h {r*1.18} Q {x} {y+r*1.18} {x-r*.59} {y+r*.23} Z',col,'none')
    else:
        for sign in (-1,1):
            path(g,f'M {x+sign*1.5} {y-7.6} h {sign*6} l {sign*3} 2.8','none',col,3.3)
            line(g,x+sign*9,y-1,x+sign*9,y+15,col,3.1)
        element(g,'ellipse',cx=x,cy=y+5,rx=3.1,ry=4.0,stroke=col,stroke_width=3.2,fill='none')

# Frame, upper data limit, tick spacing, numerical bar heights, vertical title.
HISTORY = [
    (86.05,6.93,1,[1.71,6.0,6.60],'Norm. Energy Eff.'),
    (299.89,2.50,.5,[1.0,1.10,2.38],'Norm. Speed up'),
]
RESOURCES = [
    (520.72,328,50,[312,5],'BF16 TOPs/s'),
    (654.88,105,20,[40,100],'On-chip Mem. Size (MB)'),
    (789.03,54000,10000,[3500,51500],'# 32-bit Access / cycle'),
]

def bar_panel(g,x,y,w,h,maximum,step,values,large):
    rect(g,x,y,w,h,'white','axis',1.25 if large else 1.05)
    base=y+h
    n=len(values)
    width=34.1 if large else 31.0
    for i,v in enumerate(values):
        cx=x+w/2+(.15 if large else .27)+(i-(n-1)/2)*(48.84 if large else 38.75)
        bar_h=h*v/maximum
        rect(g,cx-width/2,base-bar_h,width,bar_h,['gpu','fpga','newgpu'][i],'ink',1.6 if large else 1.15)
        line(g,cx,base,cx,base+4,'axis',1)
        label(g,(['GPU (2024)','FPGA','GPU (2025)'] if large else ['GPU','FPGA'])[i],cx,301.3 if large else 302.15,10.7 if large else 11.8,font='plot',anchor='middle')
    for j in range(1 + int((maximum - 1e-6)/step)):
        v=j*step
        yy=base-h*v/maximum
        line(g,x-4.4,yy,x,yy,'axis',1.15)
        label(g,f'{v:.1f}' if step==.5 else str(int(v)),x-8.5,yy+(4.9 if large else 4.1),13.6 if large else 11.7,font='plot',anchor='end')

def charts(root):
    g=group(root,'gpu-generations')
    for x,maximum,step,values,title in HISTORY:
        bar_panel(g,x,73.36,144.62,210.13,maximum,step,values,True)
        label(g,title,x-(26 if step==1 else 38.2),178.5,13.6,angle=-90,font='plot',anchor='middle')
    g=group(root,'device-resources')
    for x,maximum,step,values,title in RESOURCES:
        bar_panel(g,x,119.02,76.51,165.88,maximum,step,values,False)
        label(g,title,x+38.25,112.15,10.7,font='plot',anchor='middle')
    label(g,'Value',483.28,202.0,11.6,angle=-90,font='plot',anchor='middle')
    for x,col,caption in [(541,'gpu','GPU (e.g., A100)'),(692.77,'fpga','FPGA (e.g., V80)')]:
        rect(g,x,75.49,22.92,7.97,col,'ink',1.3)
        label(g,caption,x+32,84.05,11.85,font='plot')
    face(g,577.39,189.63,18.4,False)
    face(g,674.65,191.33,16.8,True)
    face(g,808.85,192.44,17.7,True)

def challenge_one(g):
    grid_memory(g,78.26,482.88,'green','red')
    grid_memory(g,280.31,470.25,'red','green')
    grid_memory(g,128.77,571.28,'orange','white')
    for y in (571.28,621.79):
        rect(g,78.26,y,U,U,'unused','orange-edge',dash='8 7')
    arrow(g,(443.19,546.02),(491.18,546.02),'block')

def model(g):
    arrow(g,(529.26,571.28),(529.26,422.57))
    arrow(g,(529.26,571.28),(728.69,573.45))
    for color,points in [
        ('purple',[(535.58,552.34),(614.96,470.25),(649.23,457.62),(687.12,470.25),(548.20,539.71)]),
        ('blue',[(560.84,514.45),(573.46,501.82),(602.33,489.19),(636.61,489.19),(687.12,489.19)]),
        ('green',[(586.09,489.19),(598.72,476.56),(623.98,451.31),(661.86,444.99),(699.75,451.31)])]:
        for x,y in points:circle(g,x,y,U/4,color,color+'-edge')
    arrow(g,(712.55,454.3),(755.38,469.83),'block','green','green-edge')
    grid_memory(g,756.57,495.51,'green','green')

def centroid_chain(g,parallel):
    if not parallel:
        x,y=87.81,707.66
        for i in range(5):
            xx=x+i*2*U
            arrow(g,(xx+U,y+U/2),(xx+2*U-2.83,y+U/2),'open')
        for i,color in enumerate(['blue']+['red']*4+['gold']):block(g,x+2*U*i,y,color)
        return
    for y,x in [(672.30,609),(702.61,609.53)]:
        branch_y = 673.31 if y < 680 else y
        path(g,f'M 558.48 687.46 H 583.61 V {branch_y}')
        arrow(g,(583.61,branch_y),(x-6.47 if y<680 else x-2.83,branch_y),'open')
        arrow(g,(x+U,y),(x+2*U-2.83,y),'open')
        path(g,f'M {x+3*U} {y} H 709.8 V 687.46')
        for xx in (x,x+2*U):block(g,xx,y-U/2,'red')
    arrow(g,(709.8,687.46),(745.08,687.46),'open')
    arrow(g,(773.16,687.46),(808.75,687.46),'open')
    for x,col in [(533.23,'blue'),(747.91,'gray'),(811.58,'gold')]:block(g,x,674.83,col)

def adder(g,x,y):
    circle(g,x,y,U/2,'white','ink')
    line(g,x-U/2,y,x+U/2,y)
    line(g,x,y-U/2,x,y+U/2)

def cycles(g,x,y):
    arrow(g,(x,y+88.1),(x+.13,y))
    line(g,x-3.8,y+35.06,x+8.84,y+35.06)

def orchestration(g):
    block(g,53.91,770.8,'red',66.75)
    block(g,134.18,796.06,'red',66.75)
    block(g,53.91,836.47,'gray',147.02)
    for x in (87.27,165.57):adder(g,x,823.84)
    cycles(g,219.87,761)
    for x,y,w in [(264.07,770.8,63.14),(251.44,836.47,88.4),(365.63,770.8,63.14),(352.47,836.47,89.46)]:
        block(g,x,y,'white',w)
    for start,end in [((295.39,797.32),(295.39,835.21)),((328.47,783.18),(363.83,783.18)),((328.85,800.33),(351.79,835.41))]:
        arrow(g,start,end,'double')
    arrow(g,(452.43,810.5),(500.42,810.5),'block')

def hybrid(g):
    block(g,561.29,801.11,'green',66.75,15.15)
    block(g,521.16,851.62,'gray',147.01,15.16)
    block(g,521.13,826.37,'blue',146.49,15.15)
    adder(g,596.02,849.10)
    arrow(g,(573.46,811.21),(525.47,835.21))
    arrow(g,(617.66,811.21),(665.65,835.21))
    cycles(g,680.98,766.05)
    rect(g,706.06,803.63,227.31,85.88,'none','green-edge',PEN,11,'7.58 7.58')
    line(g,819.71,775.85,819.71,803.64)
    line(g,809.61,803.64,829.81,803.64)
    arrow(g,(781.83,851.65),(803.12,851.65))
    arrow(g,(834.87,846.57),(865.43,846.57))
    for x,y,w,h in [(737.63,750.6,164.17,U),(718.69,836.47,63.14,30.31),
                    (804.56,808.69,30.31,75.77),(868.26,836.47,63.14,30.31)]:
        block(g,x,y,'white',w,h)
    label(g,'QK',725.6,859.1,22,'i',font='math')
    label(g,'T',761.9,850.65,15,'i',font='math')
    label(g,'AV',883.65,855.6,22,'i',font='math')

# Baseline positions, sizes and emphasis from the paper's typeset labels.
LABELS = [
    ('Motivation 1: Growing performance', 90.75, 35.08, 20.205, 'bi'),
    ('of GPU w/ only algorithm updates', 99.16, 60.08, 20.205, 'bi'),
    ('Motivation 2: FPGA vs. GPU - Low', 506.46, 35.08, 20.205, 'bi'),
    ('Compute but High Memory', 540.91, 60.08, 20.205, 'bi'),
    ('Challenge 1: Inefficient/Impossible', 74.65, 665.99, 20.205, 'bi'),
    ('when scale to language models', 89.05, 690.99, 20.205, 'bi'),
    ('Challenge 2: Additional Complexity of', 62.93, 935.98, 20.205, 'bi'),
    ('LLMs w/ memory-based operations', 75.44, 960.99, 20.205, 'bi'),
    ('High Mem. Requirement', 43.79, 435.9, 17.68),
    ('(e.g., activation vector', 53.1, 456.11, 17.68),
    ('quantization (VQ).)', 65.42, 479.09, 17.68),
    ('High Comp. Cost', 270.55, 438.93, 17.68),
    ('(e.g., weight VQ.)', 269.09, 460.91, 17.68),
    ('Cannot fit on FPGA (e.g., LUT', 257.8, 592.99, 17.68),
    ('based Neural Accelerator w/', 265.18, 612.95, 17.68),
    ('weights hardwired on chip)', 270.58, 635.93, 17.68),
    ('compute', 19.6, 527.08, 15.154),
    ('cores', 30.14, 547.03, 15.154),
    ('memory', 220.96, 547.42, 15.154, '', -90.0),
    ('x', 91.62, 728.88, 30.308),
    ('c', 343.93, 729.13, 30.308),
    ('bottleneck of centroid search', 102.63, 753.89, 20.205),
    ('inefficient table lookup', 43.59, 880.92, 20.205),
    ('& accumulate', 82.19, 905.92, 20.205),
    ('Linear', 270.35, 792.02, 17.68),
    ('Attention', 260.01, 857.94, 17.68),
    ('Norm', 374.33, 792.02, 17.68),
    ('SwiGLU', 363.52, 857.94, 17.68),
    ('complex orchestrations', 254.17, 880.92, 20.205),
    ('between operations', 269.87, 905.92, 20.205),
    ('Improve LLM inference efficiency on FPGA with memory', 244.72, 348.01, 25.256),
    ('based operations to exploit the abundant and distributed on-chip memory', 41.11, 378.06, 25.256),
    ('resources.', 41.11, 408.12, 25.256),
    ('Promising Goal:', 43.32, 348.01, 25.256, 'b'),
    ('Contri. 1: Performance Model & New', 528.24, 623.05, 20.205, 'bi'),
    ('Efficient Algorithm (Sec. 3)', 574.25, 648.06, 20.205, 'bi'),
    ('Contri. 2: Specialized Arch. for LLM', 540.12, 941.03, 20.205, 'bi'),
    ('w/ memory-based operations (Sec. 4)', 531.87, 967.04, 20.205, 'bi'),
    ('throughput', 515.96, 555.75, 20.205, '', -90.0),
    ('operational intensity', 539.57, 591.18, 20.205, '', 1.0),
    ('Activation-weight', 752.15, 458.88, 17.68),
    ('Co-VQ', 791.97, 482.12, 17.68),
    ('x', 535.88, 696.05, 30.308),
    ('c', 816.48, 696.05, 30.308),
    ('bandwidth-aware parallel centroid search', 532.5, 736.96, 20.205),
    ('LUTLinear', 776.46, 772.06, 17.68),
    ('spatial-temporal', 743.47, 898.1, 17.68),
    ('hybrid design', 753.77, 921.08, 17.68),
    ('cycles', 162.73, 775.09, 15.154),
    ('1', 231.91, 800.1, 17.68),
    ('cycles', 624.92, 779.89, 15.154),
    ('1', 694.1, 804.9, 17.68),
    ('efficient table', 538.66, 885.97, 20.205),
    ('lookup', 568.22, 910.98, 20.205),
    ('softmax', 808.1, 814.89, 17.68, '', 90.0),
]

def main():
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(LAYOUT['width']),
                    height=str(LAYOUT['height']),viewBox=f"0 0 {LAYOUT['width']} {LAYOUT['height']}")
    rect(root,0,0,LAYOUT['width'],LAYOUT['height'],'white')
    charts(root)
    banners=group(root,'narrative-bands')
    for key in ('goal','challenge-1','challenge-2','contribution-1','contribution-2'):
        color='green' if key=='goal' else 'red' if key.startswith('challenge') else 'blue'
        box=LAYOUT[key]
        rect(group(banners,key),*box,color,color+'-edge',2*PEN,box[3]*.15)
    challenge_one(group(root,'capacity-and-compute'))
    model(group(root,'performance-model-and-co-vq'))
    centroid_chain(group(root,'serial-centroid-search'),False)
    centroid_chain(group(root,'parallel-centroid-search'),True)
    orchestration(group(root,'lookup-and-operation-scheduling'))
    hybrid(group(root,'specialized-architecture'))
    captions=group(root,'diagram-labels')
    for entry in LABELS:label(captions,*entry)
    ET.indent(root,space='  ')
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
