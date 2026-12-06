"""Generate the editable accuracy ablation chart with Python's standard library."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#bfbfbf",
               tiny="#9eafc4", small="#4a98a0", base="#3e5e7e")
FONTS = dict(family="Lato", numeric="DejaVu Sans", axis=19.45, category=20.2, value=17.14, title=20.3, legend=22)
LAYOUT = dict(width=881, height=571, right=858.8, frame=2.8, outline=2.25,
              legend=(75.65, 21.65, 782.95, 30.25))
SERIES = (("ViM-t", "tiny"), ("ViM-s", "small"), ("ViM-b", "base"))
CATEGORIES = (("W/o Act.", "Smooth"), ("Static Act.", "Quant."),
              ("Per-tensor Act.", "Quant."), ("FP16 Head",), ("Ours",))
PANELS = [
    dict(id="top-1", title="Top-1 Accuracy (%)", left=79.1, top=80.2,
         bottom=251.8, minimum=50,maximum=90,tick_step=10,dash_offset=-0.2, title_y=72.9, label_y=276.1,
         values=[(73.2,79.4,81.5),(69.1,79.1,81.5),(68.4,78.7,80.7),
                 (74.2,80.0,81.7),(74.2,79.9,81.7)]),
    dict(id="top-5", title="Top-5 Accuracy (%)", left=91.8, top=332.9,
         bottom=502.95, minimum=60,maximum=100,tick_step=10,dash_offset=0.3, title_y=326.9, label_y=527.1,
         values=[(91.2,94.6,95.5),(91.4,94.7,95.6),(88.0,94.0,95.3),
                 (92.0,94.9,95.7),(92.0,94.8,95.6)])]


def element(parent, tag, **attrs):
    def fmt(v):
        return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v,float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_","-"):fmt(v) for k,v in attrs.items()})


def rect(parent, x, y, w, h, fill, stroke_width=0):
    return element(parent,"rect",x=x,y=y,width=w,height=h,fill=fill,
                   stroke=PALETTE["ink"],stroke_width=stroke_width,stroke_linejoin="round")


def label(parent, x, y, content, role, scale=1, angle=0, anchor="middle", **attrs):
    transform = f"translate({x:.3f} {y:.3f}) rotate({angle}) scale({scale} 1)"
    element(parent,"text",transform=transform,text_anchor=anchor,
            font_size=FONTS[role],**attrs).text = content


def legend(root):
    group = element(root,"g",id="legend")
    rect(group,*LAYOUT["legend"],"none",LAYOUT["frame"])
    for (name,color), x in zip(SERIES,(215.65,430.7,647.15)):
        entry = element(group,"g",id="key-"+color)
        rect(entry,x,29.7,13.2,13.6,PALETTE[color],2.3)
        label(entry,x+18.85,42.9,name,"legend",1.009,anchor="start")


def panel(root, p):
    group = element(root,"g",id=p["id"])
    left,top,bottom = (p[k] for k in ("left","top","bottom"))
    width,height = LAYOUT["right"]-left,bottom-top
    def y(value):
        return bottom-(value-p["minimum"])*height/(p["maximum"]-p["minimum"])
    ticks = element(group,"g",id=p["id"]+"-ticks")
    for value in range(p["minimum"],p["maximum"]+1,p["tick_step"]):
        yy=y(value)
        if top < yy < bottom:
            element(ticks,"line",x1=left,y1=yy,x2=LAYOUT["right"],y2=yy,
                    stroke=PALETTE["grid"],stroke_width=2.2,stroke_dasharray="2.24 2.24",stroke_dashoffset=p["dash_offset"])
        label(ticks,left-20.64,yy+5.94,f"{value}%","axis",0.894,anchor="end",font_family=FONTS["numeric"])
    label(group,477.74,p["title_y"],p["title"],"title",1.141,font_weight="bold",font_style="italic")
    stride=width/len(CATEGORIES)
    bar_width=0.6*stride/len(SERIES)
    for i,(lines,values) in enumerate(zip(CATEGORIES,p["values"])):
        cluster=element(group,"g",id=f'{p["id"]}-condition-{i+1}')
        center=left+stride*(i+.5)
        for j,((_,color),value) in enumerate(zip(SERIES,values)):
            bar=element(cluster,"g",id=f'{p["id"]}-{i+1}-{color}')
            mid=center+(j-(len(SERIES)-1)/2)*bar_width
            rect(bar,mid-bar_width/2,y(value),bar_width,bottom-y(value),
                 PALETTE[color],LAYOUT["outline"])
            label(bar,mid-6.52,bottom-38.41,f"{value:.1f}%","value",0.921,90,font_family=FONTS["numeric"],fill=PALETTE["paper"])
        for line_no,line in enumerate(lines):
            scale = {"W/o Act.":1.024, "Smooth":1.043, "Static Act.":1.017,
                     "FP16 Head":0.972,"Ours":1.026, "Quant.":1.046}.get(line,1.03)
            label(cluster,center-0.4,p["label_y"]-0.15+21*line_no,line,"category",scale)
    rect(group,left,top,width,height,"none",LAYOUT["frame"])


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    root.set("font-family",FONTS["family"])
    rect(root,0,0,w,h,PALETTE["paper"])
    legend(root)
    for p in PANELS:
        panel(root,p)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
