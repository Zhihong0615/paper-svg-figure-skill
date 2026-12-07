"""Build the qualitative latency diagram in editable SVG user-space pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "ring": "#31859b", "split": "#92cddc",
    "gpu_q": "#dfe9cc", "gpu_kv": "#aebf8c", "mcm_q": "#ea700d",
    "mcm_kv": "#9c4a09", "compute": "#7030a0", "saving": "#02459f",
    "callout": "#c00000", "gold": "#f4e38d", "brace": "#a5a5a5", "key_tip": "#c5c5c5",
    "memory_panel": "#e0f1f5", "comm_panel": "#f4f4f4", "compute_panel": "#ddd6e5",
}
FONTS = {"label": "Liberation Sans"}
LAYOUT = {"canvas": (1003, 388), "plot": (61.5, 31.2, 701.8, 358.2),
          "legend": (713, 982.2), "key_span": (735.3, 779.2), "line_width": 5.8}

# Q and KV trends at a fixed cache length. Endpoints are schematic.
TRANSFERS = [
    ("gpu_q", (61.5, 358.2), (395.6, 41.5)),
    ("gpu_kv", (61.5, 113.7), (497.3, 42.6)),
    ("mcm_q", (61.5, 358.4), (691.9, 222.8)),
    ("mcm_kv", (61.5, 292.6), (692.0, 246.3)),
]
MEMORY = {
    "split": "M61.5 253 C67 234 109 208.4 153 191 C266 144.7 451 97.2 583 75 Q620 69 655 50.8",
    "ring": "M61.5 174 Q79.5 150.6 135 138.2 L582 76 Q620 70.5 655 50.8",
}
COMPUTE = (
    "M88.6 269.5 L128.7 266.8 M158 264.8 L198.1 262.1 M227.5 260 L267.6 257.3 "
    "M294.7 248.3 Q315 246.3 334.9 243.4 M363.4 238.4 Q384.1 234.3 403.1 229.3 "
    "M431.2 221.3 Q450.9 215 469 207.8 M495.8 196.2 Q513.6 187.9 532 178.1 "
    "M557 163.4 Q574.6 152.7 590.4 140.5 M613.5 122.4 Q629.5 108.4 643.2 95 "
    "M663.3 73.8 Q674.4 61.8 682.5 50.8"
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name, **attrs):
    return element(parent, "g", id=name, **attrs)


def stroke(parent, d, color, width=None, dash=None):
    attrs = {"stroke_dasharray": dash} if dash else {}
    return element(parent, "path", d=d, fill="none", stroke=PALETTE[color],
                   stroke_width=width or LAYOUT["line_width"], stroke_linecap="round",
                   stroke_linejoin="round", **attrs)


def label(parent, value, x, baseline, size, scale=1, color="ink", angle=0):
    transform = f"translate({x} {baseline}) rotate({angle}) scale({scale} 1)"
    element(parent, "text", transform=transform, text_anchor="middle",
            font_family=FONTS["label"], font_weight="bold", font_size=size,
            fill=PALETTE[color]).text = value


def down_arrow(parent, x, y, bottom, shaft, head, head_height, color):
    join = bottom - head_height
    coords = [(x-shaft/2,y), (x+shaft/2,y), (x+shaft/2,join), (x+head/2,join),
              (x,bottom), (x-head/2,join), (x-shaft/2,join)]
    element(parent, "polygon", points=" ".join(f"{u},{v}" for u,v in coords),
            fill=PALETTE[color])


def draw_plot(root):
    curves = group(root, "latency-trends")
    for key, (x,y), (u,v) in TRANSFERS:
        stroke(group(curves, key), f"M{x} {y} L{u} {v}", key, dash="5.8 11.6")
    stroke(group(curves, "computation"), COMPUTE, "compute")
    for key, d in MEMORY.items():
        stroke(group(curves, key), d, key)
    for x,y in [(371.5,62.3), (519.5,259.6)]:
        element(curves, "circle", cx=x, cy=y, r=7, fill=PALETTE["callout"], opacity=".72")
    axes = group(root, "axes")
    x,t,r,b = LAYOUT["plot"]
    stroke(axes, f"M{x} {t} H{r} V{b}", "ink", 2)
    stroke(axes, f"M{x} 36 V{b} H697", "ink", 5.8)
    element(axes, "path", d="M52.8 38 L61.5 20.7 70.2 38 Z M695.6 349.5 L713 358.2 695.6 366.9 Z")
    label(axes, "Latency", 46.5, 185.48, 35, .996, angle=-90)
    label(axes, "Input seq_len(N)", 540.6, 343, 35, .993)
    notes = group(root, "annotations")
    down_arrow(notes,118,147.7,205.1,7.8,21,21.6,"saving")
    element(notes, "rect", x=129.5, y=129, width=145, height=69, fill="white", opacity=".4")
    for word,y in [("Mem access",158.9),("Saving",182.5)]:
        label(notes, word,202,y,23,.934,"saving")
    arrow = group(notes, "noi-bandwidth", opacity=".85")
    down_arrow(arrow,431,66.7,255.5,11.6,29.1,29,"gold")
    element(notes, "rect", x=368.6,y=114,width=125,height=62.4,fill="white",opacity=".4")
    for word,y in [("high",137),("Bw. NoI",169.5)]:
        label(notes, word,430.6,y,27.5,.993,"callout")


def draw_legend(root):
    legend = group(root, "legend")
    left,right = LAYOUT["legend"]
    for y,bottom,key in [(31.5,114.4,"memory_panel"),(114.4,317.1,"comm_panel"),
                         (317.1,358.7,"compute_panel")]:
        element(legend,"rect",x=left,y=y,width=right-left,height=bottom-y,fill=PALETTE[key])
    # Sample height and per-line baselines for each legend entry.
    rows = [
        ("ring",50.6,[("Ring",57.55)]), ("split",87.2,[("Split-",82),("Comm",102.75)]),
        ("gpu_q",142.7,[("Q-Trans",137.8),("(GPU)",158.55)]),
        ("gpu_kv",190.1,[("KV-Trans",185),("(GPU)",205.9)]),
        ("mcm_q",241.4,[("Q-Trans",236.9),("(MCM)",257.4)]),
        ("mcm_kv",287.6,[("KV-Trans",282),("(MCM)",302.7)]),
        ("compute",340.2,[("Computing",347.2)])]
    x1,x2 = LAYOUT["key_span"]
    for key,y,lines in rows:
        entry = group(legend,"key-"+key)
        dash = "5.8 11.6" if key.startswith(("gpu","mcm")) else None
        if key == "compute":
            dash = "14.5 11.6"
        stroke(entry,f"M{x1} {y} H{x2}",key,dash=dash)
        if key == "mcm_q":
            for x, fill in [(x1, "paper"), (x2, "key_tip")]:
                element(entry, "rect", x=x-2.2, y=y-2.2, width=4.4, height=4.4,
                        rx=.3, fill=PALETTE[fill], stroke=PALETTE["brace"], stroke_width=.7)
        for word,base in lines:
            scale = {"Computing": .996, "Ring": .875, "Split-": .856,
                     "Q-Trans": .889, "(GPU)": .89}.get(word, .90)
            center = {"Computing": 846.4, "Split-": 830.8, "Comm": 829.2}.get(word, 829.85)
            label(entry,word,center,base,23.4,scale)
    for top,bottom,bend,mid in [(38.2,108.8,3.1,73.5),(122.6,311.3,7.1,217.6)]:
        stroke(legend, f"M878 {top} Q886 {top+1} 886 {top+bend} V{bottom-bend} "
               f"Q886 {bottom-1} 878 {bottom} M886 {mid} h8.7", "brace",5.6)
    for word,x,y in [("Mem",925,72),("access",925,93),("Comm",936,222.2)]:
        label(legend,word,x,y-.12,23.4,.872 if word=="access" else .908)


def main():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                      viewBox=f"0 0 {w} {h}")
    element(root,"title").text = "Communication, computation, and memory access latency trends"
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    draw_plot(root)
    draw_legend(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
