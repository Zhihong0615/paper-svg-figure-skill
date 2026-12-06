"""Draw the four FMA datapaths of TransDot Fig. 1 in source-image coordinates."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", band="#D9D9D9",
               operator="#B7B7B7", highlight="#FF0000")
FONTS = {"sans": "Liberation Sans"}
LAYOUT = dict(width=1083, height=455, edges=(22.15,260.1,523.58,787.35,1060.7),
              rows=(21.6,47.3,401.8,432.5))
# Name, operation, throughput, and FPU bounds in each column.
PANELS = [
    ("scalar", "(FP32 x FP32 + FP32)", 1, (42.35,153.09,248.23,343.6)),
    ("packed", "4* (FP8 x FP8 + FP8)", 4, (276.59,153.07,505.94,339.06)),
    ("mixed", "(FP8 x FP8 + FP32) no DP", 1, (556.35,158.33,762.23,338.5)),
    ("dot-product", "(FP8 x FP8 + FP32) with DP", 4, (802.71,152.2,1032.05,338.22)),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, 'g', id=name)


def box(g, x, y, right, bottom, fill='none', stroke='none', width=0):
    return element(g,'rect',x=x,y=y,width=right-x,height=bottom-y,fill=fill,
                   stroke=stroke,stroke_width=width,stroke_linejoin='round')


def label(g, x, baseline, value, size=21.4, anchor='start', color='ink'):
    element(g,'text',x=x,y=baseline,font_family=FONTS['sans'],font_size=size,
            text_anchor=anchor,fill=PALETTE[color]).text=str(value)


def line(g,x,y,u,v,width=4):
    element(g,'line',x1=x,y1=y,x2=u,y2=v,stroke=PALETTE['ink'],stroke_width=width)


def arrow(g,x,y,u,v, length=25.6, half=9.5, width=4, notch=0):
    """Shaft and triangular (or notched) tip in local direction coordinates."""
    d=hypot(u-x,v-y)
    dx,dy=(u-x)/d,(v-y)/d
    a,b=u-length*dx,v-length*dy
    line(g,x,y,a+(notch+.3)*dx,b+(notch+.3)*dy,width)
    pts=[(u,v),(a-half*dy,b+half*dx),(a+notch*dx,b+notch*dy),
         (a+half*dy,b-half*dx)]
    element(g,'polygon',points=' '.join(f'{px:.3f},{py:.3f}' for px,py in pts))


def slash(g,x,y):
    line(g,x-8.8,y-3.6,x+8.8,y+3.6)


def port(g,x,y,tip,tick,bits,tx,ty):
    arrow(g,x,y,x,tip)
    slash(g,x,tick)
    if bits:
        label(g,tx-.25,ty-.12,bits,20.5)


def stack(g, centers, y, radius, glyph, baseline, size, width=3.1, color='ink', rise=0):
    for i in reversed(range(len(centers))):
        x=centers[i]
        element(g,'circle',cx=x,cy=y-i*rise,r=radius,fill=PALETTE['operator'],
                stroke=PALETTE[color],stroke_width=width)
    label(g,centers[0],baseline,glyph,size,'middle',color)


def lanes(g,xs,top,tip,tick):
    for x in xs:
        arrow(g,x,top,x,tip,20,7.6,3,8)
        slash(g,x,tick)


def scalar(g):
    for x,tx,y,tip,bx in [(88.45,52.12,112.2,199.2,53),(131.65,108.12,109.3,199.2,142.8),
                           (194.85,168.2,106.4,259,207)]:
        label(g,tx,101.75,'FP32')
        port(g,x,y,tip,134,32,bx,141.99 if bx==53 else 142.99)
    arrow(g,109,264.5,148.8,292.6)
    port(g,178.8,323,395.55,354.7,32,191,363)
    label(g,99.63,387.73,'FP32')
    stack(g,[110.1],228.78,37.57,'X',241,35.35)
    stack(g,[182.3],292.83,33.73,'+',304,33)


def packed(g):
    for x,tx,tip in [(326.2,311.6,154.1),(377,360.5,153),(435.85,416.5,153.6)]:
        label(g,tx-.15,68.95,'4x')
        label(g,tx+.1,93.7,'FP8')
        port(g,x,97.1,tip,110.3,None,0,0)
    for x,y in [(289,115),(386,114),(449,120)]:
        label(g,x-.12,y-.12,32,20.5)
    for x,y in [(283.2,175.1),(404.9,172.2),(468.7,193.1)]:
        label(g,x-.15,y-.45,8,20.25)
    for offset in [0,13,26,39]:
        arrow(g,346+offset,245,376.4+offset,286.8,20,7.5)
    for x in [407.75,423.25,436.7,451.45]:
        port(g,x,323,398,355.5,None,0,0)
    label(g,461.37,362.33,8,20)
    label(g,327.7,384.9,'4x FP8')
    stack(g,[330.53,343.73,357.05,370.35],222.88,31.7,'X',233,29.75,2.67)
    for xs,tip,tick in [([308.6,321.7,332.6,343.5],196.2,161.6),
                        ([362.25,375.35,386.25,397.2],195.6,161),
                        ([419.8,432.9,443.8,454.7],261.4,183.8)]:
        lanes(g,xs,154,tip,tick)
    stack(g,[409.5,423.32,436.68,448],295.27,33.7,'+',305.95,33,3.23, rise=.45)


def mixed(g):
    for x,tx,y,tip,bx,by in [(595.85,574.95,101.8,158.3,559,119),
                             (646.55,626.25,101.2,157,656.2,119),
                             (705.2,683.38,101.1,262.7,718.8,124)]:
        label(g,tx,91.75,'FP32' if x>700 else 'FP8')
        port(g,x,y,tip,114,32,bx,by)
    label(g,584.95,179.65,8,20)
    label(g,642.7,180.65,8,20)
    slash(g,704.5,187)
    label(g,715.45,201.73,32,20.38)
    arrow(g,594,248.6,657.3,293.4)
    port(g,692.65,324.5,396.2,355.4,32,705,364.1)
    label(g,626.63,387.83,'FP32')
    stack(g,[599.68,612.75,626.08,639.38],222.23,31.7,'X',232.28,30.3,2.67)
    for x in [576.7,630.2]:
        lanes(g,[x],159,202.6,167.1)
    stack(g,[691.38],293.43,33.7,'+',303.65,32,3.23)


def dot_product(g):
    for x,tx,tip,bx in [(852.1,828.6,153,815.2),(903.1,877.5,152.2,912.4)]:
        label(g,tx-.25,66.85,'4x')
        label(g,tx,91.75,'FP8')
        port(g,x,96.5,tip,108.5,32,bx,114.1)
    label(g,952.9,88.73,'FP32')
    port(g,980.25,95.6,267.5,108,32,992.1,116)
    label(g,993.98,192,32,20.85)
    label(g,809.45,173.7,8,20)
    label(g,930.63,170.3,8,20)
    for x,u in [(838,850),(875,861),(884,897),(922,911)]:
        line(g,x,235,u,264,3.2)
    line(g,857,281,870,309)
    line(g,899,281,883,306)
    arrow(g,878,314.6,955.7,314.6,20,7.8,3,8)
    port(g,983.65,329,398.3,356.2,32,997,364.1)
    label(g,912.18,388.83,'FP32')
    stack(g,[849.45,867.85,886.48,905.1],218.1,26.9,'X',227,25.25,2.3)
    for xs in [[834.55,847.65,858.55,869.5],[888.25,901.35,912.3,923.2]]:
        lanes(g,xs,153,195.2,160.8)
    for x,y in [(855.75,273.48),(904.98,274.43),(878.2,314.38)]:
        stack(g,[x],y,17.38,'+',y+10.45,33,3.15,'highlight')
    stack(g,[983.58],299.28,31.63,'+',309.85,33,3.23)


def main():
    w,h=LAYOUT['width'],LAYOUT['height']
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                    viewBox=f'0 0 {w} {h}')
    box(root,0,0,w,h,PALETTE['paper'])
    top,header,footer,bottom=LAYOUT['rows']
    for i,(config,draw) in enumerate(zip(PANELS,[scalar,packed,mixed,dot_product])):
        name,title,rate,bounds=config
        g=group(root,name)
        left,right=LAYOUT['edges'][i:i+2]
        mid=(left+right)/2
        col='highlight' if name=='dot-product' else 'ink'
        frame=group(g,name+'-frame')
        for y,b,fill in [(top,header,'band'),(header,footer,'paper'),(footer,bottom,'band')]:
            box(frame,left,y,right,b,PALETTE[fill],PALETTE[col],3.18)
        label(frame,mid+.12,41.55,title,21.1,'middle',col)
        label(frame,mid,426.1,f'{rate} op/cycle',25.3,'middle')
        unit=group(g,name+'-fpu')
        box(unit,*bounds,'none',PALETTE['ink'],4)
        label(unit,bounds[0] - [1.15,.52,.57,1.11][i], [335.8,333.7,332.7,332.75][i], 'FPU', 28.2)
        draw(group(g,name+'-datapath'))
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',
                               xml_declaration=True)


if __name__=='__main__':
    main()
