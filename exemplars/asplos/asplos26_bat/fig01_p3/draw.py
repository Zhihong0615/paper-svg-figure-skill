"""Draw Figure 1 of Bat. All dimensions and hatch phases are in reference pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "navy": "#172c51",
    "user": "#9fc5e8", "item": "#b6d7a8", "instruction": "#f8c5c0",
    "attention": "#e7e6e6", "hatch": "#a5a5a5", "rule": "#c1c0c0",
    "profile_text": "#0070c0", "item_text": "#00b050", "instruction_text": "#c00000",
}
FONTS = {"family": "Liberation Sans", "title": 36.4, "label": 36.4, "body": 27.25}
LAYOUT = {"size": (1627, 921), "matrix_top": 72.25, "matrix_base": 505,
          "strip_y": 529.45, "strip_height": 46.7, "border": 2.25,
          "hatch_pitch": 9.09, "prompt_leading": 32.78,
          "boxes": [(170, 655.2, 629, 242.5), (820.9, 656.5, 406, 242.6),
                    (1246.2, 655.2, 294.5, 242.5)]}


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent, 'g', id=name)


def paint(key):
    return PALETTE.get(key, key)


def box(parent, x, y, w, h, fill, stroke='none', sw=LAYOUT['border'], **attrs):
    return node(parent, 'rect', x=x, y=y, width=w, height=h, fill=paint(fill),
                stroke=paint(stroke), stroke_width=sw, **attrs)


def path(parent, d, fill='none', stroke='none', sw=1, **attrs):
    return node(parent, 'path', d=d, fill=paint(fill), stroke=paint(stroke),
                stroke_width=sw, **attrs)


def label(parent, x, y, value, size='label', color='ink', bold=False, **attrs):
    el=node(parent, 'text', x=x, y=y, font_family=FONTS['family'],
            font_size=FONTS.get(size,size), font_weight='bold' if bold else 'normal',
            fill=paint(color), **attrs)
    el.text=value
    return el


def definitions(svg):
    defs=node(svg,'defs')
    # A repeated narrow colour band gives each diagonal rule a soft printed edge.
    for key, color, slope, phase in [('user','user',1,-3.8),('item','item',-1,-2.5),
                                     ('cache','hatch',-1,-2.45)]:
        half=LAYOUT['hatch_pitch']/2
        grad=node(defs,'linearGradient',id=key+'-stripes',gradientUnits='userSpaceOnUse',
                  spreadMethod='repeat', x1=phase, y1=0, x2=phase+half, y2=slope*half)
        for offset,stop in [(0,color),(.06,color),(.31,'paper'),(.69,'paper'),(.94,color),(1,color)]:
            node(grad,'stop',offset=offset,stop_color=paint(stop))
    for name,length,width in [('solid',18,17),('alternate',24,24)]:
        m=node(defs,'marker',id=name,markerUnits='userSpaceOnUse',markerWidth=length,
               markerHeight=width,refX=length,refY=width/2,orient='auto')
        path(m,f'M0 0 L{length} {width/2} L0 {width} L{length*.34} {width/2} Z','ink')


def stripes(key):
    return f'url(#{key}-stripes)'


def brace(parent, x, y, height, words):
    mid=y+height/2
    path(parent,f'M{x+14} {y} Q{x} {y+.5} {x} {y+2.4} V{mid-2.5} '
         f'Q{x} {mid} {x-13.4} {mid} Q{x} {mid} {x} {mid+2.5} V{y+height-2.4} '
         f'Q{x} {y+height-.5} {x+14} {y+height}',stroke='ink',sw=3.4)
    for tx,ty,word in words:
        label(parent,tx,ty,word,text_anchor='middle')


def matrix(panel, item):
    g=group(panel,'item-attention-mask' if item else 'user-attention-mask')
    x,r=(1099.7,1538.3) if item else (332.3,770.9)
    t,b=LAYOUT['matrix_top'],LAYOUT['matrix_base']
    path(g,f'M{x} {b} L{r} {t} V{b} Z','attention','rule',.8)
    if item:
        steps=[(x,b,1150.5,453),(1150.5,453,1201.3,402.4),(1243.4,363,1293.3,312.6)]
        path(g,f'M{x} {b} L1293.3 312.6 V{b} Z','paper','rule',1)
        grid='M1201.3 505 V402.4 L1243.4 363 V505 M1150.5 453 H1293.3 M1201.3 402.4 H1293.3'
    else:
        steps=[(x,b,523,316.9)]
        path(g,'M574.6 264.5 H625.7 V215 L668.4 178.5 H719.5 V315.5 H666.9 V505 H625.6 V314.6 H574.6 Z','paper','rule',.7)
        grid='M625.7 215 L668.4 178.5 L667.7 316 L625.7 315.4 V264 H719 M625.7 215 H719'
    for left,bottom,right,top in steps:
        path(g,f'M{left} {bottom} L{right} {top} V{bottom} Z',stripes('cache'),'hatch',1.4)
    path(g,grid,stroke='ink',sw=1.6,stroke_dasharray='6 4.7')
    box(g,x,t,r-x,b-t,'none','navy' if item else 'ink')
    label(panel,r+12,110.3,'x L',42)


def token_strip(panel, item):
    g=group(panel,('item' if item else 'user')+'-sequence')
    segments=([(1099.7,1150.5,stripes('item')),(1150.5,1201.2,stripes('item')),
               (1243.8,1295,stripes('item')),(1295,1486.5,'user'),(1486.5,1538.3,'instruction')]
              if item else [(332.3,523.5,stripes('user')),(523.5,574.3,'item'),
                            (574.3,625.2,'item'),(667.7,719.1,'item'),(719.1,770.9,'instruction')])
    for x,end,fill in segments:
        box(g,x,LAYOUT['strip_y'],end-x,LAYOUT['strip_height'],fill,'ink')
    x=1214 if item else 634
    for i in range(3):
        box(g,x+10.2*i,554.9 if item else 551.8,3,3,'ink')
    g=group(panel,('item' if item else 'user')+'-vertical-tokens')
    cells=([(72,123.6,'instruction'),(123.6,311,'user'),(311,361.5,stripes('item')),
            (402.2,453,stripes('item')),(453,503,stripes('item'))] if item else
           [(72,123.6,'instruction'),(123.6,174.2,'item'),(215,265.9,'item'),
            (265.9,316.3,'item'),(316.3,505,stripes('user'))])
    for y,end,fill in cells:
        box(g,(1023.5 if item else 256)+(0.4 if y in (215,402.2,453) else 0),y,
            47.1,end-y,fill,'navy' if item else 'ink')
    for i in range(3):
        box(g,1046.7 if item else 277.6,(370 if item else 182.5)+10.2*i,2.9,3,'ink')


def panel(svg,item):
    g=group(svg,'item-as-prefix' if item else 'user-as-prefix')
    name='Item' if item else 'User'
    label(g,1110.4 if item else 337,48 if item else 47.5,name+'-as-prefix Attention','title',bold=True)
    matrix(g,item)
    token_strip(g,item)
    brace(g,996.2 if item else 230.5,111.3 if item else 114.2,166.8,
          [(877.5 if item else 111,205 if item else 206,'Recompute')])
    brace(g,996 if item else 232.3,324.5 if item else 327.4,166.8,
          [(905.6 if item else 141.4,407.5 if item else 406.8,name),
           (905.6 if item else 141.4,451.1 if item else 450.6,'KV Cache')])


PROFILE_LINES=[
    ('Female, 29, office worker. Frequently shops',[235,346,396,473,574,715]),
    ('for fashion, beauty products, and lifestyle',[235,283,398.5,498.6,630,692]),
    ('accessories. Interested in seasonal sales and',[235,395,525,553.5,670,741.8]),
    ('online-exclusive deals. The current search',[235,450.4,539.2,602.1,703.6]),
    ('query is "lightweight summer dress", initiated',[235,313.8,342.8,491.2,600,693.8]),
    ('via mobile app through the search bar.',[235,277.8,365.2,418.5,518.5,564,653.4])]
ITEM_LINES=['Sleeveless Floral Print','Dress','Casual Summer Wear','Short-Sleeve Linen Shirt',
            'Dress','Off-Shoulder Ruffle Dress']
INSTRUCTION_LINES=['Please determine','which products','the user is most','likely to click on.']


def prompts(svg):
    g=group(svg,'input-prompt')
    label(g,96,768,'Input',text_anchor='middle')
    label(g,96,811.5,'Prompt',text_anchor='middle')
    for (x,y,w,h),name,title,color in zip(LAYOUT['boxes'],['profile','items','task'],
             ['User Profile:','Candidate Items:','Instruction:'],
             ['profile_text','item_text','instruction_text']):
        block=group(g,name+'-prompt')
        box(block,x,y,w,h,'none','ink',3.4,stroke_dasharray='13.64 10.23')
        label(block,x+10.9,y+32.05,title,'body',color,True)
        lines={'profile':PROFILE_LINES,'items':ITEM_LINES,'task':INSTRUCTION_LINES}[name]
        for i,line in enumerate(lines):
            baseline=y+(64.45 if name=='items' else 64.9)+i*LAYOUT['prompt_leading']
            if name=='profile':
                words,starts=line
                row=label(block,starts[0],baseline,'','body',color)
                row.set('letter-spacing', str({1: .72, 3: .46}.get(i, .025)))
                for word,start in zip(words.split(),starts):
                    node(row,'tspan',x=start).text=word+' '
            else:
                label(block,872.8 if name=='items' else 1311.2,baseline,line,'body',color)
                if name=='items' and i in (0,2,3,5):
                    label(block,831.8,baseline,{0:'1.',2:'2.',3:'3.',5:'4.'}[i],'body',color)


def connectors(svg):
    g=group(svg,'prompt-to-token-arrows')
    for start,end in [((484.5,655.3),(427.4,575.5)),((1023.4,656.6),(579.4,573.3)),
                      ((1393.5,655.2),(744.8,576.1)),((484.5,655.3),(1390.8,576.2)),
                      ((1023.4,656.6),(1176.2,575.7)),((1393.5,655.2),(1512.5,575.6))]:
        alternate=end[0]>1000
        attrs={'stroke_dasharray':'18.2 13.7 4.5 13.7'} if alternate else {}
        path(g,f'M{start[0]} {start[1]} L{end[0]} {end[1]}',stroke='ink',sw=4.55 if alternate else 3.2,
             marker_end='url(#alternate)' if alternate else 'url(#solid)',**attrs)


def main():
    w,h=LAYOUT['size']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    node(svg,'title').text='The Mechanism of GR Inference with Bipartite Attention'
    definitions(svg)
    box(svg,0,0,w,h,'paper')
    for item in (False,True):
        panel(svg,item)
    prompts(svg)
    connectors(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'), encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
