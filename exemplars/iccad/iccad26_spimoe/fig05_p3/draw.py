"""Editable reconstruction of SPIMOE Fig. 5. Coordinates are in target pixels."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "paper":"#ffffff", "ink":"#000000", "grey":"#f2f3f2", "grey_edge":"#c5c5c5",
    "layer":"#f8f8f8", "frame":"#63646a", "token_frame":"#e9e9e9",
    "think":"#fcd3a8", "answer":"#deebf7", "algorithm":"#f8efee",
    "algorithm_edge":"#e2c5a6", "caption":"#fdf4ec", "architecture":"#e0ecf8",
    "architecture_edge":"#adbbc8", "attention":"#fff1cd", "gold":"#e3ac00",
    "inset":"#fff8e2", "expert":"#ddecd4", "green":"#638357",
    "sink":"#ffd966", "inactive":"#e7e6e6", "selected":"#9ec1dd",
    "window":"#74be99", "cache":"#d2e2ef", "recent":"#c5e3d2",
    "evicted":"#f8cecc", "evicted_edge":"#b34b47", "cross":"#d60404",
    "score":"#9dc3e6", "boosted":"#60a0d6", "strong":"#3686cc",
    "orange":"#c55a11", "shallow":"#ffffcd", "middle":"#ffe699",
    "pale_peach":"#fae4d5", "peach":"#f8caac", "deep":"#f4b083",
    "router":"#a9d18e", "sram_header":"#ffd65d", "hbm_header":"#b8d7a3",
    "gold_text":"#7e5f00", "green_text":"#58754f", "array":"#e6ffff",
    "lavender":"#d4d9ff", "pink":"#ffddec", "pu":"#ffe094", "stack":"#44536a",
    "stack_top":"#ececec", "stack_side":"#bababa", "bank":"#f5f9f3",
    "mapping_edge":"#a0a1a3", "mapped":"#e1efd9",
}
FONTS = {"serif":"Liberation Serif", "math":"DejaVu Math TeX Gyre"}
LAYOUT = {
    "canvas": (938, 1127), "stroke": 3.83,
    # x, y, width, height, corner radius
    "context": (21.94,22.02,893.76,230.95,19.39),
    "algorithm": (21.94,273.30,893.76,379.71,26.39),
    "architecture": (21.94,673.04,893.76,431.56,28.06),
    "sparse_attention": (72.91,328.97,384.42,299,20.77),
    "expert_routing": (494.74,330.15,384.43,299,20.77),
    "schedule": (72.91,944.06,806.56,136.68,9.50),
}
DASH = "15.318 11.489"
SHORT_DASH = "11.489 3.83"


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_","-"): str(v) for k,v in attrs.items() if v is not None
    })


def group(parent, name):
    return node(parent, "g", id=name)


def color(name):
    return PALETTE.get(name, name)


def box(g, x, y, w, h, fill, edge="none", sw=3.83, r=0, dash=None):
    return node(g,"rect",x=x,y=y,width=w,height=h,rx=r,fill=color(fill),
                stroke=color(edge),stroke_width=sw,stroke_dasharray=dash,
                stroke_dashoffset=round(math.pi*r/2,2) if dash else None)


def panel(g, key, fill, edge, dash=None):
    x,y,w,h,r = LAYOUT[key]
    box(g,x,y,w,h,fill,edge,LAYOUT["stroke"],r,dash)


def path(g, d, fill="none", edge="ink", sw=3.83, dash=None):
    return node(g,"path",d=d,fill=color(fill),stroke=color(edge),
                stroke_width=sw,stroke_dasharray=dash)


def line(g,x1,y1,x2,y2,edge="ink",sw=3.83,dash=None):
    return node(g,"line",x1=x1,y1=y1,x2=x2,y2=y2,stroke=color(edge),
                stroke_width=sw,stroke_dasharray=dash)


def oval(g,x,y,rx,ry,fill,edge="ink",sw=3.83):
    return node(g,"ellipse",cx=x,cy=y,rx=rx,ry=ry,fill=color(fill),
                stroke=color(edge),stroke_width=sw)


def arrow(g,x,y,tx,ty,edge="ink",sw=3.83,head=14.73,half=7.36,opened=False):
    """Draw the shaft in local coordinates so arrowhead size is independent of length."""
    length=math.hypot(tx-x,ty-y)
    a=node(g,"g",transform=f"translate({x} {y}) rotate({math.degrees(math.atan2(ty-y,tx-x))})")
    line(a,0,0,length-(1 if opened else head*.9),0,edge,sw)
    d=f"M{length-head},{-half} L{length},0 L{length-head},{half}"
    if opened:
        p=path(a,d,edge=edge,sw=sw)
        p.set("stroke-linecap","round")
    else:
        path(a,d+" Z",edge,"none")


def label(g,x,y,value,size=24.45,bold=False,fill="ink",family="serif",italic=False):
    node(g,"text",x=x,y=y,font_family=FONTS[family],font_size=size,
         font_weight="bold" if bold else None,font_style="italic" if italic else None,
         fill=color(fill)).text=value


def reasoning(root):
    g=group(root,"reasoning-layer")
    box(g,61.42,81.82,826,147.29,"layer","frame",r=10.24)
    for x,fill,name in [(223.73,"attention","Attention"),(515.66,"expert","MoE FFN")]:
        box(g,x,148.69,191.48,62.45,fill,"ink",r=4.35)
        label(g,x+(30.2 if name=="Attention" else 25.6),190.84 if name=="Attention" else 191.5,name,34.49)
    for x,tx in [(175.13,223.83),(415.21,515.73),(707.14,769.76)]:
        arrow(g,x,179.92,tx,179.92)
    label(g,76.71,127.16,"MoE Transformer Layer",34.47,True)
    label(g,93.72,190.67,"Input",29.46,True)
    label(g,777.93,190.32,"Output",29.46,True)
    path(g,"M707.14 172.67 H728.35 V126",dash="3.83 3.83")
    path(g,"M719.4 140.4 L728.35 126 L737.3 140.4")
    g=group(g,"reasoning-tokens")
    box(g,236.84,43.97,228.3,53.32,"grey")
    label(g,250.39,81.43,"Reasoning Phase",29.46)
    box(g,466.76,44.70,408.88,81.01,"token_frame","frame",r=5.62)
    for x,tx in [(476.48,480.7),(569.57,573.59),(662.36,666.58)]:
        box(g,x,65.32,88.67,43.31,"think","ink",r=9.89)
        label(g,tx,96.82,"[think]",29.46)
    box(g,755.45,65.91,111.35,42.42,"answer","ink",r=8.54)
    label(g,759.55,96.82,"[answer]",29.46)


def sparse_attention(root):
    g=group(root,"sparse-attention")
    panel(g,"sparse_attention","attention","gold",DASH)
    label(g,159.95,363.46,"Sparse Attention",29.46,True)
    b=group(g,"block-sparse-attention")
    box(b,89.7,378.17,344.66,99.86,"inset","gold",r=6.95)
    label(b,143.75,408.61,"Block Sparse Attention",bold=True)
    for i,c in enumerate(("sink","sink","inactive","selected","selected","inactive","window","window")):
        box(b,112.97+i*36.97,423.53,36.97,14.73,c,"ink")
    for x,s in [(113.07,"Sink"),(187.11,"Top-K"),(283.38,"Local Window")]:
        label(b,x,468.75,s)
    b=group(g,"kv-cache-eviction")
    box(b,89.7,490.7,344.66,125.78,"inset","gold",r=8.74)
    label(b,117.54,522.19,"Physical KV Cache Eviction",bold=True)
    for x,w,c in [(105.6,75.71,"sink"),(181.31,141.69,"cache"),(323,97.22,"recent")]:
        box(b,x,535.47,w,28.87,c,"ink")
    for x in (181.31,238.17,266.45):
        box(b,x,536.65,28.28,27.1,"evicted","evicted_edge")
        line(b,x+.6,537.24,x+27.3,563.24,"cross")
        line(b,x+.6,563.07,x+27.3,537.24,"cross")
        arrow(b,x+14.2,589.95,x+14.2,563.75,head=14.7,half=4.9)
    line(b,195.5,588.05,308.9,588.05)
    for x,y,s in [(126.91,558.65,"Pin"),(334.3,558.65,"Current"),(308.96,596.72,"Not Used")]:
        label(b,x,y,s)


def routing(root):
    g=group(root,"adaptive-expert-routing")
    panel(g,"expert_routing","expert","green",DASH)
    label(g,526.66,363.46,"Adaptive Expert Routing",29.46,True)
    t=group(g,"layer-coefficients")
    arrow(t,719.95,393.63,843.3,393.63,sw=2.45,head=10.5,half=6.7,opened=True)
    for x,y,s in [(756.77,385.93,"Layer"),(676.18,417.32,"Shallow"),(820.4,417.32,"Deep"),
                  (638.89,452.8,"Think"),(630.45,480.53,"Answer")]:
        label(t,x,y,s)
    row_colors=[("shallow","middle","sink"),("pale_peach","peach","deep")]
    for row,colors in enumerate(row_colors):
        for col,c in enumerate(colors):
            x,y=714.94+48.12*col,427.51+33.29*row
            box(t,x,y,48.12,33.29,c,"ink",2.36)
            tx=x+(4.42 if row==0 else 2.95)
            label(t,tx,y+25.87,"𝛼",24.45,family="math")
            label(t,tx+14.73,y+30.88,("𝑡" if row==0 else "𝑎")+str(col+1),17.97,family="math")
    label(g,515.22,414.60,"Scores")
    for y,c in zip([441.8,475.38,508.82,542.25,575.83,609.42],
                   ["grey","answer","score","answer","grey","strong"]):
        oval(g,546.59,y,11.78,11.78,c)
    label(g,565.76,514.24,"Cognitive Expert",22.09)
    path(g,"M519.78 558.16 H638.5 V527.81 H519.78 Z",edge="orange",dash=SHORT_DASH)
    arrow(g,559.26,542.55,577.0,542.55,"orange",head=10.2,half=6.4,opened=True)
    for x,y,c in [(591.52,542.25,"boosted"),(673.56,542.25,"boosted"),(673.56,609.42,"strong")]:
        oval(g,x,y,11.78,11.78,c)
    for x,y in [(603.44,542.55),(558.37,609.42)]:
        arrow(g,x,y,658.5,y,head=9.9,half=6.2,opened=True)
    for y,sy in [(542.25,564.05),(609.42,592.92)]:
        path(g,f"M754.5 {sy} C754.5 {sy+(y-sy)*.52} 726 {y} 689 {y}")
        path(g,f"M704.8 {y-8.4} L688.7 {y} L704.8 {y+8.4}")
    path(g,"M790.2 517.5 H811.2 V529.9 H821.7 L800.7 542.25 L779.6 529.9 H790.2 Z")
    box(g,752.21,564.05,96.91,28.87,"router","ink")
    label(g,767.26,587.22,"Router")
    label(g,590.93,576.15,"Boost",22.09)


def hardware_panel(g,x,body,edge,header,title,tx):
    box(g,x,749.34,384.43,177.93,body,edge,r=20.18)
    path(g,f"M{x-1.1} 769 Q{x+1} 749.34 {x+19} 749.34 H{x+365} "
           f"Q{x+381} 749.34 {x+384.4} 770 L{x+384} 797.2 L{x} 798.24 Z",header,edge)
    label(g,tx,786.48,title,34.52,True)


def sram(root):
    g=group(root,"sram-pim")
    hardware_panel(g,76.44,"attention","gold","sram_header","SRAM-PIM",178.46)
    for x,s in [(123.48,"PIM"),(239.49,"SIMD"),(364.1,"NoC")]:
        label(g,x,827.60,s,bold=True)
    b=group(g,"memory-array")
    box(b,106.93,838.45,81.89,55.68,"array","ink",2.36)
    box(b,106.93,894.42,81.89,20.62,"answer","ink",2.36)
    for x in (120.48,134.33,147.88,160.84,174.39):
        line(b,x,838.45,x,893.41,sw=2.36)
    for y in (851.71,864.67,878.51):
        line(b,106.34,y,188.36,y,sw=2.36)
    box(b,108.4,847.88,78.07,38.59,"paper")
    for x,y,s in [(113.95,862.19,"Memory"),(125.15,881.04,"Array"),(135.33,911.97,"PU")]:
        label(b,x,y,s,19.74)
    b=group(g,"simd")
    for x,w,c in [(219.46,10.6,"lavender"),(252.45,10.31,"pink")]:
        box(b,x,838.45,w,76.59,c,"ink",1.18)
    oval(b,241.26,877.19,8.54,8.69,"none",sw=1.18)
    line(b,241.26,868.5,241.26,885.68,sw=1.18)
    line(b,232.72,877.04,249.9,877.04,sw=1.18)
    for y,baseline in [(838.45,856.89),(864.67,883.05),(892.65,911.16)]:
        box(b,280.44,y,42.12,22.39,"pu","ink",1.18)
        label(b,289.03,baseline,"PU",19.74)
    b=group(g,"network-on-chip")
    for x,y,rx in [(414.47,841.25,8.25),(349.52,869.24,8.40),(389.43,910.48,8.25),
                   (438.34,872.77,7.37),(391.35,872.77,8.4)]:
        oval(b,x,y,rx,8.4,"think","orange",1.18)
    for x,y,tx,ty in [(391.49,864.37,414.57,849.64),(399.74,872.77,433.25,878.4),
                      (357.91,869.24,383.07,872.77),(391.35,881.16,389.43,902.15)]:
        arrow(b,x,y,tx,ty,sw=1.18,head=8.5,half=3.8)
        arrow(b,tx,ty,x,y,sw=1.18,head=8.5,half=3.8)


def hbm(root):
    g=group(root,"hbm-pim")
    hardware_panel(g,494.74,"expert","green","hbm_header","HBM-PIM",606.42)
    label(g,518.46,830.67,"Channels",bold=True)
    label(g,670.17,830.67,"Banks",bold=True)
    label(g,759.47,835.38,"Read/Write")
    label(g,812.99,914.16,"PIM")
    b=group(g,"stacked-channels")
    path(b,"M516.69 907.68 L534 888.82 H607.42 L589.4 907.68 Z","stack","none")
    for y in (890.11,875.38,860.94):
        box(b,521.11,y,73.83,7.26,"token_frame","stack",1.77)
        path(b,f"M594.94 {y} l16 -16 v7.26 l-16 16 Z","stack_side","stack",1.77)
        path(b,f"M521.11 {y} l16 -16 h73.83 l-16 16 Z","stack_top","stack",1.77)
    b=group(g,"bank-arrays")
    for y in (841.69,878.81):
        box(b,624.8,y,152.01,30.64,"bank","ink",2.36)
        for x in (634.82,670.46,705.81,741.46):
            box(b,x,y+5.0,27.9,20.62,"pu","ink",2.36)
    for y in (850,885.66):
        start_y=863 if y==850 else 871
        path(b,f"M781 {start_y} Q808 {start_y} 821.8 {y}",sw=2.45)
        arrow(b,812,859 if y==850 else 876,821.8,y,sw=1.5,head=13,half=6)
    arrow(b,801,862,780.4,863.3,sw=1.5,head=13,half=6)


def mapping_and_schedule(root):
    g=group(root,"mapping-and-scheduling")
    panel(g,"schedule","grey","mapping_edge")
    for x,s in [(145.47,"Static Mapping"),(451.88,"&"),(583.27,"Dynamic Scheduling")]:
        label(g,x,981.44,s,29.46,True)
    b=group(g,"expert-placement")
    for row,y in enumerate((1000.32,1032.43)):
        for i in range(8):
            c="pale_peach" if i<4 else ("answer","mapped")[row]
            box(b,110.61+32.91*i,y,27.8,27.8,c,"ink",r=6.48)
    path(b,"M420.3 1036.3 Q417 1019 382 1015.5 M398.7 1006.5 L382 1015.5 L398.7 1025")
    label(b,394.19,1056.44,"Experts")
    b=group(g,"subbatch-pipeline")
    for row,(x,y) in enumerate(((513.30,997.08),(604.33,1021.83),(696.53,1045.98))):
        for col,(stage,c) in enumerate((("Attn","sram_header"),("MoE","router"))):
            bx=x+col*83.55
            box(b,bx,y,83.55,24.45,c,"ink")
            label(b,bx+(6.5 if col==0 else 3.7),y+20.35,f"S{row}-{stage}",22.09)
    arrow(b,758.98,997.08,860.05,997.08,head=10,half=6.4,opened=True)
    label(b,534.83,1068.75,"Subbatch")
    label(b,776.04,1022.56,"Pipeline")


def build():
    w,h=LAYOUT["canvas"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    node(root,"title").text="Overview of the SPIMOE framework"
    box(root,0,0,w,h,"paper")
    bg=group(root,"section-backgrounds")
    for key,fill,edge in [("context","grey","grey_edge"),("algorithm","algorithm","algorithm_edge"),
                          ("architecture","architecture","architecture_edge")]:
        panel(bg,key,fill,edge,DASH)
    reasoning(root)
    sparse_attention(root)
    routing(root)
    g=group(root,"algorithm-callouts")
    for x,y,tx,ty,c in [(223.68,211.14,79.09,333.88,"gold"),(414.62,206.43,457.46,352.86,"gold"),
                        (516.1,206.13,494.74,338.69,"green"),(709.2,207.61,866.31,330.35,"green")]:
        line(g,tx,ty,x,y,c,3.83,SHORT_DASH)
    box(g,330.81,282.58,284.86,34.46,"caption")
    badge(g,327.15,302.5,15.5,"1")
    label(g,352.73,311.79,"Sparsity Algorithm",34.47,True)
    g=group(root,"algorithm-hardware-mapping")
    for x,y,ty,c in [(252.6,629.15,747.45,"gold"),(769.59,632.69,750.98,"green"),
                     (638.51,746.86,628.56,"green")]:
        arrow(g,x,y,x,ty,c,head=24.4,half=7.4)
    for x,y,s,c in [(61.27,705,"Reduce Compute","gold_text"),(83.95,728.57,"& KV Cache","gold_text"),
                    (785.59,708.2,"Pruned","green_text"),(783.83,731.76,"Experts","green_text"),
                    (530.29,652.57,"Mapping","green_text")]:
        label(g,x,y,s,bold=True,fill=c)
    box(g,283.09,686.74,379.71,34.17,"architecture")
    badge(g,306.8,704.18,13.1,"2")
    label(g,328.99,715.19,"SPIMOE Architecture",34.47,True)
    sram(root)
    hbm(root)
    mapping_and_schedule(root)
    return root


def badge(g,x,y,r,number):
    oval(g,x,y,r,r,"none",sw=2.15)
    label(g,x-r*.49,y+r*.56,number,r*1.73,number=="1")


if __name__=="__main__":
    svg=build()
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)
