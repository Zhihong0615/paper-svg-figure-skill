"""Reproduce Figure 13 as editable SVG. Speedups are digitized from the figure."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'Allo': '#1f77b4', 'InTAR': '#ff7f0e', 'FlightLLM': '#2ca02c',
    'LUT-LLM': '#9467bd', 'ink': '#000000', 'paper': '#ffffff', 'legend_edge': '#cccccc',
}
FONTS = {'family': 'DejaVu Sans', 'main': 18.25, 'summary': 19.2}
# Each panel specifies its frame, pixels per speedup unit, and visible ticks.
LAYOUT = {
    'canvas': (958, 503),
    'end-to-end': ((82.07, 21.09, 743.99, 237.76), 15.30, (0, 5, 10)),
    'decoding': ((82.07, 253.17, 743.99, 426.39), 25.75, (0, 2, 4, 6)),
    'end-to-end-mean': ((796.89, 21.72, 936.26, 232.83), 24.15, (0, 2, 4, 6, 8)),
    'decoding-mean': ((796.89, 257.22, 936.26, 448.97), 28.55, (0, 2, 4, 6)),
    'legend': (91.2, 30.2, 454.3, 58.9),
}
METHODS = ('Allo', 'InTAR', 'FlightLLM', 'LUT-LLM')
CONFIGS = ('[32,16]', '[32,64]', '[32,256]', '[128,16]', '[128,64]', '[128,256]')
SPEEDUPS = {
    'end-to-end': [(1, 3.11, 6.17, 9.20), (1, 2.23, 4.14, 7.05),
                   (1, 1.98, 3.27, 6.38), (1, 5.69, 8.84, 10.91),
                   (1, 3.17, 4.95, 8.37), (1, 2.24, 3.55, 6.83)],
    'decoding': [(1, 1.868, 3.33, 6.10), (1, 1.868, 3.37, 6.09),
                 (1, 1.868, 3.09, 6.10), (1, 1.868, 2.63, 6.12),
                 (1, 1.868, 2.81, 6.10), (1, 1.868, 2.95, 6.10)],
    'end-to-end-mean': [(1, 2.85, 4.82, 7.95)],
    'decoding-mean': [(1, 1.87, 3.02, 6.12)],
}


def node(parent, tag, **attrs):
    def value(v):
        return f'{v:.4f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {k.replace('_', '-'): value(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, 'g', id=name)


def rect(parent, x, y, w, h, **style):
    return node(parent, 'rect', x=x, y=y, width=w, height=h, **style)


def label(parent, x, y, content, anchor='middle', size=None, **attrs):
    node(parent, 'text', x=x, y=y, text_anchor=anchor, font_family=FONTS['family'],
         font_size=size or FONTS['main'], **attrs).text = str(content)


def panel(root, key):
    (x, y, right, bottom), scale, ticks = LAYOUT[key]
    summary = key.endswith('-mean')
    decoding = key.startswith('decoding')
    g = group(root, key)
    rows = SPEEDUPS[key]
    width = (right-x) / (6 if summary else 5*len(rows)+1)
    centers = [x + (3+5*i)*width for i in range(len(rows))]
    bars = group(g, key+'-bars')
    for i, (center, values) in enumerate(zip(centers, rows)):
        cluster = group(bars, f'{key}-group-{i+1}')
        for j, (method, speed) in enumerate(zip(METHODS, values)):
            rect(cluster, center+(j-2)*width, bottom-speed*scale, width, speed*scale,
                 fill=PALETTE[method], stroke=PALETTE['ink'], stroke_width=1.85)
    axes = group(g, key+'-axes')
    rect(axes, x, y, right-x, bottom-y, fill='none', stroke='black', stroke_width=1.52)
    for tick in ticks:
        ty = bottom-tick*scale
        node(axes, 'line', x1=x-6.6, y1=ty, x2=x, y2=ty, stroke='black', stroke_width=1.52)
        label(axes, x-(13.5 if summary else 12.9), ty+(7.3 if summary else 6.8), tick, 'end', FONTS['summary' if summary else 'main'])
    for i, center in enumerate(centers):
        node(axes, 'line', x1=center, y1=bottom, x2=center, y2=bottom+6.5,
                 stroke='black', stroke_width=1.52)
        if decoding:
            label(axes, center, 477.2 if summary else 453.2,
                  'Geomean' if summary else CONFIGS[i], size=FONTS['summary' if summary else 'main'])
    if not summary:
        title = 'Decoding Speedup' if decoding else 'End-to-End Speedup'
        tx = 46.4 if decoding else 34.6
        ty = (y+bottom)/2 + .5
        label(axes, tx, ty, title, transform=f'rotate(-90 {tx} {ty})')
        if decoding:
            label(axes, (x+right)/2, 478.1, 'Inference Config ([input len, output len])')


def legend(root):
    g = group(root, 'method-legend')
    rect(g, *LAYOUT['legend'], rx=4, fill='white', fill_opacity=.8,
         stroke=PALETTE['legend_edge'], stroke_opacity=.8, stroke_width=1.8)
    for method, x, y in zip(METHODS, (98.5, 98.5, 237.8, 412.3), (38.45, 65.1, 38.45, 38.45)):
        rect(g, x, y, 36.5, 12.8, fill=PALETTE[method], stroke='black', stroke_width=1.85)
        label(g, x+51.1, y+13.15, method, 'start')


def main():
    w, h = LAYOUT['canvas']
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(w), height=str(h),
                     viewBox=f'0 0 {w} {h}')
    node(svg, 'title').text = 'End-to-end and decoding speedups of FPGA accelerators'
    rect(svg, 0, 0, w, h, fill=PALETTE['paper'])
    for key in SPEEDUPS:
        panel(svg, key)
    legend(svg)
    ET.indent(svg, space='  ')
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'), encoding='utf-8',
                              xml_declaration=True)


if __name__ == '__main__':
    main()
