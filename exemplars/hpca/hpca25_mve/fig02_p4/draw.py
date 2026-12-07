"""Generate the three views of the HPCA 2025 MVE register layout."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "pr0": "#7ec97e", "pr1": "#beaed4",
    "pr_last": "#376bb0", "sram": "#fdc086", "decoder": "#bf5b17",
    "peripheral": "#666666", "highlight": "#f0027e",
}
FONTS = {"family": "Liberation Sans", "regular": 26.7625, "small": 24.086,
         "sub": 17.396, "small_sub": 16.058}
LAYOUT = {
    "width": 1065, "height": 613, "crop_top": 20, "outline": 1.338,
    "register_rows": [(51.53, "pr0"), (78.29, "pr1"), (143.86, "pr_last")],
    "bitlines": [756.92, 770.30, 786.36, 802.41, 817.13, 831.85,
                 898.76, 914.82, 928.20, 944.26],
    "wordlines": [26.11, 39.49, 71.60, 84.98, 101.04, 134.49, 149.21, 181.33],
    # Back decoder, front decoder, SRAM left edge, width, array index.
    "arrays": [(157.44, 165.47, 212.30, 125.79, "0"),
               (358.16, 366.19, 413.02, 127.12, "1"),
               (615.08, 624.44, 671.28, 125.78, "SA-1")],
}

# One entry per word-line. Column starts and cell sizes use the artwork grid.
# Fields: register, top, column starts, wide cells, tall cells, top offset, offset cells.
BIT_ROWS = [
    ('pr0', 19.42, (0, 11, 22, 34, 45, 56, 106, 117, 128, 140), (2, 5, 8), (4,), -1, (4,)),
    ('pr0', 32.8, (0, 11, 22, 34, 45, 56, 106, 117, 128, 140), (2, 5, 8), (0, 1, 2, 3, 5, 8), 1, (6, 7, 9)),
    ('pr0', 64.91, (0, 11, 22, 33, 45, 56, 105, 117, 128, 139), (3, 9), (4,), -1, (4,)),
    ('pr1', 79.63, (0, 11, 22, 34, 45, 57, 106, 117, 129, 140), (2, 4), (4,), -1, (4,)),
    ('pr1', 93.01, (0, 11, 23, 34, 45, 57, 106, 117, 129, 140), (4,), (0, 1, 2, 3, 5, 8), 1, (6, 7, 9)),
    ('pr_last', 127.8, (0, 11, 22, 34, 45, 57, 106, 117, 129, 140), (2, 4), (0, 1, 2, 3, 5, 8), 1, (6, 7, 9)),
    ('pr_last', 142.52, (0, 11, 22, 34, 45, 57, 106, 117, 129, 140), (2, 4), (6, 7, 9), 0, ()),
    ('pr_last', 173.3, (0, 11, 22, 34, 45, 56, 105, 117, 128, 140), (5, 6), (0, 1, 2, 3, 5, 8), 1, (6, 7, 9)),
]

# Glyph advances are quantized in the source artwork. Values are grid units.
GRID_UNIT = 1.338125
TYPE_ADVANCES = {
    'small': {'R': 13, 'o': 10, 'w': 13, ' ': 5, 'D': 13, 'e': 10, 'c': 9, 'd': 10, 'r': 6, 'W': 17, 'l': 4, 'i': 4, 'n': 10, 'A': 12, '[': 5, '1': 10, ':': 5, '0': 10, 'P': 12},
    'regular': {'P': 13, 'S': 13, 'I': 6, 'M': 17, 'l': 4, 'a': 11, 'n': 11, '#': 11, 'D': 14, ' ': 6, 'e': 11, 's': 10, ':': 6, '8': 11, '1': 11, '9': 11, 'p': 11, 'h': 11, 'y': 10, 'i': 4, 'c': 10, 'r': 7, 'g': 11, 't': 6, 'L': 11, 'o': 11, 'v': 10, 'w': 14, 'f': 6, '-': 7, '(': 7, 'R': 14, 'A': 13, 'u': 11, 'b': 11, 'Z': 12, 'm': 17, 'd': 11},
    'sub': {'N': 9, '-': 4, 'S': 9, 'A': 9},
}
TYPE_OVERRIDES = {'Logical view of in-cache': {7: 7, 12: 7, 15: 5},
 'Physical layout of PRs and': {8: 7, 18: 5, 22: 7},
 'Physical register': {8: 7},
 'Zoomed out view of in-cache architecture': {10: 5, 15: 7, 18: 5},
 'physical register file': {8: 7, 17: 5}}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def box(g, x, y, w, h, color):
    return element(g, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[color],
                   stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])


def label(g, x, y, value, size="regular", color="ink", rotate=0, italic=False):
    opts = {"transform": f"rotate({rotate} {x} {y})"} if rotate else {}
    widths = TYPE_ADVANCES.get(size, {})
    overrides = TYPE_OVERRIDES.get(value, {})
    # Explicit positions preserve the original spacing while retaining editable text.
    positions = [x]
    if all(c in widths for c in value[:-1]):
        for i, char in enumerate(value[:-1]):
            positions.append(positions[-1] + GRID_UNIT * overrides.get(i, widths[char]))
    t = element(g, "text", x=" ".join(f"{v:.3f}" for v in positions), y=y, font_size=FONTS[size], fill=PALETTE[color],
                font_style="italic" if italic else "normal", **opts)
    t.text = value
    return t


def dot(g, x, y, rx, ry, color="ink", stroke=1.338):
    element(g, "ellipse", cx=x, cy=y, rx=rx, ry=ry, fill=PALETTE[color],
            stroke=PALETTE["ink"], stroke_width=stroke)


def dashed_box(g, x, y, w, h, r, dash, color):
    # Begin the dash at the left tangent of the top-left corner.
    d = (f"M{x} {y+r} a{r} {r} 0 0 1 {r} {-r} h{w-2*r} "
         f"a{r} {r} 0 0 1 {r} {r} v{h-2*r} a{r} {r} 0 0 1 {-r} {r} "
         f"h{2*r-w} a{r} {r} 0 0 1 {-r} {-r} Z")
    element(g, "path", d=d, fill="none", stroke=PALETTE[color], stroke_width=3.011,
            stroke_dasharray=dash)


def arrow(g, x, y, length, angle=0, width=3.011, head=9.03):
    a = element(g, "g", transform=f"translate({x} {y}) rotate({angle})")
    element(a, "line", x1=0, y1=0, x2=length-head*.8, y2=0,
            stroke=PALETTE["ink"], stroke_width=width)
    element(a, "polygon", points=f"{length},0 {length-head},{-head/2} {length-head},{head/2}")


def decoder(g, x, y, w, h):
    taper = w/4
    element(g, "polygon", points=f"{x},{y} {x+w},{y+taper} {x+w},{y+h-taper} {x},{y+h}",
            fill=PALETTE["decoder"], stroke=PALETTE["ink"], stroke_width=LAYOUT["outline"])


def logical(parent):
    g = group(parent, "logical-register-file")
    for i, (y, color) in enumerate(LAYOUT["register_rows"]):
        row = group(g, f"logical-{color}")
        edges = [113.28, 178.85, 245.75, 312.66]
        if i == 0:
            edges[1] = 180.19
        for j, (left, right) in enumerate(zip(edges, edges[1:])):
            if i == 0 and j == 2:
                left += 1.34
            box(row, left, y, right-left, 20.07, color)
        x = 355.48 if i == 0 else 354.14
        offset = 1.34 if i == 1 else 0
        box(row, x, y+offset, 421.05-x, 20.07-offset, color)
        for dx in (0, 13.38 if i == 0 else 12.05):
            dot(row, 327.38+dx, y+10.70, 2.68, 2.68)
    dot(g, 144.055, 113.755, 2.675, 3.345)
    dot(g, 144.055, 126.465, 2.675, 2.675)
    for x, y, idx in [(56.65,62.90,"0"),(55.80,95.02,"1"),(36.86,157.91,"N-1")]:
        label(g, x, y, "PR")
        label(g, x+36.13, y+5.35, idx, "sub")
    dashed_box(g, 171.49, 36.14, 84.30, 194.03, 6.62, "12.043 9.032", "highlight")
    label(g, 156.43, 21.42, "#SIMD lanes:8192")
    label(g, 180.20, 190.03, "SIMD")
    label(g, 189.56, 222.14, "lane")
    label(g, 429.18, 103.05, "N", italic=True)
    label(g, 455.94, 103.05, "physical")
    label(g, 429.18, 135.16, "registers")
    arrow(g, 495.32, 73.13, 26.28, -90, 2.01, 8.03)
    arrow(g, 495.32, 147.21, 19.02, 90, 2.01, 8.03)
    label(g, 82.34, 285.03, "(a)")
    label(g, 129.50, 264.96, "Logical view of in-cache")
    label(g, 154.93, 297.08, "physical register file")


def physical(parent):
    g = group(parent, "physical-sram-layout")
    decoder(g, 647.19, -26.08, 46.84, 204.73)
    label(g, 661.33, .01, "Row Decoder", "small", "paper", 90)
    label(g, 657.32, 145.87, "1", "small_sub", "paper", 90)
    decoder(g, 676.63, 3.36, 48.17, 203.39)
    label(g, 691.71, 28.11, "Row Decoder", "small", "paper", 90)
    label(g, 687.70, 173.97, "0", "small_sub", "paper", 90)
    label(g, 591.97, 187.35, "Wordline Addr[1:0]", "small", rotate=-90)
    arrow(g, 602.36, 77.62, 44.35)
    arrow(g, 601.03, 99.04, 78.36)
    matrix = group(g, "sram-bit-matrix")
    box(matrix, 743.54, 8.71, 216.77, 186, "sram")
    for x in LAYOUT["bitlines"]:
        element(matrix, "line", x1=x, y1=8.71, x2=x, y2=194.35, stroke="black", stroke_width=.669)
    for i, y in enumerate(LAYOUT["wordlines"]):
        x = 744.88 if i<2 else 743.54
        element(matrix, "line", x1=x, y1=y, x2=x+215.63, y2=y, stroke="black", stroke_width=.669)
    registers = {key: group(matrix, "bits-"+key) for key in ("pr0", "pr1", "pr_last")}
    for key, top, columns, wide, tall, offset, shifted in BIT_ROWS:
        for j, column in enumerate(columns):
            rx = (10 + (j in wide)) * GRID_UNIT / 2
            ry = (10 + (j in tall)) * GRID_UNIT / 2
            x = 750.23 + column * GRID_UNIT + rx
            y = top + (offset * GRID_UNIT if j in shifted else 0) + ry
            dot(registers[key], x, y, rx, ry, key)
    for x,y in [(853.13,110.15),(863.83,117.45),(873.81,125.83)]:
        dot(matrix, x,y,3.24,3.24,stroke=1.338)
    for dy,x,idx in [(0,983.20,"0"),(109.72,984.74,"N-1")]:
        element(g,"path", transform=f"translate(963.66 {17.41+dy})",
                d="M0 0 C4.80 0 8.70 2.59 8.70 5.80 V22.97 C8.70 26.17 12.59 28.77 17.39 28.77 C12.59 28.77 8.70 31.36 8.70 34.57 V51.74 C8.70 54.94 4.80 57.54 0 57.54",
                stroke="black", stroke_width=2.007, fill="none")
        label(g,x,54.88+dy,"PR")
        label(g,x+36.13,60.23+dy,idx,"sub")
    box(g,743.54,210.77,216.77,52.18,"peripheral")
    label(g,789.70,244.89,"Peripheral",color="paper")
    label(g,601.50,306.44,"(b)")
    label(g,668.46,291.72,"Physical layout of PRs and")
    label(g,644.38,323.84,"SIMD lanes in one SRAM array")


def architecture(parent):
    g = group(parent, "multi-array-architecture")
    for i,(back,front,x,w,idx) in enumerate(LAYOUT["arrays"]):
        a = group(g,"array-"+idx)
        decoder(a,back,372.68,28.10,120.43)
        decoder(a,front,387.40,29.43 if i==1 else 28.10,120.43)
        box(a,x,392.75,w,108.39,"sram")
        box(a,x,510.51,w,29.44,"peripheral")
        y = 422.86 if i==1 else 421.52
        label(a,x+(20.95 if i==1 else 19.01 if i==2 else 20.14),y,"SRAM")
        left=x+(9.64 if i==2 else 26.30 if i==1 else 25.49)
        label(a,left,y+32.12,"Array")
        label(a,left+64.23,y+37.47,idx,"sub")
    for x,y,rx in [(562.23,451.63,3.345),(574.94,450.30,2.675),(588.32,450.30,2.675)]:
        dot(g,x,y,rx,2.675)
    label(g,213.41,532.59,"Peripheral",color="paper")
    label(g,135.23,529.91,"Row","small")
    label(g,111.15,558.01,"Decoders","small")
    label(g,19.92,432.23,"Wordline","small")
    label(g,22.60,460.33,"Addr[1:0]","small")
    arrow(g,127.33,432.23,29.72)
    arrow(g,127.33,446.95,38.47)
    dashed_box(g,211.63,467.02,651.67,29.44,4.91,"9.032 3.011","ink")
    label(g,807.76,491.10,"PR","small")
    label(g,841.21,495.12,"a","small_sub")
    label(g,795.97,386.73,"Physical register")
    label(g,840.13,418.85,"spans all")
    label(g,817.38,450.96,"SRAM arrays")
    label(g,221.43,590.13,"(c)")
    label(g,261.95,590.13,"Zoomed out view of in-cache architecture")


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root,"title").text = "MVE physical registers and their SRAM layout"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    clip = element(element(root,"defs"),"clipPath",id="source-crop")
    element(clip,"rect",x=0,y=LAYOUT["crop_top"],width=w,height=h-LAYOUT["crop_top"])
    art = group(root,"figure",clip_path="url(#source-crop)",font_family=FONTS["family"])
    logical(art)
    physical(art)
    architecture(art)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
