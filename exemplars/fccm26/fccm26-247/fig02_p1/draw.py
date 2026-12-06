"""Rebuild the FPnew and TransDot microarchitecture comparison in editable SVG."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "frame": "#f3f3f3",
    "bus": "#efefef", "reg": "#d9ead3", "io": "#b7b7b7",
    "classify": "#d9d9d9", "exp": "#cfe2f3", "multiply": "#9fc5e8",
    "align": "#fce5cd", "norm": "#f4cccc", "round": "#cccccc",
    "dot": "#d9d2e9", "control": "#4a86e8", "muted": "#666666",
}
FONTS = {"family": "Liberation Sans", "body": 17.6, "port": 19.5,
         "width": 15.6, "caption": 21.1}
LAYOUT = {"width": 1083, "height": 854, "outline": 2.65,
          "shared_frame": (657.8, 86.5, 1037.2, 705.3)}
# Outer frame, standard stage edges, register edges, arithmetic stage edges,
# and the three operand wire positions for each SIMD lane.
LANES = [
    ((23.73,260.33),(36.5,243.85),(35.5,244.94),(38.09,141.98,245.97),(72.2,135,198.65)),
    ((277.35,399.97),(283.5,390.74),(283.03,391.27),(284.5,338.03,391.79),(296.5,332.85,374.73)),
    ((417.09,475.73),(424.09,468.35),(423.86,468.5),(424.5,446.5,468.82),(428.7,446.56,464.67)),
    ((492.83,551.5),(500.91,545.24),(500.7,545.5),(501.27,523.5,545.5),(507.33,525.23,543.3)),
]
STAGES = [
    ("input-register","reg",173.66,199.03,"Pipe Regs",192.1),
    ("input","io",222.27,245.7,"Input Processing",239.1),
    ("classification","classify",268.93,313.5,"Input Classification &\nSpecial Cases Handling",286.0),
    ("arithmetic","multiply",336.84,381.5,"",0),
    ("align-add","align",404.76,426.07,"Align Shifter & |Adder",421.95),
    ("middle-register","reg",445.5,471,"Pipe Regs",463.1),
    ("normalize","norm",490.5,511.8,"Normalization",507.05),
    ("round","round",530.5,551.9,"Rounding",547.3),
    ("output","io",571.5,592.7,"Output Processing",588.1),
    ("output-register","reg",610,635.5,"Pipe Regs",628.1),
]

def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()})

def group(parent, name):
    return node(parent,"g",id=name)

def box(g,x,y,r,b,color,stroke="ink"):
    return node(g,"rect",x=x,y=y,width=r-x,height=b-y,fill=PALETTE[color],
                stroke=PALETTE[stroke],stroke_width=LAYOUT["outline"])

def label(g,x,y,s,size=None,bold=False):
    """The vertical bar switches to bold for an emphasized suffix."""
    t=node(g,"text",x=x,y=y,font_size=size or FONTS["body"],text_anchor="middle",
           font_weight="bold" if bold else "normal")
    t.text,sep,tail=s.partition("|")
    if sep:
        node(t,"tspan",font_weight="bold").text=tail

def line(g,x,y,r,b,width,color="ink"):
    node(g,"line",x1=x,y1=y,x2=r,y2=b,stroke=PALETTE[color],stroke_width=width)

def polygon(g,points,color,outline=False):
    attrs=dict(fill=PALETTE[color])
    if outline:
        attrs.update(stroke=PALETTE["ink"],stroke_width=LAYOUT["outline"])
    node(g,"polygon",points=" ".join(f"{x},{y}" for x,y in points),**attrs)

def arrow(g,x,y,end,large=False,color="ink"):
    h,w=(17.3,12.6) if large else (8.6,6.45)
    line(g,x,y,x,end-h+1,2.6 if large else 1.3,color)
    polygon(g,[(x-w/2,end-h),(x+w/2,end-h),(x,end)],color)

def slash(g,x,y,color="ink",half=4.3):
    line(g,x-half,y-half,x+half,y+half,1.3,color)

def register(g,x,y,r,b,notch,color="ink"):
    box(g,x,y,r,b,"reg",color)
    node(g,"polyline",points=f"{x},{y} {x+notch},{(y+b)/2-0.5} {x},{b}",
         fill="none",stroke=PALETTE[color],stroke_width=LAYOUT["outline"])

def ports(g,xs,y,end,control):
    for x,s in zip(xs,"ABC"):
        label(g,x,y,s,FONTS["port"])
        arrow(g,x,y+5,end,True)
        slash(g,x,y+21)
        label(g,x-17.5,y+23.7,"32",FONTS["width"])
    label(g,control+5.8,y,"Formats & Ops & Modes",FONTS["port"])
    arrow(g,control,y+8.5,end-1,False,"control")
    slash(g,control,y+21,"control")

def lane(parent,i,spec):
    frame,stage,reg,arithmetic,wires=spec
    g=group(parent,f"lane-{i}")
    offset=0 if i==0 else -0.14
    box(g,frame[0],[156.8,157.42,157.17,157.17][i],frame[1],644.45 if i else 644.13,"frame")
    center=[141.27,337.65,446.44,523.32][i]
    rows=[]
    for name,color,y,b,s,base in STAGES:
        d=offset-(1.3 if name=="output-register" and i>=2 else 0)
        rows.append((name,color,y+d,b+d,s,base+d))
    for j in range(len(rows)-1):
        arrow(g,center,rows[j][3],rows[j+1][2],i==0 and j==3)
    for name,color,y,b,s,base in rows:
        h=group(g,f"lane-{i}-{name}")
        if color=="reg":
            l,r=reg
            if name=="input-register" and i:
                l,r=[None,(283.32,392.09),(424,468.97),(500.86,545.79)][i]
            register(h,l,y,r,b,[10,13.8,12,12][i])
        elif name=="arithmetic":
            l,m,r=arithmetic
            box(h,l,y,m,b,"exp")
            box(h,m,y,r,b,color)
            if i==0:
                label(h,(l+m)/2,354,"Exponent")
                label(h,(l+m)/2,375,"Datapath")
            for j,word in enumerate([["24*24","Multiplier"],["11*11"],["4*","4"],["4*","4"]][i]):
                label(h,(m+r)/2,354+j*21,word)
        else:
            box(h,stage[0],y,stage[1],b,color)
        if i==0 and s:
            for j,word in enumerate(s.splitlines()):
                label(h,142.7 if color=="reg" else sum(stage)/2,base+21.2*j,word)
    bits=[32,16,8,8][i]
    for x,s in zip(wires,"ABC"):
        arrow(g,x,113.6,173.5,i<2)
        slash(g,x,128.8,half=4.2 if i<2 else 2.8)
        label(g,x-(17 if i<2 else 8.8),131.1,str(bits),FONTS["width"])
        label(g,x-(18.5 if i<2 and s=="B" else 16.5 if i<2 else 8),152.1,s,FONTS["port"])
    ctrl=[233.9,391.8,474.7,553.05][i]
    arrow(g,ctrl,113.5,173.5 if i<2 else 157.2,False,"control")
    slash(g,ctrl,131.7 if i==0 else 126.8,"control",4.3 if i==0 else 2.8)
    x=[136,336.1,445.25,531.2][i]
    arrow(g,x,644.5,681.8,i<2)
    slash(g,x,652,half=4.2 if i<2 else 3.5)
    label(g,x+([17,17,12.5,12][i]),[663.1,663.1,661.2,661.2][i],str(bits),FONTS["width"])
    label(g,[90,298.5,408.8,498.4][i],669.3,f"Lane {i}")

def output(g,x,y,b,mark_offset=0):
    arrow(g,x,y,b,True)
    slash(g,x,y+17.7+mark_offset)
    label(g,x-(18 if mark_offset else 16.6),y+19+mark_offset,"32",FONTS["width"])
    label(g,x,b+19.2,"Out",FONTS["port"])

def fpnew(root):
    g=group(root,"fpnew")
    ports(g,[138.55,201.3,264.96],35,85,395.77)
    for i,spec in enumerate(LANES):
        lane(g,i,spec)
    arrow(g,217.3,644.2,681.7,False,"control")
    bus_ends = [
        (84.94,112.5,27.8,552.6,21,559.5,"Vector Disassembly"),
        (681.63,709.13,21,552.6,27.8,545.8,"Vector Assembly"),
    ]
    for y,b,top_left,top_right,bottom_left,bottom_right,title in bus_ends:
        polygon(g,[(top_left,y),(top_right,y),(bottom_right,b),(bottom_left,b)],"bus",True)
        label(g,290.3,b-6.6,title,FONTS["port"])
    output(g,282.85,709.1,754)

def transdot(root):
    g=group(root,"transdot")
    box(g,*LAYOUT["shared_frame"],"frame")
    ports(g,[694.9,757.8,821.3],44,109.8,952.2)
    rows=[
        ("input-register","reg",674,109.77,1010,135.17,"Pipe Regs",128.1),
        ("input","io",674,157.77,1006.6,181.2,"Merged Input Processing",175.2),
        ("classify","classify",674.8,203.97,1007.5,259.77,"Merged Input Classification & Special\nCases Handling",228),
        ("exp-and-dot","exp",674,280.27,1006.6,328.5,"",0),
        ("mantissa","multiply",674.21,348.47,1006.82,431.03,"Multi-mode 24*24 Mantissa Multiplier",365.2),
        ("align-add","align",674.21,451,1006.82,472.34,"Merged Align Shifter & |Adder (76b)",468),
        ("middle-register","reg",672.28,491.83,1008.5,517.23,"Pipe Regs",510.2),
        ("normalize","norm",674.21,536.77,1006.82,558.07,"Merged Normalization",553.9),
        ("round","round",674.21,576.84,1006.82,598.13,"Rounding",594),
        ("output","io",674.21,617.66,1006.82,638.97,"Merged Output Processing",634.9),
        ("output-register","reg",672.28,656.23,1008.5,681.67,"Pipe Regs",674.3),
    ]
    for j,(name,color,l,y,r,b,s,base) in enumerate(rows):
        h=group(g,"shared-"+name)
        if j:
            for x in ([757.3,840.3,926.25] if j==4 else [842.1 if j==1 or j>=6 else 840.65]):
                arrow(h,x,rows[j-1][5],y)
        if color=="reg":
            register(h,l,y,r,b,16)
        elif name=="exp-and-dot":
            box(h,l,y,840.32,b,"exp")
            box(h,840.32,y,r,b,"dot")
            label(h,757.2,300.1,"Merged Exp")
            label(h,757.2,321.2,"Datapath")
            label(h,923.45,309.1,"FP4 DP2",14.3)
        else:
            box(h,l,y,r,b,color)
        if name=="mantissa":
            register(h,687.1,387.95,991.95,411.4,14.6,"muted")
            box(h,781.5,375.4,899.67,420.6,"dot")
            label(h,840.55,394.1,"Dot-product")
            label(h,840.55,415.2,"Shift & Add")
        for k,word in enumerate(s.splitlines()):
            text_offset = {"reg": 4.5, "align": 2.4}.get(color, 0)
            label(h,(l+r)/2+text_offset,base+21.2*k,word)
    output(g,842.1,681.7,755.3,mark_offset=25.5)
    
def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",{"xmlns":"http://www.w3.org/2000/svg","width":str(w),"height":str(h),
        "viewBox":f"0 0 {w} {h}","font-family":FONTS["family"],"stroke-linejoin":"round"})
    node(root,"title").text="FPnew FMA SIMD slice and TransDot microarchitecture"
    node(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    fpnew(root)
    transdot(root)
    g=group(root,"captions")
    for x,first,second in [(276.5,"(a) FPnew Merged Multi-format FMA SIMD Slice","(FP32, 2x FP16, 4x FP8)"),
                           (840.8,"(b) Proposed TransDot FMA + DPA SIMD","(FP32, 2x FP16, 4x FP8, 8x FP4)")]:
        label(g,x,804,first,FONTS["caption"],True)
        label(g,x,829.1,second,FONTS["caption"],True)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    main()
