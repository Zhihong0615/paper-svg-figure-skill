"""Rebuild ARMOR Figure 3 with editable SVG primitives (Python standard library)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "panel": "#f6fbf6",
    "core": "#dbe9f6", "core_edge": "#215e9a", "engine": "#a5caeb",
    "engine_edge": "#4d95d8", "buffer": "#f9efbc", "buffer_edge": "#edcc6e",
    "flow": "#9ecda3", "input_flow": "#85af7e", "fifo": "#d8f2cf",
    "fifo_edge": "#4f8a3c", "divider": "#7e7e7e",
}
FONTS = {"label": "Lato", "normal": 28, "module": 26, "core": 29, "fpga": 33}
# Width, height, and optical offsets for matching the source lettering in Lato.
TEXT_FIT = {
    "External Memory": (1.022, 1.005, -1.25, 0.13),
    "Weight/": (1, 1, 0.62, 0.25), "Bias": (0.99, 0.98, 0.25, -0.12),
    "Buffer": (0.99, 1.005, 0.13, 1), "Input": (1.026, 0.975, -0.37, -0.5),
    "Result Buffer": (0.992, 1, -0.13, 0), "DDR Controller": (0.97, 1.0, -1.65, 0),
    "CCE/ MCE/ GCE": (0.92, 0.953, 0.13, 0),
    "Computation Core": (1.025, 0.998, 0.13, 0), "FPGA": (0.971, 1.015, -0.62, 0),
    "CCE": (0.873, 0.953, 0.13, 0.13), "MCE": (0.937, 0.995, 1, 1),
    "GCE": (0.923, 0.952, 0, 0),
}
LAYOUT = {
    "canvas": (1663, 556), "divider_x": 924.4,
    "streaming": {
        "frame": (24, 134.5, 865.3, 373.3), "memory_x": 21.7,
        "ddr_x": 43.4, "bus_x": 71.9, "core": (294.5,159,472.6,289.3),
        "weights": (150.8,163.4,117,134.1), "input": (150.5,324,114.7,101.6),
        "result": (812.2,207.2,55.3,199.1), "fpga": (822.6,185),
    },
    "temporal": {
        "frame": (958.1,134.5,683.4,373.3), "memory_x": 957.2,
        "ddr_x": 981.2, "bus_x": 1020.3, "core": (1225.2,159,317.4,289.3),
        "weights": (1095.7,165,114.1,134.2), "input": (1094.5,329,116.7,101.5),
        "result": (1567.6,199.2,54.3,198.9), "fpga": (1585,184),
    },
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def box(parent, bounds, radius, fill, edge=None, dash=None):
    x,y,w,h = bounds
    attrs = dict(x=x,y=y,width=w,height=h,rx=radius,fill=PALETTE[fill])
    if edge:
        attrs.update(stroke=PALETTE[edge], stroke_width=2.7)
    if dash:
        attrs.update(stroke_dasharray=dash)
    if dash and edge=='ink':
        attrs['stroke_dashoffset'] = 3.0
    return element(parent, 'rect', **attrs)


def label(parent, value, x, baseline, size=None, angle=0):
    transform = f'translate({x} {baseline}) rotate({angle})'
    sx,sy,dx,dy = TEXT_FIT.get(value,(1,1,0,0))
    transform += f' translate({dx} {dy}) scale({sx} {sy})'
    node = element(parent, 'text', transform=transform, text_anchor='middle',
                   font_family=FONTS['label'], font_size=size or FONTS['normal'])
    node.text = value


def polygon(parent, points, fill, **attrs):
    return element(parent,'polygon',points=' '.join(f'{x},{y}' for x,y in points),
                   fill=PALETTE[fill], **attrs)


def arrow(parent,x,y,tip,shaft,head,depth,fill='flow'):
    """Rightward arrow centered on y. Shaft and head are full heights."""
    neck = tip - depth
    polygon(parent,[(x,y-shaft/2),(neck,y-shaft/2),(neck,y-head/2),(tip,y),
                    (neck,y+head/2),(neck,y+shaft/2),(x,y+shaft/2)],fill)


def fifo(parent, name, x, y, scale=1):
    g = group(parent,name)
    g.set('transform',f'translate({x} {y}) scale({scale})')
    polygon(g,[(0,-21.3),(37.7,-21.3),(37.7,-34),(54,0),(37.7,34),
               (37.7,21.3),(0,21.3)],'fifo',stroke=PALETTE['fifo_edge'],stroke_width=1)
    for dx in (3.0,13.9,24.8,35.7):
        box(g,(dx,-17.8,8.3,35.6),0,'flow')


def engine(parent, name, bounds, caption=None):
    g = group(parent,name)
    x,y,w,h = bounds
    box(g,bounds,min(w,h)*0.165,'engine','engine_edge','8.5 2.8')
    if caption:
        label(g,caption,x+w/2,y+h/2+9,FONTS['module'])


def return_bus(g, x, tip_y, right, top, thick, bottom_y, bar_height):
    half = thick/2
    polygon(g,[(x,tip_y),(x+thick,tip_y+thick),(x+half,tip_y+thick),
               (x+half,bottom_y-bar_height),(right-thick,bottom_y-bar_height),
               (right-thick,top),(right,top),(right,bottom_y),(x-half,bottom_y),
               (x-half,tip_y+thick),(x-thick,tip_y+thick)],'flow')


def infrastructure(g,name,layout):
    box(g,layout['frame'],0,'panel','ink')
    mx = layout['memory_x']
    mem = group(g,name+'-external-memory')
    box(mem,(mx,34.9,312.6,59.2),10,'panel','ink')
    label(mem,'External Memory',mx+156.3,75)
    bx = layout['bus_x']
    polygon(mem,[(bx,101),(bx+28,124.5),(bx+15,124.5),(bx+15,144.3),
                 (bx+28,144.3),(bx,167.7),(bx-28.3,144.3),(bx-15,144.3),
                 (bx-15,124.5),(bx-28.3,124.5)],'flow')
    ddr = group(g,name+'-ddr')
    dx = layout['ddr_x']
    box(ddr,(dx,174,59,241.5),10,'buffer','buffer_edge','11.35 8.5')
    label(ddr,'DDR Controller',dx+(38.6 if name=='streaming' else 39.6),296 if name=='streaming' else 294,28,-90)
    for key,words in [('weights',('Weight/','Bias','Buffer')),('input',('Input','Buffer'))]:
        b = group(g,name+'-'+key)
        x,y,w,h = layout[key]
        box(b,layout[key],min(w,h)*0.16,'buffer','buffer_edge')
        baseline = y+(41.5 if key=='weights' else 40.4)
        for i,word in enumerate(words):
            label(b,word,x+w/2,baseline+36.2*i)
    x,y,w,h = layout['result']
    result = group(g,name+'-result')
    box(result,layout['result'],9,'buffer','buffer_edge')
    label(result,'Result Buffer',x+w/2+(8.2 if name=='streaming' else 11.2),y+h/2+(0 if name=='streaming' else 2),28,-90)
    box(g,layout['core'],48,'core','core_edge')
    label(g,'FPGA',*layout['fpga'],FONTS['fpga'])


def streaming(g):
    for x,y,tip in [(102.7,229.3,150),(102.8,364.3,150.2),(271.6,229.9,329.5),
                    (269,361.3,326.4),(747,298.6,808)]:
        arrow(g,x,y,tip,19.5,41,(21 if x<269 else 22.5 if x<747 else 20.5))
    for i,x in enumerate((330.3,474.4,665.6)):
        engine(g,f'pipeline-stage-{i+1}',(x,207.7 if i<2 else 207.2,76,186.4))
    fifo(g,'fifo-1',413.8,297)
    fifo(g,'fifo-2',557,297)
    for x in (619,634,649.4):
        box(g,(x,293.6,6.9,7.6),3,'core_edge')
    label(g,'Computation Core',548.4,430,FONTS['core'])
    return_bus(g,71.9,422.3,850,413.8,21.1,489.1,18.8)


def temporal(g):
    for y in (220.9,356.1):
        arrow(g,1045.7,y,1093.8,19.6,41,21)
    # Separate weight and input branches keep both operand paths editable.
    for color,x,top,bottom in [('input_flow',1241.3,255.6,361.1),('flow',1233,226.2,341.4)]:
        box(g,(x,top,13.7,bottom-top),0,color)
        arrow(g,x,top,1280,12.7,27,14,color)
        arrow(g,x,bottom,1324.7,12.5,27,14,color)
    box(g,(1214.8,219.8,31,12.7),0,'flow')
    box(g,(1214.5,354.9,34,12.4),0,'input_flow')
    arrow(g,1516.8,241.6,1566,12.8,27,15,'flow')
    arrow(g,1481,352.8,1563.7,12.8,27,14.6,'input_flow')
    engine(g,'cce',(1280.2,185,87.1,95.5),'CCE')
    engine(g,'mce',(1420.5,184.6,94.6,95.5),'MCE')
    engine(g,'gce',(1327.2,306.8,152.5,78.1),'GCE')
    fifo(g,'cce-mce-fifo',1374.4,232.7,0.76)
    label(g,'Computation Core',1382.6,429,FONTS['core'])
    return_bus(g,1010.8,422.3,1602.4,408.5,13.7,489.1,13.6)


def main():
    w,h = LAYOUT['canvas']
    root = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),
                      height=str(h),viewBox=f'0 0 {w} {h}')
    element(root,'title').text = 'Streaming dataflow and temporal resource-reuse FPGA designs'
    box(root,(0,0,w,h),0,'paper')
    for name,draw_core in [('streaming',streaming),('temporal',temporal)]:
        panel = group(root,name)
        infrastructure(panel,name,LAYOUT[name])
        draw_core(group(panel,name+'-datapath'))
    x = LAYOUT['divider_x']
    element(root,'line',x1=x,x2=x,y1=20.8,y2=535.2,stroke=PALETTE['divider'],
            stroke_width=4.5,stroke_dasharray='17 12.8')
    legend = group(root,'engine-legend')
    box(legend,(557,41.7,326.5,68.9),10,'paper','ink','11.5 8.4')
    engine(legend,'engine-swatch',(574.5,50.6,50,49))
    label(legend,'CCE/ MCE/ GCE',754,86)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',
                               xml_declaration=True)


if __name__ == '__main__':
    main()
