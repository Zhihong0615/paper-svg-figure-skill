"""Render Figure 6, a four-stripe example of cumulative drop bitmap generation."""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'white': '#ffffff', 'ink': '#000000', 'panel': '#f2f2f2', 'edge': '#042433',
    'title': '#e97131', 'title_edge': '#612b0f', 'star': '#e97132',
    'order': '#156082', 'state': '#4e95d9', 'hit': '#4ea72e', 'miss': '#ff0000',
    'bitmap': '#61caf3', 'cell': '#d9d9d9', 'grid': '#7f7f7f',
}
FONTS = {'regular': 'Lato', 'bold': 'DejaVu Sans'}
LAYOUT = {
    'size': (1087, 537), 'stage_size': (158.4, 81.9), 'stage_radius': 13.65,
    'stage_origins': [
        [(230.36, 73.44), (420.86, 73.44), (601.46, 73.44)],
        [(229.46, 196.44), (419.66, 196.14), (601.46, 196.14)],
        [(228.26, 314.04), (424.16, 314.04), (603.56, 314.64)],
        [(228.26, 432.84), (424.16, 433.44), (604.76, 433.14)],
    ],
    'input_origins': [(95.66,97.44),(95.66,220.44),(95.36,337.44),(96.86,456.84)],
    'output_origins': [(787.16,97.14),(790.16,219.24),(791.36,338.04),(791.66,456.54)],
    'highlight': 2,
}
# Vectors retain the left-to-right printing order in the reference.
RESPONSES = [(4,1,1,0), None, (0,1,1,0), None]
TRACKING = ['1111 ', '0101 ', '0101 ', '00001']

# Optical metrics in ems: advance, left shift, baseline shift, height scale, fitted advance.
REGULAR_METRICS = {
    ' ': (0.2778, 0.0, 0.0, 1, 0.256),
    '!': (0.271, 0.0052, 0.0006, 0.9651, 0.2616),
    '(': (0.3232, 0.0062, 0.0828, 0.9977, 0.3427),
    ')': (0.3232, -0.0286, 0.0828, 0.9977, 0.3456),
    ',': (0.2192, -0.0185, -0.0139, 0.9746, 0.24),
    '-': (0.3232, -0.0215, 0.1566, 1.2611, 0.3657),
    '0': (0.5, 0.0054, -0.0003, 0.9532, 0.4902),
    '1': (0.5, 0.1834, 0.0, 0.95, 0.1326),
    '2': (0.5, -0.0083, 0.0, 0.9536, 0.5237),
    '3': (0.5, 0.0318, 0.0002, 0.9552, 0.4339),
    '4': (0.5, 0.0014, 0.0, 0.9643, 0.494),
    '>': (0.584, -0.0833, 0.019, 1.1057, 0.7115),
    '?': (0.333, 0.0398, 0.0006, 0.9559, 0.2775),
    'B': (0.563, -0.0094, 0.0, 0.952, 0.5976),
    'C': (0.708, 0.0002, 0.0002, 0.9539, 0.6844),
    'D': (0.75, -0.0162, -0.001, 0.9507, 0.7678),
    'E': (0.5, -0.0068, -0.001, 0.9507, 0.5174),
    'G': (0.7402, 0.0041, 0.0002, 0.9539, 0.7253),
    'H': (0.729, -0.016, 0.0, 0.952, 0.761),
    'M': (0.7808, -0.0048, 0.0, 0.952, 0.7918),
    'N': (0.7808, -0.0215, 0.0, 0.952, 0.831),
    'P': (0.5098, -0.0124, 0.0, 0.9534, 0.5399),
    'S': (0.458, 0.0137, 0.0002, 0.9539, 0.4494),
    'a': (0.4268, -0.0044, 0.0007, 0.8898, 0.4781),
    'c': (0.438, 0.0011, 0.0016, 0.8932, 0.4209),
    'e': (0.479, 0.0035, 0.0006, 0.8914, 0.4771),
    'f': (0.25, -0.0125, 0.0, 0.9504, 0.318),
    'g': (0.4268, -0.0279, 0.0515, 0.9724, 0.4687),
    'h': (0.5, -0.0021, 0.0, 0.9262, 0.4997),
    'i': (0.2192, 0.0104, 0.0, 0.8748, 0.1984),
    'l': (0.2192, -0.0084, 0.0, 0.9262, 0.2356),
    'm': (0.771, -0.0079, 0.0, 0.8921, 0.7816),
    'n': (0.5, -0.0021, 0.0, 0.8902, 0.4997),
    'o': (0.5518, -0.0045, 0.0017, 0.8783, 0.5623),
    'p': (0.5, -0.0073, 0.0597, 0.9872, 0.5125),
    'r': (0.396, -0.012, 0.0, 0.8885, 0.4176),
    's': (0.3848, 0.0127, 0.0007, 0.8915, 0.3654),
    't': (0.333, -0.0218, 0.0013, 0.8097, 0.364),
    'u': (0.5, 0.0025, 0.0007, 0.8883, 0.4986),
    'v': (0.438, -0.0071, 0.0078, 0.9023, 0.4513),
    'x': (0.5, -0.0121, 0.0, 0.8869, 0.5242),
    '{': (0.333, -0.0133, 0.0604, 1.0286, 0.3643),
    '}': (0.333, -0.0169, 0.0604, 1.0286, 0.363),
    '’': (0.2192, -0.0193, -0.037, 0.8553, 0.2355),
}

BOLD_METRICS = {
    ' ': (0.2778, 0.0, 0.0, 1, 0.3481),
    '(': (0.3848, -0.0537, 0.0937, 1.034, 0.5245),
    ')': (0.3848, -0.086, 0.0937, 1.034, 0.5245),
    '0': (0.5518, 0.007, -0.0043, 0.9251, 0.5367),
    '1': (0.5518, 0.1651, 0.0, 0.9357, 0.2042),
    'B': (0.6982, -0.0114, 0.0, 0.9357, 0.7275),
    'D': (0.8018, -0.0155, 0.0, 0.9357, 0.82),
    'E': (0.6348, -0.011, 0.0, 0.9357, 0.6631),
    'I': (0.333, -0.0009, 0.0, 0.9357, 0.3363),
    'L': (0.6152, -0.016, 0.0, 0.9357, 0.6396),
    'P': (0.6558, 0.002, 0.0, 0.9357, 0.647),
    'S': (0.604, -0.0173, -0.0043, 0.9251, 0.6536),
    'T': (0.7192, 0.023, 0.0, 0.9357, 0.6742),
    'a': (0.5308, -0.0054, -0.003, 0.8342, 0.6069),
    'c': (0.5, 0.0024, -0.003, 0.8342, 0.5191),
    'd': (0.583, -0.0023, -0.0039, 0.8927, 0.5961),
    'e': (0.5518, 0.0016, -0.003, 0.8342, 0.5609),
    'g': (0.542, -0.0106, 0.0376, 0.8916, 0.6122),
    'h': (0.583, -0.0085, 0.0, 0.8978, 0.5981),
    'i': (0.271, -0.0215, 0.0, 0.9094, 0.3131),
    'k': (0.5518, -0.0075, 0.0, 0.8978, 0.5584),
    'l': (0.271, -0.0067, 0.0, 0.8978, 0.2844),
    'm': (0.958, -0.0156, 0.0, 0.8396, 0.9865),
    'n': (0.583, -0.0106, 0.0, 0.8396, 0.5994),
    'o': (0.5942, -0.0001, -0.003, 0.8342, 0.5944),
    'p': (0.583, -0.0131, 0.0404, 0.9116, 0.5985),
    'q': (0.583, -0.0023, 0.0401, 0.9128, 0.5973),
    'r': (0.4482, -0.0167, 0.0, 0.8396, 0.4736),
    's': (0.4268, -0.0007, -0.003, 0.8342, 0.4353),
    't': (0.4058, 0.0009, 0.0088, 0.8755, 0.4099),
    'u': (0.583, -0.0057, -0.0031, 0.8372, 0.5994),
    'v': (0.5098, -0.0104, 0.0088, 0.8589, 0.5301),
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent, 'g', id=name)


def rect(parent, x,y,w,h, fill, edge=None, sw=2.06, radius=0):
    return node(parent,'rect', x=x,y=y,width=w,height=h,rx=radius,fill=PALETTE.get(fill,fill),
                stroke=PALETTE.get(edge,'none'), stroke_width=sw)


def label(parent, x, y, content, size=19.2, color='ink', bold=False, center=False, shadow=False):
    """Place an editable line with the reference's optical widths and baselines."""
    table = BOLD_METRICS if bold else REGULAR_METRICS
    metrics = [table.get(c, (.52,0,0,1,.52)) for c in content]
    # The source typesetting uses compact comma spacing in counter tuples.
    advances = [m[0] for m in metrics]
    for i in range(len(content)-1):
        pair = content[i:i+2]
        if pair == ', ':
            advances[i] -= .096
        if pair == ' T':
            advances[i] -= .147
        if pair == 'Tr':
            advances[i] -= .122
        if pair == 'ro':
            advances[i] -= .025
    if content.startswith('Example'):
        advances = [a*.993 for a in advances]
    if center:
        x -= size * sum(advances) / 2
    attrs = {'filter':'url(#soft-type)'} if shadow else {}
    el = node(parent,'text', font_family=FONTS['bold' if bold else 'regular'],
              font_weight='bold' if bold else 'normal', fill=PALETTE[color],
              font_size=size, **attrs)
    el.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    for char,advance,(_,dx,dy,scale,width) in zip(content,advances,metrics):
        span = node(el,'tspan',x=round(x+size*dx,2), y=round(y+size*dy,2),
                    font_size=round(size*scale,3),textLength=round(size*width,3),
                    lengthAdjust='spacingAndGlyphs')
        if char == '1':
            span.set('stroke', PALETTE[color])
            span.set('stroke-width', str(size * (.087 if bold else .068)))
        elif not bold:
            span.set('stroke', PALETTE[color])
            span.set('stroke-width', str(size * .012))
        span.text=char
        x += size*advance


def poly(parent, points, fill='ink', stroke=None):
    return node(parent,'polygon', points=' '.join(f'{x:.3f},{y:.3f}' for x,y in points),
                fill=PALETTE[fill],stroke=PALETTE.get(stroke,'none'),stroke_width=2.06)


def arrow(parent, points, width=2.06, head=8, spread=4, color='ink'):
    """An orthogonal or oblique shaft terminating exactly at its supplied tip."""
    (x0,y0),(x,y)=points[-2:]
    length=math.hypot(x-x0,y-y0)
    ux,uy=(x-x0)/length,(y-y0)/length
    bx,by=x-ux*head,y-uy*head
    shaft=points[:-1]+[(bx,by)]
    node(parent,'polyline',points=' '.join(f'{a},{b}' for a,b in shaft),fill='none',
         stroke=PALETTE[color],stroke_width=width)
    poly(parent,[(x,y),(bx-uy*spread,by+ux*spread),(bx+uy*spread,by-ux*spread)],color)


def draw_order(root):
    g=group(root,'stripe-order')
    poly(g,[(53.88,89.34),(65.74,89.34),(65.74,496.29),(71.66,496.29),
            (59.81,508.14),(47.96,496.29),(53.88,496.29)],'order','edge')
    rotated=node(g,'g',transform='translate(37.64 442.09) rotate(-90) scale(.994 1)')
    label(rotated,0,0,'Stripes compete in order',24.9,bold=True)
    g=group(root,'example-start')
    poly(g,[(85.4,61.5),(89.6,74.6),(102.8,74.6),(92.1,83),(96.2,96.4),
            (85.4,88.2),(74.5,96.4),(78.7,83),(68,74.6),(81.2,74.6)],'star')
    arrow(g,[(230.6,42.5),(180.1,61.8)],4.12,12.3,6.15,'title')
    rect(g,230.36,21.54,529.5,39.3,'title','title_edge',radius=6.55)
    label(g,258.57,49.99,'Example generation process start from stripe 1',24.9)


def vector(counts):
    return '('+', '.join(map(str,counts))+')'


def stage_text(g,x,y,top,middle,bottom,initial=False):
    cx=x+LAYOUT['stage_size'][0]/2
    for step,s in enumerate((top,middle,bottom)):
        base=y+24.85+23.1*step
        if s=='Hit! Counters':
            label(g,x+24.28,base,'Hit!',color='hit',shadow=True)
            label(g,x+59.52,base,'Counters',shadow=True)
        elif initial and step==2:
            label(g,x+14.04,base,'Initial',color='state',bold=True,shadow=True)
            label(g,x+70.25,base,s,color='state',shadow=True)
        else:
            label(g,cx,base,s,color='state' if step==2 else 'miss' if s=='Miss!' else 'ink',
                  center=True,shadow=True)


def draw_stripe(root, index, previous, response):
    g=group(root,f'stripe-{index+1}')
    origins=LAYOUT['stage_origins'][index]
    ix,iy=LAYOUT['input_origins'][index]
    ox,oy=LAYOUT['output_origins'][index]
    width,height=LAYOUT['stage_size']
    inwidth=(107.7,107.4,107.7,107.4)[index]
    outwidth=83.1 if index==0 else 82.8
    hit=response is not None
    counts=[a+b for a,b in zip(previous,response)] if hit else previous
    bits=''.join(str(int(c>0)) for c in counts)
    wiring=group(g,'connections-'+str(index+1))
    anchors=[(ix,iy+17.85,inwidth)]+[(x,y+height/2,width) for x,y in origins]+[(ox,oy+17.85,outwidth)]
    for (x,y,w),(next_x,next_y,_) in zip(anchors,anchors[1:]):
        arrow(wiring,[(x+w,y),(next_x,next_y)])
    entry=group(g,'response-'+str(index+1))
    rect(entry,ix,iy,inwidth,35.7,'panel','edge')
    label(entry,ix+(14.06 if hit else 31.73),iy+26.35,
          ', '.join(map(str,response)) if hit else 'Miss',24.9)
    label(entry,[100.96,98.48,99.09,99.73][index],[87.79,211.99,329.89,448.09][index],
          f'Stripe {index+1} rsp',21.9)
    descriptions=[('Cumulative','Stripes’ Drop',vector(previous)),
                  ('Hit! Counters' if hit else 'Miss!', 'Merging' if hit else 'No Merging',vector(counts)),
                  ('Bitmap','Generation',vector(counts)+' > 0?')]
    for col,((x,y),lines) in enumerate(zip(origins,descriptions)):
        box=group(g,('accumulator','merge','threshold')[col]+f'-{index+1}')
        rect(box,x,y,width,height,'panel','edge',radius=LAYOUT['stage_radius'])
        stage_text(box,x,y,*lines,initial=(index,col)==(0,0))
    output=group(g,f'drop-bitmap-{index+1}')
    rect(output,ox,oy,outwidth,35.7,'bitmap','miss' if index==LAYOUT['highlight'] else 'edge')
    label(output,ox+8.3,oy+26.65,'{'+bits+'}',24.9)
    if index+1<len(RESPONSES):
        nx,ny=LAYOUT['stage_origins'][index+1][0]
        x,y=origins[-1]
        turn=[173.2,292.2,409.65][index]
        cx=x+width/2
        arrow(wiring,[(cx,y+height),(cx,turn),(nx+width/2,turn),(nx+width/2,ny)],4.12,12.35,6.18)
        label(g,[687.92,686.34,689.06][index],[177.49,295.69,415.39][index],
              vector(counts)+' - 1',color='state',shadow=True)
    return [max(0,c-1) for c in counts]


def draw_tracking(root):
    g=group(root,'equivalent-bitmap-tracking')
    for x,y,s in [(929.02,118.39,'Equivalent'),(899.75,144.79,'Bitmap Tracking'),
                  (911.58,171.19,'(1 is received)')]:
        label(g,x,y,s,21.9,bold=True)
    for i,(x,y) in enumerate([(931.43,186.27),(931.43,222.02),(930.49,257.74),(929.55,295.37)]):
        row=group(g,f'path-{i}')
        label(row,882.85 if i==0 else 881.82,[204.19,242.59,277.69,314.29][i],f'Path {i}',16.5)
        grid_x=930.49 if i==3 else 931.43
        for j,char in enumerate(TRACKING[i]):
            cell_x=grid_x+(0,25.39,51.72,77.11,103.45)[j]
            raised = i in (0,2) and j in (0,2)
            cell_width=25.39 if j==4 or (i>=2 and j in (0,2)) else 26.33
            cell_height=25.4 if raised or i==1 else 24.46
            rect(row,cell_x,y-(.94 if raised else 0),cell_width,cell_height,'cell','grid',1.41)
            if char!=' ':
                digit_x=[940.12,940.12,939.83,938.99][i]+(0,25.72,51.7,77.63,103.36)[j]
                baseline=[204.13,239.87,275.62,313.24][i]
                label(row,digit_x,baseline+(.94 if i==1 and char=='1' else 0),char,16.93)
        rect(row,x,y,128.84 if i<2 else 129.78,25.4,'none','ink',1.41)
    rect(g,982,185.35,26,135.4,'none','miss',1.85)
    arrow(g,[(874.16,356.0),(994.9,356.0),(994.9,320.8)])
    arrow(g,[(888,405.8),(857.5,379.5)])
    for x,y,s in [(893.25,421.09,'Drop Bitmap'),(892.85,447.49,'LSB is Path 0'),
                  (913.49,473.89,'(1 is lost)')]:
        label(g,x,y,s,21.9,bold=True)


def main():
    w,h=LAYOUT['size']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    node(root,'title').text='Generating a drop bitmap for four completed stripes'
    defs=node(root,'defs')
    fx=node(defs,'filter',id='soft-type', x='-10%',y='-25%',width='125%',height='160%')
    node(fx,'feGaussianBlur', **{'in':'SourceAlpha','stdDeviation':.65})
    node(fx,'feOffset',dx=.8,dy=.9,result='shade')
    node(fx,'feComponentTransfer').append(ET.Element('feFuncA',type='linear',slope='.45'))
    merge=node(fx,'feMerge')
    node(merge,'feMergeNode')
    node(merge,'feMergeNode',**{'in':'SourceGraphic'})
    rect(root,0,0,w,h,'white')
    draw_order(root)
    counts=[0]*len(TRACKING)
    for i,response in enumerate(RESPONSES):
        counts=draw_stripe(root,i,counts,response)
    draw_tracking(root)
    # Keep each label on a single XML line so whitespace never alters its contents.
    def format_group(element, depth=0):
        if len(element) and element.tag != 'text':
            element.text = '\n' + '  '*(depth+1)
            for child in element:
                format_group(child,depth+1)
                child.tail = '\n' + '  '*(depth+1)
            element[-1].tail = '\n' + '  '*depth

    format_group(root)
    Path(__file__).with_name('replica.svg').write_bytes(ET.tostring(root,encoding='utf-8',xml_declaration=True))


if __name__=='__main__':
    main()
