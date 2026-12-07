"""Draw the DSP48E2 CAM cell in the reference image's pixel coordinate system."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {"paper": "#ffffff", "ink": "#221f1f", "selector": "#062432"}
FONTS = {"family": "Liberation Sans", "weight": "bold", "label": 24.9, "title": 28.5}
LAYOUT = {
    "canvas": (1048, 375), "frame": (116.52, 52.15, 685.92, 301.32),
    "register_x": 160.5, "register_width": 164.47, "register_height": 45.6,
    "stroke": 2.67, "arrow_length": 10.7, "arrow_width": 10.7,
    "alu": (615.15, 188.95, 42.9), "comparator": (744.55, 188.95, 31.55),
}
# Port name, bit count, register top, bus height, port label position,
# width label position, slash midpoint, register label baseline.
PORTS = (
    ("B", 18, 85.7, 109.7, (20, 117.88), (62, 102.85), (96.5, 110.5), 118),
    ("A", 30, 149.47, 174.43, (20.07, 181), (61.92, 166.73), (96.5, 174.1), 182),
    ("C", 48, 233.77, 257.77, (21.42, 265.8), (58.78, 247.92), (91.2, 257.85), 266),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def label(parent, x, y, value, size=None):
    element(parent, "text", x=x, y=y, font_size=size or FONTS["label"],
            fill=PALETTE["ink"], stroke="none").text = str(value)


def points(coords):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in coords)


def wire(parent, *coords, arrow=False):
    coords = list(coords)
    if arrow:
        x, y = coords[-1]
        dx, dy = x-coords[-2][0], y-coords[-2][1]
        length = hypot(dx, dy)
        ux, uy = dx/length, dy/length
        half = LAYOUT["arrow_width"]/2
        bx, by = x-ux*LAYOUT["arrow_length"], y-uy*LAYOUT["arrow_length"]
        coords[-1] = (bx, by)
        triangle = ((x,y), (bx-uy*half,by+ux*half), (bx+uy*half,by-ux*half))
        element(parent, "polygon", points=points(triangle), stroke="none", fill=PALETTE["ink"])
    element(parent, "polyline", points=points(coords), fill="none", stroke_linejoin="round")


def register_bank(root):
    bank = group(root, "input-registers")
    for port, bits, top, y, port_pos, width_pos, (sx,sy), baseline in PORTS:
        g = group(bank, f"register-{port}")
        wire(g, (47 if port=="C" else 45.8,y), (160.5 if port=="C" else 159,y), arrow=True)
        wire(g, (sx-7.6,sy+15), (sx+7.6,sy-15))
        label(g, *port_pos, port, 25.5)
        label(g, *width_pos, bits, 25.2)
        element(g, "rect", x=LAYOUT["register_x"], y=top, width=LAYOUT["register_width"],
                height=LAYOUT["register_height"], rx=1.5, fill=PALETTE["paper"])
        label(g, 196.92, baseline + 0.04, "register")


def selector(parent, name, x, y, signal, bit_pos, route):
    g = group(parent, name)
    width, height, inset = 27.1, 77.6, 9
    corners = ((x,y), (x+width,y+inset), (x+width,y+height-inset), (x,y+height))
    element(g, "polygon", points=points(corners), stroke=PALETTE["selector"], fill=PALETTE["paper"])
    label(g, *signal)
    wire(g, *route, arrow=True)
    bx, by = bit_pos
    wire(g, (bx-7.6, by+15), (bx+7.6, by-15))
    label(g, bx-27.45, by-11.55, "48")


def operation(parent, name, geometry, text_pos, value, size):
    g = group(parent, name)
    x, y, r = geometry
    element(g, "circle", cx=x, cy=y, r=r, fill=PALETTE["paper"])
    label(g, *text_pos, value, size)


def draw():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}")
    root.set("font-family", FONTS["family"])
    root.set("font-weight", FONTS["weight"])
    root.set("stroke", PALETTE["ink"])
    root.set("stroke-width", str(LAYOUT["stroke"]))
    element(root, "title").text = "DSP-based CAM cell"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"], stroke="none")
    frame = group(root, "slice-boundary")
    x,y,w,h = LAYOUT["frame"]
    element(frame, "rect", x=x, y=y, width=w, height=h, rx=12, fill="none")
    label(frame, 349.19, 40.7, "DSP48E2 slice", FONTS["title"])
    register_bank(root)
    routes = group(root, "register-routing")
    wire(routes, (325,109.7), (438.3,109.7), arrow=True)
    wire(routes, (325,174.43), (374.97,174.43), (374.97,109.7))
    element(routes, "circle", cx=376.35, cy=109.7, r=9.65, stroke="none", fill=PALETTE["ink"])
    wire(routes, (325,257.77), (438.2,257.77), arrow=True)
    wire(routes, (452.5,165.5), (453.45,210))
    selector(root, "concatenated-operand", 438.93, 92.95, (391.15,87.7,"A:B"),
             (509.7,131.1), [(466,130.85),(545.8,130.85),(585.2,160.2)])
    selector(root, "operand-c", 439.67, 205.1, (400.4,250.74,"C"),
             (513.2,245.35), [(466.8,245),(548,245),(585.3,219.2)])
    controls = group(root, "mode-controls")
    wire(controls, (453.3,306.2), (453.3,277.7), arrow=True)
    label(controls, 291.11,335.74, "OPMODE = 9'b000110011")
    wire(controls, (615.13,96.2), (615.13,146.2), arrow=True)
    label(controls, 509.34,87.78, "ALUMODE = 4'b0100", 25)
    operation(root, "logic-unit", LAYOUT["alu"], (586.7,199.63), "ALU", 28.04)
    compare = group(root, "masked-comparison")
    wire(compare, (658,188.85), (713,188.85), arrow=True)
    wire(compare, (744.5,269.7), (744.5,220.3), arrow=True)
    wire(compare, (729,252.8), (763,242.8))
    label(compare,694.45,256.58,"48")
    label(compare,709.1,293.63,"MASK")
    operation(compare, "equality", LAYOUT["comparator"], (733.25,201.96), "=", 37.63)
    out = group(root, "pattern-detect-output")
    wire(out,(776,190.23),(901.6,190.23),arrow=True)
    label(out,815.15,178.4,"PATTERNDETECT", 24.8)
    label(out,814.55,227.03,"True / False", 24.82)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    draw()
