"""Draw the three DFX configurations using only editable SVG elements."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white":"#ffffff", "ink":"#000000", "caption":"#fafafa",
    "cpu":"#ff9999", "api":"#f7cdcc", "red_edge":"#b8534f",
    "static":"#fff1cc", "gold":"#d5b556", "partition":"#b9dfa5",
    "green":"#81b366", "logic":"#b9c7d3", "navy":"#23445c",
    "port":"#d5e7d4", "control":"#b0ddf0", "blue":"#0f739d",
    "stream":"#e1d5e7", "purple":"#9573a6", "reconfig":"#cca2be",
    "network":"#d9e7fb", "net_edge":"#6b8ebe",
}
FONTS = {"family":"Liberation Sans", "size":24.15}
LAYOUT = {
    "canvas":(2179,533), "host_x":(21.1,605.3,1323.3),
    "frames":((186.6,50.4,347.5,415.4),(770.6,50.4,480.4,439.5),
              (1488.6,49,607.1,439.4)),
    "host_top":67.4, "host_width":156.9, "host_height":386.4,
    "partition_rows":(67.4,260.6), "dual_origins":(908.1,1765),
}


def node(parent, tag, **attrs):
    return ET.SubElement(parent,tag,{k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent,name):
    return node(parent,"g",id=name)


def box(g,x,y,w,h,r,fill,edge=None):
    return node(g,"rect",x=x,y=y,width=w,height=h,rx=r,fill=PALETTE[fill],
                stroke=PALETTE[edge] if edge else "none",stroke_width=1.2)


def label(g,x,baseline,value,anchor="middle",color="ink"):
    node(g,"text",x=x-.35,y=baseline-.22,text_anchor=anchor,fill=PALETTE[color]).text=value


def path(g,d,color,width=1.2,fill="none"):
    return node(g,"path",d=d,stroke=PALETTE[color],stroke_width=width,
                fill=PALETTE.get(fill,fill),stroke_linejoin="round")


def wire(g,x1,y1,x2,y2,color,double=False):
    item=path(g,f"M{x1} {y1} L{x2} {y2}",color)
    item.set("marker-end",f"url(#{color}-tip)")
    if double:
        item.set("marker-start",f"url(#{color}-tip)")


def cylinder(g,x,y,w,h,control=False):
    """Horizontal interface cylinder. The end cap faces its consumer."""
    fill,edge=("control","blue") if control else ("stream","purple")
    r=6.15
    a,b=x+r,x+w-r
    path(g,f"M{a} {y} H{b} A{r} {h/2} 0 0 1 {b} {y+h} H{a} A{r} {h/2} 0 0 1 {a} {y} Z",edge,fill=fill)
    node(g,"ellipse",cx=b if control else a,cy=y+h/2,rx=r,ry=h/2,
         fill=PALETTE[fill],stroke=PALETTE[edge],stroke_width=1.2)


def host(g,x,single,cpu_center):
    box(g,x,LAYOUT["host_top"],LAYOUT["host_width"],LAYOUT["host_height"],24,"cpu","red_edge")
    box(g,cpu_center-25.4,22,51,28,0,"caption")
    label(g,cpu_center,44.2,"CPU")
    label(g,x+78.4,97.1,"Overlay class")
    for top in ([162.8] if single else [122.8,315.1]):
        tall=48.2 if single else 31.4
        box(g,x+12.1,top,132.7,tall,tall*.15,"api","red_edge")
        label(g,x+78,top+(32.4 if single else 24),"MMIO")
        yy=224.4 if single else top+36.4
        box(g,x+12.1,yy,132.7,154.4 if single else 89.3,20 if single else 13,"api","red_edge")
        if single:
            label(g,x+78.5,254.1,"DMA")
        for i,word in enumerate(("send","recv")):
            y=(259+60.3*i) if single else yy+13.9+i*33.9
            box(g,x+24.2,y,108.5,48.3 if single else 27.2,7 if single else 4,"white","ink")
            label(g,x+78,y+(32.2 if single else 21.8),word)


def single_partition(g):
    box(g,196.2,67.4,122,386.4,19,"static","gold")
    for y,s in [(97.1,"Static"),(126.2,"Region"),(232.1,"Registers"),(406.1,"DMA"),(435.1,"streams")]:
        label(g,{"Registers":254.1,"streams":260.3}.get(s,257.2),y,s)
    for i,(x,y,w,h,app) in enumerate([(380.9,114.2,124.2,338,"Appk"),
                                      (361.6,91.3,124.3,338.2,"App2"),
                                      (324.1,67.4,142.3,338.1,"App1")]):
        layer=group(g,f"single-layer-{i}")
        box(layer,x,y,w,h,19,"partition","green")
        box(layer,x+12.7,y+36.2 if i==2 else y+32.6,w-24.7,h-(60.4 if i==2 else 56.5),17,"logic","navy")
        label(layer,x+21.5,y+h+2.8,app,"start")
    label(g,390.2,97.1,"PR Region")
    label(g,395.4,133.2,"Verilog")
    for y,h,lines in [(164,48.3,["AXI Lite"]),(260.6,46.8,["AXI","Stream"]),(319.4,48.2,["AXI","Stream"])]:
        box(g,354.2,y,87.7,h,7,"port","green")
        for i,s in enumerate(lines):
            label(g,398,y+(32.3 if len(lines)==1 else 16.8)+29*i,s)
    cylinder(g,223.9,170.1,48.3,36.2,True)
    cylinder(g,211.1,265.1,78.4,36.2)
    cylinder(g,209.3,327.9,78.4,36.2)
    wire(g,166,187,223.9,188.2,"blue",True)
    wire(g,272.2,188.2,354.2,188.2,"blue",True)
    wire(g,153.8,283.1,211.1,283.1,"purple")
    wire(g,289.5,283.1,354.2,283.6,"purple")
    wire(g,209.3,345.2,153.8,344.7,"purple")
    wire(g,354.2,344.5,287.7,345.9,"purple")


def module(g,x,y,app,switched,back):
    box(g,x,y,262,193.2,29,"partition","green")
    box(g,x+12.8,y+40.3,237.2,132.6,20,"logic","navy")
    label(g,x+8,y+29.7,"Cocotb-Pynq-PR","start")
    if not back:
        label(g,x+(245.7 if switched else 247),y+69.7,"Verilog","end")
    if back:
        label(g,x+(217 if switched else 228), y+(82.1 if switched else (185.8 if y<100 else 177.6)),app,"start")
        label(g,x+85,y+174.5,"Stream")
        return
    label(g,x+(244 if switched else 256),y+(94.2 if switched else 190.5),app,"end")
    # Interface plates on the active implementation.
    for dy,h,w,s in [(51.4,37.6,107 if switched else 95.2,"AXI Lite"),
                     (102.7,27.2,168 if switched else 143.6,"AXI Stream"),
                     (139.5,24.1,168 if switched else 143.6,"AXI Stream")]:
        if switched and y>200 and s=="AXI Stream":
            w=156
        box(g,x+30.2,y+dy,w,h,min(6,h*.14),"port","green")
        label(g,x+29.9+w/2,y+dy+h/2+7.7,s)


def dual_partition(g,x,host_x,switched):
    start=1494.8 if switched else 780.2
    box(g,start,67.4,263.1 if switched else 122,386.4,40 if switched else 19,"static","gold")
    if switched:
        label(g,1626,97.1,"Static Region")
        box(g,1616.7,107.7,120.8,335.4,18,"network","net_edge")
        label(g,1676.6,137.1,"Network-")
        label(g,1676.6,166.1,"on-Chip")
        for y,end in [(212.3,357.2),(357.2,212.3)]:
            path(g,f"M1628.7 {y} H1652.7 L1701.1 {end} H1725.2","ink")
    else:
        label(g,841.1,97.1,"Static")
        label(g,841.1,126.1,"Region")
    for i,y in enumerate(LAYOUT["partition_rows"]):
        suffix=("switch" if switched else "independent")+f"-rp{i}"
        module(group(g,suffix+"-spare"),x+44.8,y+(12.1 if i==0 else 24.1),f"App{2*i+2}",switched,True)
        module(group(g,suffix+"-active"),x,y,f"App{2*i+1}",switched,False)
        shift=192.3*i
        cx=host_x+204.7
        cy=138.5+shift
        sx=host_x+189.4
        cylinder(g,cx,cy-15.7,48.2,31.4,True)
        wire(g,host_x+144.8,cy,cx,cy,"blue",True)
        wire(g,cx+48.2,cy,(1616.7-6*i) if switched else x+30.2,cy-(.35 if not i else 0),"blue",True)
        if switched:
            port_y = y+70.4
            wire(g,1737.5+(5 if not i else 0),port_y,x+30.2,port_y,"blue",True)
        for j in range(2):
            top=167.8+j*36.7+shift
            center=top+16.2
            cylinder(g,sx,top,78.6,32.4)
            if not j:
                wire(g,host_x+132.7,center+1.8,sx,center+1,"purple")
                wire(g,sx+78.6,center,1616.7 if switched else x+30.2,center-.5,"purple")
                if switched: wire(g,1737.5,center-.5,x+30.2,y+116.1,"purple")
            else:
                wire(g,sx,center,host_x+132.7,center-.3,"purple")
                wire(g,1616.7 if switched else x+30.2,center-.7,sx+78.6,center,"purple")
                if switched: wire(g,x+30.2,y+151.5,1737.5,y+151.5,"purple")


def arc(g,d):
    curve=path(g,d,"reconfig",4.8)
    for end in ("start","end"):
        curve.set("marker-"+end,"url(#reconfig-tip)")


def annotations(g,i):
    if i==0:
        arc(g,"M395.4 67.4 C456 39 480 40 466.4 91.3")
        arc(g,"M483.4 111.1 Q554 55 505.1 164")
        x,y=477.6,80.2
    else:
        dx=856.8*(i-1)
        local=node(g,"g",transform=f"translate({dx} 0)")
        arc(local,"M1038.8 67.4 C1117 37 1162 26 1184 42 C1197 50 1199 62 1196 80.9")
        arc(local,"M1038.8 454 C1029 482 1036 499 1066 500.5 C1094 502 1138 490 1177.8 477.9")
        box(local,1195.8,486,94.8,27,0,"caption")
        label(local,1196,507,"Reconfig","start","reconfig")
        x,y=1208.2+dx,61.1
    box(g,x,y-22,94.6,28,0,"caption")
    label(g,x,y,"Reconfig","start","reconfig")


def main():
    w,h=LAYOUT["canvas"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                   viewBox=f"0 0 {w} {h}",attrib={"font-family":FONTS["family"],"font-size":str(FONTS["size"])})
    defs=node(svg,"defs")
    for key,length,half in [("blue",11.6,5.8),("purple",11.6,5.8),("reconfig",22,11.2)]:
        m=node(defs,"marker",id=key+"-tip",markerUnits="userSpaceOnUse",orient="auto-start-reverse",
               markerWidth=length,markerHeight=2*half,refX=length,refY=half)
        node(m,"polygon",points=f"0,0 {length},{half} 0,{2*half} {length*.29},{half}",fill=PALETTE[key])
    box(svg,0,0,w,h,0,"white")
    for i,name in enumerate(("single","independent","switched")):
        g=group(svg,name)
        fx,fy,fw,fh=LAYOUT["frames"][i]
        box(g,fx,fy,fw,fh,36,"white","ink")
        tx=(350.3,999.6,1792.4)[i]
        box(g,tx-33,19.4,66,24.5,0,"caption")
        label(g,tx,38.05,"FPGA")
        hx=LAYOUT["host_x"][i]
        host(group(g,name+"-host"),hx,i==0,(99,684.5,1393.2)[i])
        if i==0: single_partition(group(g,name+"-fpga"))
        else: dual_partition(group(g,name+"-fpga"),LAYOUT["dual_origins"][i-1],hx,i==2)
        if i==2: label(g,1406.5,482.2,"Host Code")
        annotations(group(g,name+"-reconfiguration"),i)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
