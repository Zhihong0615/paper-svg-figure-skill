"""Draw the three AIE data movement modes using editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(white="#FFFFFF", ink="#000000", muted="#333333", tile="#DAE8FB",
               switch="#F5F5F5", memory="#FFF1CC", input="#F8CECC",
               output="#E0D4E7", engine="#FFE6CC", A="#FFD966", B="#82B366",
               headerB="#D4E8D3", routeA="#C0A749")
FONTS = {"label": "Liberation Sans", "tile": "DejaVu Sans"}
LAYOUT = dict(width=821, height=1021, line=1.55, unit=31, tile_width=170,
              switch_height=155, columns=(33.35, 326.55, 624.45),
              switch_tops=(263.85, 264.55, 264.55), packet_offset=(1.55, 391.55))


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(p, name, transform=None):
    g = node(p, 'g', id=name)
    if transform:
        g.set('transform', transform)
    return g


def rect(p, x, y, w, h, fill):
    return node(p, 'rect', x=x, y=y, width=w, height=h, fill=PALETTE[fill])


def label(p, x, baseline, value, face="label", size=21.7, color="ink", anchor="middle"):
    node(p, 'text', x=x, y=baseline, text_anchor=anchor, font_family=FONTS[face],
         font_size=size, fill=PALETTE[color], stroke='none').text = value


def box(p, x, y, w, h, fill, value, face="label"):
    rect(p, x, y, w, h, fill)
    label(p, x+w/2-0.58, y+h/2+6.95, value, face)


def token(p, x, y, value, fill=None, rotation=0):
    u = LAYOUT['unit']
    g = node(p, 'g', transform=f'translate({x} {y}) rotate({rotation})')
    box(g, -u/2, -u/2, u, u, fill or value, value)


def packet(p, x, y, value, header_first=False, rotation=0):
    g = node(p, 'g', transform=f'translate({x} {y}) rotate({rotation})')
    delta = -15.5 if header_first else 15.5
    token(g, -delta, 0, value)
    token(g, delta, 0, 'H', 'memory' if value == 'A' else 'headerB')


def arbiter(p, x, y):
    node(p, 'circle', cx=x, cy=y, r=23, fill=PALETTE['white'])
    label(p, x, y+7, 'AR')


def arrow(p, d, color):
    node(p, 'path', d=d, fill='none', stroke=PALETTE[color], stroke_width=1.4,
         marker_end=f'url(#tip-{color})')


def legend(p):
    g = group(p, 'legend')
    rect(g, 33.35, 21.75, 281.7, 210.35, 'white')
    for x, h, data in [(56.5, 'headerB', 'A'), (87.5, 'memory', 'B')]:
        token(g, x, 45.05, 'H', h)
        token(g, x, 83.7, data)
    arbiter(g, 69.8, 127.5)
    rect(g, 41.05, 154.9, 62, 31, 'input')
    rect(g, 41.05, 192.05, 62, 31, 'output')
    for y, s in [(52, 'Packet Headers'), (89, 'Data'), (134, 'Arbiter'),
                 (176, 'Input Switch Port'), (214, 'Output Switch Port')]:
        label(g, 113.0, y, ': '+s, anchor='start')


def shared_memory(p):
    g = group(p, 'shared-memory-access')
    for x in [361.45, 624.45]:
        rect(g, x, 21.75, 170.15, 170.3, 'tile')
        label(g, x+84.2, 52.1, 'Compute Tile', 'tile')
    rect(g, 383.15, 117.25, 127.65, 74.8, 'memory')
    rect(g, 655.45, 114.55, 123.7, 77.5, 'switch')
    label(g, 446.7, 182.15, 'Mem', 'tile')
    label(g, 716.7, 182.15, 'Core', 'tile', color='muted')
    arrow(g, 'M462 141 H551 Q555 141 563 141.3 T683 143 H704', 'routeA')
    for x, y in [(446.55,141),(576.5,124),(719.55,142.9)]:
        token(g, x, y, 'A')


def lower_tile(p, receiver):
    # The source depicts a cropped tile: only the top and left edges are visible.
    w = LAYOUT['tile_width']
    for x,y,fill in [(0,185.8,'tile'), (31 if receiver else 78.2,238.7,'memory')]:
        node(p, 'path', d=f'M{x} 309.7 V{y} H{w} V309.7 Z', fill=PALETTE[fill], stroke='none')
        node(p, 'path', d=f'M{x} 309.7 V{y} H{w}', fill='none')
    if receiver:
        for x in (15.55, 93):
            box(p,x,194,69.5,31,'engine','S2MM','tile')
    else:
        box(p,92.95,193.9,69.6,31,'engine','MM2S','tile')
    label(p,100.5 if receiver else 124.6,300.1,'Mem')


def switch_ports(p, column, packet_mode):
    if column:
        box(p,0,0,77.55,31,'output','West0')
    if column < 2:
        box(p,92.95,0,77.4,31,'input','East0')
    if not packet_mode and column:
        box(p,92.95 if column==1 else 0,31,77.5,31,
            'input' if column==1 else 'output','East1' if column==1 else 'West1')
    box(p,0,124,62,31,'input' if column==2 else 'output','DMA')
    if column==2:
        box(p,62.5,124,62,31,'input','DMA')
    elif column==0:
        label(p,134.5,145.3,'Switch',color='muted')


def internal_routes(p, column, packet_mode):
    if packet_mode:
        if column==0:
            arrow(p,'M30.8 124 Q30.8 77.6 48 77.6 H62.5','B')
            arrow(p,'M109 78 Q132 80 132 31','B')
            arbiter(p,86,77.6)
        elif column==1:
            arrow(p,'M38.7 31 Q34 31 35 48 T69 61.6','B')
            arrow(p,'M31 124 Q31 77.5 50 77.5 H63','routeA')
            arrow(p,'M109 77.5 Q131 81 131 31','B')
            arrow(p,'M109 77.5 Q150 81 150 31','routeA')
            arbiter(p,85.8,77.6)
        else:
            arrow(p,'M59 31 Q70 31 70 61','routeA')
            arrow(p,'M77.5 15.5 H86 V54','B')
            arrow(p,'M63 77.6 Q30.9 77.6 30.9 109 V124','routeA')
            arrow(p,'M93.5 99 V124','B')
            arbiter(p,86,77.6)
    elif column==0:
        arrow(p,'M30.8 124 Q30.8 78.6 78.5 78.6 Q132 78.6 132 31','B')
    elif column==1:
        arrow(p,'M31 124 V62 Q31 46.5 81 46.5 H92.95','routeA')
        node(p,'path',d='M77.5 15.5 H93',stroke=PALETTE['B'],stroke_width=1.4)
    else:
        arrow(p,'M38.7 62 L30.9 124','routeA')
        arrow(p,'M77.5 15.5 H92.95 L94 124','B')


def tile_routes(p, column, packet_mode):
    if column==2:
        for x, dx, color, value in [(31,30,'routeA','A'),(94,37,'B','B')]:
            arrow(p,f'M{x} 155 L{x+dx-10 if value=="A" else x+dx-3} 194',color)
            arrow(p,f'M{x+dx} 225 V247.6',color)
            token(p,x+dx,263.1,value)
    else:
        color, value = ('B','B') if column==0 else ('routeA','A')
        arrow(p,'M93 209.4 Q31 209.4 31 165 V155',color)
        arrow(p,'M127 248 V225',color)
        token(p,127.2 if column==0 else 130.7,263.6 if column==0 else 263.2,value)
        if packet_mode:
            packet(p,40.0,218.6,value,True,35)
        else:
            token(p,64.1 if column==0 else 67.4,179.1 if column==0 else 184,value,
                  rotation=25 if column==0 else 15)


def network(p, packet_mode):
    name = 'packet' if packet_mode else 'circuit'
    dx,dy = LAYOUT['packet_offset'] if packet_mode else (0,0)
    g = group(p, name+'-switched', f'translate({dx} {dy})')
    for col,(x,y) in enumerate(zip(LAYOUT['columns'], LAYOUT['switch_tops'])):
        t = group(g, f'{name}-tile-{col+1}', f'translate({x} {y})')
        rect(t,0,0,LAYOUT['tile_width'],LAYOUT['switch_height'],'switch')
        lower_tile(t,col==2)
        switch_ports(t,col,packet_mode)
        internal_routes(t,col,packet_mode)
        tile_routes(t,col,packet_mode)
    arrow(g,'M203.7 279.4 H263 L326.5 280','B')
    if packet_mode:
        packet(g,263.2,258.55,'B')
        arrow(g,'M497 280 H624.45','ink')
        packet(g,538.8,260,'B')
        packet(g,577.3,301.6,'A')
    else:
        arrow(g,'M497 280 H624.45','B')
        arrow(g,'M497 311 H624.45','routeA')
        for x,y,v in [(260.9,258,'B'),(532.3,260.8,'B'),(578,331.7,'A')]:
            token(g,x,y,v)


def main():
    w,h = LAYOUT['width'],LAYOUT['height']
    root = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),
                      height=str(h),viewBox=f'0 0 {w} {h}')
    defs = node(root,'defs')
    for color in ('routeA','B','ink'):
        m = node(defs,'marker',id='tip-'+color, orient='auto', markerUnits='userSpaceOnUse',
                 markerWidth=15,markerHeight=15,refX=14,refY=7.5)
        node(m,'path',d='M0 0 L14 7.5 L0 15 L4.1 7.5 Z',fill=PALETTE[color])
    rect(root,0,0,w,h,'white')
    p = node(root,'g',stroke=PALETTE['ink'],stroke_width=LAYOUT['line'])
    legend(p)
    shared_memory(p)
    network(p,False)
    network(p,True)
    g = group(p,'panel-labels')
    for x,y,s in [(464.5,219,'(a)'),(433.8,604.5,'(b)'),(450.5,996.2,'(c)')]:
        label(g,x,y,s)
    for x,y,end in [(27.2,236.95,801),(21,625.25,794.6)]:
        node(g,'line',x1=x,y1=y,x2=end,y2=y,stroke_dasharray='4.65 4.63')
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',
                               xml_declaration=True)


if __name__ == '__main__':
    main()
