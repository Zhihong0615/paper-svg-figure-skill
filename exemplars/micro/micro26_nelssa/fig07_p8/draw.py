"""Recreate NELSSA Figure 7 with editable SVG geometry and live text."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "side": "#CDCDCD",
    "active": "#F3BA91", "active_top": "#F5C7A7", "active_side": "#C39575",
}
FONTS = {"sans": "Liberation Sans", "heading": 26.1, "module": 20.2,
         "caption": 29.0, "cluster": 14.6, "dimension": 20}
LAYOUT = {
    "canvas": (1024, 531), "stroke": 2.94,
    "source_edges": (57.6, 83.4, 107.1, 132.9, 156.4, 182.3, 208.3, 232.1, 257.6),
    "head_origins": (389, 708.6), "head_rows": (76.39, 108.34, 143.25, 175.21),
    "head_edges": ((0, 32, 64, 96, 125, 157, 189, 221, 253.6),
                   (0, 32, 64, 96, 128, 157, 189, 221, 253.6)),
    "active_heads": (1, 4, 5),
    "cluster_edges": (
        ((322.2,348.0,374.1),(400.4,423.6,449.3),(475.6,501.5,527.4),(554,577.1,602.8)),
        ((683.4,709.3,735.3),(762,787.7,813.6),(840.1,866,891.9),(918.6,944.5,970.3)),
    ),
    "active_clusters": ((1,), (), (0,1), ()),
    "module_names": ("PNM 0", "PNM 1", "PNM 2", "PNM N"),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def label(parent, x, y, content, size, bold=False, angle=0):
    attrs = {"font_size": FONTS[size], "font_family": FONTS["sans"]}
    if bold:
        attrs["font_weight"] = "bold"
    if angle:
        attrs["transform"] = f"rotate({angle} {x} {y})"
    element(parent, "text", x=x, y=y, **attrs).text = content


def word_line(parent, words, starts, baseline, style, bold=False):
    """Position words at the original typesetting stops in a single editable line."""
    text = element(parent, 'text', y=baseline, font_size=FONTS[style],
                   font_family=FONTS['sans'], font_weight='bold' if bold else 'normal')
    for word, x in zip(words.split(), starts):
        element(text, 'tspan', x=x).text = word + ' '


def face(parent, points, color):
    element(parent, 'polygon', points=' '.join(f'{x:g},{y:g}' for x,y in points),
            fill=PALETTE[color])


def prism(parent, name, edges, y, height, depth, active=()):
    """A prism divided along x into cluster cells with a common diagonal projection."""
    g = group(parent, name)
    g.attrib.update(stroke=PALETTE['ink'], **{'stroke-width':str(LAYOUT['stroke']),
                                               'stroke-linejoin':'round'})
    bottom, back = y + height, y - depth
    x = edges[-1]
    face(g, [(x,y),(x+depth,back),(x+depth,back+height),(x,bottom)],
         'active_side' if len(edges)-2 in active else 'side')
    for i, (l,r) in enumerate(zip(edges, edges[1:])):
        cell = group(g, f'{name}-c{i}')
        face(cell, [(l,y),(l+depth,back),(r+depth,back),(r,y)],
             'active_top' if i in active else 'paper')
        face(cell, [(l,y),(r,y),(r,bottom),(l,bottom)], 'active' if i in active else 'paper')


def source_cache(root):
    g = group(root,'kv-cache')
    prism(g,'full-cache',LAYOUT['source_edges'],179.4,115.6,24)
    for i,x in enumerate((60.6,85.8,110.5,134.9,160.5,185.5,211.1)):
        label(g,x,289.1, f'C{i}' if i<6 else '···','cluster',True)
    for path in ('M54 184.3 Q46.5 184.3 46.5 186 V234.6 Q46.5 236.7 39.3 236.7 Q46.5 236.7 46.5 238.7 V287.6 Q46.5 289.2 54 289.2',
                 'M53 177.1 L48.9 172.6 Q48 171.6 49 170.4 L60.8 156.7 L56.8 152.7 L61.7 156 L74.3 141.5 Q75.1 140.6 76.2 141.5 L80.8 145'):
        element(g,'path',d=path,fill='none',stroke=PALETTE['ink'],stroke_width=2.9)
    label(g,34.9,296.8,'n_kv_heads','dimension',angle=-90)
    label(g,29.3,175.4,'d_head','dimension',angle=-49)


def head_partition(root):
    g = group(root,'head-wise-partitioning')
    word_line(g, '(i) Head -wise Partitioning', (297,330,399,471), 39, 'heading', True)
    for panel,x in enumerate(LAYOUT['head_origins']):
        edges = [x+v for v in LAYOUT['head_edges'][panel]]
        for i in reversed(range(len(LAYOUT['head_rows']))):
            prism(g,f'head-panel-{panel}-module-{i}',edges,LAYOUT['head_rows'][i],
                  17.99,16.91, LAYOUT['active_heads'] if panel else ())
    for i,name in enumerate(LAYOUT['module_names']):
        label(g,321.5,85+35*i,name,'module',True)


def cluster_partition(root):
    g = group(root,'cluster-wise-partitioning')
    word_line(g, '(ii) Cluster -wise Partitioning', (297,336,433,506), 239, 'heading', True)
    for panel, modules in enumerate(LAYOUT['cluster_edges']):
        for i, edges in enumerate(modules):
            prism(g,f'cluster-panel-{panel}-module-{i}',edges,281.14,118.41,24,
                  LAYOUT['active_clusters'][i] if panel else ())
    for x,name in zip((317.8,396.4,473.9,551.4),LAYOUT['module_names']):
        label(g,x,421.9,name,'module',True)


def main():
    width,height = LAYOUT['canvas']
    root = ET.Element('svg',xmlns="http://www.w3.org/2000/svg",width=str(width),
                      height=str(height),viewBox=f'0 0 {width} {height}')
    element(root,'title').text = "KV cache partitioning strategies for multi-PNM deployment"
    element(root,'rect',width=width,height=height,fill=PALETTE['paper'])
    source_cache(root)
    head_partition(root)
    cluster_partition(root)
    g = group(root,'panel-captions')
    word_line(g, '(a) KV Partitioning for Multi -PNM', (104,148,195,348,391,458), 469, 'caption')
    word_line(g, '(b) Active Target Clusters', (659,700,787,876), 469, 'caption')
    word_line(g, 'across PNMs during Decode', (635,729,816,905), 504, 'caption')
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',
                                xml_declaration=True)


if __name__ == '__main__':
    main()
