"""Rebuild Figure 9 with editable SVG text and chart geometry. Python 3.9+."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'paper': '#FFFFFF', 'ink': '#000000', 'divider': '#656665',
    'STO-4G': '#E8B73E', 'STO-5G': '#CF3D3A', 'STO-6G': '#173FD4',
    'Primitive': '#4C4C4C',
}
FONTS = {'serif': 'Nimbus Roman', 'math': 'DejaVu Serif'}
LAYOUT = {
    'width': 1009, 'height': 1295, 'left': 123.21, 'right': 986.84,
    'top': 56.38, 'plot_height': 310.26, 'panel_step': 408.985,
    'zero': 353.91, 'pixels_per_unit': 425.014, 'tick': 12.398,
    'axis_stroke': 2.066, 'series_stroke': 4.133, 'marker_radius': 6.199,
}
DEGREES = ('STO-4G', 'STO-5G', 'STO-6G')
TICKS = {0: 'ss|ss', 3: 'pp|ss', 8: 'dd|ss', 12: 'pp|pp',
         17: 'dd|pp', 20: 'dd|dd'}
GROUPS = [(0, 7, '1, 2'), (8, 15, '3'), (16, 20, '4, 5')]
PANELS = [
    ('cpu', '(a) SORCERI (solid) vs libint on 64-core CPU (dotted)'),
    ('gpu', '(b) SORCERI (solid) vs libintx on A40 GPU (dotted)'),
    ('seri', '(c) SORCERI (solid) vs SERI (dotted)'),
]

# Primitive GERIS/W, digitized from the plotted coordinates in the paper.
SORCERI = {
    'STO-4G': (
        0.02396, 0.07217, 0.14001, 0.19573, 0.19574, 0.42052, 0.42243,
        0.58258, 0.25324, 0.25728, 0.36472, 0.37648, 0.35055, 0.41884,
        0.41934, 0.44379, 0.33437, 0.38094, 0.39388, 0.49709, 0.52702,
    ),
    'STO-5G': (
        0.0241, 0.07333, 0.1424, 0.19985, 0.196, 0.4264, 0.42561,
        0.58402, 0.25472, 0.26177, 0.36784, 0.37964, 0.35337, 0.42141,
        0.42497, 0.44619, 0.33281, 0.4121, 0.40737, 0.50813, 0.54056,
    ),
    'STO-6G': (
        0.02408, 0.07215, 0.13996, 0.1969, 0.19578, 0.42063, 0.42499,
        0.58525, 0.25704, 0.2598, 0.3703, 0.38176, 0.35387, 0.42802,
        0.42324, 0.4486, 0.33218, 0.40121, 0.412, 0.50012, 0.54227,
    ),
}
CPU = {
    'STO-4G': (
        0.00568, 0.0116, 0.01979, 0.03028, 0.0285, 0.05088, 0.04903,
        0.0699, 0.07205, 0.05793, 0.08692, 0.07399, 0.11573, 0.09044,
        0.06391, 0.09341, 0.05706, 0.09132, 0.08125, 0.08801, 0.05353,
    ),
    'STO-5G': (
        0.00586, 0.01135, 0.01964, 0.02972, 0.02838, 0.05348, 0.0481,
        0.06303, 0.08178, 0.05654, 0.09334, 0.08067, 0.1113, 0.07048,
        0.07016, 0.10692, 0.07526, 0.10618, 0.07193, 0.07548, 0.06322,
    ),
    'STO-6G': (
        0.00419, 0.01079, 0.01773, 0.02505, 0.02572, 0.04664, 0.04354,
        0.06047, 0.06589, 0.05061, 0.08175, 0.0791, 0.11037, 0.08748,
        0.06286, 0.09168, 0.06427, 0.08899, 0.07794, 0.07414, 0.06823,
    ),
}
GPU = {
    'STO-4G': (
        0.03815, 0.07211, 0.10102, 0.14259, 0.13493, 0.1698, 0.15701,
        0.214, 0.18996, 0.14267, 0.23802, 0.1985, 0.18449, 0.23138,
        0.1876, 0.19953, 0.19961, 0.20674, 0.1414, 0.1382, 0.10403,
    ),
    'STO-5G': (
        0.03773, 0.07287, 0.10286, 0.14886, 0.13622, 0.18532, 0.16223,
        0.22597, 0.21672, 0.14534, 0.25814, 0.20661, 0.1909, 0.26055,
        0.19725, 0.21315, 0.21993, 0.22888, 0.14682, 0.14726, 0.10799,
    ),
    'STO-6G': (
        0.03725, 0.07334, 0.10518, 0.15317, 0.13814, 0.19468, 0.16545,
        0.23412, 0.23568, 0.14752, 0.26833, 0.21158, 0.19194, 0.28009,
        0.20376, 0.22201, 0.23081, 0.24377, 0.14976, 0.15285, 0.11041,
    ),
}
SERI = {
    'Primitive': (
        0.04281, 0.1146, 0.21196, 0.26118, 0.23118, 0.37941, 0.45711,
        0.3961, 0.38431, 0.19979, 0.32729, 0.18075, 0.17191, 0.36456,
        0.37832, 0.31825, 0.39481, 0.32827, 0.3065, 0.40525, 0.27724,
    ),
}


def element(parent, tag, **attrs):
    """Translate Python-style attributes to SVG presentation attributes."""
    def fmt(value):
        return f'{value:.4f}'.rstrip('0').rstrip('.') if isinstance(value, float) else str(value)
    return ET.SubElement(parent, tag, {k.replace('_', '-'): fmt(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, 'g', id=name, **attrs)


def line(parent, x1, y1, x2, y2, color, width, **attrs):
    return element(parent, 'line', x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=color, stroke_width=width, **attrs)


def label(parent, x, y, text, size=32.938, anchor='start', **attrs):
    node = element(parent, 'text', x=x, y=y, font_size=size, text_anchor=anchor, **attrs)
    node.text = text
    return node


def x_at(index):
    # One category of padding at either end.
    count = len(next(iter(SORCERI.values())))
    return LAYOUT['left'] + (index + 1) * (LAYOUT['right'] - LAYOUT['left']) / (count + 1)


def y_at(value):
    return LAYOUT['zero'] - value * LAYOUT['pixels_per_unit']


# Advance widths of the original Times-compatible typesetting, in em units.
# Explicit positioning preserves TeX spacing across SVG font engines.
ADVANCE = dict(zip(
    ' abcdefgijlmnoprstvx-/().0123456ACEGIOPRSTUW|[]',
    (.25,.443,.5,.443,.5,.443,.332,.5,.277,.277,.277,.777,.5,.5,.5,
     .332,.388,.277,.5,.5,.332,.277,.332,.332,.25,.5,.5,.5,.5,.5,.5,.5,
     .722,.666,.610,.721,.332,.721,.555,.666,.555,.610,.721,.943,.339,.332,.332),
))
KERNING = {'Wa': -.08, 'P.': -.111, 'TO': -.018}


def typeset(parent, x, y, text, size=32.938, centered=False, **attrs):
    positions = []
    advance = 0
    for i, char in enumerate(text):
        positions.append(advance)
        advance += size * (ADVANCE.get(char, .5) + KERNING.get(text[i:i+2], 0))
    if centered:
        x -= advance / 2
    offsets = ' '.join(f'{x+v:.3f}' for v in positions)
    return label(parent, offsets, y, text, size, **attrs)


def axes(parent, name, last):
    g = group(parent, f'{name}-axes')
    left, right, top = (LAYOUT[k] for k in ('left', 'right', 'top'))
    bottom = top + LAYOUT['plot_height']
    ink, width, tick = PALETTE['ink'], LAYOUT['axis_stroke'], LAYOUT['tick']
    for start, _, _ in GROUPS[1:]:
        x = x_at(start - 0.5)
        line(g, x, bottom, x, top, PALETTE['divider'], 4.133, stroke_dasharray='4.133 6.819')
    element(g, 'rect', x=left, y=top, width=right-left, height=bottom-top,
            fill='none', stroke=ink, stroke_width=width)
    for i in range(4):
        value = i * 0.2
        y = y_at(value)
        line(g, left, y, left+tick, y, ink, width)
        line(g, right-tick, y, right, y, ink, width)
        label(g, 66.68, y+11.17, f'{value:.1f}', letter_spacing=0.46)
    for i, quartet in TICKS.items():
        x = x_at(i)
        line(g, x, bottom, x, bottom-tick, ink, width)
        if last:
            typeset(g, x, bottom+36.42, f'[{quartet}]', 28.82, centered=True)
    typeset(g, 0, 0, 'Perf / Watt (P. GERIS/W)',
          transform='translate(43.02 380.83) rotate(-90)')


def draw_series(parent, panel, system, data, dotted=False):
    w = LAYOUT['series_stroke']
    for degree, values in data.items():
        g = group(parent, f'{panel}-{system}-{degree}')
        color = PALETTE[degree]
        points = [(x_at(i), y_at(v)) for i, v in enumerate(values)]
        style = {'stroke_dasharray': '4.133 6.819'} if dotted else {}
        element(g, 'polyline', fill='none', stroke=color, stroke_width=w,
                stroke_linejoin='round', points=' '.join(f'{x:.3f},{y:.3f}' for x, y in points),
                **style)
        for x, y in points:
            r = LAYOUT['marker_radius']
            if dotted:
                element(g, 'path', d=f'M{x-r:.3f} {y-r:.3f}l{2*r:.3f} {2*r:.3f} '
                        f'M{x-r:.3f} {y+r:.3f}l{2*r:.3f} {-2*r:.3f}',
                        stroke=color, stroke_width=w)
            else:
                element(g, 'circle', cx=x, cy=y, r=r, fill=color)


def legend(parent, name, degrees):
    g = group(parent, f'{name}-legend')
    for i, degree in enumerate(degrees):
        dy = 41.846 * i
        element(g, 'rect', x=155.03, y=83.26+dy, width=28.929, height=28.929,
                fill=PALETTE[degree])
        typeset(g, 205.86, 109.30+dy, degree)


def group_headings(root):
    g = group(root, 'mu-groups')
    for x in (123.29, 456.79, 772.53, 985.73):
        line(g, x, 20.02, x, 49.12, PALETTE['ink'], 2.48)
    for x, (_, _, values) in zip((250.32, 575.55, 833.52), GROUPS):
        label(g, x, 41.28, 'μ', 28.82, font_style='italic')
        label(g, x+25.4, 41.28, '=', 28.82, font_family=FONTS['math'])
        label(g, x+54.2, 41.28, values, 28.82)


def build():
    w, h = LAYOUT['width'], LAYOUT['height']
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(w), height=str(h),
                      viewBox=f'0 0 {w} {h}', attrib={'font-family': FONTS['serif']})
    element(root, 'title').text = 'Energy efficiency by quartet class and contraction degree'
    element(root, 'rect', width=w, height=h, fill=PALETTE['paper'])
    group_headings(root)
    for row, ((name, caption), reference) in enumerate(zip(PANELS, (CPU, GPU, SERI))):
        g = group(root, 'panel-'+name, transform=f'translate(0 {row*LAYOUT["panel_step"]:.4f})')
        last = row == len(PANELS)-1
        axes(g, name, last)
        draw_series(g, name, 'sorceri', SORCERI)
        draw_series(g, name, 'reference', reference, dotted=True)
        legend(g, name, (*DEGREES, 'Primitive') if last else DEGREES)
        typeset(g, 554.68, 450.44 if last else 419.43, caption, 39.526, centered=True)
    ET.indent(root, space='  ')
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'), encoding='utf-8',
                               xml_declaration=True)


if __name__ == '__main__':
    build()
