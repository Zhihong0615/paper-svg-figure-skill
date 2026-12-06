"""Draw the TeLLMe system architecture at its original page-crop scale."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "pl": "#fffee9", "pl_edge": "#36383c",
    "ps": "#e3dbff", "stage": "#e1d5e7", "stage_edge": "#9573a6",
    "reg": "#d9e7fb", "reg_edge": "#6b8ebe", "port": "#d5e7d4",
    "port_edge": "#81b366", "buf": "#fff1cc", "buf_edge": "#d5b556",
    "data": "#f7cdcc", "data_edge": "#b8534f", "control": "#ffe6cc",
    "control_edge": "#d69a00", "saxi": "#f0a209", "saxi_edge": "#bd6f00",
    "ddr": "#c2c2c2",
}
FONTS = {"label": "Liberation Sans", "running_head": "Liberation Serif"}
LAYOUT = {"canvas": (1058, 758), "ps": (37.5, 151.9, 139.9, 619.6),
          "pl": (155.6, 151.1, 1031.2, 619.6), "controller": (161.9,407.7,907,429.5),
          "hp_x": [392,534.3,676.8,832.5], "port_width": 65.8, "stroke": 2.15}

# Stage boundaries, followed by the label lines and their typographic baselines.
ENGINES = [
    ("RPA",161.9,286.1,216,[261.5,290.7,354.6,383.8],
     [("Write Stream",282),("Reversed|Fuse QKV|Attention",307),("Read Stream",375)]),
    ("DA",329.9,454.1,217,[246.9,276.1,306.1,350.9,380.2],
     [("Write Stream",267),("Compute SV",297),("Compute QK|& Softmax",323),("Read Stream",371)]),
    ("RMS-MAX",483.2,607.4,168,[201.2,230.4,260.4,306.1,350.9,380.2],
     [("Write Stream",222),("Find Row Max",251),("RMS Denom",289),("RMS Accum",333),("Read Stream",371)]),
    ("TLMM-FUSE",702.6,826.7,168,[181.2,210.4,263.4,292.6,321.8,350.9,380.2],
     [("Write Stream",201),("Elementwise|Operation",232),("Dequant",284),
      ("TLMM",313),("Quant",342),("Read Stream",371)]),
]
BANKS = [
    (329.9,454.1,"weight0",389.2,"tmp_d","tmp_a"),
    (470.1,598.6,"weight1",525.5,"tmp_b","K cache"),
    (614.7,738.9,"tmp_c",None,None,None),
    (768.1,896.7,"weight1",823.7,"tmp_b","K cache"),
]


def elem(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name):
    return elem(parent, "g", id=name)


def box(parent,x,y,right,bottom,fill,edge=None,radius=0):
    return elem(parent,"rect",x=x,y=y,width=right-x,height=bottom-y,rx=radius,
                fill=PALETTE[fill],stroke=PALETTE[edge or fill+"_edge"],
                stroke_width=LAYOUT["stroke"])


def label(parent,x,y,content,size=17.55,anchor="middle",**attrs):
    for i,line in enumerate(content.split("|")):
        elem(parent,"text",x=x,y=y+21.2*i,font_size=size,text_anchor=anchor,**attrs).text=line


def wire(parent,points,start=False,end=True):
    attrs = {}
    if start:
        attrs["marker_start"]="url(#head)"
    if end:
        attrs["marker_end"]="url(#head)"
    elem(parent,"polyline",points=" ".join(f"{x},{y}" for x,y in points),
         fill="none",stroke=PALETTE["ink"],stroke_width=2.15,**attrs)


def cell(parent,x,y,r,b,fill,content,baseline):
    box(parent,x,y,r,b,fill)
    label(parent,(x+r)/2-.48,baseline,content)


def draw_engines(pl):
    title_offsets = {"RPA":-2,"DA":-2,"RMS-MAX":7,"TLMM-FUSE":-3}
    for name,x,r,title_y,edges,rows in ENGINES:
        g=group(pl,name)
        label(g,(x+r)/2+title_offsets[name],title_y,name)
        for y,b,(content,baseline) in zip(edges,edges[1:],rows):
            cell(g,x,y,r,b,"stage",content,baseline)
    g=group(pl,"channel-wise-max")
    box(g,622.4,266.9,673.6,357,"buf")
    rotated=elem(g,"g",transform="translate(648 312) rotate(90)")
    for y,s in [(-14,"Channel-"),(5,"wise max"),(24,"buf")]:
        label(rotated,0,y,s,15.8)
    g=group(pl,"weight-management")
    cell(g,928.8,254,1016.5,321.9,"buf","Weight|URAM|Buf",272)
    label(g,926.5,347,"WBMU")
    cell(g,928.8,354,1016.5,398,"stage","WBMU|Acess",371)
    cell(g,928.8,398,1016.5,442.2,"stage","WBMU|Load",414)
    label(g,959,476,"DDR Address|Port")


def draw_banks(pl):
    for i,(x,r,name,split,left,right) in enumerate(BANKS):
        g=group(pl,f"axi-buffer-{i}")
        cell(g,x,429.4,r,473.4,"data",name,457)
        base=473.4
        if split is not None:
            cell(g,x,base,split,517.1,"data",left,501)
            cell(g,split,base,r,517.1,"data",right,501)
            base=517.1
        cell(g,x,base,r,base+22,"buf",f"MAXI Buf{i}",base+16.7)


def draw_interfaces(root):
    g=group(root,"memory-interfaces")
    for i,x in enumerate(LAYOUT["hp_x"]):
        half=LAYOUT["port_width"]/2
        cell(g,x-half,575.6,x+half,619.6,"port","MAXI",603)
        cell(g,x-half,619.6,x+half,663.4,"port",f"HP {i}",647)
    for x in (392,600.6,832.5):
        cell(g,x-32.9,692.6,x+32.9,714.4,"port","QoS",709)
    label(g,873.2,603,"MAXI Bundle",anchor="start")
    cell(g,234.8,502.7,300.6,546.3,"reg","Config|REG",520)
    cell(g,234.8,575.6,300.6,619.6,"saxi","SAXI",603)


def build():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}",attrib={"font-family":FONTS["label"],"font-weight":"bold"})
    defs=elem(root,"defs")
    marker=elem(defs,"marker",id="head",viewBox="0 0 12 12",refX=12,refY=6,
                markerWidth=12,markerHeight=12,markerUnits="userSpaceOnUse",orient="auto-start-reverse")
    elem(marker,"path",d="M0 0 L12 6 L0 12 L3.2 6 Z")
    clip=elem(defs,"clipPath",id="page-crop")
    elem(clip,"rect",x=20,y=0,width=1038,height=113)
    elem(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    head=elem(root,"g",id="page-header",font_family=FONTS["running_head"],font_weight="normal",clip_path="url(#page-crop)")
    for word,x,stretch in [("e-",15.2,.99),("Lookup",39.4,.97),("Matmul",135.1,.94),
                           ("on",238.4,1.04),("Edge",275.1,.96),("FPGAs",343.2,.94)]:
        run=elem(head,"g",transform=f"translate({x} 0) scale({stretch} 1)")
        label(run,0,89,word,28.6,"start",letter_spacing=.45)
    elem(head,"rect",x=275.1,y=94.2,width=15.4,height=1.85)
    for y in (23.3,56.3):
        label(head,1036,y,",",23)
    ps=group(root,"zynq-processing-system")
    box(ps,*LAYOUT["ps"],"ps","ink",15.5)
    label(ps,87,189,"Zynq",26.4)
    label(ps,85,220,"PS",26.4)
    for y,content in [(252.4,"Pre-|processing"),(385.6,"Post-|procssing"),(509.9,"Post-|procssing")]:
        cell(ps,40.7,y,136.6,y+43.8,"reg",content,y+17.5)
    cell(ps,55.8,575.6,121.6,619.6,"port","MAXI",603)
    pl=group(root,"programmable-logic")
    box(pl,*LAYOUT["pl"],"pl","pl_edge",33)
    label(pl,169,181,"Programmable Logic(PL)",25.6,"start")
    ddr=group(root,"ddr-controller")
    box(ddr,37.5,692.6,1031.2,736.5,"ddr","ink",6.7)
    label(ddr,55.8,721,"DDR Memory Controller",20.46,"start")
    g=group(pl,"signal-routes")
    for x,r,y,top in [(223.9,292.2,246.9,261.5),(392,461.4,232.3,246.9),
                       (545.3,617.9,181.2,201.2),(764.7,848.1,173.7,181.2)]:
        wire(g,[(x,top),(x,y),(r,y),(r,407)])
        wire(g,[(x,407.7),(x,383.8 if x==223.9 else 380.2)])
    wire(g,[(607.4,245.5),(648.1,245.5),(648.1,266.9)])
    wire(g,[(673.6,312),(688.4,312),(688.4,277.9),(702.6,277.9)])
    wire(g,[(688.4,312),(688.4,336.4),(702.6,336.4)])
    wire(g,[(928.8,376.2),(877.6,376.2),(877.6,307.1),(826.7,307.1)])
    wire(g,[(972.7,322),(972.7,354)],True)
    wire(g,[(907,418.7),(928.8,418.7)])
    for x,top in zip(LAYOUT["hp_x"],[539.1,539.1,495.4,539.1]):
        wire(g,[(x,top),(x,575.6)],True)
    for x in (392,832.5):
        wire(g,[(x,663.4),(x,692.6)],True)
    wire(g,[(534.3,663.4),(534.3,678),(676.8,678),(676.8,663.4)],True)
    wire(g,[(600.6,678),(600.6,692.6)])
    wire(g,[(267.7,502.7),(267.7,429.5)])
    wire(g,[(267.7,575.6),(267.7,546.3)])
    wire(g,[(91.5,620),(91.5,648.7),(267.7,648.7),(267.7,619.6)])
    draw_engines(pl)
    draw_banks(pl)
    controller=group(pl,"top-level-control")
    box(controller,*LAYOUT["controller"],"control",radius=3.5)
    label(controller,533.9,424,"Top level controller logic")
    draw_interfaces(root)
    return root


if __name__ == "__main__":
    figure=build()
    ET.indent(figure)
    ET.ElementTree(figure).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)
