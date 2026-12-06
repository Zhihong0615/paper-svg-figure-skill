"""Recreate the four resource-cost panels of EagerlyElastic, Fig. 6."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper='#ffffff', ink='#000000', LUT='#1f77b4', FF='#ff7f0e',
               grid='#b0b0b0', divider='#999999', legend_edge='#cccccc')
FONTS = dict(family='DejaVu Sans', title=28.8, axis=21, tick=17, cost=22, shared=28.8)
LAYOUT = dict(width=911, height=776, left=(124.22, 572.73), top=(57.34, 451.56),
              panel_width=299.05, panel_height=225.25, marker=15.0, line=3.2)

# The last sample in each series repeats an n value with buffering enabled.
# Resource costs are digitized relative to the Base configuration in each panel.
PANELS = [
    dict(name='Single Loop', slug='single-loop', x_ticks=[137.06,191.70,246.37,301.06,355.70,410.37],
         grid_y=[272.89,218.22,163.50,108.98], n=4, base=273.0, unit=547.3,
         ticks=[1,1.1,1.2,1.3], decimals=1, divider=382.3, caption=243,
         lut=[1,1.017,1.097,1.115,1.134,1.342], ff=[1,1.038,1.071,1.088,1.106,1.377]),
    dict(name='Subdiagonal', slug='subdiagonal', x_ticks=[585.64,606.52,625.79,645.17,664.39,683.70,703,722.31,741.61,760.84,780.21,799.49,818.74,838.09,858.95],
         grid_y=[269.63,215.03,160.36,107.29], n=13, base=269.7, unit=216.7,
         ticks=[1,1.25,1.5,1.75], decimals=2, divider=848.6, caption=711,
         lut=[1,.984,.992,1.029,1.024,1.008,1.038,1.034,1.066,1.066,1.053,1.056,1.059,1.076,1.803],
         ff=[1,1.008,1.015,1.022,1.03,1.039,1.045,1.055,1.059,1.059,1.067,1.075,1.083,1.088,1.936]),
    dict(name='Collision', slug='collision', x_ticks=[137.06,183.67,228.68,273.70,318.71,363.73,410.37],
         grid_y=[657.57,596.45,536.80,477.39], n=5, base=657.7, unit=301.0,
         ticks=[1,1.2,1.4,1.6], decimals=1, divider=385.4, caption=247.7,
         lut=[1,.97,1.007,1.029,1.06,1.059,1.338], ff=[1,1.011,1.032,1.048,1.06,1.07,1.655]),
    dict(name='Sparse Transformed', slug='sparse-transformed', x_ticks=[585.64,640.31,694.95,749.64,804.31,858.95],
         grid_y=[665.55,606.07,546.51,487.02], n=4, base=665.9, unit=298.3,
         ticks=[1,1.2,1.4,1.6], decimals=1, divider=830.82, caption=691.5,
         lut=[1,.995,1.026,1.014,1.022,1.336], ff=[1,1.012,1.024,1.029,1.034,1.687]),
]

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent,'g',id=name)

def line(parent,x1,y1,x2,y2,color,width,**attrs):
    return node(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width,**attrs)

# Measured character advances at a 20-unit design size preserve the spacing
# of the printed labels. New strings use the selected font’s own metrics.
TYPESETTING = {
    '1.0': (-34.19, 0.46, 1.1, 1.08, [0.0, 11.47, 17.76]),
    '1.1': (-34.39, 0.85, 1.13, 1.1, [0.0, 11.25, 17.45]),
    '1.2': (-34.29, 0.72, 1.11, 1.09, [0.0, 11.42, 17.63]),
    '1.3': (-34.25, 0.71, 1.11, 1.08, [0.0, 11.39, 17.63]),
    'Base': (-21.82, 0.33, 0.92, 0.86, [0.0, 11.41, 23.43, 33.63]),
    '1': (-5.84, 0.5, 0.88, 0.88, [0.0]),
    '2': (-5.19, 0.51, 0.88, 0.87, [0.0]),
    '3': (-5.67, 0.32, 0.89, 0.86, [0.0]),
    '4': (-5.83, 0.21, 0.89, 0.85, [0.0]),
    'LUT': (-0.23, -0.09, 1.11, 1.09, [0.0, 8.72, 23.41]),
    'FF': (-0.34, -0.45, 1.14, 1.09, [0.0, 9.85]),
    'Single Loop': (-78.13, -0.01, 1.33, 1.43, [0.0, 12.77, 18.29, 30.95, 43.71, 49.24, 61.95, 67.95, 78.8, 91.05, 103.33]),
    'Eager Loop Re-entry Count (n),': (-156.6, -0.08, 1.0, 1.0, [0.0, 12.86, 25.39, 38.27, 50.59, 59.27, 65.27, 76.15, 88.45, 100.62, 113.74, 119.74, 133.16, 145.4, 152.86, 165.14, 177.85, 185.71, 193.92, 206.32, 212.32, 226.33, 238.42, 251.14, 263.77, 272.2, 278.2, 285.96, 298.61, 306.48]),
    'No Buffering': (-63.32, 0.2, 1.0, 1.02, [0.0, 15.15, 27.75, 33.75, 47.61, 60.41, 67.53, 74.98, 87.3, 95.57, 101.17, 113.97]),
    'Buf.': (-18.56, 0.14, 1.01, 1.01, [0.0, 12.01, 24.65, 30.55]),
    '1.00': (-48.4, -0.85, 1.1, 1.08, [0.0, 11.49, 17.75, 30.56]),
    '1.25': (-48.34, 0.26, 1.09, 1.1, [0.0, 11.56, 17.99, 30.95]),
    '1.50': (-48.38, -0.34, 1.1, 1.09, [0.0, 11.48, 17.89, 30.56]),
    '1.75': (-48.42, 0.75, 1.11, 1.1, [0.0, 11.41, 17.73, 30.4]),
    '5': (-5.6, 0.54, 0.89, 0.86, [0.0]),
    '6': (-5.25, 0.5, 0.87, 0.86, [0.0]),
    '7': (-5.6, 0.45, 0.9, 0.87, [0.0]),
    '8': (-5.72, 0.24, 0.88, 0.86, [0.0]),
    '9': (-5.82, 0.29, 0.88, 0.86, [0.0]),
    '10': (-12.75, 0.46, 0.86, 0.87, [0.0, 11.41]),
    '11': (-13.02, 0.5, 0.87, 0.88, [0.0, 11.04]),
    '12': (-13.34, 0.5, 0.89, 0.87, [0.0, 11.16]),
    '13': (-12.68, 0.36, 0.96, 0.87, [0.0, 10.29]),
    'Subdiagonal': (-82.64, 0.01, 1.33, 1.43, [0.0, 11.45, 24.15, 36.83, 49.62, 55.13, 67.38, 80.03, 92.35, 105.01, 117.31]),
    '1.4': (-34.17, 0.34, 1.12, 1.1, [0.0, 11.29, 17.53]),
    '1.6': (-34.08, 0.02, 1.1, 1.09, [0.0, 11.44, 17.91]),
    'Collision': (-55.64, -0.16, 1.33, 1.42, [0.0, 12.66, 24.97, 30.6, 36.21, 41.74, 52.36, 57.82, 70.12]),
    'Sparse Transformed': (-134.15, -0.17, 1.33, 1.41, [0.0, 12.75, 25.42, 37.67, 45.99, 56.53, 69.45, 75.45, 84.74, 92.98, 105.22, 117.95, 128.42, 135.53, 147.91, 155.9, 175.45, 187.87]),
    'Normalized Resource Cost': (-176.22, -0.29, 1.33, 1.41, [0.0, 15.06, 27.42, 35.41, 55.02, 67.36, 72.99, 78.5, 89.05, 101.47, 114.51, 120.51, 133.64, 146.13, 156.64, 168.91, 181.68, 189.49, 200.51, 213.25, 219.25, 233.14, 245.5, 256.07]),
}

def label(parent, content, x, y, role, anchor='middle', rotation=0):
    content = str(content)
    transform = f'translate({x} {y}) rotate({rotation})'
    attrs = dict(font_family=FONTS['family'], font_size=FONTS[role], text_anchor=anchor)
    if content in TYPESETTING:
        dx, dy, sx, sy, advances = TYPESETTING[content]
        transform += f' translate({dx-.15} {dy-.05}) scale({sx} {sy})'
        attrs.update(font_size=20, text_anchor='start', x=' '.join(map(str, advances)))
    node(parent, 'text', transform=transform, **attrs).text = content

def marker(parent, x, y, series):
    size=LAYOUT['marker']
    if series=='LUT':
        node(parent,'circle',cx=x,cy=y,r=size*.52,fill=PALETTE[series])
    else:
        node(parent,'rect',x=x-size/2,y=y-size/2,width=size,height=size,fill=PALETTE[series])

def legend(panel,x,y,slug):
    g=group(panel,slug+'-legend')
    node(g,'rect',x=x,y=y,width=122.2,height=73.8,rx=4.6,fill=PALETTE['paper'],
         fill_opacity=.8,stroke=PALETTE['legend_edge'],stroke_width=1.6)
    for i,s in enumerate(('LUT','FF')):
        cy=y+18.4+i*33.8
        line(g,x+7.6,cy,x+54.4,cy,PALETTE[s],3.2)
        marker(g,x+31,cy+.85,s)
        label(g,s,x+72,cy+8.2,'cost','start')

def draw_panel(root, p, col, row):
    slug=p['slug']
    panel=group(root,slug)
    x,y=LAYOUT['left'][col],LAYOUT['top'][row]
    w,h=LAYOUT['panel_width'],LAYOUT['panel_height']
    bottom=y+h
    xs=p['x_ticks']
    def cy(cost):
        return p['base']-(cost-1)*p['unit']
    axes=group(panel,slug+'-axes')
    for v, yy in zip(p['ticks'],p['grid_y']):
        line(axes,x,yy,x+w,yy,PALETTE['grid'],1.15,stroke_dasharray='6.30 3.18')
        line(axes,x-8,yy,x,yy,PALETTE['ink'],1.6)
        label(axes,f"{v:.{p['decimals']}f}",x-16.5,yy+8.6,'cost','end')
    for xx,t in zip(xs,['Base',*range(1,p['n']+1),p['n']]):
        line(axes,xx,bottom,xx,bottom+8,PALETTE['ink'],1.6)
        label(axes,t,xx,bottom+27.6,'tick')
    line(axes,p['divider'],y,p['divider'],bottom+46,PALETTE['divider'],3.2,
         stroke_dasharray='12.4 5.35',stroke_dashoffset=9)
    node(axes,'rect',x=x,y=y,width=w,height=h,fill='none',stroke=PALETTE['ink'],stroke_width=1.8)
    for s in ('LUT','FF'):
        g=group(panel,slug+'-'+s)
        points=list(zip(xs,map(cy,p[s.lower()])))
        node(g,'polyline',points=' '.join(f'{a:.3f},{b:.3f}' for a,b in points), transform='translate(-1.05 -.85)',
             fill='none',stroke=PALETTE[s],stroke_width=LAYOUT['line'],stroke_linejoin='round')
        for a,b in points:
            marker(g,a,b,s)
    legend(panel,x+11,y+11.3,slug)
    label(panel,p['name'],x+w/2,y-13.8,'title')
    label(panel,'Eager Loop Re-entry Count (n),',p['caption'],bottom+49.1,'axis')
    label(panel,'No Buffering',p['caption'],bottom+73.1,'axis')
    label(panel,'Buf.',xs[-1]+4.5 if not col else xs[-1]+(4.5 if row else 14),bottom+61.9,'axis')

def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    node(root,'rect',width=w,height=h,fill=PALETTE['paper'])
    defs=node(root,'defs')
    filt=node(defs,'filter',id='print-softening',x='-5%',y='-5%',width='110%',height='110%',color_interpolation_filters='sRGB')
    node(filt,'feGaussianBlur',stdDeviation='.78')
    art=node(root,'g',id='resource-cost',filter='url(#print-softening)')
    for i,p in enumerate(PANELS):
        draw_panel(art,p,i%2,i//2)
    label(art,'Normalized Resource Cost',43,363,'shared',rotation=-90)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
