"""Draw the visible portion of the PeterPan streaming pipeline, in pixel units."""
from math import atan2, degrees
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(pl="#D9EAD3", aie="#FFF2CC", ink="#000000", white="#FFFFFF",
               frame="#B7B7B7", key="#999999", detail="#434343",
               coeff="#BF9000", transform="#38761D", guide="#666666")
FONTS = {'N': 'Nimbus Roman', 'L': 'Liberation Serif', 'D': 'DejaVu Serif'}
LAYOUT = dict(width=1913, height=531, crop_top=20, stroke=2.511, body=33.48)

# Optical metrics in em units: face, advance, fitted width, height, x/y bearing.
TYPE_METRICS = {
    '-': ('L', 0.333, 0.35487, 0.97376, -0.02114, -0.02394),
    '1': ('L', 0.5, 0.51345, 1.05581, -0.01438, -0.00800),
    '2': ('N', 0.5, 0.51787, 1.02367, -0.01147, -0.00100),
    '3': ('N', 0.5, 0.57103, 1.01754, -0.03054, 0.01261),
    '4': ('D', 0.5, 0.53862, 0.90912, -0.01304, 0.01400),
    '5': ('L', 0.5, 0.53858, 1.02689, -0.01733, -0.00542),
    '6': ('N', 0.5, 0.49730, 1.02576, 0.00584, 0.01378),
    '7': ('L', 0.5, 0.55388, 1.05684, -0.04468, 0.01800),
    '8': ('N', 0.5, 0.55784, 1.01754, -0.03248, 0.01661),
    ':': ('L', 0.25, 0.26832, 0.95366, -0.01198, 0.00650),
    'A': ('N', 0.778, 0.75980, 1.05303, 0.01791, -0.00800),
    'B': ('D', 0.611, 0.63862, 0.95336, -0.01105, 0.00300),
    'C': ('L', 0.709, 0.75720, 1.05502, -0.02456, 0.00640),
    'D': ('L', 0.774, 0.81305, 1.05826, -0.01815, -0.00607),
    'E': ('N', 0.611, 0.56833, 1.04985, 0.02572, 0.00700),
    'F': ('N', 0.556, 0.52406, 1.04985, 0.02945, -0.01200),
    'G': ('L', 0.763, 0.82061, 1.08502, -0.01856, -0.00160),
    'H': ('D', 0.832, 0.90216, 0.95336, -0.03108, 0.02200),
    'I': ('N', 0.337, 0.32185, 1.03985, 0.00424, -0.00100),
    'L': ('L', 0.611, 0.64781, 1.06142, -0.00913, 0.01400),
    'M': ('L', 0.946, 0.97362, 1.04669, -0.01155, 0.01300),
    'P': ('N', 0.604, 0.57315, 1.04985, 0.02003, -0.00800),
    'R': ('N', 0.668, 0.68554, 1.05985, 0.01187, 0.00700),
    'S': ('L', 0.525, 0.60683, 1.07502, -0.05100, 0.00140),
    'T': ('L', 0.613, 0.61172, 1.05142, -0.00009, 0.00700),
    'W': ('D', 1.0, 0.98347, 0.96256, -0.00067, 0.01300),
    'a': ('L', 0.5, 0.48883, 0.96417, -0.00707, -0.00181),
    'c': ('L', 0.444, 0.45805, 0.98672, -0.01330, 0.01007),
    'd': ('D', 0.611, 0.62070, 0.90358, -0.01329, 0.00250),
    'e': ('L', 0.479, 0.50607, 1.00672, -0.01854, 0.00607),
    'f': ('L', 0.333, 0.34370, 0.99820, -0.00937, 0.00700),
    'g': ('L', 0.556, 0.54949, 1.06154, -0.01023, 0.04137),
    'h': ('L', 0.582, 0.57823, 0.99066, -0.00859, -0.00900),
    'i': ('N', 0.291, 0.29325, 0.99025, 0.00412, -0.00100),
    'k': ('N', 0.556, 0.55512, 1.03053, 0.01358, -0.00700),
    'l': ('N', 0.291, 0.28368, 1.06735, 0.00104, -0.00100),
    'm': ('D', 0.883, 0.91420, 0.87522, -0.02284, 0.01400),
    'n': ('D', 0.582, 0.62841, 0.88522, -0.02926, 0.01400),
    'o': ('N', 0.546, 0.54648, 1.04043, 0.00030, 0.01360),
    'p': ('N', 0.601, 0.58210, 1.06783, 0.00213, 0.02160),
    'r': ('N', 0.395, 0.35954, 1.01609, 0.01565, 0.00300),
    's': ('L', 0.424, 0.44637, 0.98672, -0.01346, 0.00607),
    't': ('D', 0.326, 0.35491, 0.84166, 0.00557, 0.01009),
    'u': ('D', 0.603, 0.62508, 0.85210, -0.00806, 0.00623),
    'v': ('L', 0.565, 0.50800, 1.00413, 0.01400, 0.02029),
    'x': ('L', 0.516, 0.50187, 0.98836, 0.00727, 0.01100),
    'y': ('L', 0.556, 0.54471, 1.07958, -0.00442, 0.02669),
    'ﬃ': ('N', 0.919, 0.96338, 1.03028, -0.01442, -0.00100),
}
KERN = {'rd': -0.018, 're': -0.018, 'Tr': -0.089, 'Wo': -0.092, 'RT': -0.036, 'A ': -0.055, 'Ta': -0.092, 'ro': -0.018}

# Task label origins are relative to the upper-left corner of each task.
TASKS = [
    ('metadata', 'pl', (32.612, 172.779, 149.715, 85.89), 33.481, [(5.76, 32.84, 'Metadata'), (14.48, 73.02, ' Prepare')]),
    ('coordinates', 'aie', (220.935, 173.149, 168.696, 85.89), 33.481, [(1.23, 34.51, 'Coordinate'), (14.96, 74.69, 'Compute')]),
    ('coefficients', 'aie', (456.619, 94.808, 163.081, 48.086), 33.481, [(9.16, 35.77, 'Compute')]),
    ('weight-schedule', 'aie', (663.16, 73.21, 157.861, 91.031), 33.481, [(7.33, 37.09, 'Workload'), (13.01, 77.26, 'Schedule')]),
    ('transform', 'pl', (456.639, 273.778, 161.024, 85.89), 33.481, [(33.2, 34.51, 'Apply'), (3.86, 74.69, 'Transform')]),
    ('pixel-schedule', 'pl', (663.16, 270.756, 157.861, 91.031), 33.481, [(7.33, 37.09, 'Workload'), (13.01, 77.26, 'Schedule')]),
    ('bilinear', 'aie', (923.571, 178.107, 208.003, 72.287), 33.481, [(46.29, 26.67, 'Bilinear'), (6.76, 66.85, 'Interpolation')]),
    ('gatherer', 'pl', (1183.944, 176.985, 126.066, 75.371), 26.785, [(32.18, 30.08, 'Data'), (8.09, 62.22, 'Gatherer')]),
    ('entropy-prepare', 'pl', (1488.941, 151.065, 137.851, 81.145), 33.481, [(8.7, 32.14, 'Entropy'), (11.75, 72.32, 'Prepare')]),
    ('mi', 'pl', (1818.925, 142.588, 62.251, 75.371), 26.785, [(13.93, 30.78, 'MI'), (4.78, 62.92, 'Eval')]),
]

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})

def group(parent, name):
    return element(parent,"g",id=name)

def rect(g,x,y,w,h,r,fill,stroke="ink",sw=None,dash=None):
    attrs = dict(x=x,y=y,width=w,height=h,rx=r,fill=PALETTE.get(fill,fill),
                 stroke=PALETTE[stroke],stroke_width=LAYOUT["stroke"] if sw is None else sw)
    if dash:
        attrs["stroke_dasharray"]=dash
    return element(g,"rect",**attrs)

def line(g,d,colour="ink",width=None,dash=None):
    attrs = dict(d=d,fill="none",stroke=PALETTE[colour],stroke_linejoin="round",
                 stroke_width=LAYOUT["stroke"] if width is None else width)
    if dash:
        attrs["stroke_dasharray"]=dash
    element(g,"path",**attrs)

def label(g, x, y, value, size=None):
    """Set an editable text line with the source face's advance and kerning."""
    size = size or LAYOUT["body"]
    node = element(g, "text", aria_label=value)
    previous = ""
    for char in value:
        x += size * KERN.get(previous + char, 0)
        previous = char
        if char == " ":
            x += size * 0.25
            continue
        if char in TYPE_METRICS:
            face, advance, width, height, dx, dy = TYPE_METRICS[char]
            span = element(node, "tspan", x=round(x + size*dx, 3),
                           y=round(y + size*dy, 3), font_family=FONTS[face],
                           font_size=round(size*height, 3),
                           textLength=round(size*width, 3), lengthAdjust="spacingAndGlyphs")
        else:
            advance = 0.55
            span = element(node, "tspan", x=x, y=y, font_family=FONTS["L"], font_size=size)
        span.text = char
        x += size * advance

def arrow(g,points,width=2.45,head=16,span=12):
    """An open-notched filled head, rotated with the final segment."""
    x,y=points[-1]
    px,py=points[-2]
    dx,dy=x-px,y-py
    length=(dx*dx+dy*dy)**.5
    inset=head*.60
    end=(x-inset*dx/length,y-inset*dy/length)
    line(g,"M"+" L".join(f"{a},{b}" for a,b in [*points[:-1],end]),width=width)
    element(g,"path",d=f"M0 0 L{-head} {-span/2} L{-head*.62} 0 L{-head} {span/2} Z",
            transform=f"translate({x} {y}) rotate({degrees(atan2(dy,dx))})")

def core(g,x,y,rx,ry,symbol,index):
    element(g,"ellipse",cx=x,cy=y,rx=rx,ry=ry,fill=PALETTE["aie"],
            stroke=PALETTE["ink"],stroke_width=3.5)
    if symbol == "IPE":
        # Offsets from each ellipse centre to its label and index baselines.
        placements = {
            125: (-36.905, 10.61, 10.545, 12.49),
            126: (-34.8, 10.14, 12.06, 11.76),
            127: (-34.8, 11.67, 11.27, 12.59),
            128: (-36.237, 10.90, 11.33, 10.46),
        }
        dx, dy, index_dx, index_dy = placements.get(index, (-27.8, 10.15, 20.4, 12.1))
        label(g, x+dx, y+dy, symbol, 31.807)
        label(g, x+index_dx, y+index_dy, str(index), 16.74 if index>=100 else 20.089)
    else:
        label(g,x-24.55,y+9.04,symbol,33.481)
        label(g,x+13.6,y+14.63,str(index),23.437)

def reduction(g,lower):
    g=group(g,"lower-reduction" if lower else "upper-reduction")
    if lower:
        leaves=[(936.445,299.671,125,44.249),(934.34,352.311,126,42.15),(934.34,404.951,127,42.15),(935.777,458.264,128,40.691)]
        pairs=[(1038.9,325.9),(1038.9,431.9)]
        root=(1127.98,378.944)
    else:
        leaves=[(939.6,-26,1,36),(939.6,25.8,2,36),(939.6,78.5,3,36),(939.481,131.16,4,35.748)]
        pairs=[(1037.5,-.6),(1037.5,105.4)]
        root=(1126.710,52.515)
    for i,(x,y,n,rx) in enumerate(leaves):
        a,b=pairs[i//2]
        start_dy = (0.51,5.32,-.354,3.874)[i]
        end_dx = (-32.31,-34.49,-29.51,-32.55)[i]
        end_dy = (-11.964,11.312,-13.857,9.914)[i]
        arrow(g,[(x+rx,y+start_dy),(a+end_dx,b+end_dy)])
        core(g,x,y,rx,(22.698 if n==128 else 22.026),"IPE",n)
    for i,(x,y) in enumerate(pairs):
        arrow(g,[(x+(26.89 if i==0 else 33.25),y+(15.86 if i==0 else -11.6)),
                 (root[0]+(-32.63 if i==0 else -29.99),root[1]+(-12.58 if i==0 else 15.17))])
        core(g,x,y,35.748,22.026,"RT",1)
    arrow(g,[(root[0]+33,root[1]),(root[0]+82,root[1])])
    core(g,*root,35.748,22.026,"RT",2)

# Parallel compute banks use two rails and show representative lanes only.
BANKS = [
    ("histogram",1313.596,1482.292,503.608,1323.436,1353.677,1463.716,[(28.062,2),(93.36,3),(284.401,14),(353.054,15),(418.351,16)],1368,189,1320.96,462.5),
    ("entropy",1646.926,1796.878,470.647,1653.742,1680.691,1791.018,[(29.726,1),(95.024,2),(286.065,7),(354.718,8)],1667,187,1663.97,410.44),
]

def bank(g,data):
    name,left,right,bottom,feed,box,collect,rows,dotx,doty,tx,ty=data
    g=group(g,name+"-bank")
    top,radius = (-70.97,28.11) if name=="histogram" else (-4.04,24.99)
    frame=rect(g,left,top,right-left,bottom-top,radius,"none","detail",dash="10.044 7.533")
    frame.set("stroke-dashoffset","8.8" if name=="histogram" else "3.8")
    y0,y1=rows[0][0],rows[-1][0]
    rail_top = -40 if name == "histogram" else y0
    line(g, f"M{feed},{rail_top} V{y1} M{collect},{rail_top} V{y1}")
    for y,n in rows:
        arrow(g,[(feed,y),(box,y)])
        line(g,f"M{box+84}, {y} H{collect}")
        rect(g,box,y-20.286,84.814,40.572,6.762,"pl")
        label(g,box+21.85,y+12.61,"PE",33.481)
        sub_x = 62.45 if name=="entropy" else (61.30 if n>=10 else 63.96)
        sub_y = {2:17.7,3:16.25,14:16.79,15:14.55,16:14.74,1:16.04,7:15.12,8:16.04}.get(n,16.04)
        label(g,box+sub_x,y+sub_y,str(n),13.392)
    for i in range(3):
        element(g,"circle",cx=dotx+i*(29.4 if name=="histogram" else 29),cy=doty,r=7)
    label(g,tx,ty,name.capitalize(),30.133)
    label(g,tx+(9.13 if name=="histogram" else -8.26),ty+36.16,"Compute",30.133)

def frames(g):
    line(g,"M22.976,-20 V414 M794.169,502.672 H1114.39 A69.53,69.53 0 0 0 1183.917,433.142 V-20","frame")
    line(g,"M1306.478,-20 V474.49 A34.87,34.87 0 0 0 1341.348,509.355 H1855.994 A34.87,34.87 0 0 0 1890.864,474.49 V-20","frame")
    for x,y,w,h,r,col,phase in [(395.134,23.698,462.906,144.89,24.15,"coeff",2.8),(397.2,259.9,463,142,23,"transform",1),
                          (886.992,-59.049,280.606,215.833,35.97,"detail",4),(888.3,269.4,280.6,216.1,36,"detail",3.8)]:
        frame=rect(g,x,y,w,h,r,"none",col,dash="10.044 7.533")
        frame.set("stroke-dashoffset",str(phase))
    for d in ["M888,137 L928,192","M1167,138 L1126,193","M888,304 L926,233","M1167,291 L1130,241"]:
        line(g,d,"guide",2.45,"18 6")

def wiring(g):
    arrow(g,[(182.326,215.724),(220.922,216.12)])
    line(g,"M389.631,216.094 H423.13")
    for y,end in [(118.8,456.6),(316.8,456.6)]:
        arrow(g,[(423.13,216.094),(423.13,y),(end,y)])
        arrow(g,[(617,y),(663,y-.2)])
    for y,h in [(118.7,197.2),(316.3,237.8)]:
        arrow(g,[(820,y),(872.8,y),(872.8,h),(923.4,h)],7.53,49,35)
    arrow(g,[(1131.574,214.25),(1186.145,213.855)],7.53,47.5,36)
    arrow(g,[(1247.373,315.627),(1246.977,252.356)],5,32.6,23.5)
    line(g,"M1310,214.8 H1323.4 M1626.4,191.8 H1653.7")
    arrow(g,[(1463.5,191.8),(1488.8,191.8)])
    arrow(g,[(1791,180.5),(1817.3,180.5)])

def legend(g):
    line(g,"M22.7,414 Q23,412.6 27,412.6 H790 Q794,412.6 794,416 V504.3","key")
    for x,y,col,title in [(21.9,419.9,"pl","FPGA Task"),(283.1,421.3,"aie","AIE Task")]:
        rect(g,x,y,71.7,41.5,6.5,col)
        label(g,99.46 if col=="pl" else 361.36,452.46 if col=="pl" else 450.19,title,26.785)
    element(g,"ellipse",cx=565.3,cy=444.6,rx=28.4,ry=17.1,fill=PALETTE["aie"],stroke="black",stroke_width=2.45)
    label(g,540.64,451.62,"AIE",23.437)
    label(g,579.64,452.51,"x",15.624)
    label(g,613.23,454.16,"AIE Core- ID x",26.785)
    label(g,50.99,499.56,"PE: Processing Element",26.785)
    label(g,350.65,499.71,"RT",26.785)
    label(g,383.94,509.75,"x :",17.856)
    label(g,406.54,499.71,"Reduction Tree - Level x",26.785)

def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(svg,"title").text="PeterPan system design"
    element(svg,"rect",width=w,height=h,fill=PALETTE["white"])
    clip=element(element(svg,"defs"),"clipPath",id="source-crop")
    element(clip,"rect",x=0,y=LAYOUT["crop_top"],width=w,height=h-LAYOUT["crop_top"])
    g=element(svg,"g",clip_path="url(#source-crop)")
    frames(group(g,"hardware-domains"))
    wiring(group(g,"data-streams"))
    reduction(g,False)
    reduction(g,True)
    for row in BANKS:
        bank(g,row)
    for name,colour,bounds,size,rows in TASKS:
        task=group(g,name)
        rect(task,*bounds,min(bounds[2:])/6,colour)
        for dx,dy,s in rows:
            label(task,bounds[0]+dx,bounds[1]+dy,s,size)
    titles=group(g,"annotations")
    label(titles,443.65,52.99,"Interpolation Coeﬃcients",33.481)
    label(titles,463.73,393.64,"Image Transformation",33.481)
    label(titles,1190.14,335.81,"Reference",26.785)
    legend(group(g,"legend"))
    ET.indent(svg)
    for node in svg.iter("text"):
        node.text = None
        for span in node:
            span.tail = None
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    main()
