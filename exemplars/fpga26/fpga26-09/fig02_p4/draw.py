"""Draw the three loop schedules in Figure 2 with editable SVG elements."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#959595", label="#fafafa",
               condition="#d5e7d4", control="#6b8ebe", output="#d69a00", discard="#b8534f")
FONTS = dict(family="Liberation Sans", title=24.36, throughput=20.5, operation=19.2)
LAYOUT = dict(width=963, height=788, left=20.4, lane_divider=238.15,
              origin=276.6, cycle=51.263, half_lane=25.64, rule=3.85,
              grid_end=767.7, grid_right=890.5, output_tip=943.3)
# Starts are zero-based cycle indices. Each dependency pairs a later
# iteration's increment junction with the earlier condition it depends on.
SCHEDULES = [
    dict(name="2A", rate="0.25", top=62.85, starts=[0,4,8], offsets=[0,1,2],
         numbers=[94,148,201], number_x=[254.8,255.5,255.6],
         label=(128.4,97,126), dependencies=[(1,0),(2,1)], output=2, discard=[]),
    dict(name="2B", rate="0.5", top=229.5, starts=[0,1,4,5], offsets=[0,1,2.25,3.25],
         numbers=[258,316,372,430], number_x=[255.7,257,255.6,255.6],
         label=(115.7,271,301), dependencies=[(2,0),(3,1)], output=2, discard=[(3,12.8)]),
    dict(name="2C", rate="0.75", top=473, starts=[0,1,2,4,5], offsets=[0,1,2,3,4],
         numbers=[511,560,610,663,715], number_x=[257.2,257,255.6,255.6,255.6],
         label=(128.4,515,544), dependencies=[(3,0),(4,1)], output=2,
         discard=[(3,12.8),(4,19.2)])]


def element(parent, tag, **attrs):
    clean = {k.replace('_','-'): f'{v:.3f}' if isinstance(v,float) else str(v)
             for k,v in attrs.items()}
    return ET.SubElement(parent, tag, clean)


def group(parent, name):
    return element(parent, 'g', id=name)


def line(parent, x1, y1, x2, y2, color, width):
    element(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=PALETTE[color],stroke_width=width)


def rect(parent,x,y,w,h,color,**attrs):
    element(parent,'rect',x=x,y=y,width=w,height=h,fill=PALETTE[color],**attrs)


def label(parent,x,y,value,size,bold=False):
    element(parent,'text',x=x,y=y,text_anchor='middle',font_family=FONTS['family'],
            font_weight='bold' if bold else 'normal',font_size=size).text=str(value)


def triangle(parent, tip, y, base, color):
    element(parent,'polygon',points=f'{tip},{y} {base},{y-9} {base},{y+9}',fill=PALETTE[color])


def cycle(index):
    return LAYOUT['origin']+index*LAYOUT['cycle']


def grid(svg):
    g=group(svg,'cycle-grid')
    for i in range(1,11):
        line(g,cycle(i),62.85,cycle(i),LAYOUT['grid_end'],'grid',LAYOUT['rule'])
    for x,top in [(LAYOUT['lane_divider'],62.85),(cycle(0),24.4)]:
        line(g,x,top,x,LAYOUT['grid_end'],'ink',LAYOUT['rule'])
    line(g,cycle(0),24.4,891.8,22.5,'ink',LAYOUT['rule'])
    for i in range(12):
        label(g,300.4+i*51.38,52.1,i+1,FONTS['title'],True)
    for s in SCHEDULES:
        line(g,LAYOUT['left'],s['top'],891.8,s['top'],'ink',LAYOUT['rule'])


def operation(parent,x,y,cycles,fill,text):
    w=cycles*LAYOUT['cycle']
    h=LAYOUT['half_lane']
    rect(parent,x,y,w,h,fill,rx=3.65,stroke=PALETTE['ink'],stroke_width=LAYOUT['rule'])
    label(parent,x+w/2-0.5,y+18.25,text,FONTS['operation'])


def circuit(svg,s):
    name=s['name']
    g=group(svg,'circuit-'+name)
    cx,ty,ry=s['label']
    rect(g,cx-57.6,ty-20.5,115.2,26.5,'label')
    label(g,cx,ty,'Circuit '+name,FONTS['title'],True)
    label(g,cx,ry,'Throughput: '+s['rate'],FONTS['throughput'],True)
    step=LAYOUT['half_lane']
    rows=[(cycle(start),s['top']+offset*2*step) for start,offset in zip(s['starts'],s['offsets'])]
    for i,(x,y) in enumerate(rows):
        lane=group(g,f'circuit-{name}-iteration-{i+1}')
        nx,ny=s['number_x'][i],s['numbers'][i]
        rect(lane,nx-7,ny-20,14,27,'label')
        label(lane,nx,ny,i+1,FONTS['title'],True)
        operation(lane,x,y,4,'condition','i < a[i]')
        operation(lane,x,y+step,1,'paper','i + 1')
    # The final two gridlines cross the last comparison bar in 2A.
    if name == '2A':
        front = group(g, 'foreground-gridlines')
        for gx in [cycle(11), LAYOUT['grid_right']]:
            line(front,gx,64.8,gx,LAYOUT['grid_end'],'grid',LAYOUT['rule'])
    x,y=rows[s['output']]
    end=x+LAYOUT['cycle']
    oy=y+1.5*step
    out=group(g,'output-'+name)
    line(out,end+(0 if name=='2A' else 2),oy,LAYOUT['output_tip']-14,oy,'output',3.85)
    triangle(out,LAYOUT['output_tip'],oy,LAYOUT['output_tip']-18,'output')
    if name=='2A':
        element(out,'circle',cx=end,cy=oy,r=5.8,fill=PALETTE['output'])
    else:
        # Only the exposed half of the output junction is visible.
        element(out,'path',d=f'M {end+2} {oy-5.4} a 5.8 5.8 0 0 1 0 10.8 Z',fill=PALETTE['output'])
    deps=group(g,'dependencies-'+name)
    for source,target in s['dependencies']:
        x,y=rows[source]
        dx,dy=x+step,y+step
        tx,ty=rows[target]
        tip=tx+4*LAYOUT['cycle']
        ty+=step/2
        element(deps,'polyline',points=f'{dx},{dy} {dx},{ty} {tip+15},{ty}',
                fill='none',stroke=PALETTE['control'],stroke_width=3.85)
        triangle(deps,tip,ty,tip+18,'control')
        element(deps,'circle',cx=dx,cy=dy,r=10.25,fill=PALETTE['control'])
    for row,overhang in s['discard']:
        x,y=rows[row]
        line(g,x-overhang,y+step/2-0.55,x+4*LAYOUT['cycle']+38.4-overhang,y+step/2-0.55,'discard',6.4)
        line(g,x-12.8,y+1.5*step-0.50,x+LAYOUT['cycle']+12.8,y+1.5*step-0.50,'discard',6.4)


def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    rect(svg,0,0,w,h,'paper')
    grid(svg)
    for s in SCHEDULES:
        circuit(svg,s)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
