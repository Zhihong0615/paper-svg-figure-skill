"""Build the two-board throughput figure from editable SVG primitives."""
from math import log10
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    'paper': '#ffffff', 'ink': '#000000', 'pynq': '#1f77b4',
    'manager': '#2ca02c', 'icap100': '#d62728', 'icap200': '#ff7f0e',
    'icap400': '#9467bd',
}
FONTS = {'serif': 'Nimbus Roman', 'serif_alternate': 'Liberation Serif'}
LAYOUT = {
    'canvas': (1068, 828), 'top': 291.3, 'bottom': 644.96,
    'panels': {'Z1': (201.88, 590.3), 'KV260': (620.26, 1008.7)},
    'log_origin': 538.56, 'decade': 108.97,
    'axis_width': 2, 'curve_width': 4.05, 'marker_radius': 10.15,
}
METHODS = {
    'pynq': ('PCAP (PYNQ)', 'circle', 62.25, 127.4, 110.7),
    'manager': ('PCAP (fpga_manager)', 'square', 62.25, 170.55, 110.7),
    'icap100': ('ICAP @100 MHz', 'triangle', 449.45, 127.4, 498.4),
    'icap200': ('ICAP @200 MHz', 'triangle', 449.45, 170.55, 498.4),
    'icap400': ('ICAP @400 MHz', 'triangle', 779.2, 127.4, 828.15),
}
# Measured display coordinates retain the near-coincident bitstream samples.
SERIES = {
    'Z1': {
        'x': [219.5, 284.0, 323.45, 323.85, 363.1, 388.4, 571.7],
        'pynq': [628.94, 609.27, 597.05, 585.19, 624.25, 581.7, 609.0],
        'manager': [461.36, 460.71, 458.34, 460.21, 456.66, 455.8, 454.87],
        'icap100': [408.91, 397.6, 394.34, 395.27, 394.45, 391.06, 390.08],
        'icap200': [382.3, 368.9, 368.0, 365.62, 363.35, 362.2, 360.2],
    },
    'KV260': {
        'x': [638, 650, 664, 669.8, 695.7, 701.6, 731.7, 758.25, 987.25, 990.05],
        'pynq': [551.7, 554.15, 547.3, 531.0, 533.15, 534.2, 532.67, 515.33, 526.0, 545.5],
        'manager': [391.0, 390.4, 389.1, 388.1, 388.3, 387.4, 398.0, 384.93, 382.67, 382.45],
        'icap200': [369.5, 363.4, 359.4, 359.0, 352.1, 350.74, 346.14, 344.07, 330.96, 330.5],
        'icap400': [360.05, 353.9, 349.1, 346.3, 339.2, 337.29, 331.06, 326.5, 308.4],
    },
}

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})

def group(parent, name):
    return node(parent, 'g', id=name)

def label(parent, value, x, y, size, anchor='start', **attrs):
    node(parent, 'text', x=x, y=y, font_size=size, text_anchor=anchor, **attrs).text = value

def line(parent, x1, y1, x2, y2, width, color='ink'):
    node(parent, 'line', x1=x1, y1=y1, x2=x2, y2=y2,
         stroke=PALETTE[color], stroke_width=width)

def marker(parent, method, x, y):
    shape = METHODS[method][1]
    r = LAYOUT['marker_radius']
    color = PALETTE[method]
    if shape == 'circle':
        node(parent, 'circle', cx=x, cy=y, r=r, fill=color)
    elif shape == 'square':
        node(parent, 'rect', x=x-r, y=y-r, width=2*r, height=2*r, fill=color)
    else:
        node(parent, 'polygon', points=f'{x},{y-12.65} {x-11.55},{y+9.95} {x+11.55},{y+9.95}', fill=color)

def legend(parent):
    g = group(parent, 'legend')
    for method, (name, _, x, y, tx) in METHODS.items():
        entry = group(g, f'legend-{method}')
        line(entry, x-26.4, y, x+26.4, y, LAYOUT['curve_width'], method)
        marker(entry, method, x, y)
        if method.startswith('icap'):
            label(entry, name, tx-.3, y+10.65, 30.5, font_family=FONTS['serif_alternate'])
        else:
            label(entry, name, tx+.65, y+10.65-(.3 if method == 'manager' else 0),
                  30.7 if method == 'manager' else 30.5)

def panel(parent, board):
    g = group(parent, 'panel-'+board)
    axis = group(g, 'axes-'+board)
    left, right = LAYOUT['panels'][board]
    bottom = LAYOUT['bottom']
    line(axis, left, LAYOUT['top'], left, bottom+1, LAYOUT['axis_width'])
    line(axis, left, bottom, right, bottom, LAYOUT['axis_width'])
    for power in range(4):
        for multiplier in range(1, 10):
            y = LAYOUT['log_origin'] - LAYOUT['decade']*(power-1+log10(multiplier))
            if LAYOUT['top'] <= y <= bottom:
                major = multiplier == 1
                line(axis, left-(12.2 if major else 8.1), y, left, y, 2 if major else 1.6)
                if major and board == 'Z1':
                    label(axis, '10', 158.85, y+12.05, 32.1, 'end')
                    label(axis, str(power), 159.3, y-.1, 23.4)
    ticks = ([(361, '2'), (550.55, '4')] if board == 'Z1' else
             [(699.55, '2.5'), (831.85, '5.0'), (964, '7.5')])
    for x, value in ticks:
        line(axis, x, bottom, x, bottom+12.2, 2)
        label(axis, value, x, 693.85, 32.3, 'middle')
    label(g, board, (left+right)/2-.7, 280, 36.8, 'middle')
    data = SERIES[board]
    for method, ys in data.items():
        if method == 'x':
            continue
        trace = group(g, f'{board}-{method}')
        points = list(zip(data['x'], ys))
        node(trace, 'polyline', points=' '.join(f'{x},{y}' for x,y in points),
             fill='none', stroke=PALETTE[method], stroke_width=LAYOUT['curve_width'])
        for x,y in points:
            marker(trace, method, x, y)

def main():
    w,h = LAYOUT['canvas']
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(w), height=str(h),
                     viewBox=f'0 0 {w} {h}', attrib={'font-family': FONTS['serif']})
    node(svg, 'title').text = 'End-to-end reconfiguration throughput by board and bitstream size'
    node(svg, 'rect', width=w, height=h, fill=PALETTE['paper'])
    context = group(svg, 'page-text-fragment')
    clip = node(node(svg, 'defs'), 'clipPath', id='page-crop')
    node(clip, 'rect', x=0, y=20, width=w, height=12)
    clipped = node(context, 'g', clip_path='url(#page-crop)')
    label(clipped, 'g', 301, 19, 41)
    label(clipped, 'p', 838, 19, 41)
    label(context, 'limits.', 20.1, 68.85, 41.4)
    legend(svg)
    for board in SERIES:
        panel(svg, board)
    labels = group(svg, 'axis-labels')
    label(labels, 'Bitstream size (MB)', 543.35, 800.05, 36.7, 'middle')
    label(labels, 'Throughput (MB/s)', 0, 0, 36.6, 'middle', font_family=FONTS['serif_alternate'], transform='translate(103 468.6) rotate(-90)')
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'), encoding='utf-8', xml_declaration=True)

if __name__ == '__main__':
    main()
