"""Generate Figure 7 with the Python standard library. All coordinates are in pixels."""
from math import sin, cos
from pathlib import Path
from random import Random
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'ink': '#000000', 'grid': '#d5d5d5',
    'blue': '#1f77b4', 'orange': '#ff7f0e', 'green': '#2ca02c',
    'fp16': '#c7ddec', 'fp8': '#ffdfc3',
    # Samples from standard-cell regions and the unoccupied routing grid.
    'multiplier': '#9243a1', 'alignment': '#998e86', 'normalization': '#508ca2',
    'exponent': '#9e4e69', 'dp2': '#49825f', 'others': '#986d89',
    'metal_h': '#18444a', 'metal_v': '#682186', 'power': '#545f26',
}
FONTS = {'sans': 'DejaVu Sans', 'serif': 'Nimbus Roman', 'math': 'DejaVu Serif'}
LAYOUT = {'width': 1086, 'height': 645, 'plot': (144.24, 192.12, 306.19, 257.36),
          'legend': (33.55, 21.32, 452.32, 160.30), 'die': (563, 26, 503, 503)}
PERIODS = range(1000, 2001, 100)
# Cell areas inferred from the native vector markers, in square micrometres.
SERIES = [
    ('FPnew Merged SIMD Slice (pipe=3)', 'blue', [3853,3545,3397,3330,3205,3170,3151,3075,2977,2985,2947]),
    ('TransDot-Scalar/SIMD only (pipe=3)', 'orange', [3659,3329,3051,3080,2957,2832,2727,2747,2685,2663,2598]),
    ('TransDot-Full (pipe=4)', 'green', [6043,5050,4724,4496,4226,4314,4208,4090,4015,3982,3957])]
FP16 = [1.2754,1.4040,1.4380,1.4813,1.5173,1.4696,1.4973,1.5040,1.4830,1.4990,1.4897]
FORMAT_BARS = [('FP16', 'blue', 1), ('FP8', 'orange', 2)]
MODULES = ('multiplier','alignment','normalization','exponent','dp2','others')
SEED = 247

def element(parent, tag, **attrs):
    def fmt(v):
        return f'{v:.3f}'.rstrip('0').rstrip('.') if isinstance(v,float) else str(v)
    return ET.SubElement(parent,tag,{k.replace('_','-'):fmt(v) for k,v in attrs.items()})

def group(parent, name, **attrs):
    return element(parent,'g',id=name,**attrs)

def box(parent,x,y,w,h,fill,**attrs):
    return element(parent,'rect',x=x,y=y,width=w,height=h,fill=fill,**attrs)

def line(parent,x1,y1,x2,y2,color,width,**attrs):
    return element(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width,**attrs)

def label(parent,x,y,value,size=22.9,family='sans',**attrs):
    t=element(parent,'text',x=x,y=y,font_family=FONTS[family],font_size=size,**attrs)
    t.text=str(value)
    return t

def plot(root):
    panel=group(root,'area-delay')
    left,top,w,h=LAYOUT['plot']
    bottom=top+h
    px=lambda t:left+(t-900)*w/1200
    area=lambda a:bottom-h*a/7000
    ratio=lambda a:bottom-80.77*a
    axes=group(panel,'axes')
    for t in PERIODS[::5]:
        x=px(t)
        line(axes,x,top,x,bottom,'#b0b0b0',1.53,stroke_dasharray='5.65 2.45',opacity=.6)
        line(axes,x,bottom,x,bottom+6.68,'black',1.53)
        label(axes,x,round(bottom+30.77),t,text_anchor='middle')
    for a in range(0,6001,2000):
        y=area(a)
        line(axes,left,y,left+w,y,'#b0b0b0',1.53,stroke_dasharray='5.65 2.45',opacity=.6)
        line(axes,left-6.68,y,left,y,'black',1.53)
        label(axes,left-13.35,round(y+8.70),a,text_anchor='end')
    for a in range(4):
        y=ratio(a)
        line(axes,left+w,y,left+w+6.68,y,'black',1.53)
        label(axes,left+w+13.55,round(y+8.70),a)
    label(axes,217.22,510.07,'Clk period(ps)')
    def rotated(x,y,txt,size=22.9,**attrs):
        label(axes,0,0,txt,size,transform=f'translate({x} {y}) rotate(-90)',**attrs)
    rotated(58.88,409.54,'Cell Area (')
    label(axes,0,0,'μm',transform='translate(58.88 290.04) rotate(-90) skewX(-12)')
    rotated(50.11,252.10,'2',16.03)
    rotated(58.88,241.27,')')
    rotated(503.42,502.36,'Throughput / Area (Normalized)')
    for name,c,values in SERIES:
        g=group(panel,'area-'+c)
        pts=[(px(t),area(a)) for t,a in zip(PERIODS,values)]
        element(g,'polyline',points=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts),
                stroke=PALETTE[c],stroke_width=3.05,fill='none')
        for x,y in pts:
            element(g,'circle',cx=x,cy=y,r=6.68,fill=PALETTE[c])
    for index,(fmt,c,scale) in enumerate(FORMAT_BARS):
        g=group(panel,'throughput-'+fmt)
        for t,a in zip(PERIODS,FP16):
            y=ratio(a*scale)
            box(g,px(t)+(index-1)*8.93,y,8.93,bottom-y,PALETTE[c],opacity=.25)
    box(panel,left,top,w,h,'none',stroke='black',stroke_width=1.8)
    g=group(panel,'legend')
    box(g,*LAYOUT['legend'],'white',rx=4.0,stroke=PALETTE['grid'],stroke_width=1.6)
    for i,(txt,c,_) in enumerate(SERIES):
        y=38.32+i*30.80
        line(g,40.45,y,85.45,y,PALETTE[c],3.05)
        element(g,'circle',cx=62.94,cy=y,r=6.68,fill=PALETTE[c])
        label(g,100.90,round(y+7.35),txt,20.99)
    for i,(fmt,_,_) in enumerate(FORMAT_BARS):
        y=123.38+i*30.80
        box(g,41.95,y,41.98,14.69,PALETTE[fmt.lower()])
        label(g,100.89,round(y+14.69),fmt+' DPA Normalized Tput/Area',20.99)

# Placement envelope, in the local 503 by 503 die coordinate system.
# Sparse control points describe the stepped upper and lower placement limits.
ROOFLINE=[(0,115),(19,105),(29,104),(32,74),(56,70),(71,81),(80,65),(108,66),
          (121,84),(152,80),(180,88),(194,96),(224,101),(260,125),
          (280,108),(300,87),(321,87),(340,96),(376,103),(396,117),
          (420,135),(438,156),(448,183),(455,240),(480,252),(502,268)]
FOOTLINE=[(0,466),(22,450),(36,478),(62,490),(95,499),(155,498),(200,491),
          (260,496),(360,492),(451,497),(466,451),(481,431),(501,380)]

def interp(x,knots):
    for (a,b),(c,d) in zip(knots,knots[1:]):
        if x<c:return b+(d-b)*(x-a)/(c-a)
    return knots[-1][1]

def module_at(x,y):
    """Coarse module regions; their staggered interfaces mix neighboring cells."""
    if y>453+11*sin(x/22):
        return 'dp2' if 60<x<165 and y>476+6*sin(x/12) else 'others'
    if ((x-100)/28)**2+((y-351)/44)**2<1:return 'dp2'
    if x>308+12*cos(y/34) and y>289-0.34*(x-340)+8*cos(x/26):
        return 'normalization' if y<423+9*sin(x/19) else 'others'
    if y>348+14*cos(x/59):
        return 'exponent' if 121<x<345 else 'others'
    if x>213+23*sin(y/85) and y<324+28*cos(x/31):return 'alignment'
    return 'multiplier'

# Vertical feedthroughs repeat within the four placement banks.
GUIDE_TRACKS = [shift+v for shift in (0,129.55,259.1,388.65)
               for v in (5.5,32.8,60.65,69.6,76.5,103.95) if shift+v<499]

def track_grid(parent,opacity=1):
    g=group(parent,'routing-grid',opacity=opacity)
    for i in range(199):
        y=5.63+2.492*i
        line(g,4,y,499,y,PALETTE['metal_h'],.91,opacity=.72)
    for i in range(32):
        y=13.65+15.577*i
        line(g,4,y,499,y,PALETTE['power'],2.9,opacity=.55)
        x=20.65+15.577*i
        line(g,x,4,x,499,PALETTE['metal_v'],2.7,opacity=.36)
    for i in range(len(GUIDE_TRACKS)):
        x=GUIDE_TRACKS[i]
        line(g,x,4,x,499,'#768989',.72,opacity=.54)

def die(root):
    x0,y0,w,h=LAYOUT['die']
    c=group(root,'physical-layout',transform=f'translate({x0} {y0}) scale({w/503} {h/503})')
    box(c,0,0,503,503,'black')
    clip=element(element(root,'defs'),'clipPath',id='routing-limit')
    box(clip,4,4,495,495,'white')
    c=group(c,'die-interior',clip_path='url(#routing-limit)')
    track_grid(c)
    rng=Random(SEED)
    regions={k:group(c,k) for k in MODULES}
    # Batch standard-cell row segments by tint for compact, editable SVG paths.
    traces={}
    for row in range(287):
        y=4+row*1.73
        x=4+rng.random()
        while x<499:
            width=rng.uniform(.65,3.5)
            if 194<x<241 or x>454:width*=1.7
            center=x+width/2
            edge=min(y-interp(center,ROOFLINE),interp(center,FOOTLINE)-y)
            channel=min(abs(center-v) for v in [71.5,202.0,332.7,462.6])
            if (edge+2.4*sin(center*.12)+rng.gauss(0,4.2)>0 and
                rng.random()<(0.994 if channel>3.1 else .34)):
                key=module_at(center+rng.gauss(0,12),y+rng.gauss(0,17))
                shade=rng.randrange(9)
                traces.setdefault((key,shade),[]).append(
                    f'M{x:.1f} {y:.1f}h{min(width,499-x):.1f}')
            x+=width+rng.uniform(.0,.22)
    for (key,s),segments in traces.items():
        base=bytes.fromhex(PALETTE[key][1:])
        tint=[(-39,-26,-32),(-18,-34,-13),(-10,-11,12),(13,-27,18),
              (6,8,0),(15,-3,5),(22,20,25),(9,39,24),(-20,44,-13)][s]
        # The net highlight is composited with the layer color. Complementary
        # hues are particularly visible over the shifter and normalization logic.
        accents={'alignment':(14,24,-34),'multiplier':(15,-13,13),
                 'normalization':(-20,19,17),'exponent':(19,-11,-15),
                 'dp2':(-11,18,-12),'others':(15,-8,13)}
        mix=(s%3)-1
        rgb=[min(255,max(0,v+d+mix*delta))
             for v,d,delta in zip(base,tint,accents[key])]
        element(regions[key],'path',d=''.join(segments),fill='none',
                stroke='#%02x%02x%02x'%tuple(rgb),stroke_width=1.89)
    # Parallel buses collect the signal paths at the edges of the banks.
    buses=group(c,'bank-buses')
    bank_edges=(4,76,206,337,466)
    for y in range(72,492,5):
        for x in bank_edges:
            if interp(x,ROOFLINE)+4<y<interp(x,FOOTLINE)-4:
                length=rng.uniform(3,17)
                if rng.random()<.8:
                    line(buses,x,y,min(499,x+length),y,'#272329',
                         rng.uniform(.6,1.7),opacity=.58)
    # Short local interconnects: adjacent cells share vertical pins and row buses.
    wires=group(c,'local-interconnect')
    inks=['#c735c1','#3152a8','#59a797','#ceb853','#963773','#604272']
    segments=[[] for _ in inks]
    for k in range(19500):
        x=rng.uniform(4,499)
        y=rng.uniform(interp(x,ROOFLINE)+1,interp(x,FOOTLINE)-1)
        if min(abs(x-v) for v in [71.5,202,332.7,462.6])<3.1:
            continue
        length=rng.uniform(2.1,10)
        vertical=k%3!=0
        direction='v' if vertical else 'h'
        segments[rng.randrange(len(inks))].append(f'M{x:.1f} {y:.1f}{direction}{length:.1f}')
    for hue,paths in zip(inks,segments):
        element(wires,'path',d=''.join(paths),stroke=hue,stroke_width=.76,
                fill='none',opacity=.32)

    # Upper metal crosses both placed cells and routing channels.
    g=group(c,'upper-metal')
    for i in range(32):
        x=20.65+i*15.577
        line(g,x-.3,4,x-.3,499,'#9d209f',2.45,opacity=.32)
        y=13.65+i*15.577
        line(g,4,y,499,y,'#b8a842',2.65,opacity=.26)
    for i in range(199):
        y=5.63+i*2.492
        line(g,4,y,499,y,'#4c909d',.76,opacity=.28)
    for i in range(len(GUIDE_TRACKS)):
        x=GUIDE_TRACKS[i]
        line(g,x,4,x,499,'#a7b4b1',.72,opacity=.35)
    box(c,3.5,3.5,496,496,'none',stroke='#405251',stroke_width=.8)

def captions(root):
    g=group(root,'subcaptions',font_family=FONTS['serif'])
    for y,spans in [(580.0,[(20.01,'(a)'),(94.96,'Area–delay'),(286.28,'and'),
                       (372.12,'normalized'),(563.77,'(b)'),(633.38,'TransDot'),
                       (788.33,'layout'),(900.31,'(100'),(961.18,'μ'),(982.40,'m'),(1038.42,'×')]),
                    (617.0,[(20.50,'throughput/area'),(242.11,'(TransDot/FPnew).'),
                       (563.77,'100'),(613.58,'μ'),(634.8,'m,'),(680.57,'1'),(709.49,'GHz)')])]:
        for x,word in spans:
            if word=='×':
                for a,b in [(0,16),(16,0)]:
                    line(g,x+5,y-16+a,x+21,y-16+b,'black',1.55)
            elif word=='μ':
                label(g,0,0,word,33.21,'serif',transform=f'translate({x+1.6} {y}) skewX(-14)')
            else:
                label(g,x,y,word,33.21,'serif')

def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    element(svg,'title').text='TransDot area–delay comparison and physical layout'
    box(svg,0,0,w,h,PALETTE['paper'])
    plot(svg)
    die(svg)
    captions(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
