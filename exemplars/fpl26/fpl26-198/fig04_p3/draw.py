"""Rebuild the DGNNFlow architecture diagram from its component geometry."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'white': '#ffffff', 'black': '#000000', 'panel': '#121212',
    'host': '#325d2d', 'kernel': '#323d65', 'pcie': '#b2d8e8',
    'hbm': '#2c3b56', 'axi': '#222b43', 'blue': '#2b61f6',
    'task_top': '#506ff1', 'task_bottom': '#212b40',
    'steel': '#61789f', 'bank_top': '#78a8f0', 'bank_bottom': '#232f42',
    'teal': '#52b3b4', 'mp_top': '#56b8e7', 'mp_bottom': '#273f35',
    'gold': '#f5bb47', 'adapter_bottom': '#644212',
    'green': '#7ace40', 'nt_bottom': '#293c20',
    'lime': '#ecfe58', 'broadcast_top': '#e1f352', 'broadcast_bottom': '#322a08',
}
FONTS = {'sans': 'Liberation Sans', 'label': 21.2, 'bank': 17.6, 'unit': 15.8}
LAYOUT = {
    'canvas': (2134, 651), 'detail': (1038.3, 44.2, 1022.5, 564.8),
    'row_centres': (150.25, 220.8, 291.4, 361.9),
    'host_x': 69.8, 'host_w': 158.7, 'load_x': 510.4, 'load_w': 211.5,
    'input_bank_x': 1064.7, 'output_bank_x': 1945.9,
    'mp_x': 1249.7, 'adapter_x': 1531.8, 'nt_x': 1778.6,
}
GRADIENTS = {
    'task': ('task_top', 'task_bottom', 'blue'),
    'bank': ('bank_top', 'bank_bottom', 'steel'),
    'mp': ('mp_top', 'mp_bottom', 'teal'),
    'adapter': ('gold', 'adapter_bottom', 'gold'),
    'nt': ('green', 'nt_bottom', 'green'),
    'broadcast': ('broadcast_top', 'broadcast_bottom', 'lime'),
}


def elem(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return elem(parent, 'g', id=name)


def color(key):
    return PALETTE.get(key, key)


def rect(parent, x, y, w, h, fill, stroke='none', sw=0, radius=0):
    return elem(parent, 'rect', x=x, y=y, width=w, height=h, rx=radius,
                fill=color(fill), stroke=color(stroke), stroke_width=sw)


def label(parent, x, baseline, string, size=None, bold=False, ink='white', **attrs):
    node = elem(parent, 'text', x=x, y=baseline, text_anchor='middle',
                font_family=FONTS['sans'], font_size=size or FONTS['label'],
                font_weight='bold' if bold else 'normal', fill=color(ink),
                stroke=color(ink), stroke_width=.6 if not bold else .48,
                stroke_linejoin='round', **attrs)
    node.text = string


def surface(parent, kind, x, y, w, h, radius=0, stroke=3.5):
    return rect(parent, x, y, w, h, f'url(#{kind}-fill)', GRADIENTS[kind][2], stroke, radius)


def route(parent, points, head=True, dash=False, ink='white', small=False):
    style = {'marker_end': f'url(#arrow-{ink}{"-small" if small else ""})'} if head else {}
    if dash:
        style['stroke_dasharray'] = '10.58 10.58'
    elem(parent, 'polyline', points=' '.join(f'{x},{y}' for x, y in points),
         fill='none', stroke=color(ink), stroke_width=1.8 if small else 3.5, **style)


def definitions(root):
    defs = elem(root, 'defs')
    for name, (top, bottom, _) in GRADIENTS.items():
        grad = elem(defs, 'linearGradient', id=f'{name}-fill', x2='0%', y2='100%')
        elem(grad, 'stop', offset='0%', stop_color=color(top))
        elem(grad, 'stop', offset='100%', stop_color=color(bottom))
    for ink, small in [('white', False), ('white', True), ('black', True)]:
        length, half = (15.5, 8.4) if small else (21.5, 11)
        marker = elem(defs, 'marker', id=f'arrow-{ink}{"-small" if small else ""}',
                      viewBox=f'0 {-half} {length} {2*half}', refX=length, refY=0,
                      markerWidth=length, markerHeight=2*half, orient='auto',
                      markerUnits='userSpaceOnUse')
        elem(marker, 'path', d=f'M0 {-half} L{length} 0 L0 {half} L{half*.46} 0Z', fill=color(ink))


def background(root):
    g = group(root, 'hardware-domains')
    rect(g, 0, 0, *LAYOUT['canvas'], 'white')
    rect(g, 20, 20, 2094, 611, 'black')
    for x, y, w, h, key in [(21.5,23.1,292.5,605.4,'host'), (317.5,20,49.5,611,'pcie'),
                             (370.5,23.1,49,605.4,'hbm'), (423.5,23.1,49,605.4,'axi'),
                             (476.4,23.1,1635.2,605.4,'kernel')]:
        rect(g,x,y,w,h,key)
    label(g,122,603,'HOST',29.3,True)
    label(g,0,0,'FPGA KERNEL',29.3,True,transform='translate(615.5 603) scale(.965 1)')
    label(g,0,0,'HBM SUBSYSTEM',20,True,transform='translate(404 537) rotate(-90) scale(.975 1)')
    for left,right,name,ink in [(317.5,368.7,'PCIe','black'),(424.2,474.4,'AXI','white')]:
        mid=(left+right)/2
        label(g,mid,508,name,17.7,ink=ink)
        for end in (left,right):
            route(g,[(mid,526),(end,526)],ink=ink,small=True)


def workflow(root):
    g = group(root, 'host-kernel-workflow')
    for y in (220.1,326.5,432.6):
        route(g,[(228.5,y),(510,y)])
    route(g,[(148.3,362),(148.3,397)])
    route(g,[(774,114.9),(228.6,114.9)])
    for y,end_y in [(220.1,308.7),(326.5,326.5),(432.6,345.4)]:
        route(g,[(721.9,y),(774,end_y)])
    route(g,[(968,326.5),(1003.2,326.5),(1003.2,114.9),(968.2,114.9)])
    for y,end_y in [(291,106),(362,541)]:
        route(g,[(967.7,y),(1039,end_y)],False,True)
    label(g,272,463.8,'Edge List',17.8)
    def task(name,x,y,w,h,lines,heavy=False):
        box=group(g,name)
        surface(box,'task',x,y,w,h,10.8,3.5 if heavy else 1.7)
        for string,base,size in lines:
            label(box,x+w/2,base,string,size)
    for name,y,lines in [
        ('output',80.5,[('Output Node',109.4,None),('Embeddings',135.5,None)]),
        ('weights',186.4,[('Input Weights',228.5,None)]),
        ('embeddings',292.2,[('Input Node',321.5,None),('Embeddings',347.3,None)]),
        ('construction',398.1,[('Dynamic Graph',427.3,None),('Construction',453.2,None)])]:
        task(name,LAYOUT['host_x'],y,LAYOUT['host_w'],70.5,lines)
    for name,y,lines in [
        ('load-weights',186.4,[('Load Weights',215.6,None),('(only for new model weights)',241.7,14.2)]),
        ('load-nodes',292.2,[('Load Node',321.5,None),('Embeddings',347.3,None)]),
        ('load-graph',398.1,[('Load Graph',440.3,None)])]:
        task(name,LAYOUT['load_x'],y,LAYOUT['load_w'],70.5,lines)
    task('finalize',774,79.7,193.7,70.5,[('Finalize',122.6,None)],True)
    task('compute',774,291.2,193.7,70.6,[('GNN Compute',334.5,None)],True)


def fifo(parent,x,y,count,vertical=False):
    cell=17.7
    for i in range(count):
        rect(parent,x+(0 if vertical else cell*i),y+(cell*i if vertical else 0),
             cell,cell,'panel','white',3.4)


def bank(parent,x,direction):
    g=group(parent,f'{direction.lower()}-ne-buffer')
    rect(g,x,106.1,88.1,361.8,'panel','white',3.5)
    for i,y in enumerate(LAYOUT['row_centres']):
        surface(g,'bank',x+8.9,y-35.3,70.5,70.6)
        label(g,x+44.1,y+7.7,f'Bank {i}',FONTS['bank'])
    label(g,x+44.1,427.3,f'{direction} NE')
    label(g,x+44.1,453.2,'Buffer')


def detail(root):
    g=group(root,'gnn-layer-dataflow')
    rect(g,*LAYOUT['detail'],'none','white',3.5,84.6)
    label(g,1584.5,87.4,'Alternate by GNN layer')
    route(g,[(1108.7,91.5),(1108.7,61.9),(1990,61.9),(1990,105.8)],dash=True)
    route(g,[(1108.7,82),(1108.7,106)])
    bank(g,LAYOUT['input_bank_x'],'In')
    bank(g,LAYOUT['output_bank_x'],'Out')
    rect(g,1240.9,123.9,193.8,264.5,'panel','white',3.5)
    rect(g,1769.7,124,123.5,264.5,'panel','white',3.5)
    route(g,[(1091.4,469),(1091.4,573.6),(1831.4,573.6),(1831.4,389)])
    route(g,[(1126.6,469),(1126.6,555.9),(1584.7,555.9),(1584.7,521)])
    rows=LAYOUT['row_centres']
    for i,y in enumerate(rows):
        bus=group(g,f'embedding-lane-{i}')
        route(bus,[(1144.2,y),(1250,y)])
        route(bus,[(1426,y),(1531.7,y)])
        fifo(bus,1461.2,y-8.8,2)
        route(bus,[(1894,y),(1954,y)])
        x=1285+35.25*i
        route(bus,[(x,467),(x,rows[3-i]+18.6)])
        fifo(bus,x-8.8,415,2,True)
    for i,y in enumerate(rows):
        mp=group(g,f'enhanced-mp-{i}')
        surface(mp,'mp',LAYOUT['mp_x'],y-17.6,176.3,35.2)
        label(mp,1337.9,y+7.45,f'Enhanced MP Unit {i}',FONTS['unit'])
    adapter=group(g,'mp-to-nt-adapter')
    surface(adapter,'adapter',LAYOUT['adapter_x'],115,105.8,282.1,15.8)
    label(adapter,1584.7,251,'MP-to-NT')
    label(adapter,1584.7,276.9,'Adapter')
    for i,y in enumerate(rows[1:3]):
        nt=group(g,f'nt-unit-{i}')
        route(nt,[(1637.5,y),(1778.4,y)])
        fifo(nt,1672.8,y-8.8,4)
        surface(nt,'nt',LAYOUT['nt_x'],y-17.6,105.8,35.2)
        label(nt,1831.5,y+7.6,f'NT Unit {i}',FONTS['unit'])
    broadcast=group(g,'node-embedding-broadcast')
    surface(broadcast,'broadcast',1249.7,467.9,176.3,52.8,7.2)
    surface(broadcast,'bank',1470.2,467.9,229.1,52.8,7.2)
    label(broadcast,1337.9,502.1,'Broadcast')
    label(broadcast,1584.7,502.1,'Intermediate NE Buffer')
    route(broadcast,[(1470.2,494.2),(1426.2,494.2)])


def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                    viewBox=f'0 0 {w} {h}')
    elem(root,'title').text='DGNNFlow architecture for real-time edge-based dynamic GNN inference'
    definitions(root)
    background(root)
    workflow(root)
    detail(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    main()
