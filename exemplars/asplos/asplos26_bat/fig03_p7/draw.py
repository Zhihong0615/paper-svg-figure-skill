"""Generate the editable Bat architecture figure in reference-image pixels."""
from pathlib import Path
from math import hypot
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "scheduler": "#FFF2CC",
    "hotness": "#E2F0D9", "index": "#FBE5D6", "user_prefix": "#DEEBF7",
    "item_prefix": "#F8C5C0", "sharded": "#E7E6E6", "replicated": "#7F7F7F",
}
FONTS = {"family": "Liberation Sans", "size": 29.5, "width_scale": .9855, "control_scale": .809, "height_scale": 1.012}
LAYOUT = {
    "canvas": (1003, 549), "stroke": 2.5,
    # left, top, right, bottom, corner radius, palette key
    "scheduler": (30,101,298.3,192.9,15.5,"scheduler"),
    "metadata": (22.2,293.4,305.7,469.6,29,"paper"),
    "hotness": (42.3,346.8,284.6,386.8,7,"hotness"),
    "index": (43,398,285.4,453.4,9.4,"index"),
    "inference": (412.9,35.4,946.1,257.1,37,"paper"),
    "user-prefix": (447.2,149.6,679.4,237.7,14.8,"user_prefix"),
    "item-prefix": (686.5,150.6,919,237.8,14.8,"item_prefix"),
    "storage": (437.6,290.6,925,472.5,30,"paper"),
    "user-cache": (453.8,357.8,670.4,464.9,18,"sharded"),
    "item-cache": (686.1,357.8,913.7,465,18,"paper"),
    "hot": (699.3,402.6,800.3,451.2,8,"replicated"),
    "cold": (800.3,402.6,900.7,451.2,8,"sharded"),
}
# Each line is baseline-aligned. The two dispatch labels use narrow type.
LABELS = {
    "inputs": [
        (94.95, 59.1, 'User IDs'),
        (229.4, 59.0, 'Item IDs'),
    ],
    "scheduler": [
        (163.85, 140.3, 'Hotness-aware'),
        (163.85, 175.3, 'Prompt Scheduler'),
    ],
    "metadata": [
        (163.55, 331.5, 'Cache Meta Service'),
        (163.1, 377.4, 'Cache Hotness'),
        (163.75, 436.5, 'Cache Index'),
    ],
    "control": [
        (103.95, 230.3, 'Cache'),
        (101.55, 265.2, 'Query'),
        (354.35, 88.1, 'Initiate'),
        (354.25, 122.9, 'Compute'),
        (369.35, 299.2, 'Initiate'),
        (369.35, 334.1, 'KV Cache'),
        (369.45, 369.1, 'Transfer'),
    ],
    "inference": [
        (670.4, 76.0, 'Inference Worker'),
        (692.75, 130.0, 'Bipartite Attention'),
        (960.8, 42.25, 'x M'),
        (563.05, 186.8, 'User-as-prefix'),
        (563.05, 221.9, 'Attention'),
        (802.55, 187.3, 'Item-as-prefix'),
        (802.45, 222.2, 'Attention'),
    ],
    "storage": [
        (929.8, 285.45, 'x N'),
        (680.9, 339.9, 'KV Cache Worker'),
        (561.7, 421.9, 'User Cache'),
        (799.65, 387.0, 'Item Cache'),
        (749.5, 437.35, 'Hot'),
        (849.95, 437.4, 'Cold'),
    ],
    "legend": [
        (167.0, 520.4, 'Read'),
        (407.3, 520.3, 'Write in Background'),
        (679.4, 520.5, 'Replicated'),
        (867.35, 520.6, 'Sharded'),
    ],
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, name, bounds=None):
    x,y,r,b,radius,color = bounds or LAYOUT[name]
    element(parent, "rect", id=f"{name}-box", x=x, y=y, width=r-x, height=b-y,
            rx=radius, fill=PALETTE[color], stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])


def labels(parent, section):
    for x,y,value in LABELS[section]:
        scale = FONTS["control_scale"] if section=="control" and value not in ("Cache","Query") else FONTS["width_scale"]
        element(parent, "text", transform=f"translate({x} {y}) scale({scale} {FONTS['height_scale']})",
                text_anchor="middle", font_family=FONTS["family"], font_size=FONTS["size"]).text=value


def control_arrow(parent, start, end, double=False):
    x,y=start
    u,v=end
    length=hypot(u-x,v-y)
    dx,dy=(u-x)/length,(v-y)/length
    element(parent,"line", x1=x+dx*(8 if double else 0), y1=y+dy*(8 if double else 0),
            x2=u-8*dx,y2=v-8*dy,stroke=PALETTE["ink"],stroke_width=3.5)
    def head(px,py,sx,sy):
        bx,by=px-10.5*sx,py-10.5*sy
        element(parent,"polygon",points=f"{px},{py} {bx-5.3*sy},{by+5.3*sx} {bx+5.3*sy},{by-5.3*sx}")
    head(u,v,dx,dy)
    if double:
        head(x,y,-dx,-dy)


def block_arrow(parent, tip, angle, length, shaft, shoulder, head, dashed=False):
    """Local axis points upward. Rotate around the arrow tip for writes and legend."""
    outline=f"M0 0 L{shoulder} {head} H{shaft} V{length} H{-shaft} V{head} H{-shoulder} Z"
    element(parent,"path",d=outline,transform=f"translate({tip[0]} {tip[1]}) rotate({angle})",
            fill=PALETTE["paper"],stroke=PALETTE["ink"],stroke_width=2.5,
            stroke_dasharray="10 7" if dashed else "none")


def build():
    w,h=LAYOUT["canvas"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(svg,"title").text="Overall Architecture of Bat"
    element(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    for name, parts in [("inputs",()),("scheduler",("scheduler",)),
                        ("metadata",("metadata","hotness","index")),
                        ("inference",("inference","user-prefix","item-prefix")),
                        ("storage",("storage","user-cache","item-cache","hot","cold"))]:
        layer=group(svg,name)
        for part in parts:
            box(layer,part)
            if part=="inference":
                element(layer,"rect", x=437.5,y=90.8,width=488.2,height=155.7,
                        fill="none",stroke="black",stroke_width=3.5,stroke_dasharray="10.9 3.65")
        labels(layer,name)
    control=group(svg,"control")
    for start,end in [((95.7,72.1),(164,101.1)),((229.9,72.3),(164,101.1)),
                      ((298.9,146.7),(412.7,146.1)),((306.1,381.7),(437.3,381.7))]:
        control_arrow(control,start,end)
    control_arrow(control,(163.8,193),(163.8,293.1),double=True)
    labels(control,"control")
    transfers=group(svg,"cache-transfers")
    for x in (526.2,821.8):
        block_arrow(transfers,(x,245),0,106.1,9.1 if x<600 else 8.5,18.6 if x<600 else 17.1,17.6 if x<600 else 16.5)
    for x in (483.8,869.5):
        block_arrow(transfers,(x,351.1),180,106,8.7,16.5,16.6,True)
    legend=group(svg,"legend")
    block_arrow(legend,(76,512.5),-90,44.4,7,12.5,12.5)
    block_arrow(legend,(221.5,512.5),-90,44.8,7,12.5,12.5,True)
    box(legend,"replicated-key",(559.2,498.6,599.2,524,3.8,"replicated"))
    box(legend,"sharded-key",(760.9,498.6,800.9,524,3.8,"sharded"))
    labels(legend,"legend")
    ET.indent(svg)
    return ET.ElementTree(svg)


if __name__=="__main__":
    build().write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)
