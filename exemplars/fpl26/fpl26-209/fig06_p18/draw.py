"""Rebuild Figure 6 using measured page coordinates (in reference-image pixels)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#dadada",
    "MSTAR": ("#2e5f7f", "#da7842", "#34692e"),
    "FUSAR-Ship": ("#489cd0", "#93358f", "#65a542"),
}
FONTS = {"serif": "Liberation Serif", "axis_size": 24, "key_size": 22,
         "ticks": (1, 1.01), "lower_percent": (1.012, 1.005), "caption": (.986, .989), "legend": (.984, .969)}
LAYOUT = {"width": 1680, "height": 612, "frame_width": 1.18,
          "grid_width": 1.2, "line_width": 3, "marker_radius": 5.45}
MODELS = ("Attn-CNN", "AlexNet", "Two-Stream")
OBJECTIVES = ("MACs", "Latency", "DSPs", "BRAMs")

# Frame left, top, right, bottom. The eight source panels have individual margins.
FRAMES = [(111.55,43.5,433.01,242.83),(524.96,44.76,844.63,245.17),
          (931.12,45.93,1244.16,248.18),(1336.11,46.52,1648.6,250.01),
          (110.3,328.23,430.63,534.83),(522.55,327.72,845.18,535.38),
          (928.78,325.22,1242.99,535.38),(1333.77,324.71,1647.99,537.18)]
X_GRID = [(126.66,187.88,249.12,310.34,371.77,433.01),
          (540.66,601.21,661.96,722.7,783.26,844.63),
          (955.14,1003.19,1051.25,1099.3,1148.04,1196.1,1244.16),
          (1370.99,1440.07,1509.81,1578.9,1648.6),
          (125.98,186.73,247.96,308.7,369.93,430.63),
          (537.66,599.33,660.75,722.02,783.93,845.18),
          (956.98,1014.04,1071.79,1128.86,1185.93,1242.99),
          (1368.66,1438.23,1507.99,1578.23,1647.99)]
Y_GRID = [(51.26,89.88,127.83,166.26,204.88,242.83),
          (52.54,91.05,129.68,168.12,206.73,245.17),
          (53.12,92.23,131.32,170.54,209.74,248.18),
          (54.27,93.46,132.69,171.79,210.9,250.01),
          (328.23,396.95,465.66,534.83),(327.72,396.95,466.14,535.38),
          (325.22,395.77,465.66,535.38),(324.71,395.77,466.14,537.18)]

# Marker centers digitized from the graphics, ordered by decreasing resource use.
SERIES = [
    [[(126.5,122.5),(190,127.7),(278,130),(368.8,137.2)],
     [(126.5,130.2),(188,127.8),(275.8,132.6),(332.8,142.2),(369.4,154.3)],
     [(126.5,64.1),(219,65.2),(273.2,70.5),(317,77.2)]],
    [[(540.6,124.1),(598.7,121.2),(646,123.5),(683.7,118.1),(735.4,109.1)],
     [(540.6,131.5),(793.5,126),(803.7,128.5),(811.5,133),(818.2,146.9)],
     [(540.6,65.1),(579.6,58.6),(598.6,57.9),(629.4,59.2),(651.8,64)]],
    [[(955.2,125.8),(995.4,129.5),(1069.2,132),(1100.1,156.7)],
     [(955.2,133.8),(1093.5,133.8),(1167.9,140.5),(1197.4,141.8),(1221.8,145.2)],
     [(955.2,66.4),(980.8,63.3),(1003.9,73),(1023.7,78.4)]],
    [[(1371,127.1),(1436.8,127.1),(1551.9,142.1),(1598.8,149.4)],
     [(1371,135),(1418.6,142.2),(1464,144.6),(1505.4,156)],
     [(1371,67.7),(1408.9,71.1),(1439.4,76.6),(1471.9,81.5)]],
    [[(125.9,360.8),(187.4,373.3),(236.9,374),(306.8,388.5),(331.1,387.5)],
     [(126,410.8),(236,411),(274.4,410.8),(305.6,409.1),(367,409.6)],
     [(126,372.3),(240.8,374),(277.4,375.4),(351.4,374.2)]],
    [[(537.6,360.2),(573.2,382),(634.8,385),(682,386.9),(720.6,399.7)],
     [(537.6,410.7),(688.5,407.7),(720,403.7),(744.8,406),(793.6,405.9)],
     [(537.6,372.4),(587.5,374.9),(627.1,374.2),(637.2,375.5),(646.9,374.1)]],
    [[(957,358.4),(1005.2,386.8),(1048.4,379.3),(1088.1,397),(1125.8,398.9)],
     [(957,409.1),(1068.8,407.2),(1113.3,405.5),(1130.1,409.1),(1169,402.3)],
     [(957,370.5),(987.6,374.8),(1038.2,371),(1146.4,370.3),(1181.2,373.3)]],
    [[(1368.6,357.9),(1436.7,372.8),(1497.2,380.1),(1551.3,389),(1600.5,404.2)],
     [(1368.6,409.6),(1404.7,407.7),(1437.8,401.7)],
     [(1368.6,370.1),(1471.4,375.5),(1499,373.6),(1557.2,368.8),(1628.2,377.1)]],
]
# Legend border, key center x, and key center y per row.
KEYS = [
    ((121.13,162.77,301.4,236.81),158.6,(174.8,199.5,224.1)),
    ((532.13,165.78,704.63,240.36),565.2,(177.9,203,227.9)),
    ((941.96,169.96,1121.01,244),978.6,(181.9,206.6,231.4)),
    ((1345.12,172.81,1515.16,241.61),1377,(183.7,207.5,230.1)),
    ((120.56,451.77,291.83,523.97),153,(463.4,487.4,512.1)),
    ((532.13,449.27,702.83,526.34),565.2,(462,487.5,513.1)),
    ((939.56,452.28,1115.63,526.34),974.5,(464.4,489.1,513.8)),
    ((1345.12,455.29,1516.37,526.34),1377.8,(467.6,490.9,514.9)),
]

# Text origins are left-aligned baselines measured in the page coordinate system.
TEXT_LAYOUT = [
    {
        "x_ticks": [(108.55, 266.68), (175.89, 266.65), (237.18, 266.68), (298.16, 266.19), (359.74, 266.69), (426.47, 266.82)],
        "y_ticks": [(47.33, 58.44), (47.33, 97.0), (47.4, 135.44), (47.31, 173.44), (47.24, 211.94), (47.28, 249.94)],
        "x_label": (162.92, 289.65),
        "title": (168.07, 37.94),
        "y_label": (37.06, 209.0),
        "legend": [(181.27, 181.29), (181.19, 205.92), (182.7, 230.61)],
    },
    {
        "x_ticks": [(522.5, 268.5), (589.33, 268.56), (649.95, 268.5), (710.46, 267.86), (771.34, 268.6), (837.98, 268.5)],
        "y_ticks": [(461.27, 59.6), (461.34, 98.19), (461.34, 136.73), (461.35, 175.25), (461.22, 213.69), (461.29, 252.31)],
        "x_label": (562.19, 290.23),
        "title": (571.63, 39.7),
        "legend": [(588.58, 184.3), (588.62, 208.92), (590.21, 233.61)],
    },
    {
        "x_ticks": [(937.09, 271.06), (991.27, 270.87), (1039.35, 271.06), (1087.53, 271.06), (1135.5, 270.91), (1184.19, 270.76), (1232.09, 270.54)],
        "y_ticks": [(867.47, 60.73), (867.53, 100.0), (867.62, 138.45), (867.49, 177.69), (867.48, 216.62), (867.48, 255.94)],
        "x_label": (980.05, 292.58),
        "title": (990.76, 39.75),
        "legend": [(1001.49, 188.49), (1001.38, 212.6), (1002.84, 237.29)],
    },
    {
        "x_ticks": [(1351.09, 270.32), (1426.89, 270.36), (1496.6, 270.38), (1566.36, 270.38), (1636.55, 270.31)],
        "y_ticks": [(1272.52, 62.0), (1272.53, 101.19), (1272.61, 139.51), (1272.44, 178.92), (1272.53, 217.9), (1272.47, 257.07)],
        "x_label": (1378.06, 296.25),
        "title": (1380.07, 39.19),
        "legend": [(1399.81, 190.36), (1399.8, 213.17), (1401.33, 236.04)],
    },
    {
        "x_ticks": [(107.97, 558.59), (174.73, 558.75), (235.35, 558.62), (296.46, 558.19), (357.29, 558.69), (424.71, 558.63)],
        "y_ticks": [(46.29, 334.96), (46.39, 404.5), (46.32, 473.18), (46.34, 541.81)],
        "x_label": (156.02, 581.59),
        "y_label": (37.62, 484.77),
        "legend": [(175.76, 469.65), (175.8, 493.67), (177.33, 517.8)],
    },
    {
        "x_ticks": [(519.5, 557.5), (586.94, 557.55), (648.73, 557.5), (709.9, 557.29), (771.92, 557.56), (839.13, 557.5)],
        "y_ticks": [(457.87, 335.01), (457.88, 404.08), (457.82, 473.18), (457.95, 542.5)],
        "x_label": (564.06, 581.56),
        "legend": [(587.49, 468.06), (587.38, 493.55), (588.83, 519.49)],
    },
    {
        "x_ticks": [(938.99, 558.09), (1002.02, 558.13), (1059.23, 558.18), (1116.93, 558.19), (1173.92, 558.06), (1230.99, 557.94)],
        "y_ticks": [(864.06, 332.68), (864.22, 402.51), (864.04, 472.42), (864.17, 542.42)],
        "x_label": (977.7, 583.49),
        "legend": [(997.25, 470.29), (997.19, 495.48), (998.69, 520.29)],
    },
    {
        "x_ticks": [(1350.57, 559.87), (1426.27, 559.88), (1496.01, 559.81), (1565.79, 560.19), (1635.99, 559.87)],
        "y_ticks": [(1269.68, 332.0), (1269.69, 402.77), (1269.68, 473.18), (1269.72, 544.36)],
        "x_label": (1377.51, 585.84),
        "legend": [(1400.45, 473.3), (1400.38, 496.57), (1401.83, 520.23)],
    },
]

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent,'g',id=name)

def soft_edge(parent, tag, color, edge_width, opacity, **geometry):
    """Light outer coverage preserves the soft edges of the printed reference."""
    node(parent, tag, **geometry, stroke=color, stroke_width=edge_width,
         stroke_opacity=opacity, fill='none')


def line(parent,x1,y1,x2,y2,color,width):
    geometry = dict(x1=x1, y1=y1, x2=x2, y2=y2)
    grid = color == PALETTE['grid']
    soft_edge(parent, 'line', color, width + (1.4 if grid else .6),
              .065 if grid else .3, **geometry)
    node(parent,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width)

def box(parent, bounds, fill):
    l,t,r,b=bounds
    soft_edge(parent, 'rect', PALETTE['ink'], LAYOUT['frame_width'] + 1.4,
              .065, x=l, y=t, width=r-l, height=b-t)
    node(parent,'rect',x=l,y=t,width=r-l,height=b-t,fill=fill,
         stroke=PALETTE['ink'],stroke_width=LAYOUT['frame_width'])

def label(parent, value, origin, role, angle=0):
    x, y = origin
    sx, sy = FONTS[role]
    size = FONTS['key_size' if role == 'legend' else 'axis_size']
    n = node(parent, 'text', transform=f'translate({x} {y}) rotate({angle}) scale({sx} {sy})',
             font_family=FONTS['serif'], font_size=size,
             stroke=PALETTE['ink'], stroke_width=.28, stroke_linejoin='round')
    n.text = str(value)

def marker(parent, x, y, color):
    radius = LAYOUT['marker_radius']
    soft_edge(parent, 'circle', color, 1.4, .12, cx=x, cy=y, r=radius)
    node(parent, 'circle', cx=x, cy=y, r=radius, fill=color)


def curve(parent,points,color):
    vertices = ' '.join(f'{x},{y}' for x,y in points)
    soft_edge(parent, 'polyline', color, LAYOUT['line_width'] + 1.4,
              .12, points=vertices, stroke_linejoin='round')
    node(parent,'polyline',points=vertices,
         stroke=color,stroke_width=LAYOUT['line_width'],stroke_linejoin='round',fill='none')
    for x,y in points:
        marker(parent, x, y, color)

def panel(svg,i):
    row,col=divmod(i,4)
    dataset=('MSTAR','FUSAR-Ship')[row]
    metric=OBJECTIVES[col]
    name=f'{dataset}-{metric}'
    g=group(svg,name)
    l,t,r,b=FRAMES[i]
    axes=group(g,name+'-axes')
    for x in X_GRID[i][:-1]:
        line(axes,x,t,x,b,PALETTE['grid'],LAYOUT['grid_width'])
    for y in Y_GRID[i][:-1]:
        if y>t:
            line(axes,l,y,r,y,PALETTE['grid'],LAYOUT['grid_width'])
    box(axes,FRAMES[i],'none')
    text_layout = TEXT_LAYOUT[i]
    for j, origin in enumerate(text_layout['x_ticks']):
        label(axes, 100 - j * (20 if col < 2 else 10), origin, 'ticks')
    for j, origin in enumerate(text_layout['y_ticks']):
        label(axes, f'{(45 if row else 85) - 5*j}%', origin, 'lower_percent' if row else 'ticks')
    label(axes, metric+' (% of baseline)', text_layout['x_label'], 'caption')
    if not row:
        label(axes, 'Robustness vs '+metric, text_layout['title'], 'caption')
    if not col:
        label(axes, 'Robustness', text_layout['y_label'], 'caption', -90)
    colors=PALETTE[dataset]
    for model,points,color in zip(MODELS,SERIES[i],colors):
        curve(group(g,name+'-'+model),points,color)
    key=group(g,name+'-legend')
    bounds,x,ys=KEYS[i]
    box(key,bounds,PALETTE['paper'])
    for model,y,color,origin in zip(MODELS,ys,colors,text_layout['legend']):
        line(key,x-19,y,x+19,y,color,3)
        marker(key, x, y, color)
        label(key, model, origin, 'legend')

def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    node(svg,'rect',width=w,height=h,fill=PALETTE['paper'])
    for i in range(len(FRAMES)):
        panel(svg,i)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)

if __name__=='__main__':
    main()
