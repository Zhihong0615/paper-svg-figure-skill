"""Editable reconstruction of ExSpike Fig. 4. Coordinates are in target pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(white="#ffffff", black="#000000", filter="#dbedf3", fifo="#edeaf1",
               blue="#b7dde8", weight="#fff1cc", green="#c4d59f", pink="#e4b8b5",
               purple="#ccc2d9", peach="#fad6ba", red="#ff0000")
FONTS = dict(serif="Liberation Serif", roman="Nimbus Roman", sans="Liberation Sans")
LAYOUT = dict(canvas=(1058, 650), spike=(385.17, 63.27, 652.39, 321.57),
              weight=(682.50, 67.08, 1023.10, 325.82),
              filter=(73.85, 336, 477.64, 621.87), fifo=(496.3, 342.78, 642.63, 629.08))
CHANNELS = ["green", "pink", "purple", "peach", "white"]
SPIKE_ROWS = [
    # Top, bottom, text baseline, fill, five leading and three trailing bits
    (121.38, 153.19, 145.98, "white", "00000001"),
    (188.82, 215.96, 211.10, "peach", "10000000"),
    (220.20, 247.35, 242.68, "purple", "00001010"),
    (252.01, 279.16, 274.07, "pink", "10010100"),
    (281.70, 313.52, 306.31, "green", "01001010"),
]
LOOKUP = [("one-hot", "addr"), ("00...0001", "0"), ("00...0010", "1"),
          ("00...0100", "2"), ("00...1000", "3"), ("···", "···"), ("10...0000", "x")]
THIN, BOLD = .85, 2.54


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def box(g, x, y, right, bottom, color="white", width=THIN, radius=0):
    return node(g, "rect", x=x, y=y, width=round(right-x, 3), height=round(bottom-y, 3),
                rx=radius, fill=PALETTE[color], stroke=PALETTE["black"], stroke_width=width)


def path(g, d, fill="none", width=THIN, stroke="black", **attrs):
    return node(g, "path", d=d, fill=PALETTE.get(fill, fill), stroke=PALETTE[stroke],
                stroke_width=width, stroke_linejoin="round", **attrs)


def label(g, x, y, value, size=21.21, **attrs):
    node(g, "text", x=x, y=y, font_size=size, **attrs).text = value


def dots(g, x, baseline, spacing=10.6):
    for i in range(3):
        node(g, "circle", cx=x + i*spacing, cy=baseline-1.1, r=1.16)


def wire(g, d, red=False):
    key = "red" if red else "black"
    attrs = {"stroke_dasharray": "18 14", "stroke_linecap": "round"} if red else {}
    path(g, d, width=2.45 if red else THIN, stroke=key, marker_end=f"url(#{key}-arrow)", **attrs)


def badge(g, x, y, n):
    node(g, "circle", cx=x, cy=y, r=12.25)
    label(g, x, y+6.6, str(n), 19.7, fill="white", text_anchor="middle", font_family=FONTS["sans"])


def channels(svg):
    g = group(svg, "input-channels")
    xs = [105.66, 143.83, 181.58, 219.76, 257.93, 295.68]
    ys = [128.59, 166.76, 204.51, 242.68, 280.86, 318.61]
    # Four spatial slices form the stepped side face; their top edges share colors.
    for dx, dy in [(53.44, -53.45), (36.47, -36.06), (18.24, -17.82), (0, 0)]:
        for j, (y, bottom) in enumerate(zip(ys, ys[1:])):
            for i, (x, right) in enumerate(zip(xs, xs[1:])):
                box(g, x+dx, y+dy, right+dx, bottom+dy, CHANNELS[i] if j == 0 else "white")
    for i, (x, right) in enumerate(zip(xs, xs[1:])):
        path(g, f"M{x} {ys[0]} h{right-x} l53.44 -53.45 h{x-right} Z", CHANNELS[i])
    for dx, dy in [(18.24, -17.82), (36.47, -36.06)]:
        path(g, f"M{xs[0]+dx} {ys[0]+dy} h190.02")
    for y in ys[1:]:
        path(g, f"M295.68 {y} l53.44 -53.45")
    path(g, "M105.66 128.59 H71.73 L124.75 75.14 H158.68", width=BOLD)
    label(g, 34.05, 152.5, "in_channels", 32, font_family=FONTS["roman"], transform="rotate(-45 34.3 153)")


def memories(svg):
    g = group(svg, "spike-sram")
    box(g, *LAYOUT["spike"])
    label(g, 462.19, 86.0, "Spike SRAM", font_family=FONTS["roman"])
    dots(g, 504.9, 106.53)
    dots(g, 506.2, 175.67)
    xs = [391.96, 419.11, 446.25, 473.4, 500.54, 528.11, 563.74, 590.89, 618.03, 645.18]
    origins = [398.75, 425.89, 453.04, 480.18, 507.75, 570.53, 597.67, 624.82]
    for top, bottom, baseline, fill, bits in SPIKE_ROWS:
        for x, right in zip(xs, xs[1:]):
            box(g, x, top, right, bottom, fill)
        for x, bit in zip(origins, bits):
            label(g, x, baseline-.25, bit, 28.42)
        dots(g, 533.4, baseline - (3.6 if fill == "peach" else 4.45))
    g = group(svg, "weight-sram")
    g.set("font-family", FONTS["roman"])
    box(g, *LAYOUT["weight"])
    label(g, 776.24, 89.56, "Weight SRAM")
    dots(g, 826, 110.77)
    dots(g, 827.3, 179.91)
    for row, top, bottom, baseline in [(0,122.65,154.88,148.95), (0,286.37,318.61,313.09),
                                      (1,253.71,285.95,280.43), (2,222.75,254.98,249.47),
                                      (3,191.36,223.17,217.66)]:
        header = top < 150
        edges = [688.44,760.55,833.5,906.03,948.44 if header else 944.63,1017.16]
        for x, right in zip(edges, edges[1:]):
            box(g, x, top, right, bottom, "blue" if header else "weight")
        positions = [693.11,764.79,837.74,949.29] if header else [698.62,770.3,843.26,949.29]
        for x, idx in zip(positions, [0,1,2,31]):
            label(g, x, baseline, "W", 28.42)
            label(g, x+26.72, baseline, f"{row},{idx+(32 if header else 0)}")
        dots(g, 919.8 if header else 914.3, baseline-(3.82 if header else 6.36))


def event_filter(svg):
    g = group(svg, "fast-event-filter")
    box(g, *LAYOUT["filter"], "filter", 1.7, 30)
    for d in ["M492.06 321.57 V342.78 H103.96 V417.86", "M188.79 380.96 H141.71 V417.86",
              "M120.93 442.46 V461.12", "M121.35 485.72 V502.69", "M120.93 527.29 V545.1",
              "M78.51 561.22 L104.81 560.8", "M136.62 561.22 H190.06",
              "M214.67 474.27 V548.5", "M162.92 474.27 H214.67 V395.38",
              "M238.84 561.22 L280.41 560.8 V485.72", "M280.41 461.54 V383.08 H237.57",
              "M280.41 521.35 H318.58"]:
        wire(g, d)
    path(g, "M76.39 417.86 H165.04 L142.56 442.46 H98.45 Z", "white")
    for bounds, origin, name in [
        ((79.79,461.12,162.92,485.72),(100.57,479.78),"REG"),
        ((79.36,502.69,162.49,527.29),(99.3,521.77),"NOT"),
        ((231.63,461.12,303.74,485.72),(246.05,479.78),"NOT"),
        ((188.79,370.78,237.57,395.38),(190.49,389.86),"AND"),
        ((190.06,548.5,238.84,573.1),(191.76,567.58),"AND")]:
        box(g, *bounds)
        label(g, *origin, name)
    node(g, "circle", cx=120.72, cy=561.22, r=16, fill="white", stroke="black", stroke_width=THIN)
    path(g, "M104.81 560.8 H136.62 M120.5 545.1 V577.34")
    label(g, 84.03, 558.25, "1")
    lut = group(g, "one-hot-position-table")
    for i, ((key, addr), y, baseline) in enumerate(zip(LOOKUP,
            [350.84,383.5,416.16,448.82,481.48,514.14,545.53],
            [373.75,406.4,439.06,471.72,504.38,537.04,568.43])):
        box(lut, 318.58, y, 402.99, y+32.66)
        box(lut, 403.41 if i<4 else 402.99, y, 464.91 if i<4 else 464.07, y+32.66)
        label(lut, 328.76 if i==0 else (350.39 if key=="···" else 321.13), baseline-.25, key)
        label(lut, 415.3 if i==0 else (423.35 if key=="···" else 428.86), baseline-.25, addr)
    label(g, 161.82, 611.10, "Fast Event Filter", 28.42, font_weight="bold")
    badge(g, 90, 368.6, 2)


def compute_pipeline(svg):
    g = group(svg, "aer-fifo")
    box(g, *LAYOUT["fifo"], "fifo", 1.7, 30)
    wire(g, "M477.64 481.48 L496.3 482.3")
    for i,y in enumerate([366.53,398.77,431.43,464.09,496.75,529.41,560.8]):
        box(g, 531.08, y, 627.36, y+32.66, "blue" if i==0 else "white")
    label(g, 574.34,389.44,"0")
    label(g, 574.34,421.67,"4")
    label(g, 568.83,552.31,"···")
    label(g, 524.47,553.41,"AER FIFO",28.42,font_family=FONTS["roman"],font_weight="bold",transform="rotate(-90 524.72 553.16)")
    badge(g, 518.8,361.6,3)
    g = group(svg, "epe-core")
    box(g,707.53,366.11,1034.55,604.06,width=BOLD)
    box(g,682.5,390.29,1009.52,628.24,width=BOLD)
    wire(g,"M858.1 325.82 V366.11")
    wire(g,"M858.1 342.78 L832.65 349 V390.29")
    wire(g,"M642.63 482.75 H682.5")
    wire(g,"M662.57 482.75 V380.11 H707.53")
    label(g,948.87,359.32,"EPE Core",font_weight="bold",font_style="italic")
    label(g,1005.28,380.11,"...")
    label(g,867.86,412.34,"EPE Cluster 0")
    block = group(g, "wpe-block")
    box(block,694.38,418.71,993.83,548.07,width=BOLD)
    for x in [715.59,809.75,903.48]:
        for y in [432.7,482.33]:
            box(block,x,y,x+72.1,y+32.66,"blue",BOLD)
            label(block,x+14,y+22.91,"WPE")
    path(block,"M694.38 538.32 L916.21 418.71 H993.83 V548.07 H694.38 Z","white",BOLD)
    label(block,819.08,492.76,"WPE Block",font_family=FONTS["roman"])
    label(block,845.8,518.21,"(3×3)",font_family=FONTS["roman"])
    badge(block,961.55,451.6,4)
    wire(g,"M844.1 548.07 V578.19")
    box(g,780.06,578.19,908.15,596.85,width=BOLD)
    box(g,780.06,597.27,908.15,615.51,width=BOLD)
    label(g,917.06,590.91,"Elastic")
    label(g,922.57,616.36,"FIFO")
    badge(g,756.1,598.6,5)


def main():
    w,h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}", attrib={"font-family":FONTS["serif"]})
    defs = node(svg,"defs")
    for key, length, half in [("black",12,6),("red",15,7.3)]:
        marker = node(defs,"marker",id=key+"-arrow",markerUnits="userSpaceOnUse",orient="auto",
                      markerWidth=length,markerHeight=half*2,refX=length,refY=half)
        node(marker,"path",d=f"M0 0 L{length} {half} L0 {2*half} Q{length*.4} {half} 0 0Z",fill=PALETTE[key])
    node(svg,"rect",width=w,height=h,fill="white")
    # Two descender tips from the preceding caption are visible at the crop edge.
    edge = group(svg,"cropped-caption")
    path(edge,"M198 20 H202 Q203 25.2 215.5 20 Q213 25 206.5 25 Q199 25.2 198 20Z","black",0)
    path(edge,"M826 20 H831 V23 L834.5 24 V25 H824 V24 L826 23Z","black",0)
    channels(svg)
    memories(svg)
    g = group(svg,"channel-to-memory")
    wire(g,"M253.9 150.8 L391.96 202.2", True)
    wire(g,"M200.5 166.76 L391.96 234.0", True)
    badge(g,369.1,169.5,1)
    event_filter(svg)
    compute_pipeline(svg)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
