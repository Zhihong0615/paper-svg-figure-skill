"""Build the DCART pipeline diagram using editable SVG geometry and type."""

from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "ink": "#000000",
    "pcu": "#ccc2d9",
    "sou": "#e4b8b5",
    "buffer": "#f1f2f1",
    "dispatcher": "#92cddc",
    "data": "#00afef",
    "memory": "#9dba60",
    "pcu_frame": "#7d639e",
    "sou_frame": "#d9948f",
    "sou_title": "#923930",
}
FONTS = {"family": "Liberation Serif", "label": 26.05, "title": 31.4}
LAYOUT = {
    "canvas": (794, 383),
    # Frame sides are independently phased to reproduce the dashed corners.
    "frames": [
        ("pcu", (43, 22.55, 585.95, 132.05), (9.8, 15.1, 6.9, -6.2)),
        ("sou", (46.1, 258.8, 678.05, 360.35), (3.5, 3.9, 12.1, -4.4)),
    ],
    # Element ID, fill role, box (x, y, width, height), text, first baseline.
    "nodes": [
        ("scan", "pcu", (56.45, 35.8, 137.45, 64.8), ("Scan_", "Operation"), 62),
        ("prefix", "pcu", (239.65, 36.9, 129, 62.65), ("Get_", "Prefix"), 62),
        ("combine", "pcu", (412.8, 36.9, 162.3, 62.65), ("Combine_", "Operation"), 62),
        ("dispatcher", "dispatcher", (636.25, 36, 136.35, 64.5), ("Dispatcher",), 75),
        ("scan-buffer", "buffer", (21.5, 161.25, 138.5, 43.95), ("Scan_buffer",), 191),
        ("tree-buffer", "buffer", (177.65, 161.25, 135.6, 43.95), ("Tree_buffer",), 191),
        ("shortcut-buffer", "buffer", (334.05, 161.25, 170.05, 43.95), ("Shortcut_buffer",), 191),
        ("bucket-buffer", "buffer", (522.25, 161.25, 162.3, 43.95), ("Bucket_buffer",), 191),
        ("generate", "sou", (55.25, 289.95, 126.65, 62.65), ("Generate_", "Shortcut"), 315),
        ("trigger", "sou", (216.6, 289.95, 122.4, 62.65), ("Trigger_", "Operation"), 315),
        ("traverse", "sou", (373.25, 289.95, 128.45, 62.65), ("Traverse_", "Tree"), 315),
        ("index", "sou", (536, 289.95, 132.1, 62.65), ("Index_", "Shortcut"), 315),
    ],
    "titles": [("PCU", 303.55, 127, "pcu_frame"), ("SOU", 359.3, 286, "sou_title")],
    "data_links": [
        ("scan-prefix", [(193.9, 68.2), (239.65, 68.2)]),
        ("prefix-combine", [(368.65, 68.2), (412.8, 68.2)]),
        ("index-traverse", [(536, 321.3), (501.7, 321.3)]),
        ("traverse-trigger", [(373.25, 321.3), (339, 321.3)]),
        ("trigger-generate", [(216.6, 321.3), (181.9, 321.3)]),
    ],
    "memory_links": [
        ("read-scan", [(90.6, 161.3), (90.6, 125.6), (125.3, 125.6), (125.3, 100.6)]),
        ("write-bucket", [(493.85, 99.6), (493.85, 120.8), (554.9, 120.8), (554.9, 161.3)]),
        ("dispatch-bucket", [(603.3, 161.3), (603.3, 68.2), (636.25, 68.2)]),
        ("assign-operation", [(704.4, 100.5), (704.4, 321.3), (668.1, 321.3)]),
        ("lookup-shortcut", [(459.3, 205.2), (459.3, 224.1), (602.1, 224.1), (602.1, 289.95)]),
        ("fetch-tree", [(282.25, 205.2), (282.25, 248), (437.45, 248), (437.45, 289.95)]),
        ("update-tree", [(277.75, 289.95), (277.75, 268.5), (245.45, 268.5), (245.45, 205.2)]),
        ("write-shortcut", [(118.55, 289.95), (118.55, 231.4), (373.6, 231.4), (373.6, 205.2)]),
    ],
}


def element(parent, tag, **attributes):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attributes.items()})


def points(vertices):
    return " ".join(f"{x:g},{y:g}" for x, y in vertices)


def arrow(parent, name, vertices, color, width, length, half_span):
    group = element(parent, "g", id=name)
    x, y = vertices[-1]
    dx, dy = x - vertices[-2][0], y - vertices[-2][1]
    distance = hypot(dx, dy)
    ux, uy = dx / distance, dy / distance
    bx, by = x - length * ux, y - length * uy
    element(
        group,
        "polyline",
        points=points(vertices[:-1] + [(bx + 0.2 * ux, by + 0.2 * uy)]),
        stroke=color,
        stroke_width=width,
        fill="none",
    )
    element(
        group,
        "polygon",
        points=points(
            [(x, y), (bx - uy * half_span, by + ux * half_span), (bx + uy * half_span, by - ux * half_span)]
        ),
        fill=color,
    )


def label(parent, word, x, y, size, color="ink", bold=False):
    element(
        parent,
        "text",
        x=x,
        y=y,
        text_anchor="middle",
        font_family=FONTS["family"],
        font_size=size,
        font_weight="bold" if bold else "normal",
        fill=PALETTE[color],
    ).text = word


def node(parent, name, role, bounds, lines, baseline):
    x, y, w, h = bounds
    group = element(parent, "g", id=name)
    buffer = role == "buffer"
    element(
        group,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=0 if buffer else 7.2,
        fill=PALETTE[role],
        stroke=PALETTE["ink"],
        stroke_width=2.7 if buffer else 2,
        stroke_linejoin="round",
    )
    for row, line in enumerate(lines):
        label(group, line, x + w / 2, baseline + 26 * row, FONTS["label"], bold=role == "dispatcher")


def build():
    width, height = LAYOUT["canvas"]
    root = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(width),
        height=str(height),
        viewBox=f"0 0 {width} {height}",
    )
    element(root, "title").text = "DCART microarchitecture"
    element(root, "rect", width=width, height=height, fill=PALETTE["paper"])
    for role, (left, top, right, bottom), phases in LAYOUT["frames"]:
        frame = element(
            root,
            "g",
            id=role + "-boundary",
            stroke=PALETTE[role + "_frame"],
            stroke_width=3.9,
            stroke_linecap="round",
            stroke_dasharray="11.7 11.7",
        )
        corners = [(left, top), (right, top), (right, bottom), (left, bottom)]
        for i, (x, y) in enumerate(corners):
            ex, ey = corners[(i + 1) % 4]
            element(frame, "line", x1=x, y1=y, x2=ex, y2=ey, stroke_dashoffset=phases[i])
    flows = element(root, "g", id="pipeline-data-flow")
    for name, vertices in LAYOUT["data_links"]:
        upper = vertices[0][1] < 100
        arrow(
            flows, name, vertices, PALETTE["data"], 9.1, 13.8 if upper else 12.8, 13.85 if upper else 12.8
        )
    boxes = element(root, "g", id="functional-blocks")
    for spec in LAYOUT["nodes"]:
        node(boxes, *spec)
    memory = element(root, "g", id="on-chip-memory-transfers")
    for name, vertices in LAYOUT["memory_links"]:
        arrow(memory, name, vertices, PALETTE["memory"], 5.2, 19.9, 9.95)
    titles = element(root, "g", id="unit-labels")
    for word, x, y, color in LAYOUT["titles"]:
        label(titles, word, x, y, FONTS["title"], color, True)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    build()
