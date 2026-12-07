"""Editable reconstruction of I-DGNN Fig. 4. Run with Python 3."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff", "black": "#000000", "kernel": "#f1f2f1",
    "navy": "#172c51", "transfer": "#4d6499", "dram": "#386792",
    "rnn": "#528fab", "gray": "#7e7f7e", "red": "#c00000",
    "pink": "#c07992", "blue": "#778abd", "orange": "#ec7c30",
    "yellow": "#ffc000", "charcoal": "#595959", "coral": "#e66154",
    "cyan": "#74bbd4", "gold": "#fdd06f", "apricot": "#ee8a46",
    "fade-pink": "#bf7992", "fade-gray": "#7f7f7f", "fade-blue": "#778bbe",
    "fade-orange": "#ec7d31", "fade-yellow": "#ffbf00",
}
FONTS = {"sans": "Lato", "math": "Liberation Serif"}
LAYOUT = {"width": 1050, "height": 761, "crop_top": 20,
          "cell_stroke": 1.71, "feature_pitch": 22.75}
ROWS = ("pink", "gray", "blue", "orange", "yellow")


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): str(PALETTE.get(val, val))
        for key, val in attrs.items() if val is not None})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, x, y, w, h, fill="none", stroke="black", sw=None, dash=None):
    if dash:
        # Start at the lower left to preserve the phase at all four corners.
        return element(parent, "path", d=f"M{x} {y+h} h{w} v{-h} h{-w} Z",
                       fill=fill,stroke=stroke,stroke_width=sw,stroke_dasharray=dash)
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=fill,
                   stroke=stroke, stroke_width=sw or LAYOUT["cell_stroke"],
                   stroke_dasharray=dash)


def line(parent, x1, y1, x2, y2, stroke="black", width=1.71, dash=None):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke,
            stroke_width=width, stroke_dasharray=dash)


def poly(parent, points, fill, stroke=None):
    element(parent, "polygon", points=" ".join(f"{x},{y}" for x,y in points),
            fill=fill, stroke=stroke, stroke_width=1.71)


def flow(parent, x, y, h=41):
    """Rightward computation arrow with a square 45-degree head."""
    tip = x + 42.28
    neck = tip - h/2
    poly(parent, [(x,y+h/4),(neck,y+h/4),(neck,y),(tip,y+h/2),
                  (neck,y+h),(neck,y+3*h/4),(x,y+3*h/4)], "black", "navy")


def transfer(parent, x, start, end, width=19.22):
    sign = 1 if end > start else -1
    neck = end - sign*width/2
    a = width/4
    poly(parent, [(x-a,start),(x+a,start),(x+a,neck),(x+2*a,neck),
                  (x,end),(x-2*a,neck),(x-a,neck)], "transfer")


def weights(parent, x, y, color, widths):
    g = group(parent, "weight-" + color + "-" + str(int(y)))
    for col,w in enumerate(widths):
        for row in range(3):
            box(g, x, y-16*col+16*row, w, 15.3, color)
        x += w + (1.28 if col==0 else 0.6)


def snapshot(parent, lower):
    prefix = "inc" if lower else "full"
    g = group(parent, prefix+"-snapshot")
    x,y,w,h = (69.3,441.84,216.53,279.23) if lower else (68.02,43.5,207.56,277.95)
    box(g,x,y,w,h,stroke="navy",sw=2.13,dash="6.405 2.135")
    split = 532.79 if lower else 133.15
    line(g,x+1.28,split,x+w-1.4,split,width=2.13,dash="6.405 2.135")
    nodes = ([(260.21,458.49),(232.02,489.23),(260.21,520.61),(206.4,520.61),(206.4,457.21)]
             if lower else [(251.88,60.16),(224.33,91.53),(251.88,122.91),(198.71,122.91),(198.71,59.52)])
    for a,b in [(0,2),(1,2),(1,3),(4,0)]:
        line(g,*nodes[a],*nodes[b],"red" if a==4 else "black",2.56)
    for i,((cx,cy),color) in enumerate(zip(nodes,("pink","charcoal","blue","orange","yellow"))):
        rx = 10.89 if not lower and i in (0,2) else 10.25
        ry = 10.89 if ((lower and i in (2,3)) or (not lower and i in (1,4))) else 10.25
        element(g,"ellipse",cx=cx,cy=cy,rx=rx,ry=ry,fill=color)
    a = group(g,prefix+"-adjacency")
    x,y = (89.75,540.25) if lower else (94,140.72)
    for k in range(6):
        line(a,x+k*19.598,y-.85,x+k*19.598,y+112.69)
        line(a,x-.85,y+k*22.538,x+98.84,y+k*22.538)
    line(a,x,y+112.69,x-19.22,y+136.43)


def feature_rows(parent, name, x, y, rows, style, columns, heights=None):
    """Rows are (vertical offset, vertex color). Columns give measured cell edges."""
    g = group(parent,name)
    for i,(dy,color) in enumerate(rows):
        h = heights[i] if heights else 21.1
        width = columns[-1][0]+columns[-1][1]
        fill = color if style=="solid" else f"url(#grad-{style}-{color})"
        box(g,x,y+dy,width,h,fill,"none")
        for offset,w in columns:
            box(g,x+offset,y+dy,w,h)


def cached_route(parent,x,top,right,y):
    element(parent,"path",d=f"M{x} {top} V{y} H{right-8}",fill="none",
            stroke="black",stroke_width=2.56,stroke_dasharray="2.56 2.56")
    poly(parent,[(right-10,y-5),(right,y),(right-10,y+5)],"black")


def panel(parent, lower):
    name = "incremental" if lower else "recomputing"
    g = group(parent,name)
    x,y = (334.52,440.55) if lower else (328.11,40.94)
    box(g,x,y,595.78 if lower else 597.06,283.07,"kernel","black",2.13,"6.405 2.135")
    y0,y1 = (345.77,739) if lower else (-50,331.7)
    box(g,21.9,y0,1005.78,y1-y0,stroke="navy",sw=2.99,dash="8.97 2.99")
    side = 62.9 if lower else 60.33
    line(g,side,347.05 if lower else -52.56,side,734.26 if lower else 334.64,width=2.99,dash="8.97 2.99")
    if lower:
        box(g,77.63,361.79,862.28,33.3,"dram","navy")
    snapshot(g,lower)
    c1=[(0,14.09),(15.38,15.37),(32.02,14.1)]
    c2=[(0,15.38),(16.66,14.09),(32.03,15.38)]
    c3=[(0,14.1),(15.38,15.37),(32.03,15.38)]
    full = list(zip((0,23.05,46.11,67.87,90.94),ROWS))
    if lower:
        feature_rows(g,name+"-input",214.73,539.83,[(0,"pink"),(44.83,"blue"),(89.66,"yellow")],"input",c1,[20.49,20.49,21.77])
        for x,y,color,widths in [(294.17,439.92,"coral",(19.22,17.94,17.94)),
                                 (511.97,437.36,"cyan",(17.94,19.22,17.94)),
                                 (724.65,437.36,"apricot",(17.94,19.22,17.94))]:
            weights(g,x,y,color,widths)
        feature_rows(g,"updated-layer-1",449.2,520.61,[(0,"pink"),(90.94,"yellow")],"first",c2,[21.78,20.5])
        feature_rows(g,"updated-layer-2",665.73,528.3,[(0,"pink"),(44.83,"blue"),(89.66,"yellow")],"second",c3,[20.49,20.49,21.77])
        feature_rows(g,"updated-layer-3",868.17,524.46,[(0,"pink"),(23.06,"gray"),(46.11,"blue"),(90.94,"yellow")],"solid",c2,[21.77,21.77,20.49,21.77])
        feature_rows(g,"cached-layer-1",409.48,421.99,[(0,"gray"),(23.06,"blue"),(46.11,"orange")],"first",[(0,15.38),(16.66,15.37),(33.3,14.09)],[21.77]*3)
        feature_rows(g,"cached-layer-2-gray",620.89,421.99,[(0,"gray")],"second",c2,[20.49])
        feature_rows(g,"cached-layer-2-orange",622.17,470.66,[(0,"orange")],"second",c3,[20.49])
        feature_rows(g,"cached-layer-3",829.73,436.08,[(0,"orange")],"solid",c1,[21.78])
        for x,y,w,h in [(402.43,416.22,62.78,83.25),(448.55,545.59,46.13,60.2),
                        (618.96,416.22,52.53,83.25),(663.8,550.71,46.13,20.5),
                        (662.52,594.26,47.41,21.78),(866.24,592.98,46.12,21.78),
                        (822.68,429.03,58.93,35.87)]:
            box(g,x,y,w,h,stroke="navy",sw=2.56,dash="2.56 2.56")
        for route in [(430.61,502.04,449.1,576.8),(644.58,499.47,663.49,561.56),
                      (644.58,499.47,662.59,605.55),(852.14,461.05,866.87,603.1)]:
            cached_route(g,*route)
        arrows=[(290.33,560.32,41),(392.83,561.6,41),(509.4,552.64,42.26),
                (602.93,552.64,41),(724.65,555.2,41),(813.08,561.6,41),(933.5,546.23,41)]
        loads=[(173.08,394.44,441.85,17.94),(365.27,399.57,485.4,17.94),
               (421.65,394.44,416.23,20.5),(443.43,414.94,393.16,20.5),
               (478.02,518.67,395.73,20.5),(496.6,395.73,519.97,19.22),
               (581.16,395.73,481.55,19.22),(634.33,393.16,414.94,20.5),
               (657.4,414.94,391.9,20.5),(689.43,525.1,395.73,20.5),
               (708,397.01,526.38,19.22),(789.37,395.73,481.55,17.94),
               (894.43,522.54,397.01,17.94),(840.61,398.29,427.76,20.5),(863.68,427.76,398.29,20.5)]
        layers=[(346.7,487.32,38.44,198.52),(558.11,486.04,39.72,198.52),(773.36,487.32,39.72,198.52)]
        rnn=(985.4,432.87,35.87,283.07)
    else:
        feature_rows(g,"full-input",213.45,140.2,list(zip((0,21.78,44.84,67.89,90.95),ROWS)),"input",c1,[20.49,21.78,21.78,20.49,20.49])
        feature_rows(g,"full-layer-1",438.95,123.56,list(zip((0,23.05,46.11,69.15,90.94),ROWS)),"first",c2,[21.78]*4+[20.49])
        feature_rows(g,"full-layer-2",656.75,123.56,full,"second",c1,[21.78,20.49,20.49,21.78,21.77])
        feature_rows(g,"full-layer-3",866.87,123.56,list(zip((0,23.05,44.83,67.87,90.94),ROWS)),"solid",c1,[21.78,20.49,21.77,21.78,20.49])
        for x,y,color,widths in [(290.33,36.45,"coral",(17.94,17.94,19.22)),
                                 (503.01,36.45,"cyan",(17.94,19.22,17.94)),
                                 (727.22,35.17,"gold",(17.94,17.94,19.22))]:
            weights(g,x,y,color,widths)
        arrows=[(282.64,156.85,41),(387.68,156.85,42.28),(500.45,159.41,41),
                (605.51,158.13,42.28),(718.26,156.85,41),(819.48,160.69,41),(930.95,153.02,41)]
        loads=[(171.16,-5.17,42.22,16.66),(360.15,-5.17,80.64,17.94),
               (447.91,121.64,-3.89,19.22),(468.41,-2.61,122.92,19.22),
               (572.83,-5.17,80.64,17.94),(671.49,120.36,-5.17,17.94),
               (691.99,-3.89,121.64,17.94),(795.77,-5.17,80.64,17.94)]
        layers=[(341.58,82.57,39.71,198.53),(554.26,86.41,38.44,197.25),(773.36,86.41,38.43,197.25)]
        rnn=(982.83,39.66,37.16,283.07)
    for idx,layer in enumerate(layers,1):
        box(group(g,f"{name}-gnn-{idx}"),*layer,"gray","navy")
    for arrow in arrows:
        flow(g,*arrow)
    for arrow in loads:
        transfer(g,*arrow)
    box(g,*rnn,"rnn","black",2.13,"6.405 2.135")
    return g


# Text runs use a baseline origin and a target advance in canvas pixels.
# Separate math runs preserve alignment of the simultaneous super/subscripts.
# Fields: content, x, y, advance, em size, style, color, rotation.
LABELS = [
    ('Input', 213.83, 266.68, 45.53, 20.5, 'bold', 'black', 0),
    ('Features', 200.37, 291.02, 72.23, 20.5, 'bold', 'black', 0),
    ('(', 209.85, 317.98, 6.41, 20.5, 'bold', 'black', 0),
    ('X', 216.25, 317.98, 14.22, 20.5, 'math', 'black', 0),
    ('0', 230.36, 322.93, 9.22, 15.4, 'math', 'black', 0),
    ('t+1', 230.36, 309.69, 26.34, 15.4, 'math', 'black', 0),
    (')', 257.3, 317.98, 6.41, 20.5, 'bold', 'black', 0),
    ('Adjacency', 96.93, 291.59, 86.53, 20.5, 'bold', 'black', 0),
    ('Matrix (', 83.05, 317.26, 67.78, 20.5, 'bold', 'black', 0),
    ('A', 150.83, 317.26, 13.6, 20.5, 'math', 'black', 0),
    ('t+1', 164.5, 309.73, 26.35, 15.4, 'math', 'black', 0),
    (')', 191.45, 317.26, 6.41, 20.5, 'bold', 'black', 0),
    ('Output', 858.04, 257.5, 60.89, 20.5, 'bold', 'black', 0),
    ('Features', 852.32, 281.85, 72.23, 20.5, 'bold', 'black', 0),
    ('(', 861.8, 308.79, 6.41, 20.5, 'bold', 'black', 0),
    ('X', 868.2, 308.79, 14.22, 20.5, 'math', 'black', 0),
    ('3', 882.3, 313.74, 9.22, 15.4, 'math', 'black', 0),
    ('t+1', 882.3, 300.55, 26.28, 15.4, 'math', 'black', 0),
    (')', 909.24, 308.79, 6.41, 20.5, 'bold', 'black', 0),
    ('A', 78.83, 158.93, 11.13, 19.2, 'regular', 'black', 0),
    ('a', 138.66, 158.93, 9.21, 19.2, 'regular', 'blue', 0),
    ('d', 177.48, 158.93, 10.09, 19.2, 'regular', 'yellow', 0),
    ('B', 79.17, 181.48, 10.48, 19.3, 'regular', 'black', 0),
    ('b', 138.23, 181.48, 10.11, 19.3, 'regular', 'blue', 0),
    ('c', 158.82, 181.48, 8.15, 19.3, 'regular', 'orange', 0),
    ('C', 79.25, 204.03, 10.27, 19.3, 'regular', 'black', 0),
    ('a', 99.41, 204.03, 9.23, 19.3, 'regular', 'pink', 0),
    ('b', 118.63, 204.03, 10.11, 19.3, 'regular', 'gray', 0),
    ('D', 78.53, 226.62, 11.82, 19.2, 'regular', 'black', 0),
    ('c', 119.57, 226.62, 8.13, 19.2, 'regular', 'gray', 0),
    ('E', 79.68, 249.17, 9.4, 19.3, 'regular', 'black', 0),
    ('d', 98.98, 249.17, 10.11, 19.3, 'regular', 'pink', 0),
    ('A', 98.47, 271.77, 11.13, 19.2, 'regular', 'black', 0),
    ('B', 118.42, 271.77, 10.46, 19.2, 'regular', 'black', 0),
    ('C', 138.15, 271.77, 10.24, 19.2, 'regular', 'black', 0),
    ('D', 157.03, 271.77, 11.82, 19.2, 'regular', 'black', 0),
    ('E', 177.78, 271.77, 9.38, 19.2, 'regular', 'black', 0),
    ('(a) Recomputing Algorithm', 49.91, 309.35, 306.11, 26.9, 'bold', 'red', -90),
    ('(t+1)-th', 99.45, 71.38, 64.25, 20.5, 'bold', 'black', 0),
    ('snapshot', 93.09, 95.78, 77.53, 20.5, 'bold', 'black', 0),
    ('A', 246.2, 67.54, 11.89, 20.5, 'regular', 'white', 0),
    ('B', 218.73, 98.46, 11.18, 20.5, 'regular', 'white', 0),
    ('D', 192.34, 129.94, 12.63, 20.5, 'regular', 'white', 0),
    ('C', 246.71, 129.94, 10.95, 20.5, 'regular', 'white', 0),
    ('E', 193.58, 66.68, 10.02, 20.5, 'regular', 'white', 0),
    ('GNN Kernel', 560.02, 320.75, 133.06, 26.9, 'bold', 'black', 0),
    ('GNN Layer 1', 369.15, 246.83, 140.25, 26.9, 'bold', 'white', -90),
    ('Weight', 278.45, 103.79, 60.89, 20.5, 'bold', 'black', 0),
    ('Matrix', 280.62, 128.18, 56.76, 20.5, 'bold', 'black', 0),
    ('(', 287.58, 152.53, 6.41, 20.5, 'bold', 'black', 0),
    ('W', 294.0, 152.53, 20.19, 20.5, 'math', 'black', 0),
    ('1', 314.11, 156.75, 9.19, 15.4, 'math', 'black', 0),
    (')', 323.93, 152.53, 6.41, 20.5, 'bold', 'black', 0),
    ('Intermediate', 404.48, 264.63, 110.17, 20.5, 'bold', 'black', 0),
    ('Features (', 394.23, 291.53, 83.92, 20.5, 'bold', 'black', 0),
    ('X', 478.16, 291.53, 14.22, 20.5, 'math', 'black', 0),
    ('1', 492.25, 296.51, 9.22, 15.4, 'math', 'black', 0),
    ('t+1', 492.25, 283.3, 26.31, 15.4, 'math', 'black', 0),
    (')', 519.19, 291.53, 6.41, 20.5, 'bold', 'black', 0),
    ('GNN Layer 2', 581.32, 249.53, 140.22, 26.9, 'bold', 'white', -90),
    ('Weight', 491.91, 103.84, 61.09, 20.5, 'bold', 'black', 0),
    ('Matrix', 494.13, 128.23, 56.76, 20.5, 'bold', 'black', 0),
    ('(', 501.08, 152.61, 6.4, 20.5, 'bold', 'black', 0),
    ('W', 507.49, 152.61, 20.15, 20.5, 'math', 'black', 0),
    ('2', 527.56, 156.8, 9.19, 15.4, 'math', 'black', 0),
    (')', 537.44, 152.61, 6.4, 20.5, 'bold', 'black', 0),
    ('Intermediate', 623.6, 262.12, 110.41, 20.5, 'bold', 'black', 0),
    ('Features (', 613.41, 289.02, 83.93, 20.5, 'bold', 'black', 0),
    ('X', 697.34, 289.02, 14.22, 20.5, 'math', 'black', 0),
    ('2', 711.43, 293.98, 9.22, 15.4, 'math', 'black', 0),
    ('t+1', 711.43, 280.77, 26.31, 15.4, 'math', 'black', 0),
    (')', 738.37, 289.02, 6.41, 20.5, 'bold', 'black', 0),
    ('GNN Layer 3', 800.86, 249.53, 140.22, 26.9, 'bold', 'white', -90),
    ('RNN Kernel', 1012.78, 253.06, 147.09, 30.8, 'bold', 'black', -90),
    ('(b) Incremental Algorithm', 50.98, 695.35, 293.43, 26.9, 'bold', 'red', -90),
    ('Affect Input', 201.13, 668.27, 100.95, 20.5, 'bold', 'black', 0),
    ('Features', 215.45, 692.66, 72.22, 20.5, 'bold', 'black', 0),
    ('(A', 218.7, 719.61, 18.83, 20.5, 'bold', 'black', 0),
    ('X', 237.54, 719.61, 14.19, 20.5, 'math', 'black', 0),
    ('0', 251.63, 724.56, 9.19, 15.4, 'math', 'black', 0),
    ('t+1', 251.63, 711.32, 26.28, 15.4, 'math', 'black', 0),
    (')', 278.57, 719.61, 6.4, 20.5, 'bold', 'black', 0),
    ('Adjacency', 88.35, 691.63, 86.53, 20.5, 'bold', 'black', 0),
    ('Matrix (', 74.43, 717.3, 67.77, 20.5, 'bold', 'black', 0),
    ('A', 142.21, 717.3, 13.57, 20.5, 'math', 'black', 0),
    ('t+1', 155.91, 709.79, 26.28, 15.4, 'math', 'black', 0),
    (')', 182.82, 717.3, 6.4, 20.5, 'bold', 'black', 0),
    ('A', 74.6, 558.94, 11.15, 19.3, 'regular', 'black', 0),
    ('a', 134.43, 558.94, 9.23, 19.3, 'regular', 'blue', 0),
    ('d', 173.21, 558.94, 10.11, 19.3, 'regular', 'yellow', 0),
    ('B', 74.9, 581.53, 10.46, 19.2, 'regular', 'black', 0),
    ('b', 134.01, 581.53, 10.09, 19.2, 'regular', 'blue', 0),
    ('c', 154.55, 581.53, 8.13, 19.2, 'regular', 'orange', 0),
    ('C', 75.02, 604.08, 10.27, 19.3, 'regular', 'black', 0),
    ('a', 95.18, 604.08, 9.23, 19.3, 'regular', 'pink', 0),
    ('b', 114.36, 604.08, 10.11, 19.3, 'regular', 'gray', 0),
    ('D', 74.26, 626.63, 11.85, 19.3, 'regular', 'black', 0),
    ('c', 115.34, 626.63, 8.15, 19.3, 'regular', 'gray', 0),
    ('E', 75.45, 649.23, 9.38, 19.2, 'regular', 'black', 0),
    ('d', 94.76, 649.23, 10.09, 19.2, 'regular', 'pink', 0),
    ('A', 94.2, 671.78, 11.15, 19.3, 'regular', 'black', 0),
    ('B', 114.15, 671.78, 10.48, 19.3, 'regular', 'black', 0),
    ('C', 133.88, 671.78, 10.27, 19.3, 'regular', 'black', 0),
    ('D', 152.75, 671.78, 11.85, 19.3, 'regular', 'black', 0),
    ('E', 173.55, 671.78, 9.4, 19.3, 'regular', 'black', 0),
    ('(t+1)-th', 94.76, 465.96, 64.25, 20.5, 'bold', 'black', 0),
    ('snapshot', 88.39, 490.35, 77.51, 20.5, 'bold', 'black', 0),
    ('A', 254.62, 465.8, 11.87, 20.5, 'regular', 'white', 0),
    ('B', 227.15, 496.71, 11.15, 20.5, 'regular', 'white', 0),
    ('D', 200.76, 528.14, 12.63, 20.5, 'regular', 'white', 0),
    ('C', 255.12, 528.14, 10.95, 20.5, 'regular', 'white', 0),
    ('E', 201.99, 464.9, 10.02, 20.5, 'regular', 'white', 0),
    ('GNN Layer 1', 373.73, 651.23, 140.21, 26.9, 'bold', 'white', -90),
    ('Add vertex E', 80.96, 523.83, 107.19, 20.5, 'bold', 'black', 0),
    ('Add vertex E', 80.11, 128.78, 107.19, 20.5, 'bold', 'black', 0),
    ('Intermediate', 419.73, 665.16, 110.21, 20.5, 'bold', 'black', 0),
    ('Features (', 409.48, 692.1, 83.94, 20.5, 'bold', 'black', 0),
    ('X', 493.43, 692.1, 14.19, 20.5, 'math', 'black', 0),
    ('1', 507.52, 697.06, 9.19, 15.4, 'math', 'black', 0),
    ('t+1', 507.52, 683.82, 26.28, 15.4, 'math', 'black', 0),
    (')', 534.48, 692.1, 6.4, 20.5, 'bold', 'black', 0),
    ('X', 399.23, 522.21, 14.22, 20.5, 'math', 'black', 0),
    ('1', 413.33, 527.16, 9.19, 15.4, 'math', 'black', 0),
    ('t', 413.33, 513.93, 6.46, 15.4, 'math', 'black', 0),
    ('GNN Layer 2', 587.82, 653.11, 140.21, 26.9, 'bold', 'white', -90),
    ('Output', 851.43, 659.52, 60.87, 20.5, 'bold', 'black', 0),
    ('Features', 845.65, 683.9, 72.56, 20.5, 'bold', 'black', 0),
    ('(', 855.14, 710.85, 6.41, 20.5, 'bold', 'black', 0),
    ('X', 861.54, 710.85, 14.22, 20.5, 'math', 'black', 0),
    ('3', 875.69, 715.81, 9.19, 15.4, 'math', 'black', 0),
    ('t+1', 875.69, 702.57, 26.3, 15.4, 'math', 'black', 0),
    (')', 902.59, 710.85, 6.41, 20.5, 'bold', 'black', 0),
    ('GNN Layer 3', 801.32, 651.57, 140.21, 26.9, 'bold', 'white', -90),
    ('Intermediate', 632.2, 669.51, 110.17, 20.5, 'bold', 'black', 0),
    ('Features (', 621.95, 696.46, 83.92, 20.5, 'bold', 'black', 0),
    ('X', 705.88, 696.46, 14.19, 20.5, 'math', 'black', 0),
    ('2', 720.01, 701.41, 9.19, 15.4, 'math', 'black', 0),
    ('t+1', 720.01, 688.18, 26.28, 15.4, 'math', 'black', 0),
    (')', 746.91, 696.46, 6.4, 20.5, 'bold', 'black', 0),
    ('X', 614.72, 522.07, 14.22, 20.5, 'math', 'black', 0),
    ('2', 628.82, 527.05, 9.19, 15.4, 'math', 'black', 0),
    ('t', 628.82, 513.81, 6.46, 15.4, 'math', 'black', 0),
    ('X', 821.74, 484.03, 14.19, 20.5, 'math', 'black', 0),
    ('3', 835.83, 488.95, 9.22, 15.4, 'math', 'black', 0),
    ('t', 835.83, 475.74, 6.44, 15.4, 'math', 'black', 0),
    ('GNN Kernel', 533.97, 719.86, 132.84, 26.9, 'bold', 'black', 0),
    ('RNN Kernel', 1014.69, 647.05, 146.85, 30.8, 'bold', 'black', -90),
    ('DRAM', 463.07, 390.07, 72.2, 26.9, 'bold', 'white', 0),
    ('Weight', 712.15, 98.29, 60.89, 20.5, 'bold', 'black', 0),
    ('Matrix', 714.33, 122.68, 56.88, 20.5, 'bold', 'black', 0),
    ('(', 721.29, 147.06, 6.4, 20.5, 'bold', 'black', 0),
    ('W', 727.69, 147.06, 20.15, 20.5, 'math', 'black', 0),
    ('3', 747.8, 151.25, 9.19, 15.4, 'math', 'black', 0),
    (')', 757.62, 147.06, 6.4, 20.5, 'bold', 'black', 0),
]


ADVANCES = {
    'bold': {
        'I': 0.267, 'n': 0.537, 'p': 0.537, 'u': 0.537, 't': 0.347, 'F': 0.459,
        'e': 0.503, 'a': 0.494, 'r': 0.355, 's': 0.399, '(': 0.312, ')': 0.312,
        'A': 0.606, 'd': 0.537, 'j': 0.255, 'c': 0.418, 'y': 0.474, 'M': 0.874,
        'i': 0.246, 'x': 0.459, ' ': 0.2294, 'O': 0.676, 'R': 0.563, 'o': 0.538,
        'm': 0.813, 'g': 0.474, 'l': 0.246, 'h': 0.537, '+': 0.498, '1': 0.507,
        '-': 0.306, 'G': 0.637, 'N': 0.659, 'K': 0.547, 'L': 0.423, 'W': 0.906,
        '2': 0.507, '3': 0.507, 'D': 0.63, 'b': 0.537, 'f': 0.316, 'v': 0.473,
        'E': 0.488,
    },
    'math': {
        'X': 0.692, '0': 0.598, 't': 0.419, '+': 0.728, '1': 0.598, 'A': 0.662,
        '3': 0.598, 'W': 0.983, '2': 0.598,
    },
    'regular': {
        'A': 0.579, 'a': 0.479, 'd': 0.525, 'B': 0.544, 'b': 0.525, ' ': 0.4981,
        'c': 0.423, 'C': 0.533, 'D': 0.615, 'E': 0.488,
    },
}


def add_labels(parent, lower):
    g=group(parent, ("incremental" if lower else "recomputing")+"-labels")
    for word,x,y,length,size,style,color,angle in LABELS:
        if (y > 340) != lower:
            continue
        math = style=="math"
        family = FONTS["math" if math else "sans"]
        font_size = size*(.98 if math else .876)
        el=element(g,"text", transform=f"translate({x} {y}) rotate({angle})",
                   font_family=family, font_size=font_size,
                   font_weight="normal" if style=="regular" else ("bold" if math else "900"),
                   font_style="italic" if math else None, fill=color,
                   textLength=length, lengthAdjust="spacingAndGlyphs")
        if len(word)==1:
            el.text=word
        else:
            sizes = [ADVANCES[style].get(c,.25) for c in word]
            el.attrib.pop("textLength")
            el.attrib.pop("lengthAdjust")
            x_offset=0
            for char,advance in zip(word,sizes):
                span_width=length*advance/sum(sizes)
                span=element(el,"tspan",x=round(x_offset,3),y=0,textLength=round(span_width,3),
                             lengthAdjust="spacingAndGlyphs")
                span.text=char
                x_offset+=span_width


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),
                   height=str(h),viewBox=f"0 0 {w} {h}")
    ET.SubElement(svg,"title").text="Recomputing and incremental DGNN execution"
    defs=element(svg,"defs")
    clip=element(defs,"clipPath",id="reference-crop")
    box(clip,0,LAYOUT["crop_top"],w,h-LAYOUT["crop_top"],"white","none")
    for style,start,end in [("input",0,52),("first",33,60),("second",42,100)]:
        for color in ROWS:
            grad=element(defs,"linearGradient",id=f"grad-{style}-{color}")
            element(grad,"stop",offset=f"{start}%",stop_color="fade-"+color)
            element(grad,"stop",offset=f"{end}%",stop_color="white")
    box(svg,0,0,w,h,"white","none")
    art=element(svg,"g",clip_path="url(#reference-crop)")
    for lower in (False,True):
        g=panel(art,lower)
        add_labels(g,lower)
    ET.indent(svg,space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
