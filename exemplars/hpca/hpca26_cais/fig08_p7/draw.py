"""Generate Figure 8 with editable SVG components. Coordinates are in reference pixels."""
from math import atan2, degrees, hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(ink='#000000', paper='#ffffff', panel='#deebf7', cell='#fff2cc',
               navy='#172c51', fold='#cdcdcd', green='#70ad47')
FONTS = {'serif': 'Liberation Serif', 'roman': 'Nimbus Roman'}
LAYOUT = dict(width=1093, height=655, divider=347.8,
              analysis=(159.35, 188.9, 429.33, 325.36),
              insertion=(455.71, 189.48, 687.52, 325.36),
              formation=(701.31, 189.48, 985.64, 324.78),
              synchronizer=(80.65, 401.83, 363.76, 590.79),
              gpu=(418.05, 401.77, 624.33, 633.18),
              switch=(691.72, 506.15, 976.13, 633.28))

# Optical adjustments for the original lettering: offsets in px, stretch, and face.
TYPE_LAYOUT = {
    ('compiler', '(a) Compiler', 0): (0.16, 0.08, 1.0034, 0.9760, 'roman'),
    ('cuda-document', 'CUDA', 0): (0.22, -0.07, 0.9762, 1.0180, 'serif'),
    ('cuda-document', 'Code', 0): (0.50, -0.07, 0.9802, 0.9960, 'roman'),
    ('ptx-document', 'PTX', 0): (0.00, 0.00, 0.9662, 1.0120, 'roman'),
    ('ptx-document', 'Code', 0): (0.08, 0.00, 0.9822, 0.9840, 'roman'),
    ('sass-document', 'SASS', 0): (0.32, 0.08, 1.0058, 0.9760, 'roman'),
    ('sass-document', 'Code', 0): (0.22, 0.07, 0.9802, 0.9780, 'roman'),
    ('cuda-compilation', 'CUDA Compilation', 0): (0.00, 0.00, 0.9780, 1.0000, 'roman'),
    ('cuda-compilation', 'Mergeable', 0): (1.18, 0.07, 0.9812, 0.9960, 'roman'),
    ('cuda-compilation', 'Request Analysis', 0): (1.18, -0.15, 0.9680, 0.9840, 'roman'),
    ('jit-compilation', 'JIT Compilation', 0): (-0.32, 0.07, 0.9732, 1.0060, 'roman'),
    ('jit-compilation', 'CAIS', 0): (1.00, 0.15, 0.9768, 0.9900, 'roman'),
    ('jit-compilation', 'Insertion', 0): (0.82, 0.10, 0.9600, 0.9860, 'roman'),
    ('jit-compilation', 'TB Group', 0): (0.40, 0.07, 0.9788, 0.9860, 'roman'),
    ('jit-compilation', 'Formation', 0): (1.10, 0.14, 0.9602, 0.9920, 'roman'),
    ('kernel-document', 'Kernel', 0): (-0.10, 0.23, 0.9878, 1.0160, 'roman'),
    ('kernel-document', 'Info', 0): (-0.10, 0.32, 0.9986, 1.0240, 'roman'),
    ('mergeable-request-analysis', 'Mergeable Req. Analysis', 0): (0.68, -0.14, 0.9740, 0.9940, 'roman'),
    ('mergeable-request-analysis', 'for CUDA Code', 0): (0.90, 0.10, 0.9774, 1.0280, 'roman'),
    ('mergeable-request-analysis', 'Addr = f(BlockIdx.x, BlockIdx.y)', 0): (0.60, -0.15, 1.0000, 0.9580, 'serif'),
    ('mergeable-request-analysis', 'Asm(“red [Addr], psum”)', 0): (0.64, -0.15, 1.0020, 0.9600, 'serif'),
    ('mergeable-request-analysis', 'Mergeable? Yes', 0): (0.34, -0.15, 0.9860, 0.9940, 'roman'),
    ('mergeable-request-analysis', 'Grouping? BlockIdx.x and y', 0): (0.30, 0.22, 0.9720, 0.9860, 'serif'),
    ('cais-insertion', 'CAIS Insertion', 0): (1.40, -0.23, 0.9650, 0.9860, 'roman'),
    ('cais-insertion', 'before Generating SASS', 0): (-0.22, 0.15, 0.9780, 1.0040, 'roman'),
    ('cais-insertion', 'red.global.add.f32', 0): (0.74, -0.30, 0.9780, 0.9880, 'roman'),
    ('cais-insertion', 'red.cais.global.add.f32', 0): (-0.68, -0.08, 0.9740, 0.9880, 'roman'),
    ('tb-group-formation', 'TB Group Formation', 0): (1.10, -0.15, 0.9792, 0.9960, 'roman'),
    ('tb-group-formation', 'in Kernel Info', 0): (0.82, -0.27, 0.9792, 1.0020, 'roman'),
    ('tb-group-formation', 'BlockIdx', 0): (-1.13, 0.50, 0.9810, 1.0080, 'roman'),
    ('tb-group-formation', 'GPU ID', 0): (-0.28, -0.07, 0.9822, 1.0140, 'roman'),
    ('tb-group-formation', 'Group ID', 0): (-0.89, -1.93, 0.9752, 0.9980, 'roman'),
    ('tb-group-formation', '0, 0', 0): (-1.25, -0.07, 0.9720, 0.9980, 'serif'),
    ('tb-group-formation', '0', 0): (-0.60, -0.30, 0.9200, 0.9560, 'roman'),
    ('tb-group-formation', '0', 1): (0.89, 0.50, 0.9280, 0.9680, 'roman'),
    ('tb-group-formation', '0, 0', 1): (-1.25, -0.77, 0.9740, 0.9880, 'serif'),
    ('tb-group-formation', '1', 0): (-0.62, 0.00, 1.0000, 0.9980, 'roman'),
    ('tb-group-formation', '0', 2): (0.89, 0.35, 0.9190, 0.9700, 'roman'),
    ('architecture', '(b) Architecture', 0): (0.56, -0.07, 0.9920, 0.9660, 'serif'),
    ('synchronizer', 'Synchronizer', 0): (1.70, -0.15, 0.9858, 1.0080, 'roman'),
    ('synchronizer', 'Group ID', 0): (0.52, -0.85, 0.9748, 1.0080, 'roman'),
    ('synchronizer', 'Status', 0): (-0.08, 1.37, 0.9798, 0.9820, 'roman'),
    ('synchronizer', 'MetaData', 0): (0.92, 0.30, 0.9728, 1.0020, 'roman'),
    ('synchronizer', '…', 0): (-2.26, 0.07, 0.9874, 0.8780, 'roman'),
    ('synchronizer', '…', 1): (3.02, -0.50, 0.9802, 0.9640, 'roman'),
    ('synchronizer', '…', 2): (1.72, -1.07, 0.9878, 0.9920, 'roman'),
    ('synchronizer', 'notify', 0): (0.31, -0.29, 0.9794, 0.9840, 'serif'),
    ('synchronizer', 'sync', 0): (1.02, -0.70, 0.9824, 1.0040, 'roman'),
    ('synchronizer', 'req', 0): (1.25, -0.85, 0.9860, 0.9960, 'roman'),
    ('synchronizer', 'resp', 0): (-0.50, -0.78, 0.9860, 0.9980, 'roman'),
    ('synchronizer', 'Warp/TB Sche.', 0): (-0.22, -0.15, 0.9710, 1.0220, 'serif'),
    ('synchronizer', 'Switch', 0): (-0.30, -0.07, 0.9930, 0.9940, 'roman'),
    ('gpu', 'GPU', 0): (0.22, 0.00, 0.9814, 1.0080, 'roman'),
    ('gpu', 'SM', 0): (-1.00, 0.00, 0.9738, 1.0040, 'roman'),
    ('gpu', 'Warp', 0): (0.78, 0.15, 0.9502, 0.9900, 'roman'),
    ('gpu', 'Sche.', 0): (0.70, 0.00, 0.9968, 0.9880, 'roman'),
    ('gpu', 'TB Sche.', 0): (0.01, 0.00, 0.9798, 1.0000, 'roman'),
    ('gpu', 'Sync', 0): (-0.07, -0.15, 1.0190, 0.9980, 'roman'),
    ('gpu', 'NoC', 0): (-6.0, 0.00, 0.9710, 1.0060, 'serif'),
    ('gpu', 'DRAM', 0): (0.23, 0.00, 0.9620, 1.0140, 'roman'),
    ('gpu', 'Hub', 0): (2.03, -0.37, 0.9730, 1.0060, 'roman'),
    ('switch', 'Switch', 0): (0.10, -0.14, 0.9916, 0.9980, 'roman'),
    ('switch', 'Group Sync Table', 0): (-0.68, 0.14, 0.9768, 0.9780, 'roman'),
    ('switch', 'Routing Table', 0): (0.30, -0.18, 0.9768, 1.0020, 'roman'),
    ('switch', 'Crossbar', 0): (-2.22, -1.01, 0.9750, 0.9860, 'roman'),
    ('switch', 'Port', 0): (-0.60, -0.29, 0.9800, 1.0160, 'serif'),
    ('group-sync-table', 'Group Sync Table', 0): (0.30, 0.00, 0.9768, 0.9880, 'roman'),
    ('group-sync-table', 'Group ID', 0): (0.30, -0.50, 0.9738, 1.0060, 'roman'),
    ('group-sync-table', 'Count', 0): (-2.08, 0.50, 0.9814, 0.9940, 'roman'),
    ('group-sync-table', '…', 0): (-2.32, -1.58, 0.9948, 0.9440, 'roman'),
    ('group-sync-table', '…', 1): (-3.76, 0.00, 0.9980, 0.8320, 'roman'),
}

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'):str(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent,'g', id=name)

def color(name):
    return PALETTE.get(name,name)

def box(g,x,y,r,b,fill='paper',width=3,radius=0):
    return node(g,'rect',x=x,y=y,width=round(r-x,3),height=round(b-y,3),rx=radius,
                fill=color(fill),stroke=color('ink'),stroke_width=width)

def path(g,d,fill='none',stroke='ink',width=3,**attrs):
    return node(g,'path',d=d,fill=color(fill),stroke=color(stroke),stroke_width=width,**attrs)

def line(g,x,y,u,v,width=3,dash=None):
    attrs={'stroke_dasharray':dash} if dash else {}
    return path(g,f'M{x} {y} L{u} {v}',width=width,**attrs)

def label(g,x,y,s,size=23,style='',anchor='middle'):
    content = s if isinstance(s, str) else ''.join(run[0] for run in s)
    occurrence = sum(''.join(t.itertext()) == content for t in g.findall('text'))
    dx, dy, sx, sy, face = TYPE_LAYOUT.get((g.get('id'), content, occurrence),
                                           (0, 0, 1, 1, 'serif'))
    item=node(g,'text',x=0,y=0,transform=f'translate({x+dx} {y+dy}) scale({sx} {sy})',text_anchor=anchor,font_size=size,font_family=FONTS[face],
              font_style='italic' if 'i' in style else 'normal',
              font_weight='bold' if 'b' in style else 'normal')
    if isinstance(s,str):
        item.text=s
    else:
        for content,weight,paint in s:
            node(item,'tspan',font_weight=weight,fill=color(paint)).text=content
    return item

def arrow(g,x,y,u,v,width=3,head=14):
    angle=degrees(atan2(v-y,u-x))
    length=hypot(u-x,v-y)
    a=node(g,'g',transform=f'translate({x} {y}) rotate({angle})')
    line(a,0,0,length-head*.52,0,width)
    path(a,f'M{length} 0 l{-head} {-head*.5} l{head*.38} {head*.5} l{-head*.38} {head*.5} Z','ink','none',0)

def bus(g,x,y,u,v,h=22,tip=8):
    length=hypot(u-x,v-y)
    a=node(g,'g',transform=f'translate({x} {y}) rotate({degrees(atan2(v-y,u-x))})')
    s=h/2
    pts=[(0,0),(tip,-s),(tip,-s/2),(length-tip,-s/2),(length-tip,-s),(length,0),
         (length-tip,s),(length-tip,s/2),(tip,s/2),(tip,s)]
    path(a,'M'+' L'.join(f'{a} {b}' for a,b in pts)+' Z','paper')

def sheet(g,x,y,r,b,fold=17,fill='paper'):
    path(g,f'M{x} {y} H{r} V{b-fold} L{r-fold} {b} H{x} Z',fill,'navy',1.78)
    path(g,f'M{r-fold} {b} l{fold*.22} {-fold*.8} L{r} {b-fold} Z','fold','navy',1.78)

def rows(g,x,baselines,strings,**kw):
    for y,s in zip(baselines,strings):
        label(g,x,y,s,**kw)

def table(g,xs,ys,contents,baselines):
    box(g,xs[0],ys[0],xs[-1],ys[-1],'cell')
    for x in xs[1:-1]:
        line(g,x,ys[0],x,ys[-1])
    for y in ys[1:-1]:
        line(g,xs[0],y,xs[-1],y)
    for row,y in zip(contents,baselines):
        for left,right,s in zip(xs,xs[1:],row):
            label(g,(left+right)/2,y,s)

def compiler(root):
    g=group(root,'compiler')
    label(g,26,49.7,'(a) Compiler',30,'b','start')
    for x,y,r,b,cx,by,words in [
        (54.32,68.95,161.09,132.18,105,93.7,['CUDA','Code']),
        (432.32,68.32,539.09,131.61,484,94.8,['PTX','Code']),
        (887.87,21.84,994.62,85.06,941,46.9,['SASS','Code']),
        (887.87,110.71,994.62,173.95,941,138.2,['Kernel','Info'])]:
        doc=group(g,words[0].lower()+'-document')
        sheet(doc,x,y,r,b)
        rows(doc,cx,[by,by+26.7],words)
    for x,y,u,v in [(161,100.4,192.3,100.1),(398,100,432,99.9),(539,99.8,574.8,100.9),
                    (830,100.8,887.9,53.4),(830,100.8,888,142.3)]:
        arrow(g,x,y,u,v)
    cuda=group(g,'cuda-compilation')
    box(cuda,193.25,51.08,397.78,148.87)
    box(cuda,199.35,88.12,390.57,141.61,'panel')
    label(cuda,297.4,76.2,'CUDA Compilation')
    rows(cuda,295.8,[106.6,133.6],['Mergeable','Request Analysis'],style='bi')
    jit=group(g,'jit-compilation')
    box(jit,575.5,51.7,829.5,149.4)
    label(jit,702,74.4,'JIT Compilation')
    for x,r,cx,words in [(583.9,698.3,640.7,['CAIS','Insertion']),(706.8,821.2,764.6,['TB Group','Formation'])]:
        box(jit,x,89.33 if x<700 else 89.89,r,142.73,'panel')
        rows(jit,cx,[110.7,137.5],words,style='bi')
    line(cuda,193.25,148.87,199.35,141.61)
    line(cuda,397.78,148.87,390.57,141.61)
    for coords in [(159.5,188.9,199.2,142),(429.4,188.9,391,142),(455.6,189.3,584,143),
                   (687.6,189.3,697.8,143.4),(701.4,189.3,706.8,143.4),
                   (985.6,189.3,821.2,143.4)]:
        line(g,*coords,1.8,'7.4 5.7')
    kernel=g.find("./g[@id='kernel-document']")
    g.remove(kernel)
    g.append(kernel)
    a=group(g,'mergeable-request-analysis')
    box(a,*LAYOUT['analysis'],'panel')
    label(a,294,210,'Mergeable Req. Analysis',23,'bi')
    label(a,289,233.1,'for CUDA Code',23,'i')
    sheet(a,166.4,240.08,422.17,281.36,8,'cell')
    label(a,169.5,257.2,'Addr = f(BlockIdx.x, BlockIdx.y)',18.6,anchor='start')
    label(a,169.5,276.3,[('Asm(“','normal','ink'),('red [Addr], psum','bold','ink'),('”)','normal','ink')],18.6,anchor='start')
    for y,s,b in [(300,'Mergeable? ','Yes'),(318.8,'Grouping? ','BlockIdx.x and y')]:
        label(a,161.8,y,[(s,'normal','ink'),(b,'bold','ink')],anchor='start')
    ins=group(g,'cais-insertion')
    box(ins,*LAYOUT['insertion'],'panel')
    label(ins,568,213,'CAIS Insertion',23,'bi')
    label(ins,572,233.6,'before Generating SASS',23,'i')
    sheet(ins,462.76,246.05,678.07,271.83,4.4,'cell')
    label(ins,569.5,265.5,'red.global.add.f32')
    path(ins,'M568 276 H576 V282.7 H580 L572 290.8 L564.3 282.7 H568 Z','#e2f0d9','ink',1)
    sheet(ins,463.33,293.15,678.68,318.8,4.5,'cell')
    label(ins,571.8,311.8,[('red.','normal','ink'),('cais','bold','green'),('.global.add.f32','normal','ink')])
    tb=group(g,'tb-group-formation')
    box(tb,*LAYOUT['formation'],'panel')
    label(tb,844,211.8,'TB Group Formation',23,'bi')
    label(tb,844,234,'in Kernel Info',23,'i')
    table(tb,[709.01,803.81,887.27,980.28],[243.11,268.17,293.21,318.71],
          [['BlockIdx','GPU ID','Group ID'],['0, 0','0','0'],['0, 0','1','0']],[262.5,287.9,313.7])
    path(g,'M995 53.13 H1017.05 V367.89 H521 V390.6',width=3.8)
    line(g,995,142,1017,142,3.8)
    arrow(g,521,368,521,401.7,3.8,17)

def architecture(root):
    g=group(root,'architecture')
    rule = line(g,20.7,LAYOUT['divider'],1073.3,LAYOUT['divider'],3.7,'14.93 11.13')
    rule.set('stroke-dashoffset','5.7')
    label(g,19.2,382.6,'(b) Architecture',30,'b','start')
    sync=group(g,'synchronizer')
    box(sync,*LAYOUT['synchronizer'],'panel',radius=15)
    label(sync,218.5,428.4,'Synchronizer',23,'bi')
    table(sync,[89.53,184.32,260.07,356.57],[445.87,471.5,496.64],
          [['Group ID','Status','MetaData'],['…','…','…']],[465.4,487])
    ports=[(87.18,144.8,'notify'),(150.96,208.81,'sync'),(235.61,292.7,'req'),(299.46,357.24,'resp')]
    for x,r,s in ports:
        box(sync,x,540.13,r,569.97 if x<220 else 569.39,'cell')
        label(sync,(x+r)/2,560.1,s)
    for coords in [(116.4,498,116.4,539.9),(179.6,540,179.6,496.8),(328.1,540,328.1,496.8),
                   (209,555.1,235,555.1),(117.5,569.5,117.5,606.9),(179.6,605.8,179.6,570.7),
                   (266.6,569.8,266.6,606.9),(328.7,606.1,328.7,570.6)]:
        arrow(sync,*coords)
    label(sync,154,626.4,'Warp/TB Sche.')
    label(sync,300.6,626.7,'Switch')
    gpu=group(g,'gpu')
    box(gpu,*LAYOUT['gpu'],radius=9)
    label(gpu,509.7,425.2,'GPU')
    box(gpu,425.17,432.18,514.07,518.09,radius=7)
    label(gpu,469.5,453.9,'SM')
    box(gpu,431.32,462,507.49,511.5,radius=4)
    rows(gpu,471,[480.5,507.4],['Warp','Sche.'])
    for x,y,r,b,s,base,fill in [(530.29,432.18,615.39,467.36,'TB Sche.',456.8,'paper'),
            (530.81,483.53,615.97,518.64,'Sync',507,'panel'),(423.46,534.17,616,569.34,'NoC',560,'paper'),
            (421.72,589.65,518.22,624.82,'DRAM',615,'paper'),(530.75,589.06,620.58,624.23,'Hub',614,'paper')]:
        box(gpu,x,y,r,b,fill,radius=3)
        label(gpu,(x+r)/2,base,s,style='bi' if s=='Sync' else '')
    for coords in [(508.8,452,535.4,452),(574.9,463.1,574.9,487.8),(471.9,515.1,471.9,540.4),
                   (574.9,515,574.9,540.5),(471.9,566.8,471.9,592.1),(574.9,566.8,574.9,592.1)]:
        bus(gpu,*coords,h=19.6,tip=9.7)
    line(g,530.5,483.2,357.8,402,1.8,'7.2 5.8')
    line(g,530.5,517.6,357.8,590.8,1.8,'7.2 5.8')
    sw=group(g,'switch')
    box(sw,*LAYOUT['switch'],radius=10)
    label(sw,833.2,530.3,'Switch')
    for y,b,s,style,fill in [(540.81,569.91,'Group Sync Table','bi','panel'),
                               (569.91,599.18,'Routing Table','','paper'),(599.18,627.68,'Crossbar','','paper')]:
        box(sw,798.6,y,965.7,b,fill,radius=3)
        label(sw,882.1,y+20.7,s,style=style)
    box(sw,696.51,590.83,771.56,626,radius=3)
    label(sw,734.5,613.9,'Port')
    bus(sw,618.5,608.6,696.7,608.6,h=36,tip=17)
    bus(sw,767.8,609.8,803.4,609.8,h=20,tip=10)
    line(sw,798.8,540.7,723.5,491.8,1.8,'7.2 5.7')
    line(sw,966,540.7,929,491.8,1.8,'7.2 5.7')
    gst=group(g,'group-sync-table')
    box(gst,723.37,402.41,929,492.36,'panel',radius=7)
    label(gst,826.2,424.5,'Group Sync Table',23,'bi')
    table(gst,[732.24,827.07,920.11],[432.17,457.53,482.88],[['Group ID','Count'],['…','…']],[451.4,475])

def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    node(root,'title').text='Compiler and Architecture Support for TB Coordination'
    node(root,'rect',width=w,height=h,fill=PALETTE['paper'])
    compiler(root)
    architecture(root)
    ET.indent(root)
    # Indentation inside a mixed-content text run changes its rendered spaces.
    for t in root.iter('text'):
        if len(t):
            t.text=None
            for span in t:
                span.tail=None
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
