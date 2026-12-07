"""Generate the editable area-breakdown panels for TensorPrism Figure 17."""
from dataclasses import dataclass
from math import cos, sin, radians
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "rose": "#ffa2a4", "salmon": "#e6b6ac", "lilac": "#f1dfeb",
    "peach": "#ffe6d6", "white": "#ffffff", "ink": "#000000",
    "value": "#2c3d50", "frame": "#e2e2e2", "leader": "#989898",
    "callout": "#a8a8a8",
}
FONTS = {"family": "Liberation Sans", "legend": 12.05, "value": 13.45,
         "callout": 10.3, "caption": 19.55}
LAYOUT = {"width": 997, "height": 323, "legend_top": 20.3, "legend_height": 39.4,
          "row_step": 18.0, "legend_text_step": 18.9, "swatch_width": 12.9, "swatch_height": 9.4,
          "box_y": 69, "box_width": 32.6, "box_height": 18, "divider": 1.6}
COLORS = ("rose", "salmon", "lilac", "peach")


@dataclass(frozen=True)
class Panel:
    key: str
    caption: str
    center: tuple
    radius: float
    legend_edges: tuple
    swatch_x: tuple
    names: tuple
    shares: tuple
    # Each inside label uses its text center x and baseline y.
    inside: tuple
    # Each outside label uses its box center x and the leader's pie endpoint.
    outside: tuple
    caption_y: float


PANELS = (
    Panel("accelerator", "(a) Overall Accelerator", (171.35, 182.0), 77.25,
          (20.4, 321.9), (26.1, 173), ("Global Buffer", "PE Array", "CoG Scheduler", "Task Controller"),
          (50.0, 46.6, 1.9, 1.5), ((225.4, 185.85), (117.5, 191.2)),
          ((143, 154, 108), (182.8, 175.7, 105)), 297.05),
    Panel("pe-array", "(b) PE Array", (497.45, 182.0), 77.25,
          (333.5, 661.5), (338.7, 517.8), ("Contr. Eng. & MAG", "Fetch Unit", "NOC Interface", "Commit Unit"),
          (86.7, 6.7, 3.4, 3.3), ((519.1, 235.1), (465.2, 142.2)),
          ((455.5, 470.4, 111), (503.8, 499.1, 105)), 297.05),
    Panel("contraction-engine", "(c) Contraction Engine", (823.55, 178.8), 80.8,
          (670.6, 976.4), (676.3, 857.2), ("Local Buffer & Reg.", "MAC", "Controller", "Feed Unit"),
          (77.4, 15.1, 7.4, 0.1), ((860.1, 225.2), (777.5, 149.4), (809.7, 128.4)),
          ((822.9, 823.5, 98.2),), 298.05),
)


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(group, x, y, content, role, bold=False, anchor="middle"):
    node(group, "text", x=x, y=y, text_anchor=anchor, font_size=FONTS[role],
         fill=PALETTE["value" if role == "value" else "ink"],
         font_weight="bold" if bold else "normal").text = content


def point(panel, degrees):
    angle = radians(degrees)
    x, y = panel.center
    return (x + panel.radius * cos(angle), y + panel.radius * sin(angle))


def draw_legend(group, panel):
    legend = node(group, "g", id=panel.key + "-legend")
    left, right = panel.legend_edges
    node(legend, "rect", x=left, y=LAYOUT["legend_top"], width=right-left,
         height=LAYOUT["legend_height"], fill="none", stroke=PALETTE["frame"], stroke_width=.75)
    for i, (name, share) in enumerate(zip(panel.names, panel.shares)):
        x = panel.swatch_x[i // 2]
        offset = (i % 2) * LAYOUT["row_step"]
        node(legend, "rect", x=x, y=25.6+offset, width=LAYOUT["swatch_width"],
             height=LAYOUT["swatch_height"], fill=PALETTE[COLORS[i]])
        label(legend, x+23.2, 34.0+(i % 2)*LAYOUT["legend_text_step"], f"{name} ({share:.1f}%)", "legend", anchor="start")


def draw_pie(group, panel):
    wedges = node(group, "g", id=panel.key + "-slices", stroke=PALETTE["white"],
                  stroke_width=LAYOUT["divider"], stroke_linejoin="round")
    angle = -90
    cx, cy = panel.center
    for i, share in enumerate(panel.shares):
        sweep = 360 * share / sum(panel.shares)
        x, y = point(panel, angle)
        angle += sweep
        end_x, end_y = point(panel, angle)
        r = panel.radius
        path = (f"M {cx} {cy} L {x:.4f} {y:.4f} A {r} {r} 0 {int(sweep>180)} 1 "
                f"{end_x:.4f} {end_y:.4f} Z")
        wedge = node(wedges, "path", d=path, fill=PALETTE[COLORS[i]])
        node(wedge, "title").text = f"{panel.names[i]} ({share:.1f}%)"
    labels = node(group, "g", id=panel.key + "-labels")
    for share, (x, y) in zip(panel.shares, panel.inside):
        label(labels, x, y, f"{share:.1f}%", "value", bold=True)
    for share, (x, end_x, end_y) in zip(panel.shares[len(panel.inside):], panel.outside):
        y, w, h = (LAYOUT[key] for key in ("box_y", "box_width", "box_height"))
        node(labels, "line", x1=x, y1=y+h/2, x2=end_x, y2=end_y, stroke=PALETTE["leader"],
             stroke_width=.85, stroke_dasharray="4 2")
        node(labels, "rect", x=x-w/2, y=y, width=w, height=h, rx=4,
             fill=PALETTE["white"], stroke=PALETTE["callout"], stroke_width=.65)
        label(labels, x, y+12, f"{share:.1f}%", "callout")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    svg.set("font-family", FONTS["family"])
    node(svg, "title").text = "Area breakdown of TensorPrism Accelerator"
    node(svg, "rect", width=w, height=h, fill=PALETTE["white"])
    for panel in PANELS:
        group = node(svg, "g", id=panel.key)
        draw_legend(group, panel)
        draw_pie(group, panel)
        label(group, panel.center[0], panel.caption_y, panel.caption, "caption", bold=True)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
