"""Generate the editable GraphLeap architecture illustration, in target-pixel units."""
from pathlib import Path
from math import hypot, sin
from random import Random
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "board": "#d9e7fb", "board_edge": "#6b8ebe",
    "hbm": "#d5e7d4", "green": "#81b366", "weights": "#8fc872", "weight_edge": "#78a65d",
    "buffers": "#e1d5e7", "buffer_edge": "#9573a6", "bank": "#cca2be", "bank_edge": "#b4739d",
    "compute": "#ffe6cc", "compute_edge": "#d69a00", "engine": "#ffcd9e", "module": "#ffb46f",
    "module_edge": "#d99761", "cell": "#cc7543", "cell_edge": "#192834", "wire": "#3d5f7e",
    "photo_bg": "#e2e2e2",
}
FONTS = {"sans": "Liberation Sans", "math": "DejaVu Math TeX Gyre", "serif": "Liberation Serif"}
LAYOUT = {"canvas": (1896, 1347), "board": (21.7,21.1,1852.4,1304.3),
          "hbm": (78.4,153.65,548.1,1133.9), "buffers": (683.25,153.65,529.4,1133.9),
          "compute": (1269.45,153.65,548.1,1133.9), "portrait": (185,301,344,368),
          "input_bank": (874.2,291.95), "output_bank": (877.05,634.15),
          "aggregation": (754.35,1047.65), "mlp": (993.4,1047.65)}

def color(v):
    return PALETTE.get(v, v)

def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name, **attrs):
    return el(parent,'g',id=name,**attrs)

def box(p,x,y,w,h,fill,stroke='none',sw=1.8,r=0):
    return el(p,'rect',x=x,y=y,width=w,height=h,rx=r,fill=color(fill),stroke=color(stroke),stroke_width=sw)

def path(p,d,fill,**attrs):
    return el(p,'path',d=d,fill=color(fill),**attrs)

def ellipse(p,x,y,rx,ry,fill,**attrs):
    return el(p,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=color(fill),**attrs)

def line(p,x,y,u,v,stroke,sw):
    el(p,'line',x1=x,y1=y,x2=u,y2=v,stroke=color(stroke),stroke_width=sw)

def label(p,x,y,s,size,anchor='middle',font='sans',**attrs):
    t=el(p,'text',x=x,y=y,font_family=FONTS[font],font_size=size,text_anchor=anchor,**attrs)
    t.text=s
    return t

def math_letters(s):
    """Select the mathematical italic glyphs in the OpenType math face."""
    chars=[]
    for c in s:
        if c=='h': chars.append('ℎ')
        elif 'A'<=c<='Z': chars.append(chr(0x1D434+ord(c)-ord('A')))
        elif 'a'<=c<='z': chars.append(chr(0x1D44E+ord(c)-ord('a')))
        else: chars.append(c)
    return ''.join(chars)

def math(p,x,y,s,size,**attrs):
    return label(p,x,y,math_letters(s),size,font='math',**attrs)

def arrow(p,x,y,u,v,width=3.8,head=23,both=True,stroke='ink',notch=.23):
    """Draw a dimension or dataflow arrow with aligned, scalable heads."""
    length=hypot(u-x,v-y)
    dx,dy=(u-x)/length,(v-y)/length
    ends=[(u,v,dx,dy)]
    if both:
        ends.append((x,y,-dx,-dy))
    inset=head*(1-notch)
    line(p,x+dx*inset*both,y+dy*inset*both,u-dx*inset,v-dy*inset,stroke,width)
    for a,b,c,d in ends:
        coords=[(a,b),(a-head*c-head*.52*d,b-head*d+head*.52*c),
                (a-inset*c,b-inset*d),(a-head*c+head*.52*d,b-head*d-head*.52*c)]
        el(p,'polygon',points=' '.join(f'{i:.3f},{j:.3f}' for i,j in coords),fill=color(stroke))

def grid(p,xs,ys,w,h,fill,stroke,sw=1.8):
    for y in ys:
        for x in xs:
            box(p,x,y,w,h,fill,stroke,sw)

def portrait(p,defs):
    """Layered vector portrait, modeled in local image coordinates."""
    x,y,w,h=LAYOUT['portrait']
    box(p,x-2.7,y-2.9,w+5.4,h+5.8,'photo_bg','green',5.6)
    clip=el(defs,'clipPath',id='photo-clip')
    box(clip,0,0,w,h,'paper')
    dog=group(p,'retriever',transform=f'translate({x} {y})',clip_path='url(#photo-clip)')
    def gradient(name,stops,radial=False,**attrs):
        g=el(defs,'radialGradient' if radial else 'linearGradient',id=name,**attrs)
        for offset,c in stops:
            el(g,'stop',offset=offset,stop_color=c)
        return f'url(#{name})'
    fur=gradient('coat',[(0,'#a8a5a1'),(.23,'#b5aba0'),(.46,'#a3998d'),(.72,'#817464'),(1,'#615242')],
                 x1='35%',y1='0%',x2='63%',y2='100%')
    cheek=gradient('cheek',[(0,'#9a9186'),(.4,'#a69c90'),(.75,'#716659'),(1,'#483c31')],
                   x1='65%',y1='26%',x2='27%',y2='94%')
    muzzle=gradient('muzzle',[(0,'#b4aba1'),(.32,'#a09992'),(.58,'#918d8a'),(.84,'#7d7873'),(1,'#524942')],
                    x1='55%',y1='0%',x2='79%',y2='100%')
    ear=gradient('ear',[(0,'#705f47'),(.23,'#ad9879'),(.43,'#78624a'),(.68,'#756550'),(1,'#a29783')],
                 x1='0%',y1='30%',x2='100%',y2='65%')
    nose=gradient('nose',[(0,'#515058'),(.42,'#302f34'),(.76,'#242328'),(1,'#16151a')],
                  True,cx='34%',cy='21%',r='77%')
    neck=gradient('neck',[(0,'#b3aaa2'),(.25,'#c4bbb3'),(.45,'#a89b8b'),(.73,'#615240'),(1,'#a89d8c')])
    for name,deviation in [('soft',2.2),('shadow',5.5)]:
        f=el(defs,'filter',id=name,x='-25%',y='-25%',width='150%',height='150%')
        el(f,'feGaussianBlur',stdDeviation=deviation)
    def form(d,fill,blur=None):
        return path(dog,d,fill,**({'filter':f'url(#{blur})'} if blur else {}))
    form('M70 380 Q78 336 69 303 L143 235 320 164 365 201 360 375Z',neck,'soft')
    silhouette='M28 178 Q35 155 63 143 Q78 132 78 110 Q82 86 99 65 Q106 34 131 28 Q157 12 185 16 Q220 12 237 12 Q254 11 268 26 Q318 32 347 71 L354 307 Q327 341 301 347 Q263 377 210 356 Q177 352 156 331 Q106 351 78 313 Q42 302 35 283 Q17 249 28 178Z'
    form(silhouette,fur,'soft')
    form('M184 123 Q240 106 278 123 Q293 120 312 99 Q304 143 286 174 Q267 218 266 257 Q267 320 232 350 Q203 361 179 334 Q211 308 194 257 Q179 190 184 123Z',cheek,'shadow')
    form('M296 176 Q307 138 329 124 Q344 111 357 120 L362 366 Q321 343 301 316 Q270 277 278 237 Q280 202 296 176Z',ear,'soft')
    form('M288 214 Q279 248 281 272 Q276 317 250 343 Q231 363 195 355 Q228 331 236 298 Q243 249 261 228Z','#44382c','shadow')
    form('M35 173 Q66 143 77 133 Q98 114 132 117 Q160 117 179 161 Q205 203 213 261 Q229 305 210 328 Q191 345 161 324 Q124 307 105 313 Q72 322 47 298 Q13 276 29 223Z',muzzle,'soft')
    form('M170 320 Q193 315 211 309 Q220 323 202 335 Q183 343 170 329Z','#211c19','soft')
    form('M26 201 Q64 180 109 201 Q99 234 114 299 Q84 316 42 290 Q14 282 26 201Z','#464549','shadow')
    form('M28 207 Q22 188 30 171 Q38 156 59 153 Q83 150 105 160 Q121 170 129 188 Q133 203 119 214 Q91 222 79 233 Q65 225 50 222 Q35 224 28 207Z',nose,'soft')
    form('M67 201 Q63 182 80 181 Q96 182 96 194 Q103 203 88 211 Q69 212 67 201Z','#100f15','soft')
    form('M29 202 Q27 191 37 189 Q45 199 39 207Z','#141318','soft')
    form('M43 283 Q70 271 78 281 Q90 294 96 296 Q68 295 50 290Z','#252226','soft')
    for d,c in [('M78 116 Q85 76 104 72 Q119 66 124 85 Q117 99 99 108Z','#74685c'),
                ('M82 110 Q79 92 95 79 Q108 71 115 83 Q111 97 92 108Z','#262327'),
                ('M184 99 Q192 77 218 66 Q246 57 272 97 Q275 115 249 125 Q218 134 198 118Z','#817264'),
                ('M195 105 Q209 76 234 78 Q255 79 269 111 Q243 131 207 119Z','#262428'),
                ('M202 104 Q215 82 232 84 Q250 85 263 107 Q237 121 212 114Z','#0f1016')]:
        form(d,c,'soft')
    # Soft value modeling around the brow, nasal bridge, lips and ear folds.
    def glaze(cx,cy,rx,ry,tint,opacity):
        key='glaze-'+tint[1:]
        if defs.find(f".//*[@id='{key}']") is None:
            grad=el(defs,'radialGradient',id=key)
            el(grad,'stop',offset='0%',stop_color=tint)
            el(grad,'stop',offset='100%',stop_color=tint,stop_opacity=0)
        ellipse(dog,cx,cy,rx,ry,f'url(#{key})',opacity=opacity)
    for patch in [
        (201,43,81,30,'#746f70',.60),(151,75,34,59,'#a0988c',.9),
        (117,60,14,23,'#625b58',.45),(232,62,32,13,'#817466',.6),
        (254,79,22,14,'#d0c6b9',.8),(293,79,25,41,'#ccc7c3',.65),
        (217,76,19,9,'#42342e',.8),(217,70,13,6,'#bbaea0',.85),
        (202,83,16,10,'#bcb2a5',.7),(234,124,26,9,'#cec5bb',.65),
        (272,142,31,26,'#574331',.83),(244,156,27,28,'#b4aba3',.8),
        (197,176,17,56,'#6f6053',.85),(133,150,23,44,'#cac1b5',.7),
        (65,152,24,11,'#776e66',.83),(65,168,28,10,'#76737a',.7),
        (98,177,20,9,'#3d3a42',.8),(42,169,13,9,'#96949b',.6),
        (103,225,22,19,'#5c5a60',.8),(62,242,35,27,'#17171e',.85),
        (48,267,29,23,'#23232a',.9),(116,277,21,36,'#939396',.9),
        (86,303,28,13,'#878080',.72),(160,279,30,15,'#4f4942',.87),
        (124,313,32,13,'#5e5044',.8),(334,165,24,41,'#baa17f',.9),
        (310,212,16,49,'#503d2a',.75),(321,256,20,43,'#908372',.75),
        (338,320,16,44,'#b7aa97',.7),(294,329,26,32,'#c6b9a8',.8)]:
        glaze(*patch)
    for patch in [
        (161,207,21,63,'#6e645a',.55),(165,270,31,17,'#695d54',.54),
        (132,268,20,36,'#b4b1af',.8),(133,188,20,23,'#c7c0b6',.65),
        (300,310,17,55,'#75634f',.8),(246,248,25,67,'#4b382c',.54),
        (102,222,17,23,'#bcb7b2',.43),(84,303,15,13,'#b1a8a3',.76),
        (54,211,17,17,'#1c1b20',.77),(76,205,14,10,'#0a0a11',.7),
        (70,162,25,5,'#57565a',.56),(260,112,8,6,'#989087',.56),
        (128,61,11,20,'#867b70',.67),(208,33,50,13,'#9d9a97',.85)]:
        glaze(*patch)
    for d in [
        'M184 95 Q177 66 190 54 Q184 77 192 91Z',
        'M208 76 Q222 56 242 70 Q225 67 213 77Z',
        'M247 119 Q263 116 275 105 Q270 119 255 124Z',
        'M255 136 Q269 124 277 123 Q264 137 254 155Z',
        'M320 133 Q332 143 343 119 Q340 147 327 163Z',
        'M295 239 Q278 286 311 312 Q291 287 295 239Z']:
        form(d,'#776858','soft')
    # Low-frequency mottling lets the smooth portrait retain a fur-like surface.
    texture_clip=el(defs,'clipPath',id='coat-boundary')
    path(texture_clip,silhouette,'ink')
    texture=el(defs,'filter',id='fur-grain',x='0%',y='0%',width='100%',height='100%')
    el(texture,'feTurbulence',type='fractalNoise',baseFrequency='.13 .095',numOctaves=3,seed=17)
    el(texture,'feColorMatrix',type='saturate',values=0)
    el(dog,'rect',x=0,y=0,width=w,height=h,fill='#999999',filter='url(#fur-grain)',
       opacity=.17,clip_path='url(#coat-boundary)')
    for xx,yy in [(97,94),(227,99)]:
        ellipse(dog,xx,yy,7,8,'#111118')
        ellipse(dog,xx-1,yy-1,2.3,2.4,'#939399',filter='url(#soft)')
        ellipse(dog,xx-1.1,yy-1.5,1.05,1.0,'#bcbcc0')
    # Directional fine hair, sampled from analytic patches inside the coat.
    rng=Random(237)
    for cx,cy,rx,ry,dx,dy,count in [(167,47,45,21,3,-5,720),(146,104,29,48,2,-6,650),
            (167,228,35,65,3,7,800),(259,161,28,36,-3,8,550),(321,251,24,88,1,10,760),
            (81,254,47,36,1,5,540),(106,345,27,22,-1,7,250)]:
        for _ in range(count):
            a,b=rng.uniform(-1,1),rng.uniform(-1,1)
            if a*a+b*b>1: continue
            xx,yy=cx+a*rx,cy+b*ry
            length=rng.uniform(.45,1.5)
            path(dog,f'M{xx:.1f} {yy:.1f} q{dx*.3:.1f} {dy*.4:.1f} {(dx+2*sin(b*3))*length:.1f} {dy*length:.1f}',
                 'none',stroke=rng.choice(['#d4ccc2','#473d35']),stroke_width=.7,opacity=.055)
    for i in range(9):
        xx,yy=134+(i%3)*13,222+i*6
        path(dog,f'M{xx} {yy} q26 17 43 {38+i*2}','none',stroke='#c0b8b1',stroke_width=.9,opacity=.28)

def equation(p,x,y,parts,size,stretch=1):
    """Compose editable math using explicit offsets for sub/superscripts."""
    t=label(p,x,y,'',size,font='math')
    t.set('transform',f'translate({x} 0) scale({stretch} 1) translate({-x} 0)')
    offset=0
    for s,shift in parts:
        span=el(t,'tspan',dy=shift-offset,font_size=size if shift==0 else size*.65)
        span.text=math_letters(s)
        offset=shift

def memory(p,defs):
    label(p,102,222,'HBM',45.36,'start')
    label(p,357,279,'Input Image',37.8)
    portrait(p,defs)
    math(p,357,722.5,'I → H × W × C',34)
    label(p,352.5,795,'Layer Weights and Biases',34)
    weights=group(p,'weight-storage')
    grid(weights,[153.9,207.6,262.6,316.1,456.4],[816.8,874.95,933.05,991.35],
         46,48.7,'weights','weight_edge')
    for x,y,s in [(244,1094,'GraphConv:'),(247,1158,'FFN FC1 Weights:'),(250,1222,'FFN FC2 Weights:'),
                  (483,1094,'FFN FC1,'),(483,1126,'FC3:'),(487,1190,'FFN FC2:')]:
        label(p,x,y,s,24.55,text_decoration='underline')
    equation(p,250,1126,[('W',0),('agg',5),(' ∈ R',0),('2D/H×D',-9)],26,.89)
    for x,y,v,index,exp in [(250,1190,'W','1','D×4D'),(250,1253,'W','2','4D×D'),
                          (486,1158,'b','1','1×D'),(487,1222,'b','2','1×D/H')]:
        parts=[(v,0),(index,5)]
        if y==1158: parts += [(', b',0),('3',5)]
        equation(p,x,y,parts+[(' ∈ R',0),(exp,-10)],30,.85 if y==1158 else .905)

def feature_bank(p,name,x,y,title):
    g=group(p,name)
    label(g,x+(59 if name.startswith('output') else 64),y-(13 if name.startswith('output') else 15),title,37.8)
    for i in range(5): box(g,x,y+42.38*i,226.9,42.38,'bank','bank_edge')
    math(g,x-98,y+116,'N × H',42)
    label(g,x-98,y+163,'banks',37.8)
    arrow(g,x+264,y+211,x+265.8,y-5)
    math(g,x+292,y+121,'k',34)
    arrow(g,x-.8,y+235.4,x+226.2,y+235.4)
    math(g,x+113,y+271,'D/H',36)

def scratchpad(p,name,x,y,caption,width):
    g=group(p,name)
    center=x+(87 if name.startswith('aggregation') else 76)
    t=label(g,center,y-20,'',26.46)
    t.set('transform',f'translate({center} 0) scale(.91 1) translate({-center} 0)')
    el(t,'tspan').text=caption+' '
    el(t,'tspan',font_family=FONTS['math'],font_size=29).text=math_letters('(×H)')
    grid(g,[x+offset for offset in (0,38.2,77.8,116.1)],[y+j*42.5 for j in range(4)],33.0,35.5,'bank','bank_edge')
    arrow(g,x+158.8,y+1.8,x+158.8,y+171.5,1.9,17)
    arrow(g,x-6.8,y+180.7,x+158.8,y+180.7,1.9,17)
    math(g,x+75,y+205.8,width,29)
    tx,ty=x+184.8,y+88
    math(g,tx,ty,'D/H',29,transform=f'rotate(-90 {tx} {ty})')

def buffers(p):
    label(p,707,222,'Buffers',45.36,'start')
    feature_bank(p,'input-feature-banks',*LAYOUT['input_bank'],'Input Feature Banks')
    feature_bank(p,'output-feature-banks',*LAYOUT['output_bank'],'Output Feature Banks')
    label(p,931,971,'Scratchpad Buffers',37.8)
    scratchpad(p,'aggregation-scratchpad',*LAYOUT['aggregation'],'Aggregation','2D/H')
    scratchpad(p,'mlp-scratchpad',*LAYOUT['mlp'],'MLP','N')

def arrays(p):
    g=group(p,'systolic-array')
    t=label(g,1542,746,'MLP Systolic Arrays ',26.46)
    t.set('transform','translate(1542 0) scale(.89 1) translate(-1542 0)')
    el(t,'tspan',font_family=FONTS['math'],font_size=29).text=math_letters('×H')
    for row,y in enumerate([759.3,796.2,836.3,875.2]):
        for col,x in enumerate([1444.3,1496.1,1547.7,1598.6]):
            if row>=2 and col==0: x+=.5
            xx=x-20 if col==0 else x-21.5
            arrow(g,xx,y+11.1,x,y+11.8,2.6,10.2,False,'wire',0)
            if row<3:
                end=[796.2,836.3,875.2][row]
                arrow(g,x+14.9,y+24,x+14.9,end,2.6,10,False,'wire',0)
            box(g,x,y,29.6,24.6,'cell','cell_edge',2.45)
    equation(g,1669,830,[('p',0),('N',4),(' × p',0),('D',4)],18)
    g=group(p,'aggregator-mesh')
    label(g,1542,946,'Aggregator Mesh',26.46)
    grid(g,[1448,1498.6,1549.4,1600.2],[960.1,992.8,1028.6,1062.8],29,21.5,'cell','cell_edge',2.1)
    arrow(g,1435.2,960,1435.2,1086,2,9.2,True,'wire',0)
    arrow(g,1435.2,1095.1,1636.5,1093.6,2,9.2,True,'wire',0)
    equation(g,1420,1023,[('p',0),('N',3)],16)
    equation(g,1539,1108,[('p',0),('D',3)],16)

def compute(p):
    label(p,1293,222,'Compute Engines',45.36,'start')
    gce=group(p,'graph-construction-engine')
    box(gce,1326,266.7,434.8,113.4,'engine','module',1.8,13)
    label(gce,1538,313,'Graph Construction',34)
    label(gce,1542.8,354.8,'Engine (GCE)',34)
    fue=group(p,'feature-update-engine')
    box(fue,1326,399,434.8,855.1,'engine','module',1.8,26)
    label(fue,1542.7,444.2,'Feature Update',34)
    label(fue,1542.7,485.2,'Engine (FUE)',34)
    gm=group(fue,'gather-module')
    box(gm,1344.8,509,397.0,98.2,'module','buffers',1.8,14.5)
    label(gm,1542.6,568,'Gather Module (GM)',30.24)
    gcm=group(fue,'graph-convolution-module')
    box(gcm,1344.8,624.1,397.0,491.4,'module','module_edge',1.8,27.5)
    label(gcm,1533,667,'Graph Convolution',30.24)
    label(gcm,1533,704,'Module (GCM)',30.24)
    arrays(gcm)
    fm=group(fue,'ffn-module')
    box(fm,1344.8,1136.3,397,90.9,'module','module_edge',1.8,14)
    label(fm,1542.6,1192,'FFN Module (FM)',30.24)

def main():
    w,h=LAYOUT['canvas']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    el(root,'title').text='GraphLeap Accelerator Architecture'
    defs=el(root,'defs')
    box(root,0,0,w,h,'paper')
    board=group(root,'accelerator-architecture')
    box(board,*LAYOUT['board'],'board','board_edge',1.9,26.4)
    label(board,72,126,'GraphLeap Accelerator Architecture',56.7,'start')
    for name,edge in [('hbm','green'),('buffers','buffer_edge'),('compute','compute_edge')]:
        panel=group(board,name+'-panel')
        box(panel,*LAYOUT[name],name,edge)
        if name=='hbm': memory(panel,defs)
        elif name=='buffers': buffers(panel)
        else: compute(panel)
    ET.indent(root)
    # Pretty-print structural groups while preserving inline math spacing.
    for text_node in root.iter('text'):
        if len(text_node):
            if not (text_node.text or '').strip():
                text_node.text=None
            for span in text_node:
                span.tail=None
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
