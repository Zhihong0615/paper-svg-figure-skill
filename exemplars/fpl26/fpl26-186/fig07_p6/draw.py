"""Draw the Round 1 crossbar design-space ranking as editable SVG."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", advanced="#2ba57f",
               other="#467aee", note="#dc2626", guide="#d9d9d9")
FONTS = dict(family="DejaVu Serif", label=25.125, note=21.52, axis=28.74)
LAYOUT = dict(width=971, height=690, left=247.91, right=949.5, top=21.7,
              bottom=579.45, max_score=1.25, first_y=59.15, pitch=43.89,
              bar_height=24.14, label_right=234, tick_length=12.5)
# Scores reconstructed from the bar endpoints on the normalized axis.
# Each row gives dimensions, score, Round 2 selection and optional area annotation.
ROWS = [
    ("512x128", .5511, True, None), ("1024x128", .4754, True, None),
    ("512x256", .4565, True, 84), ("512x64", .4563, True, None),
    ("1024x256", .4217, True, 115), ("256x128", .3879, False, None),
    ("256x64", .3229, False, None), ("256x256", .2862, False, None),
    ("1024x64", .1966, False, None), ("128x256", .1201, False, None),
    ("128x128", .1000, False, None), ("128x64", .0937, False, None),
]
AXIS_TITLE = "Normalized Geomean EDAP Score (best = 1.0)"


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v)
                                       for k, v in attrs.items()})


def label(parent, x, y, value, size, anchor="start", **style):
    node = element(parent, "text", x=x, y=y, font_size=size,
                   text_anchor=anchor, **style)
    node.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    node.text = value


def score_x(score):
    return LAYOUT["left"] + score * (LAYOUT["right"] - LAYOUT["left"]) / LAYOUT["max_score"]


def draw_rows(root):
    bars = element(root, "g", id="ranked-configurations")
    for rank, (dims, score, advanced, area) in enumerate(ROWS, 1):
        y = LAYOUT["first_y"] + (rank - 1) * LAYOUT["pitch"]
        row = element(bars, "g", id=f"rank-{rank}")
        end = score_x(score)
        h = LAYOUT["bar_height"]
        element(row, "rect", x=LAYOUT["left"], y=y-h/2,
                width=end-LAYOUT["left"], height=h,
                fill=PALETTE["advanced" if advanced else "other"])
        label(row, LAYOUT["label_right"], y+6.95,
              f"#{rank}  {dims}" + (" *" if advanced else ""),
              FONTS["label"], "end", font_weight="bold" if advanced else "normal")
        if area:
            label(row, end+18.4, y+6, f"{area}% of Azure-Lily DPE area",
                  FONTS["note"], fill=PALETTE["note"])


def draw_axes(root):
    axes = element(root, "g", id="score-axis")
    l, r, t, b = (LAYOUT[k] for k in ("left", "right", "top", "bottom"))
    element(axes, "rect", x=l, y=t, width=r-l, height=b-t,
            fill="none", stroke=PALETTE["ink"], stroke_width=2.9)
    for i in range(7):
        score = i / 5
        x = score_x(score)
        element(axes, "line", x1=x, x2=x, y1=b, y2=b+LAYOUT["tick_length"],
                stroke=PALETTE["ink"], stroke_width=2.85)
        label(axes, x, 624, f"{score:.1f}", FONTS["label"], "middle")
    label(axes, (l+r)/2, 665, AXIS_TITLE, FONTS["axis"], "middle")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}",
                      attrib={"font-family": FONTS["family"], "fill": PALETTE["ink"]})
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    guide = element(root, "g", id="unit-score-reference")
    element(guide, "line", x1=score_x(1), x2=score_x(1), y1=LAYOUT["top"],
            y2=LAYOUT["bottom"], stroke=PALETTE["guide"], stroke_width=1.8,
            stroke_dasharray="6.6 2.95", stroke_dashoffset=0.9)
    draw_rows(root)
    draw_axes(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
