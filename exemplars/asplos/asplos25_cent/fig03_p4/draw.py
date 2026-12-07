"""Rebuild Figure 3 from measured vector geometry. All coordinates are pixels."""
from math import cos, hypot, radians, sin
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "panel": "#F1F2F1", "ink": "#000000",
    "outline": "#172C51", "weight": "#9DC3E6", "cache": "#F8CAAC",
    "compute": "#A9D18E", "norm": "#FFE699", "vector": "#4471C4",
    "score": "#EC7C30", "none": "none",
}
FONTS = {"serif": "Nimbus Roman"}
LAYOUT = {"width": 982, "height": 1037, "stroke": 2.387,
          "type_size": 30.48, "arrow_length": 14.32, "arrow_halfwidth": 7.16}


def element(parent, tag, **attrs):
    clean = {k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
             for k, v in attrs.items()}
    return ET.SubElement(parent, tag, clean)


def box(g, x, y, width, height, fill="none", edge="outline", radius=0):
    return element(g, "rect", x=x, y=y, width=width, height=height, rx=radius,
                   fill=PALETTE[fill], stroke=PALETTE[edge], stroke_width=LAYOUT["stroke"])


def line(g, x1, y1, x2, y2, width, color="ink", dash=None):
    attrs = {"stroke_dasharray": dash} if dash else {}
    element(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE[color],
            stroke_width=width, **attrs)


def arrow(g, *points, width=2.39):
    """Draw a routed arrow, trimming the shaft to the triangular head."""
    x, y = points[-1]
    dx, dy = x - points[-2][0], y - points[-2][1]
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length
    bx, by = x - ux * LAYOUT["arrow_length"], y - uy * LAYOUT["arrow_length"]
    half = LAYOUT["arrow_halfwidth"]
    def pairs(coords):
        return " ".join(f"{px:.3f},{py:.3f}" for px, py in coords)
    element(g, "polyline", points=pairs([*points[:-1], (bx+ux, by+uy)]),
            stroke=PALETTE["ink"], stroke_width=width, fill="none")
    element(g, "polygon", points=pairs([(x,y), (bx-uy*half,by+ux*half),
                                       (bx+uy*half,by-ux*half)]), fill=PALETTE["ink"])


def dots(g, x, y, dx, dy, r=1.58):
    for i in range(3):
        element(g, "circle", cx=x+i*dx, cy=y+i*dy, r=r)


# Typesetting advances in reference pixels; new labels use the font metrics.
TEXT_OFFSETS = {
    'Query': [0.0, 23.29, 37.68, 52.04, 62.8],
    'Key': [0.0, 23.29, 35.88],
    'Value': [0.0, 19.75, 32.34, 41.31, 57.43],
    'FFN Input': [0.0, 17.92, 34.08, 57.37, 64.53, 75.23, 91.36, 105.75, 121.87],
    'W1': [0.0, 28.69],
    'W3': [0.0, 28.69],
    'SiLU': [0.0, 16.11, 26.81, 44.69],
    'Output': [0.0, 23.29, 37.68, 46.64, 62.77, 77.15],
    'Score': [0.0, 17.86, 30.39, 46.46, 57.16],
    'Input': [0.0, 10.7, 26.76, 41.09, 57.16],
    'Input Emb.': [0.0, 10.7, 26.76, 41.09, 57.16, 66.09, 73.25, 92.91, 116.17, 132.24],
    'Next Token': [0.0, 23.29, 35.82, 51.94, 60.88, 68.04, 84.19, 100.32, 114.65, 128.94],
    'Previous Token': [0.0, 17.86, 28.56, 41.09, 57.16, 66.09, 80.41, 96.48, 108.98, 116.14, 132.24, 148.3, 162.63, 176.93],
    'Emb.': [0.0, 19.72, 43.04, 59.17],
    'SoftMax': [0.0, 17.86, 32.19, 42.89, 51.82, 78.74, 93.03],
    'Top-k': [0.0, 16.1, 32.16, 48.03, 58.46],
    'Sampling': [0.0, 17.86, 30.39, 55.42, 71.48, 78.65, 87.58, 103.64],
    'Self': [0.0, 17.92, 30.51, 39.48],
    'Attention': [0.0, 23.29, 32.25, 42.95, 57.25, 75.11, 84.07, 93.0, 109.07],
    'Feed': [0.0, 19.66, 32.19, 46.49],
    'Forward': [0.0, 19.66, 33.99, 48.29, 71.51, 85.84, 100.14],
    'Add &': [0.0, 23.29, 37.62, 53.68, 60.84],
    'Norm': [0.0, 23.23, 37.56, 48.26],
    'Prompt:': [0.0, 19.72, 32.31, 48.44, 73.56, 91.48, 102.24],
    'LLM is a': [0.0, 19.72, 37.68, 66.33, 73.56, 82.52, 95.08, 102.3],
    '(a) LLM Example': [0.0, 10.7, 26.76, 35.73, 44.66, 64.35, 85.81, 114.59, 121.66, 143.12, 159.18, 173.51, 200.34, 216.43, 225.36],
    '(c) Llama2 Block Architecture': [0.0, 10.7, 25.06, 34.02, 42.95, 62.7, 71.64, 87.76, 112.88, 129.01, 145.13, 152.29, 172.05, 180.98, 197.1, 211.46, 227.62, 234.78, 256.3, 268.89, 283.25, 301.17, 310.11, 319.07, 333.43, 347.78, 358.48, 374.64, 389.0],
    '(b) Decoder': [0.0, 10.76, 28.68, 37.68, 46.64, 68.16, 82.52, 96.88, 111.26, 129.19, 143.55],
    'Rotary Embedding': [0.0, 19.66, 33.99, 42.92, 58.99, 71.48, 84.01, 92.94, 110.84, 134.07, 148.39, 162.69, 178.75, 193.08, 202.01, 218.08],
    'Out': [0.0, 23.23, 37.56],
    'Wo': [0.0, 26.84],
    '...': [0.0, 7.16, 14.32],
    'useful': [0.0, 16.13, 26.86, 41.15, 51.85, 67.98],
    'Decoder': [0.0, 23.29, 35.82, 50.11, 66.18, 80.51, 94.8],
    'tool': [0.0, 8.93, 25.0, 39.32],
    'Prefill Stage': [-0.0, 17.92, 28.68, 41.27, 52.04, 61.0, 69.96, 78.92, 86.08, 104.01, 111.17, 125.53, 141.66],
    'Decoding Stage': [-0.0, 23.29, 35.82, 50.11, 66.18, 80.51, 89.44, 105.5, 119.83, 128.76, 144.86, 153.79, 168.08, 184.15],
    'Wq': [0.0, 28.69],
    'RMSNorm': [0.0, 19.72, 44.84, 60.97, 80.72, 96.85, 109.4],
    'Wv': [0.0, 28.69],
    'Wk': [0.0, 28.69],
    'Cache': [0.0, 21.46, 33.99, 48.29, 64.35],
    'Softmax': [0.0, 16.13, 30.51, 39.48, 48.44, 71.73, 86.12],
    'W2': [0.0, 28.69],
    'ELAdd': [0.0, 19.72, 35.88, 55.6, 71.73],
    'ELMul': [0.0, 19.66, 35.76, 62.58, 78.65],
}


def label(g, x, y, value, style="regular", size=None, angle=0):
    if value == "=":
        y += 0.45
    attrs = {"transform": f"rotate({angle} {x} {y})"} if angle else {}
    positions = x
    if value in TEXT_OFFSETS:
        scale = (size or LAYOUT["type_size"]) / (34.06 if value == "SiLU" else 28.69 if value == "..." else 30.48)
        positions = " ".join(f"{x + scale * offset:.2f}" for offset in TEXT_OFFSETS[value])
    element(g, "text", x=positions, y=y, font_family=FONTS["serif"],
            font_size=size or LAYOUT["type_size"], font_style="italic" if style=="italic" else "normal",
            font_weight="bold" if style=="bold" else "normal", **attrs).text = value


def product(g, x, y, half=8.2):
    for sign in (-1, 1):
        line(g, x-half, y-sign*half, x+half, y+sign*half, 2.35)


def operator(g, x, y, radius, multiply=False):
    w = radius * .202
    element(g, "circle", cx=x, cy=y, r=radius-w/2, stroke=PALETTE["ink"],
            stroke_width=w, fill="none")
    for angle in ((45, 135) if multiply else (0, 90)):
        dx, dy = (radius-w/2)*cos(radians(angle)), (radius-w/2)*sin(radians(angle))
        line(g, x-dx, y-dy, x+dx, y+dy, w)


def backgrounds(root):
    g = element(root, "g", id="backgrounds")
    box(g, 20.05, 19.99, 214.75, 957.74, 'panel', 'none')
    box(g, 481.77, 19.99, 479.62, 955.95, 'panel', 'none')
    box(g, 254.49, 19.99, 209.38, 955.95, 'panel', 'none')


def zoom_guides(root):
    g = element(root, "g", id="zoom-guides")
    line(g, 221.38, 425.57, 255.7, 20.9, 1.79, 'ink', dash='7.16 5.37')
    line(g, 221.38, 627.75, 256.66, 977.04, 1.79, 'ink', dash='7.16 5.37')
    line(g, 450.46, 162.37, 482.8, 20.9, 1.79, 'ink', dash='7.16 5.37')
    line(g, 450.46, 611.64, 482.8, 976.64, 1.79, 'ink', dash='7.16 5.37')


def generation_example(root):
    g = element(root, "g", id="generation-example")
    # Each entry places one visible decoder in the three time steps.
    decoder_rows = (
        (171.26, 98.79, 207.0),
        (248.24, 98.97, 283.35),
        (437.99, 97.89, 474.32),
        (514.96, 98.13, 550.67),
        (702.95, 98.79, 739.61),
        (779.91, 99.03, 815.96),
    )
    for top, label_x, baseline in decoder_rows:
        box(g, 90.74, top, 121.69, 48.33, "none", "ink")
        label(g, label_x, baseline, "Decoder")
    arrow(g, (150.69, 898.96), (151.25, 949.4), width=3.58)
    box(g, 81.79, 153.35, 141.38, 214.83, 'none', 'ink', radius=9.86)
    arrow(g, (150.69, 120.25), (150.87, 154.0), width=3.58)
    box(g, 81.79, 421.89, 141.38, 209.44, 'none', 'ink', radius=9.83)
    box(g, 81.79, 686.83, 141.38, 213.02, 'none', 'ink', radius=9.85)
    arrow(g, (150.76, 367.27), (150.69, 421.25), width=3.58)
    arrow(g, (150.69, 630.44), (150.71, 685.76), width=3.58)
    arrow(g, (60.31, 38.79), (60.31, 360.45), width=2.39)
    arrow(g, (60.31, 384.29), (60.31, 944.24), width=2.39)
    arrow(g, (150.69, 218.7), (150.89, 246.75), width=3.58)
    arrow(g, (150.69, 295.67), (150.69, 319.96), width=3.58)
    arrow(g, (150.69, 485.43), (150.89, 513.47), width=3.58)
    arrow(g, (150.69, 562.4), (151.3, 590.45), width=3.58)
    arrow(g, (150.69, 750.38), (150.89, 778.42), width=3.58)
    arrow(g, (150.69, 827.36), (150.81, 855.4), width=3.58)
    label(g, 95.57, 61.11, 'Prompt:', style='bold')
    label(g, 95.57, 98.78, 'LLM is a')
    label(g, 144.78, 967.84, '...', size=28.69)
    label(g, 66.22, 404.71, 'useful')
    label(g, 131.66, 327.76, '…', angle=90)
    label(g, 74.75, 667.6, 'tool')
    product(g, 162.95, 341.28, 7.38)
    label(g, 181.86, 349.83, 'N', style='bold')
    label(g, 44.74, 264.98, 'Prefill Stage', angle=-90)
    label(g, 43.85, 759.89, 'Decoding Stage', angle=-90)
    label(g, 130.82, 592.36, '…', angle=90)
    product(g, 162.05, 605.88, 7.38)
    label(g, 180.97, 614.43, 'N', style='bold')
    label(g, 131.72, 861.65, '…', angle=90)
    product(g, 162.95, 875.17, 7.38)
    label(g, 181.86, 883.72, 'N', style='bold')


def decoder(root):
    g = element(root, "g", id="decoder")
    box(g, 269.71, 101.46, 180.75, 42.95, 'none', 'outline', radius=3.5)
    arrow(g, (358.28, 71.91), (358.29, 100.19), width=3.57)
    arrow(g, (372.91, 143.51), (372.6, 226.3), width=3.58)
    box(g, 269.71, 674.3, 180.75, 73.4, 'none', 'outline', radius=6.9)
    box(g, 269.71, 767.39, 180.75, 44.75, 'none', 'outline', radius=7.44)
    box(g, 269.71, 831.83, 180.75, 73.4, 'none', 'outline', radius=12.23)
    arrow(g, (362.01, 904.33), (361.86, 937.9), width=3.58)
    box(g, 307.29, 226.75, 132.43, 75.19, 'compute', 'outline', radius=7.4)
    box(g, 305.5, 427.26, 134.22, 78.77, 'compute', 'outline', radius=5.97)
    box(g, 307.29, 319.84, 132.43, 76.97, 'norm', 'outline', radius=12.83)
    box(g, 305.5, 522.14, 134.22, 76.97, 'norm', 'outline', radius=12.81)
    line(g, 372.6, 318.48, 372.6, 301.06, 3.58, 'ink')
    line(g, 370.81, 521.49, 371.05, 505.12, 3.58, 'ink')
    arrow(g, (371.31, 395.94), (370.81, 427.74), width=3.58)
    arrow(g, (360.08, 610.73), (360.07, 673.3), width=3.57)
    box(g, 269.71, 162.3, 182.54, 449.34, 'none', 'ink', radius=9.36)
    element(g, "path", d="M372.6 188.26 C397.60 188.26 419.40 197.5 419.40 207.7 V214", fill="none", stroke=PALETTE["ink"], stroke_width=3.58)
    arrow(g, (419.4, 212.4), (419.4, 226.8), width=3.58)
    element(g, "path", d="M372.6 188.26 C347.60 188.26 325.80 197.5 325.80 207.7 V214", fill="none", stroke=PALETTE["ink"], stroke_width=3.58)
    arrow(g, (325.8, 212.4), (325.8, 226.8), width=3.58)
    line(g, 360.07, 831.17, 360.46, 811.24, 3.58, 'ink')
    line(g, 360.22, 766.69, 360.07, 746.79, 3.58, 'ink')
    arrow(g, (372.6, 177.19), (281.74, 177.19), (281.74, 357.68), (306.39, 357.68), width=3.58)
    arrow(g, (371.93, 404.4), (278.92, 404.4), (278.92, 558.45), (304.6, 558.45), width=3.58)
    label(g, 289.56, 133.81, 'Input Emb.')
    label(g, 292.47, 972.79, 'Next Token')
    label(g, 262.84, 64.68, 'Previous Token')
    product(g, 385.17, 643.13, 7.38)
    label(g, 404.09, 651.68, 'N', style='bold')
    label(g, 317.17, 705.37, 'Output')
    label(g, 327.03, 734.05, 'Emb.')
    label(g, 306.15, 802.71, 'SoftMax')
    label(g, 323.14, 863.32, 'Top-k')
    label(g, 300.54, 892.02, 'Sampling')
    label(g, 347.67, 257.96, 'Self', style='bold')
    label(g, 309.61, 286.65, 'Attention', style='bold')
    label(g, 340.34, 460.24, 'Feed', style='bold')
    label(g, 313.59, 488.92, 'Forward', style='bold')
    label(g, 330.08, 351.55, 'Add &')
    label(g, 336.52, 380.23, 'Norm')
    label(g, 329.29, 553.85, 'Add &')
    label(g, 335.74, 582.53, 'Norm')


def projection_stack(parent, name, layers, ellipsis):
    """Draw overlapping per-head weights from back to front."""
    g = element(parent, "g", id=f"{name}-weights")
    for x, y, width, height in layers:
        box(g, x, y, width, height, "weight", "outline")
    dots(g, *ellipsis)


def attention_projections(root):
    g = element(root, "g", id="attention-projections")
    arrow(g, (603.49, 48.43), (498.93, 48.43), (498.93, 595.89), (547.1, 595.89), width=2.39)
    line(g, 695.64, 40.58, 781.95, 41.06, 5.37, 'ink')
    arrow(g, (620.45, 239.28), (620.48, 262.4), width=2.39)
    arrow(g, (767.2, 239.28), (767.23, 263.0), width=2.39)
    arrow(g, (738.57, 42.37), (738.59, 73.49), width=2.38)
    projection_stack(g, "query", [
        (557.84, 162.31, 59.06, 50.13),
        (565.0, 169.47, 59.06, 50.12),
        (590.05, 189.16, 59.06, 50.12),
    ], (568.02, 174.49, 8.68, 5.61))
    projection_stack(g, "value", [
        (849.55, 169.47, 59.06, 48.33),
        (856.71, 174.84, 59.06, 50.12),
        (885.34, 196.31, 57.27, 48.34),
    ], (860.11, 179.67, 8.7, 5.6))
    projection_stack(g, "key", [
        (704.59, 164.1, 59.06, 48.34),
        (711.75, 169.47, 59.06, 50.12),
        (736.8, 189.16, 59.06, 50.12),
    ], (714.53, 175.21, 8.68, 5.61))
    arrow(g, (737.25, 106.81), (604.37, 137.3), width=2.38)
    arrow(g, (736.78, 106.82), (736.8, 136.15), width=2.38)
    arrow(g, (735.0, 106.81), (869.83, 142.02), width=2.4)
    label(g, 614.39, 51.01, 'Input')
    label(g, 573.11, 292.42, 'Rotary Embedding', style='italic')
    product(g, 590.37, 148.94, 8.26)
    label(g, 599.0, 225.08, 'Wq')
    product(g, 736.86, 149.55, 8.25)
    label(g, 672.85, 101.6, 'RMSNorm', style='italic')
    label(g, 894.53, 232.6, 'Wv')
    product(g, 883.37, 152.7, 8.25)
    label(g, 746.16, 227.11, 'Wk')
    label(g, 907.94, 298.77, '=', size=43.01)
    label(g, 614.6, 155.7, 'heads', size=30.48, angle=38)


def attention_cache_and_output(root):
    g = element(root, "g", id="attention-cache-and-output")
    box(g, 879.97, 463.05, 59.06, 89.51, 'cache', 'outline')
    line(g, 878.18, 550.77, 936.26, 550.77, 5.37, 'vector')
    box(g, 890.71, 475.58, 59.06, 89.51, 'cache', 'outline')
    line(g, 888.92, 561.51, 947.0, 561.51, 5.37, 'vector')
    box(g, 566.79, 398.61, 103.8, 59.08, 'cache', 'outline')
    line(g, 667.01, 398.6, 667.01, 458.19, 5.37, 'vector')
    box(g, 577.53, 411.14, 103.79, 59.07, 'cache', 'outline')
    line(g, 679.53, 412.92, 679.53, 472.5, 5.37, 'vector')
    line(g, 590.05, 327.0, 651.5, 327.0, 5.37, 'vector')
    line(g, 590.05, 335.94, 651.5, 335.94, 5.37, 'vector')
    line(g, 590.05, 359.23, 651.5, 359.23, 5.37, 'vector')
    box(g, 897.87, 482.74, 59.06, 89.51, 'cache', 'outline')
    arrow(g, (762.74, 364.6), (762.74, 450.65), (695.64, 450.65), width=2.39)
    line(g, 584.68, 509.61, 686.45, 509.61, 5.37, 'score')
    line(g, 897.87, 568.67, 955.95, 568.67, 5.37, 'vector')
    box(g, 674.17, 559.72, 59.05, 73.4, 'weight', 'outline')
    line(g, 785.12, 597.32, 875.63, 597.32, 5.37, 'ink')
    line(g, 888.92, 327.0, 950.36, 327.0, 5.37, 'vector')
    line(g, 888.92, 334.15, 950.36, 334.15, 5.37, 'vector')
    line(g, 888.92, 357.44, 950.36, 357.44, 5.37, 'vector')
    line(g, 735.01, 327.0, 796.46, 327.0, 5.37, 'vector')
    line(g, 735.01, 334.15, 796.46, 334.15, 5.37, 'vector')
    line(g, 735.01, 357.44, 796.46, 357.44, 5.37, 'vector')
    box(g, 586.47, 420.09, 103.8, 59.07, 'cache', 'outline')
    line(g, 688.48, 420.1, 688.48, 479.66, 5.37, 'vector')
    arrow(g, (695.62, 522.13), (719.24, 522.14), width=2.39)
    line(g, 584.68, 516.77, 686.45, 516.77, 5.37, 'score')
    line(g, 584.68, 532.87, 686.45, 532.87, 5.37, 'score')
    dots(g, 675.66, 387.5, 7.25, 7.26)
    dots(g, 942.72, 448.16, 7.26, 7.26)
    arrow(g, (819.1, 522.13), (844.08, 522.14), width=2.39)
    arrow(g, (919.32, 364.6), (919.34, 446.07), width=2.38)
    arrow(g, (665.21, 595.82), (595.42, 595.53), width=2.38)
    arrow(g, (570.35, 620.59), (570.37, 656.86), width=2.39)
    label(g, 604.3, 349.64, '…')
    label(g, 507.06, 347.73, 'Query')
    label(g, 676.43, 348.28, 'Key')
    label(g, 810.77, 350.07, 'Value')
    product(g, 619.94, 375.76, 8.25)
    product(g, 860.17, 522.25, 8.26)
    label(g, 508.06, 532.49, 'Score')
    operator(g, 571.68, 599.65, 16.45)
    label(g, 802.9, 591.12, 'Out')
    label(g, 684.4, 610.52, 'Wo')
    product(g, 759.41, 597.44, 8.25)
    label(g, 903.72, 349.04, '…')
    label(g, 749.62, 349.04, '…')
    label(g, 610.34, 444.97, 'Key')
    label(g, 597.5, 473.65, 'Cache')
    label(g, 924.0, 560.58, 'Value', angle=-90)
    label(g, 952.68, 563.97, 'Cache', angle=-90)
    label(g, 623.75, 526.93, '…', size=28.69)
    label(g, 628.52, 506.94, '=', size=43.07)
    label(g, 898.27, 611.81, '=', size=43.01)
    label(g, 720.51, 531.47, 'Softmax', style='italic')
    label(g, 750.74, 321.36, '=', size=43.01)
    label(g, 606.64, 322.56, '=', size=43.01)


def gated_ffn(root):
    g = element(root, "g", id="gated-ffn")
    line(g, 735.01, 685.04, 825.52, 685.04, 5.37, 'ink')
    box(g, 810.18, 726.21, 94.85, 66.24, 'weight', 'outline')
    box(g, 661.64, 726.21, 94.85, 66.24, 'weight', 'outline')
    arrow(g, (858.47, 797.82), (858.5, 826.43), width=2.39)
    box(g, 532.79, 788.87, 68.0, 96.67, 'weight', 'outline')
    operator(g, 708.51, 841.81, 16.86, multiply=True)
    arrow(g, (821.51, 842.57), (731.43, 842.57), width=2.38)
    arrow(g, (708.14, 797.82), (708.17, 822.78), width=2.39)
    arrow(g, (686.65, 842.57), (638.37, 842.57), width=2.38)
    line(g, 570.99, 631.33, 498.78, 631.33, 2.39, 'ink')
    line(g, 498.78, 944.91, 498.78, 631.33, 2.39, 'ink')
    arrow(g, (568.58, 890.9), (568.58, 919.85), width=2.39)
    arrow(g, (496.99, 942.82), (542.02, 942.82), width=2.38)
    line(g, 638.37, 942.82, 724.68, 943.3, 5.37, 'ink')
    operator(g, 817.54, 945.84, 13.35, multiply=True)
    label(g, 716.64, 675.04, 'FFN Input')
    label(g, 835.92, 771.63, 'W1', size=30.54)
    label(g, 686.69, 772.11, 'W3')
    product(g, 705.26, 707.42, 8.26)
    label(g, 824.49, 856.64, 'SiLU', style='italic', size=34.06)
    label(g, 635.39, 927.99, 'Output')
    operator(g, 568.77, 943.84, 16.47)
    label(g, 506.66, 687.35, 'RMSNorm', style='italic', size=30.54)
    product(g, 858.02, 708.73, 8.26)
    label(g, 665.74, 691.7, '=', size=43.01)
    label(g, 544.24, 850.08, 'W2')
    product(g, 620.13, 842.5, 8.25)
    label(g, 600.96, 958.83, '=', size=43.01)
    label(g, 838.26, 921.25, 'ELAdd', style='italic')
    operator(g, 818.59, 906.89, 13.03)
    label(g, 835.88, 960.62, 'ELMul', style='italic')


def captions(root):
    g = element(root, "g", id="captions")
    label(g, 21.72, 1010.85, '(a) LLM Example', style='bold')
    label(g, 528.42, 1007.63, '(c) Llama2 Block Architecture', style='bold')
    label(g, 278.83, 1010.73, '(b) Decoder', style='bold')


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    element(root, "title").text = "LLM generation, decoder layers, and Llama2 block architecture"
    box(root, 0, 0, width, height, "paper", "none")
    backgrounds(root)
    zoom_guides(root)
    generation_example(root)
    decoder(root)
    attention_projections(root)
    attention_cache_and_output(root)
    gated_ffn(root)
    captions(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
