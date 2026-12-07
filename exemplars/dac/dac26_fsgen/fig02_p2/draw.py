"""Rebuild FSGen Figure 2 from editable attention stages (coordinates in px)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "label": "#808080",
    "input": "#f5b7be", "operator": "#dae2f5", "query": "#b188ee",
    "key": "#c7e4b3", "value": "#f9dbdf", "scores": "#fde694",
    "output": "#d3f4f1", "cache": "#fdd960", "cache_text": "#6f2f9f",
}
FONTS = {"serif": "Nimbus Roman", "symbol": "DejaVu Sans", "liberation": "Liberation Serif"}
LAYOUT = {"width": 1031, "height": 623, "cell": 11.99, "head_pitch": 33.84,
          "stroke": 1.04, "divider": ((20.99, 301.13), (1010.5, 296.48))}

# Each tensor specifies its first cell, column and row counts, number of
# visible heads, and cell size. Scores overlap diagonally in depth order.
TENSORS = {
    "prefill": [
        ("input", 22.45, 73.53, 4, 4, 1, 25.02),
        ("query", 447.38, 88.4, 2, 3, 2, None),
        ("key", 447.38, 126.32, 2, 4, 2, None),
        ("value", 653.15, 199.09, 2, 4, 2, None),
        ("scores", 681.1, 98.25, 4, 4, 1, None),
        ("scores", 691.52, 108.68, 4, 4, 1, None),
        ("output", 924.34, 97.84, 4, 4, 1, None)],
    "decode": [
        ("input", 32.07, 387.73, 4, 1, 1, 25.02),
        ("query", 457.05, 378.58, 2, 1, 2, None),
        ("key", 457.05, 408.26, 2, 1, 2, None),
        ("key", 457.05, 427.04, 2, 3, 2, None),
        ("value", 665.93, 509.43, 2, 1, 2, None),
        ("value", 665.93, 525.33, 2, 3, 2, None),
        ("scores", 689.18, 400.56, 4, 1, 1, None),
        ("scores", 693.51, 410.16, 4, 1, 1, None),
        ("output", 933.98, 401.29, 4, 1, 1, None)],
}

# Rounded operator boxes, specified by their two opposite corners.
BOXES = {
    "prefill": [
        ('q',174.32,86.17,274.44,119.08), ('k',174.34,135.79,274.46,164.16),
        ('v',171.95,209.16,272.06,239.71), ('transpose-q',305.59,86.16,388.7,119.08),
        ('transpose-k',305.59,131.21,388.59,164.16), ('transpose-v',305.59,209.16,388.7,242.07),
        ('softmax',511.49,109.93,648.67,138.34), ('map',761.66,107.43,885.18,135.84)],
    "decode": [
        ('q',171.16,369.07,271.31,394.1), ('k',171.16,396.84,271.31,425.24),
        ('v',171.16,499.94,271.31,530.6), ('transpose-q',304.8,372.82,388.07,398.48),
        ('transpose-k',304.8,400.56,387.92,427.05), ('transpose-v',304.8,499.94,388.07,532.9),
        ('softmax',521.13,396.59,658.32,424.99), ('map',771.35,394.09,894.8,422.49),
        ('k-cache',249.16,448.85,357.02,483.43), ('v-cache',492.09,525.34,599.92,559.87)],
}

# Arrow waypoints in flow order. Long lower paths carry the input residual.
ROUTES = {
    "prefill": [
        [(125.59,97.83),(168,97.83)], [(126.27,149.98),(168.7,149.98)],
        [(71.51,174),(71.51,224.53),(162.5,224.53)],
        [(276.85,100.25),(301.6,100.4)], [(276.85,147.8),(301.6,148)],
        [(276.85,224.5),(301.6,224.82)], [(393.39,103.5),(440.1,103.33)],
        [(392.81,148),(440.9,147.61)], [(389,225.6),(645.8,224.11)],
        [(512.22,86.16),(588.65,86.16),(588.65,104.1)],
        [(511.49,162.28),(588.65,162.28),(588.65,145.65)],
        [(651.32,122.62),(676.1,122.77)], [(731.93,122.3),(756.7,122.46)],
        [(890.81,121.99),(915.58,122.15)],
        [(723.08,230.53),(827.86,230.53),(827.86,140.22)],
        [(71.51,174),(71.51,254.35),(862.32,254.35),(862.32,136.47)]],
    "decode": [
        [(141.3,390.65),(167.8,390.65)], [(139.8,410.1),(167.8,410.1)],
        [(82.72,412.78),(82.72,515.28),(170.46,515.28)],
        [(276.07,384.35),(300.85,384.52)], [(276.07,412.62),(300.85,412.78)],
        [(276.07,517.35),(300.85,517.53)], [(391.61,385.65),(444.13,385.36)],
        [(391.61,414.52),(444.13,414.41)], [(393.18,519.87),(657.02,518.9)],
        [(521.13,381.95),(589.75,381.95),(589.75,395.93)],
        [(521.13,443.32),(589.75,443.32),(589.75,425.64)],
        [(660.97,409.28),(685.75,409.44)], [(741.58,408.97),(766.36,409.13)],
        [(900.45,408.65),(925.23,408.81)],
        [(365.65,465.58),(405.62,465.58),(405.62,444.21),(444.76,444.21)],
        [(604.87,543.4),(657.39,543.25)],
        [(728.29,513.46),(833.08,513.46),(833.08,423.15)],
        [(82.72,412.78),(82.72,568.25),(873.53,568.25),(873.53,421.91)]],
}

# Label runs use measured baselines. Styles distinguish formulas, tensor
# dimensions, section headings, and descriptive names.
LABELS = {
    "prefill": [
        ('Q = W', 184.93, 107.64, 20.91, "formula"),
        ('Q', 241.56, 112.01, 13.50, "formula", "serif", 1.01),
        ('x', 254.25, 108.14, 20.91, "formula", "serif", 1.015),
        ('x', 55.57, 38.08, 25.02, "heading", "serif", 1.015),
        ('n', 67.78, 43.08, 16.27, "heading", "serif", 0.985),
        ('×', 75.85, 43.08, 16.27, "dimension-cross", "liberation", 0.985),
        ('e', 89.26, 43.08, 16.27, "heading"),
        ('Input Tokens', 20.99, 63.89, 20.91, "name", "serif", 1.005),
        ('(a) Prefilling: Multi-head Attention', 308.18, 283.99, 29.14, "normal", "liberation", 1),
        ('K = W', 185.63, 154.81, 20.91, "formula", "serif", 0.995),
        ('K', 241.42, 158.98, 13.50, "formula", "serif", 0.995),
        ('x', 253.32, 155.01, 20.91, "formula", "serif", 1.015),
        ('V = W', 184.65, 228.67, 20.91, "formula", "liberation", 0.995),
        ('V', 238.81, 233.14, 13.50, "formula", "serif", 0.99),
        ('x', 249.57, 228.97, 20.91, "formula", "serif", 1.015),
        ('KVQ', 197.67, 37.17, 25.02, "heading", "serif", 0.995),
        ('Generation', 165.04, 67.20, 25.02, "heading", "serif", 0.995),
        ('T(1,0,2)', 316.37, 109.03, 18.77, "normal"),
        ('Q', 442.15, 37.17, 25.02, "heading", "serif", 1.015),
        ('h', 459.94, 42.18, 16.27, "heading", "serif", 1.005),
        ('×', 468.02, 41.88, 16.27, "dimension-cross", "liberation", 0.985),
        ('n', 481.42, 42.18, 16.27, "heading", "serif", 0.985),
        ('×', 489.49, 42.18, 16.27, "dimension-cross", "liberation", 0.985),
        ('d', 502.90, 42.18, 16.27, "heading"),
        ('Query', 451.57, 79.06, 20.91, "name", "serif", 0.995),
        ('K', 448.21, 192.06, 20.91, "heading", "serif", 0.985),
        ('h', 462.13, 196.23, 13.50, "heading", "serif", 0.99),
        ('×', 468.69, 195.93, 13.50, "dimension-cross", "liberation", 0.995),
        ('n', 479.82, 195.93, 13.50, "heading", "serif", 1.015),
        ('×', 486.57, 196.23, 13.50, "dimension-cross", "liberation", 1.015),
        ('d', 497.90, 196.23, 13.50, "heading", "serif", 0.99),
        ('Key', 458.56, 217.09, 20.91, "name", "liberation", 1),
        ('Multi-Head', 289.75, 37.17, 25.02, "heading", "serif", 0.995),
        ('Transpose', 296.60, 67.20, 25.02, "heading", "liberation", 1),
        ('T(1,0,2)', 316.31, 153.84, 18.77, "normal"),
        ('T(1,0,2)', 316.37, 232.03, 18.77, "normal"),
        ('P = SM(KQ)', 526.32, 131.03, 20.91, "formula", "serif", 0.995),
        ('P', 684.24, 37.17, 25.02, "heading", "serif", 1.015),
        ('h', 698.72, 42.18, 16.27, "bold", "liberation", 0.995),
        ('×', 707.29, 42.18, 16.27, "dimension-cross", "liberation", 0.985),
        ('n', 720.20, 41.88, 16.27, "bold", "serif", 0.99),
        ('×', 728.77, 42.18, 16.27, "dimension-cross", "liberation", 0.985),
        ('n', 741.67, 41.88, 16.27, "bold"),
        ('Attention Scores', 647.26, 82.06, 20.91, "name"),
        ('Softmax', 537.34, 37.17, 25.02, "heading", "serif", 0.99),
        ('O =', 780.13, 128.93, 20.91, "formula", "liberation", 1),
        ('P', 819.40, 128.73, 20.91, "normal", "liberation", 0.995),
        ('V+x', 830.97, 128.93, 20.91, "formula", "liberation", 1),
        ('Output', 792.35, 37.17, 25.02, "heading"),
        ('Map', 805.17, 66.90, 25.02, "heading"),
        ('O', 925.62, 37.17, 25.02, "heading", "serif", 0.995),
        ('n', 943.71, 42.18, 16.27, "heading", "serif", 0.985),
        ('×', 951.78, 42.18, 16.27, "dimension-cross", "liberation", 0.985),
        ('d', 965.19, 42.18, 16.27, "heading"),
        ('Output', 920.01, 88.11, 20.91, "name", "liberation", 1),
        ('V', 653.91, 170.10, 20.91, "heading", "serif", 0.985),
        ('h', 667.83, 174.07, 13.50, "heading", "serif", 0.985),
        ('×', 674.39, 173.97, 13.50, "dimension-cross", "liberation", 0.99),
        ('n', 685.71, 174.07, 13.50, "heading", "serif", 0.985),
        ('×', 692.27, 174.07, 13.50, "dimension-cross", "liberation", 0.995),
        ('d', 703.59, 174.07, 13.50, "heading", "serif", 0.985),
        ('Value', 657.39, 194.83, 20.91, "name"),
    ],
    "decode": [
        ('(b) Decoding: Multi-head Attention', 305.00, 595.94, 29.14, "normal", "liberation", 1),
        ('Q = W', 181.81, 386.66, 20.91, "formula", "serif", 0.995),
        ('Q', 238.44, 391.03, 13.50, "formula", "serif", 1.005),
        ('x', 251.63, 387.16, 20.91, "formula", "serif", 0.985),
        ('x', 65.67, 332.04, 25.02, "heading", "serif", 1.015),
        ('1', 77.88, 337.05, 16.27, "heading"),
        ('×', 85.01, 337.05, 16.27, "dimension-cross", "liberation", 0.985),
        ('e', 98.42, 337.05, 16.27, "heading", "serif", 1.005),
        ('Input Tokens', 30.62, 377.88, 20.91, "name", "serif", 1.005),
        ('K = W', 182.45, 415.58, 20.91, "formula"),
        ('K', 238.24, 419.75, 13.50, "formula", "serif", 0.985),
        ('x', 250.64, 416.08, 20.91, "formula", "serif", 0.985),
        ('V = W', 183.86, 519.81, 20.91, "formula", "liberation", 0.995),
        ('V', 238.33, 523.68, 13.50, "formula", "serif", 0.985),
        ('x', 248.79, 520.01, 20.91, "formula", "serif", 1.015),
        ('KVQ', 200.88, 332.04, 25.02, "heading", "serif", 1.005),
        ('Generation', 168.99, 362.07, 25.02, "heading", "serif", 0.995),
        ('T(1,0,2)', 315.65, 392.11, 18.77, "normal"),
        ('Q', 451.97, 332.04, 25.02, "heading", "serif", 1.01),
        ('h', 470.06, 337.05, 16.27, "heading", "serif", 0.985),
        ('×', 478.13, 337.05, 16.27, "dimension-cross", "liberation", 0.985),
        ('1', 491.54, 337.05, 16.27, "heading", "serif", 0.985),
        ('×', 498.67, 337.05, 16.27, "dimension-cross", "liberation", 0.985),
        ('d', 512.08, 337.05, 16.27, "heading", "serif", 0.985),
        ('Query', 461.53, 367.91, 20.91, "name", "serif", 0.99),
        ('K', 452.60, 486.01, 25.02, "heading", "serif", 0.985),
        ('h', 469.28, 491.22, 16.27, "heading", "serif", 0.985),
        ('×', 477.35, 490.92, 16.27, "dimension-cross", "liberation", 0.985),
        ('n', 490.76, 490.92, 16.27, "heading", "serif", 0.985),
        ('×', 498.83, 490.92, 16.27, "dimension-cross", "liberation", 0.985),
        ('d', 512.24, 491.22, 16.27, "heading", "serif", 0.985),
        ('Key', 468.32, 511.83, 20.91, "name", "liberation", 1),
        ('Multi-Head', 298.67, 332.04, 25.02, "heading", "serif", 0.995),
        ('Transpose', 305.22, 362.37, 25.02, "heading", "liberation", 1),
        ('T(1,0,2)', 315.53, 419.96, 18.77, "normal"),
        ('T(1,0,2)', 315.64, 522.87, 18.77, "normal"),
        ('P = SM(KQ)', 535.97, 417.90, 20.91, "formula", "serif", 0.995),
        ('P', 677.54, 332.34, 25.02, "heading", "serif", 1.015),
        ('h', 692.32, 337.05, 16.27, "bold", "serif", 0.985),
        ('×', 700.89, 337.05, 16.27, "dimension-cross", "liberation", 0.985),
        ('1', 713.80, 337.05, 16.27, "bold", "serif", 0.99),
        ('×', 721.43, 337.05, 16.27, "dimension-cross", "serif", 0.985),
        ('n', 734.34, 337.05, 16.27, "bold", "serif", 0.985),
        ('Attention Scores', 640.69, 382.89, 20.91, "name"),
        ('Softmax', 547.11, 332.04, 25.02, "heading"),
        ('O =', 787.52, 414.92, 20.91, "formula", "liberation", 0.985),
        ('P', 821.38, 414.62, 20.91, "normal", "liberation", 1),
        ('V + x', 832.95, 414.92, 20.91, "formula", "liberation", 0.995),
        ('Output', 798.90, 332.34, 25.02, "heading"),
        ('Map', 811.42, 362.07, 25.02, "heading"),
        ('O', 936.93, 332.04, 25.02, "heading", "serif", 1.01),
        ('1', 955.02, 337.05, 16.27, "heading", "serif", 0.985),
        ('×', 962.16, 337.05, 16.27, "dimension-cross", "liberation", 0.985),
        ('d', 975.56, 337.05, 16.27, "heading", "serif", 0.985),
        ('Output', 930.86, 383.19, 20.91, "name", "liberation", 1),
        ('K Cache', 264.51, 473.21, 20.91, "cache", "serif", 1.005),
        ('V Cache', 508.22, 550.20, 20.91, "cache", "serif", 0.995),
        ('V', 661.00, 474.88, 25.02, "heading", "serif", 0.99),
        ('h', 677.68, 480.19, 16.27, "heading"),
        ('×', 685.76, 479.89, 16.27, "dimension-cross", "liberation", 1),
        ('n', 699.16, 479.89, 16.27, "heading"),
        ('×', 707.23, 479.89, 16.27, "dimension-cross", "liberation", 1.005),
        ('d', 720.64, 480.09, 16.27, "heading", "serif", 0.995),
        ('Value', 670.17, 501.00, 20.91, "name", "serif", 1.005),
    ],
}


def element(parent, tag, **attrs):
    """Create an SVG element from Python-style attribute names."""
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def grid(parent, role, x, y, columns, rows, heads, size):
    size = size or LAYOUT['cell']
    xs = [i * size for i in range(columns + 1)]
    ys = [i * size for i in range(rows + 1)]
    # The source input tiles form adjoining pairs, with a slightly narrower
    # second column. Its prefill query also has a shorter first row.
    if role == 'input':
        xs = [i * size - (0.37 if i >= 2 else 0) for i in range(columns + 1)]
        ys = [size * i + (0.43 if i >= 2 else 0.18 if i else 0)
              for i in range(rows + 1)]
    if role == 'query' and rows == 3:
        ys = [0, 11.47, 23.42, 35.43]
    for head in range(heads):
        left = x + head * LAYOUT['head_pitch']
        width, height = xs[-1], ys[-1]
        element(parent, 'rect', x=left, y=y, width=width, height=height,
                fill=PALETTE[role], stroke=PALETTE['ink'])
        for offset in xs[1:-1]:
            element(parent, 'line', x1=left+offset, x2=left+offset,
                    y1=y, y2=y+height, stroke=PALETTE['ink'])
        for offset in ys[1:-1]:
            element(parent, 'line', x1=left, x2=left+width,
                    y1=y+offset, y2=y+offset, stroke=PALETTE['ink'])


def arrow(parent, points):
    element(parent, 'polyline', points=' '.join(f'{x},{y}' for x,y in points),
            fill='none', stroke=PALETTE['ink'], marker_end='url(#arrow-tip)')


def label(parent, value, x, y, size, style, face="serif", width_scale=1):
    attrs = {'x': 0, 'y': 0, 'font_size': size, 'font_family': FONTS[face],
             'transform': f'translate({x} {y}) scale({width_scale} 1)'}
    if style in ('bold', 'heading', 'cache', 'dimension-cross'):
        attrs['font_weight'] = 'bold'
    if style in ('formula', 'heading'):
        attrs['font_style'] = 'italic'
    if style == 'dimension-cross':
        attrs['font_family'] = FONTS['symbol']
    attrs['fill'] = PALETTE[{'cache':'cache_text','name':'label'}.get(style,'ink')]
    element(parent, 'text', **attrs).text = value


def draw_stage(root, stage):
    panel = element(root, 'g', id=stage, stroke_width=LAYOUT['stroke'])
    wires = element(panel, 'g', id=stage+'-connections')
    for points in ROUTES[stage]:
        arrow(wires, points)
    for name, x, y, right, bottom in BOXES[stage]:
        cache = name.endswith('cache')
        element(panel, 'rect', id=stage+'-'+name, x=x, y=y, width=right-x,
                height=bottom-y, rx=(bottom-y)/6,
                fill=PALETTE['cache' if cache else 'operator'],
                stroke=PALETTE['ink'], stroke_width=.78 if cache else LAYOUT['stroke'])
    for i, tensor in enumerate(TENSORS[stage]):
        group = element(panel, 'g', id=f'{stage}-{tensor[0]}-{i}', stroke_width=1.09)
        grid(group, *tensor)
    labels = element(panel, 'g', id=stage+'-labels', font_family=FONTS['serif'])
    for spec in LABELS[stage]:
        label(labels, *spec)


def main():
    w, h = LAYOUT['width'], LAYOUT['height']
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(w),
                      height=str(h), viewBox=f'0 0 {w} {h}')
    element(root, 'title').text = 'Typical multi-head attention flows in prefill and decode'
    defs = element(root, 'defs')
    tip = element(defs, 'marker', id='arrow-tip', markerWidth=9, markerHeight=9,
                  refX=7.3, refY=4.5, orient='auto', markerUnits='userSpaceOnUse')
    element(tip, 'path', d='M0.5 0.7 L7.3 4.5 L0.5 8.3', fill='none',
            stroke=PALETTE['ink'], stroke_width=1.04)
    element(root, 'rect', width=w, height=h, fill=PALETTE['paper'])
    (x1,y1),(x2,y2) = LAYOUT['divider']
    element(root, 'line', id='stage-divider', x1=x1, y1=y1, x2=x2, y2=y2,
            stroke='#434343', stroke_dasharray='4 3.5')
    for stage in TENSORS:
        draw_stage(root, stage)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),
                               encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    main()
