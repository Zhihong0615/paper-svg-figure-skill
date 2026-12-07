"""Generate the editable CENT CXL device diagram using only the standard library."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "edge": "#172B51", "buffer": "#9DC3E6",
    "compute": "#FBE5D6", "inter": "#000000", "intra": "#2E74B6",
    "control": "#ED7D31",
}
FONTS = {"family": "Nimbus Roman", "size": 31.25}
LAYOUT = {
    "canvas": (1040, 548), "frame": (21.7, 21.56, 1018.42, 525.9),
    "outline": 2.6, "data_width": 3.9, "control_width": 3.25,
    "tip": (10.45, 10.45), "dash": "9.73 3.24", "count": 16,
}
# Each block has corner coordinates, a fill role, and (center x, baseline, text) rows.
BLOCKS = {
    "cxl-port": ((46,38.56,148.39,299.17), "paper",
                 [(97.9,162.1,"CXL"),(97.3,199.1,"Port")]),
    "communication-controller": ((220.18,38.56,761.73,93.37), "paper",
                 [(491.7,77.1,"Inter-device Communication Controller")]),
    "instruction-buffer": ((182.82,117.65,389.18,224.55), "buffer",
                 [(285.7,163,"Instruction"),(286.2,201.1,"Buffer (2MB)")]),
    "program-counter": ((419.18,116,494.94,163.5), "paper", [(456.7,151.1,"PC")]),
    "decoder": ((520.94,168.57,672.42,227.37), "paper", [(596.6,209,"Decoder")]),
    "pnm-units": ((708.64,113.75,814.36,227.93), "compute",
                 [(761.8,163.1,"PNM"),(761.6,201.1,"Units")]),
    "shared-buffer": ((855.5,38.56,984.42,248.36), "buffer",
                 [(920,117.1,"Shared"),(919.7,155.1,"Buffer"),(919.6,192,"(64KB)")]),
}
# Controller span, load/store span, and vertical bus taps for each visible channel.
CHANNELS = [
    ((458.18,675.82),(529.94,664.52),479.1,505.3,573.8,637.25),
    ((781.52,995.27),(849.42,983.94),799.7,825.7,916.6,952.3),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rectangle(parent, corners, fill):
    x,y,right,bottom = corners
    element(parent,"rect",x=x,y=y,width=round(right-x,3),height=round(bottom-y,3),
            fill=PALETTE[fill],stroke=PALETTE["edge"],stroke_width=LAYOUT["outline"])


def label(parent, x, y, value, anchor="middle", bold=False):
    element(parent, "text", x=x,y=y,text_anchor=anchor,font_family=FONTS["family"],
            font_size=FONTS["size"],font_weight="bold" if bold else "normal").text=value


def block(parent, name, corners, fill, rows):
    node = group(parent,name)
    rectangle(node,corners,fill)
    for row in rows:
        label(node,*row)


def flow(parent, role, start, end, heads="end", tip=None):
    """Draw a shaft between triangle bases so dashes never protrude through tips."""
    color=PALETTE[role]
    x,y=start
    X,Y=end
    length=hypot(X-x,Y-y)
    dx,dy=(X-x)/length,(Y-y)/length
    depth,span=tip or LAYOUT["tip"]
    a=depth if heads in ("both","start") else 0
    b=depth if heads in ("both","end") else 0
    attrs = {"stroke_dasharray":("11.7 3.9" if tip else LAYOUT["dash"])} if role=="control" else {}
    element(parent,"line",x1=x+a*dx,y1=y+a*dy,x2=X-b*dx,y2=Y-b*dy,
            stroke=color,stroke_width=LAYOUT["control_width" if role=="control" and tip is None else "data_width"],**attrs)
    for tx,ty,offset in [(x,y,a),(X,Y,-b)]:
        if offset:
            cx,cy=tx+dx*offset,ty+dy*offset
            points=[(tx,ty),(cx-dy*span/2,cy+dx*span/2),(cx+dy*span/2,cy-dx*span/2)]
            element(parent,"polygon",points=" ".join(f"{i:.3f},{j:.3f}" for i,j in points),fill=color)


def draw():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(root,"title").text="CXL Device Architecture"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    rectangle(group(root,"device-boundary"),LAYOUT["frame"],"paper")
    for name,spec in BLOCKS.items():
        block(root,name,*spec)
    ctrl=group(root,"decoder-control-paths")
    flow(ctrl,"control",(596.55,168),(596.55,93.3))
    flow(ctrl,"control",(672.5,197.9),(710,197.9))
    flow(ctrl,"control",(596.55,227.3),(596.55,298))
    flow(ctrl,"control",(504,300.15),(916.6,299.5),"none")
    for i,(span,ld,bus,command,ld_command,ld_data) in enumerate(CHANNELS):
        ch=group(root,f"channel-{i+1}")
        mid=sum(span)/2
        ld_mid=sum(ld)/2
        block(ch,"load-store-"+str(i),(ld[0],324.64,ld[1],363.64),"paper",[(ld_mid-.3,355.1,"LD/ST")])
        block(ch,"pim-controller-"+str(i),(span[0],391.89,span[1],439.37),"paper",[(mid,427.0,"PIM Ctrl")])
        block(ch,"gddr6-pim-"+str(i),(span[0],462.56,span[1],510.04),"compute",[(mid-.3,497.0,"GDDR6-PIM")])
        flow(ch,"inter",(bus,252.8),(bus,392.1),"both")
        flow(ch,"control",(command,299.1),(command,392.1))
        flow(ch,"control",(ld_command,299.4),(ld_command,324.1))
        flow(ch,"intra",(ld_data,275),(ld_data,323.6),"both")
        flow(ch,"intra",(ld_mid,363.8),(ld_mid,391.9),"both")
        flow(ch,"control",(mid,439.4),(mid,462.6))
    # The continuous data buses pass over the dashed decoder fan-out.
    wires=group(root,"device-data-paths")
    for role,start,end,heads in [
        ("inter",(151,65.0),(220.2,65.8),"both"),
        ("inter",(148.6,171.7),(183,171.1),"both"),
        ("inter",(149.1,251.9),(821.6,249.6),"both"),
        ("intra",(761.8,65.8),(853.6,65.1),"both"),
        ("intra",(815,138.6),(855,138.6),"both"),
        ("intra",(419.2,139.8),(389.5,169.4),"end"),
        ("intra",(530.2,168),(495,139.8),"end"),
        ("intra",(390.4,197.9),(521,197.9),"end"),
        ("intra",(920.4,248.4),(920.4,274.4),"both"),
        ("intra",(636.8,275.2),(952,274.3),"both"),
    ]:
        flow(wires,role,start,end,heads)
    copies=group(root,"channel-multiplicity")
    label(copies,722.7,388.1,f"x{LAYOUT['count']}",bold=True)
    label(copies,723.1,424.1,"…",bold=True)
    legend=group(root,"flow-legend")
    label(legend,242.7,342.1,"Legends")
    for role,y,end,left,baseline,value in [
        ("inter",381.7,112.3,130,391,"Inter-Device Data Flow"),
        ("intra",427,109.8,128.3,437.1,"Intra-Device Data Flow"),
        ("control",469.9,110.6,128.4,480.1,"Control Flow"),
    ]:
        flow(legend,role,(47.2,y),(end,y),tip=(15.6,15.6))
        label(legend,left,baseline,value,"start")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    draw()
