"""Editable vector reconstruction of the ExSpike architecture overview."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#ffffff", "ink": "#000000", "sparse": "#fff1cc",
    "epe": "#fbebdd", "attention": "#edeaf1", "eafc": "#f1dcda",
    "unit": "#fad6ba", "logic": "#bebfbe", "mux": "#d7d7d7",
    "config": "#ff0000", "event": "#00afef", "weight": "#00af50",
}
FONTS = {"serif": "Nimbus Roman", "body": 26.7, "detail": 21}
LAYOUT = {
    "canvas": (1068, 1053), "frame": (21.35, 21.26, 1025.65, 1010.61),
    "sparse": (78.12, 148.13, 437.17, 137.87),
    "epe": (81.69, 308.87, 426.08, 605.06), "attention": (551.12, 306.94, 443.05, 282.59),
    "eafc": (553.89, 673.64, 443.05, 234.76),
}
MEMORIES = [
    ("neuron", 104.71, 69.33, 181.0, 64.07, "Neuron SRAM", "(294KB)"),
    ("spike", 326.47, 69.33, 151.82, 64.07, "Spike SRAM", "(64KB)"),
    ("residual", 519.07, 66.94, 256.43, 66.46, "Residual Spike SRAM", "(64KB)"),
    ("weight", 816.29, 66.94, 181.0, 64.06, "Weight SRAM", "(294KB)"),
]
FLOW_LEGEND = [
    ("config", 184.3, ["Configuration Flow"]),
    ("event", 435.1, ["Event Forwarding Flow"]),
    ("weight", 712.1, ["Weight and Membrane", "Potential Flow"]),
]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def box(p, x, y, w, h, fill="white", r=0, sw=2, **attrs):
    return node(p, "rect", x=x, y=y, width=w, height=h, rx=r,
                fill=PALETTE[fill], stroke=PALETTE["ink"], stroke_width=sw, **attrs)


def label(p, x, y, content, size=None, style="", **attrs):
    t = node(p, "text", x=x, y=y, text_anchor="middle", font_family=FONTS["serif"],
             font_size=size or FONTS["body"], font_weight="bold" if "b" in style else "normal",
             font_style="italic" if "i" in style else "normal", **attrs)
    t.text = content
    return t


def lines(p, x, y, strings, style="", gap=32):
    for i, content in enumerate(strings):
        label(p, x, y + i * gap, content, style=style)


def points(coords):
    return " ".join(f"{x:g},{y:g}" for x, y in coords)


def polygon(p, coords, fill, sw=1.6):
    return node(p, "polygon", points=points(coords), fill=PALETTE[fill],
                stroke=PALETTE["ink"] if sw else "none", stroke_width=sw)


def wire(p, coords, color="ink", head=0, sw=1.7):
    """Route a polyline to its tip, with a concave four-point arrowhead."""
    path = list(coords)
    if head:
        x, y = path[-1]
        dx, dy = x-path[-2][0], y-path[-2][1]
        length = math.hypot(dx, dy)
        ux, uy = dx/length, dy/length
        def local(back, side):
            return x-back*ux-side*uy, y-back*uy+side*ux
        path[-1] = local(head*.78, 0)
        polygon(p, [(x,y), local(head,head*.5), path[-1], local(head,-head*.5)], color, 0)
    node(p, "polyline", points=points(path), fill="none", stroke=PALETTE[color], stroke_width=sw)


def disk(p,x,y,r,fill,ry=None,sw=2):
    node(p,"ellipse",cx=x,cy=y,rx=r,ry=ry or r,fill=PALETTE[fill],stroke="#000000",stroke_width=sw)


def storage_and_sparse(root):
    p=group(root,"memory-bank")
    box(p,315.56, 28.85, 475.03, 110.82,r=15)
    label(p,512,56,"Spike Buffer",style="bi")
    for name,x,y,w,h,title,capacity in MEMORIES:
        g=group(p,name+"-sram")
        box(g,x,y,w,h)
        baseline = y + (25.75 if name == "residual" else 24.7)
        lines(g,x+w/2+.7,baseline,[title,capacity],"i")
    p=group(root,"sparse-core")
    box(p,*LAYOUT["sparse"],"sparse",15)
    lines(p,142.3,172.05,["Sparse","Core"],"bi")
    polygon(p,[(315.5,148.5),(315.5,221.1),(300.6,202.7),(300.6,166.1)],"mux")
    box(p,119.29, 211.33, 151.83, 64.87)
    box(p,359.77, 211.33, 151.93, 64.87)
    lines(p,195.7,236.0,["Fast Event","Filter"])
    lines(p,436,236.0,["AER","FIFO"])


def epe_core(root):
    p=group(root,"epe-core")
    box(p,*LAYOUT["epe"],"epe",15)
    for x,y,caption,tx,ty in [(136.3,333.4,"EPE Cluster 31",391.5,361),
                              (115.6,367.2,"...",434.5,380),(93,389.9,"EPE Cluster 0",359.6,414.3)]:
        box(p,x,y,343.2,475.07)
        label(p,tx,ty,caption)
    g=group(p,"wpe-array")
    box(g,105.13, 419.15, 314.22, 152.18)
    for x,y in [(127.6,435.9),(226.2,435.9),(127.6,494)]:
        box(g,x,y,75.72,38.53,"unit")
        label(g,x+37.9,y+28.3,"WPE")
    polygon(g,[(105.3,559.8),(338.5,419.2),(419.3,419.2),(419.3,571.3),(105.3,571.3)],"white",2)
    lines(g,289.2,505.9,["WPE Block","(3×3)"])
    wire(p,[(262.3,571.3),(262.3,587.1)],head=11)
    box(p,195.06, 586.93, 134.59, 38.94)
    wire(p,[(195,606.4),(329.6,606.4)],sw=2)
    lines(p,369.25,599.95,["Elastic","FIFO"])
    g=group(p,"membrane-processing")
    box(g,108.12, 645.93, 314.06, 91.87)
    box(g,108.12, 756.46, 314.06, 91.87)
    label(g,394.5,674.1,"MPE")
    label(g,397.1,787.1,"FPE")
    label(g,138.5,781.2,"Bias")
    for x,y,rx,ry in [(216.2,680.1,267.8,662.5),(177.8,790.7,229.5,772.9)]:
        disk(g,x,y,18.6,"logic",sw=1.6)
        wire(g,[(x-18.6,y),(x+18.6,y)])
        wire(g,[(x,y-18.6),(x,y+18.6)])
        box(g,rx,ry,50.72,59,"logic",sw=1.6)
        wire(g,[(rx,ry+36.5),(rx+6.9,ry+43.4),(rx,ry+50)])
        label(g,rx+17.5,ry+24.9,"D",21)
        label(g,rx+42.7,ry+24.9,"Q",21)
        wire(g,[(x+18.6,y),(rx,y-.6)],head=11)
    wire(g,[(262.3,625.9),(262.3,655),(155.1,655),(155.1,680.2),(197.6,679.9)],head=11)
    wire(g,[(116.4,790.7),(159.3,790.2)],head=11)
    wire(g,[(280.1,790),(313.9,790)],head=11)
    disk(g,338,789.7,24.1,"logic",18.4,1.6)
    wire(g,[(329.8,777.8),(352.7,785.7),(329.8,793.2)],sw=1.4)
    wire(g,[(329.8,800.8),(352.7,793.2)],sw=1.4)
    label(p,286.15,899.85,"EPE Core (OPT2)",style="bi")


def spike_word(p,x,y):
    for dx,dy in [(10.4,-13),(0,0)]:
        g=node(p,"g",transform=f"translate({x+dx} {y+dy})")
        box(g,0,0,185.2,25.1,sw=1.6)
        for a in [25.1,50.3,75.5,100.8,126,160.5]:
            wire(g,[(a,0),(a,25.1)])
        for a,s in [(41.7,"1"),(66.5,"0"),(91.4,"1"),(143.5,"· · ·")]:
            label(g,a,20.1,s,20.9)


def attention(root):
    p=group(root,"attention-core")
    box(p,*LAYOUT["attention"],"attention",15)
    for s,x,y in [("Q",579.7,364.8),("K",575.2,442),("V",575.2,523.1)]:
        label(p,632.8,y-(24.4 if s!="K" else 18.1),s+" Spikes",style="i")
        spike_word(p,x,y)
    for x,y in [(905.1,400.9),(833.1,475.2)]:
        box(p,x,y,66.06,33.63,"logic")
        label(p,x+34,y+26.3,"&")
    for path in [[(785.9,372.4),(938.2,372.4),(938.2,400.9)],
                 [(789.8,452.2),(865.9,452.2),(865.9,475.2)],
                 [(789.8,531.9),(865.9,531.9),(865.9,509)],
                 [(899.1,491.8),(924.5,491.8)],[(943,474.3),(943,434.6)]]:
        wire(p,path,head=11)
    disk(p,943.6,493.5,18.7,"white")
    label(p,943.5,505.7,"∑",36)
    label(p,770.5,581,"Attention Core",style="bi")


def eafc(root):
    p=group(root,"eafc-core")
    box(p,*LAYOUT["eafc"],"eafc",15)
    for x,y,w,h,txt in [(560.94, 693.87, 127.83, 66.46,["FC","Controller"]),
                         (561.94, 796.57, 127.83, 60.16,["FC Weight","Memory"])]:
        box(p,x,y,w,h)
        lines(p,x+w/2+.85,y+(25.95 if txt[0]=="FC" else 23.6),txt)
    box(p,715.18, 696.13, 275.23, 162.4)
    for i,x in enumerate([722.6,803.3,888.6]):
        g=group(p,f"event-{i}")
        box(g,x,711.8,55.3,108.3,**({"stroke_dasharray":"2.8 2.8"} if i else {}))
        for yy in [730.6,755.1,779.3,803.8]:
            wire(g,[(x+18.1,767.2),(x+35.5,yy)],sw=2)
            disk(g,x+42.6,yy,8.1,"unit")
        disk(g,x+10.1,767.3,8.2,"eafc")
        label(g,x+[31.6,30.1,27.85][i],854.25,"Event "+str(i),21.6)
    for path in [[(688.8,726.5),(715.1,726.5)],[(624.7,760.4),(624.7,796.5)],
                 [(689.7,832.1),(715.2,832.1)],[(722.2,832.1),(979.2,832.1)]]:
        wire(p,path,head=11)
    label(p,776.35,894.85,"EAFC Core (OPT3)",style="bi")


def connections(root):
    p=group(root,"configuration-and-event-routing")
    box(p,623.65, 184.33, 151.82, 91.87)
    lines(p,700.5,223,["Fetcher and","Decoder"])
    box(p,816.29, 184.33, 177.94, 91.87)
    lines(p,906.2,206.8,["Instruction","SRAM","(1KB)"],"i")
    for c,path in [
        ("config",[(776,228.6),(816,228.6)]),("config",[(806,228.6),(775.6,228.6)]),
        ("config",[(647.4,276.3),(647.4,292),(477.8,292),(477.8,309)]),
        ("config",[(692.6,276.3),(692.6,305.3)]),
        ("config",[(526.6,292),(526.6,722.9),(553.9,722.9)]),
        ("event",[(402.2,133.4),(402.2,166),(315.6,166)]),
        ("event",[(590.8,133.4),(590.8,195.1),(315.6,195.1)]),
        ("event",[(300.6,184.6),(194.8,184.6),(194.8,211.4)]),
        ("event",[(271.2,243.8),(359.9,243.8)]),
        ("event",[(439.9,276.3),(439.9,309)]),
        ("event",[(507.9,454.9),(551.1,454.9)]),
        ("event",[(511.7,243.8),(534.1,243.8),(534.1,605.8),(637.8,605.8),(637.8,624.6)]),
        ("event",[(700.8,605.8),(673.5,605.8),(673.5,624.6)]),
        ("event",[(653,639.6),(653,673.7)]),
        ("weight",[(997.3,100.3),(1012.2,100.3),(1012.2,651),(507.9,651)]),
        ("weight",[(104.7,100.3),(51.6,100.3),(51.6,829),(177.8,829),(177.8,809.3)]),
        ("weight",[(51.6,349.4),(136.3,349.4)]),("weight",[(51.6,379.5),(115.6,379.5)]),
        ("weight",[(51.6,719.1),(216.2,719.1),(216.2,698.7)])]:
        wire(p,path,c,18 if path[-1]==(507.9,651) else (11 if c=="weight" else 13.6))
    polygon(p,[(605.8,624.6),(700.2,624.6),(676.4,639.6),(629.4,639.6)],"mux")
    label(p,761.4,618.0,"No Events",style="i")
    label(p,1021,322.8,"OPT1",style="bi",transform="rotate(90 1021 322.8)")


def main():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}",attrib={"stroke-linejoin":"round"})
    node(root,"title").text="ExSpike overall architecture"
    box(root,0,0,w,h,sw=0)
    box(root,*LAYOUT["frame"],r=15)
    storage_and_sparse(root)
    epe_core(root)
    attention(root)
    eafc(root)
    connections(root)
    p=group(root,"flow-legend")
    for c,x,txt in FLOW_LEGEND:
        wire(p,[(x,933.9),(x+210.6,933.9)],c,13.6)
        lines(p,x+(114.5 if c=="weight" else 111.2),969.0,txt,gap=30.8)
    label(p,534.25,1020.0,"ExSpike",32,style="bi")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
