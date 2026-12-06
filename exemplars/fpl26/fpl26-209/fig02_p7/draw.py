"""Editable reconstruction of ARMOR Fig. 2 and its preceding paragraph."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", model="#FFF3CC",
               hardware="#F2CFED", decision="#CAEDFB", navy="#042433")
FONTS = dict(body="Nimbus Roman", label="Lato", note="DejaVu Sans", small="Lato", decision="Liberation Sans")
LAYOUT = dict(width=1682, height=933, stroke=2.6, head_length=15.6, head_width=15.6)
# Each node has its frame, corner radius, fill, and label lines (baseline, width).
NODES = [
    ("pruned-model", (386,317.6,186.1,123.5), 20.5, "model",
     [("Pruned",369,109),("Model",414,98)]),
    ("saliency", (655.2,264.9,341.3,104.3),17.4,"paper",
     [("Channel-wise",307,204),("Saliency Analysis",352,251)]),
    ("gain", (655.2,385,341.3,104.4),17.4,"paper",
     [("Channel-wise Gain",427,280),("Estimation",472,162)]),
    ("pruning", (1099.6,298,241.3,158),26.4,"paper",
     [("Channel",367,124),("Pruning",412,117)]),
    ("hardware", (655.2,530.2,340.4,104.2),0,"hardware",
     [("Hardware",572,148),("Performance Model",618,300)]),
    ("estimator", (1082.8,568.4,274.9,123.9),20.6,"paper",
     [("Performance",620,194),("Estimation",666,162)]),
    ("candidates", (621.7,752.7,288,96),16,"model",
     [("Candidate",790,153),("Pruned Models",836,231)]),
    ("save", (1020.3,750.4,168.2,95.1),0,"decision",
     [("Save as",792,105),("candidate?",830,151)]),
    ("stop", (1225.7,750.1,184.2,95),0,"decision",
     [("Robustness",791,163),("too low?",829,113)])]

# Routes are ordered from source to destination. Arrowheads are sized in page units.
ROUTES = [
    ("initialize",[(270.4,377.7),(386,377.7)],True,True),
    ("model-to-bus",[(572,378.5),(612.3,378.5)],False,False),
    ("saliency-input",[(612.3,378.5),(612.3,317.1),(655.2,317.1)],True,False),
    ("hardware-input",[(612.3,378.5),(612.3,586),(655.2,586)],True,False),
    ("gain-input",[(825.7,530.2),(825.7,489.4)],True,False),
    ("analysis-merge",[(996.5,312.7),(1038.7,312.7),(1038.7,441.3),(996.5,441.3)],False,False),
    ("pruning-input",[(1038.7,378.4),(1099.6,378.4)],True,False),
    ("estimate-pruned",[(1220.2,456),(1220.2,567.6)],True,False),
    ("estimate-hardware",[(995.6,586.1),(1082.8,586.1)],True,False),
    ("feedback",[(1082.8,673.1),(479.1,673.1),(479.1,441.4)],True,False),
    ("save-check",[(1117.2,692.3),(1117.2,748.5)],True,False),
    ("robustness-check",[(1317.2,692.3),(1317.2,748.2)],True,False),
    ("save-candidate",[(1020.3,798.6),(909.8,798.6)],True,False),
    ("user-selection",[(621.7,798.6),(416.1,798.6)],True,True),
    ("terminate",[(1317,845.2),(1317,885.1)],True,False)]
STEPS = [(1,329,350.4),(2,611,286.6),(3,1072,347.6),(4,1255.5,505.5),
         (5,1347,719.6),(6,1145.5,721.6),(6,967.5,771.6),(7,501.6,652.5)]
PARAGRAPH = [('a saliency score computed on the adversarially trained model to prioritize channels for pruning',
  48.83,
  [18.95,
   48.64,
   199.23,
   299.82,
   481.45,
   536.06,
   601.5,
   834.4,
   968.19,
   1085.11,
   1130.16,
   1299.91,
   1462.89,
   1523.42]),
 ('and account for both robustness preservation and inference eﬃciency. The model robustness is',
  98.64,
  [18.95, 93.39, 239.89, 300.81, 390.32, 585.98, 814.37, 888.8, 1060.37, 1243.37, 1321.11, 1438.43, 1634.05]),
 ('explicitly evaluated after each pruning step, and the pruning proceeds only while the robustness',
  148.45,
  [18.95,
   187.16,
   361.34,
   451.21,
   539.74,
   687.02,
   776.01,
   849.3,
   914.07,
   1061.32,
   1223.18,
   1309.83,
   1414.94,
   1479.67]),
 ('degradation remains within a tolerance.', 198.27, [18.95, 231.82, 377.56, 499.4, 528.74])]
BODY_ADVANCE = {' ': 10.42,
 ',': 9.19,
 '.': 9.32,
 'T': 25.28,
 'a': 19.33,
 'b': 20.87,
 'c': 18.1,
 'd': 21.4,
 'e': 18.91,
 'f': 13.11,
 'g': 20.88,
 'h': 22.47,
 'i': 11.46,
 'l': 11.1,
 'm': 33.42,
 'n': 22.92,
 'o': 21.32,
 'p': 21.68,
 'r': 15.53,
 's': 16.5,
 't': 13.29,
 'u': 22.46,
 'v': 20.76,
 'w': 31.11,
 'x': 20.47,
 'y': 21.51,
 'z': 17.93,
 'ﬃ': 35.1}


# Font size, width scale, and optical bearing adjustments in page pixels.
TEXT_STYLES = {
    "body": (40, 1.03,
        {'a': 0.0, 's': 0.0, 'l': 0.0, 'i': 0.0, 'e': 0.5, 'n': 1.5, 'c': 0.5, 'y': 0.0, 'o': 0.0, 'r': 1.0, 'm': 0.5, 'p': 0.0, 'u': 1.0, 't': 0.5, 'd': 0.5, 'h': 1.0, 'v': -0.5, 'z': -0.5, 'f': -0.5, 'g': -0.5, 'b': 0.0, 'ﬃ': 0.0, '.': -0.5, 'T': 0.5, 'x': 0.5, ',': -0.5, 'w': 0.0},
        {'a': 0.5, 's': 0, 'l': -0.5, 'i': 0, 'e': 0.5, 'n': 0, 'c': 0.5, 'y': 0.5, 'o': 0, 'r': 0, 'm': 0, 'p': 0, 'u': 0, 't': 0, 'd': 0, 'h': 0, 'v': 0.5, 'z': 0, 'f': 0, 'g': 0.5, 'b': -0.5, 'ﬃ': 0, '.': 0, 'T': -0.5, 'x': 0.5, ',': 0, 'w': 0.5}),
    "decision": (27, 1.03,
        {'R': 0.0, 'o': 0.5, 'b': 0.0, 'u': 1.0, 's': 0.5, 't': 0.5, 'n': 0.0, 'e': 0.0, 'l': 0.0, 'w': 0.0, '?': -0.5, 'S': -1.0, 'a': 0.0, 'v': 0.5, 'c': 0.5, 'd': 1.0, 'i': 0.5},
        {'R': -0.5, 'o': 0, 'b': 0, 'u': 0, 's': 0, 't': 0, 'n': 0, 'e': 0, 'l': -0.5, 'w': 0, '?': -0.5, 'S': -0.5, 'a': 0, 'v': 0, 'c': 0, 'd': 0, 'i': 0}),
    "label": (35, 0.97,
        {'C': 0.0, 'h': 0.0, 'a': 0.5, 'n': 0.5, 'e': 0.0, 'l': 0.5, '-': -0.5, 'w': 0.5, 'i': 0.5, 's': 0.0, 'S': -0.5, 'c': 0.0, 'y': 0.0, 'A': -0.5, 'G': 0.5, 'E': 0.0, 't': 0.5, 'm': 1.5, 'o': 0.5, 'P': 0.0, 'r': 0.5, 'u': 0.5, 'd': 0.5, 'M': 0.5, 'H': -1.5, 'f': 0.0, 'g': 0.0},
        {'C': 0.5, 'h': 0, 'a': 0, 'n': 0.5, 'e': 0.5, 'l': 0, '-': 0.5, 'w': 0, 'i': 0.5, 's': 0, 'S': 0.5, 'c': 0, 'y': 0.5, 'A': 0.5, 'G': 0.5, 'E': 0.5, 't': 0, 'm': 0, 'o': 0, 'P': 0.5, 'r': 0, 'u': 0, 'd': 0, 'M': 0.5, 'H': 0.5, 'f': 0, 'g': 0.5}),
    "small": (27, 1,
        {'T': 0.0, 'e': 0.0, 'r': 0.5, 'm': 1.0, 'i': 0.0, 'n': 0.0, 'a': 0.5, 't': 0.5, 'x': 0.5, 'o': 0.5, 'F': 0.5, 'u': 1.0, 's': 0.0, 'l': 1.0, 'c': 0.5, 'I': 0.0, 'z': -0.5},
        {'T': 0.5, 'e': 0, 'r': -0.5, 'm': 0, 'i': 0, 'n': 0, 'a': -0.5, 't': 0, 'x': 0, 'o': 0, 'F': 0.5, 'u': 0, 's': 0, 'l': 0, 'c': 0, 'I': 0, 'z': 0}),
}

# Original typesetting origins relative to the label centre.
LABEL_ORIGINS = {
    "Robustness": [-79.85, -60.73, -43.27, -25.48, -7.69, 7.6, 17.83, 35.29, 52.09, 67.59],
    "too low?": [-56.15, -46.09, -28.62, -11.98, -4.56, 3.68, 20.84, 43.57],
    "Save as": [-51.63, -33.83, -17.06, -3.18, 12.7, 20.23, 37.04],
    "candidate?": [-75.53, -59.23, -42.42, -24.95, -7.15, 0.44, 18.25, 34.79, 44.85, 60.63],
    "Channel-wise": [-101.12, -81.34, -61.91, -44.09, -24.65, -5.21, 13.25, 21.83, 33.03, 59.4, 67.99, 82.49],
    "Saliency Analysis": [-125.83, -109.02, -91.23, -82.67, -74.12, -55.65, -36.21, -20.72, -3.65, 4.37, 25.79, 45.25, 63.06, 71.64, 88.09, 102.58, 111.16],
    "Channel-wise Gain": [-139.82, -120.04, -100.61, -82.79, -63.35, -43.91, -25.45, -16.87, -5.67, 20.7, 29.29, 43.79, 62.55, 70.47, 93.88, 111.67, 120.23],
    "Estimation": [-80.09, -61.96, -47.87, -35.35, -26.79, 2.56, 20.01, 32.52, 41.08, 60.52],
    "Pruned": [-54.36, -35.24, -22.38, -2.92, 16.53, 35.01],
    "Model": [-48.76, -17.12, 2.32, 21.76, 40.22],
    "Terminate": [-64.52, -51.84, -36.02, -25.14, 0.23, 7.49, 23.97, 38.86, 49.07],
    "next iteration": [-86.44, -69.96, -54.62, -40.67, -30.58, -22.88, -15.63, -5.42, 10.39, 20.62, 35.5, 46.03, 53.28, 70.09],
    "Hardware": [-73.68, -50.61, -32.81, -20.47, -1.01, 24.96, 42.76, 55.13],
    "Performance Model": [-149.43, -131.05, -112.6, -99.75, -89.32, -69.89, -57.05, -27.71, -9.89, 9.54, 25.02, 43.78, 51.77, 83.41, 102.85, 122.28, 140.74],
    "Performance": [-96.52, -78.14, -59.69, -46.84, -36.41, -16.98, -4.14, 25.2, 43.02, 62.45, 77.93],
    "Candidate": [-76.23, -56.45, -38.64, -19.2, 0.24, 8.83, 28.27, 45.71, 57.84],
    "Pruned Models": [-114.51, -95.39, -82.53, -63.07, -43.61, -25.14, -5.36, 2.5, 34.15, 53.58, 73.02, 91.48, 100.07],
    "Channel": [-61.51, -41.73, -22.3, -4.48, 14.96, 34.4, 52.86],
    "Pruning": [-58.22, -39.1, -26.24, -6.78, 12.67, 21.24, 40.7],
    "For user": [-52.73, -38.66, -21.85, -11.34, -3.72, 12.76, 25.29, 41.11],
    "to select": [-54.76, -44.52, -28.63, -20.45, -7.93, 7.88, 15.13, 30.94, 44.46],
    "Initialize": [-53.23, -45.32, -28.85, -21.6, -11.04, -3.79, 11.38, 18.63, 25.88, 37.68],
}

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def typeset(parent,value,origin,baseline,offsets,style):
    """Position editable text using measured advances and optical bearings."""
    size,scale,dx,dy=TEXT_STYLES[style]
    origins=" ".join(f"{(p+dx.get(c,0))/scale:.2f}" for c,p in zip(value,offsets))
    levels=" ".join(f"{dy.get(c,0):.2f}" for c in value)
    run=element(parent,"text",x=origins,y=levels,font_family=FONTS[style],font_size=size,
                transform=f"translate({origin} {baseline}) scale({scale} 1)")
    run.text=value


def label(parent, value, x, y, size, width, family="label", anchor="middle", bold=False):
    if value in LABEL_ORIGINS:
        typeset(parent,value,x,y,LABEL_ORIGINS[value],family)
        return
    t = element(parent,"text",x=x,y=y,font_family=FONTS[family],font_size=size,
                text_anchor=anchor, textLength=width,lengthAdjust="spacingAndGlyphs")
    if bold:
        t.set("font-weight","bold")
    t.text = value


def route(parent, name, points, arrow, dashed):
    g = element(parent,"g",id=name)
    shaft = list(points)
    if arrow:
        x,y=points[-1]
        dx,dy=x-points[-2][0],y-points[-2][1]
        dx,dy=dx/hypot(dx,dy),dy/hypot(dx,dy)
        bx,by=x-dx*LAYOUT["head_length"],y-dy*LAYOUT["head_length"]
        r=LAYOUT["head_width"]/2
        element(g,"polygon",points=f"{x},{y} {bx-dy*r},{by+dx*r} {bx+dy*r},{by-dx*r}")
        shaft[-1]=(bx,by)
    e=element(g,"polyline",points=" ".join(f"{x},{y}" for x,y in shaft),fill="none",
              stroke=PALETTE["ink"],stroke_width=LAYOUT["stroke"])
    if dashed:
        e.set("stroke-dasharray","10.6 7.9")


def node(parent, name, frame, radius, fill, lines):
    g=element(parent,"g",id=name)
    x,y,w,h=frame
    small=fill=="decision"
    element(g,"rect",x=x,y=y,width=w,height=h,rx=radius,fill=PALETTE[fill],
            stroke=PALETTE["navy" if small else "ink"],stroke_width=LAYOUT["stroke"])
    for text,baseline,width in lines:
        label(g,text,x+w/2,baseline,27 if small else 34,width,"decision" if small else "label")


def draw_user(parent):
    g=element(parent,"g",id="user")
    icon=element(g,"g",fill=PALETTE["paper"],stroke=PALETTE["ink"],stroke_width=3,
                 stroke_linejoin="round",stroke_linecap="round")
    # Hair, face, shoulders, and the laptop are separate editable silhouettes.
    for d in [
        "M330 792 V751 C329 735 341 724 354 725 Q361 724 363 729 Q367 726 374 734 Q380 741 380 752 V793 Z",
        "M342 774 V781 Q342 786 337 787 L325 792 Q313 797 312 806 L310 827 Q309 832 322 837 H389 Q401 833 400 827 L397 806 Q397 797 382 791 L373 787 Q367 786 367 781 V774 Z",
        "M336 753 Q336 750 339 750 H371 Q374 750 374 754 V759 C374 786 337 786 336 760 Z",
        "M336 787 Q355 795 374 787",
        "M324 841 V806 Q324 803 328 803 H381 Q386 803 386 807 V841 H396 Q397 847 392 847 H318 Q314 847 314 841 Z",
        "M345 818 L339 824 L345 830 M357 818 L352 831 M365 818 L371 824 L365 830"]:
        element(icon,"path",d=d)
    label(g,"User",355,892,38,81,bold=True)


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                   viewBox=f"0 0 {w} {h}")
    element(svg,"title").text="Hardware-guided structured pruning"
    element(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    p=element(svg,"g",id="paper-excerpt")
    for line,baseline,starts in PARAGRAPH:
        row=element(p,"g")
        for word,start in zip(line.split(),starts):
            x=0
            origins=[]
            for char in word:
                origins.append(x)
                x+=BODY_ADVANCE.get(char,20)
            typeset(row,word,start,baseline,origins,"body")
    links=element(svg,"g",id="connections")
    for spec in ROUTES:
        route(links,*spec)
    nodes=element(svg,"g",id="workflow")
    for spec in NODES:
        node(nodes,*spec)
    notes=element(svg,"g",id="annotations")
    for number,x,y in STEPS:
        g=element(notes,"g")
        element(g,"circle",cx=x,cy=y,r=16.5,fill="white",stroke=PALETTE["ink"],stroke_width=1.8)
        label(g,str(number),x,y+9,26,16,"note")
    for value,x,y,width in [("Initialize",326,412,107),("next iteration",613,663,173),
                             ("For user",513,747,105),("to select",512.5,784,111),
                             ("Terminate",1317,912,130)]:
        label(notes,value,x,y,26,width,"small")
    draw_user(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
