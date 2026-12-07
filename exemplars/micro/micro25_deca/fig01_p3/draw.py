"""Rebuild the DECA page crop with editable text and vector geometry."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", dense="#B4C6E7",
               quantized="#FFE699", sparse="#F8CAAC", engine="#F4B083")
FONTS = dict(sans="Liberation Sans", mono="DejaVu Sans Mono", libmono="Liberation Mono", serif="Liberation Serif",
             nimbus="Nimbus Roman", dejavu="DejaVu Serif",
             lato="Lato", inter="Inter", dvsans="DejaVu Sans")
LAYOUT = dict(canvas=(1012, 828), crop=(20, 20, 972, 776), row_height=22.12,
              dense=(49.75, 78.25, 63.15), quantized=(102, 315.85, 27.15),
              restored=(303.5, 254.85, 63.15), offline_array=(21.8, 569.15),
              online_array=(273.85, 549.15), offline_mask=(154.15, 551.9),
              online_mask=(424.9, 531.8), code_x=669.55, code_pitch=33.18, character_pitch=14.51)
WEIGHTS = ["a00", "0bc", "0d0"]
CODE = ["............", "//Decompress Ti+1", "for(r=0 to 16):", "{",
        "//Decompress", "//row r of Ti+1", "//using AVX VectorOps", "...", "}", "",
        "//GeMM Ti", "//using AMX MatrixOps", "TLoad Ti", "TComp Tout, Ti", "",
        "//Decompress Ti+2", "//GeMM Ti+1", "............"]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def box(g, x, y, w, h, fill="paper", stroke=2.25, **attrs):
    return node(g, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[fill],
                stroke=PALETTE["ink"], stroke_width=stroke, **attrs)


def line(g, x, y, x2, y2, width=2.25, **attrs):
    return node(g, "line", x1=x, y1=y, x2=x2, y2=y2, stroke=PALETTE["ink"],
                stroke_width=width, **attrs)


# Font size and horizontal scale for the printed diagram labels.
LABEL_TYPE = {
    'Dense BF16 Weight Tile': ('sans', 21.429, 0.962, -0.019, 0.396),
    'Quantization': ('sans', 20.924, 0.985, -0.252, 0.055),
    'Dense Quantized Tile': ('sans', 21.332, 0.965, -0.113, 0.401),
    'Sparse Format Gen': ('sans', 21.077, 0.979, 0.147, -0.071),
    'Sparse Quantized Tile': ('sans', 21.277, 0.97, -0.069, 0.261),
    'Dense': ('inter', 20.592, 0.957, 0.464, 0.225),
    'Activations': ('sans', 20.946, 0.986, -0.018, 0.121),
    'Output': ('sans', 21.624, 0.951, 0.156, 0.062),
    'Output tile': ('dvsans', 20.69, 0.871, 0.397, -0.076),
    'TMUL Engine': ('sans', 24.241, 0.951, 0.082, 0.115),
    'Sequence tile': ('inter', 23.315, 0.887, -0.153, 0.189),
    'Decompression': ('sans', 23.138, 1.001, -0.049, 0.064),
    'Sequence': ('sans', 23.403, 0.988, -0.006, 0.132),
    'nonzero': ('sans', 20.331, 1.013, -0.336, 0.029),
    'array': ('sans', 20.926, 0.976, 0.024, 0.15),
    'bitmask': ('sans', 20.608, 1.001, -0.077, 0.0),
    'OFFLINE': ('sans', 27.336, 0.943, 0.473, -0.089),
    'ONLINE': ('sans', 27.336, 0.949, 0.256, -0.189),
    'MEMORY': ('sans', 24.533, 0.949, 0.061, 0.048),
}


def label(g, x, y, value, size=20.7, font="sans", anchor="middle", **attrs):
    key = value
    if value == "Tile":
        key = "Output tile" if y < 65 else "Sequence tile"
    if key in LABEL_TYPE and font == "sans":
        font, size, sx, dx, dy = LABEL_TYPE[key]
        x += dx
        y += dy
        attrs["transform"] = f"translate({x} 0) scale({sx} 1)"
        x = 0
    t = node(g, "text", x=x, y=y, font_family=FONTS[font], font_size=size,
             text_anchor=anchor, **attrs)
    t.text = value
    return t


def arrow(g, x, start, end):
    base = end - (14.4 if end > start else -14.4)
    line(g, x, start, x, base, 2.85)
    node(g, "polygon", points=f"{x-7.25},{base} {x+7.25},{base} {x},{end}")


def dimension(g, left, right, y, value):
    line(g, left+5, y, right-5, y, 1.5)
    for tip, step in [(left, 7.8), (right, -7.8)]:
        node(g, "polygon", points=f"{tip},{y} {tip+step},{y-4} {tip+step},{y+4}")
    label(g, (left+right)/2, y-5, value, 18.3)


# Horizontal bearing, baseline, size and stretch within a tile cell.
CELL_TYPE = {
    'a': ('sans', -5.988, 20.184, 23.72, 0.963),
    '0': ('dvsans', -7.156, 19.947, 22.697, 0.946),
    'b': ('dvsans', -7.532, 19.708, 22.306, 1.0),
    'c': ('sans', -6.219, 19.701, 22.816, 1.062),
    'd': ('dvsans', -7.289, 19.588, 22.306, 1.0),
    '1': ('sans', -5.479, 21.975, 25.421, 0.874),
}


def grid(parent, name, x, y, width, rows, color):
    g = group(parent, name)
    height = LAYOUT["row_height"]
    for r, row in enumerate(rows):
        for c, char in enumerate(row):
            left, top = x+c*width, y+r*height
            box(g, left, top, width, height, color if char != "0" else "paper")
            face, dx, baseline, size, scale = CELL_TYPE.get(char, ("sans", -6, 19.5, 23.6, 1))
            label(g, 0, top+baseline, char, size, face, anchor="start",
                  transform=f"translate({left+width/2+dx:.3f} 0) scale({scale} 1)")


def stage_title(g, x1, x2, base, title):
    label(g, (x1+x2)/2, base, title)
    line(g, x1, base+3.2, x2, base+3.2, 1.6)


def sparse_pair(parent, phase):
    g = group(parent, phase+"-storage-format")
    x, y = LAYOUT[phase+"_array"]
    mx, my = LAYOUT[phase+"_mask"]
    values = "".join(ch for row in WEIGHTS for ch in row if ch != "0")
    grid(g, phase+"-values", x, y, 27.3, [values], "sparse")
    mask = ["".join("0" if ch == "0" else "1" for ch in row) for row in WEIGHTS]
    grid(g, phase+"-bitmap", mx, my, 27.15, mask, "sparse")
    dimension(g, x, x+27, y-6.8, "Q")
    dimension(g, mx+26.5, mx+53.4, my-9.7, "1")
    label(g, x+54.5+(5.5 if phase == "online" else 0), y+42.8, "nonzero")
    label(g, x+57+(5.5 if phase == "online" else 0), y+68, "array")
    label(g, mx+40.6, my+88.2, "bitmask")
    plus_x = 399.2 if phase == "online" else (x+109+mx)/2
    label(g, plus_x, y+21, "+", 18)


def workflow(root):
    g = group(root, "offline-compression")
    line(g, 267.5, 20.5, 267.5, 736, .7, stroke_dasharray="2.5 2.01")
    stage_title(g, 35.2, 257.2, 37.8, "Dense BF16 Weight Tile")
    grid(g, "dense-bf16", *LAYOUT["dense"], WEIGHTS, "dense")
    dimension(g, 49.75, 107.9, 70.8, "16")
    line(g, 143.5, 158.6, 143.5, 182.2, 2.85)
    label(g, 143.4, 207.15, "Quantization")
    arrow(g, 143.5, 216.5, 251.3)
    stage_title(g, 48, 245, 277.85, "Dense Quantized Tile")
    grid(g, "dense-quantized", *LAYOUT["quantized"], WEIGHTS, "quantized")
    dimension(g, 101.8, 128.9, 309.1, "Q")
    line(g, 141.8, 394.7, 141.8, 418, 2.85)
    label(g, 142, 443.2, "Sparse Format Gen")
    arrow(g, 141.8, 452.5, 487.4)
    stage_title(g, 41.8, 245, 512.95, "Sparse Quantized Tile")
    sparse_pair(g, "offline")
    line(g, 141, 622.6, 141, 660.1, 2.85)
    label(g, 141, 690.1, "OFFLINE", 26.4)
    arrow(g, 141, 700.8, 733.8)

    g = group(root, "online-decompression")
    line(g, 398.7, 698, 398.7, 732.4, 2.85)
    label(g, 398.7, 687.2, "ONLINE", 26.4)
    arrow(g, 398.7, 657.4, 600.4)
    sparse_pair(g, "online")
    line(g, 398.7, 484.2, 398.9, 546.3, 2.85)
    for edge in [391.9, 484.35]:
        line(g, 273.5, edge, 513, edge, stroke_dasharray="9 6.8", stroke_dashoffset=6.3)
    for edge in [273.5, 513]:
        line(g, edge, 391.9, edge, 484.35, stroke_dasharray="9 6.8", stroke_dashoffset=2.6)
    for i, s in enumerate(["Tile", "Decompression", "Sequence"]):
        label(g, 393.4, 419+28*i, s, 23.5)
    arrow(g, 397.9, 391.9, 321.15)
    grid(g, "restored-bf16", *LAYOUT["restored"], WEIGHTS, "dense")
    dimension(g, 303.5, 361.2, 247.35, "16")
    arrow(g, 397.85, 254.8, 191.45)
    box(g, 310.05, 118.1, 175.45, 73.3, "engine")
    label(g, 398, 163, "TMUL Engine", 23.5)
    arrow(g, 333.7, 72.35, 118)
    arrow(g, 454.95, 117.1, 70.85)
    for x, y, words in [(333.7, 38, ["Dense", "Activations"]), (455, 36.2, ["Output", "Tile"])]:
        for i, word in enumerate(words):
            label(g, x, y+i*25.1, word)
    g = group(root, "shared-memory")
    box(g, 59.85, 736.55, 430.15, 59.3)
    label(g, 275, 775, "MEMORY", 23.5)


# Font, side bearing, baseline correction, size, and horizontal scale.
CODE_TYPE = {
    ('.', False): ('sans', 2.73, 0.25, 28.12, 1.067),
    ('/', False): ('mono', 0.63, -1.76, 23.59, 0.972),
    ('D', False): ('sans', -0.15, -0.18, 26.32, 0.752),
    ('e', False): ('mono', 0.02, -0.26, 24.42, 0.957),
    ('c', False): ('mono', -0.79, -0.37, 23.55, 1.058),
    ('o', False): ('libmono', -0.37, -0.26, 24.62, 1.026),
    ('m', False): ('libmono', -0.28, -0.18, 25.23, 0.997),
    ('p', False): ('sans', -0.17, -0.24, 24.89, 1.041),
    ('r', False): ('mono', -1.84, -0.18, 24.33, 1.058),
    ('s', False): ('libmono', -0.11, -0.26, 25.08, 0.974),
    ('T', False): ('sans', 0.49, -0.43, 26.14, 0.867),
    ('i', False): ('mono', 1.29, -0.18, 24.34, 0.839),
    ('+', False): ('sans', 0.39, -1.3, 24.58, 1.01),
    ('1', False): ('mono', 2.97, -0.68, 23.86, 0.636),
    ('f', True): ('libmono', 0.75, 1.14, 27.87, 0.807),
    ('o', True): ('sans', 0.03, -0.33, 25.53, 0.925),
    ('r', True): ('mono', -0.97, -0.36, 24.78, 0.981),
    ('(', False): ('sans', 1.81, -1.54, 23.84, 1.298),
    ('=', False): ('libmono', -0.16, -1.41, 23.72, 1.036),
    ('0', False): ('libmono', 0.25, -0.47, 26.76, 0.866),
    ('t', False): ('libmono', 0.63, -0.57, 24.82, 0.966),
    ('6', False): ('mono', 0.85, -0.44, 24.34, 0.931),
    (')', False): ('sans', 2.61, -1.45, 23.44, 1.32),
    (':', False): ('libmono', -0.19, -0.11, 23.67, 1.056),
    ('{', False): ('libmono', -1.48, -1.26, 24.47, 1.026),
    ('w', False): ('sans', 0.54, 0.1, 23.91, 0.784),
    ('f', False): ('libmono', 0.77, 2.6, 29.76, 0.674),
    ('u', False): ('libmono', -0.54, -0.16, 24.92, 1.03),
    ('n', False): ('libmono', -0.41, -0.08, 25.0, 1.008),
    ('g', False): ('sans', 0.86, -0.09, 25.45, 0.889),
    ('A', False): ('sans', 0.37, -0.33, 23.62, 0.834),
    ('V', False): ('libmono', 0.74, -1.33, 25.0, 0.867),
    ('X', False): ('libmono', 0.43, 0.17, 27.84, 0.807),
    ('O', False): ('sans', 0.41, -0.18, 25.94, 0.709),
    ('}', False): ('libmono', 0.97, -0.16, 24.47, 1.013),
    ('G', False): ('sans', 0.31, 0.35, 26.46, 0.701),
    ('M', False): ('libmono', -0.65, -0.05, 26.14, 0.996),
    ('a', False): ('mono', 0.49, 0.2, 24.2, 0.999),
    ('x', False): ('mono', 0.65, 0.02, 24.01, 0.947),
    ('L', False): ('sans', -0.28, -0.16, 26.14, 0.942),
    ('d', False): ('mono', -0.39, -0.36, 24.08, 1.076),
    ('C', False): ('sans', 0.27, 0.81, 26.46, 0.746),
    (',', False): ('sans', 1.7, 0.87, 26.56, 1.368),
    ('2', False): ('sans', 1.34, 0.55, 26.43, 0.874),
}

CAPTION = [
    ('Figure', 599.62, 752.86, 35.14, 1.081, 'nimbus', 0.7),
    ('2:', 722.21, 753.04, 34.38, 1.029, 'serif', 0.0),
    ('Libxsmm', 759.13, 753.08, 31.2, 1.025, 'dejavu', 0.0),
    ('compressed', 931.46, 752.67, 34.16, 1.15, 'nimbus', 0.68),
    ('pressed', 601.52, 798.88, 35.16, 1.017, 'serif', 2.11),
    ('GeMM', 757.07, 798.79, 35.4, 1.002, 'nimbus', 1.42),
    ('kernel', 899.48, 798.91, 35.2, 1.099, 'serif', 0.7),
]


def listing(root):
    g = group(root, "adjacent-kernel-listing")
    for y in [45.3, 669.6]:
        line(g, 669.4, y, 992, y, 1.6)
    for i, content in enumerate(CODE):
        row = group(g, f"code-line-{i+1}")
        node(row, "title").text = content or "Blank line"
        base = 82+i*LAYOUT["code_pitch"]
        label(row, 627.9, base-0.05, str(i+1), 26.15, "serif", "end")
        for j, char in enumerate(content):
            if char == " ":
                continue
            bold = content.startswith("for(") and j < 3
            face, dx, dy, size, scale = CODE_TYPE.get((char, bold), ("mono", 0, 0, 24.2, 1))
            left = LAYOUT["code_x"] + j*LAYOUT["character_pitch"] + dx
            label(row, 0, base+dy, char, size, face, "start",
                  font_weight="bold" if bold else "normal",
                  transform=f"translate({left:.3f} 0) scale({scale} 1)")
    g = group(root, "adjacent-caption")
    for word, x, y, size, scale, face, spacing in CAPTION:
        label(g, 0, y, word, size, face, "start", font_weight="bold", letter_spacing=spacing,
              transform=f"translate({x} 0) scale({scale} 1)")


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    box(svg, 0, 0, w, h, stroke=0)
    node(svg, "title").text = "Weight offline compression and online decompression"
    clip = node(node(svg, "defs"), "clipPath", id="printed-page-crop")
    x, y, width, height = LAYOUT["crop"]
    node(clip, "rect", x=x, y=y, width=width, height=height)
    artwork = node(svg, "g", clip_path="url(#printed-page-crop)")
    workflow(artwork)
    clip2 = node(svg.find("defs"), "clipPath", id="listing-crop")
    node(clip2, "rect", x=0, y=0, width=992, height=h)
    listing(node(svg, "g", clip_path="url(#listing-crop)"))
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8")


if __name__ == "__main__":
    main()
