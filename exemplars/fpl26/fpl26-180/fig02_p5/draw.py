"""Generate Figure 2 as editable SVG. Run with Python 3.9+."""
import xml.etree.ElementTree as ET
from pathlib import Path

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#b0b0b0",
    "legend_edge": "#cccccc", "HKS": "#0284c7", "KLSS": "#ea580c",
    "HKS_fit": "#0369a1", "KLSS_fit": "#9a3412",
}
FONTS = {"sans": "DejaVu Sans", "tick": 14.922, "axis": 17.906, "legend": 19.398}
LAYOUT = {
    "width": 1083, "height": 436, "left": 92.12, "right": 1061.90,
    "top": 21.07, "bottom": 367.25, "x_zero": 112.373, "level_step": 23.8275,
    "y_100k": 295.931, "step_100k": 73.811, "radius": 5.223,
    "legend_x": 101.82, "legend_y": 30.77, "legend_w": 230.29, "legend_h": 119.69,
}
# Modeled cycle counts reconstructed from the paper figure, rounded to one cycle.
LATENCY = {
    "HKS": [
        38556, 41224, 43891, 46558, 49225, 51893, 54560, 57227, 59895, 62562,
        65229, 67897, 136392, 139550, 142709, 145868, 149026, 152185, 155343,
        158502, 161660, 164819, 167978, 171136, 174295, 323848, 328588,
        333328, 356421, 361631, 366842, 372052, 377262, 382473, 387683,
        392894, 398104, 403314,
    ],
    "KLSS": [
        60302, 65934, 72590, 78222, 89998, 95630, 101262, 108430, 114062,
        119694, 126862, 132494, 167963, 179227, 186907, 192539, 198171,
        203803, 211484, 217116, 222748, 228380, 241180, 246812, 252444,
        288937, 297129, 302761, 308393, 314025, 319657, 332457, 338089,
        343721, 352425, 358057, 363689, 369321,
    ],
}
# Polynomial coefficients in n = level - 1, evaluated at each plotted level.
REGRESSION = {"HKS": (24690, 4520.1, 189.283), "KLSS": (51830, 8866.84, 0)}
AXIS_LABELS = ("Ciphertext Multiplicative Level (ℓ)", "Latency (cycle)")


def element(parent, tag, **attrs):
    def format_value(value):
        return f"{value:.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): format_value(value) for key, value in attrs.items()
    })


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, color, width, **style):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=color, stroke_width=width, **style)


def label(parent, x, y, content, role, **style):
    node = element(parent, "text", x=x, y=y, font_family=FONTS["sans"],
                   font_size=FONTS[role], **style)
    node.text = content


def x(level):
    return LAYOUT["x_zero"] + level * LAYOUT["level_step"]


def y(cycles):
    return LAYOUT["y_100k"] - (cycles / 100000 - 1) * LAYOUT["step_100k"]


def axes(svg):
    left, right, top, bottom = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    grid, ticks, labels = (group(svg, name) for name in ("grid", "ticks", "axis-labels"))
    for vertical, values in [(True, range(40)), (False, range(20000, 460001, 20000))]:
        for value in values:
            major = value % (5 if vertical else 100000) == 0
            pos = x(value) if vertical else y(value)
            ends = (pos, bottom, pos, top) if vertical else (left, pos, right, pos)
            line(grid, *ends, PALETTE["grid"], .895 if major else .746,
                 stroke_opacity=.5 if major else .4,
                 stroke_dasharray="3.313 1.432" if major else ".746 1.231")
            length = 5.223 if major else 2.984
            ends = (pos, bottom, pos, bottom+length) if vertical else (left-length, pos, left, pos)
            line(ticks, *ends, PALETTE["ink"], 1.194 if major else .895)
            if major and vertical:
                label(labels, pos, bottom+21.78, str(value), "tick", text_anchor="middle")
            elif major:
                label(labels, left-10.42, pos+5.67, f"{value//1000}K", "tick", text_anchor="end")
    # Separate spine rectangles preserve subpixel edge coverage in SVG renderers.
    frame = group(svg, "frame")
    width = 1.194
    for edge in (top, bottom):
        element(frame, "rect", x=left-width/2, y=edge-width/2, width=right-left+width,
                height=width, fill=PALETTE["ink"])
    for edge in (left, right):
        element(frame, "rect", x=edge-width/2, y=top, width=width,
                height=bottom-top, fill=PALETTE["ink"])
    label(labels, (left+right)/2-.3, bottom+44.77, AXIS_LABELS[0], "axis",
          font_weight="bold", text_anchor="middle")
    label(labels, 0, 0, AXIS_LABELS[1], "axis", font_weight="bold", text_anchor="middle",
          transform=f"translate({left-58.25} {(top+bottom)/2}) rotate(-90)")


def marker(parent, cx, cy, series):
    element(parent, "circle", cx=cx, cy=cy, r=LAYOUT["radius"], fill=PALETTE[series])


def plot(svg):
    for series, cycles in LATENCY.items():
        points = group(svg, series+"-latency")
        for level, value in enumerate(cycles, 1):
            marker(points, x(level), y(value), series)
    for series, (a, b, c) in REGRESSION.items():
        fit = group(svg, series+"-regression")
        points = [f"{x(n+1):.4f},{y(a+b*n+c*n*n):.4f}" for n in range(len(LATENCY[series]))]
        element(fit, "polyline", points=" ".join(points), fill="none",
                stroke=PALETTE[series+"_fit"], stroke_width=2.238,
                stroke_linejoin="round", stroke_linecap="square")


def legend(svg):
    box = group(svg, "legend")
    lx, ly = LAYOUT["legend_x"], LAYOUT["legend_y"]
    element(box, "rect", x=lx, y=ly, width=LAYOUT["legend_w"], height=LAYOUT["legend_h"],
            rx=3.88, fill=PALETTE["paper"], fill_opacity=.8, stroke=PALETTE["legend_edge"],
            stroke_width=1.492, stroke_opacity=.8)
    entries = [(s, kind) for kind in ("Latency", "Regression") for s in LATENCY]
    for i, (series, kind) in enumerate(entries):
        cy = ly+15.71+i*28.468
        if kind == "Latency":
            marker(box, lx+27.15, cy, series)
        else:
            line(box, lx+7.76, cy, lx+46.56, cy, PALETTE[series+"_fit"],
                 2.238, stroke_linecap="square")
        label(box, lx+62.07, cy+6.785, series+" "+kind, "legend")


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                     height=str(height), viewBox=f"0 0 {width} {height}")
    element(svg, "title").text = "Performance trade-off between HKS and KLSS across Ct levels"
    element(svg, "rect", width=width, height=height, fill=PALETTE["paper"])
    axes(svg)
    plot(svg)
    legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
