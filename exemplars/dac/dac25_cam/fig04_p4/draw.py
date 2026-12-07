"""Editable reconstruction of the DSP-CAM architecture. Units are image pixels."""
from math import atan2, degrees, hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "white": "#FFFFFF", "ink": "#221F1F", "panel": "#F1F1F2",
    "group": "#E8E9EA", "block": "#062432", "search": "#BF5127",
    "update": "#1B609C", "search_fill": "#FBE3D5", "update_fill": "#DBEAF7",
}
FONTS = {"family": "Liberation Sans", "heading": 22.32, "label": 19.08, "small": 17.55}
LAYOUT = {
    "canvas": (1050, 547), "registration": (-0.025, 0), "cam": (103.73, 42.66, 828.31, 482.87),
    "compute": (106.94, 55.73, 355.34, 461.2),
    "router": (470.37, 55.16, 180.68, 461.2),
    "crossbars": [(528.94, 119.51, "search"), (528.88, 323.35, "update")],
    "stroke": 2.385, "cell": (20.97, 21.60),
}
# Group boundary, heading position, then (block ID, left, top) for each visible block.
GROUPS = [
    ("1", (695.80, 97.50, 221.47, 122.32), (833.19, 86.93),
     [("1", 712.55, 108.65), ("2", 712.38, 163.79)]),
    ("2", (695.22, 253.33, 221.30, 118.62), (832.62, 245.02),
     [("3", 711.41, 262.40), ("4", 710.55, 317.01)]),
    ("N/2", (695.97, 425.07, 220.55, 90.43), (808.36, 416.74),
     [("N", 712.46, 461.32)]),
]
# Left port height, bend column, output height, arrow tip.
ROUTES = {
    "update": [(337.37, 677.91, 150.59, 712.35), (362.81, 688.75, 200.84, 712.35),
               (390.82, 665.32, 301.75, 708.98), (456.02, 665.16, 438.75, 713.33),
               (480.12, 664.76, 497.58, 712.35)],
    "search": [(142.63, 684.82, 117.57, 712.38), (174.68, 0, 174.68, 711.41),
               (204.43, 684.40, 271.05, 708.98), (280.75, 682.81, 470.28, 711.41)],
}
W = LAYOUT["stroke"]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def style(color, width, fill="none", dash=None):
    attrs = dict(stroke=PALETTE.get(color, color), stroke_width=width, fill=PALETTE.get(fill, fill))
    if dash:
        attrs["stroke_dasharray"] = dash
    return attrs


def rect(g, x, y, w, h, color="ink", fill="none", width=W):
    node(g, "rect", x=x, y=y, width=w, height=h, **style(color, width, fill))


def path(g, points, color="ink", width=W, dash=None, close=False, fill="none"):
    coords = " ".join(f"{x:g},{y:g}" for x, y in points)
    node(g, "path", d=f"M{coords}" + (" Z" if close else ""), **style(color, width, fill, dash))


def enclosure(g, box, fill, color, width, dash):
    x, y, w, h = box
    # Start at the bottom left to register the dash phase at the corners.
    path(g, [(x,y+h), (x+w,y+h), (x+w,y), (x,y)], color, width, dash, True, fill)


def label(g, x, y, content, size="label", color="ink", angle=0):
    attrs = {"transform": f"rotate({angle} {x} {y})"} if angle else {}
    node(g, "text", x=x, y=y, fill=PALETTE[color], font_size=FONTS.get(size, size),
         **attrs).text = content


def arrow(g, x, y, tip_x, tip_y, color="ink", width=W):
    length = hypot(tip_x-x, tip_y-y)
    head = 10.73 if width > 3 else 9.54
    angle = degrees(atan2(tip_y-y, tip_x-x))
    a = node(g, "g", transform=f"translate({x} {y}) rotate({angle})")
    path(a, [(0,0), (length-head+1,0)], color, width)
    path(a, [(length-head,-head/2), (length,0), (length-head,head/2)],
         "none", 0, close=True, fill=color)


def packet(g, x, y, value, channel):
    w, h = LAYOUT["cell"]
    wide = value == "N/2"
    rect(g, x, y, 34.40 if wide else w, h, channel, channel+"_fill")
    label(g, x+(2.37 if wide else 5.50), y+(17.31 if wide else 17.03),
          value, "small" if wide else "label", channel)


def update_pair(g, x, y, ellipsis=None):
    packet(g,x,y,"1","update")
    packet(g,x+21.46,y,"2","update")
    if ellipsis:
        label(g,*ellipsis,"…","label","update",180)


def interfaces(g):
    rect(g, *LAYOUT["cam"], width=1.59)
    label(g,469.08,36.86,"CAM unit","heading")
    for x, user_x, kernel_x, baseline, end in [
        (97.43,26.57,18.55,134.36,470.75), (949.80,973.09,965.08,132.64,512.29)
    ]:
        path(g,[(x,103.21),(x,end)],width=3.58,dash="14.31 10.73")
        label(g,user_x,baseline,"User","heading")
        label(g,kernel_x,161.07 if x<100 else 158.59,"kernel","heading")
    for x, end, y in [(90.64,21.86,98.33),(92.15,17.85,473.92),
                       (1021.98,949.80,96.79),(1018.80,947.77,514.05)]:
        path(g,[(x,y),(end,y)],width=3.58,dash="14.31 10.73")


def banks(scene):
    for index, (name, box, heading, blocks) in enumerate(GROUPS, 1):
        g = group(scene,f"cam-group-{index}")
        enclosure(g,box,"group","ink",3.58,"10.73 3.58")
        label(g,*heading,"Group "+name,"heading")
        for number,x,y in blocks:
            block = group(g,"dsp-cam-"+number)
            rect(block,x,y,189.80,46.24,"block")
            label(block,x+(13.36 if number=="N" else 14.90),y+30.28,"DSP-CAM block "+number)
    for x,y,tip in [(902.18,132.45,946.73),(902.18,187.30,946.73),(902.18,283.64,949.80),
                    (901.21,340.14,948.82),(902.48,485.29,950.09)]:
        arrow(scene,x,y,tip,y)
    label(scene,777.79,382.72,"…",31.86,angle=90)


def routing_grid(g):
    for x,y in [(317.23,102.16),(340.96,101.43),(364.01,101.03),(386.27,101.30),(416.21,101.03)]:
        path(g,[(x,y),(x,y+48.10)],width=1.59)
    for x,y in [(235.89,101.46),(238.55,125.25),(235.30,150.08)]:
        path(g,[(x,y),(x+219.75,y)],width=1.59)
    for text,x,y in [
        ("BlockID",241.68,119.94),("1",323.72,120.70),("2",347.54,120.51),
        ("3",371.34,120.13),("…",392.79,115.36),("N",427.36,119.94),
        ("GroupID",240.12,144.17),("1",323.12,145.58),("1",346.97,145.36),
        ("2",370.74,144.98),("…",392.98,138.45),("N/2",419.89,145.77)
    ]:
        label(g,x,y,text,"small")
    rect(g,255.99,158.55,169.44,32.25,fill="panel")
    label(g,284.72,181.23,"Routing table","small")


def compute(scene):
    g = group(scene,"routing-compute")
    label(g,197,81.59,"Routing Compute","heading")
    mux = group(g,"input-demultiplexer")
    path(mux,[(214.28,129.08),(178.88,167.85),(178.88,422.56),(214.28,461.33)],close=True)
    label(mux,205.24,332.92,"DeMUX",22.36,angle=-90)
    label(mux,23.02,295.77,"Input",22.36)
    for x,y,t,size in [(114.79,106.28,"Unit control","label"),(135.4,129.17,"signals","label"),
                       (123.19,318.29,"Data","heading"),(127.58,345,"bits","heading")]:
        label(mux,x,y,t,size)
    path(mux,[(130.62,289.72),(130.62,148.81)])
    arrow(mux,130.62,148.81,191.16,148.81)
    arrow(mux,85.67,288.36,179.90,288.36,width=3.58)
    for x,y in [(145.13,278.08),(153.88,138.60)]:
        path(mux,[(x,y),(x+10.43,y+20.05)])
    for y,tip,color in [(174.67,255.99,"ink"),(248.75,285.29,"search"),(406.69,270.98,"update")]:
        arrow(mux,214.28,y,tip,y,color,3.58)
    routing_grid(group(g,"routing-table"))
    ctrl = group(g,"mapping-control")
    for start,end in [((340.72,190.8),(339.94,334.19)),((348.08,213.49),(367,213.49)),
                      ((338.02,335.1),(366.1,335.1))]:
        path(ctrl,[start,end],width=3.58,dash="10.73 3.58")
    node(ctrl,"circle",cx=341.75,cy=213.49,r=7.52,fill=PALETTE["ink"])
    arrow(ctrl,364.77,212.54,364.77,231.30,width=3.58)
    path(ctrl,[(362.63,334.72),(362.63,345.45)],width=3.58)
    arrow(ctrl,362.63,349.03,362.63,368.68,width=3.58)
    search = group(g,"search-logic")
    rect(search,287.50,232.51,137.93,29.89,fill="search_fill")
    label(search,320.48,254.04,"Mapping","small")
    rect(search,287.75,265.92,138.52,31.73,"none","white")
    label(search,300.28,288.95,"Search logic",color="search")
    for x,y,t in [(222.98,274.92,"1"),(244.17,274.92,"2"),(258.80,302.83,"N/2"),
                  (432.80,181.62,"1"),(483.85,181.49,"N/2"),(433.97,212.61,"1"),(485.04,212.47,"N/2")]:
        packet(search,x,y,t,"search")
    for x,y in [(287.01,284.79),(246.99,313.98),(477.32,192.79),(478.49,223.81)]:
        label(search,x,y,"…","label","search",180)
    rect(search,430.57,246.16,95.47,51.94,"none","white")
    arrow(search,431.08,247.31,528.88,247.31,"search")
    label(search,442.32,267.85,"Multiple",color="search")
    label(search,444.23,290.75,"queries",color="search")
    update = group(g,"update-logic")
    enclosure(update,(275.61,363.60,169.44,116.52),"none","update",W,"7.155 2.385")
    rect(update,285.47,370.50,151.01,32.12,fill="update_fill")
    label(update,324.90,393.16,"Mapping","small")
    arrow(update,360.96,421.63,360.96,402.62)
    rect(update,285.29,421.63,151.34,50.62,fill="update_fill")
    label(update,300.06,443.07,"Block Address","small")
    label(update,318.95,464.06,"Controller","small")
    rect(update,291.08,482.32,138.51,31.73,"none","white")
    label(update,303.03,505.4,"Update logic",color="update")
    arrow(update,448.49,385.07,523.98,385.07,"update")
    update_pair(update,224.30,417.53,(246.60,454.33))
    for x,y in [(451.14,393.00),(450.98,423.25),(450.75,452.94)]:
        update_pair(update,x,y,(x+69.84,y+11.34))


def post_router(scene):
    router = group(scene,"post-router")
    label(router,498.31,81.09,"Post-Router",22.36)
    for x,y,channel in LAYOUT["crossbars"]:
        g = group(router,channel+"-crossbar")
        rect(g,x,y,58.53,170.56,channel)
        label(g,x-(11.97 if channel=="search" else 12.99),y-8.57 if channel=="search" else y-7.96,
              "Crossbar",color=channel)
        top = y+(28.94 if channel=="search" else 29.71)
        # The two diagonals overlap the short port stubs at each end.
        left = x + (8.51 if channel == "search" else 8.41)
        right = left + 41.20
        path(g, [(left, top-0.99), (right, top+124.16)], channel)
        path(g, [(right, top-0.99), (left+0.81, top+123.19)], channel)
        for px, py in [(left-5.95, top), (left-5.58, top+122.40),
                       (right-0.83, top-0.40), (right-0.64, top+123.03)]:
            path(g, [(px, py), (px+7.35, py)], channel)
    for x,y,value in [(604.15,116.29,"1"),(604.55,147.87,"1"),(604.55,179.24,"2"),
                      (604.35,207.95,"2"),(599.92,253.74,"N/2")]:
        packet(router,x,y,value,"search")
    for x,y in [(602.10,311.90),(602.10,365.68),(601.05,430.33)]:
        update_pair(router,x,y,(x+69.84,y+11.34))
    for x,y,channel in [(631.86,213.67,"search"),(632.55,394.77,"update")]:
        label(router,x,y,"…",31.86,channel,90)
    for channel,routes in ROUTES.items():
        g = group(router,channel+"-distribution")
        for y,bend,end_y,tip in routes:
            start = 588.17
            if bend:
                path(g,[(start,y),(bend,y),(bend,end_y)],channel)
                start = bend
            arrow(g,start,end_y,tip,end_y,channel)
    arrow(router,689.4,327.89,711.41,327.89,"search")


def main():
    width,height = LAYOUT["canvas"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(width),height=str(height),
                      viewBox=f"0 0 {width} {height}")
    node(root,"title").text = "Architecture of DSP-based CAM unit"
    rect(root,0,0,width,height,"none","white")
    dx, dy = LAYOUT["registration"]
    scene = node(root, "g", font_family=FONTS["family"], font_weight="bold",
                 transform=f"translate({dx} {dy})")
    interfaces(group(scene,"kernel-interfaces"))
    for name in ("compute","router"):
        enclosure(scene,LAYOUT[name],"panel","ink",W,"9.54 7.155")
    banks(scene)
    compute(scene)
    post_router(scene)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
