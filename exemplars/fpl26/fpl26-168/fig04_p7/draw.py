"""Draw the cropped Fig. 4 in pixel coordinates at its supplied resolution."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(synth="#4C78A8", implementation="#F58518", export="#54A24B",
               other="#B6B7B6", build="#E45756", frame="#00A6A6",
               paper="#FFFFFF", ink="#000000")
FONTS = dict(chart="Liberation Serif", prose="Nimbus Roman",
             tick=35.664, legend=33.435, phase=28.977, title=40.122, body=41.511)
LAYOUT = dict(width=1083, height=505, origin=160.455, minute=23.5278,
              first_row=234.833, row_step=56.502, bar_height=28.251,
              axis_y=369.0, axis_end=982.97, tick_length=13.374,
              stroke=2.229, legend_columns=(96.12, 428.03, 772.06),
              legend_rows=(122.28, 169.64))
# Durations in seconds retain precision underneath the rounded minute labels.
ROWS = [
    ("Z1", [("synth",257), ("implementation",657), ("export",89), ("other",173)]),
    ("KV260", [("synth",335), ("implementation",1141), ("export",176), ("other",203)]),
    ("Sim", [("build",40.3), ("frame",28.9)]),
]
LEGEND = (("synth", "Synth"), ("implementation", "Implementation"),
          ("export", "Bitstream export"), ("other", "Other"),
          ("build", "Verilator build"), ("frame", "1 frame (avg)"))


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, 'g', id=name, **attrs)


def rect(parent, x, y, w, h, color):
    return element(parent, 'rect', x=x, y=y, width=w, height=h, fill=PALETTE[color])


def label(parent, x, y, value, role, anchor='start', color='ink', bold=False):
    node = element(parent, 'text', x=x, y=y, font_size=FONTS[role],
                   text_anchor=anchor, fill=PALETTE[color],
                   font_weight='bold' if bold else 'normal')
    if role in ('phase', 'tick'):
        node.set('font-family', 'Nimbus Roman')
    node.text = str(value)


def context(svg):
    # The supplied crop starts inside the previous paragraph's penultimate line.
    defs = element(svg, 'defs')
    clip = element(defs, 'clipPath', id='paragraph-crop')
    rect(clip, 20, 20, 1043, 60, 'paper')
    g = group(svg, 'paragraph-fragment', clip_path='url(#paragraph-crop)',
              font_family=FONTS['prose'])
    for x, word in zip((20,150.36,214,373.77,549.49,629.31,732.18,837.32,901,990),
                       'against the marginal per-frame cost alone'.split() +
                       ['(29 s)', 'the', 'ratio', 'rises']):
        label(g, x, 20.55, word, 'body')
    for x, word in ((20,'to'), (67.1,'40'), (108.5,'.'), (120.1,'6'),
                    (187.47,'and'), (262.2,'63'), (303.6,'.'), (315.2,'9'),
                    (368.04,'.')):
        label(g, x, 70.62, word, 'body')
    # Fine diagonals reproduce the multiplication sign in the inline math.
    for x in (146.8, 341.9):
        for y1, y2 in ((50, 69), (69, 50)):
            element(g, 'line', x1=x, y1=y1, x2=x+19, y2=y2,
                    stroke=PALETTE['ink'], stroke_width=1.75)


def legend(svg):
    g = group(svg, 'legend')
    for i, (phase, caption) in enumerate(LEGEND):
        x = LAYOUT['legend_columns'][i // 2]
        y = LAYOUT['legend_rows'][i % 2]
        item = group(g, 'key-' + phase)
        rect(item, x, y, 53.496, 23.405, phase)
        label(item, x + 80.24, y + 23.655, caption, 'legend')


def chart(svg):
    x0, unit, axis_y = (LAYOUT[k] for k in ('origin','minute','axis_y'))
    axes = group(svg, 'axes')
    ticks = group(svg, 'tick-labels')
    def line(x1, y1, x2, y2):
        element(axes, 'line', x1=x1, y1=y1, x2=x2, y2=y2,
                stroke=PALETTE['ink'], stroke_width=LAYOUT['stroke'])

    bars = group(svg, 'elapsed-times')
    for i, (name, phases) in enumerate(ROWS):
        y = LAYOUT['first_row'] + i * LAYOUT['row_step']
        row = group(bars, 'row-' + name)
        x = x0
        for phase, seconds in phases:
            width = unit * seconds / 60
            rect(row, x, y - LAYOUT['bar_height']/2, width, LAYOUT['bar_height'], phase)
            x += width
        center = x0
        for phase, seconds in phases:
            width = unit * seconds / 60
            if phase not in ('build', 'frame'):
                label(row, center + width/2, y + 7.17, f'{seconds/60:.1f}m',
                      'phase', 'middle', 'ink' if phase == 'other' else 'paper')
            center += width
        total = sum(s for _, s in phases) / 60
        label(row, x + 7, y + 8.23, f'{total:.1f}m', 'tick', bold=True)
        label(ticks, x0 - 29.25, y + 12.61, name, 'tick', 'end')
        line(x0 - LAYOUT['tick_length'], y, x0, y)
    line(x0, 212.5, x0, axis_y)
    line(x0, axis_y, LAYOUT['axis_end'], axis_y)
    for n in range(0, 31, 5):
        x = x0 + n*unit
        line(x, axis_y, x, axis_y + LAYOUT['tick_length'])
        label(ticks, x, 422.98, n, 'tick', 'middle')
    # Paint axes above the shared origin of the bars.
    svg.remove(axes)
    svg.append(axes)
    label(svg, (x0 + LAYOUT['axis_end'])/2 - 0.25, 476.12, 'Wall-clock time (minutes)',
          'title', 'middle')


def main():
    w, h = LAYOUT['width'], LAYOUT['height']
    svg = ET.Element('svg', dict(xmlns='http://www.w3.org/2000/svg',
                     width=str(w), height=str(h), viewBox=f'0 0 {w} {h}',
                     **{'font-family': FONTS['chart']}))
    rect(svg, 0, 0, w, h, 'paper')
    context(svg)
    legend(svg)
    chart(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),
                              encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    main()
