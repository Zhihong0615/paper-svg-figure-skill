"""Generate the editable KAN basis-function schematic using only the standard library."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "page": "#FFFFFF", "panel": "#FEFFFF", "ink": "#000000",
    "coral": "#F47A6C", "green": "#67A866", "pink": "#E47CAC",
    "peach": "#FCA194", "blue": "#67ABD5",
}
FONTS = {"serif": "Nimbus Roman", "math": "DejaVu Math TeX Gyre"}
LAYOUT = {
    "width": 780, "height": 482, "panel": (20, 20, 740, 442),
    "axis": (20.5, 381.65, 738.5, 9.3), "ticks": (162.55, 317.8, 464.4, 611),
    "tick_y": 356.1, "tick_height": 60.3, "tick_width": 7.7,
    "basis_width": 4.6, "activation_width": 7.65,
}

# Each landmark gives x, y and dy/dx. Horizontal tangents locate the extrema.
ACTIVATION = [
    (159.2,121.4,-2.32), (195,67,-1.06), (241,33.8,-.44),
    (282,24.65,0), (316,32.5,.50), (374,58.15,0), (403,47.8,-.63),
    (440,31.05,0), (470,44.81,.76), (501.7,61.1,0), (530,45.99,-.87), (558.2,30.4,0),
    (579,40.1,1.28), (596,84.6,3.81), (607,112.4,1.45), (615.1,121.4,.78),
]
# The outer lobes are cropped by the left and right edges of the plotted grid.
# Entries pair a color and its direct-label origin with the lobe's landmarks.
BASES = [
    ("coral", (80,282), [(29,313.3,-.34),(85,304.45,0),(170,317.6,.27), (245,344.7,.46),(314,381.4,.59)]),
    ("green", (210,284), [(25.5,382.4,-.64), (82,350.25,-.50),(135,326.9,-.36),(237,306.3,0),(348,329.36,.38), (400,351.27,.48),(460,382.9,.56)]),
    ("pink", (361,282), [(168.7,379.9,-.64),(278,324.1,-.36),(381,303.2,0),(492,326.43,.38), (550,351.4,.48),(603,380,.59)]),
    ("peach", (511,284), [(321,380.4,-.64),(431,325.2,-.36),(533.5,304.8,0),(644,328.3,.37),(754.4,381.6,.59)]),
    ("blue", (642,284), [(470.4,380,-.65),(577,325.5,-.38),(693.8,302.9,0),(753.6,309.2,.21)]),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_','-'): str(v) for k,v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def rect(parent, bounds, fill):
    x,y,w,h = bounds
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=fill)


def spline(parent, knots, color, width):
    """Convert cubic Hermite intervals into editable cubic Bézier segments."""
    x,y,s = knots[0]
    parts = [f"M {x} {y}"]
    for nx,ny,ns in knots[1:]:
        d = (nx-x)/3
        parts.append(f"C {x+d:.3f} {y+s*d:.3f} {nx-d:.3f} {ny-ns*d:.3f} {nx} {ny}")
        x,y,s = nx,ny,ns
    element(parent, "path", d=" ".join(parts), fill="none", stroke=color, stroke_width=width)


def label(parent, value, x, y, size, italic=False, **attrs):
    node = element(parent, "text", x=x, y=y, font_family=FONTS["serif"],
                   font_size=size, font_style="italic" if italic else "normal", **attrs)
    node.text = value


def draw_grid(svg):
    grid = group(svg,"interval-grid")
    for x,start,end in [(162.6,126.55,420),(611.05,127.95,416)]:
        element(grid,"line",x1=x,x2=x,y1=start,y2=end,stroke=PALETTE["ink"],
                stroke_width=3.1,stroke_dasharray="3.09 3.09")
    rect(grid,LAYOUT["axis"],PALETTE["ink"])
    for x in LAYOUT["ticks"]:
        w = LAYOUT["tick_width"]
        rect(grid,(x-w/2,LAYOUT["tick_y"],w,LAYOUT["tick_height"]),PALETTE["ink"])
    label(grid,"a",151,455.1,47,True)
    label(grid,"b",599.3,461,47,True)


def draw_basis(svg):
    bases = group(svg,"basis-functions")
    for index,(key,(x,y),knots) in enumerate(BASES,1):
        g = group(bases,f"basis-{index}",fill=PALETTE[key])
        spline(g,knots,PALETTE[key],LAYOUT["basis_width"])
        label(g,"B",x,y,29,True)
        label(g,str(index),x+17.2,y+7.5,20)
        label(g,"(",x+26.8,y,29)
        label(g,"x",x+37,y,29,True)
        label(g,")",x+49.9,y,29)


def draw_formula(svg):
    g = group(svg,"activation-equation")
    label(g,"ϕ",0,0,50,True,transform="translate(209 167.2) scale(1.16 1)")
    for x in [241.1,498.8]:
        label(g,"(",x,167,50)
        label(g,"x",x+17.3,167,50,True)
        label(g,")",x+38.5,167,50)
    rect(g,(312.4,147.9,29.1,2.9),PALETTE["ink"])
    rect(g,(312.4,158.0,29.1,2.9),PALETTE["ink"])
    # Display-size summation with straight diagonals and curved terminal serifs.
    element(g,"path",id="summation",d=(
        "M 363.2 118.85 H 411.3 V 136.3 H 409.7 "
        "Q 407.9 123.4 396.4 123.4 H 377.1 L 397.8 151.4 "
        "L 374.5 181.6 H 401.5 Q 411.6 181.6 414.9 170.1 "
        "H 416.7 L 412.1 190.6 H 361.4 L 389.1 154.4 Z"))
    label(g,"5",380.1,111.2,35)
    label(g,"i",363,228,35,True)
    rect(g,(375,214.45,20.9,2.1),PALETTE["ink"])
    rect(g,(375,221.6,20.9,2.1),PALETTE["ink"])
    label(g,"1",397,228,35)
    for letter,x,sub in [("c",429,449.2),("B",460.5,489.2)]:
        label(g,letter,x,167,50,True)
        label(g,"i",sub,180,35,True)


def main():
    w,h = LAYOUT["width"],LAYOUT["height"]
    svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                     viewBox=f"0 0 {w} {h}")
    element(svg,"title").text = "KAN activation and its five B-spline basis functions"
    rect(svg,(0,0,w,h),PALETTE["page"])
    rect(svg,LAYOUT["panel"],PALETTE["panel"])
    draw_grid(svg)
    draw_basis(svg)
    spline(group(svg,"activation-curve"),ACTIVATION,PALETTE["ink"],LAYOUT["activation_width"])
    draw_formula(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
