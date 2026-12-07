"""Generate the editable system overview and single-device detail of CENT."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "outline": "#172B51", "ink": "#000000"}
FONTS = {"serif": "Nimbus Roman", "label_size": 32.4, "title_size": 42.4}
# Rectangles use left, top, right, bottom at the stroke center.
LAYOUT = {
    "canvas": (905, 393),
    "stroke": 2.68,
    "system": (22.20, 21.34, 580.24, 371.06),
    "detail": (616.36, 21.34, 883.52, 371.0),
    "cpu": (224.5, 41.74, 437.67, 106.57),
    "switch": (256.65, 141.14, 404.89, 213.60),
    "devices": [(48.59, 254.6, 184.89, 352.20),
                (206.71, 254.6, 343.00, 352.20),
                (415.94, 252.4, 552.24, 350.00)],
    "device_baselines": [(297, 335), (297, 335), (296, 333)],
    "count": "32x",
    "links": [((331, 106.57), (331, 141.14)), ((258.2, 216.95), (116.7, 254.0)),
              ((330.8, 213.60), (274.86, 254.6)), ((404.89, 215), (484.09, 252.4))],
    "guides": [((601.7, 31), (552.24, 250.3)), ((602.3, 371), (552.24, 351))],
    "modules": [
        ("controller", (645.62, 93.60, 859.85, 188.54), [("CXL", 135), ("Controller", 172)]),
        ("pnm", (645.62, 205.67, 859.85, 270.20), [("PNM Units", 251)]),
        ("pim", (645.62, 287.20, 859.85, 350.90), [("GDDR6-PIM", 332)]),
    ],
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, bounds):
    x, y, right, bottom = bounds
    element(parent, "rect", x=x, y=y, width=round(right-x, 3), height=round(bottom-y, 3),
            fill=PALETTE["paper"], stroke=PALETTE["outline"], stroke_width=LAYOUT["stroke"])


def label(parent, value, x, baseline, title=False, size=None):
    element(parent, "text", x=x, y=baseline, text_anchor="middle", font_family=FONTS["serif"],
            font_size=size or FONTS["title_size" if title else "label_size"],
            font_weight="bold" if title else "normal", fill=PALETTE["ink"]).text = value


def bidirectional(parent, start, end, length=10.8, half_width=5.4):
    dx, dy = end[0]-start[0], end[1]-start[1]
    distance = hypot(dx, dy)
    ux, uy = dx/distance, dy/distance
    bases = []
    for (x, y), sign in ((start, 1), (end, -1)):
        bx, by = x + sign*length*ux, y + sign*length*uy
        px, py = -uy*half_width, ux*half_width
        element(parent, "polygon", points=f"{x},{y} {bx+px},{by+py} {bx-px},{by-py}")
        bases.append((bx, by))
    (x1, y1), (x2, y2) = bases
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE["ink"], stroke_width=3.3)


def build():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "CENT Architecture"
    element(svg, "rect", width=w, height=h, fill=PALETTE["paper"])
    system = group(svg, "cent-system")
    box(system, LAYOUT["system"])
    label(system, "CENT", 105.8, 82.2, title=True)
    cpu = group(system, "host-cpu")
    box(cpu, LAYOUT["cpu"])
    label(cpu, "Host CPU", 328.5, 88)
    switch = group(system, "cxl-switch")
    box(switch, LAYOUT["switch"])
    label(switch, "CXL Switch", 152.3, 188)
    element(switch, "path", d="M270.2 156.3 H306.2 L358.2 200.1 H392.2 M269.4 199.5 H306.2 L355.7 156.4 H392.2",
            fill="none", stroke=PALETTE["ink"], stroke_width=4.1)
    for i, (bounds, baselines) in enumerate(zip(LAYOUT["devices"], LAYOUT["device_baselines"]), 1):
        device = group(system, f"cxl-device-{i}")
        box(device, bounds)
        for value, baseline in zip(("CXL", "Device"), baselines):
            center = (bounds[0] + bounds[2]) / 2
            if value == "CXL":
                label(device, value, center + 0.7, baseline, size=32.15)
            else:
                label(device, value, center, baseline + 0.2, size=32.9)
    count = group(system, "device-count")
    label(count, LAYOUT["count"], 379.8, 304, size=32.15)
    for x in (366.5, 380.8, 395.1):
        element(count, "circle", cx=x, cy=335.2, r=2.34, fill=PALETTE["ink"])
    links = group(system, "bidirectional-links")
    for start, end in LAYOUT["links"]:
        bidirectional(links, start, end)
    guides = group(svg, "detail-guides")
    for (x1, y1), (x2, y2) in LAYOUT["guides"]:
        element(guides, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=PALETTE["ink"],
                stroke_width=2.68, stroke_dasharray="10.8 8.1")
    detail = group(svg, "device-detail")
    box(detail, LAYOUT["detail"])
    label(detail, "CXL Device", 749.9, 63, size=32.15)
    for name, bounds, rows in LAYOUT["modules"]:
        module = group(detail, name)
        box(module, bounds)
        for value, baseline in rows:
            center = (bounds[0] + bounds[2]) / 2
            label(module, value, center + (0.8 if value == "CXL" else 0.15), baseline,
                  size=32.15 if value in {"CXL", "GDDR6-PIM"} else None)
    return svg


if __name__ == "__main__":
    document = ET.ElementTree(build())
    ET.indent(document, space="  ")
    document.write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)
