"""Draw Figure 1, the memory-efficient KLSS datapath. Coordinates are in pixels."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#FFFFFF', 'ink': '#000000', 'ct': '#FBE3D6',
    'chunk': '#CAEDFB', 'panel': '#E8E8E8', 'tag': '#F2F2F2',
    'arrow': '#D1D1D1', 'outline': '#042433', 'active': '#990000',
    'prefetch': '#D76ECC', 'first': '#3B7D22', 'fusion': '#C04E15',
}
FONTS = {'sans': 'Inter', 'math': 'Liberation Serif', 'unit': 'DejaVu Sans'}
LAYOUT = {
    'width': 1081, 'height': 1650, 'stroke': 2.55, 'radius': 6.6,
    'block_height': 42.8, 'limb_width': 109.3, 'digit_width': 151.3,
    'ct_width': 423.5, 'lanes': (207.1, 409.6, 717.1),
    'pipeline_rows': (138.3, 214.6, 291.3, 368.3),
    'chunk_rows': ((489.0,484.5), (599.0,594.5), (725.2,730.1)),
    'recovery_lanes': (175.2,341.8,671.5),
}
TEXT_WIDTHS = {
    'Input Ct polynomial': 216.4, 'Output Ct polynomials': 247.5,
    'digit 0': 56, 'digit 1': 55, 'digit': 40.7,
    'one chunk at a time for Inner Product': 402,
    'prefetch second chunk': 251.2, 'first chunk': 116.6, 'output': 73.4,
    'Extended': 102.1, 'first': 43.7, 'Extended one-by-on limb to': 298,
    'fuse ModDown for subtract': 296.6, 'Extended one-by-one limb to': 313,
    'fuse limb recovery for subtract': 334.6, 'BConv': 71, 'NTT': 42,
    'iNTT': 48, 'Decomposition': 191.3, ('iNTT',24.1): 56,
    ('BConv',24.1): 81.7, ('NTT',24.1): 48.5, 'KeyInnerProd': 168.4,
    'Limb Recovery': 184.5, 'ModDown': 125.6,
}
STAGES = (
    ('Decomposition', 89.5,216), ('iNTT',178.4,81), ('BConv',255.8,107),
    ('NTT',330.1,73.4), ('KeyInnerProd',645.5,195.4),
    ('Limb Recovery',1009.4,209.8), ('ModDown',1285.4,152),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def rect(g, x, y, w, h, color, radius=0, outline=False):
    return element(g, 'rect', x=x,y=y,width=w,height=h,rx=radius,fill=PALETTE[color],
                   stroke=PALETTE['ink'] if outline else 'none', stroke_width=LAYOUT['stroke'])


def text(g, x, y, label, size=21.2, color='ink', anchor='middle', math_font=False):
    t = element(g,'text',x=x,y=y,font_family=FONTS['math' if math_font else 'sans'],
                font_size=size,font_weight='bold',fill=PALETTE[color],text_anchor=anchor)
    if math_font:
        t.set('font-style','italic')
    # Measured advance widths preserve alignment when substituting installed fonts.
    width = TEXT_WIDTHS.get((label, size), TEXT_WIDTHS.get(label))
    if width:
        t.set('textLength', str(width))
        t.set('lengthAdjust', 'spacingAndGlyphs')
    t.text = label
    return t


def path(g, d, fill='none', stroke='ink', sw=None):
    return element(g,'path',d=d,fill=PALETTE.get(fill,fill),stroke=PALETTE.get(stroke,stroke),
                   stroke_width=sw or LAYOUT['stroke'])


def arrow(g, x1, y1, x2, y2):
    angle = math.atan2(y2-y1,x2-x1)
    ux,uy = math.cos(angle),math.sin(angle)
    bx,by = x2-10.4*ux,y2-10.4*uy
    path(g,f'M{x1} {y1} L{bx} {by}')
    path(g,f'M{x2} {y2} L{bx-5.2*uy} {by+5.2*ux} L{bx+5.2*uy} {by-5.2*ux} Z','ink','none')


def block(g, x, y, kind, offset=None):
    """A Ct or limb bundle with an optional offset rear card."""
    w = LAYOUT[{'full':'ct_width','digit':'digit_width','chunk':'limb_width'}[kind]]
    color = 'chunk' if kind=='chunk' else 'ct'
    h = LAYOUT['block_height']
    if offset:
        dx,dy = offset
        rect(g,x+dx,y+dy,w,h,color,LAYOUT['radius'],True)
    rect(g,x,y,w,h,color,LAYOUT['radius'],True)
    cx, base = x+w/2, y+27.6
    # Separate math and unit runs keep the italic variables and upright units editable.
    variable_x = {'full':-52, 'digit':-35, 'chunk':-37}[kind]
    variable = {'full':'ℓ', 'digit':'α', 'chunk':'α′'}[kind]
    text(g,cx+variable_x,base,variable,21.5,anchor='start',math_font=True)
    if kind=='full':
        addition=text(g,cx-36,base,'+ 1',21.5,anchor='start',math_font=True)
        addition.set('font-style','normal')
    units_x = {'full':0, 'digit':-18, 'chunk':-15.4}[kind]
    unit=text(g,cx+units_x,base,'limbs',18,anchor='start')
    unit.set('font-family',FONTS['unit'])
    unit.set('textLength','52.5')
    unit.set('lengthAdjust','spacingAndGlyphs')



def dots(g, x, y, dx=12.1, dy=0):
    for i in (-1,0,1):
        element(g,'circle',cx=x+i*dx,cy=y+i*dy,r=2.55)


def dashed(g,x,y,w,h,color):
    element(g,'rect',x=x,y=y,width=w,height=h,fill='none',stroke=PALETTE[color],
            stroke_width=3.8,stroke_dasharray='15.4 11.6')


def top_pipeline(svg):
    g=group(svg,'decomposition-and-transforms')
    text(g,484.5,36,'Input Ct polynomial')
    block(g,273.4,43.3,'full')
    for i,(x,start) in enumerate(zip(LAYOUT['lanes'],(335,427.5,628))):
        lane=group(g,f'digit-lane-{i+1}')
        arrow(lane,start,86.2,x,138.3)
        for j,y in enumerate(LAYOUT['pipeline_rows']):
            is_digit=j<2
            w=LAYOUT['digit_width' if is_digit else 'limb_width']
            block(lane,x-w/2,y,'digit' if is_digit else 'chunk')
            end=LAYOUT['pipeline_rows'][j+1] if j<3 else 444.2
            ax=x if j<3 or i!=2 else 720
            arrow(lane,ax,y+LAYOUT['block_height'],ax,end)
    text(g,137.8,132.1,'digit 0',19.3,anchor='start')
    text(g,339.0,132.1,'digit 1',19.3,anchor='start')
    text(g,722.2,132.1,'digit',19.3,anchor='start')
    text(g,768,132.1,'β',21,anchor='start',math_font=True)
    text(g,786.5,132.1,'− 1',20.7,anchor='start',math_font=True)
    for x,y in [(568,157.2),(569.6,233.4),(570.6,310.2),(570.6,387.2)]:
        dots(g,x,y)


def inner_product(svg):
    g=group(svg,'chunked-key-inner-product')
    rect(g,72.5,451,752,389.6,'panel',17.4)
    for i,(yl,yr) in enumerate(LAYOUT['chunk_rows']):
        row=group(g,f'chunk-row-{i+1}')
        block(row,146,yl,'chunk',(13,-8.5))
        block(row,662.9,yr,'chunk',(13,-8.5))
        dots(row,473.6,[506.2,616.3,744.3][i])
    for x in (205.7,720.7):
        dots(g,x,694.1,0,12.2)
    dots(g,473.2,702.8,8.8,6.2)
    dashed(g,140.9,466,651.7,77,'active')
    dashed(g,140.9,576.1,651.7,76.6,'prefetch')
    text(g,789.8,565.1,'one chunk at a time for Inner Product',21.2,'active','end')
    text(g,789.8,674.1,'prefetch second chunk',21.2,'prefetch','end')
    path(g,'M137.5 510.4 C129.6 510.4 123.4 519.5 123.4 531.5 V607.4 Q123.4 629.8 109.2 629.8 Q123.4 629.8 123.4 652 V727.4 C123.4 739.5 129.7 748.6 137.5 748.6')
    beta_tilde(g,94.6,637)
    path(g,'M168 782.2 C168 789.6 176.2 795.2 187.8 795.2 H449.7 C460.7 795.2 469.6 801 469.6 808.3 C469.6 801 478.6 795.2 489.5 795.2 H752 Q770 795.2 772 782.2')
    text(g,468.5,829.3,'β',21.3,math_font=True)
    path(g,'M423.4 841.7 H504.7 V866.4 H580.8 L464.1 891 L347.4 866.4 H423.4 Z','arrow')


def beta_tilde(g, x, baseline):
    text(g,x,baseline,'β',21.5,math_font=True)
    path(g,f'M{x-5.3} {baseline-16} c3.4 -4.3 7.3 3 11 -2',sw=1.2)


def recovery(svg):
    g=group(svg,'limb-recovery')
    path(g,'M189.9 944.1 Q190.3 934 206 933.8 H462.5 Q476.3 933.8 478.2 923.8 Q479.8 933.8 494.2 933.8 H750.3 Q766.4 934 766.4 944.1')
    beta_tilde(g,478.5,918)
    for i,x in enumerate(LAYOUT['recovery_lanes']):
        lane=group(g,f'recovery-lane-{i+1}')
        for y in (970,1062.7):
            block(lane,x,y,'chunk',(12.9,-8.5))
        for j,dx in enumerate((56.7,73.2)):
            arrow(lane,x+dx,1012.8,x+dx,1061.4-15.8*j)
            arrow(lane,x+dx,1105.4,x+dx,1153.8-15*j)
            text(lane,x+dx+11+6*j,1163.2-22*j-(i==1),'BConv',21.2,anchor='start')
        text(lane,x+(86,82,79)[i],1050 if i<2 else 1048,'iNTT',21.2,anchor='start')
    dots(g,559.7,985.3)
    dots(g,559.7,1077.3)
    dashed(g,161.5,951.3,148,76.8,'active')
    text(g,92.7,985,'first chunk',21.2,'active')
    text(g,92.7,1014,'output',21.2,'active')


def mod_down(svg):
    g=group(svg,'mod-down-and-subtraction')
    path(g,'M487 1249 L501 1246 L606 1316.5 L608.4 1312 L611.2 1326.1 L597.3 1329 L600.6 1324.6 Z','arrow','outline')
    block(g,145.2,1205.8,'digit',(23.2,-11.4))
    block(g,298.8,1206.3,'full',(22.7,-11.3))
    dashed(g,131.5,1181.6,188.5,74.4,'first')
    dashed(g,296.9,1182,448.2,74.4,'fusion')
    text(g,70,1217,'Extended',21.2,'first')
    text(g,70,1246.5,'first',21.2,'first')
    for y,label in [(1216,'Extended one-by-on limb to'),(1245,'fuse ModDown for subtract')]:
        text(g,753.5,y,label,21.2,'fusion','start')
    block(g,63.5,1345.7,'full',(21,-14.4))
    for x,end in [(224.1,1345),(243,1330)]:
        arrow(g,x,1249.2,x,end)
    text(g,150.4,1312.1,'BConv',21.2,anchor='start')
    text(g,247.5,1296.2,'BConv',21.2,anchor='start')
    dashed(g,60.9,1326.8,448.2,74.3,'fusion')
    text(g,198,1425.9,'Extended one-by-one limb to',21.2,'fusion')
    text(g,198,1454.4,'fuse limb recovery for subtract',21.2,'fusion')
    path(g,'M525 1353 H580.5 V1348.4 L590.2 1358 L580.5 1367.8 V1362.8 H525 Z','arrow','outline')
    element(g,'circle',cx=621.3,cy=1358.2,r=11.8,fill='none',stroke=PALETTE['ink'],stroke_width=3)
    path(g,'M609.7 1358.2 H633')
    for y in (1379.5,1496):
        path(g,f'M616.4 {y} h10 v27 h4.8 l-9.8 10 -9.8 -10 h4.8 Z','arrow','outline')
    for y in (1443.9,1560.5):
        block(g,389.6,y,'full',(20.8,-14.3))
    text(g,641.2,1522,'NTT',21.2,anchor='start')
    text(g,614.3,1625.2,'Output Ct polynomials')


def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    element(svg,'title').text='Memory-efficient KLSS datapath on FPGA'
    rect(svg,0,0,w,h,'paper')
    top_pipeline(svg)
    inner_product(svg)
    recovery(svg)
    mod_down(svg)
    labels=group(svg,'processing-stages')
    for label,y,width in STAGES:
        rect(labels,845.1,y,width,45.9,'tag')
        tag=text(labels,857.9,y+31.75,label,24.1,anchor='start')
        tag.set('font-weight','600')
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
