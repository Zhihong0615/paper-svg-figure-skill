"""Editable vector reconstruction of EagerlyElastic, Figure 5. Units are pixels."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import hypot

PALETTE = dict(ink="#000000", paper="#ffffff", purple="#e3abe7", blue="#d9e7fb",
               green="#d5e7d4", peach="#ffe6cc", pink="#f7cdcc")
FONTS = dict(family="Liberation Sans", gate=15.4, port=21.95, title=25.65, note=23.07)
LAYOUT = dict(width=1037, height=1226, wire=3.84, outline=2.56, head=15.36,
              frames={
                  "E-before": (47.25,22.15,317.69,260.53,28.8),
                  "E-after": (47.25,311.78,318.96,444.97,16),
                  "F-before": (38.29,512.61,322.81,760.69,29),
                  "F-after": (44.71,807.81,302.29,1012.85,25),
                  "G-before": (360.56,22.15,660.44,514.03,24),
                  "G-after": (356.77,573.50,656.62,957.97,24),
                  "H-before": (692.53,25.67,1014.19,347.61,23),
                  "H-after": (689.35,403.50,1008.44,785.39,19)})
INK = PALETTE["ink"]
WHITE = PALETTE["paper"]


def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def group(parent, name):
    return el(parent, "g", id=name)


def label(parent, x, y, value, size, bold=True):
    t = el(parent, "text", x=x, y=y, font_family=FONTS["family"], font_size=size,
           text_anchor="middle", font_weight="bold" if bold else "normal")
    t.text = value


def box(parent, bounds, radius, color, stroke, **extra):
    x,y,r,b = bounds
    return el(parent,"rect",x=x,y=y,width=round(r-x,3),height=round(b-y,3),
              rx=radius,fill=color,stroke=INK,stroke_width=stroke,**extra)


class Circuit:
    """Panel with wires painted behind independently editable gate groups."""
    def __init__(self, root, name):
        self.name = name
        self.panel = group(root, name)
        *bounds,radius = LAYOUT["frames"][name]
        box(self.panel,bounds,radius,WHITE,LAYOUT["wire"])
        self.edges = group(self.panel,name+"-edges")
        self.nodes = group(self.panel,name+"-nodes")
        self.labels = group(self.panel,name+"-labels")

    def gate(self, text, color, x,y,r,b, bubble=None, dash=False):
        g = group(self.nodes,f"{self.name}-{text.strip('.').replace(' ','-')}-{len(self.nodes)+1}")
        box(g,(x,y,r,b),5.5,PALETTE[color],LAYOUT["outline"],
            **({"stroke_dasharray":"7.68 7.68"} if dash else {}))
        baseline_offset = 4.6 if color == "blue" or text in ("Mux", "AND") else 5.2
        label(g,(x+r)/2,(y+b)/2+baseline_offset,text,FONTS["gate"])
        if bubble:
            el(g,"circle",cx=bubble[0],cy=bubble[1],r=6.6,fill=WHITE,
               stroke=INK,stroke_width=LAYOUT["outline"])

    def wire(self,*coords,arrow=True):
        """Orthogonal or slightly slanted polyline ending at the arrow tip."""
        pts = list(zip(coords[::2],coords[1::2]))
        if arrow:
            (u,v),(x,y) = pts[-2:]
            n = hypot(x-u,y-v)
            dx,dy = (x-u)/n,(y-v)/n
            h = LAYOUT["head"]
            a,b = x-h*dx,y-h*dy
            pts[-1] = (a+dx,b+dy)
            el(self.edges,"polygon",points=f"{x},{y} {a-dy*h/2},{b+dx*h/2} {a+dy*h/2},{b-dx*h/2}")
        el(self.edges,"polyline",points=" ".join(f"{x},{y}" for x,y in pts),
           fill="none",stroke=INK,stroke_width=LAYOUT["wire"])

    def bridge(self,x,y):
        """Semicircular crossover in a horizontal wire."""
        el(self.edges,"path",d=f"M{x-7.7} {y} a7.7 7.7 0 0 1 15.4 0",
           fill="none",stroke=INK,stroke_width=LAYOUT["wire"])

    def ports(self,baseline,**ports):
        for name,x in ports.items():
            label(self.labels,x,baseline,name,FONTS["port"])

    def tf(self,y,t,f):
        for name,x in (("T",t),("F",f)):
            label(self.labels,x,y,name,FONTS["gate"])


def rewrite_e(root):
    c = Circuit(root,"E-before")
    c.ports(43,A=106.5,B=180.4)
    c.ports(248,C=213.8)
    c.gate("Fork","paper",80.7,70.7,132,109.2)
    c.gate("Supp.","purple",154.5,107.4,205.8,145.9,(148,127.5))
    c.gate("False","paper",221,95.6,272.2,134,dash=True)
    c.gate("Mux","peach",149.1,168.3,277.3,206.7)
    c.tf(165,197,230.5)
    c.wire(106.7,47.8,106.7,71.5)
    c.wire(180.3,47.8,181,108.3)
    c.wire(94.1,109,94.1,188.1,149.8,188.1)
    c.wire(119.6,109,119.6,128.1,142.3,128.1)
    c.wire(180.8,146,181.5,169)
    c.wire(245.8,134,245.8,169)
    c.wire(213.6,207,214.1,232.6)
    c = Circuit(root,"E-after")
    c.ports(335.2,A=149.9)
    c.ports(337,B=214.2)
    c.ports(435.2,C=182)
    c.gate("AND","green",117.8,361.6,245.8,400.0)
    c.wire(150,342,150.4,362.3)
    c.wire(214.1,342,214.1,362.3)
    c.wire(182.4,400,182.4,419.3)


def rewrite_f(root):
    c = Circuit(root,"F-before")
    c.ports(541.1,A=92,B=184,C=262.6)
    c.ports(748,D=92.3)
    c.gate("Fork","paper",157.6,567,208.8,605.5)
    c.gate("Supp.","purple",66,605.6,117.2,644,(123.8,625.1))
    c.gate("Supp.","purple",236.4,605.6,287.6,644,(229.9,625.1))
    c.gate("Supp.","blue",66,664.6,117.2,703.1,(123.8,685.6))
    c.wire(92.1,546.7,93,606.3)
    c.wire(183.3,546.7,183.4,567.8)
    c.wire(261.2,546.7,262.4,606.3)
    c.wire(170.9,605,170.9,625.5,130.3,625.5)
    c.wire(196.6,605,196.6,625.5,223.5,625.5)
    c.wire(92.2,644,92.2,665.3)
    c.wire(262.5,644,262.5,685.9,130.4,685.9)
    c.wire(92.2,703,92.2,727.9)
    c = Circuit(root,"F-after")
    c.ports(830,A=84.2,B=175.4,C=251.3)
    c.ports(998,D=85)
    c.gate("AND","green",137,861.4,290.7,899.8)
    c.gate("Supp.","green",58.1,919,109.4,957.5,(116,939.5))
    c.wire(83.1,843.5,84.3,919.7)
    c.wire(175.6,838.3,175.8,862)
    c.wire(252.2,838.3,252.5,862)
    c.wire(214.4,900,214.4,940.1,122.6,940.1)
    c.wire(84.2,957.5,84.4,982.2)


def controller(c,x,y,mux_x,mux_y):
    """Fork/NOT feedback circuit shared by the two stages of rewrite G."""
    c.gate("Fork","paper",x,y,x+51.2,y+38.4)
    c.gate("NOT","blue",x+3.8,y+65.2,x+48.8,y+97.3)
    c.wire(x+26.2,y+38.4,x+26.4,y+65.9)
    c.wire(x+26.6,y+97.3,x+26.6,y+109.7,x-12.3,y+109.7)
    c.wire(x+13.2,y+38.4,x+13.2,y+48.5, mux_x+77.4,y+48.5)
    c.wire(x+38.8,y+38.4,x+38.8,y+49.4,x+64.8,y+49.4,x+64.8,mux_y+20.0,mux_x+154.1,mux_y+20.0)


def rewrite_g(root):
    c = Circuit(root,"G-before")
    c.ports(50.1,A=409.8,B=487,C=563.8,D=622.9)
    c.ports(492,D=448.5)
    c.gate("Supp.","purple",384.6,111.2,435.8,149.6,(442.6,129.5))
    c.gate("Supp.","purple",461.6,149.7,512.8,188.1,(519.6,168.8))
    c.gate("Supp.","purple",538.4,197.6,589.7,236.1,(596.4,217))
    c.gate("Fork","paper",596.7,79,647.9,117.4)
    c.gate("Supp.","blue",384.6,286.3,435.8,324.7,(442.6,305.6))
    c.gate("Supp.","blue",461.6,347.6,512.8,386.1,(519.6,366.8))
    c.gate("Mux","peach",371.8,405.2,525.8,443.7)
    c.tf(403.2,425.1,472.7)
    for x,a,y in [(410.7,411.7,111.8),(487.8,488.7,150.3),(564.5,565.3,198.3),(622.9,622.9,79.7)]:
        c.wire(x,56,a,y)
    c.wire(610.1,117.5,610.1,129.8,572.6,129.8,arrow=False)
    c.bridge(564.9,129.8)
    c.wire(557.3,129.8,495.8,129.8,arrow=False)
    c.bridge(488.1,129.8)
    c.wire(480.4,129.8,449.3,129.8)
    c.wire(622.9,117.5,622.9,169.5,572.6,169.5,arrow=False)
    c.bridge(564.9,169.5)
    c.wire(557.2,169.5,526.3,169.5)
    c.wire(635.8,117.5,635.8,217.6,603,217.6)
    c.wire(411,149.6,411,286.9)
    c.wire(487.8,188.1,487.8,348.3)
    c.wire(565,236.1,565,258.6)
    controller(c,538.6,257.9,371.8,405.2)
    c.wire(411,324.7,411,405.9)
    c.wire(487.8,386.1,487.8,405.9)
    c.wire(449.2,443.7,449.2,470.1)
    c = Circuit(root,"G-after")
    c.ports(603.2,A=411.5,B=488.5,C=565.3,D=626.8)
    c.ports(938,D=449.7)
    c.gate("Supp.","blue",385,664.1,436.3,702.6,(443,683.4))
    c.gate("Supp.","blue",461.9,725.6,513.2,764.1,(520,744.8))
    c.gate("Mux","peach",372.2,783.1,526.2,821.6)
    c.gate("Supp.","purple",423.6,848,474.8,886.4,(481.5,868))
    c.tf(781.1,427.3,470.8)
    c.wire(411.4,621.3,411.4,664.8)
    c.wire(488,621.3,488.6,726.3)
    c.wire(565,613.4,565.2,636.6)
    controller(c,538.9,635.8,372.2,783.1)
    c.wire(411.4,702.6,411.4,783.8)
    c.wire(488.4,764.1,488.4,783.8)
    c.wire(449.7,821.6,449.7,848.7)
    c.wire(626.6,614.5,626.6,868.2,488.2,868.2)
    c.wire(449.7,886.4,449.7,916)


def loop(c,x,y,rail_x,top,bottom):
    """Three pink gates and return wire of the feedback loop."""
    c.gate("NOT","pink",x,y,x+44.9,y+32.1)
    c.gate("Init. F","pink",x-3.8,y+58.3,x+47.5,y+96.7)
    c.gate("Fork","pink",x-3.8,y+117.1,x+47.5,y+155.5)
    center=x+22.9
    c.wire(center,y+32.1,center,y+59)
    c.wire(center,y+96.7,center,y+117.8)
    c.wire(x+35.6,y+155.5,x+35.6,bottom,rail_x,bottom,rail_x,top,
           center,top,center,y+0.7)


def rewrite_h(root):
    c = Circuit(root,"H-before")
    c.ports(61,A=735.5,B=822.4,C=885.3)
    c.ports(325,E=775.3)
    c.gate("Supp.","purple",709.6,132.5,760.8,171,(767.6,153.5))
    c.gate("Supp.","purple",795.3,179.7,846.6,218.1,(853.3,199.1))
    c.gate("Fork","paper",852.1,97,918.7,135.4)
    c.gate("Mux","peach",707,243.2,846.7,281.6)
    c.tf(241,750.4,805.4)
    c.wire(735.8,72.1,736.3,133.2)
    c.wire(821.7,73.4,822.2,180.4)
    c.wire(885.6,72.1,885.9,97.7)
    c.wire(869.4,135.4,869.4,153.8,829.8,153.8,arrow=False)
    c.bridge(822.1,153.8)
    c.wire(814.4,153.8,774.3,153.8)
    c.wire(902.9,135.4,902.9,199.6,860,199.6)
    c.wire(735.8,171,735.8,241.5)
    c.wire(821.9,218.1,821.9,241.5)
    loop(c,929.7,96.3,995.7,72.5,266.0)
    c.wire(939.4,251.8,939.4,263,847.4,263)
    c.wire(777.3,281.6,777.3,305.7)
    c = Circuit(root,"H-after")
    c.ports(496.2,C=854.5)
    c.ports(592.1,A=723.9,B=774.1)
    c.ports(775.1,D=749.9)
    c.gate("Fork","paper",821,531.1,887.6,569.6)
    c.gate("Mux","purple",822.3,595.2,886.4,633.6)
    c.gate("Mux","peach",700.5,632.5,794,671)
    c.gate("Supp.","purple",723.5,693.9,774.8,732.4,(783.1,713.2))
    c.tf(594.3,849.5,860.5)
    c.tf(630.4,737.5,757.3)
    c.wire(854.8,506,855.1,531.8)
    c.wire(838.5,569.6,838.5,595.9)
    c.wire(871.8,569.6,871.8,595.9)
    c.wire(724.8,600,725,633.2)
    c.wire(772.1,602,772,633.2)
    loop(c,927.5,441.7,993.4,418.1,611.6)
    c.wire(937.1,597.2,937.1,614.9,887.1,614.9)
    c.wire(949.8,597.2,949.8,652.5,862.6,652.5,arrow=False)
    c.bridge(855,652.5)
    c.wire(847.3,652.5,794.7,652.5)
    c.wire(854.9,633.6,854.9,713.6,790,713.6)
    c.wire(750,671,750,694.6)
    c.wire(750,732.4,750,757.6)


# Caption positions are center x and successive text baselines.
NOTES = [
    ("E",182.5,466.1,[(166.55,489,"Context: #A == #B")]),
    ("F",177.9,1044.1,[(176.15,1065.95,"Context: #A == #C")]),
    ("G",506.65,989.05,[(510,1015.1,"Context:#A == #B == #C == #D"),
                       (508.55,1050.95,"Allows eager execution to"),
                       (508.55,1079.05,"continue past an unrelated"),
                       (508.55,1106.05,"non-eagerly-executed mux")]),
    ("H",847.4,819.1,[(847.65,847,"Context: #A == #B == #C"),
                       (845.6,888.1,"Allows eager execution to"),
                       (845.6,915.9,"continue past an unrelated"),
                       (845.6,942.9,"eager-executed mux")])]
FOOTNOTE = [(854.65,1029.85,"Rewrite F and Rewrite G"),(854.65,1057.95,"increase the"),
            (854.65,1084.95,"applicability of Rewrite D"),(853.4,1126.1,"Allows eager execution of"),
            (853.4,1154.05,"loop re-entry, even if the loop"),(853.4,1181.05,"has multiple exits")]


def draw():
    w,h = LAYOUT["width"],LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                      viewBox=f"0 0 {w} {h}")
    el(root,"rect",width=w,height=h,fill=WHITE)
    rules=group(root,"section-dividers")
    for x,y,r,b in [(340.8,21.6,340.8,1205.6),(677.8,21.6,677.8,1205.6),
                    (340.8,500.8,20.4,500.8),(1013,982.8,692,982.8)]:
        el(rules,"line",x1=x,y1=y,x2=r,y2=b,stroke=INK,stroke_width=5.12,
           stroke_dasharray="15.36 15.36")
    for rewrite in (rewrite_e,rewrite_f,rewrite_g,rewrite_h):
        rewrite(root)
    arrows=group(root,"rewrite-arrows")
    for x,y in [(183.7,265),(173.6,765.5),(509,519.6),(848.3,354.1)]:
        el(arrows,"path",d=f"M{x-3.84} {y} h7.68 v14.1 l11.2 -5.7 l-15.04 30.2 l-15.04 -30.2 l11.2 5.7Z")
    captions=group(root,"captions")
    for name,x,y,lines in NOTES:
        g=group(captions,f"caption-{name}")
        label(g,x,y,"Rewrite "+name,FONTS["title"])
        for cx,baseline,s in lines:
            label(g,cx,baseline,s,FONTS["note"],False)
    for x,y,s in FOOTNOTE:
        label(captions,x,y,s,FONTS["note"],False)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    draw()
