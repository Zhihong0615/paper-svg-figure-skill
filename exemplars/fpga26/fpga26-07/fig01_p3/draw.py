"""Generate the editable before/after network diagram in Figure 1."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", node="#1F1F1F", edge="#404040",
               arrow="#808080", ink="#000000")
FONTS = {"label": "DejaVu Sans Mono"}
LAYOUT = {
    "canvas": (842, 263),
    "dense_x": (37.78, 131.13, 224.94, 318.36),
    "quantized_x": (523.25, 616.90, 710.48, 804.03),
    "rows": ((38.06, 100.42, 162.88, 225.12), (69.17, 131.70, 193.99),
             (69.17, 131.70, 193.99), (100.42, 162.88)),
    "dense_ring": (12.70, 12.67, 9.43),
    "quantized_rows": ((38.35, 100.72, 163.05, 225.46), (69.54, 131.93, 194.23),
                       (69.56, 131.93, 194.20), (100.75, 163.08)),
    "edge_width": 8.64,
    "edge_unit": 1.60,
    "arrow": (362.87, 129.06, 460.57, 482.53, 5.54, 13.66),
    "label": ("HGQ", 370.55, 182.04, 42.4, -0.36),
}

# Indices identify surviving activations in each original layer.
SURVIVORS = ((0, 1, 2, 3), (0, 2), (0, 1, 2), (0, 1))
# Ring stroke classes and edge stroke classes are illustrative relative widths.
RING_CLASSES = ((2, 3, 1, 4), (5, 3), (2, 5, 1), (2, 5))
CONNECTIONS = (
    ((1, 0), (3, 2), (1, 1), (4, 4)),
    ((2, 3, 0), (1, 4, 1)),
    ((0, 2), (2, 4), (1, 1)),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float)
        else str(v) for k, v in attrs.items()
    })


def network(svg, quantized):
    name = "quantized" if quantized else "dense"
    group = element(svg, "g", id=name + "-network")
    edges = element(group, "g", id=name + "-weights", stroke=PALETTE["edge"])
    nodes = element(group, "g", id=name + "-activations", fill=PALETTE["paper"],
                    stroke=PALETTE["node"])
    row_positions = LAYOUT["quantized_rows" if quantized else "rows"]
    columns = []
    for layer, (x, rows) in enumerate(zip(LAYOUT[name + "_x"], row_positions)):
        column = []
        indices = SURVIVORS[layer] if quantized else range(len(rows))
        for j, i in enumerate(indices):
            y = rows[i]
            column.append((x, y))
            rx, ry, width = LAYOUT["dense_ring"]
            if quantized:
                level = RING_CLASSES[layer][j]
                rx, ry = 12.49, 13.05
                width = level * 1.72
                if level == 5:
                    rx, ry = 12.80, 12.80
            element(nodes, "ellipse", id=f"{name}-node-{layer}-{i}", cx=x, cy=y,
                    rx=rx, ry=ry, stroke_width=width)
        columns.append(column)

    for layer, (sources, destinations) in enumerate(zip(columns, columns[1:])):
        for i, (x1, y1) in enumerate(sources):
            for j, (x2, y2) in enumerate(destinations):
                width = (CONNECTIONS[layer][i][j] * LAYOUT["edge_unit"]
                         if quantized else LAYOUT["edge_width"])
                if width:
                    element(edges, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke_width=width)


def transformation(svg):
    group = element(svg, "g", id="quantization-step")
    x, y, neck, tip, shaft, head = LAYOUT["arrow"]
    points = [(x, y-shaft), (neck, y-shaft), (neck, y-head), (tip, y),
              (neck, y+head), (neck, y+shaft), (x, y+shaft)]
    element(group, "polygon", points=" ".join(f"{a:.2f},{b:.2f}" for a, b in points),
            fill=PALETTE["arrow"], stroke=PALETTE["ink"], stroke_width=2.15)
    label, x, y, size, tracking = LAYOUT["label"]
    element(group, "text", x=x, y=y, font_family=FONTS["label"], font_size=size, letter_spacing=tracking,
            fill=PALETTE["ink"]).text = label


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "High granularity quantization of weights and activations"
    element(svg, "rect", id="background", width=w, height=h, fill=PALETTE["paper"])
    network(svg, False)
    transformation(svg)
    network(svg, True)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
