"""Draw Figure 7's paired KV-cache schedules using editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", orange="#f1a226", gray="#b8b8b8",
               muted="#333333", contention="#ff0000")
FONTS = dict(text="Nimbus Roman", times="Liberation Serif", digits="DejaVu Serif", math="DejaVu Math TeX Gyre")
LAYOUT = dict(width=1822, height=659, row_y=(217.22, 321.86, 447.25),
              pitch=38.32, tile_w=34.84, tile_h=69.74, radius=4.8, round_gap=3.52)
ADDRESSES = "0123456789abcdef"
GRAY_CELLS = ("3458bc", "279ac")
PANELS = [
    dict(id="valid", x=227.43, channels="0122013011230301",
         label_offsets=(3.2,-.6,1.2),
         rounds=("01234", "67958", "adefbc"), highlights=((2,1),(6,2),(10,1),(15,1))),
    dict(id="invalid", x=1063.84, channels="0122013011230301",
         label_offsets=(2.8,4.2,1.2,-.6,.8,1.5),
         rounds=("012","3456","78","9ab","cd","ef"), highlights=((2,1),(7,1),(9,2),(12,1))),
]
# Optical offsets, baseline, point size (SVG pixels), and width correction for
# the sixteen address glyphs. Each stays a single editable text object.
GLYPHS = {
    "0": ("times", 1.95, 48.86, 49.62, 0.9767),
    "1": ("times", 2.41, 48.03, 48.78, 0.9441),
    "2": ("math", 1.14, 48.29, 43.5, 0.9616),
    "3": ("math", 1.32, 48.3, 43.85, 0.8924),
    "4": ("digits", 2.15, 48.66, 42.47, 0.9652),
    "5": ("digits", 1.88, 48.44, 43.17, 0.8915),
    "6": ("math", 1.53, 48.66, 44.5, 0.8837),
    "7": ("times", 2.62, 49.53, 48.81, 0.9094),
    "8": ("text", 1.07, 47.88, 46.99, 1.1266),
    "9": ("digits", 1.65, 48.54, 44.18, 0.8915),
    "a": ("times", 2.18, 47.91, 45.29, 1.0379),
    "b": ("times", 5.62, 49.51, 46.96, 0.9161),
    "c": ("times", 5.91, 48.02, 45.52, 1.0428),
    "d": ("times", 2.06, 50.01, 47.13, 1.0326),
    "e": ("times", 5.97, 47.76, 46.55, 1.062),
    "f": ("text", 11.16, 46.92, 50.38, 0.8458),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, content, x, y, size, *, family="text", anchor="middle",
          stretch=1, italic=False, color="ink"):
    node = element(parent, "text", transform=f"translate({x:.2f} {y:.2f}) scale({stretch:.4f} 1)",
                   font_family=FONTS[family], font_size=size, text_anchor=anchor,
                   font_style="italic" if italic else "normal", fill=PALETTE[color])
    node.text = content


def tile(parent, ch, x, y, gray):
    element(parent,"rect",x=x,y=y,width=LAYOUT["tile_w"],height=LAYOUT["tile_h"],
            rx=LAYOUT["radius"],fill=PALETTE["gray" if gray else "orange"])
    font,dx,dy,size,stretch = GLYPHS[ch]
    tone = "muted" if ch in "34bc" else "ink"
    label(parent,ch,x+dx,y+dy,size,family=font,stretch=stretch,anchor="start",
          italic=ch in "abcdef",color=tone)


def polygon(parent, points):
    element(parent,"polygon",points=" ".join(f"{x:.2f},{y:.2f}" for x,y in points))


def span_arrow(parent,l,r,y):
    # Double-ended span with indented arrowheads.
    element(parent,"line",x1=l+12,x2=r-12,y1=y,y2=y,stroke=PALETTE["ink"],stroke_width=3.7)
    for x,d in [(l,1),(r,-1)]:
        polygon(parent,[(x,y),(x+d*24,y-8),(x+d*19,y),(x+d*24,y+8)])


def brace(parent,l,r,y):
    mid=(l+r)/2
    d=(f"M {l} {y} v 5 q 0 8 13 8 H {mid-12} q 12 0 12 6 v 7 "
       f"v -7 q 0 -6 12 -6 H {r-13} q 13 0 13 -8 v -5")
    element(parent,"path",d=d,fill="none",stroke=PALETTE["ink"],stroke_width=3.4)


def row_labels(parent,valid):
    dx=0 if valid else 836.4
    for row,(x,y) in enumerate([(98,206),(94,310.6)]):
        label(parent,"BM",dx+x+1.6,y-.12,43.87,italic=True,anchor="start",stretch=1.1452)
        label(parent,"i",dx+x+74,y+6.8,30,italic=True,anchor="start")
        if row:
            label(parent,"+1",dx+177.5,y+7.2,30,anchor="start",stretch=1.14)
    x,y=(141.3,321) if valid else (993.3,328.2)
    polygon(parent,[(x-23,y),(x+23,y),(x+23,y+9.7),(x+52,y+9.7),
                    (x,y+71.4),(x-52,y+9.7),(x-23,y+9.7)])
    lines=([("HBM +",144,428),("BUF",143.5,477),("schedule",144,529)]
           if valid else [("HBM",990.5,442),("schedule",991,494)])
    for s,x,y in lines:
        label(parent,s,x,y,42.45 if s!="schedule" else 41.79,
              family="times" if s!="schedule" else "text",stretch=.985 if s!="schedule" else 1.0078)


def contention(parent,l,r,cx):
    label(parent,"channel contention",cx,156.2,13.28,family="times",stretch=1.0501,color="contention")
    y=182
    element(parent,"path",d=f"M {l} {y} Q {(l+r)/2 + (r-l)*.06} 151 {r} {y}",
            fill="none",stroke="#000",stroke_width=.85)
    for x,d in ((l,1),(r,-1)):
        polygon(parent,[(x,y),(x+2*d,y-5),(x+4.6*d,y-2.6)])


def panel(svg,p):
    g=group(svg,p["id"])
    valid=p["id"]=="valid"
    base=p["x"]
    pitch=LAYOUT["pitch"]
    row_labels(group(g,p["id"]+"-labels"),valid)
    for row,y in enumerate(LAYOUT["row_y"][:2]):
        cells=group(g,p["id"]+("-current-layer","-next-layer")[row])
        for i,ch in enumerate(ADDRESSES):
            x=base+pitch*i
            tile(cells,ch,x,y,ch in GRAY_CELLS[row])
            if row==0:
                label(cells,p["channels"][i],x+(14.3 if valid else 17.7),208.5 if valid else 211.9,34.5)
    schedule=group(g,p["id"]+"-schedule")
    xs=[]
    for j,items in enumerate(p["rounds"]):
        x=base+len(xs)*pitch+j*LAYOUT["round_gap"]
        rnd=group(schedule,f'{p["id"]}-round-{j+1}')
        for i,ch in enumerate(items):
            tx=x+i*pitch
            xs.append(tx)
            tile(rnd,ch,tx,LAYOUT["row_y"][2],ch in GRAY_CELLS[0])
        l=x-1.2
        r=xs[-1]+LAYOUT["tile_w"]+(2.5 if valid else 1.8)
        span_arrow(rnd,l,r,433.3)
        label(rnd,(f"round {j+1}" if valid else f"R{j+1}"),(l+r)/2+p["label_offsets"][j],432,28.2)
        if j<len(p["rounds"])-1 or valid:
            boundary = r + (1.1 if valid else 2.0)
            element(rnd,"line",x1=boundary,x2=boundary,y1=422-j*.7,
                    y2=545-j*1.9 if valid else 544.5,
                    stroke=PALETTE["ink"],stroke_width=1.65)
    for first,n in p["highlights"]:
        element(schedule,"rect",x=xs[first]-2.2,y=439.6,width=LAYOUT["tile_w"]+pitch*(n-1)+4.4,
                height=84.9,rx=7.3,fill="none",stroke=PALETTE["contention"],stroke_width=.85,
                stroke_dasharray="8 6")
    annotations=group(g,p["id"]+"-resources")
    notes=([(343.4,413.4,519.7,359.5,588,"# BUF","R ports"),
            (461,531,523.8,498.7,588,"# BUF","W ports"),
            (619.2,762.4,525.4,689,588,"# HBM","ports")] if valid else
           [(1187.4,1330.3,525.4,1256.7,585,"# HBM","ports"),
            (1422.4,1492.4,527.6,1460.7,592,"# BUF","W ports")])
    for l,r,y,cx,baseline,line1,line2 in notes:
        brace(annotations,l,r,y)
        label(annotations,line1,cx,baseline+.16,42.57,family="times",stretch=.985)
        label(annotations,line2,cx,baseline+38.32,41.35,stretch=.996)
    if not valid:
        for args in [(1158,1196,1185.8),(1386.5,1424.4,1412.2),(1541.6,1617.4,1579.6)]:
            contention(group(g,f"contention-{int(args[0])}"),*args)
    label(g,"(a)" if valid else "(b)",881 if valid else 1724,588,42)


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                   viewBox=f"0 0 {w} {h}")
    element(svg,"rect",width=w,height=h,fill=PALETTE["paper"])
    header=group(svg,"running-header")
    label(header,"16",17.69,45.95,33.04,anchor="start",stretch=1.0214)
    label(header,"Zicheng He and Anhao Zhao, et al.",1270.18,46.2,36.79,anchor="start",stretch=1.0389)
    for p in PANELS:
        panel(svg,p)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
