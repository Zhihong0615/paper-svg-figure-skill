"""Generate the editable two-panel resource-sharing diagram from explicit geometry."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", input="#ff7e2a",
               intermediate="#0000ff", output="#008000", state="#d40000")
FONTS = dict(family="DejaVu Sans", label=22.2, caption=28.2)
LAYOUT = dict(width=491, height=363, divider=213.5, radius=22.53,
              wide=(29.9, 20.4), stroke=4.26, branch_spacing=121.64)
# The state numbers persist across the two representations.
SHARED_STATES = [
    ("S0", 18.85, 91), ("S3", 18.85, 108.1),
    ("S1", 180.4, 91), ("S3", 180.4, 108.1),
    ("S2", 51.0, 193.1), ("S5", 51.0, 210.1),
    ("S4", 30.75, 269.05), ("S7", 163.7, 270.1)]
BRANCHES = [
    ("ab", ("S0", "S1", "S2", "S4")),
    ("cd", ("S3", "S3", "S5", "S7"))]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def label(parent, word, x, baseline, color="ink", anchor="start", size=None):
    element(parent, "text", x=x, y=baseline, font_size=size or FONTS["label"],
            text_anchor=anchor, fill=PALETTE[color]).text = word


def operation(parent, name, x, y, kind, symbol="=", wide=False, offset=(0, 0)):
    g = group(parent, name)
    rx, ry = LAYOUT["wide"] if wide else (LAYOUT["radius"], ) * 2
    element(g, "ellipse", cx=x, cy=y, rx=rx, ry=ry, fill=PALETTE["paper"],
            stroke=PALETTE[kind], stroke_width=LAYOUT["stroke"])
    label(g, symbol, x+offset[0], y+6.3+offset[1], anchor="middle")


def wire(parent, points, width):
    element(parent, "polyline", points=" ".join(f"{x:g},{y:g}" for x, y in points),
            fill="none", stroke=PALETTE["ink"], stroke_width=width)


def arrow(parent, points, direction=(0, 1)):
    """Orthogonal wire terminated by a separate open chevron."""
    x, y = points[-1]
    dx, dy = direction
    wire(parent, points, LAYOUT["stroke"])
    back, half = 9, 9
    wire(parent, [(x-back*dx+half*dy, y-back*dy-half*dx), (x, y),
                  (x-back*dx-half*dy, y-back*dy+half*dx)], 3.2)


def input_pin(parent, name, x, baseline, tip):
    label(parent, name, x + {"c": -.9, "b": .45}.get(name, 0), baseline, anchor="middle")
    arrow(parent, [(x, tip-14), (x, tip)])


def sharing(root):
    panel = group(root, "sharing")
    nodes = group(panel, "sharing-operations")
    edges = group(panel, "sharing-connections")
    for letter, x in zip("acbd", (68, 92.7, 133.9, 158.8)):
        input_pin(edges, letter, x, 53, 69.25)
    for x, tip, direction in [(75.7, 88.9, 1), (149.2, 136.2, -1)]:
        arrow(edges, [(x, 112), (x, 136.5), (tip, 136.5)], (direction, 0))
    arrow(edges, [(112.8, 158), (112.8, 171.3)])
    wire(edges, [(112.8, 216.5), (112.8, 223.5)], LAYOUT["stroke"])
    for x in (85, 137):
        arrow(edges, [(112.8, 223.5), (x, 223.5), (x, 236.5)])
    operation(nodes, "shared-input-ac", 79.9, 90.5, "input", wide=True, offset=(-.8, .15))
    operation(nodes, "shared-input-bd", 145.7, 90.5, "input", wide=True, offset=(-1.4, .15))
    operation(nodes, "shared-add", 112.8, 136.7, "ink", "+")
    operation(nodes, "shared-intermediate", 112.1, 194.15, "intermediate", wide=True, offset=(.45, -.1))
    operation(nodes, "shared-output-s4", 84.73, 261, "output", offset=(-.6, 0))
    operation(nodes, "shared-output-s7", 137.2, 261.41, "output", offset=(.5, -.7))
    states = group(panel, "sharing-states")
    for word, x, y in SHARED_STATES:
        label(states, word, x, y, "state")
    label(panel, "a) Sharing", 38.7, 336.1, size=FONTS["caption"])


def branch(parent, index, letters, states):
    dx = index * LAYOUT["branch_spacing"]
    panel = group(parent, f"branch-{letters}", transform=f"translate({dx} 0)")
    nodes = group(panel, f"operations-{letters}")
    edges = group(panel, f"connections-{letters}")
    for letter, x in zip(letters, (255.7, 305.6)):
        input_pin(edges, letter, x, 37, 53.6)
    for start, end in ((255.8, 272.1), (306.1, 289.3)):
        arrow(edges, [(start, 101.3), (start, 109.3), (end, 109.3), (end, 133)])
    for top, bottom in ((180, 192.5), (240, 253.5)):
        arrow(edges, [(278.9, top), (278.9, bottom)])
    operation(nodes, f"input-{letters[0]}", 256.15, 77.4, "input", offset=(-.25, -.7))
    operation(nodes, f"input-{letters[1]}", 306.37, 77.4, "input", offset=(.3, -.7))
    operation(nodes, f"add-{letters}", 279.55, 155.6, "ink", "+", offset=(0, .25))
    operation(nodes, f"intermediate-{letters}", 279.76, 215.85, "intermediate", offset=(-.5, 0))
    operation(nodes, f"output-{letters}", 279.76, 276.4, "output", offset=(-.5, -.45))
    tags = group(panel, f"states-{letters}")
    for state, (x, y) in zip(states, [(219, 116.1), (320.7+index*2.25, 57.1+index*2),
                                    (225.75, 224), (225.75, 285)]):
        label(tags, state, x, y, "state")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}",
                      attrib={"font-family":FONTS["family"]})
    element(root, "title").text = "Resource sharing handling in HACE"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    element(root, "line", id="divider", x1=LAYOUT["divider"], x2=LAYOUT["divider"],
            y1=22, y2=343, stroke=PALETTE["ink"], stroke_width=2.8, stroke_dasharray="2.84 8.51")
    sharing(root)
    panel = group(root, "no-sharing")
    for index, spec in enumerate(BRANCHES):
        branch(panel, index, *spec)
    label(panel, "b) No sharing", 237.7, 337.05, size=FONTS["caption"]-.1)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
