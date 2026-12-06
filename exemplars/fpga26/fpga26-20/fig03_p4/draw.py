"""Generate the TeLLMe TLMM dataflow example as an editable vector diagram."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "panel": "#ededed",
    "red": "#f7cdcc", "green": "#d5e7d4", "blue": "#d9e7fb",
    "red_edge": "#b8534f", "green_edge": "#81b366", "blue_edge": "#7a9ac6",
    "highlight": "#ff0000", "adder": "#f0f066", "adder_edge": "#bd6f00",
    "feed": "#ffe6cc", "return": "#f5f5f5", "accumulator": "#b9c7d3",
    "buffer": "#e1d5e7", "panel_edge": "#36383c",
}
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif",
         "math": "DejaVu Serif", "digits": "Inter", "byline": "Lato"}
LAYOUT = {"width": 1030, "height": 819, "pitch": 42.83,
          "stream": (82.2, 170.6), "matrix": (625.55, 362.25),
          "panel": (20.6, 276.5, 550, 493), "lanes": (137, 262.5, 390.9)}
G, T, Q = 3, 3, 3
COLORS = ("red", "green", "blue")
STREAM = (8, 6, 5, 2, 3, 11, -2, 4, 6, 1, 5, 6, 2, 4, 5, 6, 4, 2, 2, 5, 9)
WEIGHTS = ((1,)*6, (-1,)*6, (0,1)*3, (1,-1)*3, (1,)*6,
           (-1,0)*3, (1,-1)*3, (1,)*6, (-1,1)*3)
AUTHORS = "Ye Qiao, Zhiheng Chen, Yifan Zhang, Yian Wang, and Sitao Huang"


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def rect(parent, x, y, w, h, fill, stroke="none", sw=1, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=PALETTE.get(fill,fill),
                   stroke=PALETTE.get(stroke,stroke), stroke_width=sw, **attrs)


def path(parent, data, fill="none", stroke="ink", sw=1, **attrs):
    return element(parent, "path", d=data, fill=PALETTE.get(fill,fill),
                   stroke=PALETTE.get(stroke,stroke), stroke_width=sw, **attrs)


def label(parent, x, y, value, size=24.7, bold=True, font="sans", **attrs):
    node = element(parent, "text", x=x, y=y, text_anchor="middle",
                   font_family=FONTS[font], font_size=size,
                   font_weight="bold" if bold else "normal", **attrs)
    node.text = str(value)
    return node


def dimension(parent, x,y, length, vertical=False, small=False):
    """Double-ended dimension line with slightly concave arrowheads."""
    g = element(parent,"g", transform=f"translate({x} {y}) rotate({90 if vertical else 0})")
    a,b = (10,5) if small else (17,8.5)
    path(g,f"M 3 0 H {length-3}",sw=2.14 if small else 3.2)
    for pos,sign in [(0,1),(length,-1)]:
        path(g,f"M 0 0 L {a} {-b} L {a*.77} 0 L {a} {b} Z","ink","none",
             transform=f"translate({pos} 0) scale({sign} 1)")


def math_label(parent, x,y, symbol, n=None, vertical=False):
    g = element(parent, "g", transform=f"translate({x} {y}) rotate({90 if vertical else 0})")
    label(g,0 if n is None else -26,0,symbol,31,False,"serif",font_style="italic")
    if n is not None:
        path(g,"M -5.3 -10.4 H 13.6 M -5.3 -4.1 H 13.6", sw=1.25)
        label(g,31,0,n,29,False,"serif")


def loop(parent, x,y,length, head, vertical=False):
    g=element(parent,"g", transform=f"translate({x} {y}) rotate({90 if vertical else 0})")
    end=length-head
    # The source arrows have a slight rise across their long horizontal shafts.
    rise = 0 if vertical else (-1.65 if length > 400 else -.5)
    dash = {"stroke_dasharray":"9.64 9.64"}
    if vertical:
        for side in (-5.4, 5.4):
            path(g,f"M 0 {side} H {end}",sw=3.2,stroke_dashoffset=-8.6,**dash)
        path(g,"M 0 -5.4 V 5.4",sw=3.2,**dash)
        path(g,f"M {end} -5.4 V -16.6 L {length} 0 L {end} 16.6 V 5.4",
             sw=3.2,**dash)
        return
    path(g,f"M 0 -6.4 L {end} {rise-6.4}",sw=3.2,stroke_dashoffset=-6.3,**dash)
    phase = 2 if length>400 else -8.2
    path(g,f"M 0 6.5 L {end} {rise+6.5}",sw=3.2,stroke_dashoffset=phase,**dash)
    path(g,"M 0 -3 V 6.5 H 3",sw=3.2)
    extent = 19 if length>400 else 17
    path(g,f"M {end} {rise-6.4} V {rise-extent} L {length} {rise} L {end} {rise+extent} V {rise+6.5}",
         sw=3.2, **dash)


def cell_number(parent, cx, top, value):
    """Set tabular numbers on a common baseline, with a separate sign advance."""
    def glyph(char, dx, baseline, size, stretch=1, face="sans"):
        label(parent, 0, 0, char, size, False, face,
              transform=f"translate({cx+dx} {top+baseline}) scale({stretch} 1)")

    if value == -1:
        glyph("-", -9.17, 32.6, 32.85, .965)
        glyph("1", 3.58, 33.45, 29.25, 1.015, "digits")
    elif value == 1:
        glyph("1", -.95, 32.6, 28.9, .9, "digits")
    elif value == 11:
        glyph("11", -.45, 32.45, 29.6, 1.04, "digits")
    elif value == 4:
        glyph(value, -1.1, 30.75, 29.95, .96)
    elif value == 0:
        glyph(value, -.8, 31.25, 30.45, .975)
    else:
        glyph(value, -.4, 31.4, 30.8, .98)


def array_grid(parent, x, y, rows, stream=False):
    pitch=LAYOUT["pitch"]
    for row, values in enumerate(rows):
        for col,v in enumerate(values):
            tone=COLORS[((col if stream else row)//G)%len(COLORS)]
            xx,yy=x+col*pitch,y+row*pitch
            dashed = {"stroke_dasharray":"3.2 3.2"} if stream and col>=G*T else {}
            rect(parent,xx,yy,pitch,pitch,tone)
            rect(parent,xx,yy,pitch,pitch,"none",tone+"_edge",1,**dashed)
            cell_number(parent, xx+pitch/2, yy, v)
    for col in range(len(rows[0])):
        rect(parent,x+col*pitch,y+len(rows)*pitch,pitch,pitch,"none","ink",1,
             stroke_dasharray="3.2 3.2")
    rect(parent,x,y,(G*T if stream else Q)*pitch,len(rows)*pitch,"none","highlight",3.1)


def setup(root):
    g=group(root,"input-activations")
    array_grid(g,*LAYOUT["stream"],[STREAM],True)
    dimension(g,82.2,127.8,385.5)
    dimension(g,82.2,159.8,128.5)
    math_label(g,273,118.9,"T",T)
    math_label(g,146,151.8,"G",G)
    loop(g,555.1,131.1,421,21.5)
    label(g,749.8,109.06,"LUT setup loop")
    loop(g,60.5,170.6,85.6,31.2,True)
    label(g,0,0,"Token Loop",21.5,transform="translate(28 212.5) rotate(90)")


def online(root):
    g=group(root,"online-lookup-and-accumulation")
    rect(g,*LAYOUT["panel"],"panel","panel_edge",1.1,rx=74)
    # Closed orthogonal buses keep the return bends and hollow arrowheads editable.
    buses=group(g,"index-routing")
    routes=(
      "M625.5 678.2 H518.7 V437.1 H449.9 V426.2 L429.2 442.6 L449.9 458.8 V447.9 H507.9 V689 H625.5 Z",
      "M625.5 549.6 H551.2 V603.1 H347.5 L346 430.6 H321.2 V419.4 L300.7 435.8 L321.2 452.1 V441.5 H335.6 L337 613.8 H561.9 V560.4 H625.5 Z",
      "M625.5 421.1 H529.5 V570.9 H219.2 L218.7 425.4 H196.1 V414.1 L175.5 430.5 L196.1 446.9 V436.1 H208 L208.5 581.7 H540.3 V431.8 H625.5 Z")
    for route,tone in zip(routes,reversed(COLORS)):
        path(buses,route,tone,tone+"_edge")
    for i,(x,tone) in enumerate(zip(LAYOUT["lanes"], COLORS)):
        lane=group(g,f"lookup-lane-{i+1}")
        # The first return port is offset from the centre of its table.
        port=x-4.6 if i==0 else x
        path(lane,"M-5.4 0 H5.4 V97 H16.6 L0 117.4 L-16.6 97 H-5.4 Z",
             "return","#666", transform=f"translate({port} {531 if i==0 else 534})")
        rect(lane,x-38.35,346.5,76.7,187.1,tone,"ink")
        label(lane,x-1.1,435.96,"TL",25.7)
        label(lane,x-1.1,466.2,"table")
        left,width=[(82,109.5),(198.2,128.5),(331.4,128.4)][i]
        cx=left+width/2
        path(lane,"M-5.35 0 H5.35 V63.4 H16.6 L0 84.2 L-16.6 63.4 H-5.35 Z",
             "feed","#e69900",transform=f"translate({cx} 213.5)")
        rect(lane,left,297.9,width,53.4,"adder","adder_edge",1,rx=7.5)
        label(lane,cx,319.99,"ADD /",17.15)
        label(lane,cx,340.75,"SUBSTRACT",17.15)
    math_label(g,492,353.4,"Q")
    label(g,489,385.2,"index")
    label(g,492,413.8,"values")
    math_label(g,69.3,584.5,"Q")
    label(g,74.6,610.8,"return")
    label(g,74.6,641.9,"values")
    rect(g,99.9,651.4,343.5,53.6,"accumulator","#39566c")
    rect(g,100.6,715.6,342.8,42.8,"buffer","#9573a6")
    label(g,271.84,685.71,"ACCUMULATOR")
    label(g,271.35,745.1,"Output row buffer")
    label(g,297.2,793.05,"Online Looking up and Accumulation",25.7)


def offline(root):
    g=group(root,"offline-weight-preprocessing")
    x,y=LAYOUT["matrix"]
    array_grid(g,x,y,WEIGHTS)
    loop(g,627.6,291.7,359,21.6)
    label(g,818.95,279.0,"Look-up loop")
    label(g,842.6,338.06,"Feteched Index vectors")
    dimension(g,x,350.6,Q*LAYOUT["pitch"],small=True)
    math_label(g,645.9,333.2,"Q",Q)
    dimension(g,906.4,y,len(WEIGHTS)*LAYOUT["pitch"],True)
    dimension(g,938.6,y,G*LAYOUT["pitch"],True)
    math_label(g,912.9,427.6,"G",G,True)
    math_label(g,913.7,555.6,"T",T,True)
    for xx,yy,value,size,bold in [(974,427,"Group",21.5,False),(944,424,"size",21.5,False),
        (974,555.51,"Index vector",21.45,False),(943.86,555.51,"length",21.5,False),
        (959,699.35,"Offline weight",25.65,True),(927.86,702.84,"preprocessing",25.75,True)]:
        label(g,0,0,value,size,bold,transform=f"translate({xx} {yy}) rotate(90)")


def main():
    w,h=LAYOUT["width"],LAYOUT["height"]
    root=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                    viewBox=f"0 0 {w} {h}")
    rect(root,0,0,w,h,"paper")
    header=group(root,"paper-byline")
    # Explicit character advances preserve the typesetting of the paper header.
    advances = [208.12, 222.88, 0, 245.38, 265.75, 273.88, 286.5, 301.38, 0, 316.0, 334.0, 349.75, 358.0, 371.88, 386.0, 401.88, 0, 423.75, 444.0, 458.38, 472.0, 488.38, 0, 501.12, 519.25, 526.62, 535.88, 549.0, 0, 573.0, 591.0, 606.88, 620.0, 635.88, 650.38, 0, 663.12, 681.25, 688.88, 702.0, 0, 725.62, 752.38, 765.0, 780.88, 795.38, 0, 809.88, 823.0, 838.75, 0, 861.38, 876.75, 883.12, 893.88, 906.5, 0, 929.25, 950.12, 966.88, 980.0, 995.88]
    element(header, "text", x=" ".join(map(str, advances)), y=41,
            font_family=FONTS["byline"], font_size=26.8).text = AUTHORS
    setup(root)
    online(root)
    offline(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    main()
