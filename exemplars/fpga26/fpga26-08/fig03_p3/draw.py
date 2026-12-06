"""Generate the editable dataflow component key using SVG user-space pixels."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "steer": "#76C1EB",
    "fork": "#EC968D", "join": "#BE8DEC", "endpoint": "#D5D5D5",
    "buffer": "#68BAAC", "init": "#68EAD3", "token": "#CCCCCC",
}
FONTS = {"label": "DejaVu Sans", "size": 19.4, "barred": "DejaVu Serif", "mono": "DejaVu Sans Mono", "symbol": 32.3}
LAYOUT = {
    "canvas": (675, 381), "columns": (157.05, 374.38, 588.68),
    "rows": (67.08, 190.57, 314.05), "width": 129.36, "height": 28.8,
    "stroke": 2.66, "taper": 15, "port_pitch": 27.2,
    "lead": 32.35, "head_length": 9.8, "head_half_width": 3.75,
}
# Column, row, legend text, fill, silhouette, input and output port offsets.
# Port offsets are measured in multiples of port_pitch.
COMPONENTS = {
    "mux": (0, 0, "MUX", "steer", "mux", (-1.08, 1.03), (0,)),
    "branch": (1, 0, "BRANCH", "steer", "branch", (0,), (-1.08, 1.03)),
    "source": (2, 0, "SOURCE", "endpoint", "rect", (), (0,)),
    "fork": (0, 1, "FORK", "fork", "rect", (0,), (-1, 0, 1)),
    "join": (1, 1, "JOIN", "join", "rect", (-1, 0, 1), (0,)),
    "sink": (2, 1, "SINK", "endpoint", "rect", (0,), ()),
    "buffer": (0, 2, "BUFFER", "buffer", "rect", (0,), (0,)),
    "init": (1, 2, "INIT", "init", "rect", (0,), (0,)),
    "initialized-buffer": (2, 2, "BUFFER", "buffer", "rect", (0,), (0,)),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })


def label(parent, x, baseline, value, size=None):
    text = element(parent, "text", x=x, y=baseline, text_anchor="middle",
            font_family=FONTS["label"], font_size=size or FONTS["size"])
    # The reference uses barred capital I and a baseline-aligned J.
    if "I" in value:
        for letter in value:
            glyph = element(text, "tspan")
            if letter == "I":
                glyph.set("font-family", FONTS["barred"])
            if letter == "J":
                glyph.set("font-family", FONTS["mono"])
            glyph.text = letter
    else:
        text.text = value


def arrow(parent, x, y, length, right=False):
    """Draw the shaft and a notched point in a local downward coordinate system."""
    g = element(parent, "g", transform=f"translate({x} {y}) rotate({-90 if right else 0})")
    base = length - LAYOUT["head_length"]
    wing = LAYOUT["head_half_width"]
    element(g, "line", x1=0, x2=0, y1=0, y2=base + 1.8,
            stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"])
    element(g, "polygon", points=f"0,{length} {-wing},{base} 0,{base+1.45} {wing},{base}")


def component(root, name, spec):
    col, row, title, fill, shape, inputs, outputs = spec
    x, y = LAYOUT["columns"][col], LAYOUT["rows"][row]
    g = element(root, "g", id=name, transform=f"translate({x} {y})")
    w, h = LAYOUT["width"] / 2, LAYOUT["height"] / 2
    lead = LAYOUT["lead"]
    ports = element(g, "g", id=f"{name}-ports")
    for offset in inputs:
        arrow(ports, offset * LAYOUT["port_pitch"], -h - lead, lead - 1)
    for offset in outputs:
        arrow(ports, offset * LAYOUT["port_pitch"], h, lead)
    if shape in ("mux", "branch"):
        dx = -w - (23.3 if shape == "mux" else 23.2)
        arrow(ports, dx, 1.55, 30.7, right=True)
        label(ports, dx - 27.3, 7.05, "cond")
        fy = -25.1 if shape == "mux" else 36.9
        label(ports, -42.1, fy, "F")
        label(ports, 41, fy, "T")
    style = dict(fill=PALETTE[fill], stroke=PALETTE["ink"], stroke_width=LAYOUT["stroke"],
                 stroke_linejoin="round")
    if shape == "rect":
        element(g, "rect", x=-w, y=-h, width=2*w, height=2*h, rx=.42, **style)
    else:
        top = w - (LAYOUT["taper"] if shape == "branch" else 0)
        bottom = w - (LAYOUT["taper"] if shape == "mux" else 0)
        element(g, "polygon", points=f"{-top},{-h} {top},{-h} {bottom},{h} {-bottom},{h}", **style)
    initialized = name == "initialized-buffer"
    label_x = {"MUX": -0.8, "FORK": -0.9}.get(title, 0)
    label_size = 20.05 if title == "BUFFER" else FONTS["size"]
    label(g, -10.2 if initialized else label_x, 7.3 if row == 1 else 7.05, title, label_size)
    if initialized:
        token = element(g, "g", id="initial-token")
        element(token, "circle", cx=44.6, cy=0, r=10.85, fill=PALETTE["token"],
                stroke=PALETTE["ink"], stroke_width=1.15)
        label(token, 44.6, 7.9, "X", 22.5)


def main():
    width, height = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    element(root, "title").text = "Dataflow components"
    element(root, "rect", width=width, height=height, fill=PALETTE["paper"])
    for name, spec in COMPONENTS.items():
        component(root, name, spec)
    equality = element(root, "g", id="equivalence")
    label(equality, sum(LAYOUT["columns"][1:]) / 2, LAYOUT["rows"][2]+9.7, "=", FONTS["symbol"])
    ET.indent(root, space="  ")
    # Pretty-printing must not insert visible spaces between glyph spans.
    for caption in root.iter("text"):
        if len(caption):
            caption.text = None
            for span in caption:
                span.tail = None
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
