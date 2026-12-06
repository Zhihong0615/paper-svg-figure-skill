"""Draw Figure 4 as a standalone, editable SVG (Python standard library)."""
from pathlib import Path
import xml.etree.ElementTree as ET

TITLE = "Performance Analysis of API-level Tiling Strategies, datatype=i8xi8, batch=8"
API_TILES = [(4,16,8), (4,8,8), (4,16,4), (2,16,8), (4,8,4), (2,8,8)]
WORKLOAD_PAIRS = [(48,32), (64,32), (80,32), (96,32), (112,32), (128,32),
                  (128,48), (128,64), (128,80), (128,96), (128,112), (128,128)]
WORKLOADS = [(8,k,n) for a,b in WORKLOAD_PAIRS
             for k,n in ([(a,b),(b,a)] if a != b else [(a,b)])]
PERFORMANCE = [
    [66.06,98.46,83.76,123.75,81.92,146.29,94.67,166.50,91.31,184.74,101.26,201.28,144.91,192.30,180.64,247.12,210.27,228.83,236.08,267.42,258.77,249.11,278.88],
    [83.25,95.11,91.22,124.12,96.79,145.87,100.89,165.16,104.03,182.39,106.53,197.87,144.39,226.72,180.84,244.54,210.05,256.64,235.40,265.40,257.61,272.03,277.23],
    [49.07,44.20,63.02,48.36,62.59,51.56,72.97,53.94,70.97,55.78,79.23,58.60,99.74,83.36,114.57,109.37,125.80,110.23,134.59,130.58,141.66,127.89,144.61],
    [48.08,66.78,63.31,79.07,61.69,88.28,73.32,96.00,70.21,102.40,79.61,108.07,110.90,122.76,133.64,162.38,149.49,147.13,162.97,175.54,174.19,161.17,183.37],
    [54.28,52.78,61.87,59.02,67.55,63.52,71.94,66.93,75.45,69.59,78.32,71.73,97.99,92.11,112.07,107.37,122.63,119.21,130.86,128.67,137.45,136.40,142.84],
    [63.87,68.12,72.50,82.91,76.19,94.64,80.00,103.61,82.96,111.13,86.23,116.70,109.42,137.91,129.83,150.87,145.77,160.63,158.25,167.53,168.56,172.83,178.28],
]

PALETTE = {
    "paper": "#ffffff", "ink": "#000000",
    # Measured Viridis bins from the matrix and its continuous legend.
    "viridis": (
        "#440154 #440256 #450458 #450659 #45065a #45085b #460a5d #460b5e "
        "#460c5f #460e61 #470f62 #471164 #471265 #481467 #481668 #471669 "
        "#47186a #481b6d #481b6d #481c6e #481d6f #481e70 #482072 #482172 "
        "#482273 #482374 #472575 #472676 #472777 #472878 #472a79 #472b7a "
        "#472d7b #472e7c #462f7c #46307e #46327e #45327f #45347f #453580 "
        "#453882 #443781 #443982 #433a83 #443b84 #433c84 #433e85 #423f85 "
        "#424085 #424186 #414287 #404387 #404487 #404688 #3f4788 #3e4888 "
        "#3e4989 #3d4a89 #3d4b89 #3d4c89 #3c4d8a #3c4e8a #3b508a #3b518a "
        "#3a528b #3a538b #3a548c #39558b #38568b #38578c #38598c #37598c "
        "#365a8c #365b8c #355c8c #355f8d #345e8d #34608d #34618d #33618d "
        "#33638d #32638d #32658e #31668e #31678e #30678d #30688d #2f698d "
        "#2f6b8e #2e6b8e #2e6d8e #2e6d8e #2d6e8e #2d6f8e #2c708e #2c718e "
        "#2c728e #2b738e #2b748e #2b758e #2a768e #2a778e #29788e #29798e "
        "#297a8e #297b8e #287b8e #277c8e #277e8e #277e8e #267f8e #26808e "
        "#26818e #26828e #25838d #25848e #24858d #24868e #24878e #23888e "
        "#23898e #238a8d #228b8d #228c8d #218c8d #218e8d #218f8d #208f8c "
        "#20908c #20918c #20928c #1f938b #1f948c #1f958b #1f968b #1e978a "
        "#1f988b #1f998a #1f9a8a #1e9b8a #1e9b89 #1e9c89 #1f9e89 #1e9e88 "
        "#1fa088 #1fa188 #1fa187 #1fa287 #1fa386 #20a485 #20a585 #21a685 "
        "#22a785 #22a784 #23a983 #24aa83 #25ab82 #25ac82 #26ad81 #27ad81 "
        "#28ae80 #29af7f #2ab07f #2cb17e #2db27d #2eb37c #2fb47c #30b47a "
        "#32b67a #33b679 #35b779 #36b877 #38b977 #3aba76 #3bbb75 #3dbc74 "
        "#3fbc73 #40bd72 #42be71 #44bf70 #45bf6f #47c06e #4ac16d #4cc26c "
        "#4ec36b #50c46a #52c569 #54c568 #56c667 #58c765 #5ac864 #5cc863 "
        "#5ec962 #60ca60 #63cb5f #65cb5e #67cc5c #69cd5b #6ccd5a #6dce58 "
        "#70cf57 #72cf55 #75d054 #76d153 #79d152 #7bd250 #7ed34e #81d34d "
        "#83d34b #86d449 #89d548 #8bd646 #8ed645 #90d743 #93d741 #94d741 "
        "#97d83f #9ad93d #9dd93a #9fda3a #a2da37 #a5da35 #a8db34 #aadb32 "
        "#addc30 #b0dd2f #b2dd2d #b3dd2c #b6de2a #b9de29 #bddf26 #bfdf24 "
        "#c2df22 #c5e021 #c7e01f #cae11f #cde11d #d0e11c #d1e21b #d4e21a "
        "#d7e219 #dae218 #dde318 #dfe318 #e2e418 #e5e419 #e7e419 #eae51a "
        "#ece41a #efe51c #f0e51c #f3e61e #f5e61f #f7e621 #fae622 #fde724 "
    ).split(),
    "scale": "#440154 #470d60 #481a6c #482374 #472d7b #453781 #424086 #3e4989 #3b528b #375b8d #33638d #2f6b8e #2c728e #297a8e #26818e #23898e #21918c #1f978b #1fa088 #21a685 #27ad81 #31b57b #3dbc74 #4dc26c #5cc863 #6ece58 #81d34d #95d840 #aadc32 #c0df25 #d4e21a #eae51a #fde725".split(),
}

FONTS = dict(serif="DejaVu Serif", math="DejaVu Sans", title=21.45, tick=17.9, cell=14.3)
LAYOUT = dict(width=2082, height=654, left=134.55, right=1941.1,
              top=47.75, bottom=539.1, separator=5.36,
              bar_x=1964.25, bar_width=24.55, tick_length=6.5)
LEGEND_TICKS = [50, 100, 150, 200, 250]
COLOR_LIMITS = (44.20, 278.88)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def rect(parent, x, y, w, h, color):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=color)


def label(parent, x, y, value, size, anchor="middle", **attrs):
    node = element(parent, "text", x=x, y=y, font_size=size, text_anchor=anchor, **attrs)
    node.text = value
    return node


def tick(parent, x, y, dx, dy):
    element(parent, "line", x1=x, y1=y, x2=x+dx, y2=y+dy,
            stroke=PALETTE["ink"], stroke_width=1.4)


def tuple_label(values):
    return "(" + ",".join(map(str,values)) + ")"


def axis_title(parent, x, y, prefix, variable, indices, suffix, angle=0):
    node = label(parent, 0, 0, prefix, FONTS["title"],
                 transform=f"translate({x} {y}) rotate({angle})")
    for i,index in enumerate(indices):
        var = element(node, "tspan", font_family=FONTS["math"], font_style="italic")
        var.text = variable
        sub = element(node, "tspan", dy=3.3, font_family=FONTS["math"],
                      font_size=16, font_style="italic")
        sub.text = index
        element(node, "tspan", dy=-3.3).text = ", " if i+1<len(indices) else suffix


def cell_color(value):
    lo, hi = COLOR_LIMITS
    colors = PALETTE["viridis"]
    index = int(len(colors) * (value - lo) / (hi - lo))
    return colors[max(0, min(index, len(colors) - 1))]


def draw_heatmap(root):
    l = LAYOUT
    columns, rows = len(WORKLOADS), len(API_TILES)
    w = (l["right"]-l["left"])/columns
    h = (l["bottom"]-l["top"])/rows
    gap = l["separator"]/2
    cells = group(root, "heatmap")
    axes = group(root, "axis-ticks")
    for i, values in enumerate(PERFORMANCE):
        row = group(cells, "api-" + "-".join(map(str,API_TILES[i])))
        cy = l["top"]+(i+.5)*h
        tick(axes,l["left"],cy,-l["tick_length"],0)
        label(axes,121.3,cy+6.3,tuple_label(API_TILES[i]),FONTS["tick"],"end")
        for j,value in enumerate(values):
            x, y = l["left"]+j*w, l["top"]+i*h
            left = gap if j%2 == 0 else 0
            right = gap if j%2 or j==columns-1 else 0
            top = gap if i==0 else 0
            bottom = gap if i==rows-1 else 0
            rect(row,x+left,y+top,w-left-right+(0.75 if right==0 else 0),
                 h-top-bottom+(0.75 if bottom==0 else 0),cell_color(value))
            label(row,x+w/2,cy+4.0,f"{value:.2f}",FONTS["cell"],
                  fill=PALETTE["ink" if value>167 else "paper"])
    for j,shape in enumerate(WORKLOADS):
        cx=l["left"]+(j+.5)*w
        tick(axes,cx,l["bottom"],0,l["tick_length"])
        label(axes,0,0,tuple_label(shape),FONTS["tick"],"end",
              transform=f"translate({cx-1.7} 564.7) rotate(-20)")


def draw_colorbar(root):
    l = LAYOUT
    bar = group(root,"performance-scale")
    gradient = element(element(bar,"defs"),"linearGradient",id="viridis",
                       x1="0%",y1="100%",x2="0%",y2="0%")
    colors = PALETTE["scale"]
    for i,color in enumerate(colors):
        element(gradient,"stop",offset=i/(len(colors)-1),stop_color=color)
    height=l["bottom"]-l["top"]
    rect(bar,l["bar_x"],l["top"],l["bar_width"],height,"url(#viridis)")
    lo,hi=COLOR_LIMITS
    for value in LEGEND_TICKS:
        y=l["bottom"]-(value-lo)/(hi-lo)*height
        tick(bar,l["bar_x"]+l["bar_width"],y,l["tick_length"],0)
        label(bar,2001.6,y+6.4,str(value),FONTS["tick"],"start")
    label(bar,0,0,"Performance (GOP/s)",FONTS["tick"],
          transform="translate(2058.8 293.5) rotate(-90)")


def main():
    l = LAYOUT
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",
                      width=str(l["width"]),height=str(l["height"]),
                      viewBox=f'0 0 {l["width"]} {l["height"]}',
                      attrib={"font-family":FONTS["serif"]})
    rect(root,0,0,l["width"],l["height"],PALETTE["paper"])
    draw_heatmap(root)
    titles=group(root,"titles")
    label(titles,1037.8,36.9,TITLE,FONTS["title"])
    axis_title(titles,1037.8,629.4,"Workload in a single compute tile: Spatial Tile size (8, ",
               "Q","KN",")")
    axis_title(titles,37.5,293.5,"API Tile sizes (","S","MKN",") legal for i8xi8",-90)
    draw_colorbar(root)
    # Keep mixed-content math labels free of indentation whitespace.
    ET.indent(root)
    for node in root.iter("tspan"):
        node.tail = None
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
