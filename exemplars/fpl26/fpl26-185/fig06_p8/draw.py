"""Generate the editable vector replica of the five MXFP throughput plots."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'ink': '#000000', 'grid': '#d3d3d3',
    'baseline': '#e66987', 'proposed': '#15627e', 'highlight': '#e9e9e9',
    'muted_ink': '#353535', 'muted_proposed': '#437a8e',
    'muted_baseline': '#d77f94', 'muted_grid': '#cacaca', 'legend_frame': '#545454',
}
FONTS = {'family': 'Liberation Sans', 'heading': 30.45, 'x_tick': 27.1,
         'y_tick': 23.7, 'axis': 28.65, 'legend': 25.35}
LAYOUT = {'width': 1031, 'height': 672, 'columns': (94.0, 404.5, 715.0),
          'rows': (21.05, 341.0), 'plot_width': 293.8, 'plot_height': 237.95,
          'x_step': 13.92, 'y_step': 10.751, 'radius': 5.05,
          'legend': (714.0, 439.0, 296, 111.6)}

# Digitized marker centers expressed as (array size, throughput in TFLOPS).
COMMON = [(2, .24), (4, .94), (6, 2.12), (7, 2.87), (10, 5.86)]
PANELS = [
    ('E5M2', '15.3', [(2,.12),(4,.66)], COMMON + [(14,9.85)]),
    ('E4M3', '10.5', [(2,.12),(4,.53),(6,1.0)], COMMON + [(14,9.85)]),
    ('E3M2', '9.1', [(2,.14),(4,.69),(6,1.47)], COMMON + [(14,11.42),(16,12.85)]),
    ('E2M3', '1.3', [(2,.25),(4,.90),(6,1.99),(7,2.62),(10,5.32),(14,9.56)],
     COMMON + [(14,11.42),(16,12.85)]),
    ('E2M1', '2.4', COMMON + [(14,8.60)], COMMON + [(14,11.50),(16,15.0),(20,20.69)]),
]
TICKS = range(0, 21, 5)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def line(parent, x, y, xx, yy, color, width, **attrs):
    return element(parent, 'line', x1=x, y1=y, x2=xx, y2=yy,
                   stroke=color, stroke_width=width, **attrs)


def label(parent, x, y, value, role, anchor='middle', **attrs):
    element(parent, 'text', x=x, y=y, text_anchor=anchor,
            font_size=FONTS[role], **attrs).text = str(value)


def series(parent, points, color):
    element(parent, 'polyline', points=' '.join(f'{x:.3f},{y:.3f}' for x,y in points),
            fill='none', stroke=color, stroke_width=3.4, stroke_linejoin='round')
    for x,y in points:
        element(parent, 'circle', cx=x, cy=y, r=LAYOUT['radius'], fill=color)


def panel(svg, defs, index, spec):
    name, gain, baseline, proposed = spec
    row, col = divmod(index, 3)
    x, y = LAYOUT['columns'][col], LAYOUT['rows'][row]
    w, h = LAYOUT['plot_width'], LAYOUT['plot_height']
    bottom = y+h
    def px(n):
        return x+.85+n*LAYOUT['x_step']
    def py(t):
        return bottom-.65-t*LAYOUT['y_step']

    p = group(svg, name)
    box = dict(x=x, y=y, width=w, height=h)
    clip = element(defs, 'clipPath', id=f'clip-{name}')
    element(clip, 'rect', **box)
    shaded = name == 'E5M2'
    element(p, 'rect', **box, fill=PALETTE['highlight' if shaded else 'paper'])
    grid = group(p, f'{name}-grid')
    grid_color = PALETTE['muted_grid' if shaded else 'grid']
    for t in list(TICKS)[1:]:
        line(grid, px(t), y+.7, px(t), bottom, grid_color, 1.7, stroke_dasharray='5.07 5.07')
        line(grid, x+.7, py(t), x+w, py(t), grid_color, 1.7, stroke_dasharray='5.07 5.07')
    data = group(p, f'{name}-data')
    data.set('clip-path', f'url(#clip-{name})')
    for key, samples in [('baseline', baseline), ('proposed', proposed)]:
        color = PALETTE[('muted_' if shaded else '')+key]
        series(group(data, f'{name}-{key}'), [(px(n),py(t)) for n,t in samples], color)
    axes = group(p, f'{name}-axes')
    element(axes, 'rect', **box, fill='none', stroke=PALETTE['ink'], stroke_width=1.73)
    for t in TICKS:
        line(axes, px(t), bottom, px(t), bottom+9.6, '#444444', 1.7)
        line(axes, x-9.4, py(t), x, py(t), '#444444', 1.7)
        label(axes, px(t), bottom+42, t, 'x_tick')
        if col == 0:
            label(axes, x-14.1, py(t)+8.45, t, 'y_tick', 'end')
    label(axes, x+w/2, bottom+72.15, 'N', 'axis')
    if col == 0:
        label(axes, 0, 0, 'TFLOPS', 'axis', transform=f'translate(40.8 {y+h/2}) rotate(-90)')
    note = group(p, f'{name}-annotation')
    note.attrib.update({'font-weight':'bold','fill':PALETTE['muted_ink' if shaded else 'ink']})
    center = x+(93.85 if len(gain)==4 else 85.1)
    label(note, center, y+41.3+1.45*row, name, 'heading')
    label(note, center, y+80.9+1.45*row, f'{gain}x perf.', 'heading')


def legend(svg):
    g = group(svg, 'legend')
    x,y,w,h = LAYOUT['legend']
    element(g, 'rect', x=x,y=y,width=w,height=h,fill=PALETTE['paper'],
            stroke=PALETTE['legend_frame'], stroke_width=1.7)
    for yy, key, title in [(467.4,'baseline','Baseline DSP'), (522.3,'proposed','Our Proposed DSP')]:
        color = PALETTE[key]
        line(g,x+9.4,yy,x+60,yy,color,3.4)
        element(g,'circle',cx=x+34.8,cy=yy,r=LAYOUT['radius'],fill=color)
        label(g,x+68.5,yy+10,title,'legend','start')


def main():
    w,h = LAYOUT['width'],LAYOUT['height']
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(w), height=str(h),
                     viewBox=f'0 0 {w} {h}', attrib={'font-family': FONTS['family']})
    element(svg, 'title').text = 'Systolic array throughput by MXFP format'
    defs = element(svg,'defs')
    element(svg, 'rect', width=w,height=h,fill=PALETTE['paper'])
    for i, spec in enumerate(PANELS):
        panel(svg,defs,i,spec)
    legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'), encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    main()
