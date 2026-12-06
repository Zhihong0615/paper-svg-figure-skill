"""Rebuild the chatbot throughput panel as editable SVG using the standard library."""
import xml.etree.ElementTree as ET
from pathlib import Path

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "grid": "#CCCCCC",
    "gpu": "#93C5FD", "gpu_edge": "#3B82F6",
    "cpu": "#FCA5A5", "cpu_edge": "#EF4444",
    "nospec": "#86EFAC", "nospec_edge": "#22C55E",
    "spec": "#FBBF24", "spec_edge": "#F59E0B",
    "annotation": "#923F0E", "box": "#F6E4C2", "box_edge": "#878787",
}
FONTS = dict(family="DejaVu Sans", title=13.13, axis=11.4, tick=8.75,
             legend=9.7, summary=8.75, speedup=7.05)
LAYOUT = dict(width=1030, height=459, left=63.5, right=1008.8, top=47.5,
              base=401.85, pixels_per_1000=46.4, tick_max=7000, tick_step=1000,
              first_center=150.35, group_step=110.23, bar_width=22.046)
SERIES = [("gpu", "GPU-Only"), ("cpu", "CPU Offload"),
          ("nospec", "CXL-NoSpec"), ("spec", "CXL-SpecKV")]
# Absolute throughputs estimated from the linear axis. Labels transcribed separately.
MODELS = [
    ("LLaMA-2", "7B", (2374, 335, 1204, 5182), "2.2×"),
    ("LLaMA-2", "70B", (486, 113, 344, 1553), "3.2×"),
    ("Qwen", "7B", (2551, 350, 1255, 5490), "2.2×"),
    ("Qwen", "72B", (439, 96, 286, 1398), "3.2×"),
    ("Mistral", "7B", (2663, 380, 1421, 5844), "2.2×"),
    ("Mixtral", "8x7B", (730, 124, 486, 2130), "2.9×"),
    ("Gemma", "7B", (3245, 393, 1536, 6643), "2.0×"),
    ("LLaMA-3", "8B", (2333, 337, 1193, 5630), "2.4×"),
]
TITLE = "Throughput Comparison Across Different LLM Models (Chatbot Workload)"
SUMMARY = "Average Speedup: 2.4× over GPU-Only | 4.3× over CPU Offload"


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): f"{v:.4f}" if isinstance(v, float) else str(v)
        for k, v in attrs.items()
    })


def rect(parent, x, y, w, h, fill, **style):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=fill, **style)


def line(parent, x1, y1, x2, y2, **style):
    return element(parent, "line", x1=x1, x2=x2, y1=y1, y2=y2, **style)


def label(parent, x, y, content, role="tick", anchor="middle", **style):
    element(parent, "text", x=x, y=y, font_size=FONTS[role],
            text_anchor=anchor, **style).text = content


def bar(parent, x, y, width, height, series):
    rect(parent, x, y, width, height, PALETTE[series],
         stroke=PALETTE[series + "_edge"], stroke_width=1.28)


def draw():
    p = LAYOUT
    width, height = p["width"], p["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}",
                      attrib={"font-family": FONTS["family"]})
    rect(root, 0, 0, width, height, PALETTE["paper"])
    left, right, base = p["left"], p["right"], p["base"]
    mid = (left + right) / 2
    def y_position(value):
        return base - value * p["pixels_per_1000"] / 1000

    defs = element(root, "defs")
    clip = element(defs, "clipPath", id="plot-area")
    rect(clip, left, p["top"], right-left, base-p["top"]+0.15, PALETTE["paper"])
    bars = element(root, "g", id="model-comparisons", clip_path="url(#plot-area)")
    labels = element(root, "g", id="model-labels")
    for i, (name, size, values, gain) in enumerate(MODELS):
        center = p["first_center"] + i * p["group_step"]
        bw = p["bar_width"]
        cluster = element(bars, "g", id=f"model-{name.lower()}-{size.lower()}")
        for j, ((key, _), value) in enumerate(zip(SERIES, values)):
            x = center + (j - len(SERIES) / 2) * bw
            y = y_position(value)
            series_group = element(cluster, "g", id=f"{key}-{i+1}")
            bar(series_group, x, y, bw, base-y, key)
            if key == "spec":
                label(series_group, x+bw/2, y-8.25, gain, "speedup",
                      font_weight="bold", fill=PALETTE["annotation"])
        line(labels, center, base, center, base+3, stroke=PALETTE["ink"], stroke_width=.7)
        label(labels, center, 415.0, name)
        label(labels, center, 424.2, size)
    grid = element(root, "g", id="horizontal-grid")
    axes = element(root, "g", id="axes")
    rect(axes, left, p["top"], right-left, base-p["top"], "none",
         stroke=PALETTE["ink"], stroke_width=.73)
    for tick in range(0, p["tick_max"]+1, p["tick_step"]):
        y = y_position(tick)
        if tick:
            line(grid, left, y, right, y, stroke=PALETTE["grid"], stroke_width=.61,
                 stroke_opacity=.49, stroke_dasharray="2.58 1.127")
        line(axes, left-3.1, y, left, y, stroke=PALETTE["ink"], stroke_width=.72)
        label(axes, left-6.5, y+3.0, str(tick), anchor="end")
    label(axes, mid, 438.1, "Model", "axis", font_weight="bold")
    label(axes, 0, 0, "Throughput (tokens/s)", "axis", font_weight="bold",
          transform=f"translate(29.1 {(base+p['top'])/2}) rotate(-90)")
    titles = element(root, "g", id="title-and-summary")
    label(titles, mid-.48, 30.12, TITLE, "title", font_weight="bold")
    rect(titles, mid-141.7, 55.5, 283.4, 13.9, PALETTE["box"], rx=2,
         stroke=PALETTE["box_edge"], stroke_width=.8)
    label(titles, mid, 65.0, SUMMARY, "summary")
    legend = element(root, "g", id="legend")
    rect(legend, 911.2, 52.3, 93.1, 59.2, PALETTE["paper"], rx=1.7,
         stroke=PALETTE["box_edge"], stroke_width=.62)
    for i, (key, caption) in enumerate(SERIES):
        y = 56.4 + 14.24*i
        bar(legend, 915.0, y, 19.1, 6.8, key)
        label(legend, 941.7, y+6.55, caption, "legend", anchor="start")
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
