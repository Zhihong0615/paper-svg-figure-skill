"""Draw the MoE transformer diagram. All positions use reference-image pixels."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'white': '#FFFFFF', 'ink': '#000000', 'decoder': '#FAEFEE',
    'router_panel': '#EAF6F3', 'attention': '#D7ECF4', 'norm': '#ECB8B0',
    'expert_panel': '#FDEDE2', 'moe': '#DDECD4', 'expert': '#F8CAAC',
    'embedding': '#EDF5FA', 'sum': '#B8DED5', 'gate': '#E6FFFF',
    'topk': '#DEEBF7', 'routing': '#FDE3D2', 'concat': '#FFFFCD',
    'projection': '#E8EDEB', 'projection_mid': '#ECF0EE', 'projection_back': '#F7F8F8',
    'head': '#C5BDDF', 'head_mid': '#D2CCE6', 'head_back': '#E9E6F0',
    'shadow': '#4D4D4D',
}
FONTS = {'serif': 'Liberation Serif', 'math': 'Liberation Serif'}
LAYOUT = {
    'size': (840, 804), 'decoder': (22.7,205.45,382.35,652.55),
    'router': (427.45,22.3,817.25,417.25), 'attention': (427.45,435.45,817.25,781.75),
    'bank': (445.5,127.5,773.45,217.5), 'expert_centers': (491.62,584.27,728.06),
    'projection_centers': (492.9,612.15,731.45),
}
HEAVY, LIGHT = 4.05, 2.65


def elem(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return elem(parent, 'g', id=name)


def box(g, x, y, right, bottom, color, radius=0, outline='ink'):
    return elem(g,'rect',x=x,y=y,width=right-x,height=bottom-y,rx=radius,
                fill=PALETTE[color],stroke=PALETTE[outline],stroke_width=HEAVY,
                stroke_linejoin='round')


def line(g, points, width=LIGHT, dash=None):
    attr = {'stroke_dasharray':dash} if dash else {}
    return elem(g,'polyline',points=' '.join(f'{x},{y}' for x,y in points),
                fill='none',stroke=PALETTE['ink'],stroke_width=width,**attr)


def arrow(g, points, width=LIGHT, length=10.6, half=5.3):
    x,y = points[-1]
    dx,dy = x-points[-2][0],y-points[-2][1]
    d=hypot(dx,dy)
    u,v=dx/d,dy/d
    bx,by=x-length*u,y-length*v
    line(g,[*points[:-1],(bx+u,by+v)],width)
    elem(g,'polygon',points=f'{x},{y} {bx-v*half},{by+u*half} {bx+v*half},{by-u*half}')


def label(g, x, baseline, value, size=24.7, anchor='middle', italic=False):
    t=elem(g,'text',x=x,y=baseline,text_anchor=anchor,font_size=size,
           font_family=FONTS['math' if italic else 'serif'],
           font_style='italic' if italic else 'normal')
    t.text=value
    return t


def panel(g, bounds, color):
    x,y,r,b=bounds
    # Follow the frame counterclockwise so the dash phase wraps at each corner.
    elem(g,'path',d=f'M{x} {b} H{r} V{y} H{x} Z',fill=PALETTE[color],
         stroke=PALETTE['ink'],stroke_width=HEAVY,stroke_dasharray='16.04 12.04')


def decoder(root):
    g=group(root,'decoder-layer')
    panel(g,LAYOUT['decoder'],'decoder')
    label(g,30.65,182.0,'Decoder Layer',24.55,'start')
    # Two residual paths bypass the attention and expert sublayers.
    for low,high in [(630.6,438.8),(411,243.4)]:
        arrow(g,[(192,low),(355.8,low),(355.8,high),(211.7,high)],HEAVY,12.3,6.15)
    for x,y0,y1 in [(189.8,742,713.5),(192.1,668.5,587.5),(192.1,417.8,395.4),
                     (192.1,222.2,136.8),(192.1,91.8,62.4)]:
        x0=189.8 if y0==668.5 else x
        arrow(g,[(x0,y0),(x,y1)],HEAVY,12.3,6.15)
    for y0,y1 in [(542.6,528),(473.4,459),(350.2,329.2),(274.3,262.2)]:
        line(g,[(192.1,y0),(192.1,y1)],HEAVY)
    for cy in [438.8,241.9]:
        elem(g,'circle',cx=192.3,cy=cy,r=20.05,fill='white',stroke='black',stroke_width=HEAVY)
        line(g,[(182.8,cy),(201.9,cy)],2.1)
        line(g,[(192.3,cy-9.5),(192.3,cy+9.5)],2.1)
    for name,coords,text,y,size,color,rad in [
        ('input',(92.12,742.2,286.91,776.4),'Input',770.0,28.15,'white',0),
        ('embedding',(61.94,668.33,317.29,713.53),'Embedding',701.075,28,'embedding',5.5),
        ('attention-block',(64.47,473.33,319.62,528),'Attention',511.025,28,'attention',7),
        ('moe-block',(64.47,274.33,319.62,329.2),'MoE FFN',312.025,28.15,'moe',7),
    ]:
        node=group(g,name)
        box(node,*coords,color,rad)
        label(node,(coords[0]+coords[2])/2,y,text,size)
    for i,(y,baseline,right) in enumerate([(91.8,123.075,266.88),(350.13,382.05,266.65),(542.6,574.25,266.65)]):
        node=group(g,f'norm-{i+1}')
        box(node,117.23,y,right,y+45.2,'norm',5.5)
        label(node,192.1,baseline,'Norm')
    label(g,191.5,50.125,'Output',28.3)
    links=group(root,'detail-leaders')
    for a,b in [((318.1,277.8),(427.45,22.3)),((319.5,325),(427.45,417.25)),
                ((318.5,474.9),(427.45,433.8)),((318.65,527.1),(425.3,782))]:
        line(links,[a,b],HEAVY,'12.3 4.1')


def mixture(root):
    g=group(root,'moe-detail')
    panel(g,LAYOUT['router'],'router_panel')
    bank=group(g,'expert-bank')
    panel(bank,LAYOUT['bank'],'expert_panel')
    label(bank,436.4,108.1,'Experts',24.55,'start')
    centers=LAYOUT['expert_centers']
    for y in [119.5,210.45]:
        line(bank,[(centers[0],y),(centers[-1],y)])
    for cx,sub in zip(centers,['1','2','n']):
        node=group(bank,f'expert-{sub}')
        line(node,[(cx,119),(cx,136)])
        arrow(node,[(cx,211.7),(cx,195.6)])
        box(node,cx-37.55,135.73,cx+37.55,195.87,'expert',10)
        label(node,cx-5.2,159.65,'E',24.55,italic=True)
        label(node,cx+6.5,164.85,sub,17.4,italic=sub=='n')
        label(node,cx,189.85,'FFN')
    for x in (643.75,654.6,665.1):
        elem(bank,'circle',cx=x,cy=174.2,r=2.28)
    router=group(g,'router-flow')
    cx=621.7
    for y0,y1 in [(410.1,379.5),(345,317.4),(284.7,262.3),(119.5,98.4),(58.4,32.1)]:
        arrow(router,[(cx,y0),(cx,y1)])
    line(router,[(cx,228.6),(cx,210.4)])
    arrow(router,[(693.5,245.6),(791.65,245.6),(791.65,78.35),(698.4,78.35)])
    for x,y,r,b,txt,base,color in [
        (553,344.83,690.18,379.46,'Gate',371.05,'gate'),
        (549.85,284.27,693.35,317.6,'Top-K',310.1,'topk'),
        (549.85,228.33,693.35,262.33,'Routing',254.075,'routing'),
        (519.06,58.27,698.41,98.13,'Weighted Sum',87.075,'sum')]:
        box(router,x,y,r,b,color,6)
        label(router,(x+r)/2,base,txt)
    for x,y,s in [(628.5,405,'Input'),(631.6,339.075,'Scores'),
                  (709.55,273,'Activate'),(633.1,47.075,'Output')]:
        label(router,x,y,s,24.55,'start')


def attention(root):
    g=group(root,'multi-head-attention')
    panel(g,LAYOUT['attention'],'attention')
    centers=LAYOUT['projection_centers']
    line(g,[(centers[0],743.85),(centers[-1],743.85)])
    line(g,[(612.15,761.6),(612.15,744)])
    label(g,620.5,769,'Input',24.55,'start')
    for i,cx in enumerate(centers):
        node=group(g,f'projection-stack-{i+1}')
        arrow(node,[(cx,744.8),(cx,720.2)])
        line(node,[(cx+1,744.2),(cx+15.6,724.6)],1.8)
        line(node,[(cx+1,744.2),(cx+13.2,720.1)],2.1)
        for dx,top,fill,edge in [(29.8,666.9,'projection_back','ink'),
                                (14,675.6,'projection_mid','shadow'),(0,686.3,'projection','ink')]:
            box(node,cx-48.8+dx,top,cx+48.9+dx,top+33.9,fill,5.5,edge)
        label(node,cx,711.025,'Projection',21.05)
        head_x=[502.95,618.65,714.5][i]
        arrow(node,[(head_x,689.5),(head_x,648.8)])
        for shift,base in [(10,677.3),(19.6,666.6)]:
            line(node,[(head_x+shift,base),(head_x+shift,646.5)],3.1)
    for dx in [0,13,26]:
        arrow(g,[(618.25+dx,571.9),(618.25+dx,555.35)])
    heads=group(g,'attention-heads')
    for x,y,height,fill,edge in [(519.38,571.89,62.8,'head_back','ink'),(503.2,582.1,63.1,'head_mid','shadow'),
                          (489.5,593.87,56.96,'head','ink')]:
        box(heads,x,y,x+256.65,y+height,fill,10,edge)
    label(heads,617.85,617.075,'Scaled Dot-Product')
    label(heads,617.6,640.1,'Attention')
    elem(heads,'path',d='M736 644 Q744 649 752 639 L775 611 Q781 603 776 597 M761 627.5 H789',
         fill='none',stroke='black',stroke_width=2.5)
    label(heads,792,635,'h',19,'start',True)
    for y0,y1 in [(525.6,505.6),(474.3,448.8)]:
        arrow(g,[(618.1,y0),(618.1,y1)])
    box(g,563.35,525.46,672.23,555.24,'concat',5)
    label(g,617.8,547,'Concat',21.05)
    box(g,568.83,474.2,666.76,505.67,'projection',5)
    label(g,617.7,496.025,'Projection',21.05)
    label(g,628.15,463.9,'Output',24.55,'start')


def main():
    w,h=LAYOUT['size']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                    viewBox=f'0 0 {w} {h}')
    elem(root,'title').text='Model structure of MoE transformer'
    elem(root,'rect',width=w,height=h,fill=PALETTE['white'])
    decoder(root)
    mixture(root)
    attention(root)
    ET.indent(root,space='  ')
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
