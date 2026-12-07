"""Editable, pixel-coordinate reconstruction of HPCA 2025 Fig. 1 (cropped)."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "white": "#ffffff", "ink": "#000000", "frame": "#172b51",
    "controller": "#fff2cc", "controller_edge": "#2e518e",
    "cache": "#fbe5d6", "l1": "#e2f0d9", "array": "#ffece4",
    "ordinary": "#d9d9d9", "peripheral": "#f6ffea", "serial": "#dae3f3",
    "parallel": "#ffa788", "a": "#7ec97e", "b": "#beaed4", "sum": "#c00000",
    "a_text": "#508151", "b_text": "#716781", "serial_text": "#2e5497",
    "parallel_text": "#be6a0b", "none": "none",
}
FONTS = {"sans": "Lato", "arial": "Liberation Sans", "math": "Liberation Serif"}
LAYOUT = {"width": 1044, "height": 742, "crop_top": 20,
          "array_frame": (504.15, -49.81, 518.93, 320.69),
          "logic_frame": (212.49, 296.98, 601.84, 423.39),
          "logic_area": (351.38, 367.68, 340.06, 335.43)}
WIRE = 0.965
BORDER = 1.929


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def paint(fill, edge, width):
    return dict(fill=PALETTE[fill], stroke=PALETTE[edge], stroke_width=width)


def box(g, x, y, w, h, fill, edge="ink", width=WIRE, **attrs):
    return node(g, "rect", x=x, y=y, width=w, height=h, **paint(fill, edge, width), **attrs)


def wire(g, x1, y1, x2, y2, width=WIRE, **style):
    node(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE["ink"],
         stroke_width=width, **style)


def dash(g, x1, y1, x2, y2):
    wire(g, x1, y1, x2, y2, BORDER, stroke_dasharray="5.8 7.7", stroke_linecap="round")


def oval(g, cx, cy, rx, ry, fill, edge="ink", width=WIRE):
    node(g, "ellipse", cx=cx, cy=cy, rx=rx, ry=ry, **paint(fill, edge, width))


def shape(g, d, fill="none", edge="ink", width=WIRE):
    node(g, "path", d=d, **paint(fill, edge, width))


def poly(g, points, fill, edge="ink", width=WIRE):
    node(g, "polygon", points=points, **paint(fill, edge, width))


def arrow(g, x1, y1, x2, y2, large=False):
    wire(g, x1, y1, x2, y2, marker_end="url(#arrow-large)" if large else "url(#arrow)")


def core(g):
    box(g, 21.42, -50.66, 121.63, 321.96, "white", "frame", BORDER)
    box(g, 34.05, 21.31, 92.17, 77.44, "serial", "frame", BORDER)
    box(g, 46.25, 125.27, 70.71, 46.71, "l1", width=BORDER)
    box(g, 41.62, 206.49, 79.97, 46.72, "cache", "frame", BORDER)
    arrow(g, 80.13, 98.75, 81.45, 125.02, True)
    arrow(g, 81.60, 171.98, 81.60, 206.03, True)


def sram_stack(g, x, active):
    foot = "peripheral" if active else "ordinary"
    # Back-to-front layers include the thin peripheral below each SRAM tile.
    layers = [(0, 92.86, 112.79 if active else 112.37, 205.23, 222.06),
              (22.30, 115.16, 112.79 if active else 112.37, 227.54, 243.95),
              (33.67 if active else 33.25, 126.11, 112.37 if active else 112.79, 238.90, 255.73)]
    for dx, top, width, split, bottom in layers:
        box(g, x+dx, top, width, split-top, "cache", width=BORDER)
        box(g, x+dx, split, width, bottom-split, foot, width=BORDER)
    wire(g, x+73.5, 80.23, x+73.5, 110.15, BORDER)
    ax, ay = x+56.4, 93.2
    wire(g, ax, ay, ax+32.8, ay+32.8, BORDER)
    for tip_x, tip_y, sign in [(ax, ay, 1), (ax+32.8, ay+32.8, -1)]:
        wire(g, tip_x, tip_y, tip_x+sign*4, tip_y+sign*14.6, BORDER)
        wire(g, tip_x, tip_y, tip_x+sign*14.6, tip_y+sign*4, BORDER)
    if active:
        for cx in [379.37,393.68,407.99,422.29,436.60,450.49,464.38]:
            wire(g, cx-4,247.50,cx+4,247.50,2.6)
            wire(g, cx,243.2,cx,251.8,2.6)


def cache(g):
    box(g,152.31,-50.66,343.42,321.12,"white","frame",BORDER)
    box(g,193.98,9.95,263.46,70.28,"controller","controller_edge",BORDER)
    sram_stack(group(g, "storage-bank"),172.09,False)
    sram_stack(group(g, "compute-bank"),331.6,True)


def brace(g, x, y, h):
    shape(g, f"M{x} {y} q8 0 8 2.3 v{h/2-4.6} q0 2.3 8 2.3 "
             f"q-8 0 -8 2.3 v{h/2-4.6} q0 2.3 -8 2.3", width=1.45)


def sram_array(g):
    box(g,*LAYOUT["array_frame"],"white","frame",BORDER)
    box(g,608.32,13.53,263.46,182.65,"array")
    columns = (623.89,641.14,660.08,679.44,696.70,715.64,796.44,815.81,832.64,852.0)
    for x in columns:
        wire(g,x,5,x,227)
    rows = [(34.36, "a"), (62.77, "a"), (80.23, "b"), (109.06, "b"),
            (150.52,"sum"), (179.35,"sum")]
    cell_centers = (623.89, 641.99, 660.50, 679.02, 697.75,
                        716.06, 796.02, 814.75, 833.47, 851.79)
    for i, (y, color) in enumerate(rows):
        wire(g,560,y,884.31 if i==0 else 883.42,y,BORDER if i in (0,2,4) else WIRE)
        dx, dy = [(0,.21),(-.42,0),(.42,.64),(-.42,-.84),(.21,0),(-.21,-.21)][i]
        for j, x in enumerate(cell_centers):
            stagger = -.35 if j == 4 else .42 if j in (6,7,9) else 0
            oval(g, x+dx, y+dy+stagger, 8.35, 8.42, color)
    for x,y in [(741.25,122.09),(755.62,128.61),(769.37,136.54)]:
        oval(g,x,y,3.5,3.5,"ink")
    for x,y,w,fill in [(521.20,9.74,32.82,"white"),(551.08,9.32,32.40,"serial")]:
        poly(g,f"{x},{y} {x+w},{y+14.9} {x+w},{y+176.6} {x},{y+191.49}",fill)
    for x,y,h in [(881.67,27.62,42.93),(881.67,73.08,44.19),(883.35,143.36,44.19)]:
        brace(g,x,y,h)
    box(g,607.89,218.07,263.47,41.66,"peripheral")


def zoom_guides(g):
    for coords in [(121.59,206.49,152.3,-51),(124,254.7,153.0,270.9),
                   (477.62,126.1,505.2,-51),(477.9,254.8,504.7,270.6),
                   (616.2,218.1,616.2,259.7),(631.8,217.9,631.8,259.4),
                   (212.5,296.98,616.7,258.3),(633.2,259.2,813.2,296.9)]:
        dash(g,*coords)

def bitline_peripheral(parent):
    box(parent, *LAYOUT["logic_frame"], "white", "frame", BORDER)
    box(parent, *LAYOUT["logic_area"], "peripheral", width=BORDER,
        stroke_dasharray="5.8 7.7", stroke_dashoffset=-4, stroke_linecap="round")
    g = group(parent, "bitline-routing")
    wire(g, 578.01, 461.32, 578.01, 518.76)
    wire(g, 426.92, 579.59, 449.95, 579.59)
    wire(g, 404.2, 588, 414.82, 588)
    wire(g, 657.14, 505.94, 657.14, 542.13)
    arrow(g, 325.5, 575.38, 414.84, 575.38)
    wire(g, 666.39, 417.98, 666.39, 499.4)
    wire(g, 669.76, 395.67, 669.76, 406.42)
    wire(g, 669.8, 396.09, 646.19, 396.09)
    wire(g, 633.15, 458.8, 633.15, 649.91)
    wire(g, 621.78, 457.12, 621.78, 632.75)
    wire(g, 611.26, 457.12, 611.26, 622.98)
    wire(g, 600.32, 460.06, 600.32, 570)
    wire(g, 589.38, 460.06, 589.38, 540.62)
    wire(g, 555.29, 459.64, 555.29, 473.09)
    arrow(g, 644.09, 474.77, 644.09, 461.75)
    wire(g, 558.23, 390.62, 625.65, 390.62)
    wire(g, 594.85, 375.05, 594.85, 398.43)
    wire(g, 522.04, 385.57, 522.04, 408.95)
    wire(g, 595.27, 407.88, 595.47, 444.54)
    wire(g, 552.61, 429.34, 522.46, 429.34)
    wire(g, 594.76, 429.34, 566.23, 429.34)
    arrow(g, 720.35, 453.33, 644.93, 453.33)
    g = group(parent, "sense-and-arithmetic")
    wire(g, 383.15, 356.95, 383.15, 431.45)
    poly(g, "415.14,431.86 393.68,452.07 372.21,431.86", "white")
    wire(g, 320.87, 407.45, 436.93, 407.45)
    wire(g, 393.68, 452.07, 393.68, 632.32)
    wire(g, 446.7, 452.07, 446.7, 537.09)
    wire(g, 480.86, 450.63, 515.21, 450.63, 1.09)
    wire(g, 397.04, 494.57, 566.68, 494.57)
    wire(g, 449.65, 518.56, 578.38, 518.56)
    wire(g, 449.65, 536.82, 473.52, 536.66)
    wire(g, 492.58, 540.45, 589.38, 540.45)
    oval(g, 446.5, 518.57, 3.16, 3.36, "ink", 'none', 0)
    oval(g, 446.5, 536.45, 3.16, 3.16, "ink", 'none', 0)
    shape(g, "M462.06,550.79 C462.27,551.28 478.09,550.73 480.95,549.29 C483.8,547.85 490.51,543.41 490.47,540.46 C490.43,537.52 483.88,533.16 480.71,531.61 C477.54,530.06 462.85,529.69 461.86,530.06 C461.9,530.99 463.9,537.26 463.93,540.72 C463.97,544.17 461.85,550.3 462.06,550.79", "serial", 'ink', WIRE)
    oval(g, 492.15, 540.65, 2.53, 2.31, "serial", 'ink', WIRE)
    wire(g, 475.32, 575.38, 528.96, 575.38)
    poly(g, "485,564.86 485,585.06 445.02,585.06 445.02,564.86", "serial")
    wire(g, 502.68, 540.45, 502.68, 591.63)
    wire(g, 529.9, 564.44, 502.68, 564.44)
    wire(g, 556.97, 569.91, 601.08, 569.91)
    shape(g, "M530.66,610.14 C530.86,610.62 546.45,610.08 549.27,608.67 C552.08,607.26 558.69,602.9 558.65,600.02 C558.61,597.13 552.16,592.85 549.03,591.34 C545.91,589.82 531.43,589.46 530.46,589.82 C530.5,590.73 532.47,596.88 532.5,600.26 C532.54,603.65 530.46,609.66 530.66,610.14", "serial", 'ink', WIRE)
    wire(g, 504.78, 605.26, 531.72, 605.26)
    wire(g, 532.19, 594.74, 510.68, 594.74)
    wire(g, 493, 575.8, 493, 598.92)
    arrow(g, 559.5, 600.21, 724.77, 600.21)
    oval(g, 502.47, 540.65, 3.16, 3.15, "ink", 'none', 0)
    g = group(parent, "data-select")
    poly(g, "559.76,445.14 637.39,445.41 653.34,461.35 543.92,460.98", "serial")
    poly(g, "566.23,435.23 554.45,429.55 566.23,423.87", "serial")
    oval(g, 553.61, 429.34, 1.26, 1.26, "serial", 'ink', WIRE)
    wire(g, 522.46, 405.35, 522.46, 429.5)
    arrow(g, 436.6, 407.45, 436.6, 431.21)
    poly(g, "468.17,431.86 446.7,452.07 425.24,431.86", "white")
    poly(g, "543.92,415.45 522.46,395.25 501,415.45", "white")
    poly(g, "616.31,416.29 594.85,396.09 573.38,416.29", "white")
    g = group(parent, "driver-control")
    wire(g, 404.2, 622.94, 611.45, 622.94)
    wire(g, 404.2, 588.43, 404.2, 623.12)
    arrow(g, 405.04, 407.45, 405.04, 431.27)
    wire(g, 458.49, 357.37, 458.49, 431.26)
    wire(g, 458.49, 385.57, 522.58, 385.57)
    wire(g, 383.15, 375.89, 594.61, 375.89)
    shape(g, "M645.77,400.3 L635.67,400.3 C630.09,400.3 625.57,395.97 625.57,390.62 C625.57,385.27 630.09,380.94 635.67,380.94 L645.77,380.94 L645.77,400.3", "serial", 'ink', WIRE)
    wire(g, 580.82, 408.3, 536.35, 408.3)
    wire(g, 558.23, 408.6, 558.23, 391.04)
    arrow(g, 721.32, 385.99, 645.77, 385.99)
    wire(g, 721.28, 474.37, 644.09, 474.37)
    arrow(g, 673.13, 432.5, 673.13, 420.92)
    oval(g, 669.76, 403.25, 2.11, 2.11, "serial", 'ink', WIRE)
    oval(g, 666.39, 423.44, 2.11, 2.11, "serial", 'ink', WIRE)
    shape(g, "M663.03,420.92 L663.03,413.56 C663.03,409.49 666.23,406.19 670.18,406.19 C674.13,406.19 677.34,409.49 677.34,413.56 L677.34,420.92 L663.03,420.92", "serial", 'ink', WIRE)
    wire(g, 720.39, 433.13, 672.71, 433.13)
    g = group(parent, "temporary-register")
    box(g, 652.93, 479, 26.93, 39.98, "serial")
    wire(g, 447.12, 473.11, 555.71, 473.11)
    oval(g, 446.91, 472.9, 3.16, 3.16, "ink", 'none', 0)
    arrow(g, 395.16, 494.57, 324.23, 494.57)
    arrow(g, 722.33, 512.67, 680.28, 512.67)
    arrow(g, 721.71, 542.97, 673.13, 542.97)
    g = group(parent, "bit-slice-logic")
    poly(g, "461.01,488.26 474.06,494.78 461.01,501.31", "serial")
    oval(g, 475.32, 495, 1.26, 1.26, "serial", 'ink', WIRE)
    poly(g, "461.01,511.41 474.06,517.93 461.01,524.45", "serial")
    oval(g, 475.32, 518.14, 1.26, 1.26, "serial", 'ink', WIRE)
    oval(g, 611.05, 600.42, 3.16, 3.16, "ink", 'none', 0)
    arrow(g, 393.68, 632.62, 724.93, 632.62)
    wire(g, 566.23, 461.32, 566.23, 494.58)
    arrow(g, 327.18, 646.93, 405.51, 646.93)
    shape(g, "M510.68,587.58 L518.04,587.58 C522.11,587.58 525.41,590.79 525.41,594.74 C525.41,598.69 522.11,601.89 518.04,601.89 L510.68,601.89 L510.68,587.58", "serial", 'ink', WIRE)
    wire(g, 510.81, 598.53, 493, 598.53)
    wire(g, 510.76, 591.37, 502.26, 591.37)
    shape(g, "M530.66,580.26 C530.86,580.74 546.45,580.2 549.27,578.79 C552.08,577.38 558.69,573.02 558.65,570.14 C558.61,567.25 552.16,562.97 549.03,561.46 C545.91,559.94 531.43,559.58 530.46,559.94 C530.5,560.85 532.47,567 532.5,570.38 C532.54,573.77 530.46,579.78 530.66,580.26", "serial", 'ink', WIRE)
    shape(g, "M527.93,559.81 C528.84,563.17 530.11,566.93 530.03,570.36 C529.96,573.8 528.02,580.43 528.02,580.43", "none", 'ink', WIRE)
    g = group(parent, "inter-bitline-shift")
    poly(g, "405.04,639.77 425.24,649.64 425.24,670.67 405.04,680.59", "parallel")
    wire(g, 424.82, 660.39, 498.09, 660.39)
    poly(g, "535.93,643.98 535.93,671.76 495.95,671.76 495.95,643.98", "parallel")
    arrow(g, 722.6, 664.6, 535.93, 664.6)
    wire(g, 535.09, 649.87, 633.67, 649.87)
    wire(g, 497.1, 476.59, 539.42, 476.59, 1.09)
    wire(g, 724.11, 692.38, 415.98, 692.38)
    arrow(g, 415.98, 692.65, 415.98, 674.28)
    wire(g, 504.78, 605.26, 504.78, 632.18)
    g = group(parent, "inter-bitline-carry")
    poly(g, "414.72,559.39 434.92,569.26 434.92,590.29 414.72,600.21", "parallel")
    arrow(g, 426.92, 610.91, 426.92, 593.48)
    wire(g, 463.28, 543.39, 393.25, 543.39)
    oval(g, 393.47, 543.61, 3.16, 3.15, "ink", 'none', 0)
    wire(g, 327.18, 610.73, 427.46, 610.73)
    arrow(g, 452.6, 549.71, 452.6, 564.99)
    wire(g, 325.5, 550.55, 452.65, 550.55)
    poly(g, "637.36,552.65 647.23,532.45 668.26,532.45 678.18,552.65", "parallel")
    wire(g, 644.93, 553.07, 644.93, 568.97)
    wire(g, 723, 569.07, 667.66, 569.07)
    arrow(g, 668.08, 569.15, 668.08, 553.07)
    oval(g, 505, 632.4, 3.16, 3.15, "ink", 'none', 0)
    oval(g, 393.88, 633.25, 3.16, 3.15, "ink", 'none', 0)
    wire(g, 621.36, 568.65, 645, 568.65)
    oval(g, 621.58, 568.86, 3.16, 3.15, "ink", 'none', 0)
    oval(g, 622, 632.4, 3.15, 3.15, "ink", 'none', 0)
    oval(g, 393.88, 494.78, 3.16, 3.16, "ink", 'none', 0)
    arrow(g, 324.65, 674.28, 405.32, 674.28)

# Each row sets text, origin, baseline, size in pixels, type style, color and angle.
# Subscripts have their own baseline so they remain selectable text.
LABELS = {
    "array": [
        ('WL', 586.25, 110.25, 29.04, 'sans', 'ink', 90),
        ('Row Decoder', 561.01, 23.14, 29.04, 'sans', 'ink', 90),
        ('1', 554.28, 180.12, 19.36, 'sans', 'ink', 90),
        ('Array A', 906.08, 61.01, 34.93, 'sans', 'a_text', 0),
        ('Array B', 906.34, 106.89, 34.93, 'sans', 'b_text', 0),
        ('A + B', 920.89, 175.91, 34.93, 'sans', 'sum', 0),
        ('Row Decoder', 529.73, 23.98, 29.04, 'sans', 'ink', 90),
        ('0', 522.99, 180.96, 19.36, 'sans', 'ink', 90),
        ('Peripheral', 660.62, 249.56, 34.93, 'arial', 'ink', 0),
    ],
    "peripheral": [
        ('(c) Bitline Peripheral', 481.23, 340.05, 38.72, 'sans', 'ink', 0),
        ('BL', 366.15, 351.41, 26.94, 'bold', 'ink', 0),
        ('BLB', 423.16, 351.41, 26.94, 'bold', 'ink', 0),
        ('D_Sel', 729.14, 460.83, 23.15, 'math', 'serial_text', 0),
        ('Vref', 264.28, 412.01, 23.15, 'math', 'ink', 0),
        ('C_En', 265.37, 550.48, 23.15, 'math', 'serial_text', 0),
        ('WPS', 729.65, 393.07, 23.15, 'math', 'ink', 0),
        ('Din', 728.89, 482.72, 23.15, 'math', 'ink', 0),
        ('i', 766.03, 487.77, 16.83, 'math', 'ink', 0),
        ('Pred', 732.11, 438.95, 23.15, 'math', 'serial_text', 0),
        ('Dout', 255.93, 497.87, 23.15, 'math', 'ink', 0),
        ('i', 306.82, 502.5, 16.83, 'math', 'ink', 0),
        ('Cout', 239.7, 576.57, 23.15, 'math', 'parallel_text', 0),
        ('i−1', 288.41, 581.2, 16.83, 'math', 'parallel_text', 0),
        ('Cout', 730.62, 608.14, 23.15, 'math', 'parallel_text', 0),
        ('i', 779.34, 612.77, 16.83, 'math', 'parallel_text', 0),
        ('Shift', 233.43, 679.68, 23.15, 'math', 'parallel_text', 0),
        ('i−1', 288.02, 684.31, 16.83, 'math', 'parallel_text', 0),
        ('Shift', 731.64, 640.96, 23.15, 'math', 'parallel_text', 0),
        ('i', 786.23, 645.59, 16.83, 'math', 'parallel_text', 0),
        ('Shift', 233.01, 647.28, 23.15, 'math', 'parallel_text', 0),
        ('i+1', 287.6, 651.91, 16.83, 'math', 'parallel_text', 0),
        ('S_En', 731.49, 672.11, 23.15, 'math', 'parallel_text', 0),
        ('S_Sel', 731.39, 700.31, 23.15, 'math', 'parallel_text', 0),
        ('C_Sel', 259.88, 614.45, 23.15, 'math', 'parallel_text', 0),
        ('A&B', 394.72, 467.57, 21.04, 'math', 'ink', 0),
        ('A|B', 480.85, 467.99, 21.04, 'math', 'ink', 0),
        ('A|B', 505.02, 513.44, 21.04, 'math', 'ink', 0),
        ('C', 459.26, 581.2, 19.36, 'sans', 'ink', 0),
        ('Carry', 554.47, 595.09, 20.2, 'math', 'ink', 0),
        ('SA', 384.55, 444.0, 17.26, 'sans', 'ink', 0),
        ('SA', 437.8, 444.0, 17.26, 'sans', 'ink', 0),
        ('T', 660.1, 507.13, 23.15, 'sans', 'ink', 0),
        ('S', 510.56, 664.95, 23.15, 'sans', 'ink', 0),
        ('Q', 536.99, 646.43, 15.57, 'sans', 'ink', 0),
        ('D', 483.66, 658.22, 15.57, 'sans', 'ink', 0),
        ('EN', 539.01, 679.68, 15.57, 'sans', 'ink', 0),
        ('A&B', 497.09, 493.66, 21.04, 'math', 'ink', 0),
        ('A^B', 523.46, 539.54, 21.04, 'math', 'ink', 0),
        ('Sum', 558.9, 567.31, 20.2, 'math', 'ink', 0),
        ('Dout', 731.01, 577.41, 23.15, 'math', 'parallel_text', 0),
        ('lsb', 781.64, 582.88, 15.57, 'math', 'parallel_text', 0),
        ('T_Sel', 729.6, 550.9, 23.15, 'math', 'parallel_text', 0),
        ('T_En', 729.05, 520.6, 23.15, 'math', 'serial_text', 0),
        ('EN', 672.07, 529.86, 15.57, 'sans', 'ink', 0),
        ('Q', 666.65, 470.51, 15.57, 'sans', 'ink', 0),
        ('D', 646.51, 529.86, 15.57, 'sans', 'ink', 0),
        ('Q', 485.79, 572.78, 15.57, 'sans', 'ink', 0),
        ('EN', 430.48, 562.68, 15.57, 'sans', 'ink', 0),
        ('D', 435.94, 593.41, 15.57, 'sans', 'ink', 0),
        ('DR', 585.19, 415.8, 17.26, 'sans', 'ink', 0),
        ('DR', 512.92, 414.96, 17.26, 'sans', 'ink', 0),
        ('EN', 561.08, 404.44, 15.57, 'sans', 'ink', 0),
    ],
    "cache": [
        ('Cache Controller', 207.9, 56.38, 34.93, 'sans', 'ink', 0),
        ('SRAM', 379.04, 156.97, 34.93, 'sans', 'ink', 0),
        ('Array', 383.69, 198.64, 34.93, 'sans', 'ink', 0),
        ('256x256', 374.09, 233.15, 26.94, 'sans', 'ink', 0),
        ('SRAM', 219.31, 156.97, 34.93, 'sans', 'ink', 0),
        ('Array', 223.97, 198.64, 34.93, 'sans', 'ink', 0),
        ('256x256', 214.36, 233.15, 26.94, 'sans', 'ink', 0),
        ('...', 174.1, 96.79, 30.72, 'bold', 'ink', 45),
        ('...', 332.63, 96.79, 30.72, 'bold', 'ink', 45),
    ],
    "core": [
        ('Pipe', 49.26, 50.49, 34.93, 'sans', 'ink', 0),
        ('line', 54.21, 92.16, 34.93, 'sans', 'ink', 0),
        ('L1$', 56.37, 159.92, 34.93, 'sans', 'ink', 0),
        ('L2$', 56.31, 241.14, 34.93, 'sans', 'ink', 0),
    ],
}



# Original letter positions in em units, preserving spacing under font substitution.
LETTER_POSITIONS = {
    'WL': [0.0, 0.8884],
    'Row Decoder': [0.0, 0.5191, 1.0382, 1.7523, 1.9764, 2.5905, 3.0886, 3.5037, 4.0268, 4.5499, 5.048],
    'Array A': [0.0, 0.5729, 0.9178, 1.2427, 1.7006, 2.1495, 2.3774],
    'Array B': [0.0, 0.5729, 0.9178, 1.2427, 1.7006, 2.1495, 2.3774],
    'A + B': [0.0, 0.5729, 0.8008, 1.2977, 1.5256],
    'Peripheral': [0.0, 0.6627, 1.2154, 1.5471, 1.7678, 2.3205, 2.8732, 3.4259, 3.7576, 4.3103],
    '(c) Bitline Peripheral': [0.0, 0.3051, 0.7282, 1.0333, 1.2579, 1.7997, 2.0305, 2.3673, 2.5981, 2.8289, 3.3517, 3.8497, 4.0727, 4.5696, 5.0675, 5.4164, 5.6473, 6.1702, 6.6931, 7.191, 7.5189, 7.9988],
    'Cache Controller': [0.0, 0.5315, 1.008, 1.4295, 1.954, 2.4515, 2.679, 3.2105, 3.735, 4.2505, 4.582, 4.9115, 5.436, 5.6635, 5.891, 6.3885],
    'SRAM': [0.0, 0.4556, 0.9942, 1.5668],
    'Array': [0.0, 0.5729, 0.9178, 1.2427, 1.7006],
    '256x256': [0.0, 0.5103, 1.0206, 1.5309, 1.9692, 2.4795, 2.9898],
    'BL': [0.0, 0.564],
    'BLB': [0.0, 0.564, 0.985],
    'D_Sel': [0.0, 0.7167, 1.0917, 1.623, 2.1233],
    'Vref': [0.0, 0.625, 1.1042, 1.6042],
    'C_En': [0.0, 0.6375, 1.0125, 1.6375],
    'WPS': [0.0, 0.9479, 1.5728],
    'Din': [0.0, 0.6875, 1.0317],
    'Pred': [0.0, 0.625, 1.104, 1.604],
    'Dout': [0.0, 0.6875, 1.219, 1.7915],
    'Cout': [0.0, 0.5937, 1.1244, 1.7233],
    'i−1': [0.0, 0.3924, 1.1229],
    'Shift': [0.0, 0.5313, 1.0836, 1.3959, 1.9771],
    'i+1': [0.0, 0.3924, 1.1229],
    'S_En': [0.0, 0.5508, 0.9258, 1.5508],
    'S_Sel': [0.0, 0.5508, 0.9258, 1.4571, 1.9574],
    'C_Sel': [0.0, 0.6375, 1.0125, 1.5438, 2.0441],
    'A&B': [0.0, 0.6513, 1.3502],
    'A|B': [0.0, 0.6513, 0.9721],
    'Carry': [0.0, 0.5968, 1.1576, 1.6354, 2.1132],
    'SA': [0.0, 0.4611],
    'EN': [0.0, 0.48],
    'A^B': [0.0, 0.6513, 1.2128],
    'Sum': [0.0, 0.5252, 1.0984],
    'lsb': [0.0, 0.3097, 0.7744],
    'T_Sel': [0.0, 0.6158, 0.9908, 1.5221, 2.0224],
    'T_En': [0.0, 0.6158, 0.9908, 1.6158],
    'DR': [0.0, 0.6148],
    'Pipe': [0.0, 0.5108, 0.7386, 1.2634],
    'line': [0.0, 0.2278, 0.4556, 0.9804],
    'L1$': [0.0, 0.4211, 0.9252],
    'L2$': [0.0, 0.4211, 0.9252],
}

def lettering(parent, rows):
    for text, x, y, size, face, color, rotation in rows:
        if text == "...":
            for offset in range(3):
                oval(parent, x+4.0+offset*5.6, y+1.7+offset*5.6, 2.25, 2.25, "ink", "none")
            continue
        sans = face in ("sans", "bold")
        width_scale = 1.04 if face == "math" else 1
        dx = 0.25 if face == "math" else 0
        dy = 0.5 if face == "arial" else 0
        label = node(parent, "text", x=0, y=0,
                     transform=f"translate({x} {y}) rotate({rotation}) translate({dx} {dy}) scale({width_scale} 1)",
                     font_family=FONTS["sans" if sans else face],
                     font_size=size*(0.90 if sans else 0.98 if face == "math" else 1),
                     font_style="italic" if face == "math" else "normal",
                     font_weight="bold" if face == "bold" else "normal",
                     fill=PALETTE[color])
        if text in LETTER_POSITIONS:
            label.set("x", " ".join(f"{size*pos/width_scale:.3f}" for pos in LETTER_POSITIONS[text]))
        label.text = text


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    node(root, "title").text = "In-cache computing and bitline peripheral logic"
    defs = node(root, "defs")
    clip = node(defs, "clipPath", id="paper-crop")
    box(clip, 20, LAYOUT["crop_top"], w-40, h-40, "white", "none")
    for name, length in [("arrow", 7.72), ("arrow-large", 11.57)]:
        marker = node(defs, "marker", id=name, orient="auto", refX=length, refY=length/2,
                      markerWidth=length, markerHeight=length, markerUnits="userSpaceOnUse")
        poly(marker, f"0,0 {length},{length/2} 0,{length}", "ink", "none")
    box(root, 0, 0, w, h, "white", "none")
    crop = node(root, "g", clip_path="url(#paper-crop)")
    for name, draw in [("core", core), ("cache", cache), ("array", sram_array),
                       ("peripheral", bitline_peripheral)]:
        panel = group(crop, name)
        draw(panel)
        lettering(group(panel, name+"-labels"), LABELS[name])
    zoom_guides(group(crop, "zoom-guides"))
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
