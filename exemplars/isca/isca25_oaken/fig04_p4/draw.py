"""Generate the editable Oaken Figure 4 replica using only the standard library."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#FFFFFF", ink="#000000", major="#D9D9D9",
               minor="#F2F2F2", hbm="#1A5B6D", lpddr="#4AC7C7")
FONTS = dict(sans="Lato", serif="Nimbus Roman", ticks="DejaVu Sans")
LAYOUT = dict(width=988, height=836, panel_width=371.5,
              table_left=48.85, table_right=943.8, header_x=(474.36, 721.27),
              cell_x=((119.9,523.25,787.28),(83.2,506.15,770.16),
                      (83.2,533.03,797.05),(102.77,511.03,775.05),
                      (115,506.15,762.83),(100.32,493.92,757.94)),
              rules=(485.75, 532.25, 766.95), rows=(561.8, 600.9, 640.0, 679.1, 718.2, 754.9))
BATCHES = (1, 4, 8, 12, 16, 24, 32)
# Throughput digitized from marker centers. Missing samples end the HBM curve.
PANELS = [
    dict(id="llama", title="(a) Llama2-13B", left=131.8, top=71.8, bottom=333.25,
         limit=1000, step=200, tick_baselines=(343, 293, 238, 188, 136, 86),
         hbm=(70, 246, 424, 558, 663, 815, 923),
         lpddr=(42, 141, 242, 319, 378, 466, 525)),
    dict(id="opt", title="(b) OPT-30B", left=595, top=72.7, bottom=333.5,
         limit=300, step=50, tick_baselines=(345, 301, 258, 214, 172, 126, 86),
         hbm=(31, 111, 196.5), lpddr=(18, 63.5, 112.5, 151.5, 183.5, 232, 268)),
]
GRID_LEVELS = {
    "llama": (323,312.37,301.85,291.73,281.1,270.62,260,249.88,239.25,228.8,
              218.13,207.64,197.44,186.94,176.25,165.84,155.71,145.06,134.55,123.95,
              113.85,103.19,92.73,82.1),
    "opt": (324.74,316.15,307.26,298.88,290,281.11,272.75,263.85,255.3,246.46,
            238.06,229.12,220.21,211.85,202.97,194.53,185.7,177.14,168.26,159.46,
            151,142.1,133.72,124.82,115.95,107.44,98.61,90.11,81.21),
}
SERIES = {"hbm": "HBM-NPU", "lpddr": "LPDDR-NPU"}
SPECS = [
    ("# Compute cores", "256", "256"),
    ("Matrix unit dim. / core", "32×32", "32×32"),
    ("Vector unit dim. / core", "32", "32"),
    ("Peak FP16 TFLOPS", "270.3", "270.3"),
    ("Memory capacity", "80 GB", "256 GB"),
    ("Memory bandwidth", "2.0 TB/s", "1.1 TB/s"),
]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return node(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, color, width, **attrs):
    return node(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                stroke=PALETTE[color], stroke_width=width, **attrs)


def box(parent, x, y, w, h):
    return node(parent, "rect", x=x, y=y, width=w, height=h, fill="none",
                stroke=PALETTE["ink"], stroke_width=1.38)


# Glyph origins in the source typesetting, in pixels. New labels use the
# font's native spacing; these overrides preserve the published line breaks and widths.
TEXT_SPACING = {
    "(a) Llama2-13B": (0,11.23,28.85,40.07,48.45,64.08,72.68,90.3,119.79,137.41,156.04,167.26,185.97,204.68),
    "(b) OPT-30B": (0,11.23,30.58,41.81,50.19,74.61,93.6,108.76,119.98,138.69,157.4),
    "(c)": (0,11.86,28.41),
    "Throughput (token/sec)": (0,15.41,32.14,42.64,59.37,76.11,91.07,107.81,124.54,141.28,151.84,159.1,168.8,179.04,195.77,209.06,224.9,241.64,253.37,265.7,281.55,294.99),
    "Batch Size": (0,19.15,35.77,47.22,62.19,80.67,88.6,104.88,113.03,126.1),
    "HBM-NPU": (0,19.37,35.21,59.84,70.41,89.78,103.85),
    "LPDDR-NPU": (0,12.33,28.18,45.78,65.14,80.99,89.79,109.15,125),
    "OOM": (0,20.25,40.5),
}


def label(parent, value, x, y, size, *, bold=False, color="ink", rotate=0):
    value = str(value)
    offsets = TEXT_SPACING.get(value, ())
    if value.isdecimal():
        offsets = [16.065*i for i in range(len(value))]
        face, factor, dx, dy, sx = FONTS["ticks"], .98, -.7, 0, 1
    elif rotate:
        face, factor, dx, dy, sx = FONTS["sans"], 1.03, .3, -.4, 1
    else:
        face, factor, dx, dy, sx = FONTS["sans"], 1.01, .3, -.2, .97
    transform = f"translate({x} {y}) rotate({rotate}) translate({dx} {dy}) scale({sx} 1)"
    el = node(parent, "text", x=" ".join(str(v/sx) for v in offsets) or "0",
              transform=transform, font_size=size*factor, font_family=face,
              fill=PALETTE[color], font_weight="bold" if bold else "normal")
    el.text = value


# The typeset table uses advances on a 2.445 px grid.
SERIF_UNITS = {char: units for chars, units in [
    (" .", 3), ("/irt", 4), ("aces", 6), ("0123456789#FPbdknopuxy×S", 7),
    ("LT", 8), ("BCGOVw", 9), ("m", 10), ("M", 12)] for char in chars}
BOLD_UNITS = {char: units for chars, units in [
    ("-", 4), ("P", 8), ("BLDNR", 9), ("H", 10), ("M", 12)] for char in chars}


def table_label(parent, value, x, y, bold=False):
    advances = BOLD_UNITS if bold else SERIF_UNITS
    offsets = [0.]
    for char in value[:-1]:
        offsets.append(offsets[-1] + 2.445 * advances.get(char, 7))
    el = node(parent, "text", x=" ".join(f"{x+v:.2f}" for v in offsets), y=y,
              font_family=FONTS["serif"], font_size=31.78,
              font_weight="bold" if bold else "normal")
    el.text = value


def marker(parent, x, y, series, radius=6.65):
    color = PALETTE[series]
    if series == "lpddr":
        node(parent, "circle", cx=x, cy=y, r=radius, fill=color)
    else:
        side = radius * 1.66
        node(parent, "rect", x=-side/2, y=-side/2, width=side, height=side,
             rx=2.8, transform=f"translate({x} {y}) rotate(45)", fill=color)


def legend(root):
    g = group(root, "shared-legend")
    box(g, 288.9, 21, 431.5, 38.7)
    for (series, name), x, tx in zip(SERIES.items(), (337.7, 530), (358.2, 550.5)):
        line(g, x-16.8, 40.3, x+16.8, 40.3, series, 3.2, stroke_linecap="round")
        marker(g, x, 40.3, series, 4.8 if series=="lpddr" else 6.6)
        label(g, name, tx, 48, 26)


def panel(root, p):
    g = group(root, p["id"])
    left, top, bottom = p["left"], p["top"], p["bottom"]
    width = LAYOUT["panel_width"]
    height = bottom - top
    slot = width / len(BATCHES)
    xs = [left + (i+.5)*slot for i in range(len(BATCHES))]
    grid = group(g, p["id"]+"-grid")
    divisions = 5*p["limit"]//p["step"]
    levels = GRID_LEVELS.get(p["id"], ())
    for i in range(1, divisions):
        # Fine grid positions retain the rounding in the printed plot.
        y = levels[i-1] if len(levels)==divisions-1 else bottom-height*i/divisions
        # Compensate for quarter-pixel coverage rounding on very pale rules.
        fraction = y-round(y)
        if i%5 and .095 <= abs(fraction) <= .24:
            y = round(y) + (.26 if fraction>0 else -.26)
        node(grid, "rect", x=left, y=y-.68, width=width,height=1.36, fill=PALETTE["minor" if i%5 else "major"])
    for i in range(1, len(xs)):
        x = left+i*slot
        line(grid, x, top, x, bottom, "major", 1.33)
    box(g, left, top, width, height)
    for series in SERIES:
        series_group = group(g, p["id"]+"-"+series)
        points = [(x-.35, bottom-height*v/p["limit"]) for x,v in zip(xs,p[series])]
        node(series_group, "polyline", points=" ".join(f"{x:.3f},{y:.3f}" for x,y in points),
             fill="none", stroke=PALETTE[series], stroke_width=3.05)
        for x,y in points:
            marker(series_group,x,y,series)
    labels = group(g, p["id"]+"-labels")
    left_panel = p["id"]=="llama"
    x_starts = ((150.1,203.2,257.2,301.0,354.7,406.45,460.3) if left_panel else
                (612.6,664.8,718.35,763.95,816.3,869.35,923.2))
    for x,b in zip(x_starts,BATCHES):
        label(labels,b,x,364,28)
    y_starts = ((109.97,77.52,77.52,76.79,77.52,61.3) if left_panel else
                (570.31,554.45,537.87,537.87,537.87,537.87,537.87))
    for i,(x,y) in enumerate(zip(y_starts,p["tick_baselines"])):
        label(labels,i*p["step"],x,y,28)
    label(labels,"Batch Size",242.42 if left_panel else 708.05,398.3,31)
    label(labels,p["title"],200.38 if left_panel else 690.22,441,33)
    if left_panel:
        label(labels,"Throughput (token/sec)",43.33,354.8,28,rotate=-90)
    if len(p["hbm"]) < len(BATCHES):
        last = len(p["hbm"])-1
        y = bottom-height*p["hbm"][last]/p["limit"]
        label(labels,"OOM",xs[last]+11.3,y+10,26,bold=True,color="hbm")


def table(root):
    g = group(root, "accelerator-specifications")
    for y in LAYOUT["rules"]:
        line(g, LAYOUT["table_left"], y, LAYOUT["table_right"], y, "ink", 5)
    for x,name in zip(LAYOUT["header_x"],SERIES.values()):
        table_label(g,name,x,520.2,bold=True)
    for i,(row,y) in enumerate(zip(SPECS,LAYOUT["rows"])):
        r = group(g,f"spec-row-{i+1}")
        for x,value in zip(LAYOUT["cell_x"][i],row):
            table_label(r,value,x,y)
    label(g,"(c)",476.7,808.6,35)


def main():
    w,h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),
                      height=str(h),viewBox=f"0 0 {w} {h}")
    node(root,"title").text = "HBM and LPDDR accelerator throughput and specifications"
    node(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    legend(root)
    for p in PANELS:
        panel(root,p)
    table(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
