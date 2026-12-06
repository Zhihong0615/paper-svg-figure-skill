"""Draw Figure 5, adjacent-position event compression, using editable SVG."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "event": "#AB9AC0",
    "shared": "#00AFEF", "group1": "#0000CC", "group2": "#00AF50",
    "overlap": "#FF0000",
}
FONTS = {"family": "Nimbus Roman", "bit": 36.5, "label": 30.2, "weight": 30.7}
LAYOUT = {
    "size": (1077, 417),
    "input_x": (23.1, 74, 126.6, 179.1, 231.65, 281.95, 334.1, 386.4, 438.6),
    "input_centers": (47.6, 100.1, 153.1, 205.6, 258.1, 308.1, 360.6, 413.1),
    "result_centers": (536.1, 588.6, 641.6, 694.1, 746.6, 797.1, 849.1, 901.6),
    "input_y": (31.2, 82, 137, 185.6, 239.5),
    "input_baselines": (68, 120, 171.8, 224),
    "result_x": (509.4, 561.9, 614.4, 666.9, 719.5, 769.8, 821.9, 874.2, 926.5),
    "results": (
        ((29.5, 82.7, 132.3, 184.5), (68, 121, 171), (22.9, 184.6), (32.6, 79.1, 66, 120, 155)),
        ((199, 251.6, 301.4, 353.9), (237, 290, 340), (192.7, 360.6), (205.7, 252.3, 240, 293, 329)),
    ),
    "frame_width": 5.7, "grid_width": 3, "overlap_width": 3.8,
}
INPUT = ((1,0,1,0,1,0,1,0), (0,0,1,0,1,0,1,0),
         (1,0,0,0,0,1,1,1), (1,0,0,0,0,0,1,1))
GROUPS = ("group1", "group2")


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, x1, y1, x2, y2, fill="none", stroke="none", width=0):
    return element(parent, "rect", x=x1, y=y1, width=x2-x1, height=y2-y1,
                   fill=PALETTE.get(fill, fill), stroke=PALETTE.get(stroke, stroke),
                   stroke_width=width, stroke_linejoin="round")


def rule(parent, x1, y1, x2, y2, color, width):
    element(parent, "line", x1=x1, x2=x2, y1=y1, y2=y2,
            stroke=PALETTE[color], stroke_width=width)


def label(parent, x, y, value, size="label", anchor="middle", color="ink", bold=False):
    node = element(parent, "text", x=x, y=y, font_family=FONTS["family"],
                   font_size=FONTS[size], text_anchor=anchor, fill=PALETTE[color],
                   font_weight="bold" if bold else "normal")
    node.text = str(value)
    return node


def matrix(parent, rows, xs, ys, baselines, shared=False):
    """All grid rules are drawn once, independent of active cell fills."""
    color = "overlap" if shared else "ink"
    width = LAYOUT["overlap_width" if shared else "grid_width"]
    for i, row in enumerate(rows):
        for j, bit in enumerate(row):
            left, right = xs[j:j+2]
            if bit:
                box(parent, left, ys[i], right, ys[i+1], "shared" if shared else "event")
            centers = LAYOUT["input_centers" if xs == LAYOUT["input_x"] else "result_centers"]
            label(parent, centers[j], baselines[i], bit, "bit")
    box(parent, xs[0], ys[0], xs[-1], ys[-1], stroke=color, width=width)
    for x in xs[1:-1]:
        rule(parent, x, ys[0], x, ys[-1], color, width)
    for y in ys[1:-1]:
        rule(parent, xs[0], y, xs[-1], y, color, width)


def compressed(rows):
    common = tuple(int(all(column)) for column in zip(*rows))
    residual = [tuple(v-c for v,c in zip(row,common)) for row in rows]
    return common, residual


def result_panel(root, index, rows):
    parent = group(root, f"compressed-group-{index+1}")
    xs = LAYOUT["result_x"]
    ys, bases, frame, (top, bottom, acc, res, weight) = LAYOUT["results"][index]
    common, residual = compressed(rows)
    matrix(group(parent, f"overlap-{index+1}"), [common], xs, ys[:2], bases[:1], True)
    matrix(group(parent, f"residuals-{index+1}"), residual, xs, ys[1:], bases[1:])
    box(parent, 504.4, frame[0], 1054, frame[1], stroke=GROUPS[index], width=LAYOUT["frame_width"])
    box(parent, 941.9, top, 1038.1, bottom, stroke="overlap", width=2.6)
    for y, value in ((acc, "acc_ov"), (res, "acc_ov"), (weight, "+ W")):
        label(parent, 992 if value == "+ W" else 991.75, y, value,
              "weight" if value == "+ W" else "label")
    return sum(common) + sum(map(sum,residual))


def legend(root):
    parent = group(root, "legend")
    for i, (x1,x2) in enumerate(((23.1,151), (173.7,301.6))):
        box(parent, x1, 309.5, x2, 361.7, stroke=GROUPS[i], width=LAYOUT["frame_width"])
        label(parent, (87.75, 238.25)[i], 390, f"Group {i+1}")
    box(parent, 325.4, 310.5, 430.3, 362.7, stroke="overlap", width=3.8)
    rule(parent, 377.6, 310.5, 377.6, 362.7, "overlap", 3.8)
    label(parent, 385.8, 390, "Overlap")


def main():
    w,h = LAYOUT["size"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Adjacent-position event compression"
    box(root, 0, 0, w, h, "paper")
    parent = group(root, "input-spike-sequences")
    xs,ys = LAYOUT["input_x"],LAYOUT["input_y"]
    matrix(parent, INPUT, xs, ys, LAYOUT["input_baselines"])
    for i,color in enumerate(GROUPS):
        start = ys[0] if i == 0 else ys[2]
        end = 134.2 if i == 0 else ys[-1]
        box(parent, xs[0], start, xs[-1], end, stroke=color, width=LAYOUT["frame_width"])
    original = sum(map(sum,INPUT))
    label(parent, 242.7, 285, f"Total Events: {original}")
    legend(root)
    total = sum(result_panel(root, i, INPUT[2*i:2*i+2]) for i in range(2))
    counts = group(root, "compressed-event-count")
    label(counts, 732.2, 391, f"Total Events: {total}")
    label(counts, 851.5, 391, f"({total-original})", color="overlap", bold=True)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
