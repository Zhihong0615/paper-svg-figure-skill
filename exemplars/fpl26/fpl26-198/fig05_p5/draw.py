"""Generate an editable SVG of the DGNNFlow latency figure and adjacent table."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#aaaaaa",
    "gpu_base": "#4c78a8", "gpu_opt": "#1f9e89",
    "cpu_base": "#f58518", "cpu_opt": "#e45756", "fpga": "#54a24b",
}
FONTS = {"table": "Nimbus Roman", "chart": "DejaVu Sans"}
LAYOUT = {
    "canvas": (1059, 704),
    "table_edges": (130.55, 307.85, 467.24, 636.76, 789.68, 915.91),
    "table_rules": (106.95, 145.95, 222.30),
    "table_baselines": (134, 173, 210.2),
    "axes": (106.7, 365.4, 1037.7, 658.4),
    "category_origin": 190.96, "category_step": 190.64, "bar_width": 41.94,
    "zero_y": 670.04, "pixels_per_ms": 139.46, "annotation_angle": -35,
}
TABLE = [
    ("Resource", "LUT", "Register", "BRAM", "DSP"),
    ("Available", "872K", "1,743K", "1,344", "5,952"),
    ("Usage", "235,017", "228,548", "488", "601"),
]
# Each pair gives mean latency (ms per graph) and the printed ratio to FPGA.
BATCHES = [
    ("1", ((1.58, 4.36), (0.94, 2.59))),
    ("2", ((0.78, 2.14), (0.47, 1.30))),
    ("4", ((0.40, 1.10), (0.24, 0.65))),
    ("8", ((0.20, 0.56), (0.12, 0.33))),
    ("CPU", ((1.29, 3.54), (0.83, 2.29))),
]
FPGA_MS = 0.36


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def rect(parent, x, y, width, height, color, **attrs):
    return element(parent, "rect", x=x, y=y, width=width, height=height, fill=color, **attrs)


def line(parent, x1, y1, x2, y2, width=1.68, color=PALETTE["ink"], **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=color, stroke_width=width, **attrs)


def label(parent, x, y, value, size, anchor="start", **attrs):
    node = element(parent, "text", x=x, y=y, font_size=size, text_anchor=anchor, **attrs)
    node.text = value
    return node


def resource_table(svg):
    heading = group(svg, "table-heading", font_family=FONTS["table"])
    # The page crop reveals only the bottom five pixels of the table number.
    defs = element(svg, "defs")
    clip = element(defs, "clipPath", id="page-crop")
    rect(clip, 0, 20, 1059, 10, PALETTE["paper"])
    label(heading, 531.5, 24.8, "TABLE I", 33.3, "middle", clip_path="url(#page-crop)")
    # Small capitals are set at two optical sizes with the original tracking.
    words = [
        ("Resource", (45, 69, 87, 103, 124, 145, 164, 183.5)),
        ("Availability", (209.5, 231.5, 248.5, 269.5, 280, 298, 318.5,
                          338, 348.5, 366.5, 377, 394.5)),
        ("and", (424, 444.25, 465.5)), ("Usage", (494.25, 520, 536.5, 556.5, 577)),
        ("on", (603.5, 623.75)), ("AMD", (653.5, 678.75, 709.75)),
        ("Alveo", (744, 769.5, 785, 805.5, 823.5)), ("U50", (852.25, 878.5, 896.5)),
        ("FPGA", (923, 943.5, 963.5, 989)),
    ]
    for word, origins in words:
        node = label(heading, origins[0], 62, "", 33.5)
        for char, x in zip(word, origins):
            span = element(node, "tspan", x=x, font_size=26.8 if char.islower() else 33.5)
            span.text = char.upper()
    table = group(svg, "resource-table", font_family=FONTS["table"])
    edges, rules = LAYOUT["table_edges"], LAYOUT["table_rules"]
    for x in edges:
        line(table, x, rules[0]-.84, x, rules[-1]+.84)
    for y in rules:
        line(table, edges[0], y, edges[-1], y)
    for i, row in enumerate(TABLE):
        row_group = group(table, ("resource-types", "available", "usage")[i])
        for j, value in enumerate(row):
            label(row_group, (edges[j]+edges[j+1])/2, LAYOUT["table_baselines"][i],
                  value, 33.3, "middle", font_weight="bold" if i == 0 and j else "normal")


def ycoord(ms):
    return LAYOUT["zero_y"] - ms * LAYOUT["pixels_per_ms"]


def legend(chart):
    entries = [
        ("fpga", "FPGA", 293.4, 331), ("gpu_base", "GPU (Baseline SW)", 295.4, 351.4),
        ("gpu_opt", "GPU (Optimized SW)", 476.85, 331),
        ("cpu_base", "CPU (Baseline SW)", 476.85, 351.4),
        ("cpu_opt", "CPU (Optimized SW)", 670.55, 331),
    ]
    g = group(chart, "legend")
    for key, title, x, y in entries:
        if key == "fpga":
            line(g, x, y, x+29.3, y, 4.4, PALETTE[key])
        else:
            rect(g, x, y-5, 25.2, 10, PALETTE[key])
        label(g, x+(38.5 if key == "fpga" else 36.3), y+5, title, 14)


def latency_chart(svg):
    chart = group(svg, "latency-chart", font_family=FONTS["chart"])
    legend(chart)
    x0, y0, x1, y1 = LAYOUT["axes"]
    grid = group(chart, "latency-grid")
    for quarter in range(1, 9):
        ms = quarter/4
        y = ycoord(ms)
        line(grid, x0, y, x1, y, 1.27, PALETTE["grid"], stroke_dasharray="1.2686 1.9029", opacity=.9)
        line(grid, x0-7, y, x0, y)
        label(grid, 92.7, y+5, f"{ms:.2f}", 14, "end")
    axis = group(chart, "axis-title", transform="translate(33 512) rotate(-90)")
    label(axis, 0, 0, "Average E2E latency per graph", 16, "middle")
    label(axis, 2.6, 17, "(ms / graph)", 16, "middle")
    bars = group(chart, "latency-bars")
    reference = group(chart, "fpga-reference")
    annotations = group(chart, "bar-annotations")
    width = LAYOUT["bar_width"]
    for i, (category, pair) in enumerate(BATCHES):
        center = LAYOUT["category_origin"] + i * LAYOUT["category_step"]
        g = group(bars, "category-"+category)
        keys = ("cpu_base", "cpu_opt") if category == "CPU" else ("gpu_base", "gpu_opt")
        for j, (ms, ratio) in enumerate(pair):
            x, y = center + (j-1)*width, ycoord(ms)
            rect(g, x, y, width, y1-y, PALETTE[keys[j]])
            # Rotated labels sit a little higher above taller bars.
            ax, ay = x+8.6, y-(2.2+ms*11.1)
            label(annotations, ax, ay, f"{ms:.2f} ({ratio:.2f}×)", 14,
                  transform=f"rotate({LAYOUT['annotation_angle']} {ax} {ay})")
        line(g, center, y1, center, y1+7.2)
        label(g, center, y1+24.7, category, 14, "middle")
    y = ycoord(FPGA_MS)-.5
    line(reference, x0, y, x1, y, 4.4, PALETTE["fpga"])
    rect(reference, 192.5, 603.8, 121.3, 20.3, PALETTE["fpga"], rx=2, opacity=.2)
    label(reference, 195, 618.1, f"FPGA: {FPGA_MS:.2f} ms", 15.8)
    rect(chart, x0, y0, x1-x0, y1-y0, "none", stroke=PALETTE["ink"], stroke_width=1.68)


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    resource_table(svg)
    latency_chart(svg)
    ET.indent(svg)
    # Mixed-content tspans must stay adjacent to preserve their advances.
    for node in svg.iter("text"):
        if len(node):
            node.text = None
            for span in node:
                span.tail = None
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
