"""Rebuild Figure 7 from normalized values recovered from the paper's vector plots."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "grid": "#B0B0B0",
    "bambu": "#6BAED6", "dynamatic": "#FDAE6B",
    "hace-bambu": "#1F77B3", "hace-dynamatic": "#E6540D",
}
FONTS = {"family": "DejaVu Sans", "size": 24.325}
LAYOUT = {
    "width": 2110, "height": 809, "left": 56.28, "top": 52.5,
    "plot_width": 465.76, "plot_height": 231.44,
    "column_pitch": 522.38, "row_pitch": 411.34,
    "series_width": 6.81, "marker_radius": 5.35,
    "legend_x": (280.15, 548.65, 795.3, 1076.9, 1486.8),
    "legend_y": (364.3, 774.95),
}
BENCHMARKS = (*"ABCDEFGH", "Avg")
BASELINES = ("LegUp", "Vivado")
METRICS = ("Clock Cycles", "LUTs", "FFs", "DSPs")
# Upper limit and major tick interval, row-major.
SCALES = ((6,1), (8,1), (6,1), (4,1), (20,2), (15,2), (5,1), (4,1))
SERIES = ("hace-bambu", "hace-dynamatic", "bambu", "dynamatic")
# Row-major panels, then SERIES, then BENCHMARKS. Avg is the reported endpoint.
DATA = (
    (
        (1.7554, 1.5959, 1.503, 1.2617, 0.6023, 0.5184, 5.5275, 2.4959, 1.9077),
        (0.4599, 0.3165, 0.6798, 0.7363, 0.5912, 0.6414, 0.921, 0.3747, 0.5903),
        (0.9098, 1.0908, 1.2549, 1.2617, 0.5352, 0.5183, 3.201, 1.1136, 1.2355),
        (0.4722, 0.4848, 0.6802, 0.4916, 0.4587, 0.5287, 0.8725, 0.3376, 0.541),
    ),
    (
        (1.1089, 1.9044, 1.2935, 1.5303, 6.4981, 6.3052, 2.387, 1.8557, 2.8604),
        (2.4024, 5.191, 2.9498, 2.7012, 7.0361, 5.4372, 4.8066, 3.8203, 4.2934),
        (1.7779, 3.5005, 2.0125, 1.5607, 6.519, 6.3052, 2.5946, 3.8528, 3.5153),
        (1.5135, 4.8095, 3.2814, 4.811, 5.4956, 4.0002, 3.0821, 3.1283, 3.7651),
    ),
    (
        (0.719, 1.6709, 1.587, 0.9165, 4.8103, 4.1808, 1.6016, 1.4795, 2.1208),
        (1.5018, 4.759, 2.0047, 1.2841, 4.6053, 3.3513, 2.9175, 3.577, 3.0002),
        (1.1393, 3.0, 3.1043, 0.9778, 4.8031, 4.1808, 2.2543, 3.3103, 2.8462),
        (0.8558, 4.3016, 3.209, 2.5458, 3.7646, 2.2736, 1.9073, 3.0744, 2.7415),
    ),
    (
        (0.75, 1.0, 0.75, 1.0001, 3.4997, 2.6665, 1.0002, 0.5, 1.3959),
        (1.2499, 1.0001, 0.2503, 1.0, 1.0001, 1.0001, 1.0001, 1.0001, 0.9376),
        (0.75, 1.8332, 1.5, 1.0001, 3.7495, 2.6665, 2.0002, 2.9998, 2.0626),
        (0.75, 1.0, 1.0001, 1.0001, 1.0001, 1.0001, 1.0001, 1.0001, 0.9686),
    ),
    (
        (5.8584, 7.3421, 0.9002, 18.8698, 2.6665, 2.5755, 3.5466, 6.39, 6.0187),
        (1.6274, 2.3348, 0.379, 8.501, 1.184, 2.3278, 0.6095, 2.3968, 2.4193),
        (3.0494, 4.7034, 0.3801, 4.8637, 0.5844, 0.6935, 2.0635, 2.5487, 2.3602),
        (1.5824, 2.0915, 0.2055, 1.896, 0.501, 0.7075, 0.5627, 0.7722, 1.0395),
    ),
    (
        (2.2259, 2.9358, 2.9411, 1.9232, 13.1353, 13.4098, 3.2668, 3.0648, 5.3632),
        (4.7725, 6.6195, 5.0837, 5.1818, 9.5222, 6.7916, 5.4477, 5.2209, 6.0806),
        (4.3231, 4.9106, 3.8334, 1.7913, 9.9752, 9.204, 3.756, 5.9919, 5.473),
        (3.6806, 6.747, 6.2504, 5.5183, 8.4094, 5.839, 4.4624, 4.8654, 5.7219),
    ),
    (
        (1.7181, 1.3366, 1.0092, 0.6256, 3.9319, 4.5568, 1.4645, 1.4636, 2.0135),
        (2.6022, 2.8019, 1.8141, 2.0972, 3.1572, 2.6018, 2.0659, 2.1978, 2.4172),
        (2.7565, 2.0973, 1.9026, 0.6203, 4.1587, 4.3947, 2.0569, 2.4313, 2.5522),
        (2.0701, 3.0075, 1.9667, 1.6151, 3.2591, 2.3897, 1.74, 2.2582, 2.2885),
    ),
    (
        (1.0001, 1.0001, 1.0001, 1.0001, 1.2501, 0.6667, 1.0, 1.0001, 0.9897),
        (1.0001, 1.0001, 1.0001, 1.0001, 1.0001, 1.0001, 1.0001, 1.0001, 1.0001),
        (1.0001, 1.8332, 2.0001, 1.0001, 3.7498, 2.6668, 2.0002, 3.0001, 2.1563),
        (1.0001, 1.0001, 1.3334, 1.0001, 1.0001, 1.0001, 1.0001, 1.0001, 1.0417),
    ),
)


def element(parent, tag, **attrs):
    """Create an SVG element with compact numeric coordinates."""
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })


def line(parent, x1, y1, x2, y2, **style):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, **style)


def label(parent, x, y, value, anchor="middle"):
    element(parent, "text", x=x, y=y, text_anchor=anchor).text = str(value)


def series_style(key):
    style = dict(fill="none", stroke=PALETTE[key], stroke_width=LAYOUT["series_width"],
                 stroke_linejoin="round")
    if key.startswith("hace"):
        style["stroke_dasharray"] = "25.20 10.90"
    else:
        style["stroke_linecap"] = "square"
    return style


def marker(parent, x, y, key):
    element(parent, "circle", cx=x, cy=y, r=LAYOUT["marker_radius"], fill=PALETTE[key])


def panel(root, index):
    row, col = divmod(index, len(METRICS))
    letter = chr(ord("a") + index)
    group = element(root, "g", id=f"panel-{letter}")
    x = LAYOUT["left"] + col * LAYOUT["column_pitch"]
    y = LAYOUT["top"] + row * LAYOUT["row_pitch"]
    w, h = LAYOUT["plot_width"], LAYOUT["plot_height"]
    bottom = y + h
    maximum, step = SCALES[index]
    # Matplotlib's 5% end margins leave 1/22 of the axes on each side.
    xs = [x + w * (1/22 + i/(len(BENCHMARKS)-1)*10/11) for i in range(len(BENCHMARKS))]
    grid = element(group, "g", id=f"grid-{letter}", stroke=PALETTE["grid"],
                   stroke_opacity=.6, stroke_width=.78, stroke_dasharray="2.88 1.245")
    ticks = element(group, "g", id=f"ticks-{letter}", stroke=PALETTE["ink"], stroke_width=.78)
    labels = element(group, "g", id=f"labels-{letter}")
    for px, name in zip(xs, BENCHMARKS):
        line(grid, px, bottom, px, y)
        line(ticks, px, bottom, px, bottom+3.4)
        label(labels, px, bottom+(25.05 if row == 0 else 25.77), name)
    for value in range(0, maximum+1, step):
        py = bottom - value*h/maximum
        line(grid, x, py, x+w, py)
        line(ticks, x, py, x-3.4, py)
        label(labels, x-6.8, py+9.25, value, "end")
    label(labels, x+w/2, y-(13.45 if row == 0 else 12.86), f"({letter}) {BASELINES[row]} Baseline - {METRICS[col]}")
    label(labels, x+w/2, bottom+(53.03 if row == 0 else 52.74), "Benchmarks")
    clip = element(group, "clipPath", id=f"bounds-{letter}")
    element(clip, "rect", x=x, y=y, width=w, height=h)
    plots = element(group, "g", id=f"plots-{letter}", clip_path=f"url(#bounds-{letter})")
    for key, values in zip(SERIES, DATA[index]):
        curve = element(plots, "g", id=f"{letter}-{key}")
        coords = [(px, bottom-h*v/maximum) for px, v in zip(xs, values)]
        element(curve, "polyline", points=" ".join(f"{px:.3f},{py:.3f}" for px,py in coords),
                **series_style(key))
        for px, py in coords:
            marker(curve, px, py, key)
    line(group, xs[0], bottom-h/maximum, xs[-1], bottom-h/maximum, id=f"baseline-{letter}",
         stroke=PALETTE["ink"], stroke_width=3.89, stroke_linecap="square")
    element(group, "rect", x=x, y=y, width=w, height=h, fill="none",
            stroke=PALETTE["ink"], stroke_width=.78)


def legend(root, row):
    baseline = BASELINES[row]
    group = element(root, "g", id=f"legend-{baseline.lower()}")
    y = LAYOUT["legend_y"][row]
    keys = ("ink", "bambu", "dynamatic", "hace-bambu", "hace-dynamatic")
    names = (baseline, "Bambu", "Dynamatic", baseline+"-HACE-Bambu", baseline+"-HACE-Dynamatic")
    length = 48.65
    for x, key, name in zip(LAYOUT["legend_x"], keys, names):
        if key == "ink":
            line(group, x, y, x+length, y, stroke=PALETTE[key], stroke_width=3.89, stroke_linecap="square")
        else:
            line(group, x, y, x+length, y, **series_style(key))
            marker(group, x+length/2, y, key)
        # The baseline key is independently positioned in the Vivado row.
        dx, dy = (0.65, -2.53) if row == 1 and key == "ink" else (-0.30, 0.08 + 0.40*row)
        label(group, x+length+19.46+dx, y+8.6+dy, name, "start")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}", attrib={"font-family": FONTS["family"],
                      "font-size": str(FONTS["size"])})
    element(root, "title").text = "HACE performance and area across eight benchmarks"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    for i in range(len(DATA)):
        panel(root, i)
    for row in range(len(BASELINES)):
        legend(root, row)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
