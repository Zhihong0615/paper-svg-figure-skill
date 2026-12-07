"""Rebuild PyTorchSim Figure 4 from editable layout and typesetting data."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    'white': '#FFFFFF', 'black': '#000000', 'stage': '#DCEAF7',
    'panel': '#F1F2F1', 'loop': '#E8E8E8', 'dma': '#C9EDFA',
    'compute': '#D9F1D0', 'muted': '#88979E', 'inactive': '#A5A5A5',
    'blue': '#006FC0', 'comment': '#4EA72D', 'none': 'none',
}
FONTS = {'body': 'Lato', 'heading': 'Lato',
         'math': 'DejaVu Math TeX Gyre', 'serif': 'Liberation Serif'}
FONT_SCALE = {'body': .90, 'heading': .94, 'math': .99, 'serif': 1.0}
LAYOUT = {'width': 2117, 'height': 585, 'outline': 2.45,
          'flow': 3.27, 'detail_flow': 1.64, 'dash': '9.81 7.36'}

# Node id, left, top, right, bottom, corner radius, fill.
BOXES = [
    ('codegen-frame', 335.73, 24.26, 834.51, 510.41, 46.88, 'none'),
    ('lowering-frame', 891.49, 24.21, 1511.18, 510.36, 46.88, 'none'),
    ('codegen-example', 366.81, 56.89, 800.65, 290.49, 0, 'white'),
    ('lowering-example', 927.82, 56.89, 1471.27, 323.73, 0, 'white'),
    ('loop-analysis', 1200.92, 443.74, 1341.86, 478.35, 5.77, 'stage'),
    ('tog', 1358.66, 443.74, 1494.24, 478.35, 0, 'panel'),
    ('npu-passes', 929.66, 416.1, 1056.39, 478.37, 10.38, 'stage'),
    ('npu-mlir', 1078.28, 387.18, 1174.91, 478.35, 0, 'white'),
    ('llvm-clang', 1200.92, 387.18, 1341.86, 421.8, 5.77, 'stage'),
    ('machine-code', 1358.66, 387.18, 1494.24, 421.8, 0, 'white'),
    ('fusion', 362.38, 387.18, 458.81, 478.35, 15.2, 'stage'),
    ('common-passes', 704.22, 387.18, 800.65, 478.35, 15.2, 'stage'),
    ('mlir', 525.48, 324.3, 675.89, 358.91, 0, 'white'),
    ('triton', 524.29, 367.02, 676.29, 401.63, 0, 'white'),
    ('openmp', 523.9, 411.46, 676.68, 465.55, 0, 'white'),
    ('inductor', 125.18, 387.18, 247.1, 421.8, 5.77, 'stage'),
    ('loop-ir', 125.3, 443.74, 247.1, 478.35, 0, 'white'),
    ('frontend-frame', 21.54, 65.69, 263.92, 334.1, 23.38, 'none'),
    ('dynamo', 38.16, 98.65, 247.1, 133.41, 5.79, 'stage'),
    ('torch-ir', 38.16, 157.97, 247.09, 192.59, 0, 'white'),
    ('aot', 38.16, 217.16, 247.1, 251.78, 5.77, 'stage'),
    ('aten-ir', 38.16, 276.23, 247.09, 310.84, 0, 'white'),
    ('external', 38.16, 387.18, 118.16, 478.35, 10.65, 'stage'),
    ('backend-frame', 21.54, 358.12, 263.92, 510.36, 14.69, 'none'),
    ('example-tog', 1598.21, 21.57, 1985.53, 510.31, 0, 'panel'),
    ('compute-x', 1683.74, 248.42, 1904.74, 282.41, 0, 'compute'),
    ('inner-begin', 1715.58, 140.67, 1872.92, 174.66, 0, 'loop'),
    ('inner-end', 1715.58, 302.29, 1872.92, 336.28, 0, 'loop'),
    ('outer-begin', 1715.58, 32.92, 1872.92, 66.91, 0, 'loop'),
    ('load-weights', 1613.73, 86.79, 1771.07, 120.78, 0, 'dma'),
    ('load-activations', 1817.41, 86.79, 1974.75, 120.78, 0, 'dma'),
    ('store', 1715.58, 410.03, 1872.92, 444.02, 0, 'dma'),
    ('outer-end', 1715.58, 463.9, 1872.92, 497.89, 0, 'loop'),
    ('wait-weights', 1613.73, 194.54, 1771.07, 228.54, 0, 'dma'),
    ('wait-activations', 1817.41, 194.54, 1974.75, 228.54, 0, 'dma'),
    ('compute-y', 1683.39, 356.16, 1904.39, 390.15, 0, 'compute'),
]
# Section, text, baseline x and y, size, font role, ink, rotation.
LABELS = [
    ('codegen', '// Matmul(Tile', 374.68, 89.46, 21.85, 'body', 'comment', 0),
    ('codegen', 'MK', 504.99, 94.82, 14.52, 'body', 'comment', 0),
    ('codegen', ', Tile', 525.01, 89.46, 21.85, 'body', 'comment', 0),
    ('codegen', 'KN', 566.88, 94.82, 14.52, 'body', 'comment', 0),
    ('codegen', ')', 583.89, 89.46, 21.85, 'body', 'comment', 0),
    ('codegen', 'affine.dma_start %a : memref<T_MxT_Kxf32>', 374.68, 115.62, 21.85, 'body', 'black', 0),
    ('codegen', 'affine.dma_start %b : memref<T_KxT_Nxf32>', 374.68, 141.81, 21.85, 'body', 'black', 0),
    ('codegen', 'linalg.matmul ins(%a, %b) outs(%c)', 374.68, 167.98, 21.85, 'body', 'black', 0),
    ('codegen', '// Fused ReLU activation', 374.68, 220.31, 21.88, 'body', 'comment', 0),
    ('codegen', '%d = arith.maximum(%c, 0)', 374.68, 246.5, 21.85, 'body', 'black', 0),
    ('codegen', 'affine.dma_start %d : memref<T_MxT_Nxf32>', 374.68, 272.67, 21.85, 'body', 'black', 0),
    ('lowering', 'llvm.inline_asm ".insn r CUSTOM_1, 0x3, 1, %a"', 935.73, 79.91, 21.85, 'body', 'black', 0),
    ('lowering', '// mvin', 1367.51, 79.91, 21.85, 'body', 'comment', 0),
    ('lowering', 'llvm.inline_asm ".insn r CUSTOM_1, 0x3, 2, %b"', 935.73, 106.07, 21.85, 'body', 'black', 0),
    ('lowering', '// mvin', 1363.59, 106.07, 21.85, 'body', 'comment', 0),
    ('lowering', '"vcix.iv"(%a[%k], %idx1)', 935.73, 132.26, 21.85, 'body', 'black', 0),
    ('lowering', '// wvpush', 1157.88, 132.26, 21.85, 'body', 'comment', 0),
    ('lowering', ' ….', 935.73, 158.43, 21.85, 'body', 'black', 0),
    ('lowering', '"vcix.iv"(%b[%k], %idx2)', 935.73, 184.6, 21.85, 'body', 'black', 0),
    ('lowering', '// ivpush', 1153.96, 184.6, 21.85, 'body', 'comment', 0),
    ('lowering', ' …', 935.73, 210.76, 21.88, 'body', 'black', 0),
    ('lowering', '%c = "vcix.v.i"(%idx3)', 935.73, 236.95, 21.85, 'body', 'black', 0),
    ('lowering', '// vpop', 1153.3, 236.95, 21.85, 'body', 'comment', 0),
    ('lowering', ' …', 935.73, 263.12, 21.85, 'body', 'black', 0),
    ('lowering', '%d= arith.maximum(%c, 0)', 935.73, 289.29, 21.85, 'body', 'black', 0),
    ('lowering', 'llvm.inline_asm ".insn r CUSTOM_1, 0x3, 3, %d"', 935.73, 315.45, 21.88, 'body', 'black', 0),
    ('lowering', '// mvout', 1363.59, 315.45, 21.88, 'body', 'comment', 0),
    ('lowering', 'Loop analysis', 1212.66, 468.51, 21.85, 'body', 'black', 0),
    ('lowering', 'TOG', 1407.08, 468.51, 21.85, 'body', 'black', 0),
    ('lowering', 'NPU-specific', 936.96, 441.61, 21.85, 'body', 'black', 0),
    ('lowering', 'passes', 963.91, 467.78, 21.85, 'body', 'black', 0),
    ('lowering', 'NPU', 1106.99, 427.14, 21.85, 'body', 'black', 0),
    ('lowering', 'MLIR', 1103.98, 453.31, 21.85, 'body', 'black', 0),
    ('lowering', 'LLVM/Clang', 1218.81, 411.94, 21.85, 'body', 'black', 0),
    ('lowering', 'Machine code', 1363.77, 411.94, 21.85, 'body', 'black', 0),
    ('lowering', 'NPU config.', 913.88, 388.07, 21.85, 'body', 'blue', 0),
    ('codegen', 'Mapping', 375.13, 322.52, 19.63, 'body', 'blue', 0),
    ('codegen', 'heuristic', 376.31, 346.07, 19.65, 'body', 'blue', 0),
    ('codegen', 'choice', 384.94, 369.65, 19.63, 'body', 'blue', 0),
    ('codegen', 'Codegen/', 367.28, 427.14, 21.85, 'body', 'black', 0),
    ('codegen', 'Fusion', 381.54, 453.31, 21.85, 'body', 'black', 0),
    ('codegen', 'MLIR', 729.79, 414.03, 21.88, 'body', 'black', 0),
    ('codegen', 'common', 713.17, 440.22, 21.85, 'body', 'black', 0),
    ('codegen', 'passes', 723.25, 466.39, 21.85, 'body', 'black', 0),
    ('codegen', '…', 598.02, 473.77, 19.63, 'heading', 'black', 90),
    ('codegen', 'MLIR', 578.02, 349.03, 21.85, 'body', 'black', 0),
    ('codegen', 'Triton (GPU)', 543.57, 391.5, 21.85, 'heading', 'inactive', 0),
    ('codegen', 'C++/OpenMP', 536.63, 432.61, 21.85, 'heading', 'inactive', 0),
    ('codegen', '(CPU)', 572.61, 458.77, 21.85, 'heading', 'inactive', 0),
    ('frontend', 'Inductor', 152.19, 411.15, 19.63, 'body', 'black', 0),
    ('frontend', 'Loop-level IR', 129.03, 468.51, 21.85, 'body', 'black', 0),
    ('frontend', 'DNN Model', 80.3, 48.71, 26.19, 'body', 'blue', 0),
    ('frontend', 'Dynamo', 105.42, 123.39, 21.85, 'body', 'black', 0),
    ('frontend', 'FX Graph (Torch IR)', 56.62, 182.66, 21.85, 'body', 'black', 0),
    ('frontend', 'AOT Autograd', 80.57, 241.85, 21.88, 'body', 'black', 0),
    ('frontend', 'FX Graph (Aten IR)', 60.55, 300.93, 21.85, 'body', 'black', 0),
    ('frontend', 'External', 41.81, 427.14, 21.85, 'body', 'black', 0),
    ('frontend', 'Ops.', 58.17, 453.31, 21.85, 'body', 'black', 0),
    ('codegen', 'MLIR Codegen', 503.48, 49.71, 26.17, 'heading', 'black', 0),
    ('lowering', 'MLIR Lowering pass', 1076.61, 49.71, 26.17, 'heading', 'black', 0),
    ('tog', 'Perform GEMM &', 2062.21, 185.1, 25.12, 'body', 'black', 90),
    ('tog', ' activation function', 2032.12, 177.77, 25.12, 'body', 'black', 90),
    ('tog', 'Store', 2062.21, 411.73, 25.12, 'body', 'black', 90),
    ('tog', 'activation', 2032.12, 388.57, 25.12, 'body', 'black', 90),
    ('tog', 'Load', 2080.01, 79.33, 25.12, 'body', 'black', 90),
    ('tog', ' weight &', 2049.92, 54.86, 25.12, 'body', 'black', 90),
    ('tog', ' activation', 2019.82, 50.94, 25.12, 'body', 'black', 90),
    ('tog', 'compute (', 1693.95, 274.37, 26.17, 'body', 'black', 0),
    ('tog', '𝑥', 1802.8, 274.37, 26.17, 'math', 'black', 0),
    ('tog', 'cycles)', 1823.21, 274.37, 26.17, 'body', 'black', 0),
    ('tog', 'loopBegin', 1740.94, 166.47, 26.19, 'body', 'black', 0),
    ('tog', 'loopEnd', 1750.49, 328.12, 26.19, 'body', 'black', 0),
    ('tog', 'loopBegin', 1740.94, 58.71, 26.17, 'body', 'black', 0),
    ('tog', 'loadDMA', 1642.63, 112.58, 26.17, 'body', 'black', 0),
    ('tog', 'loadDMA', 1846.32, 112.58, 26.17, 'body', 'black', 0),
    ('tog', 'storeDMA', 1740.02, 435.9, 26.17, 'body', 'black', 0),
    ('tog', 'loopEnd', 1750.49, 489.78, 26.19, 'body', 'black', 0),
    ('tog', 'waitDMA', 1642.63, 220.37, 26.17, 'body', 'black', 0),
    ('tog', 'waitDMA', 1846.32, 220.37, 26.17, 'body', 'black', 0),
    ('tog', 'compute (', 1693.48, 382.16, 26.17, 'body', 'black', 0),
    ('tog', '𝑦', 1802.33, 382.16, 26.17, 'math', 'black', 0),
    ('tog', ' cycles)', 1817.38, 382.16, 26.17, 'body', 'black', 0),
    ('panels', '(a)', 867.49, 558.92, 29.06, 'serif', 'black', 0),
    ('panels', '(b)', 1722.27, 558.92, 29.06, 'serif', 'black', 0),
]
# Character advances in ems preserve the spacing of the published typesetting.
ADVANCES = {'body': {' ': 0.222,
          '"': 0.401,
          '%': 0.715,
          '(': 0.303,
          ')': 0.3045,
          ',': 0.25,
          '-': 0.3054,
          '.': 0.252,
          '/': 0.3892,
          '0': 0.507,
          '1': 0.507,
          '2': 0.509,
          '3': 0.507,
          ':': 0.268,
          '<': 0.498,
          '=': 0.498,
          'A': 0.5789,
          'B': 0.544,
          'C': 0.533,
          'D': 0.6149,
          'E': 0.4881,
          'F': 0.459,
          'G': 0.631,
          'I': 0.252,
          'K': 0.52,
          'L': 0.42,
          'M': 0.855,
          'N': 0.646,
          'O': 0.662,
          'P': 0.517,
          'R': 0.543,
          'S': 0.459,
          'T': 0.487,
          'U': 0.6407,
          'V': 0.567,
          'X': 0.522,
          '[': 0.307,
          ']': 0.3055,
          '_': 0.4979,
          'a': 0.479,
          'b': 0.525,
          'c': 0.423,
          'd': 0.525,
          'e': 0.498,
          'f': 0.305,
          'g': 0.471,
          'h': 0.525,
          'i': 0.229,
          'k': 0.455,
          'l': 0.23,
          'm': 0.799,
          'n': 0.525,
          'o': 0.5269,
          'p': 0.525,
          'r': 0.349,
          's': 0.391,
          't': 0.335,
          'u': 0.525,
          'v': 0.4491,
          'w': 0.7149,
          'x': 0.433,
          'y': 0.4559,
          '…': 0.6886},
 'heading': {' ': 0.203,
             '(': 0.293,
             '+': 0.534,
             '/': 0.336,
             'C': 0.692,
             'G': 0.708,
             'I': 0.26,
             'L': 0.4999,
             'M': 0.7899,
             'O': 0.732,
             'P': 0.577,
             'R': 0.6059,
             'T': 0.437,
             'U': 0.681,
             'a': 0.5309,
             'd': 0.5609,
             'e': 0.5269,
             'g': 0.4819,
             'i': 0.239,
             'n': 0.551,
             'o': 0.5479,
             'p': 0.561,
             'r': 0.334,
             's': 0.4859,
             't': 0.319,
             'w': 0.7099},
 'math': {'𝑥': 0.5649},
 'serif': {'(': 0.298, 'a': 0.457, 'b': 0.493}}


def element(parent, tag, **attributes):
    """Allow SVG attribute names to be written as Python keyword arguments."""
    return ET.SubElement(parent, tag, {
        key.replace('_', '-'): str(value) for key, value in attributes.items()
    })


def group(parent, name):
    return element(parent, 'g', id=name)


def line(parent, points, width, color='black', **style):
    coords = ' '.join(f'{x:.3f},{y:.3f}' for x, y in points)
    return element(parent, 'polyline', points=coords, fill='none',
                   stroke=PALETTE[color], stroke_width=width, **style)


def arrow(parent, points, color='black', detail=False):
    width = LAYOUT['detail_flow' if detail else 'flow']
    length = (4 if detail else 3) * width
    (x0, y0), (x, y) = points[-2:]
    dx, dy = x - x0, y - y0
    distance = hypot(dx, dy)
    dx, dy = dx / distance, dy / distance
    bx, by = x - length * dx, y - length * dy
    line(parent, [*points[:-1], (bx + .5 * dx, by + .5 * dy)], width, color)
    offset = length / 2
    coords = [(x, y), (bx - offset * dy, by + offset * dx),
              (bx + offset * dy, by - offset * dx)]
    element(parent, 'polygon', points=' '.join(f'{a:.3f},{b:.3f}' for a,b in coords),
            fill=PALETTE[color])


def box(parent, item):
    name, x, y, right, bottom, radius, fill = item
    w, h = right - x, bottom - y
    style = dict(fill=PALETTE[fill], stroke=PALETTE['black'], stroke_width=LAYOUT['outline'])
    if name.endswith('-frame'):
        # Start at the left tangent to keep the dash phase at the corners.
        r = radius
        path = (f'M {x},{y+r} a {r},{r} 0 0 1 {r},{-r} h {w-2*r} '
                f'a {r},{r} 0 0 1 {r},{r} v {h-2*r} a {r},{r} 0 0 1 {-r},{r} '
                f'h {-w+2*r} a {r},{r} 0 0 1 {-r},{-r} Z')
        return element(parent, 'path', id=name, d=path, stroke_dasharray=LAYOUT['dash'], **style)
    if name in ('triton', 'openmp'):
        style['stroke'] = PALETTE['muted']
    return element(parent, 'rect', id=name, x=x, y=y, width=w, height=h, rx=radius, **style)


def workflow(parent):
    for start, end in [(53.6,98.65), (133.41,157.97), (192.59,217.16), (251.78,276.23)]:
        arrow(parent, [(142.63,start), (142.63,end)])
    for start, end in [(310.84,387.18),(421.8,443.74)]:
        arrow(parent, [(186.17,start),(186.17,end)])
    arrow(parent, [(83.96,310.84),(83.96,497.98),(1426.46,497.98),(1426.46,478.35)])
    arrow(parent, [(247.1,461.04),(362.38,461.04)])
    for end, y, color in [(523.9,438.5,'muted'),(524.29,384.32,'muted'),(525.48,341.6,'black')]:
        arrow(parent, [(458.81,432.77),(492.15,432.77),(492.15,y),(end,y)], color)
    for start, end in [
        ((410.65,371.84),(410.65,387.18)), ((675.89,341.6),(704.22,432.77)),
        ((800.65,447.21),(929.66,447.21)), ((965.99,392.91),(965.99,416.1)),
        ((1174.91,432.76),(1200.92,404.49)),
        ((1174.91,432.76),(1200.92,461.04)), ((1341.86,404.49),(1358.66,404.49)),
        ((1341.86,461.04),(1358.66,461.04))]:
        arrow(parent, [start,end])


def brace(parent, x, top, bottom, width, curl):
    """Right brace with four quarter-ellipse bends."""
    mid = (top + bottom) / 2
    r = width/2
    d = (f'M {x},{top} a {r},{curl} 0 0 1 {r},{curl} V {mid-curl} '
         f'a {r},{curl} 0 0 0 {r},{curl} a {r},{curl} 0 0 0 {-r},{curl} '
         f'V {bottom-curl} a {r},{curl} 0 0 1 {-r},{curl}')
    element(parent, 'path', d=d, fill='none', stroke=PALETTE['black'], stroke_width=1.64)


def tog_detail(parent):
    for x, y1, y2 in [(1741.85,66.91,86.79),(1742.6,120.78,140.67),
                       (1742.6,174.66,194.54),(1743.32,228.54,248.42)]:
        for lane in (0,101.84):
            arrow(parent, [(x+lane,y1),(x+lane,y2)], detail=True)
    for x,y1,y2 in [(1794.55,282.41,302.29),(1794.32,336.28,356.16),
                     (1794.15,390.15,410.03),(1794.21,444.02,463.9)]:
        arrow(parent, [(x,y1),(x,y2)], detail=True)
    for x, top, bottom, width, curl in [(1993.0,72.6,135.1,17.1,12.0),
            (1991.9,174.0,378.5,19.34,13.6),(1991.9,404.5,474.0,19.34,13.6)]:
        brace(parent,x,top,bottom,width,curl)


def label(parent, text, x, y, size, role, ink, rotation):
    offset = 0
    positions = []
    kern = {'LV': -.074, 'OT': -.022, 'ra': -.019, 'Pe': -.022, 'fo': -.017, 're': -.014}
    for index, char in enumerate(text):
        positions.append(f'{offset:.2f}')
        advance = ADVANCES[role].get(char, .5)
        if role == 'body':
            advance += kern.get(text[index:index+2], 0)
        offset += advance * size
    if role == 'body' and rotation == 0:
        x += .2
        y += .05
    t = element(parent, 'text', transform=f'translate({x} {y}) rotate({rotation})',
                x=' '.join(positions), y=0, font_family=FONTS[role],
                font_size=size*FONT_SCALE[role], fill=PALETTE[ink])
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    t.text = text


def main():
    w, h = LAYOUT['width'], LAYOUT['height']
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg',
                      width=str(w), height=str(h), viewBox=f'0 0 {w} {h}')
    element(root, 'title').text = 'PyTorchSim compilation workflow and example TOG'
    element(root, 'rect', width=w,height=h,fill=PALETTE['white'])
    frames = group(root, 'stage-enclosures')
    for item in BOXES:
        if item[0].endswith('-frame') or item[0]=='example-tog':
            box(frames,item)
    leaders = group(root,'example-leaders')
    for start,end in [((525.48,323.73),(366.81,291.69)),((660.31,325.02),(799.4,290.46)),
                      ((1079.44,386.9),(929.67,325.02)),((1176.63,386.92),(1467.75,323.74)),
                      ((1493.67,439.12),(1598.0,21.57)),((1493.67,476.5),(1598.0,510.31))]:
        line(leaders, [start,end], 3.27, stroke_dasharray='3.27 3.27')
    workflow(group(root,'compilation-flow'))
    nodes = group(root,'operation-nodes')
    for item in BOXES:
        if not item[0].endswith('-frame') and item[0]!='example-tog':
            box(nodes,item)
    arrow(group(root,'npu-mlir-input'), [(1056.39,447.21),(1082.38,447.21)])
    tog_detail(group(root,'tog-dependencies'))
    text_group = group(root,'labels')
    sections = {name:group(text_group,name+'-labels') for name in dict.fromkeys(row[0] for row in LABELS)}
    for section, *args in LABELS:
        label(sections[section], *args)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'), encoding='utf-8',
                               xml_declaration=True)


if __name__ == '__main__':
    main()
