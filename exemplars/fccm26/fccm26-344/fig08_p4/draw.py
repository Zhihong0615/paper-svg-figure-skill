"""Generate the editable two-FPGA topology in Figure 8 using only the stdlib."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "scheduler": "#D5E8D4",
    "remote": "#B7C7B4", "receive": "#82B266", "send": "#9573A5",
    "local_in": "#D6B555", "local_out": "#6C8EBE", "control": "#B75350",
}
FONTS = {"family": "Liberation Sans", "size": 23.4, "leading": 29}
LAYOUT = {
    "canvas": (1951, 683), "panels": [("n", 0, 0), ("m", 977.85, -1)],
    "frame": (22.95, 23.24, 950.89, 532.36),
    "scheduler": (33.28, 35.72, 459.22, 380.8),
    "remote_band": (33.28, 380.8, 725.28, 520.15),
    "network": (41.53, 44.67, 203.9, 505.92),
    "unit_rows": [79.12, 184.02, 290.55, 397.23],
    "queue_rows": [91.14, 196.76], "pe_rows": [83.42, 188.78],
    "remote_server": (459.69, 398.61, 645.35, 500.83),
    "ethernet": (22.66, 583.55, 1928.73, 660.58),
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def box(parent, bounds, fill="paper", stroke=2.9):
    x, y, right, bottom = bounds
    element(parent, "rect", x=x, y=y, width=right-x, height=bottom-y,
            fill=PALETTE.get(fill, fill), stroke=PALETTE["ink"] if stroke else "none",
            stroke_width=stroke)


def label(parent, x, baseline, lines, bold=False):
    for i, line in enumerate(lines):
        element(parent, "text", x=x, y=baseline+i*FONTS["leading"],
                font_weight="bold" if bold else "normal").text = line


def coords(points):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in points)


def arrow(parent, points, color="ink", both=False):
    """Trim the shaft at each triangular head's base, including elbow routes."""
    width, length, half = (1.94, 16.5, 8.3) if color == "ink" else (5.85, 27, 13.55)
    fill = PALETTE[color]
    shaft = list(points)
    for end, neighbor in ([(-1, -2), (0, 1)] if both else [(-1, -2)]):
        x, y = points[end]
        dx, dy = x-points[neighbor][0], y-points[neighbor][1]
        norm = hypot(dx, dy)
        dx, dy = dx/norm, dy/norm
        bx, by = x-length*dx, y-length*dy
        head = [(x,y), (bx-half*dy, by+half*dx), (bx+half*dy, by-half*dx)]
        element(parent, "polygon", points=coords(head), fill=fill)
        shaft[end] = (bx+dx*.3, by+dy*.3)
    element(parent, "polyline", points=coords(shaft), fill="none", stroke=fill,
            stroke_width=width)


def draw_panel(root, name, dx, dy):
    p = group(root, f"fpga-{name}", transform=f"translate({dx} {dy})")
    box(p, LAYOUT["frame"], "none", 3.9)
    box(p, LAYOUT["scheduler"], "scheduler", 0)
    box(p, LAYOUT["remote_band"], "remote", 0)
    label(p, 385.6, 62+(name=="m"), ["Scheduler"], True)
    label(p, 712.4+(name=="m")*.8, 68-(name=="m"), [f"FPGA {name}"], True)

    local = group(p, f"local-network-{name}")
    box(local, LAYOUT["network"], "none", 3.9)
    label(local, 123.4, 68+(name=="m"), ["Local Network"])
    baselines = (117, 222, 327, 435)
    for i, y in enumerate(LAYOUT["unit_rows"]):
        unit = group(local, f"task-unit-{name}-{i+1}")
        box(unit, (76.02, y, 169.37, y+86))
        label(unit, 123.45, baselines[i]-(name=="m"), ["Task","Unit"])

    for i, (qy, py) in enumerate(zip(LAYOUT["queue_rows"], LAYOUT["pe_rows"])):
        lane = group(p, f"compute-lane-{name}-{i+1}")
        box(lane, (323.51, qy, 436.41, qy+61.78))
        px = 498.52+i*.6
        box(lane, (px, py, px+106.72, py+77.1))
        for x, second in [(380.3, "Queue"), (552.6, "PE")]:
            label(lane, x, baselines[i]-(name=="m"), ["Task", second])
        y = (123.07, 228.17)[i]
        for start, end, offset in [(170.65, 324.2, .2), (437.75,px+.45,.1),
                                    (px+107.96, 805.5, .7*i)]:
            adj = -.5 if start > 600 else 0
            arrow(lane, [(start,y+adj), (end,y+adj+offset)], both=True)

    sched = group(p, f"scheduler-server-{name}")
    box(sched, (321.49, 290.95, 438.41, 376.82))
    label(sched, 380.5, 327+(name=="m"), ["Scheduler","Server"])
    arrow(sched, [(170.65,334.45), (322.1,334.88)], both=True)
    arrow(sched, [(439.84,313.49), (807.1,314.09)], both=True)
    memory = group(p, f"memory-{name}")
    box(memory, (805.98,55.98,923.02,500.89))
    label(memory, 863.5, 273-(name=="m"), ["Memory","Hierarchy"])

    remote = group(p, f"remote-task-server-{name}")
    arrow(remote, [(438.9,334.75),(480.64,336.02),(480.2,400.1)], "control")
    label(remote, 526, 349+(name=="m"), ["Steal /","Serve"])
    arrow(remote, [(459.6,418.3),(171.13,418.3)], "local_out")
    arrow(remote, [(170.9,441.17),(460.45,441.17)], "local_in")
    arrow(remote, [(390.42,584.5),(390.42,476.27),(460.49,476.27)], "receive")
    arrow(remote, [(645.4,476.27),(702.16,476.27),(702.16,584.48)], "send")
    box(remote, LAYOUT["remote_server"], stroke=3.9)
    label(remote, 553.1 - 1.5*(name=="m"), 444-(name=="m"), ["Remote Task","Server"], True)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    root.attrib.update({"font-family": FONTS["family"], "font-size": str(FONTS["size"]),
                        "text-anchor": "middle"})
    box(root, (0, 0, w, h), stroke=0)
    bus = group(root, "ethernet-star-network")
    box(bus, LAYOUT["ethernet"], stroke=3.9)
    label(bus, 974.7, 629, ["Ethernet Star Network"])
    for panel in LAYOUT["panels"]:
        draw_panel(root, *panel)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
