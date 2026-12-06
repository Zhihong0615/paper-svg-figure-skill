"""Editable schematic of the balanced, pipelined adder tree in KANELÉ Fig. 5."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(ink="#000000", paper="#FFFFFF", activation="#F9CB9C",
               sum="#D9EAD3", register="#F3F3F3", clock="#FFE599",
               time="#3C78D8", time_arrow="#4A86E8")
FONTS = dict(serif="Nimbus Roman", sans="DejaVu Sans", italic="Liberation Sans", hardware="Inter", timing="Lato")
LAYOUT = dict(canvas=(1058, 851), layer_x=146.5, layer_width=642,
              inputs=(229.7, 391, 550, 709.1), input_y=222,
              lut_y=308.66, lut_height=27.22, lut_cells=8, register_y=380.3,
              block_width=122.3, block_height=27.6,
              stages=(((313.7, 624.9), 474.2, 521.2),
                      ((488.85,), 618.85, 665.65)),
              input_taps=(0, 0, -8.7, -6.6), output_y=784.3, timing_y=(314, 451.9, 590))
STROKE = 1.6


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v)
                                       for k, v in attrs.items()})


def group(parent, name):
    return add(parent, 'g', id=name)


def line(parent, x1, y1, x2, y2, width=STROKE, color='ink'):
    add(parent, 'line', x1=x1, y1=y1, x2=x2, y2=y2,
        stroke=PALETTE[color], stroke_width=width)


def arrow(parent, start, tip, color='ink', width=2.4, length=15.5, spread=5.8):
    x, y = tip
    dx, dy = x - start[0], y - start[1]
    norm = hypot(dx, dy)
    ux, uy = dx / norm, dy / norm
    bx, by = x - length * ux, y - length * uy
    line(parent, *start, bx + ux, by + uy, width, color)
    add(parent, 'polygon', points=f'{x},{y} {bx-spread*uy},{by+spread*ux} '
                                  f'{bx+spread*uy},{by-spread*ux}', fill=PALETTE[color])


def label(parent, x, y, words, size, family='sans', color='ink', italic=False, scale=1):
    t = add(parent, 'text', transform=f'translate({x} {y}) scale({scale} 1)',
            font_family=FONTS[family], font_size=size, fill=PALETTE[color],
            font_style='italic' if italic else 'normal')
    t.text = words
    return t


def node(parent, x, y, fill):
    add(parent, 'ellipse', cx=x, cy=y, rx=22.85, ry=22.5,
        fill=PALETTE[fill], stroke=PALETTE['ink'], stroke_width=STROKE)


def block(parent, x, y, fill, h):
    w = LAYOUT['block_width']
    left = x - w / 2
    add(parent, 'rect', x=left, y=y, width=w, height=h, fill=PALETTE[fill],
        stroke=PALETTE['ink'], stroke_width=STROKE, stroke_linejoin='round')
    return left, w, h


def lut(parent, x, y):
    left, w, h = block(parent, x, y, 'paper', LAYOUT['lut_height'])
    for i in range(1, LAYOUT['lut_cells']):
        xx = left + i * w / LAYOUT['lut_cells']
        line(parent, xx, y, xx, y+h)


def register(parent, x, y):
    left, _, h = block(parent, x, y, 'register', LAYOUT['block_height'])
    add(parent, 'polygon', points=f'{left},{y+2.4} {left+27.3},{y+h/2} {left},{y+h-2.4}',
        fill=PALETTE['clock'], stroke=PALETTE['ink'], stroke_width=STROKE,
        stroke_linejoin='round')


def layer(parent, name, top, height, baseline, output=False):
    g = group(parent, name)
    add(g, 'rect', x=LAYOUT['layer_x'], y=top, width=LAYOUT['layer_width'],
        height=height, fill='none', stroke=PALETTE['ink'], stroke_width=3.55,
        stroke_dasharray='27.8 10.25', stroke_linejoin='round')
    label(g, 837.5, baseline+.4, 'Layer', 42.6, scale=.89)
    label(g, 952.4, baseline, 'i', 44, 'italic', italic=True, scale=1.06)
    if output:
        label(g, 971, baseline-1, '+', 36, scale=.9)
        label(g, 1004, baseline, '1', 43, 'italic', italic=True, scale=.83)
    return g


def page_fragment(svg):
    g = group(svg, 'page-header-fragment')
    # The crop includes the descenders of the preceding line.
    defs = add(g, 'defs')
    clip = add(defs, 'clipPath', id='page-crop')
    add(clip, 'rect', x=0, y=20, width=1058, height=10)
    clipped = add(g, 'g', clip_path='url(#page-crop)')
    for x, ch in [(401.8, 'p'), (506.5, 'g'), (642, 'p')]:
        label(clipped, x, 20, ch, 38, 'serif')
    for x, word, size, scale in [(121.5, 'Affects', 38, .985), (238.8, 'pruning', 37.3, 1.055),
                                 (369.2, 'warmup', 37.6, 1.05), (507.9, 'rate', 38, 1.023)]:
        label(g, x, 65.2, word, size, 'serif', scale=scale)
    line(g, 20, 86.32, 1038, 86.32, 3.15)


def draw():
    w, h = LAYOUT['canvas']
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg',
                     width=str(w), height=str(h), viewBox=f'0 0 {w} {h}')
    add(root, 'title').text = 'Balanced, pipelined adder tree'
    add(root, 'rect', width=w, height=h, fill=PALETTE['paper'])
    defs = add(root, 'defs')
    softness = add(defs, 'filter', id='printed-edge', x='-1%', y='-1%', width='102%', height='102%')
    add(softness, 'feGaussianBlur', stdDeviation=.33)
    svg = add(root, 'g', id='printed-figure', filter='url(#printed-edge)')
    page_fragment(svg)
    source = layer(svg, 'input-layer', 179.2, 87.9, 237.8)
    dest = layer(svg, 'output-layer', 739.6, 88.6, 799.8, True)
    xs = LAYOUT['inputs']
    y = LAYOUT['register_y']
    for i, x in enumerate(xs):
        node(source, x, LAYOUT['input_y'], 'activation')
        lane = group(svg, f'lookup-lane-{i+1}')
        ly = LAYOUT['lut_y']
        arrow(lane, (x, LAYOUT['input_y']+22.5), (x, ly))
        lut(lane, x, ly)
        arrow(lane, (x, ly+LAYOUT['lut_height']), (x, y))
        register(lane, x, y)
    labels = group(svg, 'hardware-labels')
    label(labels, 57.2, 335.4, 'LUTs', 35, 'hardware', scale=.92)
    label(labels, 57.3, 401.2, 'FFs', 35.5, 'hardware', scale=.88)

    sources = [x + tap for x, tap in zip(xs, LAYOUT['input_taps'])]
    for level, (centers, cy, register_top) in enumerate(LAYOUT['stages'], 1):
        stage = group(svg, f'reduction-stage-{level}')
        for i, x in enumerate(centers):
            for src in sources[2*i:2*i+2]:
                arrow(stage, (src, y+LAYOUT['block_height']), (x, cy-22.5))
            node(stage, x, cy, 'sum')
            line(stage, x-22.85, cy, x+22.85, cy)
            line(stage, x, cy-22.5, x, cy+22.5)
            arrow(stage, (x, cy+22.5), (x, register_top))
            register(stage, x, register_top)
        sources, y = centers, register_top
    x, = sources
    oy = LAYOUT['output_y']
    arrow(dest, (x, y+LAYOUT['block_height']), (x, oy-22.5))
    node(dest, x, oy, 'activation')
    timing = group(svg, 'cycle-delays')
    for top in LAYOUT['timing_y']:
        arrow(timing, (820.95, top), (820.95, top+93.4), 'time_arrow', 1.7, 11.8, 4.1)
        label(timing, 842.9, top+60.85, '1', 41, color='time', scale=.945)
        label(timing, 875.2, top+61.55, 'cycle', 46.8, 'timing', 'time', scale=.945)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),
                              encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    draw()
