"""Draw the HiveNet network architecture with editable SVG primitives."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"ink": "#000000", "paper": "#FFFFFF"}
FONTS = {"family": "Liberation Sans", "size": 23.08}
LAYOUT = {"canvas": (1930, 297), "stroke": 3.94, "arrow_length": 21.55,
          "arrow_half_width": 10.78, "switch": (810.31,177.95,1107.02,274.12)}

# Rectangle extents are the centerlines of the four borders.
NODES = [
    dict(frame=(22.13,22.12,776.16,272.19), title=(126.8,60.65),
         memory=(349.90,43.29,482.62,85.61), hive=(327.5,147.15,504.98,243.33),
         cmac=(570.10,137.53,747.56,252.95), gt=(671.59,137.53,747.56,176.0),
         streams=(41.38,152.95,265.47,229.88), roles=("Slave","Master"),
         port=(818.5,37.53,950.25,76.0)),
    dict(frame=(1145,24.05,1907.19,274.12), title=(1806.4,63.8),
         memory=(1441.98,45.19,1574.69,87.53), hive=(1419.59,149.05,1597.02,245.26),
         cmac=(1175.81,137.53,1353.23,252.95), gt=(1175.81,137.53,1251.77,176.0),
         streams=(1662.93,156.81,1887.98,233.74), roles=("Master","Slave"),
         port=(966.62,37.53,1098.35,76.0))
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def center(bounds):
    x,y,r,b = bounds
    return (x+r)/2, (y+b)/2


def box(parent, bounds):
    x,y,r,b = bounds
    element(parent,'rect',x=x,y=y,width=r-x,height=b-y,fill='none',
            stroke=PALETTE['ink'],stroke_width=LAYOUT['stroke'])


def label(parent, x, baseline, content, bold=False):
    element(parent,'text',x=x,y=baseline,text_anchor='middle',
            font_family=FONTS['family'],font_size=FONTS['size'],
            font_weight='bold' if bold else 'normal').text = content


def path_line(parent, points):
    element(parent,'polyline',points=' '.join(f'{x:g},{y:g}' for x,y in points),
            fill='none',stroke=PALETTE['ink'],stroke_width=LAYOUT['stroke'])


def link(parent, points, both=False):
    """Shorten the shaft to meet each triangular arrowhead at its base."""
    shaft = list(points)
    for index, neighbor in ([(-1,-2),(0,1)] if both else [(-1,-2)]):
        x,y = points[index]
        dx,dy = points[neighbor][0]-x,points[neighbor][1]-y
        length = hypot(dx,dy)
        ux,uy = dx/length,dy/length
        bx,by = x+ux*LAYOUT['arrow_length'],y+uy*LAYOUT['arrow_length']
        w = LAYOUT['arrow_half_width']
        element(parent,'polygon',points=f'{x},{y} {bx-uy*w},{by+ux*w} {bx+uy*w},{by-ux*w}')
        shaft[index] = bx,by
    path_line(parent,shaft)


def fpga(root, index, n):
    node = group(root,f'fpga-{index}')
    box(node,n['frame'])
    label(node,*n['title'],f'FPGA {index}',bold=True)
    for key,title,offset in [('memory','Memory',7.35),('hive','HiveNet',7.7),
                             ('cmac','CMAC',22.6),('gt','GT',8.0)]:
        component = group(node,f'{key}-{index}')
        box(component,n[key])
        x,y = center(n[key])
        text_dx = {'memory': -0.6, 'gt': 1.1, 'hive': 0.5}.get(key, 0)
        label(component,x+text_dx,y+offset,title)
    interfaces = group(node,f'stream-interfaces-{index}')
    streams,hive,cmac = n['streams'],n['hive'],n['cmac']
    x,y = center(streams)
    box(interfaces,streams)
    path_line(interfaces,[(streams[0],y),(streams[2],y)])
    left = index == 1
    for row,role in enumerate(n['roles']):
        cy = (streams[1 if row==0 else 3]+y)/2
        label(interfaces,x+0.35,cy+7.25,'AXI4 Stream '+role)
        ends = [(streams[2 if left else 0],cy),(hive[0 if left else 2],cy)]
        link(interfaces,ends if role=='Master' else ends[::-1])
    wiring = group(node,f'local-links-{index}')
    for row,cy in enumerate((166.39,224.08) if left else (174.08,222.19)):
        ends = [(hive[2 if left else 0],cy),(cmac[0 if left else 2],cy)]
        link(wiring,ends[::-1] if left != bool(row) else ends)
    mx = center(n['memory'])[0]+0.16
    link(wiring,[(mx,n['memory'][3]),(mx,hive[1])],both=True)
    label(wiring,mx+(35.6 if left else 41.6),122.0,'AXI4')

    uplink = group(root,f'network-link-{index}')
    port = n['port']
    box(uplink,port)
    px,py = center(port)
    label(uplink,px+0.4,py+7.0,'QSFP')
    gx = center(n['gt'])[0]
    link(uplink,[(gx,n['gt'][1]),(gx,py),(port[0 if left else 2],py)],both=True)
    link(uplink,[(px,port[3]),(px,LAYOUT['switch'][1])],both=True)


def main():
    w,h = LAYOUT['canvas']
    root = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                      viewBox=f'0 0 {w} {h}')
    element(root,'title').text = 'HiveNet inter-FPGA network'
    element(root,'rect',width=w,height=h,fill=PALETTE['paper'])
    for index,node in enumerate(NODES,1):
        fpga(root,index,node)
    switch = group(root,'network-switch')
    box(switch,LAYOUT['switch'])
    x,y = center(LAYOUT['switch'])
    label(switch,x+0.4,y-6.15,'Network')
    label(switch,x,y+22.75,'Switch')
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    main()
