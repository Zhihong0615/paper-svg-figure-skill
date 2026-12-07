"""Generate the editable vector replica of SPIMOE Figure 8 (stdlib only)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(white='#ffffff', ink='#000000', attention='#f8efee', cache='#f4f8fc',
               tan='#e2c5a6', slate='#adbbc8', legend='#fdfdfd', pin='#ffe094',
               summary='#d9701a', active='#ddecd4', inactive='#d8d9d8',
               evicted='#f8cecc', rim='#b34b47', cross='#d60404', yellow='#ffd966',
               blue='#9ec1dd', teal='#92c6b8', yellow_top='#ffdf84',
               blue_top='#b0cde3', teal_top='#a8d2c6', side='#769f94',
               low='#d4e0f0', high='#4273c4', medium='#8faadc', pale='#dfe8f5',
               masked='#e7e6e6')
FONTS = dict(family='Nimbus Roman', heading='Liberation Serif', body=22.75, title=28.5, note=20)
LAYOUT = dict(canvas=(939, 750), attention=(21.6, 22.5, 895.8, 188.5, 18),
              cache=(21.6, 229, 895.8, 499, 26), stroke=3.25,
              cell_width=43.60, cell_height=41.35)
# Each entry specifies the origin and consecutive block states.
ROWS = {
    'input-pinned': (193.6, 317.35, ['pin'] * 4),
    'generating': (195.7, 413.2, ['pin'] * 5),
    'boundary': (195.55, 519.55, ['pin'] * 4 + ['summary'] + ['evicted'] * 3 + ['free'] * 4),
    'stopping': (195.9, 629.4, ['pin'] * 4 + ['summary'] + ['evicted'] * 5 +
                 ['active'] * 3 + ['evicted'] * 3),
}

# Small registration offsets in the original figure, relative to uniform cell pitch.
EDGE_OFFSETS = {
    'input-pinned': (0, .1, .1, -.25, -.25),
    'generating': (0, 0, .1, -.25, -1, -1),
    'boundary': (0, 0, .1, -.4, -.45, -1.05, -.65, -.65, -.8, -.9, -1, -1.1, -1.1),
    'stopping': (0, 0, 0, -.2, -.3, -.85, 0, -.6, -.25, -.8, -.75, -.4, -.6, -.2, .15, -.4, 0),
}


def element(parent, tag, **attrs):
    def fmt(v):
        return f'{v:.4f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
    return ET.SubElement(parent, tag, {k.replace('_', '-'): fmt(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def box(g, x, y, w, h, color, edge='ink', sw=None, **attrs):
    return element(g, 'rect', x=x, y=y, width=w, height=h, fill=PALETTE[color],
                   stroke=PALETTE[edge], stroke_width=LAYOUT['stroke'] if sw is None else sw, **attrs)


def path(g, d, color='none', edge='ink', sw=None, **attrs):
    return element(g, 'path', d=d, fill=PALETTE.get(color, color), stroke=PALETTE[edge],
                   stroke_width=LAYOUT['stroke'] if sw is None else sw, **attrs)


def label(g, x, y, s, size=None, left=False, bold=False):
    element(g, 'text', x=x, y=y, font_family=FONTS['heading' if bold else 'family'], font_size=size or FONTS['body'],
            text_anchor='start' if left else 'middle', font_weight='bold' if bold else 'normal').text = s


def arrow(g, d):
    path(g, d, marker_end='url(#arrowhead)')


def attention(root):
    g = group(root, 'per-step-attention')
    label(g, 38.75, 57, 'Per-Step Bolck Sparse Attention', FONTS['title'], True, True)
    blocks = group(g, 'kv-blocks')
    xs = [42, 60, 78, 96.5, 114.5, 133.5, 152.5, 170.5, 189]
    for x, end, color in zip(xs, xs[1:], ['yellow']*2 + ['blue']*4 + ['teal']*2):
        box(blocks, x, 97.4, end-x, 61.8, color)
        path(blocks, f'M{x} 97.4 l18 -18.1 H{end+18} l-18 18.1 Z', color+'_top',
             stroke_linejoin='round')
    path(blocks, 'M189 97.4 l18 -18.1 v62 l-18 17.9 Z', 'side')
    label(g, 115, 191, 'KV Blocks')
    box(g, 235.6, 90.7, 86.8, 57.9, 'active', rx=7)
    label(g, 279, 128, 'Pooling', 23)
    arrow(g, 'M207 119.2 H225')
    arrow(g, 'M322.4 119.7 H334')
    for i, c in enumerate(['low', 'high', 'medium', 'pale']):
        box(g, 342.9+i*31.75, 104.2, 31.75, 31.9, c)
    label(g, 405.75, 176, 'Block Scores', 23)
    label(g, 568, 59, 'Hybird Selection', 23)
    choices = group(g, 'hybrid-selection')
    for i, name in enumerate(['Sink', 'Local', 'Top-K']):
        y = 72.5+32.2*i
        box(choices, 504.1, y, 110.8, 32.2, 'active', rx=4)
        label(choices, 559.5, round(y+24.3), name)
    path(g, 'M469.9 120.2 H487.2 M487.2 88.5 V153')
    for y in [88.5, 120.8, 153]:
        arrow(g, f'M485.6 {y} H495.5')
    path(g, 'M614.9 88.5 H628.5 V153 H614.9 M615 120.8 H628.5')
    arrow(g, 'M628.5 120.8 H633.5')
    for i, c in enumerate(['yellow']*2 + ['masked','blue','blue','masked','teal','teal']):
        box(g, 642+i*32, 104.9, 32, 32, c)
    label(g, 789, 176, 'Block Mask')


def lock(g, cx, cy, scale=1):
    icon = element(g, 'g', transform=f'translate({cx} {cy}) scale({scale})')
    path(icon, 'M-7.1 -3 V-8 A7.1 7.1 0 0 1 7.1 -8 V-3', sw=2.1)
    element(icon, 'rect', x=-11.1, y=-3, width=22.2, height=18.4, rx=2.8,
            fill='none', stroke=PALETTE['ink'], stroke_width=2.2)
    element(icon, 'circle', cx=0, cy=5.6, r=2.25, fill='none', stroke=PALETTE['ink'], stroke_width=2)
    path(icon, 'M0 7.8 V11', sw=2, stroke_linecap='round')


def cell(g, x, y, w, h, state, scale=1):
    dead = state == 'evicted'
    box(g, x, y, w, h, 'pin' if state=='free' else state, 'rim' if dead else 'ink')
    if dead:
        path(g, f'M{x} {y} l{w} {h} M{x+w} {y} l{-w} {h}', edge='cross')
    if state in ('pin', 'summary'):
        lock(g, x+w/2, y+h/2, scale)


def legend(g):
    key = group(g, 'state-legend')
    box(key, 567.85, 244.65, 168.05, 153.2, 'legend')
    for y, top, height, base, caption, state in [
        (252.25,245,37,272,'Pinned','pin'), (288.4,286.8,31.9,309,'Active','active'),
        (323.5,323.6,31.9,346,'Inactive','inactive'), (359.6,360.4,36.9,383,'Evicted','evicted')]:
        cell(key, 579.95, y, 30.9, 29.1, state, .70)
        box(key, 621.7, top, 114.3, height, 'legend')
        label(key, 631.5, base, '= '+caption, left=True)


def eviction(root):
    g = group(root, 'reasoning-aware-eviction')
    label(g, 38.75, 269, 'Reasoning-Aware KV Cache Eviction', FONTS['title'], True, True)
    legend(g)
    arrow(g, 'M789.7 192.2 V389.3')
    label(g, 834.5, 298, 'Update', 23)
    for key, (x, y, states) in ROWS.items():
        row = group(g, key)
        w, h = LAYOUT['cell_width'], LAYOUT['cell_height']
        for i, state in enumerate(states):
            offsets = EDGE_OFFSETS.get(key, ())
            left = x + i*w + (offsets[i] if i < len(offsets) else 0)
            right = x + (i+1)*w + (offsets[i+1] if i+1 < len(offsets) else 0)
            cell(row, left, y, right-left, h, state)
    label(g, 447.5, 344, 'Input Pinned')
    for y1, y2, s1, s2 in [(336,363,'Start','Thinking'),(429,457,'Paragraph','Generation'),
                           (536,563,'Paragraph','Boundary'),(648,675,'Stop','Thinking')]:
        label(g, 101, y1, s1)
        label(g, 101, y2, s2)
    for a, b, state in [(412.6,594.8,'inactive'),(594.8,716.6,'active'),(716.6,890.7,'inactive')]:
        box(g, a, 413.4, b-a, 41.3, state)
        label(g, (a+b)/2, 443 if state=='active' else 442, state.title(), 23)
    flow = group(g, 'eviction-decisions')
    path(flow, 'M414.3 460.6 Q414.3 468.6 425 468.6 H757.8 Q767 468.6 769.6 476.4 Q772 468.6 781.5 468.6 H878 Q887.8 468.6 889 460.6')
    label(flow, 721, 503, 'Sorted by Last Used Step', FONTS['note'])
    arrow(flow, 'M770.6 509.4 V540.9 H727.1')
    label(flow, 802, 565, 'Sparsity Threshold', FONTS['note'])
    arrow(flow, 'M391 455 L390.6 510.7')
    arrow(flow, 'M391.1 561.5 L391.6 621')
    label(g, 387.5, 698, 'Initial Summary Pin')
    label(g, 693.3, 698, 'Top-3 Critical')


def main():
    w, h = LAYOUT['canvas']
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(w),
                      height=str(h), viewBox=f'0 0 {w} {h}')
    defs = element(root, 'defs')
    marker = element(defs, 'marker', id='arrowhead', markerWidth=10, markerHeight=10,
                     refX=1, refY=5, orient='auto', markerUnits='userSpaceOnUse')
    element(marker, 'path', d='M0 0 L10 5 L0 10 Z')
    box(root, 0, 0, w, h, 'white', sw=0)
    panels = group(root, 'panel-backgrounds')
    for key, edge in [('attention','tan'), ('cache','slate')]:
        x, y, width, height, radius = LAYOUT[key]
        box(panels, x, y, width, height, key, edge, rx=radius, stroke_dasharray='13 9.7',
            stroke_dashoffset=5.5 if key == 'attention' else -5)
    attention(root)
    eviction(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'), encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    main()
