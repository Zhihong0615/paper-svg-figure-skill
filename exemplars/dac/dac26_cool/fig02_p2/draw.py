"""Generate the paired oblique and section views of a 3.5D IC package."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000", "paper": "#ffffff", "substrate": "#a9d18e",
    "substrate_top": "#badaa4", "substrate_side": "#88a872",
    "glass": "#f2f2f2", "glass_front": "#efefef", "glass_side": "#c3c3c3",
    "die": "#a6caec", "die_top": "#bbd4ec", "die_front": "#a6caec",
    "die_side": "#87a0b7", "stack": "#f6c6ad", "base": "#f2aa84",
    "stack_top": "#f6d5c4", "base_top": "#f4c3a8", "stack_side": "#ca977c",
    "bump": "#afabab", "via": "#914f07", "rdl": "#f2f2f2",
    "trace": "#c86520", "interposer": "#d9d9d9", "lid": "#dbdbdb",
    "cold_plate": "#b8907b", "tim2": "#fe6b6b", "tim1": "#fe9898",
    "lmc": "#f4f6d6", "underfill": "#fee08c", "bump_edge": "#787575",
    "legend_edge": "#b9b9b9", "underfill_edge": "#d5bb72", "lmc_rim": "#e7eca6", "underfill_rim": "#fed666"
}
FONTS = {"family": "Nimbus Roman", "size": 31.2, "weight": "bold"}
LAYOUT = {
    "canvas": (923, 771), "substrate_3d": (62.6,249.1,526.9,48.5,191.9),
    "interposer_3d": (96.3,203.6,475.1,32.0,164.8),
    "logic_3d": (353,131.1,210.3,43.5,110.3),
    "base_3d": (155.5,162.7,148.2,11.7,79.7),
    "stack_3d": [(177.7,144.1,116.4,9.8,66.5),(177.7,129.5,116.4,9.8,66.5)],
    "package_bounds": (74.9,682.0), "section_bounds": (96,658.8),
    "micro_pitch": 17.52,
    "c4_centers": [126.4,165.4,204.1,242.9,281.6,320.4,359.3,398.2,
                   437,475.9,514.7,553.5,592.1,631]
}


def color(c):
    return PALETTE.get(c,c)


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return node(parent,'g',id=name)


def paint(fill, edge, width):
    return dict(fill=color(fill), stroke=color(edge), stroke_width=width)


def rect(g,x,y,w,h,fill,edge='ink',sw=1.4,**attrs):
    return node(g,'rect',x=x,y=y,width=w,height=h,**paint(fill,edge,sw),**attrs)


def poly(g,pts,fill,edge='ink',sw=1.4,**attrs):
    return node(g,'polygon',points=' '.join(f'{x:.3f},{y:.3f}' for x,y in pts),
                **paint(fill,edge,sw),**attrs)


def ellipse(g,x,y,rx,ry,fill='bump',edge='bump_edge',sw=1.35):
    node(g,'ellipse',cx=round(x,3),cy=round(y,3),rx=rx,ry=ry,**paint(fill,edge,sw))


def path(g,d,sw=1.4,edge='ink',**attrs):
    node(g,'path',d=d,**paint('none',edge,sw),**attrs)


def label(g,x,y,value,size=None):
    t=node(g,'text',x=x,y=y,font_size=size or FONTS['size'])
    t.text=value


def arrow(g,x,y,ex,ey):
    theta=math.atan2(ey-y,ex-x)
    bx,by=ex-8*math.cos(theta),ey-8*math.sin(theta)
    dx,dy=3.7*math.sin(theta),-3.7*math.cos(theta)
    path(g,f'M{x} {y} L{bx} {by}')
    poly(g,[(ex,ey),(bx+dx,by+dy),(bx-dx,by-dy)],'ink','none')


def prism(g,dim,colors,opacity=1):
    """Oblique extrusion. Origin is the front top left corner."""
    x,y,w,h,d=dim
    a,b=(x,y),(x+w,y)
    c,e=(x+w+d,y-d),(x+d,y-d)
    f,j,k=(x,y+h),(x+w,y+h),(x+w+d,y+h-d)
    for points,tone in zip(([a,b,c,e],[b,c,k,j],[a,b,j,f]),colors):
        poly(g,points,tone,fill_opacity=opacity)


def contact(g,x,y,r):
    """Rounded solder joint with its top interface visible through the die."""
    ellipse(g,x,y,r,r)
    ellipse(g,x,y-r*.26,r*.98,r*.61,'bump','bump_edge',1.15)


def perspective(g):
    prism(group(g,'carrier-3d'),LAYOUT['substrate_3d'],
          ('substrate_top','substrate_side','substrate'))
    bumps=group(g,'c4-array')
    for row in reversed(range(6)):
        for col in range(14):
            contact(bumps,110.6+34.58*col+32.94*row,229.1-31.62*row,11.6)
    posts=group(g,'embedded-vias')
    for x,y,cols,rows in [(163.8,173.5,10,6),(362.3,174.6,14,8)]:
        for row in reversed(range(rows)):
            for col in range(cols):
                px=x+col*15.35+row*15.38
                py=y-row*15.38
                rect(posts,px-5,py,10,36,'via','bump_edge',1,rx=4)
    prism(group(g,'silicon-interposer'),LAYOUT['interposer_3d'],
          ('glass','glass_side','glass_front'),.90)
    for name,key,cols,rows,first,tones in [
        ('stacked-chiplets','base_3d',10,6,163.8,('base_top','stack_side','base')),
        ('logic-chiplet','logic_3d',14,8,362.3,('die_top','die_side','die_front'))]:
        layer=group(g,name)
        dims=LAYOUT[key]
        for row in reversed(range(rows)):
            for col in range(cols):
                contact(layer,first+col*15.35+row*15.38,
                        dims[1]+dims[3]-row*15.38,5.1)
        prism(layer,dims,tones,.85)
        if key=='base_3d':
            for dim in LAYOUT['stack_3d']:
                for row in reversed(range(5)):
                    for col in range(8):
                        contact(layer,184.4+15.35*(col+row),dim[1]+dim[3]-15.35*row,4.9)
                prism(layer,dim,('stack_top','stack_side','stack'),.84)
    notes=group(g,'oblique-annotations')
    for x,y,s in [(19.6,129.1,'3D Stack'),(242.9,103.4,'Die'),(481.6,94.1,'Die'),
                  (280.1,197,'Base Die'),(421.9,230.9,'Interposer'),
                  (334.7,284.8,'Package Substrate'),(732.4,207.5,'Micro-bump'),
                  (732.4,268.3,'TSV'),(732.4,323.1,'C4 Bump'),(451.7,333.85,'(a)')]:
        label(notes,x,y,s)
    path(notes,'M166.4 96.4 Q159.6 96.4 159.6 100.8 V118 Q159.6 122.4 153 122.4 Q159.6 122.4 159.6 126.8 V144.6 Q159.6 149.1 166.4 149.1',2)
    rect(notes,588.1,144.8,9.8,35.5,'none','ink',1.9,rx=2,stroke_dasharray='7 4')
    for ends in [(229,162.8,260.9,186.4),(611.4,130.6,721.8,196.5),
                 (598.5,161.3,721.8,257.3),(569.3,237.6,721.8,312.2)]:
        arrow(notes,*ends)


def section(g):
    leg=group(g,'section-legend')
    for x,y,fill,edge,word in [(228.9,367,'lmc','legend_edge','LMC'),
                                (431.8,366.3,'underfill','underfill_edge','Underfill')]:
        rect(leg,x,y,69.3,37.3,fill,edge,1)
        rect(leg,x+1.1,y+1.1,67.1,35.1,"none",fill+"_rim",1.15)
        label(leg,x+77.4 if word=='LMC' else x+73.7,400.7,word)
    cold=group(g,'thermal-assembly')
    left,right=LAYOUT['package_bounds']
    x,end=LAYOUT['section_bounds']
    rect(cold,left,413.8,right-left,32.7,'cold_plate','none')
    rect(cold,left,446.5,right-left,30.9,'tim2')
    poly(cold,[(left,478.2),(right,478.2),(right,652.4),(672.1,652.4),
               (672.1,486.5),(84.9,486.5),(84.9,652.4),(left,652.4)],'lid','none')
    rect(cold,x,486.5,end-x,31.1,'tim1')
    die=group(g,'chiplet-section')
    rect(die,x,517.6,end-x,75.7,'lmc','legend_edge',.85)
    pitch=LAYOUT['micro_pitch']
    for left_edge,right_edge,top,base,first,n in [
        (155.5,303.3,534,542.4,168.3,8),(155.5,303.3,559.1,567.5,168.3,8),
        (138.5,320.5,584.1,593.4,150.7,10),(370.5,625.7,584.1,593.4,384.8,14)]:
        spread=0 if top==534 else 4.8
        poly(die,[(left_edge,top),(right_edge,top),(right_edge+spread,base),
                  (left_edge-spread,base)],'underfill','none')
        for i in range(n):
            ellipse(die,first+i*pitch,(top+base)/2,4.9,5.15)
    for lx,rx,top,bottom,fill in [(155.5,303.3,517.6,534,'stack'),(155.5,303.3,542.4,559.1,'stack'),
                                  (138.5,320.5,567.5,584.1,'base'),(370.5,625.7,517.6,584.1,'die')]:
        rect(die,lx,top,rx-lx,bottom-top,fill)
        if top in (542.4,567.5):
            for i in range(8):
                rect(die,166.7+i*pitch,top,3.0,bottom-top,'stack_side','ink',1)
    bumps=group(g,'section-c4-bumps')
    poly(bumps,[(96,631.8),(658.8,631.8),(669.7,652.5),(84.8,652.5)],'underfill','legend_edge',.6)
    for px in LAYOUT['c4_centers']:
        ellipse(bumps,px,642.6,11.7,12)
    metal=group(g,'section-interposer')
    rect(metal,x,593.4,end-x,13.7,'rdl')
    rect(metal,x,607.1,end-x,24.7,'interposer')
    for px in [126.8,166,203.6,242.7,281.4,320.3,358.1,397.2,436.1,473.9,512.7,551.4,590.6,631.4]:
        rect(metal,px-3,607.1,6,24.7,'via')
    # Fan-out traces connect a bump either to a via or to another bump.
    via_routes = [
        (150.7,126.8),(168.1,166),(185.6,166),(203.2,166),
        (220.6,242.7),(255.7,242.7),(437.4,436.1),(454.9,473.9),
        (490,473.9),(507.5,512.7),(525.2,551.4),(542.8,551.4),
        (578,590.6),(595.5,631.4),(612.8,631.4)
    ]
    for start,end_x in via_routes:
        path(metal,f'M{start} 594 V600.5 H{end_x} V606.5',1.4,'trace')
    for start,end_x,track_y in [(308.3,384.8,597.9),(290.8,402.2,601.6),(273.4,420,604.9)]:
        path(metal,f'M{start} 594 V{track_y} H{end_x} V594',1.4,'trace')
    rect(g,left,652.5,right-left,55.1,'substrate')
    notes=group(g,'section-annotations')
    for lx,ly,word in [(335.8,473.1,'TIM 2'),(334.4,513.4,'TIM 1'),(476.1,554.6,'Die'),
                       (427.4,691.3,'Package Substrate'),(747.4,423.4,'Cold Plate /'),
                       (747.4,454.3,'Heat sink'),(747.4,496.3,'Lid / Heat'),
                       (747.4,527.4,'Spreader'),(747.4,576.5,'RDL'),(747.4,620.1,'Interposer'),
                       (747.4,673.4,'C4 Bump'),(463.4,744.7,'(b)')]:
        label(notes,lx,ly,word)
    label(notes,82.1,560.1,'TSV',26)
    path(notes,'M665.9 597.2 Q672.6 597.2 672.6 601.2 V608.5 Q672.6 612.5 679 612.5 Q672.6 612.5 672.6 616.5 V623.7 Q672.6 627.9 665.9 627.9',1.9)
    for ends in [(143,550.7,166.5,550.7),(682,430.4,736.4,431.2),(682,504.2,736.7,504.2),
                 (647.2,599.7,736.7,565),(678.8,612.5,736.5,608.9),(643,642.2,736.7,662)]:
        arrow(notes,*ends)


def main():
    w,h=LAYOUT['canvas']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),
                   viewBox=f'0 0 {w} {h}',**{'font-family':FONTS['family'],'font-weight':FONTS['weight']})
    rect(svg,0,0,w,h,'paper','none')
    perspective(group(svg,'oblique-view'))
    section(group(svg,'cross-section'))
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'),encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    main()
