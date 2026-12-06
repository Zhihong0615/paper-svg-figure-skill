"""Generate the editable HardCilk scheduler diagram using only the standard library."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000", "scheduler": "#D5E8D4"}
FONTS = {"family": "Liberation Sans", "block": 26.2, "annotation": 21.8}
# Rectangles use stroke-center bounds (left, top, right, bottom).
LAYOUT = {
    "canvas": (995, 542),
    "scheduler": (20, 20.2, 488.65, 521.55),
    "network": (45, 30, 234.7, 507.4),
    "units": [(82.1, 94.9, 186.6, 191), (82.1, 229.6, 186.6, 325.75),
              (82.1, 365.55, 186.6, 461.7)],
    "queues": [(322.16, 108.45, 448.4, 177.45), (322, 241.44, 448.23, 312.17)],
    "pes": [(546.1, 94.1, 658.4, 191.9), (545.94, 228, 658.23, 325.75)],
    "server": (321.87, 364.52, 452.66, 460.67),
    "memory": (843.95, 32.17, 972.65, 507.36),
    "row_baselines": [(136.15, 168.1), (271.05, 303.0), (408.05, 441.05)],
    "link_y": [(144.12, 144.12), (278.24, 277.85), (414.55, 413.82)],
    "ring_x": 135.5, "ring_left": 61.4, "ring_top": 76.85, "ring_bottom": 493.15,
    "border": 4.34, "shaft": 2.17, "head": (18.6, 9.4),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, bounds, fill, outlined=True):
    left, top, right, bottom = bounds
    return element(parent, "rect", x=left, y=top, width=round(right-left, 3),
                   height=round(bottom-top, 3), fill=fill,
                   stroke=PALETTE["ink"] if outlined else "none", stroke_width=LAYOUT["border"])


def label(parent, x, baseline, content, size=None, bold=False):
    element(parent, "text", x=x, y=baseline, text_anchor="middle", font_family=FONTS["family"],
            font_size=size or FONTS["block"], font_weight="bold" if bold else "normal").text = content


def block(parent, name, bounds, lines, baselines, center=None):
    g = group(parent, name)
    rect(g, bounds, PALETTE["paper"])
    x = center if center is not None else (bounds[0]+bounds[2])/2
    for content, y in zip(lines, baselines):
        label(g, x, y, content)


def arrow(parent, points, both=False):
    """Polyline with triangular tips oriented along its terminal segments."""
    ink = PALETTE["ink"]
    element(parent, "polyline", points=" ".join(f"{x},{y}" for x,y in points),
            fill="none", stroke=ink, stroke_width=LAYOUT["shaft"])
    ends = [(points[-1], points[-2])]
    if both:
        ends.append((points[0], points[1]))
    length, half_width = LAYOUT["head"]
    for (x,y), (px,py) in ends:
        dx, dy = px-x, py-y
        norm = hypot(dx, dy)
        ux, uy = dx/norm, dy/norm
        bx, by = x+length*ux, y+length*uy
        element(parent, "polygon", points=f"{x},{y} {bx-uy*half_width},{by+ux*half_width} "
                                         f"{bx+uy*half_width},{by-ux*half_width}", fill=ink)


def draw():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "HardCilk scheduler"
    rect(svg, (0, 0, w, h), PALETTE["paper"], False)
    scheduler = group(svg, "scheduler")
    rect(scheduler, LAYOUT["scheduler"], PALETTE["scheduler"], False)
    label(scheduler, 401.3, 61.0, "Scheduler", bold=True)
    network = group(scheduler, "local-network")
    rect(network, LAYOUT["network"], "none")
    label(network, 139.8, 57.1, "Local Network")
    units, queues, pes = (LAYOUT[k] for k in ("units", "queues", "pes"))
    ring = group(network, "local-ring")
    x, left, top, bottom = (LAYOUT[k] for k in ("ring_x", "ring_left", "ring_top", "ring_bottom"))
    edge = LAYOUT["border"]/2
    arrow(ring, [(x,units[0][1]), (x,top), (left,top), (left,bottom), (x,bottom), (x,units[-1][3]+edge)])
    for above, below in zip(units, units[1:]):
        arrow(ring, [(x,below[1]), (x,above[3]+edge)])
    baselines = LAYOUT["row_baselines"]
    for i, bounds in enumerate(units):
        block(network, f"task-unit-{i+1}", bounds, ("Task","Unit"), baselines[i], 134.4)
    workers = group(svg, "processing-elements")
    for i, (queue, pe) in enumerate(zip(queues, pes)):
        block(scheduler, f"task-queue-{i+1}", queue, ("Task","Queue"), baselines[i], 385.1)
        block(workers, f"task-pe-{i+1}", pe, ("Task","PE"), baselines[i], 603.0)
    server, memory = LAYOUT["server"], LAYOUT["memory"]
    block(scheduler, "scheduler-server", server, ("Scheduler","Server"), (406.05,439.0), 387.2)
    block(svg, "memory-hierarchy", memory, ("Memory","Hierarchy"), (264.15,297.1), 909.2)
    links = group(svg, "task-transfers")
    for i, (unit, dest) in enumerate(zip(units, [*queues, server])):
        yl, yr = LAYOUT["link_y"][i]
        arrow(links, [(unit[2]+edge,yl), (dest[0]+.6,yr)], both=True)
        if i < len(pes):
            pe = pes[i]
            arrow(links, [(dest[2]+1.3,yr), (pe[0]+1,yr)], both=True)
            arrow(links, [(pe[2]+1.3,yr), (memory[0]+1.6,yr+.35)], both=True)
            label(links, 752.45, (122,255.1)[i], "Access task data", FONTS["annotation"])
        else:
            arrow(links, [(server[2]+1.3,yr), (memory[0]+1,yl+.2)], both=True)
            label(links, 652.0, 399.05, "Offloading tasks from BRAM", FONTS["annotation"])
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    draw()
