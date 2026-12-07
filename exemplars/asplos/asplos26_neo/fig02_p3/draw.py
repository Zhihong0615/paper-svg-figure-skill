"""Editable reconstruction of Neo Figure 2. All measurements are in target pixels."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "ink": "#000000", "paper": "#ffffff", "reject": "#ff0000",
    # Radial samples from the centre to the long-axis tip of each Gaussian.
    "red": ["#fd2708", "#fd301f", "#fd4038", "#fd524d", "#fd6562", "#fd7674", "#fd8786", "#fd9999", "#feb2b1", "#fecaca", "#fee1e1"],
    "redBig": ["#fd2708", "#fd372b", "#fd4943", "#fd615c", "#fd7774", "#fd8c8b", "#fda1a0", "#feb5b4", "#fec8c7", "#fedada", "#ffeded"],
    "green": ["#11bc08", "#28c01b", "#40c534", "#53c948", "#60cd56", "#71d167", "#81d678", "#90da88", "#a0df9a", "#b5e5af", "#c4ebbf"],
    "blue": ["#0733ff", "#1637ff", "#2e45ff", "#4051ff", "#5561ff", "#6670ff", "#757dff", "#878dff", "#979bff", "#aaadff", "#bbbfff"],
    "yellow": ["#edf009", "#eef11f", "#eff23a", "#f1f34f", "#f1f463", "#f3f475", "#f4f586", "#f6f799", "#f8f8b0", "#fafac6", "#fcfcde"],
    "outRed": ["#f15f47", "#f16155", "#f06b65", "#f17672", "#f2817f", "#f28d8c", "#f39b9a", "#f4aba9", "#f5bebe", "#f7d3d3", "#fae6e6"],
    "outGreen": ["#88d463", "#85d66a", "#82d673", "#83d87b", "#8bda82", "#92db8b", "#9bdd93", "#a1df9b", "#a9e2a3", "#b4e4af", "#c1e9bc"],
    "outYellow": ["#eff23c", "#f1f44d", "#f2f360", "#f2f46f", "#f3f57d", "#f5f58b", "#f4f698", "#f6f7aa", "#f8f8be", "#f9fad4", "#fcfce9"],
    "outBlue": ["#857dfd", "#827cfd", "#7e7ffe", "#7b82fd", "#7e88fd", "#878efd", "#8e96fd", "#989dfd", "#a1a5fd", "#adb0fd", "#bbbdfd"],
}
FONTS = {"sans": "Inter", "number": "Liberation Sans", "math": "Liberation Serif"}
LAYOUT = {"width": 2137, "height": 443, "stroke": 2.8, "table": (22.05,159.08,425.62,179.21),
          "output": (1810.5,21.8,304.42,297.93), "cells": 4}
BLACK, WHITE = PALETTE["ink"], PALETTE["paper"]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return node(parent, "g", id=name, **attrs)


def frame(g,x,y,w,h,fill=WHITE):
    return node(g,"rect",x=x,y=y,width=w,height=h,fill=fill)


def line(g,x1,y1,x2,y2,**style):
    return node(g,"line",x1=x1,y1=y1,x2=x2,y2=y2,**style)


# Character advances in em, measured from the original typesetting.
ADVANCES = {'normal': {' ': 0.278, '(': 0.259, ')': 0.259, ',': 0.278, '-': 0.389, '0': 0.556, '2': 0.556, '3': 0.556, '5': 0.556, ':': 0.278, 'B': 0.685, 'C': 0.722, 'D': 0.704, 'E': 0.611, 'F': 0.574, 'G': 0.759, 'H': 0.722, 'M': 0.871, 'O': 0.76, 'P': 0.648, 'R': 0.685, 'S': 0.648, 'a': 0.537, 'c': 0.537, 'd': 0.593, 'e': 0.537, 'g': 0.574, 'h': 0.556, 'i': 0.222, 'l': 0.222, 'm': 0.853, 'n': 0.556, 'o': 0.574, 'p': 0.593, 'r': 0.333, 's': 0.5, 't': 0.315, 'u': 0.556, 'v': 0.5, 'x': 0.518, 'y': 0.5, 'z': 0.48, 'ﬃ': 0.799}, 'bold': {' ': 0.278, '(': 0.296, ')': 0.296, '3': 0.556, 'D': 0.741, 'G': 0.759, 'O': 0.778, 'P': 0.667, 'S': 0.649, 'a': 0.574, 'b': 0.611, 'e': 0.574, 'f': 0.333, 'g': 0.611, 'i': 0.258, 'l': 0.258, 'm': 0.906, 'n': 0.593, 'o': 0.611, 'p': 0.611, 'r': 0.389, 's': 0.537, 't': 0.352, 'u': 0.593, 'v': 0.52, 'w': 0.814}}


def label(g,x,y,words,size=33.6,font="sans",**attrs):
    if font == "sans":
        bold = attrs.get("font_weight") == "bold"
        table_size = size == 30.8
        attrs["transform"] = f"translate({0 if bold else -.4} {.4 if table_size or bold else 0})"
        metrics = ADVANCES[attrs.get("font_weight", "normal")]
        if all(c in metrics for c in words):
            origins = []
            for i, c in enumerate(words):
                origins.append(f"{x:.2f}")
                advance = metrics[c]
                if c == "r" and words[i+1:i+2] in ("e", "d") and attrs.get("font_weight") != "bold":
                    advance -= .018
                x += size * advance
            x = " ".join(origins)
        size *= 1 if table_size else .98
    node(g,"text",x=x,y=y,stroke="none",fill=BLACK,font_family=FONTS[font],
         font_size=size,**attrs).text=words


def ellipse(g,x,y,rx,ry,angle,fill,**attrs):
    return node(g,"ellipse",cx=x,cy=y,rx=rx,ry=ry,transform=f"rotate({angle} {x} {y})",
                fill=fill,**attrs)


def splat(g, key, x,y,rx,ry,angle=0,opacity=1,**attrs):
    """Circular falloff clipped to the anisotropic support, preserving editable axes."""
    radius=max(rx,ry)
    defs=node(g,"defs")
    grad=node(defs,"radialGradient",id=f"glow-{key}-{x:g}",gradientUnits="userSpaceOnUse",
              cx=x,cy=y,r=radius)
    stops = PALETTE[key]
    for i,color in enumerate(stops):
        if opacity<1:
            # Undo the white paper contribution before compositing overlapping layers.
            rgb=[int(color[k:k+2],16) for k in (1,3,5)]
            color="#"+"".join(f"{max(0,round(255+(v-255)/opacity)):02x}" for v in rgb)
        node(grad,"stop",offset=i/(len(stops)-1),stop_color=color)
    return ellipse(g,x,y,rx,ry,angle,f"url(#{grad.get('id')})",opacity=opacity,**attrs)


def arrow(g,points,head=27,half=10,width=4.2):
    x,y=points[-1]; px,py=points[-2]; length=hypot(x-px,y-py)
    dx,dy=(x-px)/length,(y-py)/length
    bx,by=x-head*dx,y-head*dy
    node(g,"polyline",points=" ".join(f"{u},{v}" for u,v in [*points[:-1],(bx,by)]),
         fill="none",stroke_width=width)
    node(g,"polygon",points=f"{x},{y} {bx-half*dy},{by+half*dx} {bx+half*dy},{by-half*dx}",
         fill=BLACK,stroke="none")


def parameters(root):
    g=group(root,"gaussian-parameters")
    splat(g,"redBig",604.34,179.41,55.99,121.73,-28.97,
          stroke_width=5.6,stroke_dasharray="22.4 22.4",stroke_dashoffset=43.8)
    ellipse(g,606.24,182.19,11.2,11.2,0,WHITE)
    frame(g,*LAYOUT["table"])
    line(g,156.45,159.08,156.45,338.29)
    for y in [203.88,248.68,293.48]: line(g,22.05,y,447.67,y)
    rows=[
        ("Position",33.64,192.25,"3D Mean (",190.93,"μ",311.35,328.61),
        ("Shape",45.04,237.05,"3D Covariance (",236.08,"Σ",386.78,407.27),
        ("Opacity",35.9,281.85,"Opacity (",280.88,"o",293.17,308.10),
        ("Color",51.9,326.65,"SH Coeﬃcients (",325.68,"sh",397.99,429.38)]
    for title,x,y,desc,base,symbol,sx,end in rows:
        label(g,x,y,title,30.8);label(g,168.06,base,desc,30.8)
        label(g,sx,base+.4,symbol,31,"math",font_style="normal" if symbol=="Σ" else "italic")
        label(g,end,base,")",30.8)
    for y,route in [(180.5,[(605,181.8)]),(226.3,[(562,227.6)]),
                    (271.13,[(558.1,271.13),(632.6,234.6)]),(317.9,[(500.6,319.1)])]:
        ellipse(g,447.86,y,7.7,7.7,0,BLACK,stroke="none")
        arrow(g,[(447.86,y),*route])
    label(g,505.45,327.36,"RGB: (255, 0, 0)",30.8)


def mesh(g,a,b,c,d):
    """Perspective grid with corners in clockwise order."""
    def lerp(p,q,t):
        return tuple(i+(j-i)*t for i,j in zip(p,q))
    node(g,"polygon",points=" ".join(f"{x},{y}" for x,y in (a,b,c,d)),fill="none")
    for i in range(1,LAYOUT["cells"]):
        t=i/LAYOUT["cells"]
        line(g,*lerp(a,b,t),*lerp(d,c,t));line(g,*lerp(a,d,t),*lerp(b,c,t))


def camera(g,name,x,y,angle=0,scale=1):
    cam=group(g,name,transform=f"translate({x} {y}) rotate({angle}) scale({scale})",stroke="none",fill=BLACK)
    node(cam,"path",d="M0 0 H33.6 V26.7 H0 V21 L-10 24 V0 L0 4 Z")
    for cx,cy,r in [(8.43,-6.74,11.5),(25.75,-4.02,8.87)]:
        node(cam,"circle",cx=cx,cy=cy,r=r)
        node(cam,"circle",cx=cx,cy=cy,r=r-4.68,fill=WHITE)


def culling(root):
    g=group(root,"frustum-culling")
    for x,y in [(744.02,134.94),(878.3,319.73),(977.51,114.1),(975.18,99.28)]:
        line(g,1037.82,62.30,x,y)
    line(g,744.02,316.53,943.59,139.63)
    mesh(g,(935.69,89.19),(975.18,99.28),(983.08,149.72),(943.59,139.63))
    for shape in [("yellow",867.71,226.63,48.47,26.57,-5.11),("green",838.16,185.84,31.88,39.77,0),
                  ("red",800.86,219.66,18.74,76.84,-28.97),("blue",911.67,149.29,19.13,23.86,0)]:
        splat(g,*shape)
    for x,y,rx,ry,ang in [(1024.44,248.89,23.6,56.36,-19.57),(986.9,273.91,37.36,35.99,0),
            (951.94,281.45,34.64,19.57,-31.93),(841.2,62.92,22.64,25.58,0),
            (813.27,55.38,24.9,29.39,0),(792.41,89,25.31,19.97,-31.94)]:
        ellipse(g,x,y,rx,ry,ang,WHITE,stroke_dasharray="5.6 5.6")
    for x,y,r,w in [(819.16,62.5,20.4,5.5),(996.63,254.52,26,7)]:
        for sign in (1,-1):line(g,x-r,y-sign*r,x+r,y+sign*r,stroke=PALETTE["reject"],stroke_width=w)
    camera(g,"culling-camera",1019.92,57.27,-36.86,"1.16 1.263")


def tile(g,name,x,y,w,h,blob):
    t=group(g,name)
    frame(t,x,y,w,h).set("stroke","none")
    splat(t,*blob)
    mesh(t,(x,y),(x+w,y),(x+w,y+h),(x,y+h))


def features(root):
    g=group(root,"feature-extraction")
    mesh(g,(1262.67,48.16),(1316.89,73.64),(1314.31,147.81),(1260.09,122.33))
    splat(g,"red",1284.88,99.69,14.18,28.99,-29.33)
    splat(g,"red",1134.76,96.4,32.65,61.07,-29.32)
    for x,y,u,v in [(1373.96,106.96,1099.93,167.99),(1369.26,97.56,1097.14,34.25)]:
        line(g,x,y,u,v,stroke_dasharray="5.6 5.6")
    camera(g,"projection-camera",1379.6,90.9)
    for x,y,end in [(1097.57,199.07,1174.05),(1236.28,199.83,1338.45)]:
        label(g,x,y,"(",30.8);label(g,end,y,")",30.8)
    for x,y,word,style in [(1108.53,202.82,"μ","italic"),(1129.3,202.82,",","normal"),(1147.1,202.82,"Σ","normal"),
                         (1251.49,201.68,"μ","italic"),(1272.5,200.6,"′","normal"),
                         (1285.5,201.68,",","normal"),(1300.4,201.68,"Σ","normal"),(1324.4,200.6,"′","normal")]:
        label(g,x,y,word,39 if word == "Σ" else 37,"math",font_style=style)
    for x,y,blob in [(1078.54,230.77,("red",1114.44,272.01,19.86,46.4,-36.65)),
                     (1171.4,231.09,("blue",1227.7,258.42,15.56,15.34)),
                     (1264.26,231.09,("green",1304.86,272.89,31.13,30.69)),
                     (1357.8,231.09,("yellow",1398.34,286.69,40.11,17.02,-4.04))]:
        tile(g,"feature-"+blob[0],x,y,81.07,81.84,blob)


def sorting(root):
    g=group(root,"depth-sorting")
    for x,y,blob in [(1635.55,106.21,("red",1703.69,183.75,38.47,86.56,-37.01)),
                     (1576.74,126.91,("green",1653.8,205.5,59.1,57.71)),
                     (1518.58,145.72,("yellow",1595.54,250.25,76.19,31.99,-4)),
                     (1460.49,165.85,("blue",1567.36,217.23,29.55,28.85))]:
        tile(g,"depth-"+blob[0],x,y,153.88,153.88,blob)
    arrow(g,[(1460.49,82.79),(1788.3,82.79)],16.5,6.3,2.8)
    label(g,1509.59,60.92,"Depth-ordered")


def rasterization(root):
    g=group(root,"rasterization")
    frame(g,*LAYOUT["output"])
    layers=[("outRed",1897.0,176.9,49.5,101.6,-37.81,.82),
            ("outGreen",1988.15,148.15,84,80.5,0,.82),
            ("outYellow",1999.6,250.9,92.6,38.1,-3.91,.80),
            ("outBlue",2055.75,79.15,35.9,34.5,0,.81)]
    for layer in layers:splat(g,*layer,stroke="none")


def captions(root):
    g=group(root,"captions")
    for n,(x,y,tx,words) in enumerate([(778.35,356.1,803.5,"Frustum Culling"),
            (1117.95,356.1,1143.1,"Feature Extraction"),(1566.7,354.7,1591.83,"Sorting"),
            (1861.92,354.7,1887.05,"Rasterization")],1):
        ellipse(g,x,y,14.9,14.9,0,BLACK,stroke="none")
        t=node(g,"text",x=x,y=y+10,fill=WHITE,stroke="none",font_family=FONTS["number"],
               font_size=28,font_weight="bold",text_anchor="middle")
        t.text=str(n)
        label(g,tx,y+10.21,words)
    label(g,127.13,415.65,"(a) Parameters for 3D Gaussian",font_weight="bold")
    label(g,1043.89,415.65,"(b) Overview of 3D Gaussian Splatting Pipeline",font_weight="bold")


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    frame(root,0,0,w,h)
    art=group(root,"figure",stroke=BLACK,stroke_width=LAYOUT["stroke"],stroke_linejoin="round",stroke_linecap="round")
    for draw in (parameters,culling,features,sorting,rasterization,captions): draw(art)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
