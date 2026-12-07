"""Editable SVG reconstruction of Fig. 2 in PyTorchSim (MICRO 2025)."""
from pathlib import Path
from math import hypot
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", module="#f1f2f1",
               compute="#dceaf7", control="#155f82")
FONTS = dict(label="Lato", margin="Liberation Serif")
LAYOUT = dict(canvas=(1127, 524), stroke=2.42, frame=(21.45, 21.8, 981.8, 482.23),
              lanes=[(53.69, 200.59, "0"), (178.16, 200.42, "1"), (333.45, 199.72, "N-1")],
              banks=[0, 239.7], control=(53.5, 129.3, 447.75, 171.93),
              dma=(53.5, 426.75, 447.7, 474.16), vcix=(483.77, 28.09, 519.55, 474.1))

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()})

def group(parent, name):
    return element(parent,"g",id=name)

def box(parent, bounds, fill="module", radius=0):
    x,y,right,bottom=bounds
    return element(parent,"rect",x=x,y=y,width=right-x,height=bottom-y,rx=radius,
                   fill=PALETTE[fill],stroke=PALETTE["ink"],stroke_width=LAYOUT["stroke"])

def line(parent,x,y,u,v):
    element(parent,"line",x1=x,y1=y,x2=u,y2=v,stroke=PALETTE["ink"],stroke_width=2.4)

def arrow(parent,x,y,u,v,double=False):
    length=hypot(u-x,v-y)
    dx,dy=(u-x)/length,(v-y)/length
    line(parent,x+double*dx,y+double*dy,u-dx,v-dy)
    def head(a,b,i,j):
        p,q=a-9*i,b-9*j
        element(parent,"polygon",points=f"{a},{b} {p-4.85*j},{q+4.85*i} {p+4.85*j},{q-4.85*i}")
    head(u,v,dx,dy)
    if double:
        head(x,y,-dx,-dy)

def dots(parent,x,y,vertical=False,step=8.45):
    for i in range(3):
        element(parent,"circle",cx=x+(0 if vertical else i*step),
                cy=y+(i*step if vertical else 0),r=1.95)

# Each label has its own local text coordinates to allow optical fitting.
TEXT_FIT = {'NPU core': ('Inter', 0.0, 0.9295, 0.9815, [-80.38, -52.41, -29.82, -5.41, 5.44, 22.66, 45.49, 59.24]),
 'Scalar': ('Lato', 0.8, 0.9506, 1.0698, [-41.54, -23.99, -9.99, 5.68, 14.21, 29.87]),
 'unit': ('Lato', 0.3, 0.9635, 0.9983, [-26.43, -8.95, 8.15, 16.42]),
 'Inst.': ('Lato', 0.3, 0.9777, 1.0226, [-28.17, -19.49, -2.98, 9.63, 20.9]),
 'buffer': ('Lato', 0.3, 0.9611, 1.0448, [-40.6, -22.75, -5.97, 4.43, 14.34, 30.15]),
 'Control': ('DejaVu Sans', -0.4, 0.8933, 0.9607, [-53.83, -34.64, -15.65, 3.14, 14.57, 26.93, 45.92]),
 'Vector units': ('Lato', -0.3, 0.9982, 1.0179, [-72.46, -56.27, -41.41, -28.88, -19.37, -4.0, 7.01, 13.19, 29.05, 43.41, 51.26, 61.11]),
 '0': ('Liberation Sans', -0.4, 1.0259, 1.0505, [-6.65]),
 '1': ('Liberation Sans', -0.2, 1.0356, 1.0818, [-6.49]),
 'N-1': ('Liberation Sans', 1.0, 0.9737, 1.1068, [-19.67, -1.68, 9.26]),
 'VFU': ('DejaVu Sans', 0.4, 1.0226, 1.0395, [-26.77, -8.73, 6.27]),
 'VRF': ('Lato', 0.1, 0.9515, 1.0413, [-26.48, -6.91, 10.95]),
 'Spad': ('Lato', 0.0, 1.0378, 1.079, [-25.91, -13.26, 0.1, 11.5]),
 'mem.': ('DejaVu Sans', -0.7, 0.9225, 0.9114, [-32.57, -11.14, 3.2, 25.64]),
 'DMA interface': ('Lato',
                   -0.7,
                   1.0049,
                   1.0185,
                   [-85.42, -66.52, -43.29, -22.91, -18.75, -12.28, 1.99, 12.43, 26.53, 35.82, 44.44, 58.21, 70.15]),
 'Serializer': ('Lato', -0.3, 1.0343, 1.0435, [-52.75, -38.42, -24.75, -14.58, -8.28, 5.22, 11.53, 17.03, 28.3, 41.97]),
 '(input)': ('Lato', -1.0, 1.0093, 0.9574, [-38.52, -30.76, -23.33, -8.47, 6.56, 20.6, 31.17]),
 '(weight)': ('Lato', -1.1, 0.9974, 0.9512, [-47.99, -40.14, -18.75, -5.04, 1.64, 15.51, 29.88, 40.57]),
 'Deserializer': ('Inter', 0.0, 0.8804, 1.025, [-76.45, -56.14, -41.54, -27.75, -11.54, 0.32, 7.63, 23.67, 30.98, 36.66, 50.63, 66.83]),
 '(output)': ('Lato', -0.9, 1.0059, 0.9169, [-47.29, -39.17, -23.93, -9.84, 0.75, 15.83, 29.92, 40.52]),
 'Dataflow unit': ('Lato',
                   -0.6,
                   0.9564,
                   1.0185,
                   [-83.26, -63.99, -50.06, -39.94, -26.01, -16.89, -9.78, 5.52, 28.22, 34.51, 51.07, 66.21, 73.32]),
 '(e.g., Systolic': ('Lato',
                     -0.3,
                     0.983,
                     0.9817,
                     [-76.86, -68.55, -52.61, -45.84, -31.24, -24.12, -21.94, -11.41, 2.48, 16.05, 26.56, 37.25, 52.69, 59.3, 64.72]),
 'array)': ('Inter', 0.4, 0.9531, 0.999, [-36.04, -21.31, -10.81, -1.42, 12.55, 27.79])}

def label(parent,word,x,y,size=26,bold=False,italic=False):
    family,b,sx,sy,positions=TEXT_FIT.get(word,(FONTS["label"],0,1,1,[]))
    node=element(parent,"text",transform=f"translate({x} {y+b}) scale({sx} {sy})",
                 text_anchor="start" if positions else "middle",font_family=family,font_size=size,
                 font_weight="bold" if bold else "normal",font_style="italic" if italic else "normal")
    if positions:
        node.set("x"," ".join(map(str,positions)))
    node.text=word

def vector_unit(parent,x,y,index):
    g=group(parent,"vector-unit-"+index)
    box(g,(x,y,x+114.2,y+214.1),"compute",7.2)
    label(g,index,x+(26 if index=="N-1" else 13),y+25.4,25,italic=True)
    for top,btm,word,baseline in [(32.37,62.18,"VFU",58.3),(89.03,121.76,"VRF",116.5),
                                   (149.42,198.72,"Spad",169.8)]:
        box(g,(x+11.48,y+top,x+105.55,y+btm))
        label(g,word,x+58.4,y+baseline,23 if word=="Spad" else 28)
    label(g,"mem.",x+58.4,y+193,23)
    for top,bottom in [(62.18,89.03),(121.76,149.42)]:
        for offset in [23.7,36,93.2]:
            arrow(g,x+offset,y+top,x+offset,y+bottom,True)
        dots(g,x+55.8,y+(top+bottom)/2+1.4)
    arrow(g,x+58.4,y+198.8,x+58.4,427,True)

def dataflow_bank(parent,offset,index):
    g=group(parent,f"dataflow-bank-{index}")
    for name,role,x,y in [("Serializer","input",547.35,29.17),("Serializer","weight",547.35,98.1),
                          ("Deserializer","output",548.17,170.25)]:
        y+=offset
        box(g,(x,y,x+156.61,y+62.5))
        label(g,name,x+78.4,y+24)
        label(g,"("+role+")",x+78.4,y+58.2)
        mid=y+31.2
        if role=="output":
            arrow(g,730.8,mid,x+156.61,mid)
            return_y = mid + (4.7 if index else 0)
            arrow(g,x,return_y,520.4,return_y)
        else:
            arrow(g,519.6,mid-(9.4 if index else 0),x,mid-(9.4 if index else 0))
            arrow(g,x+156.61,mid,730.8,mid)
    box(g,(730.83,29.2+offset,963.63,230.27+offset),"compute",13.5)
    for word,y in [("Dataflow unit",105),("(e.g., Systolic",139.1),("array)",173.7)]:
        label(g,word,847.4,y+offset)

def draw():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    element(root,"title").text="NPU core microarchitecture model"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    box(root,LAYOUT["frame"],"paper")
    control=group(root,"control-signals")
    for d in ["M54 150 C41 156 30.5 222 30.5 300.5 S41 445 54 451","M250 173 C242 189 212 198 168 197.7 Q131 198 111 200",
              "M250 173 C245 185 234 189 235 200","M250 173 C287 197 349 175 392 199",
              "M250 129 C251 118 265 124 272 112"]:
        element(control,"path",d=d,fill="none",stroke=PALETTE["control"],stroke_width=3.7,stroke_dasharray="14.3 10.8")
    g=group(root,"core-control")
    label(g,"NPU core",111.7,81,35,bold=True)
    for x,words in [(216.35,("Scalar","unit")),(339.6,("Inst.","buffer"))]:
        box(g,(x,29.17,x+108.95,112.55))
        for s,y in zip(words,(62,101)):
            label(g,s,x+54.4,y,29)
    arrow(g,394.1,112.7,394.1,128.8)
    box(g,LAYOUT["control"])
    label(g,"Control",250.6,161.3,30)
    g=group(root,"register-bus")
    for x,y in [(159.3,293.1),(283.7,299.8),(438.9,313.3)]:
        arrow(g,x,y,483.5,y,True)
    dots(g,462.5,299.8,True,4.6)
    g=group(root,"vector-array")
    label(g,"Vector units",119.5,194.1,25,bold=True)
    for params in LAYOUT["lanes"]:
        vector_unit(g,*params)
    # Reverse arrowheads are visible where each register meets its return bus.
    for x,y in [(159.3,293.1),(283.7,299.8),(438.9,313.3)]:
        arrow(g,x+10,y,x,y)
    dots(g,304,346.0)
    box(g,LAYOUT["dma"])
    label(g,"DMA interface",250.5,460.1)
    box(root,LAYOUT["vcix"])
    rot=element(root,"g",transform="translate(501.8 251) rotate(-90)")
    label(rot,"VCIX",0,9.4)
    for i,offset in enumerate(LAYOUT["banks"]):
        dataflow_bank(root,offset,i)
    dots(root,626,244.8,True,8.1)
    dots(root,847.5,240.4,True,8.5)
    # At the crop boundary the original shows fragments of adjacent page text.
    clip=element(element(root,"defs"),"clipPath",id="page-crop")
    element(clip,"rect",x=1098,y=430,width=9,height=80)
    margin=element(root,"g",id="page-remnants",clip_path="url(#page-crop)")
    for s,x,y in [("a",1102,453),("1",1099,504)]:
        element(margin,"text",x=x,y=y,font_family=FONTS["margin"],font_size=31).text=s
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    draw()
