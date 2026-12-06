"""Draw the ARMOR framework overview. Coordinates are in reference-image pixels."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    'paper':'#ffffff','ink':'#000000','navy':'#032333','flow':'#156082',
    'training':'#caedfb','compression':'#dbe9f6','performance':'#f2cfed',
    'generation':'#e49edd','design':'#fbe2d6','implementation':'#f6c6ac',
    'platform':'#d8d8d8','silicon':'#a5a5a5','model':'#fff2cc',
    'output':'#79b56e','output_edge':'#3b7c23',
}
FONTS = {name:name for name in ('Lato','DejaVu Sans','Liberation Sans')}
LAYOUT = {
    'canvas':(1651,586), 'user':(71,70.5,141.3,123.8),
    'training':(70,280.4,210.8,171.9), 'compression':(328.3,74.4,329.5,377.9),
    'performance':(738.5,74.4,208.4,278.2), 'generation':(738.8,371.3,208.1,71.1),
    'design':(1023.3,74.4,318.2,180.8), 'implementation':(1023.7,292.3,318.5,149.8),
    'platform':(1380.3,73.6,249.7,367.7), 'memory':(1408.8,283.1,192.3,138),
    'legend':(1023.3,466.1,593.1,98.6),
}

def elem(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent,name):
    return elem(parent,'g',id=name)

def box(g,geom,fill='paper',radius=0,stroke='ink',sw=1.55,**attrs):
    x,y,w,h=geom
    return elem(g,'rect',x=x,y=y,width=w,height=h,rx=radius,fill=PALETTE[fill],
                stroke=PALETTE[stroke],stroke_width=sw,**attrs)

def path(g,d,fill='none',stroke='ink',sw=1.5,**attrs):
    return elem(g,'path',d=d,fill=PALETTE.get(fill,fill),stroke=PALETTE.get(stroke,stroke),stroke_width=sw,**attrs)

def points(coords):
    return 'M'+' L'.join(f'{x:g},{y:g}' for x,y in coords)

def arrow(g,coords,dashed=False):
    """Orthogonal workflow connector with its tip fixed at the destination."""
    x,y=coords[-1]
    dx,dy=x-coords[-2][0],y-coords[-2][1]
    ux,uy=dx/math.hypot(dx,dy),dy/math.hypot(dx,dy)
    length,half=(9.4,4.8) if dashed else (13.8,6.9)
    bx,by=x-length*ux,y-length*uy
    path(g,points([*coords[:-1],(bx,by)]),stroke='flow',sw=3.1 if dashed else 4.7,
         **({'stroke_dasharray':'12.2 9.15'} if dashed else {}))
    path(g,points([(x,y),(bx-half*uy,by+half*ux),(bx+half*uy,by-half*ux)])+'Z','flow','none')

def output(g,x,y,length,angle=0):
    p=elem(g,'g',transform=f'translate({x} {y}) rotate({angle})')
    h=length-12
    path(p,points([(0,-6),(h,-6),(h,-12),(length,0),(h,12),(h,6),(0,6)])+'Z','output','output_edge',2.2)

def chip(g,x,y,w,h):
    for i in range(5):
        px=x+9+i*14.1
        path(g,f'M{px} {y-8}v8 M{px} {y+h}v8',sw=3.5)
    for i in range(4):
        py=y+9.5+i*15.4
        path(g,f'M{x-10} {py}h10 M{x+w} {py}h10',sw=3.6)
    box(g,(x,y,w,h),'silicon',stroke='navy',sw=3.6)

def user_icon(g):
    outlines=[
        'M144 134V101C144 89 152 79 163 79Q168 78 170 82Q172 78 177 84Q185 91 185 100V134',
        'M153 100H177Q180 100 180 103V111Q180 125 165 127Q149 126 149 112V104Q149 100 153 100Z',
        'M155 124V130Q152 132 145 134Q132 138 130 145L127.5 166Q127 171 137.5 175 M175 124V130Q178 132 186 135Q198 140 199 146L202 166Q202 171 192 175',
        'M151 132Q164 139 179 132','M139 179V150Q139 146 143 146H186Q190 146 190 150V179H198Q198 184 194 184H135Q131 184 131 179Z',
        'M157 158L151.5 164L157 169 M168 158L162 170 M172 158L177 164L172 169']
    for d in outlines:
        path(g,d,sw=2.55,stroke_linecap='round',stroke_linejoin='round')

# Each label stores its baseline, type style and measured glyph origins.
# SVG x lists preserve optical spacing while keeping each line editable.
LABELS = {
    'user': [
        ('User', 80, 99.82, 21.49, 1.00176, 'Lato', 700,
         '0 15.47 25.95 37.93'),
        ('Optimization', 219, 94.99, 16.91, 0.96778, 'DejaVu Sans', 400,
         '0 13.43 24.28 30.48 35.13 51.15 55.8 63.55 73.88 80.08 84.73 95.58'),
        ('objective', 234, 118.83, 16.61, 0.98759, 'DejaVu Sans', 400,
         '0 10.13 20.76 25.31 35.44 44.55 50.12 54.68 63.79'),
        ('Dataset', 40.5, 221.86, 17.4, 0.94352, 'Lato', 400,
         '0 13.78 22.79 30.21 40.27 48.22 58.29'),
        ('Model', 141.5, 220.86, 17.38, 1.02298, 'Lato', 400,
         '0 16.62 26.88 36.66 46.43'),
        ('spec.', 141, 245.02, 17.5, 1.07595, 'Lato', 400,
         '0 7.44 17.19 26.02 34.39'),
    ],
    'training': [
        ('Robust Model', 103, 314.82, 21.16, 1.0383, 'Lato', 700,
         '0 12.52 26 38.52 51.04 60.19 71.15 73.68 94.39 107.39 119.43 131.95'),
        ('Training', 132.5, 345.14, 22.5, 1.03653, 'Lato', 700,
         '0 11.58 19.78 31.35 36.66 49.69 55.47 67.53'),
        ('Adversarial', 120, 393.82, 21.39, 1.02044, 'Lato', 400,
         '0 14.21 26.46 37.24 49.49 57.33 66.64 77.91 86.24 92.12 102.9'),
        ('Training', 135.5, 423.0, 21.88, 1.00796, 'Lato', 400,
         '0 11.41 19.84 30.76 36.21 48.61 54.07 66.97'),
    ],
    'compression': [
        ('Robustness-Aware Compression', 339.5, 102.55, 21.67, 0.95467, 'Lato', 700,
         '0 13.09 26.19 39.28 51.85 61.28 69.66 82.23 94.27 104.22 113.13 120.46 135.65 153.98 164.98 173.88 187.88 190.64 203.74 216.83 236.21 248.78 257.16 269.2 278.63 288.58 294.34 307.44'),
        ('Structured Model Pruning', 363.5, 152.04, 22.6, 0.97157, 'Lato', 400,
         '0 12.35 21.1 29.85 42.71 53.01 62.27 74.62 83.37 96.24 111.93 115.28 136.38 149.76 163.65 175.49 183.78 186.81 200.19 209.45 221.81 235.19 240.33 253.71'),
        ('Candidate Pruned Models', 364.5, 244.82, 21.39, 1.02162, 'Lato', 400,
         '0 13.21 24.96 36.71 49.43 54.81 68.03 78.8 86.14 101.08 103.76 116.48 124.8 137.04 149.27 161.02 176.3 179.13 200.17 212.41 225.13 236.88 242.26'),
        ('Model Selection', 413.5, 321.82, 21.39, 1.02677, 'Lato', 400,
         '0 19.97 32.63 44.8 56.97 64.82 67.2 78.4 90.58 95.93 107.62 117.85 125.64 130.99 143.65'),
        ('Model', 390, 390.82, 21.39, 1.03472, 'Lato', 400,
         '0 20.3 32.86 44.94 57.02'),
        ('Quantization', 358, 419.1, 20.53, 1.06399, 'Lato', 400,
         '0 16.45 28.2 39.47 50.75 58.74 63.91 72.84 83.18 90.7 96.34 108.55'),
        ('Selected', 541.5, 393.82, 20.48, 0.98895, 'DejaVu Sans', 400,
         '0 12.13 24.77 30.34 42.47 53.09 60.67 73.31'),
        ('Model', 553.5, 422.82, 21.39, 1.08561, 'Liberation Sans', 400,
         '0 18.42 30.4 42.37 53.43'),
    ],
    'performance': [
        ('Hardware', 786.5, 104.8, 23.8, 1.02203, 'Liberation Sans', 700,
         '0 17.12 30.33 39.14 54.79 73.87 87.08 95.89'),
        ('Performance', 769.5, 137.79, 24.32, 1.00799, 'Lato', 700,
         '0 14.39 28.27 37.2 46.13 61.01 70.44 92.26 105.66 120.04 131.45'),
        ('Model', 805, 170.8, 24.81, 1.0537, 'Lato', 700,
         '0 23.25 37.01 51.25 64.53'),
        ('Latency', 804, 213.2, 22.3, 0.9693, 'Lato', 400,
         '0 11.35 22.7 30.95 43.85 56.23 67.06'),
        ('Estimation', 789.5, 241.82, 21.51, 1.01297, 'Lato', 400,
         '0 11.85 20.73 28.63 35.54 53.8 64.66 73.05 78.98 91.81'),
        ('Resource', 797, 296.82, 21.74, 0.99657, 'Lato', 400,
         '0 13.04 25.09 35.12 48.17 60.71 68.74 79.27'),
        ('Estimation', 790, 325.82, 21.51, 1.0805, 'Lato', 400,
         '0 10.64 19.44 26.84 32.39 49.98 60.62 68.49 73.58 85.61'),
        ('Layer', 675, 99.6, 20.8, 0.91421, 'Lato', 400,
         '0 10.39 20.24 31.17 42.66'),
        ('shapes', 668, 125.63, 20.62, 0.92448, 'Lato', 400,
         '0 9.74 21.63 32.99 44.89 56.25'),
        ('defines', 953, 144.84, 19.51, 0.99062, 'Lato', 400,
         '0 11.61 22.21 28.77 33.82 44.92 56.03'),
    ],
    'generation': [
        ('Automated Design', 755, 402.34, 21.38, 0.96337, 'Lato', 700,
         '0 15.57 28.03 35.81 49.31 68.51 79.41 87.71 99.65 115.01 116.78 132.35 144.29 154.15 159.86 171.79'),
        ('Generation Flow', 765, 429.84, 20.68, 0.99274, 'Lato', 700,
         '0 15.11 27.2 39.29 50.87 58.93 69.5 77.56 83.61 96.2 110 113.32 123.4 129.44 142.03'),
    ],
    'design': [
        ('Hardware Design', 1095, 108.14, 22.5, 0.97304, 'Lato', 700,
         '0 16.96 29.29 37.51 51.9 70.4 82.22 91.47 105.52 107.91 125.38 137.2 147.48 153.13 165.46'),
        ('Fully-pipelined Streaming', 1056, 144.04, 22.6, 0.97233, 'Lato', 400,
         '0 11.83 24.68 30.34 36 46.79 55.54 67.88 74.05 86.9 99.25 104.9 111.07 123.93 136.78 153.05 154.78 167.12 175.87 184.61 197.46 209.29 228.83 234.49 247.86'),
        ('Architecture', 1120.5, 172.82, 20.48, 0.99491, 'DejaVu Sans', 400,
         '0 14.57 22.11 33.17 45.73 51.76 59.3 71.36 81.92 89.96 103.02 111.57'),
        ('Hardware Optimization', 1067.5, 226.26, 21.04, 0.96966, 'DejaVu Sans', 400,
         '0 15.47 27.84 36.1 50.02 67.03 79.41 87.66 103.39 106.22 122.72 136.65 143.86 150.05 169.65 175.32 185.63 197.49 205.74 211.41 224.82'),
    ],
    'implementation': [
        ('Hardware Implementation', 1047, 326.36, 22.81, 0.96382, 'Liberation Sans', 700,
         '0 16.08 28.53 37.35 51.88 70.03 82.48 91.3 106.95 109.46 116.2 136.96 150.44 156.67 169.12 190.39 202.32 216.85 225.15 237.6 245.9 252.12 265.61'),
        ('Parameterized High-level', 1059, 373.04, 20.76, 0.98782, 'DejaVu Sans', 400,
         '0 12.65 24.3 32.9 44.54 64.28 76.94 84.53 96.68 105.28 109.84 119.96 132.62 148.07 150.84 166.02 171.59 183.74 196.39 203.98 209.05 221.7 232.33 245.49'),
        ('Synthesis (HLS) Template', 1059, 402.22, 22.16, 0.98847, 'Lato', 400,
         '0 11.63 23.77 35.41 44.51 57.16 69.3 78.91 84.47 97.36 100.15 106.73 122.92 132.53 145.68 154.88 157.31 167.43 180.08 199.8 212.45 218.52 229.65 237.74'),
    ],
    'platform': [
        ('FPGA metadata', 931.5, 34.84, 17.92, 0.99431, 'DejaVu Sans', 400,
         '0 10.56 21.12 34.7 50.13 51.79 68.89 80.46 86.49 97.05 108.12 118.68 125.21'),
        ('Hardware Platform', 1411, 106.81, 21.52, 1.02652, 'Liberation Sans', 700,
         '0 15.59 27.28 35.56 49.2 66.24 77.45 85.73 100.91 103.26 115.93 121.28 133.46 141.25 148.56 161.71 169.99'),
        ('FPGA', 1413, 183.83, 19.2, 0.91091, 'Lato', 400,
         '0 10.98 23.6 37.87'),
        ('Host', 1555.5, 183.84, 18.04, 0.96703, 'DejaVu Sans', 400,
         '0 13.96 24.82 34.13'),
        ('External Memory', 1418.5, 309.07, 22.09, 1.05495, 'Lato', 400,
         '0 11.37 21.8 29.39 41.23 48.82 61.14 71.57 79.96 82.47 102.85 114.7 132.71 145.03 152.61'),
        ('SAR Images', 1455.5, 348.23, 19.75, 0.96729, 'Lato', 400,
         '0 10.34 23.26 37.96 40.32 47.04 64.1 74.43 84.77 95.63'),
        ('Model Weights', 1440.5, 398.43, 20.34, 0.94571, 'Lato', 400,
         '0 19.56 31.72 43.35 54.46 61.84 63.97 84.06 95.7 100.45 111.56 123.19 130.59'),
    ],
    'annotation': [
        ('Model structure, Layer dimensions,', 350.5, 505.26, 22.91, 1.02242, 'Lato', 400,
         '0 21.03 33.25 45.97 58.2 66.07 68.47 77.76 86.07 94.38 106.61 116.88 124.7 136.93 145.24 157.47 165.84 168.72 178.5 189.26 200.02 212.24 222.97 225.93 238.65 244.03 263.1 274.35 287.06 296.84 302.22 314.45 326.68 336.46'),
        ('Model weights, Precisions, …', 351.5, 534.04, 22.6, 0.96823, 'Lato', 400,
         '0 21.69 34.6 47.51 60.42 68.5 71.78 89.85 102.25 107.93 120.32 132.72 140.98 151.31 159.44 163.18 176.09 184.87 197.27 208.11 213.79 223.6 229.28 242.71 255.62 265.95 273.51 277.31'),
    ],
    'legend': [
        ('Framework inputs', 1135, 492.63, 20.62, 0.92711, 'Lato', 400,
         '0 10.79 18.34 30.2 48 59.32 75.5 87.91 96 108.49 111.1 116.49 128.9 140.76 152.62 160.71'),
        ('Internal workflow', 1135, 520.84, 19.51, 0.98613, 'Lato', 400,
         '0 5.58 16.73 23.83 34.48 42.08 53.75 63.89 71.48 74.03 89.24 100.39 108 118.14 124.73 129.8 140.96'),
        ('Framework outputs', 1136, 550.82, 19.47, 0.98492, 'Lato', 400,
         '0 10.66 17.26 28.43 45.18 55.84 71.07 82.75 89.86 102.45 104.58 116.25 127.42 135.04 146.2 157.37 164.99'),
        ('System process', 1440.5, 502.43, 20.93, 0.91755, 'Lato', 400,
         '0 11.44 21.8 31.06 38.69 50.68 70.85 73.57 86.1 93.73 106.26 116.07 127.51 136.78'),
        ('Optimized models', 1442, 545.63, 19.78, 0.90894, 'DejaVu Sans', 400,
         '0 15.4 28.05 35.76 41.26 59.96 64.91 74.26 86.36 100.98 102.87 122.67 134.77 146.87 158.98 164.48'),
    ],
}


def label(g,record):
    text,x,y,size,stretch,family,weight,positions=record
    node=elem(g,'text',x=positions or 0,y=0,font_family=FONTS[family],font_size=size,
              font_weight=weight,transform=f'translate({x} {y}) scale({stretch} 1)')
    node.text=text

def build():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    elem(svg,'title').text='ARMOR model–hardware co-design framework'
    box(svg,(0,0,w,h),sw=0)
    panels=group(svg,'framework-panels')
    for name in ('user','training','compression','performance','generation','design','implementation','platform'):
        box(group(panels,name+'-panel'),LAYOUT[name],name if name!='user' else 'paper',
            stroke='navy' if name=='user' else 'ink',sw=2.4 if name=='user' else 1.55)
    g=group(svg,'framework-inputs')
    for route in [[(212.5,132.4),(348,132.4)],[(110.2,195),(110.2,277.5)],[(199.8,195),(199.8,277.5)],
                  [(69.6,137.2),(22.3,137.2),(22.3,478.5),(302.8,478.5),(302.8,313),(373,313)],
                  [(1505.1,73),(1505.1,45.8),(493,45.8),(493,74.8)]]:
        arrow(g,route,True)
    g=group(svg,'workflow')
    for route in [[(239.1,280),(239.1,154.7),(348.4,154.7)],[(637.6,134.3),(738.6,134.3)],
                  [(759,304.1),(698.1,304.1),(698.1,153.1),(637.7,153.1)],
                  [(1023,160.6),(947.2,160.6)],[(493,261.3),(493,290)],
                  [(422.4,336.4),(422.4,363.2)],[(502,399.8),(527.7,399.8)],
                  [(643,400.1),(737.3,400.1)],[(947.5,400.1),(1023.7,400.1)],[(1182.4,255.6),(1182.4,292.3)]]:
        arrow(g,route)
    path(g,'M698 219.1H759',stroke='flow',sw=4.7)
    output(g,493.3,172.4,38,90)
    output(g,1325.4,379.3,53.7)
    g=group(svg,'selected-model-details')
    path(g,'M340 476L531 425 M710 477L640 425',sw=1,stroke_dasharray='3 1.4')
    box(g,(340,476,369.4,70.4),sw=1,stroke_dasharray='5 3')
    shapes={
        'training':[(89.8,363,170.9,74.2,12)],
        'compression':[(347.9,115.8,289.7,55.1,9.2),(348.6,212.7,289.3,48.8,8,'model'),
                       (372.7,290.3,240.9,45.8,7.5),(342.8,363,158.7,68.4,11.5),(526.9,368.5,116,63,10.5,'model')],
        'performance':[(758.6,185,166.4,68,11.5),(760,269.2,165,68,11.6)],
        'design':[(1041.5,120.8,281.4,59.3,10),(1040.5,193.5,284.8,49,8)],
        'implementation':[(1041.3,338.6,283.7,81.1,14)]}
    for name,nodes in shapes.items():
        g=group(svg,name+'-processes')
        for x,y,w,h,r,*c in nodes:
            box(g,(x,y,w,h),c[0] if c else 'paper',r)
    user_icon(group(svg,'developer-icon'))
    g=group(svg,'fpga-platform')
    chip(g,1398.6,144,74.9,65.1)
    chip(g,1539,144.9,73.1,63.3)
    d='M-19 0L-5 -12V-6H5V-12L19 0L5 12V6H-5V12Z'
    path(g,d,'paper','navy',2.4,transform='translate(1505.8 177.8)')
    path(g,'M1506.1 217L1518.8 230.8H1512.5V250.4H1518.8L1506.1 264.1L1493.4 250.4H1499.7V230.8H1493.4Z',
         'paper','navy',2.3)
    box(g,LAYOUT['memory'],'silicon')
    for y in (321.3,370.5):
        box(g,(1421.4,y,169.9,39.1 if y<350 else 40.8),'design',6.7)
    g=group(svg,'legend-symbols')
    box(g,LAYOUT['legend'],stroke_dasharray='6.3 4.4')
    arrow(g,[(1058.2,484.6),(1113.3,484.6)],True)
    arrow(g,[(1058.2,514.1),(1113.3,514.1)])
    output(g,1058.9,542.6,54.8)
    for y,c in [(482.1,'paper'),(523.1,'model')]:
        box(g,(1347.4,y,78.4,26.8),c,4.5)
    for name,rows in LABELS.items():
        g=group(svg,name+'-labels')
        for row in rows:
            label(g,row)
    return svg

if __name__=='__main__':
    root=build()
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)
