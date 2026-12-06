"""Rebuild ExSpike Figure 1 with editable SVG geometry and typesetting."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", spike="#FF0000",
               output="#00AF50", active="#AB9AC0")
FONTS = dict(serif="Liberation Serif", roman="Nimbus Roman")
LAYOUT = dict(canvas=(1073, 643), registration=(1, 0), cell=(42.825, 43.65),
              row_offsets=(0, 42.8, 86.47, 130.1), stroke=3.16,
              cost_box=(54.94, 361.33, 949.78, 212.8))

# Front plane origin, rear plane origin, and non-white cells (row, column).
MAPS = {
    "traditional-input": ((59.05, 63.74), (68.43, 53.10), {}),
    "traditional-output": ((271.71, 63.74), (281.31, 53.02), {(1, 1): "output"}),
    "event-input": ((613.89, 63.74), (623.42, 53.02),
                    {(2, 2): "active", (3, 0): "active"}),
    "event-output": ((828.6, 63.74), (838.12, 52.36), {}),
}
SPIKES = [(109.5, 134.5), (152.4, 221.92), (192.3, 134.5),
          (705.29, 178.5), (620.56, 222.5)]

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})

def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)

def rect(parent, x, y, w, h, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, **attrs)

def path(parent, data, **attrs):
    return element(parent, "path", d=data, **attrs)

def grid(parent, origin, colors):
    x, y = origin
    w, h = LAYOUT["cell"]
    for row, offset in enumerate(LAYOUT["row_offsets"]):
        for col in range(4):
            rect(parent, round(x + col*w, 3), round(y + offset, 3), w, h,
                 fill=PALETTE[colors.get((row, col), "paper")])

def stack(parent, name, front, rear, cells):
    g = group(parent, name)
    grid(group(g, name + "-back"), rear, {})
    x, y = rear
    path(g, "M-10.1 9.75 q-1.3-1.1-.88-2.48 l6.83-8.15 q1.15-.8 2.6.43",
         transform=f"translate({x} {y})")
    grid(group(g, name + "-front"), front, cells)

def bracket(parent, x, y, span, depth, angle=0):
    # The short curved ends occupy a tenth of the dimension span.
    d = (f"M0 0 C{.002*span} {.47*depth} {.043*span} {.88*depth} {.1*span} {depth} "
         f"H{.9*span} C{.957*span} {.88*depth} {.998*span} {.47*depth} {span} 0")
    path(parent, d, transform=f"translate({x} {y}) rotate({angle})")

def pulse(parent, x, y):
    path(parent, "M0 0 C12.93 -.91 6.57 -5.5 16.08 -20.49 "
         "M15.84 -19.33 C16.78 -2.52 17.66 .29 21.23 8.4 "
         "M21.23 8.4 C20.54 -3.43 24.8 -6.54 29.16 -7.2",
         transform=f"translate({x} {y})", stroke=PALETTE["spike"])

def connections(parent):
    g = group(parent, "convolution-regions")
    for x, y, color in [(102.02, 106.62, "spike"), (871.44, 106.66, "output")]:
        rect(g, x, y, 128.48, 130.82, stroke=PALETTE[color])
    for d in ("M230.36 107.39 L312.04 122.58", "M230.5 237.44 L311.75 138.18",
              "M742.38 183.55 L871.44 237.48", "M742.38 163.43 L871.44 107.39"):
        path(g, d, stroke_dasharray="21.753 15.538")
    g = group(parent, "skip-zero-arrows")
    path(g, "M699.54 175.19 C679.58 175.19 660.96 178.42 650.15 183.76")
    path(g, "M640.88 193.86 L646.51 174.36 Q650 184 659.84 186.65 Z", fill=PALETTE["ink"], stroke="none")
    path(g, "M643.37 284.75 L677.06 189.01", stroke=PALETTE["spike"], stroke_dasharray="21.753 15.538")
    path(g, "M681.65 176.06 L684.18 196.18 Q677 189 667.04 190.17 Z", fill=PALETTE["spike"], stroke="none")

def dimensions(parent):
    g = group(parent, "dimension-brackets")
    for x, y, span, depth, angle in [
        (57,63.72,173.76,6.17,90), (612.12,63.72,173.76,6.17,90),
        (455.61,63.72,173.76,-6.17,90), (1012.96,63.72,173.76,-6.17,90),
        (59.34,240.55,171.31,6.16,0), (271.71,240.01,171.32,6.17,0),
        (613.44,241.62,171.32,6.17,0), (828.6,240.01,171.32,6.17,0),
        (102.46,102.01,125.54,-6.17,0), (873.92,103.62,125.54,-6.17,0),
        (364.09,483.97,173.68,6.17,0)]:
        bracket(g, x, y, span, depth, angle)
    path(g, "M450.93 490.14 L449.2 496.31")

# Each text run keeps its baseline, type size and optional measured letter positions.
TEXT_RUNS = {
    'map-labels': [
        ('Input', 110.0, 44.0, 34.15, 0, 0, (110.0, 122.5, 138.0, 153.5, 172.0), 1),
        ('Output', 313.0, 44.0, 34.15, 0, 0, (313.0, 338.0, 353.5, 362.5, 378.0, 397.0), 1),
        ('Input', 665.0, 44.0, 34.15, 0, 0, (665.0, 677.5, 693.0, 708.5, 727.0), 1),
        ('Output', 869.5, 44.0, 34.15, 0, 0, (869.5, 894.0, 910.0, 919.0, 934.5, 953.0), 1),
        ('H', 42.64, 172.75, 34.15, 0, -90, (), 0),
        ('i', 47.3, 148.74, 21.83, 0, -90, (), 0),
        ('W', 126.5, 275.0, 34.25, 0, 0, (), 1),
        ('i', 157.5, 280.0, 21.73, 0, 0, (), 1),
        ('W', 336.5, 275.0, 34.15, 0, 0, (), 1),
        ('o', 367.75, 279.0, 21.73, 0, 0, (), 1),
        ('H', 470.84, 140.38, 34.25, 0, 90, (), 0),
        ('o', 466.08, 164.39, 21.73, 0, 90, (), 0),
        ('k', 157.0, 93.0, 34.15, 0, 0, (), 1),
        ('H', 598.46, 172.75, 34.15, 0, -90, (), 0),
        ('i', 603.22, 148.74, 21.73, 0, -90, (), 0),
        ('W', 681.0, 276.0, 34.15, 0, 0, (), 1),
        ('i', 712.25, 281.0, 21.73, 0, 0, (), 1),
        ('Zeros', 539.5, 264.0, 34.15, 1, 0, (539.5, 558.0, 573.5, 586.0, 601.5), 1),
        ('skipped', 526.5, 304.0, 34.15, 1, 0, (526.5, 539.0, 554.5, 564.0, 579.5, 598.0, 610.5), 1),
        ('W', 896.0, 273.0, 34.15, 0, 0, (), 1),
        ('o', 927.5, 278.0, 21.83, 0, 0, (), 1),
        ('H', 1028.93, 140.38, 34.25, 0, 90, (), 0),
        ('o', 1024.13, 164.39, 21.83, 0, 90, (), 0),
        ('k', 929.5, 95.0, 34.15, 0, 0, (), 1),
    ],
    'cost-equations': [
        ('MAC', 74.0, 414.0, 37.36, 1, 0, (74.0, 105.0, 126.5), 1),
        ('traditional_conv', 152.5, 420.0, 24.84, 1, 0, (152.5, 158.5, 168.0, 180.5, 193.0, 199.0, 205.5, 214.5, 224.0, 236.5, 249.0, 256.0, 268.5, 277.5, 290.0, 302.5), 1),
        ('= H', 320.0, (414.0, 414.48, 414.0), 37.36, 1, 0, (320.0, 345.39, 351.5), 1),
        ('o', 378.5, 420.0, 24.84, 1, 0, (), 1),
        ('· W', 400.0, (414.0, 414.48, 414.0), 37.36, 1, 0, (400.0, 409.37, 418.5), 1),
        ('o', 450.0, 420.0, 24.84, 1, 0, (), 1),
        ('· C', 471.5, (414.0, 414.48, 414.0), 37.36, 1, 0, (471.5, 480.56, 490.0), 1),
        ('o', 514.5, 420.0, 24.84, 1, 0, (), 1),
        ('· C', 536.0, (414.0, 414.48, 414.0), 37.36, 1, 0, (536.0, 545.55, 555.0), 1),
        ('i', 579.5, 420.0, 24.84, 1, 0, (), 1),
        ('· k', 596.0, (414.0, 414.48, 414.0), 37.36, 1, 0, (596.0, 605.15, 614.5), 1),
        ('2', 631.0, 398.0, 24.84, 1, 0, (), 1),
        ('MAC', 119.5, 480.0, 37.25, 1, 0, (119.5, 150.5, 172.5), 1),
        ('event_conv', 198.0, 485.0, 24.94, 1, 0, (198.0, 207.5, 220.0, 229.0, 241.5, 249.0, 261.5, 270.5, 283.0, 295.5), 1),
        ('=', 326.0, 480.0, 37.25, 0, 0, (), 1),
        ('α · C', 356.5, (478.0, 480.17, 478.0, 480.17, 478.0), 37.25, 1, 0, (356.5, 376.06, 385.5, 394.68, 404.0), 1),
        ('i', 429.0, 483.0, 24.84, 1, 0, (), 1),
        ('· H', 445.0, (478.0, 477.93, 478.0), 37.25, 1, 0, (445.0, 454.29, 463.5), 1),
        ('i', 490.5, 483.0, 24.84, 1, 0, (), 1),
        ('·W', 506.5, 478.0, 37.25, 1, 0, (506.5, 516.0), 1),
        ('i', 547.0, 483.0, 24.84, 1, 0, (), 1),
        ('· C', 560.0, (478.0, 477.93, 478.0), 37.25, 1, 0, (560.0, 569.15, 578.5), 1),
        ('o', 603.5, 483.0, 24.84, 1, 0, (), 1),
        ('· k', 625.0, (478.0, 477.93, 478.0), 37.25, 1, 0, (625.0, 634.14, 643.5), 1),
        ('2', 660.0, 461.0, 24.84, 1, 0, (), 1),
        ('N', 420.0, 521.0, 37.25, 1, 0, (), 1),
        ('event', 445.0, 527.0, 24.94, 1, 0, (445.0, 454.0, 466.5, 476.0, 488.5), 1),
        ('MAC', 86.0, 557.0, 37.36, 1, 0, (86.0, 117.0, 139.0), 1),
        ('traditional_conv', 165.0, 562.0, 24.84, 1, 0, (165.0, 171.0, 180.5, 193.0, 205.0, 211.5, 217.5, 227.0, 236.0, 248.5, 261.0, 268.5, 280.5, 290.0, 302.5, 315.0), 1),
        ('/MAC', 326.5, 557.0, 37.36, 1, 0, (326.5, 337.0, 368.0, 389.5), 1),
        ('event_conv', 415.5, 562.0, 24.84, 1, 0, (415.5, 425.0, 437.5, 447.0, 459.5, 466.5, 479.0, 488.0, 500.5, 513.0), 1),
        ('= (H', 548.0, (559.0, 558.73, 559.0, 559.0), 37.25, 1, 0, (548.0, 573.17, 582.5, 595.0), 1),
        ('o', 622.0, 564.0, 24.84, 1, 0, (), 1),
        ('· W', 643.5, (559.0, 558.73, 559.0), 37.25, 1, 0, (643.5, 652.89, 662.0), 1),
        ('o', 693.5, 564.0, 24.84, 1, 0, (), 1),
        (') / (α · H', 705.5, (559.0, 558.73, 559.0, 558.73, 559.0, 559.0, 558.73, 559.0, 558.73, 559.0), 37.25, 1, 0, (705.5, 717.86, 727.0, 736.49, 746.0, 759.5, 778.93, 788.0, 797.55, 807.0), 1),
        ('i', 834.0, 564.0, 24.84, 1, 0, (), 1),
        ('·W', 850.0, 559.0, 37.25, 1, 0, (850.0, 859.0), 1),
        ('i', 890.0, 564.0, 24.84, 1, 0, (), 1),
        (')', 897.0, 559.0, 37.25, 1, 0, (), 1),
    ],
    'notation': [
        ('C', 714.5, 410.0, 34.15, 1, 0, (), 1),
        ('i', 736.75, 414.0, 21.83, 1, 0, (), 1),
        (': input channels', 748.0, (410.0, 409.8, 410.0, 410.0, 410.0, 410.0, 410.0, 409.8, 410.0, 410.0, 410.0, 410.0, 410.0, 410.0, 410.0, 410.0), 34.15, 1, 0, (748.0, 760.51, 767.5, 776.5, 792.5, 811.0, 826.5, 835.94, 845.0, 857.5, 876.5, 892.0, 907.5, 926.5, 938.5, 948.0), 1),
        ('C', 704.0, 450.0, 34.15, 1, 0, (), 1),
        ('o', 726.0, 454.0, 21.73, 1, 0, (), 1),
        (': output channels', 742.0, (450.0, 449.54, 450.0, 450.0, 450.0, 450.0, 450.0, 450.0, 449.54, 450.0, 450.0, 450.0, 450.0, 450.0, 450.0, 450.0, 450.0), 34.15, 1, 0, (742.0, 754.59, 761.5, 777.0, 795.5, 805.0, 821.0, 836.5, 845.9, 855.0, 871.0, 886.5, 902.0, 921.0, 936.5, 952.0, 961.5), 1),
        ('α: active ratio', 743.5, (489.0, 489.0, 489.31, 489.0, 489.0, 489.0, 489.0, 489.0, 489.0, 489.31, 489.0, 489.0, 489.0, 489.0, 489.0), 34.25, 1, 0, (743.5, 761.0, 773.63, 780.5, 796.0, 811.5, 821.0, 830.5, 846.0, 858.62, 868.0, 880.5, 899.0, 908.5, 918.0), 1),
    ],
    'panel-captions': [
        ('(a) Traditional conv.', 96.5, (343.0, 343.0, 343.0, 342.74, 343.0, 343.0, 343.0, 343.0, 343.0, 343.0, 343.0, 343.0, 343.0, 343.0, 343.0, 342.74, 343.0, 343.0, 343.0, 343.0, 343.0), 34.25, 0, 0, (96.5, 107.5, 122.0, 134.53, 141.5, 163.0, 172.5, 188.0, 203.5, 213.0, 222.0, 231.5, 247.0, 265.5, 278.0, 287.28, 296.5, 312.0, 327.5, 343.0, 361.5), 1),
        ('(b) Event conv.', 683.0, (343.0, 343.0, 343.0, 342.74, 343.0, 343.0, 343.0, 343.0, 343.0, 342.74, 343.0, 343.0, 343.0, 343.0, 343.0), 34.25, 0, 0, (683.0, 694.0, 710.5, 722.92, 730.0, 751.5, 767.0, 782.5, 798.0, 807.39, 816.5, 829.0, 847.5, 863.0, 880.0), 1),
        ('(c) Computation cost analysis.', 329.0, (615.0, 615.0, 615.0, 615.02, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0, 615.02, 615.0, 615.0, 615.0, 615.0, 615.02, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0, 615.0), 34.15, 0, 0, (329.0, 340.0, 354.5, 367.16, 374.0, 396.0, 411.5, 439.5, 455.0, 470.5, 479.5, 495.0, 504.5, 514.0, 529.5, 548.11, 554.5, 570.0, 585.5, 601.0, 610.19, 616.5, 632.0, 647.5, 663.0, 672.5, 688.0, 700.0, 709.5, 724.0), 1),
    ],
}
def typeset(parent):
    for name, runs in TEXT_RUNS.items():
        g = group(parent, name)
        for label, x, y, size, italic, angle, positions, face in runs:
            attrs = dict(font_family=FONTS["roman" if face else "serif"], font_size=size)
            if italic:
                attrs["font_style"] = "italic"
            if angle:
                attrs["transform"] = f"rotate({angle} {x} {y})"
            xs = " ".join(map(str, positions)) if positions else x
            element(g, "text", x=xs, y=" ".join(map(str, y)) if isinstance(y, tuple) else y, **attrs).text = label
    g = group(parent, "channel-depths", font_family=FONTS["roman"])
    for x, y, suffix in [(43, 58, "i"), (254.85, 61.1, "o"),
                         (597.96, 57.96, "i"), (811.02, 58.95, "o")]:
        origin = f"translate({x} {y}) rotate(-45)"
        element(g, "text", transform=origin, font_size=33).text = "C"
        sx = x + (19 if suffix == "i" else 19.15)
        sy = y - 12
        element(g, "text", transform=f"translate({sx} {sy}) rotate(-45)",
                font_size=22 if suffix == "i" else 21).text = suffix


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "Traditional and event-driven convolution"
    rect(svg, 0, 0, w, h, fill=PALETTE["paper"])
    dx, dy = LAYOUT["registration"]
    figure = group(svg, "figure", transform=f"translate({dx} {dy})")
    geometry = group(figure, "diagram", fill="none", stroke=PALETTE["ink"],
                     stroke_width=LAYOUT["stroke"], stroke_linejoin="round", stroke_linecap="round")
    for name, layers in MAPS.items():
        stack(geometry, name, *layers)
    connections(geometry)
    events = group(geometry, "spike-events")
    for pos in SPIKES:
        pulse(events, *pos)
    dimensions(geometry)
    rect(group(geometry, "cost-frame"), *LAYOUT["cost_box"])
    typeset(figure)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)

if __name__ == "__main__":
    main()
