"""Generate the two calibrated power-versus-runtime plots in HIPPO Figure 5."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000", "trace": "#FFA500",
           "measurement": "#87CEEB", "average": "#007F00", "legend_edge": "#CCCCCC"}
FONTS = {"family": "DejaVu Sans", "axis": 27.8, "legend": 23.2}
LAYOUT = {"width": 1081, "height": 416, "top": 20.64, "bottom": 299.5,
          "tick_baseline": 329.0, "runtime_baseline": 361.0, "panel_baseline": 392.0,
          "marker_radius": 4.46, "stroke": 3.48, "sample_period": 0.5}
DASH = {"stroke": PALETTE["average"], "stroke_width": LAYOUT["stroke"],
        "stroke_dasharray": "12.94 5.56"}

@dataclass(frozen=True)
class Panel:
    name: str
    left: float
    right: float
    zero_x: float
    pixels_per_second: float
    reference_power: float
    reference_y: float
    pixels_per_mw: float
    ticks: tuple
    mean: float
    levels: tuple  # Approximate digitized mW. Each level spans two samples.

PANELS = (
    Panel("a",95.94,531.47,110.78,10.0247,10,137.34,23.76,
          (4,6,8,10,12,14),10.023,
          (7.62,9.82,12.18,12.18,11.85,11.53,3.70,9.50,8.26,10.84,
           13.04,10.78,7.31,6.29,10.15,9.82,9.82,8.81,10.84,11.17,
           8.48,9.82,12.51,6.29,12.18,11.53,8.48,7.62,9.82,11.48,
           11.85,8.48,10.15,10.15,7.94,10.15,10.15,10.84,14.05,14.37)),
    Panel("b",642.31,1060.15,656.55,9.616,114,145.0,26.45,
          (110,112,114,116,118),113.476,
          (116.07,111.85,109.82,112.87,115.63,113.43,111.85,113.43,115.63,110.83,
           108.64,109.26,118.22,110.83,112.87,111.85,112.87,112.41,116.07,115.05,
           117.10,116.65,113.43,117.65,114.05,110.83,114.05,111.29,109.71,111.29,
           114.05,114.00,114.05,111.85,116.07,111.85,111.29,117.10,115.63,117.65))
)

def element(parent, tag, **attrs):
    def value(v):
        return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v,float) else str(v)
    return ET.SubElement(parent, tag, {k.replace("_","-"): value(v) for k,v in attrs.items()})

def label(parent, x, y, content, size=None, anchor="middle", **attrs):
    element(parent, "text", x=x, y=y, text_anchor=anchor, font_family=FONTS["family"],
            font_size=size or FONTS["axis"], **attrs).text = str(content)

def line(parent, x1, y1, x2, y2, **attrs):
    return element(parent,"line",x1=x1,y1=y1,x2=x2,y2=y2,**attrs)

def legend(parent, p):
    g = element(parent,"g",id=f"legend-{p.name}")
    x = 282.65 if p.name=="a" else 808.8
    element(g,"rect",x=x,y=267.52,width=p.right-11.65-x,height=27.2,rx=4.2,
            fill=PALETTE["paper"],stroke=PALETTE["legend_edge"],stroke_width=.82)
    line(g,x+2.5,279.5,x+49.2,279.5,**DASH)
    label(g,x+(54.7 if p.name=="a" else 56),288.15,"avg.",FONTS["legend"],"start")
    element(g,"circle",cx=x+(135.15 if p.name=="a" else 136.4),cy=281.55,r=LAYOUT["marker_radius"],fill=PALETTE["measurement"])
    label(g,x+(164.25 if p.name=="a" else 166.75),288.15,"meas.",FONTS["legend"],"start")

def draw_panel(root,p):
    def x(t): return p.zero_x+t*p.pixels_per_second
    def y(mw): return p.reference_y-(mw-p.reference_power)*p.pixels_per_mw
    g=element(root,"g",id=f"design-{p.name}")
    axes=element(g,"g",id=f"axes-{p.name}")
    top,bottom=LAYOUT["top"],LAYOUT["bottom"]
    center=(p.left+p.right)/2
    element(axes,"rect",x=p.left,y=top,width=p.right-p.left,height=bottom-top,
            fill="none",stroke=PALETTE["ink"],stroke_width=.94)
    for t in range(0,41,5):
        line(axes,x(t),bottom,x(t),bottom+4.2,stroke=PALETTE["ink"],stroke_width=.87)
        label(axes,x(t),LAYOUT["tick_baseline"],t)
    for mw in p.ticks:
        line(axes,p.left-4.2,y(mw),p.left,y(mw),stroke=PALETTE["ink"],stroke_width=.87)
        label(axes,p.left-8.25,y(mw)+10.6,mw,anchor="end")
    label(axes,center,LAYOUT["runtime_baseline"],"Runtime (s)")
    label(axes,0,0,"Power (mW)",transform=f"translate({41.9 if p.name=='a' else 569.9} {(top+bottom)/2}) rotate(-90)")
    label(g,center,LAYOUT["panel_baseline"],f"({p.name})")
    series=element(g,"g",id=f"measurements-{p.name}")
    points=[(x((2*i+j)*LAYOUT["sample_period"]),y(mw))
            for i,mw in enumerate(p.levels) for j in (1,2)]
    element(series,"polyline",points=" ".join(f"{px:.3f},{py:.3f}" for px,py in points),
            fill="none",stroke=PALETTE["trace"],stroke_width=LAYOUT["stroke"],stroke_linejoin="round")
    for px,py in points:
        element(series,"circle",cx=px,cy=py,r=LAYOUT["marker_radius"],fill=PALETTE["measurement"])
    line(g,points[0][0],y(p.mean),points[-1][0],y(p.mean),id=f"mean-{p.name}",**DASH)
    legend(g,p)

def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),viewBox=f"0 0 {w} {h}")
    element(root,"title").text="Dynamic power measurements over time for two FPGA designs"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    for panel in PANELS:
        draw_panel(root,panel)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)

if __name__=="__main__":
    main()
