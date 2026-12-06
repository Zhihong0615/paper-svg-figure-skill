"""Draw the paired training trajectories from FPL Figure 4.

Run with Python 3 and Poppler's pdftocairo installed. Only the published
line-series coordinates are read from the local PDF. The SVG layout, grids,
ticks, typography, and budget rules are constructed here in canvas units.
"""
import re
import subprocess
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
SOURCE_PDF = HERE.parents[4] / 'pdf/fpl26/fpl26-203.pdf'
PALETTE = {
    'paper': '#FFFFFF', 'text': '#000000', 'axis': '#202020', 'grid': '#DEDEDE',
    'Proposed': '#C52B2D', 'Random': '#213D90', 'Magnitude': '#52C651',
    'Reallocation': '#D88616', 'SNIP': '#7768A2', 'GraSP': '#585858',
}
FONTS = {'family': 'Liberation Serif', 'label': 29.78, 'tick': 16.4}
LAYOUT = {
    'width': 1970, 'height': 596,
    'columns': [(92.435, 467.012), (585.228, 959.580),
                (1071.304, 1447.448), (1559.619, 1933.972)],
    'rows': [(52.165, 250.760), (316.137, 514.956)],
    'title_starts': [222.29, 707.85, 1194.97, 1662.68],
    'epoch_starts': [245.8, 757.2, 1237.47, 1717.52],
    'axis_width': 1.02, 'series_width': 1.001,
}
BUDGETS = [400, 1551, 2585, 6839]
RESOURCE_LIMITS = [(0, 5000), (1000, 6000), (2000, 6000), (5000, 11000)]
METHODS = ['Proposed', 'Random', 'Magnitude', 'Reallocation', 'SNIP', 'GraSP']
# Published panel bounds in PDF points, used to normalize source samples.
PDF_COLUMNS = [(89.62445,179.52277),(207.89474,297.73932),
               (324.55301,414.82748),(441.74860,531.59320)]
PDF_ROWS = [(82.35962,130.02246),(145.71295,193.42950)]
# Original pale grid rules have varying contrast and a small offset relative
# to the printed tick marks. Each pair gives the optical centre and ink width
# in units of a fully covered pixel at the chosen grid colour.
X_GRID = [
    [(145.85,1.21),(199.81,1.06),(306.32,.85),(360.23,.94),(414.18,1.21)],
    [(638.00,.67),(691.56,1.03),(745.55,1.24),(799.5,1.24),(853.47,1.09)],
    [(1124.82,.94),(1178.69,.97),(1232.56,1.03),(1286.44,1.06),(1340.32,1),(1394.18,.94)],
    [(1612.43,.85),(1666.19,1.06),(1720.07,1.06),(1773.95,.94),(1826.54,.70),(1880.32,.85)],
]
ACC_GRID = [(101.05,.61),(151.50,1.43),(201.96,.91)]
ACC_GRID_1551 = [(83.89,1.24),(115.89,.94),(147.9,.61),(181.02,.94),(213.01,1.24),(245,1.21)]
RES_GRID = [
    [(395.79,1.27),(436.27,.64),(475.62,1)],
    [(395.79,1.27),(436.27,.64),(475.62,1)],
    [(415.38,1),(465.85,1.21)],
    [(349.03,1.21),(382.15,.94),(415.38,1),(448.54,.70)],
]

def node(parent, kind, **attrs):
    return ET.SubElement(parent, kind, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def line(parent, x1, y1, x2, y2, **attrs):
    return node(parent, 'line', x1=x1, y1=y1, x2=x2, y2=y2, **attrs)

def label(parent, x, y, value, size, anchor='start', angle=0):
    el = node(parent, 'text', x=x, y=y, font_size=size, text_anchor=anchor)
    if angle:
        el.set('transform', f'rotate({angle} {x} {y})')
    # The publication positions individual characters in these large labels.
    # Keep runs selectable while preserving the original character advances.
    advances = {
        'Epoch': [0, 18.1, 33.1, 48.1, 61.4],
        'Accuracy': [0, 21.5, 34.7, 47.9, 62.8, 72.7, 86.2, 99.4],
        'EBOPs': [0, 18.2, 38.1, 59.8, 76.3],
    }
    offsets = advances.get(value)
    if str(value).startswith('Target '):
        offsets = [0, 18.1, 31.55, 41.35, 56.35, 69.65, 78.05]
        offsets += [85.4 + 14.94*i for i in range(len(str(value))-7)]
    if offsets:
        el.set('x', ' '.join(f'{x+offset:.2f}' for offset in offsets))
    el.text = str(value)

def read_trajectories(pdf):
    """Read 8 × 6 native polylines, retaining breaks in clipped paths."""
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / 'page.svg'
        subprocess.run(['pdftocairo','-f','4','-l','4','-svg',str(pdf),str(source)],check=True)
        elements = ET.parse(source).iter('{http://www.w3.org/2000/svg}path')
        traces = [el for el in elements if el.get('stroke','').startswith('rgb(')
                  and len(el.get('d','')) > 10000]
    if len(traces) != len(BUDGETS)*2*len(METHODS):
        raise ValueError('Unexpected number of published training curves')
    return traces

def draw_series(group, traces, column, row, box):
    x, y, w, h = box
    px, right = PDF_COLUMNS[column]
    py, bottom = PDF_ROWS[row]
    sx, sy = w/(right-px), h/(bottom-py)
    for name, source in zip(METHODS, traces):
        a,b,c,d,e,f = map(float, re.findall(r'[-.\d]+',source.get('transform')))
        # Compose source path -> page -> panel affine maps. Preserve each
        # path as a single editable object, even when two methods coincide.
        matrix = (sx*a, sy*b, sx*c, sy*d, x+(e-px)*sx, y+(f-py)*sy)
        node(group,'path',id=f'{group.get("id")}-{name}',d=source.get('d'),
             transform='matrix('+' '.join(f'{v:.7f}' for v in matrix)+')',
             fill='none', stroke=PALETTE[name],
             stroke_width=LAYOUT['series_width']/abs(a*sx), stroke_miterlimit=2)

def draw_panel(root, defs, col, row, traces):
    budget = BUDGETS[col]
    metric = ['accuracy','ebops'][row]
    key = f'{metric}-{budget}'
    panel = node(root,'g',id=key)
    x, right = LAYOUT['columns'][col]
    y, bottom = LAYOUT['rows'][row]
    w,h = right-x,bottom-y
    clip = node(defs,'clipPath',id=f'clip-{key}')
    node(clip,'rect',x=x,y=y,width=w,height=h)
    grid = node(panel,'g',id=f'grid-{key}',stroke=PALETTE['grid'])
    for pos, thickness in X_GRID[col]:
        line(grid,pos,y,pos,bottom,stroke_width=1.7,stroke_opacity=thickness/1.7)
    horizontal = RES_GRID[col] if row else (ACC_GRID_1551 if col==1 else ACC_GRID)
    for pos, thickness in horizontal:
        line(grid,x,pos,right,pos,stroke_width=1.7,stroke_opacity=thickness/1.7)

    axes = node(panel,'g',id=f'axes-{key}',stroke=PALETTE['axis'],stroke_width=LAYOUT['axis_width'])
    node(axes,'rect',x=x,y=y,width=w,height=h,fill='none')
    ticks = node(panel,'g',id=f'tick-labels-{key}',fill=PALETTE['axis'])
    for i in range(8):
        tx = x+w*i/7
        line(axes,tx,y,tx,y+4)
        line(axes,tx,bottom,tx,bottom-4)
        label(ticks,tx,bottom+18.1,500*i,FONTS['tick'],'middle')
    if row:
        low, high = RESOURCE_LIMITS[col]
        values = range(low,high+1,1000)
    else:
        low, high = (.18 if col==1 else 0), .8
        values = [i/10 for i in (range(2,9) if col==1 else range(0,9,2))]
    for value in values:
        ty = bottom-h*(value-low)/(high-low)
        line(axes,x,ty,x+4,ty)
        line(axes,right,ty,right-4,ty)
        indent = 46.4 if row and col==3 and value>=10000 else (3.2 if row or value==0 else 4.4)
        label(ticks,x-indent,ty+4.85,f'{value:g}',FONTS['tick'],'end')
    curves = node(panel,'g',id=f'curves-{key}',clip_path=f'url(#clip-{key})')
    draw_series(curves,traces,col,row,(x,y,w,h))
    if row:
        # Measured positions of the dotted reference rules in the publication.
        ry = [499.06,493.91,484.95,459.21][col]
        line(panel,x,ry,right,ry,stroke=PALETTE['text'],stroke_width=.933,
             stroke_dasharray='.933 1.866',stroke_linecap='round',id=f'budget-rule-{budget}')
        label(panel,LAYOUT['epoch_starts'][col],568.91,'Epoch',FONTS['label'])
    else:
        label(panel,LAYOUT['title_starts'][col],41.19,f'Target {budget}',FONTS['label'])

def main():
    w,h = LAYOUT['width'],LAYOUT['height']
    root = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                      viewBox=f'0 0 {w} {h}',attrib={'font-family':FONTS['family']})
    node(root,'title').text='Accuracy recovery and observed EBOPs during pruning'
    defs=node(root,'defs')
    node(root,'rect',width=w,height=h,fill=PALETTE['paper'])
    trajectories=read_trajectories(SOURCE_PDF)
    for col in range(len(BUDGETS)):
        for row in range(2):
            start=(col*2+row)*len(METHODS)
            draw_panel(root,defs,col,row,trajectories[start:start+len(METHODS)])
    labels=node(root,'g',id='row-labels')
    label(labels,41.39,203.07,'Accuracy',FONTS['label'],angle=-90)
    label(labels,43.85,434.58,'EBOPs',FONTS['label'],angle=-90)
    ET.indent(root)
    ET.ElementTree(root).write(HERE/'replica.svg',encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
