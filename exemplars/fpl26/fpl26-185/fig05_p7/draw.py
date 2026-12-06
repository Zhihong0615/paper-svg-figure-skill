"""Rebuild the MXFP comparison table and systolic array diagram as editable SVG."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = dict(ink="#000000", paper="#ffffff", highlight="#e0e0e0",
               operand="#cfe2f3", dot="#ea9999", register="#efefef",
               red="#cc0000", blue="#1155cc", port="#3d85c6")
FONTS = dict(table="Nimbus Roman", logic="DejaVu Sans Mono", operand="Liberation Mono", pe="DejaVu Sans")
LAYOUT = dict(size=(1066, 780), table=(21.17, 20.9, 1045.06, 285.7),
              columns=(89.5, 219, 331.7, 413.5, 522, 662.5, 775, 856.5, 965.2),
              row_baselines=(124, 161.8, 199, 236.2, 274),
              array_x=(312,432.8), array_y=(504.4,628.1),
              panel=(549.8,309.2,379.3,439.1))
ROWS = [
    ("E5M2","10,421","16","3","2.1","210","4","2","12.4"),
    ("E4M3","4,841","16","2","3.4","210","4","2","12.4"),
    ("E3M2","4,153","16","3","6.5","96","3","2","16.5"),
    ("E2M3","420","4","2","12.4","96","3","2","16.5"),
    ("E2M1","198","4","2","12.4","39","2","2","24.8")]
DOTS = [(599.2,371.7), (643.5,448.6), (691.4,525.5)]
REGISTERS = [(605.2,644.6),(650.1,607.7),(698.1,644.1),
             (768.5,644.1),(811.2,602.5),(853.5,644.1)]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(g, x,y,w,h, fill="paper", radius=0, stroke=2.35):
    return element(g,"rect",x=x,y=y,width=w,height=h,rx=radius,fill=PALETTE[fill],
                   stroke=PALETTE["ink"],stroke_width=stroke,stroke_linejoin="round")


def path(g,d,color="ink",width=2.35,**attrs):
    return element(g,"path",d=d,fill="none",stroke=PALETTE[color],stroke_width=width,**attrs)


def label(g,x,y,s,size=32,family="logic",bold=False,italic=False):
    node=element(g,"text",x=x,y=y,text_anchor="middle",font_family=FONTS[family],
                 font_size=size,font_weight="bold" if bold else "normal",
                 font_style="italic" if italic else "normal")
    node.text=s


def arrow(g,start,end,color="ink",width=2.35):
    """Pointed wire with a constant-size closed head, in diagram coordinates."""
    x,y=start
    u,v=end
    length=math.hypot(u-x,v-y)
    dx,dy=(u-x)/length,(v-y)/length
    bx,by=u-15.6*dx,v-15.6*dy
    path(g,f"M{x} {y} L{bx+dx} {by+dy}",color,width)
    points=[(u,v),(bx-5.8*dy,by+5.8*dx),(bx+5.8*dy,by-5.8*dx)]
    element(g,"polygon",points=" ".join(f"{a},{b}" for a,b in points),fill=PALETTE[color])


def draw_table(svg):
    g=group(svg,"dsp-comparison")
    x,y,r,b=LAYOUT["table"]
    box(g,602,97.4,r-602,38.1,"highlight",stroke=0)
    path(g,f"M{x} {y} H{r} V{b} H{x} Z M158.04 {y} V{b} M602 {y} V{b} M{x} 97.27 H{r}",width=1.65)
    # The two spanning headings have expanded inter-word spaces.
    for name,title,centers in [
        ("baseline","Best using Baseline DSP",(233,314,423,526)),
        ("proposed","Using our Proposed DSP",(682.5,760.5,864,974)),
    ]:
        heading=group(g,name+"-heading")
        for word,cx in zip(title.split(),centers):
            label(heading,cx,48,word,33.3,"table",True)
    headings=["Format"]+["ALMs","DSPs","D","TFLOPS"]*2
    for cx,title in zip(LAYOUT["columns"],headings):
        if title=="D":
            node=element(g,"text",x=cx+.6,y=85,text_anchor="middle",font_family="DejaVu Serif",
                         font_size=31.8,font_style="italic")
            node.text=title
        else:
            label(g,cx,85,title,33.3,"table",True)
    for row,baseline in zip(ROWS,LAYOUT["row_baselines"]):
        line=group(g,"format-"+row[0])
        for i,(cx,value) in enumerate(zip(LAYOUT["columns"],row)):
            label(line,cx,baseline,value,33.2,"table",i==0)


def draw_array(svg):
    g=group(svg,"systolic-array")
    for j,x in enumerate(LAYOUT["array_x"]):
        col=group(g,f"column-{j+1}")
        for i in range(3):
            left=x-49.3+i*32.9
            box(col,left,352,32.9,69.5,"operand")
            label(col,left+15.8,397.5,"k",32.5,"operand")
        arrow(col,(x-9.5,318.8),(x-49.1,318.8))
        arrow(col,(x+13.7,318.8),(x+49.3,318.8))
        label(col,x+1.9,331.1,"D")
        arrow(col,(x,421.6),(x,462.9),"blue")
        for i,y in enumerate(LAYOUT["array_y"]):
            box(col,x-41.4,y-41.5,82.9,83,"paper",14)
            label(col,x,y+11.7,"PE",31.5,"pe")
            arrow(col,(x+41.6,y),(x+79.1,y),"red")
            arrow(col,(x,y+41.5),(x,586.5 if i==0 else 706.7-2*j),"blue")
    for y,top in zip(LAYOUT["array_y"],(468.1,590.5)):
        box(g,189.1,top,43.3,73.4,"operand")
        label(g,210.1,top+48.1,"k",32.5,"operand")
        arrow(g,(232.7,y),(270.5,y),"red")
    arrow(g,(155.7,546),(155.7,468.1))
    arrow(g,(155.7,596.8),(155.7,669.4))
    label(g,155.7,583.1,"N")
    arrow(g,(345.9,723.5),(273,723.5))
    arrow(g,(396.5,723.5),(474.5,723.5))
    label(g,371.2,735.2,"N")
    path(g,"M460.8 461.4 L549.8 385.8 M460.8 548 L549.8 656.7",stroke_dasharray="10 7")


def draw_detail(svg):
    g=group(svg,"processing-element-detail")
    box(g,*LAYOUT["panel"],radius=24)
    wires=group(g,"operand-and-result-paths")
    for x,lower in zip((798.5,840,881.5),(643.9,602.5,644.1)):
        # The original diagram uses slightly sloped outer vertical nets.
        foot=x+(-.8 if x<840 else .85 if x>840 else 0)
        arrow(wires,(x,319.5),(foot,lower),"blue",2.1)
        arrow(wires,(foot,lower+31),(x,739.6),"blue",2.1)
    arrow(wires,(560,352.3),(704.8,353.2),"red")
    arrow(wires,(736.1,353.2),(918.3,352.4),"red")
    path(wires,"M569.4 352.4 V560.6", "red")
    for (x,y),bus,reg in zip(DOTS,[798.4,840,882.1],[644.6,607.7,644.1]):
        mid=y+34.9
        arrow(wires,(569.3,mid),(x,mid),"red")
        arrow(wires,(bus,mid),(x+69.8,mid),"blue")
        arrow(wires,(x+34.8,y+70),(x+35.3,reg))
    units=group(g,"dot-products")
    for x,y in DOTS:
        box(units,x,y,69.8,69.8,"dot")
        label(units,x+34.9,y+27.3,"Dot",27)
        label(units,x+34.9,y+61.6,"K",27)
    regs=group(g,"registers")
    box(regs,704.8,324.3,31.4,57.7,"register")
    path(regs,"M704.8 382 L720.8 361 L736.2 382",stroke_linejoin="round")
    for x,y in REGISTERS:
        box(regs,x,y,57.6,31.3,"register")
        path(regs,f"M{x} {y} l20.7 15.65 l-20.7 15.65")
    ports=group(g,"external-ports")
    for y in [309.4,748.2]:
        for x in [798.3,839.9,881.4]:
            box(ports,x-10.2,y-10.2,20.4,20.4,"port")
    for x in [549.5,928.6]:
        box(ports,x-10.2,342.1,20.4,20.4,"red")
    path(g,"M602.9 682.1 Q603.4 692.5 613.9 692.5 H669.2 Q679.7 692.5 680.2 702.9 Q681 692.5 691.5 692.5 H746.2 Q756.7 692.5 757.4 682.1")
    label(g,680.3,729.1,"Out")


def main():
    w,h=LAYOUT["size"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    box(svg,0,0,w,h,stroke=0)
    draw_table(svg)
    draw_array(svg)
    draw_detail(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
