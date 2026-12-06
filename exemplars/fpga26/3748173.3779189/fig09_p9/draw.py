"""Reconstruct Figure 9 with editable type and a deterministic FPGA fabric model."""
from pathlib import Path
import random
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", mig="#FFFF00", magenta="#D70FAE", logic="#268D93", site="#35C5C6",
               green="#60A038", orange="#D23B1A", mint="#43BD9F", sage="#659F96",
               green_edge="#4B9745", orange_edge="#A94F29", grid="#244D52")
FONTS = {"table": "Nimbus Roman", "caption": "Liberation Sans"}
LAYOUT = {"width": 1145, "height": 973, "die_x": 125, "die_size": (360, 365),
          "top": (22,478), "caption_y": (416,882), "caption_x": 309}

DEVICES = (
    ("XCZU3EG", 4, "7.33", [
        ("global_ctrl",3496,5987,0,0), ("mem_ctrl",1212,4456,15.5,0),
        ("wkv_process",912,2231,0,0), ("engine (2×)",1895,4626,0,280),
        ("spu (4×)",23425,24353,92,28), ("actBuf (4×)",1368,696,12,0),
        ("Accelerator",35480,48782,119.5,308), ("MIG",14969,20274,25.5,3),
        ("Total",50449,69056,145,311), ("Available",70560,141120,216,360),
        ("Utilization(%)","71.50","48.93","67.13","86.39")]),
    ("XCZU2CG", 2, "5.77", [
        ("global_ctrl",3471,5836,0,0), ("mem_ctrl",1202,4456,15.5,0),
        ("wkv_process",912,2231,0,0), ("engine (1×)",943,2210,0,140),
        ("spu (2×)",11826,12696,46,14), ("actBuf (2×)",669,348,6,0),
        ("Accelerator",20115,28940,67.5,154), ("MIG",14953,20260,25.5,3),
        ("Total",35068,49200,93,157), ("Available",47232,94464,150,240),
        ("Utilization(%)","74.25","52.08","62.00","65.42")]))
TABLES = [
    ([531,807.4,916.5,1023.3,1110.4],
     [53.4,100.1,132.8,165.5,198.1,230.8,263.4,310.3,343,389.9,422.5,455.2],
     [21.6,68.8,278.6,358.1,470.5],518.4),
    ([532.4,807.4,906.2,1016.1,1108],
     [511,558.4,591.6,624.9,658.1,691.3,724.5,772.1,805.3,852.7,885.9,919.1],
     [478.5,526.1,739.9,820.5,934.5],516.6)]
HEADINGS = ("Module","LUT","FF","BRAM","DSP")

def element(parent, tag, **attrs):
    def fmt(v):
        return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v,float) else str(v)
    return ET.SubElement(parent,tag,{k.replace("_","-"):fmt(v) for k,v in attrs.items()})

def group(parent, name, **attrs):
    return element(parent,"g",id=name,**attrs)

def rect(parent,x,y,w,h,color,**attrs):
    return element(parent,"rect",x=x,y=y,width=w,height=h,fill=color,**attrs)

def label(parent,value,x,y,size,stretch=1,anchor="start",bold=False,italic=False):
    node=element(parent,"text",transform=f"translate({x:.3f} {y:.3f}) scale({stretch:.5f} 1)",
                 font_family=FONTS["caption" if italic else "table"],font_size=size,
                 font_weight="bold" if bold else "normal",font_style="italic" if italic else "normal",
                 text_anchor=anchor)
    node.text=str(value)

def table(root,i):
    device,_,_,rows=DEVICES[i]
    cols, baselines, rules, left=TABLES[i]
    panel=group(root,device+"-resources",filter="url(#report-softness)")
    for n,y in enumerate(rules):
        thickness=2.44 if n in (0,4) else 1.65
        rect(panel,left,y-thickness/2,1124-left,thickness,PALETTE["ink"])
    for r,row in enumerate([HEADINGS,*rows]):
        g=group(panel,device+"-row-"+str(r))
        for c,value in enumerate(row):
            heading=r==0
            bold=(c==0 and r>=7) or (r==9 and c==4)
            # Optical sizing compensates for the slightly different report scales.
            size=27.05 if c==0 or heading else 24.85
            shrink=.973 if i else 1
            width=27.35 if c else (31.2 if bold else 29.7)
            if heading:
                width=[29.65,27.8,25.6,27.1,27.35][c]
            if c==0:
                width=[29.65,29.67,30.1,30.15,30.02,29.73,29.0,31.57,
                       28.22,31.33,31.32,29.46][r]
            if bold and c==4:
                width=32.2 if not i else 29.3
            xpos=cols[c]+(.6 if c==0 else .12)
            if c==0:
                xpos+=(-.95,-.53,-.40,-.33,.85,.32,.81,.16,-.28,-.49,.40,.24)[r]
                if bold:
                    size=26.5
            elif heading:
                xpos-=.35
            label(g,value,xpos,baselines[r]-(.3 if c==0 else .45),
                  size*shrink,width/size,"end" if c else "start",bold)

# Local fabric coordinates are shared across chips. Adjacent logic columns
# follow the device's repeating site pitch, with breaks at the wider hard columns.
# Measured site-column centers, occupied widths and relative intensities.
# A single fabric specification serves the two placements.
LOGIC_SITES = [
    (2.85, 3.86, 0.62), (6.82, 2.69, 0.72), (10.98, 3.94, 0.79), (14.67, 1.34, 0.73),
    (17.05, 1.45, 0.95), (19.49, 1.2, 0.79), (23.6, 3.38, 0.92), (27.5, 2.17, 0.8),
    (30.38, 2.05, 0.7), (33.52, 2.7, 0.7), (37.01, 2.89, 0.66), (39.59, 1.7, 0.83),
    (42.35, 1.73, 0.82), (45.33, 2.39, 0.77), (49.35, 3.64, 0.86), (53.47, 1.5, 0.67),
    (55.88, 1.46, 0.9), (58.34, 1.4, 0.77), (62.92, 1.07, 0.81), (65.35, 1.79, 0.83),
    (68.58, 2.94, 0.7), (72.4, 2.86, 0.77), (76.47, 1.38, 0.72), (78.9, 1.7, 0.79),
    (81.33, 1.35, 0.75), (85.4, 3.5, 0.92), (89.39, 2.35, 0.77), (92.29, 1.45, 0.92),
    (95.34, 2.7, 0.71), (97.99, 1.57, 0.92), (101.16, 2.76, 0.7), (104.25, 1.76, 0.79),
    (107.12, 2.13, 0.81), (110.06, 1.69, 0.82), (114.75, 5.61, 0.92),
]
MIG_BANKS = [(115.6,13.5),(132.4,9.7),(145.8,6.2),(155.9,5.5),(165.6,9.5),
             (179.05,13.2),(196.1,5.75),(203.8,2.85)]

def floorplan(root,i):
    device,tokens,power,_=DEVICES[i]
    y=LAYOUT["top"][i]
    p=group(root,device+"-floorplan")
    rect(p,LAYOUT["die_x"],y,*LAYOUT["die_size"],PALETTE["ink"])
    x=218.4-1.85*i
    fy=y+4.5+i
    fabric=group(p,device+"-fabric",transform=f"translate({x} {fy})",filter="url(#fabric-softness)")
    rng=random.Random(91+i)
    height=354
    for offset in [0,19,49,60,74,81,112,144,155,164,178,196,215,217,239,262]:
        rect(fabric,offset-0.7,0,.7,height,PALETTE["grid"],opacity=.74)
    for offset in (8,12,25,40,60,64,74,113,129,143,155,195,217,261.5):
        rect(fabric,offset,0,.58,height,PALETTE["magenta"],opacity=.42)
    rect(fabric,-1.7,.2,263.8,height,"none",stroke=PALETTE["grid"],stroke_width=.8)
    logic=group(fabric,device+"-logic")
    for center,w,intensity in LOGIC_SITES:
        u=center-w/2
        top=(max(0,32-u*1.5)+rng.uniform(0,5) if not i else
             9+abs(u-75)*.32+rng.uniform(0,9))
        end=height
        if i and (48<u<81 or u>89):
            end=280+rng.uniform(-14,10) if u<92 or u>110 else 244+rng.uniform(-8,8)
        rect(logic,u,top,w,end-top,PALETTE["site"],opacity=intensity)
        gaps=2 if not i else 8
        for _ in range(gaps):
            v=rng.uniform(top,end-5)
            rect(logic,u,v,w,rng.uniform(1.2,4.8),PALETTE["ink"],opacity=.90)
        if i and (u<22 or u>86):
            # The less occupied die leaves intermittent free sites near its foot.
            for _ in range(18):
                v=rng.uniform(166,340)
                rect(logic,u,v,w,rng.choice([2.8,4.2,6.2]),PALETTE["ink"],opacity=.88)
        if i and end==height and 15<u<54:
            v=280+rng.uniform(-8,4)
            rect(logic,u,v,w,rng.uniform(5,30),PALETTE["ink"])
    mig=group(fabric,device+"-mig")
    for n,(u,w) in enumerate(MIG_BANKS):
        top=0 if not i else [63,21,16,16,8,5,2,4][n]
        end=height if not i else [283,291,293,311,329,342,346,351][n]
        if n in (0,1,3,4,7) and not i:
            rect(mig,u+w-.5,top,2.2,end-top,PALETTE["logic"],opacity=.60)
        if n in (0,1) and not i:
            rect(mig,u+w,top+height*.55,2.7,height*.23,PALETTE["mig"])
        rect(mig,u,top,w,end-top,PALETTE["mig"])
        if i:
            rect(mig,u+w*.5,top-3,w*.5,3,PALETTE["mig"])
            rect(mig,u,end,w*.4,4+n*.4,PALETTE["mig"])
            if n in (1,5):
                rect(mig,u,top+32,1.1,end-top-35,PALETTE["ink"],opacity=.8)
        # Fine site interruptions concentrate at the lower-left of the MIG
        # footprint, while the larger right-hand banks stay nearly solid.
        for _ in range((92 if n==0 else 52) if (n<5 and not i) else 9):
            v=top+(end-top)*rng.random()**.52
            edge=rng.uniform(0,w-.8)
            rect(mig,u+edge,v,min(w-edge,rng.uniform(.7,3.2)),rng.uniform(.6,2.8),
                 PALETTE["logic" if rng.random()<.75 else "ink"])
        for _ in range(5 if n<5 else 2):
            v=rng.uniform(top,end-2)
            rect(mig,u,v,rng.uniform(.5,min(w,3)),rng.uniform(.8,3),PALETTE["logic"])
        for _ in range(18 if i else 14):
            v=(rng.uniform(0,top) if i and rng.random()<.45 else
               rng.uniform(max(0,end-13),min(height,end+12)))
            rect(mig,u+rng.uniform(0,w*.65),v,w*.35,1.9,
                 PALETTE["mig" if (v<top or v>end) else "ink"])
    for u in (217.4,239.6):
        for j in range(84):
            if u<220 or j%7==3:
                rect(fabric,u,j*4.2,2.8 if u<220 else 1.25,3.6 if u<220 else 1.7,
                     PALETTE["mig"] if j%14<10 or u>220 else PALETTE["logic"])
    for j in range(6):
        rect(fabric,216,j*59.1+2,3.5,54,PALETTE["magenta" if not i else "mig"],opacity=.68)
    for j in range(7):
        rect(fabric,-1.5,j*59.1,264,1,PALETTE["grid"],opacity=.85)
    rect(p,125,y+2.6,358,.7,PALETTE["grid"])
    rect(p,125,y+360,358,.65,PALETTE["grid"])
    bx=136.8-1.65*i
    by=y+249+1.2*i
    rect(p,bx,by,55.4,105.7,PALETTE["orange" if i else "green"])
    rect(p,bx+8.2,by+6.8,39,92,"none",stroke=PALETTE["orange_edge" if i else "green_edge"],stroke_width=.8)
    rect(p,bx+17.6,by+16.7,16.8,77.7,PALETTE["sage" if i else "mint"])
    cap=group(root,device+"-caption")
    for j,s in enumerate((device,f"Num of token processors={tokens}",f"Power={power}W (Vivado Report)")):
        label(cap,s,LAYOUT["caption_x"],LAYOUT["caption_y"][i]+24*j-.35,20.3,[.913,1.025,1.018][j],"middle",italic=True)

def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(root,"title").text="Resource consumption and layout of Hummingbird+ on two FPGA devices"
    defs=element(root,"defs")
    for name, sigma in [("report-softness",.46),("fabric-softness",.32)]:
        filt=element(defs,"filter",id=name,x="-2%",y="-2%",width="104%",height="104%")
        element(filt,"feGaussianBlur",stdDeviation=sigma)
    rect(root,0,0,w,h,PALETTE["paper"])
    margin=element(defs,"clipPath",id="margin-crop")
    rect(margin,20,0,11,h,PALETTE["paper"])
    remnants=group(root,"cropped-page-margin",clip_path="url(#margin-crop)")
    for baseline,character,right in [(127,"l",24),(184,",",29),(229,"t",26),
             (275,"e",24),(363,"–",30),(412,"e",24),(458,"l",25),(499,"v",26),
             (550,".",30),(592,"–",30),(636,"v",26),(686,"e",24),
             (732,"l",25),(773,"v",26),(866,"–",30),(915,"s",24),(956,"r",24)]:
        label(remnants,character,right,baseline,32,anchor="end")
    for i in range(len(DEVICES)):
        floorplan(root,i)
        table(root,i)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    main()
