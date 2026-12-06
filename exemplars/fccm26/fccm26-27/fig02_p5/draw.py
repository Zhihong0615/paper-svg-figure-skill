"""Editable vector reconstruction of the aie4ml compiler pipeline figure."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "white": "#ffffff", "black": "#000000", "flow": "#4d4d4d",
    "slate": "#647586", "slate_edge": "#314253", "outer": "#e1d5e7",
    "outer_edge": "#9573a6", "core": "#e7e7e7", "core_edge": "#666666",
    "yellow": "#e3c700", "yellow_edge": "#b09400", "brown": "#a0522d",
    "brown_edge": "#6d1f00", "purple": "#75608a", "purple_edge": "#422d57",
    "spec": "#d5e7d4", "spec_edge": "#81b366", "red": "#e41300",
    "red_edge": "#b10000", "blue": "#004fef", "blue_edge": "#001cbc",
    "project": "#6d8664", "project_edge": "#3a5331", "note": "#fff1cc",
    "note_edge": "#d5b556", "comment": "#008700", "method": "#990000",
    "api_edge": "#6b8ebe", "api_top": "#dae8fc", "api_bottom": "#7ea6e0",
}
FONTS = {"serif": "Liberation Serif", "code": "Liberation Mono"}
# Each frame gives x, y, width, height, and corner radius in reference pixels.
LAYOUT = {
    "canvas": (1052, 1172),
    "outer": (26.3, 209.4, 1004.3, 941.1, 141),
    "core": (56.6, 461.8, 663.7, 666.3, 100),
    "model": (21.3, 21.6, 347, 126.1, 0),
    "device": (399.8, 21.6, 201.9, 126.1, 0),
    "config": (633.2, 21.6, 397.4, 126.1, 0),
    "frontend": (298.9, 259.9, 403.7, 126.1, 19),
    "lower": (368.3, 502.2, 264.9, 75.7, 11),
    "passes": (73, 661.1, 629.6, 255, 38),
    "pass_header": (73, 661.1, 629.6, 50.5, 7.6),
    "spec": (103.3, 981.6, 265, 101, 15),
    "resolved": (418.6, 961.5, 226, 50.5, 7.5),
    "writer": (419.9, 1062.4, 224.7, 50.5, 7.5),
    "api": (797.2, 272.6, 204.4, 83.3, 12.5),
    "project": (792.9, 739.3, 173, 287.9, 26),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def color(key):
    return PALETTE.get(key, key)


def box(parent, frame, fill, edge, width=2.5, **attrs):
    x, y, w, h, r = LAYOUT[frame] if isinstance(frame, str) else frame
    return element(parent, "rect", x=x, y=y, width=w, height=h, rx=r,
                   fill=color(fill), stroke=color(edge), stroke_width=width, **attrs)


def label(parent, x, y, value, size=37.85, bold=True, ink="black",
          anchor="middle", family="serif"):
    node = element(parent, "text", x=x, y=y, text_anchor=anchor, fill=color(ink),
                   font_family=FONTS[family], font_size=size,
                   font_weight="bold" if bold else "normal")
    node.text = value
    return node


def line(parent, points, width=5.05, **attrs):
    element(parent, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
            fill="none", stroke=color("flow"), stroke_width=width, **attrs)


def arrow(parent, points, head=30.3, span=20.2, width=5.05, **attrs):
    """Draw an orthogonal connector with a vertical, pointed terminal."""
    x, y = points[-1]
    base = y - head if y > points[-2][1] else y + head
    line(parent, [*points[:-1], (x, base)], width, **attrs)
    element(parent, "polygon", points=f"{x-span/2},{base} {x},{y} {x+span/2},{base}",
            fill=color("flow"))


def inputs(root):
    g = group(root, "input-bus")
    line(g, [(235.8, 147), (235.8, 184.3), (790.8, 184.3), (790.8, 147)], 7.55)
    arrow(g, [(500.7, 147), (500.7, 263)], 38, 26, 7.55)
    for name, rows in [
        ("model", [(194.2, 80, "High-Level Model", 37.85, True),
                   (194.2, 117, "(PyTorch, Keras, etc)", 30.28, False)]),
        ("device", [(481.4, 77.2, "Device", 37.85, True), (466.2, 122, "Part", 37.85, True)]),
        ("config", [(832.4, 62.1, "Configuration dict.", 37.85, True),
                    (832.6, 102.25, "(precision, parallelism, tiling,", 30.28, False),
                    (832.6, 140.15, "batch, placement, etc.)", 30.28, False)])]:
        g = group(root, name + "-input")
        box(g, name, "slate", "slate_edge")
        for x, y, value, size, bold in rows:
            if value == "Device":
                word = label(g, 430.7, y, "", size, bold, "white", "start")
                element(word, "tspan", font_size=30.28).text = "D"
                element(word, "tspan").text = "evice"
            else:
                label(g, x, y, value, size, bold, "white")
    g = group(root, "device-chip-icon")
    for offset in (-16, -8, 0, 8, 16):
        for x1, y1, x2, y2 in [(560.6+offset, 78.8, 560.6+offset, 86),
                                (560.6+offset, 127, 560.6+offset, 134.4),
                                (532.7, 106.7+offset, 540.3, 106.7+offset),
                                (581, 106.7+offset, 588.4, 106.7+offset)]:
            element(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke="white",
                    stroke_width=3.3, stroke_linecap="round")
    for frame in [(540.2, 86.2, 40.8, 40.8, 4), (547.4, 93.5, 26.4, 26.4, 4.8)]:
        box(g, frame, "none", "white", 3.0)


def stages(root):
    g = group(root, "intermediate-representations")
    for x, start, end in [(499.4, 386, 500.3), (499.4, 577.9, 660.6),
                          (531, 916, 959.6), (531, 1012, 1060.4)]:
        arrow(g, [(x,start), (x,end)])
    label(g, 368.3, 440, "ModelGraph IR", 32.8, ink="flow")
    label(g, 413.9, 625, "AIE IR", 32.8, ink="flow")
    arrow(g, [(644,1088.9), (880.4,1088.9), (880.4,1026.6)])
    label(g, 773.2, 1076.2, "emit", 32.8, ink="flow")
    arrow(g, [(243.3,981.5), (243.3,915.1)], 22.7, 15.2, 2.5, stroke_dasharray="7.6 7.6")
    for name, fill, edge, title, x, y in [
        ("frontend","yellow","yellow_edge","hls4ml frontend",499.4,317),
        ("lower","brown","brown_edge","Lower pass",496,553.9),
        ("spec","spec","spec_edge","Device spec",235.8,1026),
        ("resolved","red","red_edge","resolved IR",532.3,1001),
        ("writer","blue","blue_edge","AIE writer",531.3,1101)]:
        g = group(root, name)
        box(g, name, fill, edge, **({"stroke_dasharray":"7.6 7.6"} if name=="spec" else {}))
        label(g, x, y, title, ink="black" if name in ("frontend","spec") else "white")
        if name == "frontend":
            label(g,x,355.25,"parse model and config",30.28,False)
        if name == "spec":
            label(g,x,1064,"grid, memory, etc.",30.28,False)


def pass_table(root):
    g = group(root, "aie-specific-passes")
    box(g, "passes", "purple", "purple_edge")
    box(g, "pass_header", "brown", "brown_edge")
    label(g, 384, 700, "AIE-specific passes", ink="white")
    rows = [
        (746, "Quantization", "integer tensors / formats", 311),
        (781, "Resolve", "numeric, tiling, parallelism", 309),
        (819, "Packing", "tiled/blocked weights/bias", 306),
        (854, "Graph plan", "memory/graph connections", 307),
        (890, "Placement", "map to 2D AIE grid (B&B)", 306),
    ]
    for n, (y, title, desc, x) in enumerate(rows,1):
        row = group(g, f"pass-{n}")
        label(row, 93.2, y, f"{n}) {title}", 30.28, ink="white", anchor="start")
        # Filled arrow with a thin shaft and swept head, aligned to the text midline.
        element(row, "path", transform=f"translate({x+1} {y-8})",
                d="M0,-0.7 H24 Q22,-3.4 21,-5.2 H22.5 Q25,-2 28.6,0 Q25,2 22.5,5.2 H21 Q22.4,2 24,0.7 H0 Z",
                fill=color("white"))
        label(row, x+38, y, desc, 30.28, False, "white", "start")


def user_interface(root):
    g = group(root, "api-project-link")
    arrow(g, [(881.1,702), (881.1,654.7)])
    arrow(g, [(881.1,684), (881.1,737.7)])
    g = group(root, "api-example")
    element(g, "polygon", points="748,656 748,402 799,351 1001.5,351 1001.5,656",
            fill=color("note"), stroke=color("note_edge"), stroke_width=2.5, stroke_dasharray="7.6 7.6")
    for y, value in [(420,"# build x86/aie"), (457.9,".compile()"), (514.55,"#run inference"),
                     (551.4,".predict()"), (604.5,"#read aie report"), (642.2,".analyze()")]:
        code = label(g,754.6,y,value,24,True,"comment" if value.startswith("#") else "method","start","code")
        code.set("transform", f"translate(0 {y}) scale(1 0.89) translate(0 {-y})")
        if value in (".compile()", ".analyze()"):
            code.text = ""
            element(code,"tspan",fill=color("black")).text = "."
            element(code,"tspan").text = value[1:]
    g = group(root, "user-api")
    box(g, "api", "url(#api-gradient)", "api_edge")
    label(g,897.2,329,"USER API")
    g = group(root, "aie-project")
    box(g, "project", "project", "project_edge")
    for x,y,title in [(818.7,757.1,"sources"), (818.7,812.6,"graph"), (819.3,868.1,"app.")]:
        sub = group(g, "project-" + title.rstrip("."))
        box(sub, (x,y,126.2,45.4,6.8), "slate","slate_edge")
        label(sub,x+61.5,y+32,title,30.2,ink="white")
    label(g,881.7,965.1,"AIE",ink="white")
    label(g,881.7,1011.05,"project",ink="white")


def main():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "aie4ml compiler pipeline"
    gradient = element(element(root,"defs"),"linearGradient",id="api-gradient",x2="0%",y2="100%")
    for offset,key in [("0%","api_top"),("100%","api_bottom")]:
        element(gradient,"stop",offset=offset,stop_color=color(key))
    element(root,"rect",width=w,height=h,fill=color("white"))
    for name in ["outer","core"]:
        g = group(root, name+"-container")
        box(g,name,name,name+"_edge")
    label(g,169.1,539,"aie4ml",45.4)
    label(g,169.1,594,"core",45.4)
    label(root,166.5,322,"aie4ml",45.4)
    inputs(root)
    stages(root)
    pass_table(root)
    user_interface(root)
    ET.indent(root)
    # Pretty-printing must not introduce spaces between inline text spans.
    for text_node in root.iter("text"):
        if len(text_node):
            text_node.text = None
            for span in text_node:
                span.tail = None
    ET.ElementTree(root).write(Path("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
