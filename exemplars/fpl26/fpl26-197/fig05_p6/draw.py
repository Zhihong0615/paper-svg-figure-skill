"""Draw the two-bank, set-associative Data Manager diagram in editable SVG."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", frame="#042433", bank="#D9D9D9",
               entry="#F2F2F2", counter="#83CAEA", counter_frame="#024058")
FONTS = dict(label="Lato", alternate="DejaVu Sans", narrow="Liberation Sans")
LAYOUT = dict(canvas=(1000, 515), stripe=(58.42, 74.50, 324.42, 112.38),
              counters=(380.4, 72.8, 977.9, 110.5), paths=(3, 2, 1, 0),
              tag_bank=(67.1, 222.1, 448.6, 408.4),
              data_bank=(535.1, 221.1, 916.6, 407.8),
              ways=("0", "1", "N"),
              tag_columns=(82.62, 180.14, 333.04), data_columns=(550.63, 648.0, 801.39),
              compare=(67.3, 444.5, 253.17, 490.38), mux=(535.3, 445.8, 721.50, 491.34))
STROKE = 2.20

# Measured word offsets, baseline adjustments, type sizes, widths and font families.
WORD_METRICS = {
    'Stripe Number': [(0.65, 0.0, 23.5, 62.95, 'label'), (72.28, 0.0, 23.25, 87.2, 'label')],
    'Tag': [(0.6, 0.75, 22.25, 30.7, 'label')],
    'Set Index': [(-0.1, 0.0, 21.0, 30.07, 'label'), (37.02, 0.0, 19.5, 51.7, 'alternate')],
    'Log': [(-0.05, 0.0, 17.75, 32.33, 'label')],
    '2': [(1.02, 0.5, 11.95, 6.33, 'alternate')],
    '(#Set)': [(0.52, 0.25, 19.0, 49.45, 'label')],
    'Bits': [(0.7, -0.12, 17.75, 29.95, 'alternate')],
    'Path 3 Counter': [(0.25, 0.0, 18.45, 36.08, 'label'), (42.38, 0.0, 19.95, 9.07, 'narrow'), (59.5, 0.0, 17.7, 68.58, 'label')],
    'Path 2 Counter': [(0.38, 0.0, 18.2, 35.7, 'label'), (42.62, 0.0, 18.95, 9.2, 'label'), (58.62, 0.0, 16.95, 68.83, 'narrow')],
    'Path 1 Counter': [(0.25, 0.0, 18.45, 36.08, 'label'), (45.75, 0.0, 19.45, 3.33, 'label'), (59.75, 0.0, 17.7, 68.2, 'label')],
    'Path 0 Counter': [(0.38, 0.0, 18.45, 35.83, 'label'), (42.62, 0.0, 19.2, 9.57, 'label'), (59.38, 0.0, 17.7, 68.58, 'label')],
    'Drop Count from Stripe #': [(0.4, 0.0, 24.25, 58.45, 'label'), (66.52, 0.0, 23.75, 67.08, 'label'), (139.4, 0.0, 23.25, 51.83, 'label'), (198.15, 0.0, 23.75, 63.58, 'label'), (267.9, 0.12, 26.25, 16.7, 'narrow')],
    'Tag Memory': [(0.35, 0.75, 25.45, 42.95, 'label'), (50.35, 0.0, 22.7, 103.95, 'alternate')],
    'Tag 0': [(0.8, 1.0, 21.8, 31.08, 'label'), (38.05, 0.25, 22.8, 11.32, 'narrow')],
    'V': [(-0.2, -1.0, 24.05, 15.32, 'narrow')],
    'Tag 1': [(1.4, 1.0, 21.8, 30.7, 'label'), (42.65, -0.12, 21.23, 3.7, 'alternate')],
    'Tag N': [(1.4, 0.62, 23.3, 29.95, 'label'), (38.65, -0.12, 21.05, 18.07, 'label')],
    'Data Memory': [(-0.4, 0.0, 24.2, 59.2, 'label'), (66.35, 0.0, 22.7, 104.95, 'alternate')],
    'Blk 0': [(-0.0, 0.12, 23.85, 33.2, 'alternate'), (40.75, 0.0, 25.85, 12.95, 'narrow')],
    'Blk 1': [(0.35, 0.0, 24.1, 32.7, 'alternate'), (44.85, -0.25, 25.6, 5.7, 'narrow')],
    'Blk N': [(-0.02, 0.0, 24.35, 33.08, 'label'), (40.73, 0.12, 24.35, 20.95, 'label')],
    'N': [(0.9, 0.5, 18.75, 14.82, 'label')],
    'Comparators': [(1.3, 0.0, 24.0, 141.2, 'label')],
    'N to 1 Mux': [(0.8, -0.5, 24.0, 20.57, 'label'), (28.17, -0.12, 23.5, 23.07, 'label'), (63.3, -0.5, 26.25, 5.33, 'narrow'), (80.05, -0.25, 22.5, 45.95, 'alternate')],
    'Result': [(0.48, -0.5, 23.0, 65.83, 'label')],
}



# Optical weight and kerning adjustments for the installed substitute fonts.
OPTICAL_SPACING = {
    'Stripe': (0.15, '-0.4 -0.35 0.35 0.8 0 -0.4'),
    'Number': (0.3, '-0.4 0.4 0 0 0 -0.4'),
    'Tag': (0.15, '0 -0.4 0.4'),
    'Index': (0.15, '0'),
    'Log': (0.0, '0 0.4 -0.8'),
    '2': (0.3, '0'),
    '(#Set)': (0.0, '0 0.4 0 -0.4 -0.75 0.75'),
    'Bits': (0.3, '-0.4 0.4 0.4 -0.4'),
    'Path': (0.15, '0 -0.75 0.75 0'),
    '3': (0.3, '-0.4'),
    'Counter': (0.15, '-0.75 1.15 0 -0.4 -0.4 0.4 0'),
    '1': (1, '-0.75'),
    '0': (0.5, '0'),
    'Drop': (0.0, '0 0 0.75 -0.75'),
    'Count': (0.15, '-1.25 2 0 -1.15 -0.35'),
    'from': (0.15, '0 -1.25 1.25 0'),
    'Memory': (0.0, '0 0 -0.4 0.4 -0.4 0.4'),
    'V': (0.0, '0.4'),
    'N': (0.3, '0'),
    'Data': (0.15, '0'),
    'Blk': (0.3, '0'),
    'Comparators': (0.0, '-0.4 1.65 0 -0.5 -2 0.85 -0.85 0.5 0.35 0.4 0.75'),
    'to': (0.15, '0'),
    'Mux': (0.15, '-0.75 0.75 0'),
    'Result': (0.15, '-0.4 1.15 0 -0.35 -0.4 0'),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, bounds, fill, edge="frame", weight=STROKE, **attrs):
    x, y, right, bottom = bounds
    return element(g, "rect", x=x, y=y, width=right-x, height=bottom-y,
                   fill=PALETTE[fill], stroke=PALETTE[edge], stroke_width=weight, **attrs)


def route(g, points, arrow=False, color="ink", **attrs):
    if arrow:
        attrs['marker_end'] = "url(#arrowhead)"
    element(g, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
            fill="none", stroke=PALETTE[color], stroke_width=STROKE, **attrs)


def label(g, x, y, value, size, width, bold=False, **attrs):
    """Use a measured line width while keeping the label editable."""
    runs = WORD_METRICS.get(value, [(0, 0, size, width, "label")])
    for word, (offset, rise, em, advance, family) in zip(
            value.split() if value in WORD_METRICS else [value], runs):
        t = element(g, "text", x=x+offset, y=y+rise, font_family=FONTS[family],
                    font_size=em, textLength=advance, lengthAdjust="spacingAndGlyphs",
                    font_weight="bold" if bold else "normal", **attrs)
        thickness, spacing = OPTICAL_SPACING.get(word, (0, "0"))
        if thickness:
            t.set("stroke", PALETTE["ink"])
            t.set("stroke-width", str(thickness))
        t.set("dx", spacing)
        t.text = word


def brace(g, x1, x2, center, y, depth):
    # Shallow field braces have almost square shoulders and a small central cusp.
    d = (f"M{x1},{y+depth} Q{x1},{y} {x1+1.5},{y} H{center-1} "
         f"Q{center},{y} {center},{y-depth} Q{center},{y} {center+1},{y} "
         f"H{x2-1.5} Q{x2},{y} {x2},{y+depth}")
    element(g, "path", d=d, fill="none", stroke=PALETTE["ink"], stroke_width=STROKE)


def fields(root):
    g = group(root, "stripe-address")
    box(g, LAYOUT["stripe"], "bank")
    route(g, [(212.3,74.4),(212.3,112.5)], color="frame")
    label(g,112,42,"Stripe Number",26,161)
    label(g,119.8,102.0,"Tag",22.5,31)
    label(g,223.5,102.0,"Set Index",22.5,89)
    brace(g,58.3,324.5,189,63.2,7.8)
    brace(g,212.3,324.5,269.5,123.0,-7.4)
    label(g,225.7,148,"Log",20,30)
    label(g,255.5,152.4,"2",13.2,7)
    label(g,263.0,148,"(#Set)",20,50.4)
    label(g,256.2,173.1,"Bits",20,30.6)
    g = group(root, "per-path-counters")
    x,y,r,b = LAYOUT["counters"]
    w = (r-x)/len(LAYOUT["paths"])
    for i, path in enumerate(LAYOUT["paths"]):
        left = x+w*i
        box(g,(left,y,left+w,b),"counter","counter_frame")
        label(g,left+10,98.9,f"Path {path} Counter",19.7,129.9)
    brace(g,x,r,673.1,60.3,8)
    label(g,537,39.0,"Drop Count from Stripe #",26,285)


def dots(g, x, y, vertical=False):
    for i in range(3):
        dx,dy = (0,6.65*i) if vertical else (6.65*i,0)
        element(g,"rect",x=x+dx,y=y+dy,width=3.2,height=3.2)


def memory(root, tag):
    kind = "tag" if tag else "data"
    g = group(root,kind+"-memory")
    bounds = LAYOUT[kind+"_bank"]
    x,y,r,b = bounds
    box(g,(x+4.4,y+0.7,r+4.4,b+0.7),"ink","ink",2,opacity=".44",filter="url(#soft-shadow)")
    box(g,bounds,"bank",weight=3.35,stroke_dasharray="3.28 3.28")
    label(g,x-1.8,211.1,"Tag Memory" if tag else "Data Memory",25.2,154.8 if tag else 172,True)
    for i,(left,way) in enumerate(zip(LAYOUT[kind+"_columns"],LAYOUT["ways"])):
        col = group(g,f"{kind}-way-{way}")
        last = i==2
        if tag:
            middle = 276.86 if i == 0 else 278.20
            rows = [(240.59 if i == 0 else 240.32,middle,267.7),(middle,314.74,304.2),(356.44,394.32,384.5)]
            if last:
                rows = [(240.0,278.0,267.4),(278.0,316.34,306.0),(357.68,395.56,386.2)]
        else:
            rows = [(239.6,276.3,267.9),(276.3,314.1,304.2),(359.3,397.2,386.9)]
        for top,bottom,baseline in rows:
            box(col,(left,top,left+97.45,bottom),"entry")
            if tag:
                split = left + (63.64, 64.41, 69.35)[i]
                route(col,[(split,top),(split,bottom)],color="ink")
                label(col,left+10,baseline,"Tag "+way,22.3,56 if last else 49.3)
                label(col,split+5,baseline,"V",22.3,15.5)
            else:
                label(col,left+(18 if last else 21.7),baseline,"Blk "+way,25.6,
                      (61.4 if last else 54.8) if way!="1" else 51.4)
        dots(col,([128.2,229.9,381.8] if tag else [596.5,698.3,849.8])[i],
             328.8 if tag else 328.2,True)
    for yy in ([257.3,290.8,377.0] if tag else [256.8,291.4,376.6]):
        dots(g,296.8 if tag else 764.9,yy)


def connections(root):
    g=group(root,"address-and-readout-wiring")
    route(g,[(135.4,112.9),(135.4,170),(21.23,170),(21.23,467.47),(67.2,467.47)],True)
    route(g,[(325.2,93.3),(350.5,93.3),(350.5,157.8),(482.4,157.8),(482.4,295.1)])
    for x in (430.6,550.7):
        route(g,[(482.4,295.5),(x,295.5)],True)
    for pts in [[(82.1,295.9),(56.3,295.9),(56.3,420.2),(287.88,420.2),(287.88,295.9),(278,295.9)],
                [(333,296),(313.61,296),(313.61,420.8),(160.3,420.8),(160.3,444.6)],
                [(524.3,295.1),(524.3,415.9),(565.2,415.9),(565.2,445.6)],
                [(745.8,295.2),(756.3,295.2),(756.3,415.9),(628.9,415.9),(628.9,446.4)],
                [(801.3,296.4),(782.7,296.4),(782.7,416),(706.7,416),(706.7,445.7)]]:
        route(g,pts,pts[-1][1]>440)
    route(g,[(253.3,467.5),(535.4,468.6)],True)
    route(g,[(721.4,468.5),(899.1,468.5)],True)
    route(g,[(276.9,480.1),(296.5,459.4)])
    label(g,287.5,456,"N",20,15.5)
    for x in (380.4,977.9):
        route(g,[(x,111),(550.7 if x<500 else 648.1,239.5)],stroke_dasharray="2.15 2.15")


def draw():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Set-associative memory in the Data Manager"
    defs=element(root,"defs")
    marker=element(defs,"marker",id="arrowhead",markerUnits="userSpaceOnUse",
                   markerWidth=9,markerHeight=9,refX=9,refY=4.5,orient="auto")
    element(marker,"polygon",points="0,0 9,4.5 0,9")
    shadow=element(defs,"filter",id="soft-shadow")
    element(shadow,"feGaussianBlur",stdDeviation=2.5)
    box(root,(0,0,w,h),"paper",weight=0)
    fields(root)
    memory(root,True)
    memory(root,False)
    connections(root)
    g=group(root,"comparison-and-way-selection")
    box(g,LAYOUT["compare"],"entry")
    box(g,LAYOUT["mux"],"entry")
    label(g,88.6,477.3,"Comparators",26,143.6)
    label(g,565.1,478.2,"N to 1 Mux",26,126.5)
    label(g,767.3,494.2,"Result",26,67)
    g=group(root,"set-count")
    bracket=element(g,"g",transform="translate(934.66 0) rotate(90)")
    brace(bracket,223.1,406.3,313.0,0,6.1)
    label(g,0,0,"M Sets",25.7,72.4,transform="translate(955.0 282.6) rotate(90)")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    draw()
