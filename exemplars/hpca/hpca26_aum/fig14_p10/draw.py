"""Generate the editable, cropped Figure 14 panel using only the standard library."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#ffffff", ink="#000000", grid="#d8d9d8", orange="#f4b183",
               blue = "#9dc3e6", green="#a9d18e", yellow="#ffd966", gain="#ff0000")
FONTS = dict(labels="Lato", annotations="Lato")
LAYOUT = dict(width=2176, height=287, crop_top=20, axis_x=398.75, pitch=175.54,
              baseline = 123.62, bar_width=35.11, bar_outline=3.75, value_scale=415,
              band_bottom = 266.5, hatch_pitch=22.18)
SERIES = ("ALL-AU", "SMT-AU", "RP-AU", "AUM")
GROUPS = ("Compute", "OLAP", "SPECjbb")
SCENARIOS = ("cb", "cc", "sm")
# Tops measured in panel coordinates. None denotes a top above the visible crop.
TOPS = [(82.2, 59.9, 53.6, 43.85), (69.65, 30.4, None, None), (32.7, None, None, None),
        (82.2, 96.5, 89.55, 68.85), (69.65, 86.55, 77.25, 65.1), (32.7, 59.5, 39.65, 26.35),
        (82.2, 59.9, 51.55, 26.35), (69.65, 46.15, 42.15, None), (32.7, 25.75, 20, None),
        (61.55, 52.75, 43.55, 22.75)]
AVERAGES = ("1.05", "1.07", "1.09", "1.14")


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def rect(parent, x, y, w, h, **attrs):
    return node(parent, "rect", x=x, y=y, width=w, height=h, **attrs)


def line(parent, x1, y1, x2, y2, w, color="ink", **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                stroke = PALETTE[color], stroke_width=w, **attrs)


# Optical metrics for the specified Linux replacement fonts. Each tuple sets the
# family, baseline offsets and aspect ratio in the label's local coordinate frame.
LABEL_METRICS = {
    "1.1": ('Lato', 0.94, -0.56, 1.0475, 1.057),
    "1": ('Liberation Sans', 1.75, 0.19, 1.0584, 1.0438),
    "0.9": ('Inter', 1.07, -0.12, 0.9733, 0.9874),
    "Normalized": ('Inter', -1.74, 0.5, 1.0, 0.9871),
    "Efficiency": ('Inter', -0.25, 0.0, 0.9433, 0.9738),
    "cb": ('Lato', -0.31, -0.06, 1.01, 1.0196),
    "cc": ('Lato', 0.0, -0.12, 0.9925, 1.0287),
    "sm": ('Lato', 0.0, -0.06, 1.0712, 1.0329),
    "1.05": ('Liberation Sans', 0.25, -0.81, 1.0125, 1.022),
    "1.07": ('Liberation Sans', -0.25, 0.25, 1.0388, 1.0262),
    "1.09": ('Liberation Sans', -0.07, 0.5, 1.0279, 1.035),
    "1.14": ('Liberation Sans', 0.06, 1.5, 1.0279, 1.0525),
    "Compute": ('DejaVu Sans', -0.5, -0.37, 0.9237, 0.9388),
    "OLAP": ('Lato', -0.38, -0.12, 0.9325, 0.9874),
    "SPECjbb": ('Lato', -1.44, -0.12, 0.9675, 0.9916),
    "Avg.": ('Lato', -1.0, 0.13, 1.0112, 1.0438),
    "SMT-AU": ('Lato', -1.5, 0.12, 1.0004, 0.9713),
    "RP-AU": ('Lato', -0.5, 1.0, 0.9633, 0.9958),
    "AUM": ('Lato', -1.0, 0.5, 1.0004, 1.0108),
    "15.3%": ('Lato', -0.75, 0.0, 1.025, 0.9562),
    "1.6%": ('Lato', -1.5, -0.37, 1.0775, 0.9654),
}


def label(parent, s, x, y, size=33, sx=1, angle=0, anchor="middle", italic=False):
    face, dx, dy, sx, sy  =  LABEL_METRICS.get(s, (FONTS["annotations" if italic else "labels"], 0, 0, sx, 1))
    t  =  node(parent, "text", transform=f"translate({x} {y}) rotate({angle}) translate({dx} {dy}) scale({sx} {sy})",
             text_anchor = anchor, font_family=face,
             font_size = size, font_style="italic" if italic else "normal")
    t.text = s


def patterns(defs):
    """A stitched diamond motif repeated on the same lattice as the other fills."""
    pitch = LAYOUT["hatch_pitch"]
    stitch = pitch/8
    diamond = group(defs, "stitched-diamond")
    for step in range(8):
        distance = min(step, 8-step)*stitch
        offsets = [distance] if step in (0, 4) else [-distance, distance]
        for dx in offsets:
            width  =  1.6 if step==0 else 2.9
            rect(diamond, dx-width/2, step*stitch-1.35, width, 2.7)


def ticks(low, high, origin, period):
    start = math.floor((low-origin)/period)
    stop = math.ceil((high-origin)/period)
    return [origin+k*period for k in range(start, stop+1)]


def swatch(g, x, y, w, h, style):
    pitch = LAYOUT["hatch_pitch"]
    index = SERIES.index(style)
    color = ("orange", "blue", "green", "yellow")[index]
    rect(g, x, y, w, h, fill=PALETTE[color])
    clip_id = f"clip-{g.get('id')}-{style}"
    clip = node(g, "clipPath", id=clip_id)
    rect(clip, x, y, w, h)
    marks = node(g, "g", clip_path=f"url(#{clip_id})")
    if index==1:
        for cx in ticks(x-pitch/2, x+w+pitch/2, 470.6, pitch):
            for cy in ticks(y-pitch, y+h, 110.25, pitch):
                node(marks, "use", href="#stitched-diamond", transform=f"translate({cx} {cy})")
    elif index==3:
        for ox, oy in [(539.4, 90.85), (529.7, 101.95)]:
            for cx in ticks(x, x+w, ox, pitch):
                for cy in ticks(y, y+h, oy, pitch):
                    rect(marks, cx-1.42, cy-1.3, 2.84, 2.6)
    else:
        for cy in ticks(y, y+h, 90.85, pitch/(2 if index==0 else 1)):
            line(marks, x, cy, x+w, cy, 2.48)
        if index==2:
            for cx in ticks(x, x+w, 494.95, pitch):
                line(marks, cx, y, cx, y+h, 2.9)
    rect(g, x, y, w, h, fill="none", stroke=PALETTE["ink"],
         stroke_width = LAYOUT["bar_outline"], stroke_linejoin="round")


def axes(panel):
    g  =  group(panel, "axes")
    x, b, d  =  (LAYOUT[k] for k in ("axis_x", "baseline", "pitch"))
    end  =  x + len(TOPS) * d
    for value in (1.1, 1.0, .9):
        y  =  b-(value-.9)*LAYOUT["value_scale"]
        line(g, x, y, end, y, 2.8, "ink" if value==.9 else "grid")
        label(g, f"{value:g}", 363.5, y+10.6, 32.5, 1.03, anchor="end")
    dividers  =  [i * len(SCENARIOS) for i in range(len(GROUPS) + 1)]
    for i in [*dividers, len(TOPS)]:
        line(g, x+d*i, -5 if i in (0, len(TOPS)) else b, x+d*i, LAYOUT["band_bottom"], 2.8)
    label(g, "Normalized", 251.4, 141.5, 33, 1, -90, "start")
    label(g, "Efficiency", 296.6, 126.8, 33, 1, -90, "start")


def bars(panel):
    b, w, d  =  (LAYOUT[k] for k in ("baseline", "bar_width", "pitch"))
    marks  =  group(panel, "bars-and-categories")
    for i, tops in enumerate(TOPS):
        average  =  i == len(TOPS) - 1
        workload, scenario  =  divmod(i, len(SCENARIOS))
        name  =  "Average" if average else f"{GROUPS[workload]}-{SCENARIOS[scenario]}"
        g = group(marks, name)
        cx = LAYOUT["axis_x"]+(i+.5)*d
        for j, (top, style) in enumerate(zip(tops, SERIES)):
            x  =  cx + (j - len(SERIES) / 2) * w
            y = -5 if top is None else top
            swatch(g, x, y, w, b-y, style)
            if average:
                label(g, AVERAGES[j], x+w/2+8.4, 202.5, 32.5, 1.03, -90, "start", True)
        if not average:
            label(g, SCENARIOS[scenario], cx, 182.1, 33, 1.01)
    centers  =  [(i + 0.5) * len(SCENARIOS) for i in range(len(GROUPS))]
    for name, pos in zip((*GROUPS, "Avg."), [*centers, len(TOPS) - 0.5]):
        label(marks, name, LAYOUT["axis_x"]+d*pos, 254.2, 33, 1.02)


def legend(panel):
    g = group(panel, "legend")
    rect(g, 21.4, -40, 182.4, 286.4, fill="none", stroke=PALETTE["ink"], stroke_width=2.8)
    for i, name in enumerate(SERIES[1:]):
        y = 62.6+73.45*i
        swatch(g, 45.25, y-9.1, 18.2, 18.2, name)
        label(g, name, 71.5, y+9.4, 30, 1.02, anchor="start")


def annotations(panel):
    g = group(panel, "relative-gains")
    line(g, 610, 68, 688, 14, 5.6, "gain", stroke_dasharray="16 6")
    line(g, 1132.5, 68.4, 1229, 63.8, 5.6, "gain", stroke_dasharray="16 6")
    node(g, "polygon", points="1219.5,53 1242,63 1220.5,76 1226,64", fill=PALETTE["gain"])
    label(g, "15.3%", 571, 40, 33, 1.06, italic=True)
    label(g, "1.6%", 1189, 44, 33, 1.06, italic=True)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                   height = str(h), viewBox=f"0 0 {w} {h}")
    node(svg, "title").text="CPU performance per watt by AU sharing policy and application scenario"
    defs = node(svg, "defs")
    patterns(defs)
    clip = node(defs, "clipPath", id="source-crop")
    rect(clip, 0, LAYOUT["crop_top"], w, h-LAYOUT["crop_top"])
    rect(svg, 0, 0, w, h, fill=PALETTE["paper"])
    panel = node(svg, "g", id="figure-14", clip_path="url(#source-crop)")
    axes(panel)
    bars(panel)
    legend(panel)
    annotations(panel)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
