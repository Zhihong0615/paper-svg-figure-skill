"""Editable reconstruction of HPCA 2025 I-DGNN, Figure 6 (supplied crop)."""
from pathlib import Path
from math import atan2, degrees, hypot
from xml.etree import ElementTree as ET

PALETTE = dict(white='#ffffff', black='#000000', navy='#1f466c', edge='#172c51',
               host='#386792', teal='#528fab', green='#385622', coral='#e66154',
               flow='#e66151', field='#ececec', crossbar='#d0cece', gray='#7e7f7e')
FONTS = {'label': 'Lato', 'annotation': 'Lato'}
LAYOUT = dict(width=1039, height=509, crop_top=20, array=(387.7,156.8,547.4,317.6),
              columns=(400.8,543.9,685.7,828.7), rows=(173.9,252.65,329.94,408.7),
              tile_widths=(80.2,78.8,79,78.8), tile_height=44.4, switch_x=(462.4,604,745.8,889.1),
              switch_y=(198.8,276.4,355.25,432.6))

# One wraparound route per column: switch rail, entry stub, top, bottom, return rail.
COLUMN_RINGS = (
    (461.9, 460.5, 163.65, 470.15, 495.0),
    (603.65, 602.0, 163.65, 470.15, 636.7),
    (745.4, 744.0, 162.2, 468.95, 778.5),
    (889.8, 889.8, 162.2, 468.95, 924.15),
)
# One wraparound route per row: switch rail, return rail, left and right bends.
ROW_RINGS = (
    (198.1, 224.45, 439.5, 916.4),
    (276.86, 303.12, 438.2, 915.2),
    (354.28, 380.6, 438.2, 915.2),
    (433.04, 459.33, 439.5, 916.4),
)


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent,'g',id=name)


def rect(g, x, y, w, h, color, edge='black', sw=1.7, **attrs):
    return node(g,'rect',x=x,y=y,width=w,height=h,fill=PALETTE[color],
                stroke=PALETTE[edge],stroke_width=sw,**attrs)


def points(coords):
    return ' '.join(f'{x:.3f},{y:.3f}' for x,y in coords)


def line(g, coords, color='black', width=2.6, **attrs):
    return node(g,'polyline',points=points(coords),fill='none',stroke=PALETTE[color],
                stroke_width=width,**attrs)


def polygon(g, coords, color, **attrs):
    return node(g,'polygon',points=points(coords),fill=PALETTE[color],**attrs)


def label(g, s, x, y, size=22, sx=.93, angle=0, color='white', weight=700):
    """Position text by its centered baseline. sx adjusts condensed lettering."""
    t=node(g,'text',transform=f'translate({x} {y}) rotate({angle}) scale({sx} 1)',
           font_family=FONTS['label' if weight>=700 else 'annotation'],font_size=size,
           font_weight=weight,fill=PALETTE[color],text_anchor='middle')
    t.text=s


def arrow(g, coords, color='flow', width=5.2, head=(16,16)):
    """An orthogonal or diagonal route ending in a filled triangular head."""
    end=coords[-1]
    x,y=coords[-2]
    dx,dy=end[0]-x,end[1]-y
    length=hypot(dx,dy)
    ux,uy=dx/length,dy/length
    depth,span=head
    bx,by=end[0]-ux*depth,end[1]-uy*depth
    line(g,[*coords[:-1],(bx+ux,by+uy)],color,width)
    polygon(g,[end,(bx-uy*span/2,by+ux*span/2),(bx+uy*span/2,by-ux*span/2)],color)


def bus(g,a,b,shaft,head,depth,double=False):
    length=hypot(b[0]-a[0],b[1]-a[1])
    frame=node(g,'g',transform=f'translate({a[0]} {a[1]}) rotate({degrees(atan2(b[1]-a[1],b[0]-a[0]))})')
    s,h=shaft/2,head/2
    start=[(0,0),(depth,-h),(depth,-s)] if double else [(0,-s)]
    finish=[(depth,s),(depth,h)] if double else [(0,s)]
    polygon(frame,start+[(length-depth,-s),(length-depth,-h),(length,0),
            (length-depth,h),(length-depth,s)]+finish,'navy',stroke=PALETTE['edge'],stroke_width=1.6)


def control(g):
    outline=group(g,'accelerator-boundary')
    line(outline,[(66.1,17.8),(66.1,489)],'edge',3.5,stroke_dasharray='3.5 3.5')
    line(outline,[(65.8,487.5),(1019,487.5)],'edge',3.5,stroke_dasharray='3.5 3.5')
    host=group(g,'host-interface')
    rect(host,21.5,126.6,36.8,357,'host',rx=5.8)
    label(host,'Host Interface',49.1,306.5,29.2,1,-90)
    mem=group(g,'memory')
    polygon(mem,[(21.5,-60),(58.7,-60),(58.7,82.3),(21.5,116)],'teal',stroke='black',stroke_width=1.7)
    label(mem,'Memory',45.2,42,27,1,-90)
    routes=group(g,'control-routes')
    for route in [
        [(55.9,443.5),(80.2,443.5)],[(159,402),(159,388.9),(101,388.9),(101,362.2)],
        [(159,388.8),(209.4,388.8),(209.4,362.2)],[(209.4,388.6),(288.9,388.6)],
        [(100.9,213),(100.9,188.5),(210,188.5),(210,165)],
        [(311.9,213),(311.9,188.5),(210,188.5),(210,165)],
        [(210,212.7),(210,165)],[(210,93),(132.6,93),(132.6,60)],
        [(210,93),(289.8,93),(289.8,64)],[(210,93),(210,125.8)],
        [(361,145.7),(335,145.7)],[(361,148.2),(361,102),(387.5,102)],
        [(210,35.7),(186,35.7)],[(210,35.7),(235.9,35.7)],
        [(365,31.4),(343.7,31.4)],[(365,31.4),(386.3,31.4)]]:
        arrow(routes,route)
    blocks=[
        ('scheduler',(79.3,-28,107.7,89.2),'teal',[('Scheduler',132.3,43.2,22.7,1.005,0)]),
        ('buffer-controller',(235.5,-25,108.9,89.9),'green',[('Buffer',290,29,23,1.01,0),('Controller',289.1,59.18,22.82,.9834,0,'white',900)]),
        ('instruction-buffer',(84.5,126.5,251,39.6),'navy',[('Instruction Buffer',210.23,154.3,23.15,.9807,0)]),
        ('resource-partition',(72.6,213.2,56.6,149.8),'green',[('Resource',93.5,288.77,22.34,1.0172,-90),('Partition',123.5,288.76,22.33,1.0194,-90)]),
        ('pe-configuration',(178.9,213.2,63,149.8),'teal',[('PE',216.8,288.9,22.6,.98,90),('Configuration',186.48,287.63,22.94,.9916,90)]),
        ('dataflow-generator',(289.3,213.2,46.1,250.9),'coral',[('Dataflow Generator',320.12,338.77,22.66,.9958,-90,'white',900)])]
    for name,box,color,labels in blocks:
        block=group(g,name)
        rect(block,*box,color,'edge' if name=='instruction-buffer' else 'black')
        for info in labels:
            label(block,*info)
    # The allocation arrow crosses the right border of the resource block.
    arrow(g,[(124.6,287.3),(178.1,287.3)])
    dispatch=group(g,'request-dispatcher')
    node(dispatch,'ellipse',cx=159.2,cy=443.4,rx=79,ry=41.6,fill=PALETTE['gray'],stroke='black',stroke_width=1.7)
    label(dispatch,'Request',159,437.1,22.5,1.01)
    label(dispatch,'Dispatcher',159,467.1,22.5,1.01)


def memory_system(g):
    glb=group(g,'global-buffer')
    rect(glb,386.5,-8,611.6,57.2,'navy')
    label(glb,'Global Buffer (GLB)',692.5,41,25.4,1.035)
    cb=group(g,'crossbar')
    rect(cb,387.7,84.65,504.1,36.85,'crossbar')
    for a,b in [(96.5,114.8),(112,96.7)]:
        line(cb,[(416,a),(881,b)],'gray',3)
        line(cb,[(416,a),(881,b)],'black',.9)
        for x,y in [(416,a),(881,b)]:
            line(cb,[(x,y-3),(x,y+2)],'gray',3)
    label(cb,'Crossbar',645.24,101.81,22.16,1.0126,0,'black',900)
    diu=group(g,'dissimilarity-identification')
    rect(diu,960,79.1,38,392.7,'coral')
    label(diu,'Dissimilarity Identification Unit (DIU)',986,276.39,22.39,1.0098,-90,'white',900)
    links=group(g,'memory-routes')
    bus(links,(649.6,51.8),(649.6,79.5),9,20,10,True)
    bus(links,(681.6,125.4),(681.6,152.9),8,19,9,True)
    bus(links,(977.6,51.8),(977.6,78.3),11,23,11.5)
    bus(links,(957.2,103),(894.3,103),11.8,24,12)
    arrow(links,[(602.4,139.5),(602.4,119.3)])
    arrow(links,[(602.4,135),(602.4,154.4)])


def pe_array(g):
    array=group(g,'pe-array')
    rect(array,*LAYOUT['array'],'field')
    xs,ys=LAYOUT['switch_x'],LAYOUT['switch_y']
    tiles=group(array,'processing-elements')
    for r,y in enumerate(LAYOUT['rows']):
        for c,x in enumerate(LAYOUT['columns']):
            tile=group(tiles,f'pe-{r+1}-{c+1}')
            rect(tile,x,y,LAYOUT['tile_widths'][c],LAYOUT['tile_height'],'navy')
            label(tile,'PE',x+14.9,y+20,18.39,.925,weight=900)
    wires=group(array,'torus-links')
    for x,stub,top,end,right in COLUMN_RINGS:
        line(wires,[(stub,ys[0]),(stub,top),(right,top),(right,end),(x,end),(x,ys[0])])
    for y,bottom,left,right in ROW_RINGS:
        line(wires,[(xs[0],y+1.5),(left,y+1.5),(left,bottom),(right,bottom),(right,y),(xs[0],y)])
    switches=group(array,'switches')
    for r,y in enumerate(ys):
        for c,x in enumerate(xs):
            sw=group(switches,f'switch-{r+1}-{c+1}')
            node(sw,'ellipse',cx=x,cy=y,rx=14.5,ry=15.8,fill=PALETTE['coral'],stroke='black',stroke_width=1.8)
            label(sw,'S',x-.25,y+6.42,18.83,.8826,weight=900)
    notes=group(array,'topology-annotations')
    label(notes,'Switch',679.26,245.87,22.33,1.0087,0,'black',400)
    label(notes,'Torus Link',566.12,405.87,22.33,.9914,0,'black',400)
    arrow(notes,[(735.8,209),(716.4,241.5)],'black',1.8,(11,10))
    arrow(notes,[(495,398.5),(517.7,394)],'black',1.8,(11,10))


def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    node(svg,'title').text='I-DGNN accelerator architecture'
    rect(svg,0,0,w,h,'white','white',0)
    clip=node(node(svg,'defs'),'clipPath',id='figure-crop')
    node(clip,'rect',x=0,y=LAYOUT['crop_top'],width=w,height=h-LAYOUT['crop_top'])
    figure=node(svg,'g',id='architecture',clip_path='url(#figure-crop)')
    control(figure)
    memory_system(figure)
    pe_array(figure)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
