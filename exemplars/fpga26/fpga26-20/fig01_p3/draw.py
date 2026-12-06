"""Editable TeLLMe dataflow figure. All layout dimensions are in target pixels."""
from math import hypot, pi
from pathlib import Path
import xml.etree.ElementTree as ET

LAYOUT = {"width": 1060, "height": 607, "title_clip": 1040, "arrow_length": 8.705,
          "enclosure_width": 3.264, "engine_dash": "9.793 3.264"}
FONTS = {"sans": "Inter", "italic": "Liberation Sans", "title": "Lato"}

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "wire": "#404040",
    "panel": "#E8E8E8",
    "token": "#D1D1D1",
    "token_edge": "#042333",
    "embed": "#E9A286",
    "embed_edge": "#80350E",
    "project": "#83CAEB",
    "project_edge": "#205F9A",
    "quant": "#FDCC06",
    "gold": "#FFC000",
    "ochre": "#F1B800",
    "dequant": "#E49EDD",
    "dequant_edge": "#781F6D",
    "norm": "#C2F0C7",
    "norm_edge": "#46D35A",
    "max": "#A6C9EB",
    "softmax": "#F1AA84",
    "orange_edge": "#C04F14",
    "rope": "#FAE2D5",
    "write": "#F6C5AC",
    "write_top": "#F9DDCE",
    "read": "#84E191",
    "read_top": "#B5EDBC",
    "cache_edge": "#13501B",
    "rpa": "#4EA72D",
    "tlmm": "#FF0000",
    "da": "#EB7D2C",
    "rms_max": "#7D69D4",
    "make": "#48C8CF",
    "the": "#9AA6CE",
    "decode_text": "#0A769F",
    "prompt_text": "#191919",
}

# Fill, border, and border width for each operation.
STYLES = {
    'panel': ('panel', None, 0.0),
    'embed': ('embed', 'embed_edge', 3.26),
    'project': ('project', 'project_edge', 2.18),
    'lm_head': ('project', 'project_edge', 3.264),
    'quant_shared': ('quant', 'ochre', 2.18),
    'dequant': ('dequant', 'dequant_edge', 2.18),
    'softmax': ('softmax', 'orange_edge', 2.18),
    'quant': ('quant', 'gold', 2.18),
    'paper': ('paper', 'ink', 3.26),
    'norm': ('norm', 'norm_edge', 2.18),
    'make': ('make', None, 0.0),
    'the': ('the', None, 0.0),
    'da': ('da', None, 0.0),
    'max': ('max', None, 0.0),
    'gold': ('gold', 'da', 2.18),
}

# Reference advances in em units preserve label spacing across substitute fonts.
ADVANCES = {'italic': {'N': 0.656},
 'sans': {' ': 0.226,
          '(': 0.3102,
          ')': 0.312,
          '-': 0.308,
          'A': 0.606,
          'B': 0.5641,
          'C': 0.5333,
          'D': 0.6304,
          'E': 0.488,
          'F': 0.4565,
          'G': 0.639,
          'H': 0.6325,
          'I': 0.265,
          'K': 0.5485,
          'L': 0.4188,
          'M': 0.8718,
          'N': 0.6581,
          'O': 0.6752,
          'P': 0.53,
          'Q': 0.6838,
          'R': 0.5641,
          'S': 0.4701,
          'T': 0.495,
          'U': 0.65,
          'V': 0.59,
          'X': 0.551,
          'a': 0.496,
          'b': 0.5385,
          'c': 0.4133,
          'd': 0.537,
          'e': 0.503,
          'f': 0.313,
          'g': 0.474,
          'h': 0.5333,
          'i': 0.248,
          'j': 0.255,
          'k': 0.479,
          'l': 0.2479,
          'm': 0.813,
          'n': 0.534,
          'o': 0.5384,
          'p': 0.5385,
          'q': 0.537,
          'r': 0.3523,
          's': 0.3931,
          't': 0.3494,
          'u': 0.5384,
          'w': 0.7418,
          'x': 0.454,
          'y': 0.474},
 'title': {' ': 0.25,
           '-': 0.333,
           '2': 0.465,
           ':': 0.22,
           'A': 0.623,
           'D': 0.71,
           'E': 0.538,
           'L': 0.515,
           'M': 0.886,
           'P': 0.559,
           'T': 0.477,
           'a': 0.481,
           'c': 0.429,
           'd': 0.53,
           'e': 0.453,
           'f': 0.314,
           'h': 0.549,
           'i': 0.26,
           'l': 0.252,
           'n': 0.539,
           'o': 0.5,
           'r': 0.355,
           't': 0.34,
           'v': 0.462,
           'w': 0.722,
           'y': 0.506}}

def element(parent, tag, **attrs):
    """Make an SVG element, translating Python-style attribute names."""
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()
                                        if v is not None})


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, x, y, w, h, radius, style):
    fill, border, thickness = STYLES[style]
    return element(g, "rect", x=x, y=y, width=w, height=h, rx=radius,
                   fill=PALETTE[fill], stroke=PALETTE.get(border), stroke_width=thickness)


def token(g, x, y, w, h):
    element(g, "ellipse", cx=x+w/2, cy=y+h/2, rx=w/2, ry=h/2, fill=PALETTE["token"],
            stroke=PALETTE["token_edge"], stroke_width=3.264)


def wire(g, points, color="wire", width=1.45, dash=None):
    return element(g, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
                   fill="none", stroke=PALETTE[color], stroke_width=width,
                   stroke_dasharray=" ".join(map(str, dash)) if dash else None)


def arrow(g, points, width, both=False):
    """Inset the shaft underneath the triangle so its square end cannot protrude."""
    coords = list(points)
    length = 9.79 if both else LAYOUT["arrow_length"]
    for end, neighbor in ([(-1, -2), (0, 1)] if both else [(-1, -2)]):
        x, y = coords[end]
        dx, dy = coords[neighbor][0]-x, coords[neighbor][1]-y
        dist = hypot(dx, dy)
        if dist:
            coords[end] = x+dx/dist*length/2, y+dy/dist*length/2
    shaft = wire(g, coords, "wire", width)
    marker = "url(#wide)" if both else "url(#standard)"
    shaft.set("marker-end", marker)
    if both:
        shaft.set("marker-start", marker)


def cross(g, x, y, w, h):
    wire(g, [(x,y), (x+w,y+h)], "ink", 2.176)
    wire(g, [(x+w,y), (x,y+h)], "ink", 2.176)


def operator(g, x, y, radius, symbol):
    element(g, "circle", cx=x, cy=y, r=radius, fill=PALETTE["paper"],
            stroke=PALETTE["ink"], stroke_width=1.45)
    strokes = element(g, "g", transform=f"rotate({45 if symbol == '×' else 0} {x} {y})")
    wire(strokes, [(x-radius,y), (x+radius,y)], "ink", 1.45)
    wire(strokes, [(x,y-radius), (x,y+radius)], "ink", 1.45)


def rope(g, x, y, w, h):
    inset = w/8
    element(g, "polygon", points=f"{x},{y+h} {x+inset},{y} {x+w-inset},{y} {x+w},{y+h}",
            fill=PALETTE["rope"], stroke=PALETTE["orange_edge"], stroke_width=2.176)


def cache(g, x, y, w, h, ry, mode):
    """A shallow cylinder distinguishes KV storage from compute blocks."""
    top, bottom = y+ry, y+h-ry
    element(g, "path", d=f"M{x},{top} H{x+w} V{bottom} A{w/2},{ry} 0 0 1 {x},{bottom} Z",
            fill=PALETTE[mode], stroke=PALETTE["cache_edge"], stroke_width=2.176)
    element(g, "ellipse", cx=x+w/2, cy=top, rx=w/2, ry=ry, fill=PALETTE[mode+"_top"],
            stroke=PALETTE["cache_edge"], stroke_width=2.176)


def gate_product(g, x, y, w, h):
    for a,b in [((x+1.5,y+1.5),(x+w-1.5,y+h-1.5)), ((x+w-1.5,y+1.5),(x+1.5,y+h-1.5))]:
        wire(g, [a,b], "wire", 5.8)
    for a,b in [((x+1.5,y+1.5),(x+w-1.5,y+h-1.5)), ((x+w-1.5,y+1.5),(x+1.5,y+h-1.5))]:
        wire(g, [a,b], "paper", 2)


def enclosure(g, x, y, w, h, radius, engine):
    element(g, "rect", x=x, y=y, width=w, height=h, rx=radius, fill="none",
            stroke=PALETTE[engine], stroke_width=LAYOUT["enclosure_width"],
            stroke_dasharray=LAYOUT["engine_dash"], stroke_dashoffset=round(pi*radius/2, 3))


def label(g, value, x, y, em, color="ink", face="sans"):
    width_scale = 0.96 if face != "title" else 1.02
    x += 0.2 if face != "title" else 0.74
    y += 0.2 if face == "title" else 0
    height_scale = 0.865 if face != "title" else 0.905
    positions = [0.]
    for ch in value[:-1]:
        positions.append(positions[-1]+em*ADVANCES[face].get(ch, 0.5)/width_scale)
    if face == "title":
        g.set("clip-path", "url(#header-crop)")
    element(g, "text", x=" ".join(f"{v:.2f}" for v in positions), y=0,
            transform=f"translate({x} {y}) scale({width_scale} 1)",
            font_family=FONTS[face], font_size=round(em*height_scale,3),
            font_weight="normal" if face == "title" else "bold",
            font_style="italic" if face=="italic" else None, fill=PALETTE[color]).text = value


def running_title(root):
    g = group(root, 'running-title')
    wire(g, [(457.3, 47.12), (484.33, 47.12)], 'ink', 1.7)
    wire(g, [(557.0, 47.12), (612.68, 47.12)], 'ink', 1.7)
    g = group(g, 'running-title-labels')
    label(g, 'TeLLMe v2: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with', 20.38, 40.98, 29.06, 'ink', 'title')


def feed_forward(root):
    g = group(root, 'feed-forward')
    box(g, 884.4, 85.23, 138.41, 497.4, 5.66, 'panel')
    arrow(g, [(849.93, 568.17), (885.88, 568.17), (885.88, 92.72), (950.55, 92.72), (950.55, 118.83)], 1.45)
    box(g, 892.32, 118.92, 116.65, 27.68, 4.61, 'quant')
    operator(g, 953.47, 476.65, 9.42, '+')
    arrow(g, [(953.58, 486.01), (953.35, 500.06)], 1.45)
    arrow(g, [(953.69, 545.38), (953.69, 581.64)], 1.45)
    arrow(g, [(952.65, 357.0), (952.82, 393.8)], 1.45)
    box(g, 891.45, 185.43, 54.32, 31.51, 5.25, 'project')
    box(g, 958.13, 184.56, 53.8, 32.56, 5.43, 'project')
    arrow(g, [(918.67, 168.63), (918.53, 185.24)], 1.45)
    arrow(g, [(918.53, 168.8), (984.99, 168.8), (984.99, 184.57)], 1.45)
    box(g, 890.76, 233.3, 55.02, 18.98, 3.16, 'dequant')
    box(g, 958.48, 233.13, 52.93, 18.63, 3.1, 'dequant')
    arrow(g, [(918.48, 216.85), (918.18, 233.1)], 1.45)
    arrow(g, [(985.02, 217.03), (984.86, 233.11)], 1.45)
    box(g, 893.89, 314.44, 116.65, 27.68, 4.61, 'norm')
    arrow(g, [(918.18, 252.19), (918.18, 290.99), (958.72, 290.99)], 1.45)
    arrow(g, [(952.15, 297.81), (952.13, 314.49)], 1.45)
    arrow(g, [(983.97, 257.42), (983.97, 291.93), (971.63, 292.71)], 1.45)
    gate_product(g, 959.75, 284.86, 13.65, 12.83)
    wire(g, [(950.56, 146.52), (950.56, 168.56)], 'wire', 1.45)
    arrow(g, [(801.71, 511.65), (871.57, 511.65), (871.57, 477.65), (941.44, 477.65)], 1.45)
    box(g, 895.11, 501.59, 116.65, 27.68, 4.61, 'norm')
    box(g, 895.72, 529.19, 115.95, 16.19, 2.7, 'max')
    box(g, 894.5, 341.16, 115.95, 16.37, 2.73, 'max')
    enclosure(g, 893.19, 500.2, 120.65, 46.48, 1.88, 'rms_max')
    enclosure(g, 889.54, 115.26, 58.85, 144.85, 2.38, 'tlmm')
    box(g, 957.44, 266.38, 52.93, 15.67, 2.61, 'gold')
    arrow(g, [(983.97, 250.11), (983.81, 266.19)], 1.45)
    enclosure(g, 956.39, 115.61, 57.45, 184.55, 2.32, 'tlmm')
    enclosure(g, 892.67, 312.0, 120.65, 46.48, 1.88, 'rms_max')
    arrow(g, [(953.24, 359.96), (953.0, 372.71)], 1.45)
    box(g, 894.76, 404.62, 116.65, 20.02, 3.34, 'project')
    arrow(g, [(953.0, 392.35), (953.0, 404.59)], 1.45)
    arrow(g, [(953.0, 424.55), (953.24, 436.78)], 1.45)
    box(g, 894.94, 436.83, 116.65, 20.02, 3.34, 'dequant')
    box(g, 894.76, 372.76, 116.65, 19.67, 3.28, 'quant')
    enclosure(g, 893.89, 367.54, 118.91, 121.35, 4.81, 'tlmm')
    arrow(g, [(953.17, 456.76), (953.26, 467.18)], 1.45)
    g = group(g, 'feed-forward-labels')
    label(g, 'Quant', 923.57, 137.24, 20.37)
    label(g, 'Deq', 902.98, 247.99, 16.02)
    label(g, 'Deq', 971.85, 246.19, 16.02)
    label(g, 'Up Proj', 894.53, 205.76, 15.32)
    label(g, 'Gate', 971.34, 195.94, 15.32)
    label(g, 'Proj', 973.78, 214.22, 15.32)
    label(g, 'RMS Norm', 907.83, 333.78, 20.37)
    label(g, 'Element-wise', 959.42, 308.58, 8.71)
    label(g, 'FFN', 982.62, 104.66, 17.41)
    label(g, 'Find Max', 924.35, 542.44, 15.32)
    label(g, 'RMS Norm', 910.57, 520.68, 20.37)
    label(g, 'Find Max', 923.17, 354.48, 15.32)
    label(g, 'SILU', 969.26, 279.54, 16.02)
    label(g, 'Down Proj', 905.75, 419.89, 20.37)
    label(g, 'Quant', 927.46, 388.43, 20.37)
    label(g, 'De-quant', 913.55, 452.75, 20.37)


def decode_attention(root):
    g = group(root, 'decode-attention')
    box(g, 672.17, 85.23, 204.57, 497.4, 8.37, 'panel')
    box(g, 752.35, 175.85, 54.32, 27.68, 4.61, 'project')
    box(g, 819.03, 175.85, 54.49, 27.68, 4.61, 'project')
    box(g, 687.06, 119.27, 184.89, 27.68, 4.61, 'quant_shared')
    arrow(g, [(779.42, 146.86), (779.48, 175.77)], 1.45)
    arrow(g, [(778.85, 159.05), (713.26, 159.05), (713.26, 176.16)], 1.45)
    arrow(g, [(779.42, 159.23), (846.16, 159.23), (846.16, 175.83)], 1.45)
    box(g, 752.52, 218.68, 54.84, 18.98, 3.16, 'dequant')
    box(g, 820.07, 218.51, 52.93, 18.63, 3.1, 'dequant')
    arrow(g, [(713.29, 203.97), (712.91, 218.3)], 1.45)
    operator(g, 760.36, 289.8, 9.31, '×')
    arrow(g, [(780.04, 266.47), (780.04, 289.9), (769.67, 289.9)], 1.45)
    box(g, 716.14, 308.17, 61.46, 18.8, 3.13, 'softmax')
    operator(g, 792.4, 332.98, 9.31, '×')
    arrow(g, [(746.69, 326.88), (746.69, 333.01), (783.13, 333.01)], 1.45)
    arrow(g, [(846.18, 303.73), (846.18, 332.96), (801.71, 332.95)], 1.45)
    arrow(g, [(779.42, 119.18), (779.42, 93.07), (676.1, 93.07), (676.1, 511.82), (783.47, 511.82)], 1.45)
    box(g, 686.19, 176.37, 54.32, 27.68, 4.61, 'project')
    box(g, 686.02, 218.33, 53.8, 19.15, 3.19, 'dequant')
    arrow(g, [(779.42, 203.45), (779.84, 218.58)], 1.45)
    arrow(g, [(846.1, 203.45), (846.38, 218.41)], 1.45)
    rope(g, 696.46, 250.19, 32.9, 16.37)
    rope(g, 763.66, 250.02, 32.9, 16.54)
    cache(g, 687.23, 280.49, 51.19, 19.85, 2.48, 'read')
    cache(g, 820.77, 284.14, 51.19, 19.67, 2.46, 'read')
    arrow(g, [(760.27, 299.2), (760.27, 303.56), (803.55, 303.56), (803.55, 317.34), (777.44, 317.34)], 1.45)
    arrow(g, [(712.77, 237.4), (712.74, 250.07)], 1.45)
    arrow(g, [(846.46, 237.05), (846.1, 282.24)], 1.45)
    arrow(g, [(779.77, 237.57), (779.89, 250.06)], 1.45)
    arrow(g, [(738.33, 290.28), (751.06, 289.8)], 1.45)
    arrow(g, [(712.83, 266.47), (712.74, 280.38)], 1.45)
    arrow(g, [(779.47, 95.68), (779.42, 119.08)], 1.45)
    arrow(g, [(792.2, 392.87), (791.95, 405.61)], 1.45)
    box(g, 733.72, 437.52, 116.65, 20.02, 3.34, 'project')
    arrow(g, [(791.96, 425.25), (791.96, 437.5)], 1.45)
    operator(g, 792.78, 511.82, 9.42, '+')
    arrow(g, [(791.96, 457.46), (792.2, 469.69)], 1.45)
    arrow(g, [(792.65, 521.18), (792.73, 533.25)], 1.45)
    box(g, 734.42, 533.28, 116.65, 27.68, 4.61, 'norm')
    box(g, 733.89, 469.73, 116.65, 20.2, 3.37, 'dequant')
    box(g, 733.72, 405.84, 116.65, 19.5, 3.25, 'quant')
    box(g, 734.59, 353.96, 115.95, 23.68, 3.95, 'norm')
    box(g, 733.98, 560.0, 115.95, 16.37, 2.73, 'max')
    box(g, 733.81, 379.29, 116.65, 13.58, 2.26, 'max')
    arrow(g, [(793.0, 490.71), (793.24, 502.94)], 1.45)
    arrow(g, [(792.48, 342.38), (792.48, 353.87)], 1.45)
    enclosure(g, 682.88, 115.27, 59.89, 153.03, 2.42, 'tlmm')
    enclosure(g, 749.91, 114.22, 60.06, 153.56, 2.43, 'tlmm')
    enclosure(g, 817.81, 113.52, 57.8, 153.03, 2.34, 'tlmm')
    enclosure(g, 682.36, 274.57, 194.47, 69.29, 2.8, 'da')
    enclosure(g, 733.55, 352.91, 119.78, 40.04, 1.62, 'rms_max')
    enclosure(g, 731.46, 531.54, 122.22, 46.48, 1.88, 'rms_max')
    enclosure(g, 731.46, 402.53, 121.87, 120.83, 4.88, 'tlmm')
    g = group(g, 'decode-attention-labels')
    label(g, 'Quant', 751.85, 138.2, 20.37)
    label(g, 'Deq', 699.28, 231.99, 16.02)
    label(g, 'Deq', 765.28, 231.53, 16.02)
    label(g, 'Deq', 832.76, 231.26, 16.02)
    label(g, 'K Proj', 692.36, 195.55, 17.41)
    label(g, 'Q Proj', 755.41, 193.25, 17.41)
    label(g, 'V Proj', 824.86, 194.1, 17.41)
    label(g, 'Softmax', 721.37, 321.8, 14.45)
    label(g, 'RoPE', 702.61, 261.03, 10.1)
    label(g, 'RoPE', 769.84, 262.06, 10.1)
    label(g, 'K Cache', 691.51, 296.05, 13.06)
    label(g, 'V Cache', 824.56, 299.58, 13.06)
    label(g, 'MHA', 831.51, 106.91, 17.41)
    label(g, 'Output Proj', 739.89, 452.71, 20.37)
    label(g, 'Quant', 764.61, 421.25, 20.37)
    label(g, 'Find Max', 762.7, 573.38, 15.32)
    label(g, 'Find Max', 762.97, 391.25, 15.32)
    label(g, 'RMS Norm', 747.54, 371.67, 20.37)
    label(g, 'RMS Norm', 750.62, 554.04, 20.37)
    label(g, 'De-quant', 750.88, 484.65, 20.37)


def decode_pipeline(root):
    g = group(root, 'decode-pipeline')
    box(g, 478.14, 197.09, 135.28, 48.75, 2.9, 'embed')
    token(g, 482.32, 123.1, 123.26, 38.82)
    arrow(g, [(545.87, 245.84), (546.27, 271.58)], 2.18)
    box(g, 477.1, 271.61, 138.41, 86.01, 5.62, 'paper')
    token(g, 484.93, 469.73, 123.26, 46.14)
    box(g, 479.01, 389.82, 134.41, 49.97, 5.31, 'lm_head')
    arrow(g, [(546.29, 357.61), (546.21, 389.76)], 2.18)
    wire(g, [(616.55, 266.6), (659.7, 92.98)], 'ink', 2.18, [8.71, 6.53])
    wire(g, [(614.46, 363.01), (659.66, 542.1)], 'ink', 2.18, [8.71, 6.53])
    arrow(g, [(546.21, 439.79), (546.62, 469.66)], 2.18)
    arrow(g, [(543.89, 161.92), (543.43, 191.97)], 2.18)
    cross(g, 621.13, 302.36, 11.04, 12.3)
    arrow(g, [(468.56, 115.26), (614.84, 115.26)], 3.26, True)
    arrow(g, [(472.92, 535.72), (627.82, 536.85)], 3.26, True)
    g = group(g, 'decode-pipeline-labels')
    label(g, 'Input', 520.52, 216.01, 20.37)
    label(g, 'Embedding', 495.63, 240.39, 20.37)
    label(g, 'to', 535.33, 147.95, 20.37)
    label(g, 'N', 638.56, 318.92, 29.07, 'ink', 'italic')
    label(g, 'LM Head', 508.4, 409.81, 20.37)
    label(g, 'Linear', 522.15, 434.19, 20.37)
    label(g, 'Bitnet', 519.85, 293.24, 20.37)
    label(g, 'Transformer', 494.08, 312.74, 20.37)
    label(g, 'Decoder', 510.27, 332.23, 20.37)
    label(g, 'Block(', 484.69, 351.73, 20.37)
    label(g, 'Decode', 536.75, 351.73, 20.37, 'decode_text')
    label(g, ')', 600.45, 351.73, 20.37)
    label(g, 'Happy', 517.01, 501.44, 20.37)
    label(g, 'Decode (GEMV)', 470.44, 103.98, 23.16)
    label(g, 'TOPT', 525.96, 563.8, 23.16)


def prefill_pipeline(root):
    g = group(root, 'prefill-pipeline')
    box(g, 275.31, 195.52, 135.28, 48.75, 2.9, 'embed')
    arrow(g, [(342.86, 244.27), (343.94, 271.3)], 2.18)
    box(g, 277.05, 270.04, 135.28, 85.83, 5.61, 'paper')
    token(g, 283.5, 467.99, 123.26, 46.14)
    box(g, 277.58, 388.08, 134.41, 49.97, 5.31, 'lm_head')
    arrow(g, [(344.78, 355.87), (344.85, 387.98)], 2.18)
    arrow(g, [(344.78, 438.05), (345.18, 467.92)], 2.18)
    arrow(g, [(340.95, 155.48), (341.17, 190.57)], 2.18)
    cross(g, 419.7, 300.62, 11.04, 12.3)
    arrow(g, [(406.76, 490.97), (458.97, 490.97), (458.97, 142.42), (482.16, 142.42)], 2.18)
    arrow(g, [(268.0, 114.57), (422.91, 115.7)], 3.26, True)
    box(g, 273.68, 124.16, 47.36, 24.9, 0, 'make')
    box(g, 325.39, 124.16, 28.38, 24.9, 0, 'the')
    box(g, 357.95, 124.16, 54.32, 24.9, 0, 'da')
    arrow(g, [(272.01, 535.19), (426.91, 536.33)], 3.26, True)
    g = group(g, 'prefill-pipeline-labels')
    label(g, 'Input', 316.0, 213.87, 20.37)
    label(g, 'Embedding', 291.11, 238.25, 20.37)
    label(g, 'N', 435.39, 317.52, 29.07, 'ink', 'italic')
    label(g, 'LM Head', 307.01, 408.07, 20.37)
    label(g, 'Linear', 320.76, 432.46, 20.37)
    label(g, 'Bitnet', 317.88, 290.98, 20.37)
    label(g, 'Transformer', 292.29, 310.47, 20.37)
    label(g, 'Decoder', 308.3, 329.97, 20.37)
    label(g, 'Block(', 289.85, 349.46, 20.37)
    label(g, 'Prefill', 341.91, 349.46, 20.37, 'dequant_edge')
    label(g, ')', 391.54, 349.46, 20.37)
    label(g, 'to', 336.21, 497.58, 20.37)
    label(g, 'Prefill (GEMM)', 273.96, 103.03, 23.16)
    label(g, 'Make the choice', 273.68, 143.66, 20.37, 'prompt_text')
    label(g, 'TTFT', 327.0, 562.5, 23.16)


def prefill_attention(root):
    g = group(root, 'prefill-attention')
    box(g, 22.09, 87.5, 208.75, 495.14, 8.54, 'panel')
    box(g, 105.57, 178.12, 54.32, 27.68, 4.61, 'project')
    box(g, 172.42, 178.29, 54.32, 27.68, 4.61, 'project')
    box(g, 39.06, 121.53, 187.68, 27.68, 4.61, 'quant_shared')
    arrow(g, [(132.73, 149.13), (132.64, 178.03)], 1.45)
    arrow(g, [(132.07, 161.49), (66.48, 161.49), (66.48, 178.6)], 1.45)
    arrow(g, [(132.64, 161.49), (199.38, 161.49), (199.38, 178.09)], 1.45)
    box(g, 105.74, 220.94, 54.84, 18.98, 3.16, 'dequant')
    box(g, 173.29, 220.77, 52.93, 18.63, 3.1, 'dequant')
    arrow(g, [(66.51, 206.23), (66.13, 220.56)], 1.45)
    operator(g, 111.66, 291.37, 9.31, '×')
    arrow(g, [(133.29, 268.73), (133.29, 291.3), (120.97, 291.3)], 1.45)
    box(g, 59.78, 312.35, 61.46, 18.8, 3.13, 'softmax')
    operator(g, 145.95, 322.18, 9.31, '×')
    arrow(g, [(146.46, 389.73), (146.22, 402.48)], 1.45)
    box(g, 87.98, 434.22, 116.65, 20.02, 3.34, 'project')
    arrow(g, [(146.22, 421.94), (146.22, 434.19)], 1.45)
    operator(g, 145.38, 501.04, 9.42, '+')
    arrow(g, [(132.81, 121.45), (132.81, 95.33), (25.55, 95.33), (25.55, 501.0), (136.07, 501.0)], 1.45)
    arrow(g, [(146.22, 454.15), (146.46, 466.38)], 1.45)
    arrow(g, [(145.17, 510.38), (145.25, 522.46)], 1.45)
    box(g, 87.11, 522.48, 116.65, 27.68, 4.61, 'norm')
    box(g, 39.41, 178.64, 54.32, 27.68, 4.61, 'project')
    box(g, 39.23, 220.6, 53.8, 19.33, 3.22, 'dequant')
    arrow(g, [(132.64, 205.71), (133.06, 220.85)], 1.45)
    arrow(g, [(199.49, 205.88), (199.78, 220.85)], 1.45)
    rope(g, 49.68, 252.46, 32.9, 16.54)
    rope(g, 116.88, 252.46, 32.9, 16.37)
    cache(g, 30.7, 286.75, 51.01, 19.85, 2.48, 'write')
    cache(g, 174.68, 283.79, 51.19, 19.85, 2.48, 'write')
    arrow(g, [(111.63, 300.77), (111.63, 302.09), (90.51, 302.09), (90.51, 312.38)], 1.45)
    arrow(g, [(66.17, 239.83), (66.13, 252.5)], 1.45)
    arrow(g, [(199.67, 239.31), (200.09, 283.77)], 1.45)
    arrow(g, [(133.16, 239.83), (133.29, 252.33)], 1.45)
    box(g, 88.16, 466.6, 116.65, 20.02, 3.34, 'dequant')
    arrow(g, [(204.74, 476.44), (220.4, 476.44), (220.4, 501.06), (154.75, 501.06)], 1.45)
    box(g, 87.98, 402.53, 116.65, 19.5, 3.25, 'quant')
    arrow(g, [(132.64, 97.94), (132.74, 121.35)], 1.45)
    box(g, 88.85, 350.65, 115.95, 23.85, 3.98, 'norm')
    box(g, 88.42, 551.99, 115.95, 16.19, 2.7, 'max')
    box(g, 88.07, 375.98, 116.65, 13.75, 2.29, 'max')
    wire(g, [(276.25, 266.66), (231.79, 91.59)], 'ink', 2.18, [8.71, 6.53])
    wire(g, [(278.16, 357.61), (233.18, 545.62)], 'ink', 2.18, [8.71, 6.53])
    arrow(g, [(56.38, 269.95), (56.38, 274.49), (47.68, 274.49), (47.68, 285.55)], 1.45)
    arrow(g, [(173.29, 230.08), (167.91, 230.08), (167.91, 322.19), (155.27, 322.18)], 1.45)
    arrow(g, [(121.15, 321.66), (136.52, 322.06)], 1.45)
    arrow(g, [(145.87, 331.58), (146.22, 349.04)], 1.45)
    arrow(g, [(86.09, 536.24), (63.78, 536.42)], 2.18)
    enclosure(g, 103.13, 116.83, 60.06, 153.38, 2.43, 'tlmm')
    enclosure(g, 171.03, 116.13, 57.98, 153.03, 2.34, 'tlmm')
    enclosure(g, 29.14, 276.83, 200.21, 61.11, 2.47, 'rpa')
    enclosure(g, 83.63, 346.47, 122.22, 46.48, 1.88, 'rms_max')
    enclosure(g, 83.28, 400.09, 122.04, 113.34, 4.58, 'tlmm')
    enclosure(g, 84.85, 520.92, 122.22, 46.48, 1.88, 'rms_max')
    arrow(g, [(79.54, 269.43), (85.99, 269.43), (85.99, 291.28), (102.24, 291.28)], 1.45)
    enclosure(g, 36.1, 117.7, 60.06, 153.03, 2.43, 'tlmm')
    g = group(g, 'prefill-attention-labels')
    label(g, 'Quant', 105.73, 140.9, 20.37)
    label(g, 'Deq', 52.53, 234.3, 16.02)
    label(g, 'Deq', 118.54, 233.84, 16.02)
    label(g, 'Deq', 185.38, 233.77, 16.02)
    label(g, 'K Proj', 45.61, 197.86, 17.41)
    label(g, 'Q Proj', 108.67, 195.56, 17.41)
    label(g, 'V Proj', 178.12, 196.41, 17.41)
    label(g, 'Output Proj', 94.1, 449.46, 20.37)
    label(g, 'RMS Norm', 99.91, 542.06, 20.37)
    label(g, 'Softmax', 64.75, 327.85, 14.45)
    label(g, 'RoPE', 55.87, 263.34, 10.1)
    label(g, 'RoPE', 123.1, 264.37, 10.1)
    label(g, 'K Cache', 35.71, 302.68, 13.06)
    label(g, 'V Cache', 178.98, 298.96, 13.06)
    label(g, 'Quant', 118.83, 417.99, 20.37)
    label(g, 'De-quant', 105.4, 481.83, 20.37)
    label(g, 'MHA', 184.76, 109.22, 17.41)
    label(g, 'Find Max', 117.03, 565.22, 15.32)
    label(g, 'Find Max', 117.18, 388.0, 15.32)
    label(g, 'RMS Norm', 102.86, 369.48, 20.37)
    label(g, 'FFN', 28.93, 541.76, 17.41)


def engine_legend(root):
    g = group(root, 'engine-legend')
    wire(g, [(254.51, 578.28), (280.51, 578.28)], 'tlmm', 6.53, [19.59, 6.53])
    wire(g, [(394.14, 578.81), (420.14, 578.81)], 'rpa', 6.53, [19.59, 6.53])
    wire(g, [(525.58, 578.28), (551.58, 578.28)], 'rms_max', 6.53, [19.59, 6.53])
    wire(g, [(460.64, 578.28), (486.64, 578.28)], 'da', 6.53, [19.59, 6.53])
    g = group(g, 'engine-legend-labels')
    label(g, 'TLMM-FUSE', 276.7, 584.99, 20.37)
    label(g, 'RPA', 416.62, 585.02, 20.37)
    label(g, 'RMS-MAX', 550.29, 586.44, 20.37)
    label(g, 'DA', 484.46, 584.86, 20.37)


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    ET.SubElement(root, "title").text = "TeLLMe prefill and generation dataflow"
    defs = ET.SubElement(root, "defs")
    for size in ("standard", "wide"):
        length = LAYOUT["arrow_length"] if size == "standard" else 9.79
        marker = element(defs, "marker", id=size, markerUnits="userSpaceOnUse",
                         markerWidth=length, markerHeight=length, refX=length/2, refY=length/2,
                         orient="auto-start-reverse")
        element(marker, "polygon", points=f"0,0 {length},{length/2} 0,{length}", fill=PALETTE["wire"])
    element(root, "rect", width=width, height=height, fill=PALETTE["paper"])
    clip = element(defs, "clipPath", id="header-crop")
    element(clip, "rect", x=0, y=0, width=LAYOUT["title_clip"], height=65)
    running_title(root)
    prefill_attention(root)
    decode_attention(root)
    feed_forward(root)
    prefill_pipeline(root)
    decode_pipeline(root)
    engine_legend(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
