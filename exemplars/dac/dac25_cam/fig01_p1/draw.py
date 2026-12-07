"""Generate the editable CAM comparison from measured geometry (pixel units)."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "background": "#FFFFFF", "ink": "#221F1F", "spoke": "#8A8C8E",
    "lut": "#BF5127", "bram": "#116082", "hybrid": "#1A5027", "dsp": "#C572AE",
}
FONTS = {"family": "Liberation Sans", "weight": 700, "axis": 24.92, "legend": 22.93}
# Optical width corrections for the installed metric-compatible font.
TEXT_SCALE = {
    "Scalability": .9982, "Performance": .9988, "Frequency": .995,
    "Integration": .9985, "LUT-based CAM": .9988, "BRAM-based CAM": .9929,
    "Hybrid-resource CAM": .9911, "DSP-based CAM": .9895, "Ours": .9901,
}
LAYOUT = {
    "size": (1046, 416), "hub": (323.72, 226.15),
    "frame": [(323.95, 53.27), (482.86, 168.9), (422.19, 356.0),
              (225.74, 356.0), (165.03, 168.9)],
    "thin": 3.108, "profile": 4.658,
}
# Text uses left-aligned baseline coordinates.
AXES = [
    ("Scalability", 264.13, 39.06), ("Performance", 494.01, 180.12),
    ("Frequency", 367.38, 390.12), ("Multiple queries", 119.7, 389.08),
    ("Integration", 19, 179.08),
]
# Each profile uses five independent strokes. This preserves the slightly
# offset corners and dash restarts of the published drawing.
PROFILES = {
    "bram": [(355.61,266.9,367.92,208.36), (295.82,261.62,357.65,266.9),
             (295.54,257.66,245.15,194.43), (246,196.2,324.22,77.44),
             (323.08,77.44,367.92,211.13)],
    "lut": [(323.08,77.44,393.33,200.73), (394.04,199.04,376.38,296.48),
            (294.42,259.89,376.38,293.9), (226.88,189.31,295.82,261.47),
            (225.74,190.79,324.22,77.44)],
    "hybrid": [(203.62,182.38,323.7,182.38), (204.42,182.01,300.1,261.02),
               (350.63,213.35,341.68,252.92), (350.23,216.1,321.65,181.91),
               (342.3,250.29,295.92,261.02)],
    "dsp": [(408.19,337.57,434.46,183.7), (434.64,186.18,323.15,147.23),
            (409.46,337.57,296.49,262.13), (297.68,262.76,246,195.52),
            (245.15,197.1,323.7,146.61)],
    "ours": [(321.65,97.36,446.93,181.76), (399.84,326.96,449.4,181.8),
             (252.27,324.01,399.81,325.23), (203.79,183.52,252.27,324.58),
             (324.22,97.64,204.11,182.38)],
}
# Series key, label, sample endpoints, and text origin.
LEGEND = [
    ("lut", "LUT-based CAM", (691.34,128.93,772.37,128.93), (792.95,136.04)),
    ("bram", "BRAM-based CAM", (691.34,177.29,772.37,177.29), (792.15,184.04)),
    ("hybrid", "Hybrid-resource CAM", (692.15,229.77,773.17,229.77), (793.41,237.09)),
    ("dsp", "DSP-based CAM", (691.34,281.6,773.98,282.8), (793.72,290.92)),
    ("ours", "Ours", (690.9,334.03,772.37,334.03), (793.63,344.99)),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def line(parent, segment):
    x1, y1, x2, y2 = segment
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2)


def label(parent, content, position, size):
    x, y = position
    transform = f"translate({x} {y}) scale({TEXT_SCALE.get(content, 1)} 1)"
    element(parent, "text", transform=transform, font_size=size,
            font_family=FONTS["family"], font_weight=FONTS["weight"],
            fill=PALETTE["ink"]).text = content


def stroke_style(key, width):
    attrs = {"stroke": PALETTE.get(key, PALETTE["ink"]), "stroke_width": width}
    if key == "ours":
        attrs["stroke_dasharray"] = f"{3 * width:.3f} {width:.3f}"
    return attrs


def draw():
    w, h = LAYOUT["size"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Characteristics of FPGA-based CAM designs"
    element(root, "rect", width=w, height=h, fill=PALETTE["background"])
    frame = LAYOUT["frame"]
    grid = element(root, "g", id="radar-grid", fill="none", stroke_width=LAYOUT["thin"])
    spokes = element(grid, "g", id="spokes", stroke=PALETTE["spoke"])
    for endpoint in [(323.7, 53.27), *frame[1:]]:
        line(spokes, (*LAYOUT["hub"], *endpoint))
    element(grid, "polygon", points=" ".join(f"{x},{y}" for x, y in frame),
            stroke=PALETTE["ink"])
    profiles = element(root, "g", id="profiles")
    for key, segments in PROFILES.items():
        group = element(profiles, "g", id=f"profile-{key}", **stroke_style(key, LAYOUT["profile"]))
        for segment in segments:
            line(group, segment)
    labels = element(root, "g", id="axis-labels")
    for name, x, y in AXES:
        label(labels, name, (x, y), FONTS["axis"])
    legend = element(root, "g", id="legend")
    for key, name, sample, position in LEGEND:
        row = element(legend, "g", id=f"legend-{key}")
        line(element(row, "g", **stroke_style(key, LAYOUT["thin"])), sample)
        label(row, name, position, FONTS["legend"])
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),
                               encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
