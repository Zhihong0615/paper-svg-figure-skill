"""Generate the two-panel runtime breakdown in Figure 1 of MorphaTron."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#FFFFFF", fine="#000000", coarse="#8D8D8D",
               structured="#4E4E4E", task="#EBEBEB", grid="#AAAAAA",
               outline="#B7B7B7")
TONES = ("fine", "coarse", "structured", "task")  # bottom to top
FONTS = dict(legend=("Lato", 900), robot=("Inter", 800),
             axis=("Inter", 500), tick=("Lato", 600), panel=("DejaVu Sans", 700))
LAYOUT = dict(width=969, height=437, swatch=23.25, legend_pitch=29.7)
ROBOTS = ("DeliBot", "PatrolBot", "MoveBot PRM", "MoveBot RRT", "HomeBot", "FlyBot")

# Percentages estimated from the raster's internal stack boundaries.
PANELS = {
    "access": dict(frame=(130.6,153.8,467.5,309.8), bar_edges=((135.25,181.81),(191.25,238.48),(247.24,294.47),
                   (303.90,350.46),(359.89,406.45),(415.88,462.44)),
                   legend=(92.6,21.5), names=("Data-Independent Regular",
                   "Data-Independent Semi-Regular","Data-Dependent Semi-Regular",
                   "Data-Dependent Irregular"),
                   shares=((32.4,57.5,10.1,0),(82.1,0,17.9,0),(20,66.4,0,13.6),
                           (19.6,60.2,0,20.2),(80.4,0,19.6,0),(41.5,0,15.1,43.4))),
    "parallelism": dict(frame=(601.9,145.8,947.5,306.9), bar_edges=((606.64,654.94),(664.12,711.96),(722.07,769.91),
                   (779.35,827.20),(836.63,884.48),(893.89,941.76)),
                   legend=(594.55,20.8), names=("Fine-Grained Parallelism",
                   "Coarse-Grained Parallelism","Structured Parallelism","Task Level Parallelism"),
                   shares=((0,20.1,58,21.9),(82,18,0,0),(19.6,66.6,0,13.8),
                           (19.2,60.5,20.3,0),(70.8,29.2,0,0),(4.7,36.7,1.7,56.9))),
}

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})

def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)

def rect(parent, x,y,w,h, tone, **attrs):
    return node(parent,"rect", x=x,y=y,width=w,height=h,fill=PALETTE[tone],**attrs)

def line(parent,x1,y1,x2,y2,tone,width):
    node(parent,"line",x1=x1,x2=x2,y1=y1,y2=y2,stroke=PALETTE[tone],stroke_width=width)

def plot(parent, key, spec):
    x, top, right, bottom = spec["frame"]
    height = bottom-top
    grid = group(parent,key+"-grid")
    for i in range(5):
        y=top+height*i/4
        line(grid,x,y,right,y,"grid",1.35)
    stacks=group(parent,key+"-stacks")
    for i,(robot,shares) in enumerate(zip(ROBOTS,spec["shares"])):
        stack=group(stacks,key+"-"+robot.replace(" ","-"))
        left, right_edge = spec["bar_edges"][i]
        base = bottom
        for tone, pct in zip(TONES, shares):
            if pct:
                band_top = base - height * pct / 100
                rect(stack, left, band_top, right_edge-left, base-band_top+0.2, tone)
                if tone == "task":
                    for edge in (left, right_edge):
                        line(stack, edge, band_top, edge, base, "outline", 0.45)
                base = band_top
    line(stacks, x, top, right, top, "grid", 1)
    axes=group(parent,key+"-axes")
    line(axes,x,top-1.4,x,bottom+1.35,"fine",2.85)
    line(axes,x-1.4,bottom,right+1,bottom,"fine",2.8)
    legend=group(parent,key+"-legend")
    lx,ly=spec["legend"]
    for i,(tone,name) in enumerate(reversed(list(zip(TONES,spec["names"])))):
        item=group(legend,key+"-key-"+str(i))
        node(item,"title").text=name
        stroke=dict(stroke=PALETTE["outline"],stroke_width=.55) if tone=="task" else {}
        rect(item,lx,ly+i*LAYOUT["legend_pitch"],LAYOUT["swatch"],LAYOUT["swatch"],tone,**stroke)

# Each type run stores its text, baseline origin, horizontal/vertical scale and rotation.
LABELS = {'access': {'legend': [('Data-Dependent', 127.577, 41.476, 0.92153, 0.89447, 0),
                       ('Irregular', 301.05, 41.863, 0.93723, 0.95766, 0),
                       ('Data-Dependent', 127.577, 71.008, 0.92153, 0.91712, 0),
                       ('Semi-Regular', 301.153, 71.407, 0.92294, 0.94747, 0),
                       ('Data-Independent', 127.178, 100.939, 0.93559, 0.9341, 0),
                       ('Semi-Regular', 318.53, 100.979, 0.91861, 0.93085, 0),
                       ('Data-Independent', 127.178, 130.531, 0.93559, 0.91146, 0),
                       ('Regular', 318.18, 130.863, 0.93471, 0.95766, 0)],
            'robot': [('DeliBot', 165.16, 395.553, 0.87751, 0.89662, -90),
                      ('PatrolBot', 222.16, 416.803, 0.87731, 0.89386, -90),
                      ('MoveBot', 268.037, 413.043, 0.86925, 0.88682, -90),
                      ('PRM', 292.75, 391.099, 0.9157, 0.8633, -90),
                      ('MoveBot', 323.535, 413.043, 0.86925, 0.89386, -90),
                      ('RRT', 348.5, 387.844, 0.91146, 0.85616, -90),
                      ('HomeBot', 391.16, 418.075, 0.89583, 0.89386, -90),
                      ('FlyBot', 444.532, 391.292, 0.86862, 0.88652, -90)],
            'tick': [('100%', 68.11, 160.083, 0.67879, 0.69679, 0),
                     ('75%', 77.301, 199.449, 0.68706, 0.73198, 0),
                     ('50%', 77.301, 238.454, 0.68706, 0.71087, 0),
                     ('25%', 76.828, 277.458, 0.69996, 0.69679, 0),
                     ('0%', 87.048, 316.456, 0.68139, 0.70383, 0)],
            'axis': [('Breakdown', 49.485, 284.685, 0.81274, 0.8125, -90),
                     ('Runtime', 21.55, 272.0, 0.96, 0.94, -90)],
            'panel': [('(a)', 22.06, 395.0, 1.20557, 1.5625, 0)]},
 'parallelism': {'legend': [('Task', 629.654, 40.78, 0.92048, 0.91831, 0),
                            ('Level', 678.298, 41.02, 0.9389, 0.95943, 0),
                            ('Parallelism', 735.287, 40.781, 0.9451, 0.91315, 0),
                            ('Structured', 630.027, 70.531, 0.92739, 0.91146, 0),
                            ('Parallelism', 741.162, 70.531, 0.9451, 0.91315, 0),
                            ('Coarse-Grained', 629.462, 99.906, 0.92044, 0.91315, 0),
                            ('Parallelism', 790.045, 100.028, 0.94076, 0.92668, 0),
                            ('Fine-Grained', 629.582, 129.779, 0.91869, 0.91991, 0),
                            ('Parallelism', 764.173, 129.534, 0.93859, 0.89962, 0)],
                 'robot': [('DeliBot', 638.78, 392.68, 0.879, 0.9164, -90),
                           ('PatrolBot', 695.164, 413.929, 0.87847, 0.87979, -90),
                           ('MoveBot', 743.534, 410.043, 0.86925, 0.9009, -90),
                           ('PRM', 768.625, 388.096, 0.91328, 0.8633, -90),
                           ('MoveBot', 799.537, 410.043, 0.86925, 0.88682, -90),
                           ('RRT', 824.625, 384.844, 0.91146, 0.85616, -90),
                           ('HomeBot', 867.534, 414.564, 0.88657, 0.9009, -90),
                           ('FlyBot', 923.741, 383.284, 0.8619, 0.8699, -90)],
                 'tick': [('100%', 539.21, 152.829, 0.69373, 0.71087, 0),
                          ('75%', 549.182, 192.458, 0.68152, 0.69679, 0),
                          ('50%', 549.051, 232.833, 0.68706, 0.69679, 0),
                          ('25%', 548.323, 273.451, 0.70547, 0.72494, 0),
                          ('0%', 558.671, 313.828, 0.68531, 0.71791, 0)],
                 'axis': [('Runtime', 491.161, 268.976, 0.89912, 0.89286, -90),
                          ('Breakdown', 520.577, 282.02, 0.85673, 0.88194, -90)],
                 'panel': [('(b)', 502.014, 394.894, 1.22945, 1.55671, 0)]}}

# Optical character positions at the nominal 24-unit font size.
TYPE_POSITIONS = {'Data-Dependent': [0.7, 18.06, 31.04, 40.01, 52.8, 60.4, 77.27, 91.46, 104.88, 118.57, 132.12, 146.79, 160.35, 173.73],
 'Irregular': [-0.05, 7.23, 16.77, 25.46, 38.02, 50.62, 64.8, 71.66, 83.58],
 'Semi-Regular': [-0.55, 12.5, 26.68, 47.73, 53.39, 61.74, 75.94, 89.63, 102.73, 116.28, 123.02, 136.19],
 'Data-Independent': [1.08,
                      18.19,
                      30.92,
                      39.76,
                      52.3,
                      59.9,
                      66.94,
                      81.37,
                      95.03,
                      108.22,
                      121.64,
                      135.83,
                      149.26,
                      163.17,
                      175.98,
                      189.62],
 'Regular': [-0.05, 15.03, 27.71, 40.44, 53.74, 60.61, 73.4],
 'DeliBot': [0.2, 17.79, 31.83, 37.75, 45.18, 61.75, 77.11],
 'PatrolBot': [-0.55, 15.41, 30.28, 38.07, 47.61, 61.84, 69.39, 86.09, 101.33],
 'MoveBot': [0.45, 23.09, 36.67, 50.52, 65.81, 82.51, 98.12],
 'PRM': [0.2, 15.6, 31.49],
 'RRT': [-0.05, 16.72, 31.73],
 'HomeBot': [0.7, 18.67, 32.9, 54.4, 69.32, 85.64, 100.5],
 'FlyBot': [0.58, 14.75, 19.97, 35.08, 52.15, 66.89],
 '100%': [-0.92, 13.62, 27.92, 41.84],
 '75%': [0.08, 13.75, 27.92],
 '50%': [-0.42, 14.25, 27.92],
 '25%': [0.08, 14.25, 28.04],
 '0%': [0.2, 13.87],
 'Breakdown': [-0.3, 16.21, 24.79, 38.75, 52.75, 64.63, 79.72, 94.56, 114.46],
 '(a)': [0.08, 11.04, 26.99],
 'Task': [0.2, 12.0, 24.92, 35.11],
 'Level': [0.83, 12.28, 24.73, 37.25, 50.18],
 'Parallelism': [0.83, 14.74, 27.54, 35.95, 48.87, 55.11, 61.47, 74.16, 80.28, 86.31, 97.38],
 'Structured': [-0.3, 12.59, 22.43, 31.21, 45.27, 56.2, 65.16, 79.59, 88.41, 101.22],
 'Coarse-Grained': [0.83,
                    15.04,
                    29.74,
                    42.28,
                    51.31,
                    61.88,
                    74.69,
                    82.54,
                    99.98,
                    108.89,
                    122.06,
                    128.59,
                    142.4,
                    155.83],
 'Fine-Grained': [0.7, 13.42, 20.45, 34.01, 46.57, 54.8, 72.1, 80.89, 94.31, 100.97, 114.65, 127.83],
 'Runtime': [0.45, 15.5, 29.94, 43.63, 52.17, 58.47, 79.66],
 '(b)': [-0.05, 11.04, 28.1]}

def draw():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    node(root,"title").text="Runtime breakdown by data-access schema and form of parallelism"
    rect(root,0,0,w,h,"paper")
    defs=node(root,"defs")
    clip=node(defs,"clipPath",id="left-crop")
    node(clip,"rect",x=20,y=0,width=w-20,height=h)
    for key,spec in PANELS.items():
        parent=group(root,key)
        plot(parent,key,spec)
        for role,labels in LABELS[key].items():
            g=group(parent,key+"-"+role+"-labels")
            family,weight=FONTS[role]
            for word,x,y,sx,sy,angle in labels:
                attrs={"clip_path":"url(#left-crop)"} if key=="access" and word=="Runtime" else {}
                holder=node(g,"g",**attrs) if attrs else g
                node(holder,"text",transform=f"translate({x} {y}) rotate({angle}) scale({sx} {sy})",
                     x=" ".join(map(str, TYPE_POSITIONS.get(word, [0]))),
                     font_family=family,font_weight=weight,font_size=24).text=word
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    draw()
