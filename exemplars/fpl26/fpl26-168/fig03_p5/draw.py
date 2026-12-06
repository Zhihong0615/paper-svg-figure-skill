"""Generate the editable reconfiguration timeline with Python's standard library."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "axis": "#666666", "note": "#23445c",
    "host": "#b0ddf0", "request": "#0f739d", "static": "#fff1cc", "gold": "#d6b75b",
    "old": "#f7cdcc", "swap": "#b8534f", "new": "#d5e7d4", "ready": "#81b366",
}
FONTS = {"family": "Liberation Sans", "state": 22.58, "label": 20.52, "note": 19.5}
LAYOUT = {
    "width": 1058, "height": 466, "columns": ((150.2, 297.7), (468.3, 297.7), (786.45, 246.3)),
    "rows": (71.55, 153.65, 235.85, 317.82), "height_box": 66.7, "radius": 10.25,
    "label_right": 138.0, "dividers": (457.45, 775.65), "axis_y": 399.87,
}
PHASES = (("request", "(pr_download)"), ("swap", "(old exits → new starts)"), ("ready", "(rm_ready)"))
# Each interval carries a column index, an optional width override, and one or more lines.
LANES = (
    ("host", "Python / host", "request", ((0, None, ("write request",)), (1, None, ("poll (advance clock)",)), (2, None, ("done",)))),
    ("static", "Static region", "gold", ((0, None, ("cycling",)), (1, None, ("spin-wait (no RM)",)), (2, None, ("cycling resumes",)))),
    ("old", "Old RM", "swap", ((0, None, ("cycling",)), (1, 123.2, ("exit at", "barrier")))),
    ("new", "New RM", "ready", ((1, None, ("start + reset (10 cyc)",)), (2, None, ("cycling → rm_ready",)))),
)
NOTE = "barrier = 3 per-cycle sync points keeping all processes lock-step"


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(parent, x, baseline, value, size, color="ink", anchor="middle"):
    add(parent, "text", x=x, y=baseline, text_anchor=anchor, font_size=size,
        fill=PALETTE[color]).text = value


def transition(parent, center, top, value, size, color):
    """Draw the filled transition arrow between the two editable phrases."""
    left, right = value.split(" → ")
    width = size * 0.80
    head = size * 0.20
    gap = size * 0.34
    start, end = center - width / 2, center + width / 2
    mid = top - size * 0.385
    half_shaft = size * 0.040
    label(parent, start - gap, top, left, size, color, "end")
    points = [(start, mid - half_shaft), (end - head, mid - half_shaft),
              (end - head, mid - head), (end, mid), (end - head, mid + head),
              (end - head, mid + half_shaft), (start, mid + half_shaft)]
    add(parent, "polygon", points=" ".join(f"{x:.3f},{y:.3f}" for x, y in points),
        fill=PALETTE[color])
    label(parent, end + gap, top, right, size, color, "start")


def draw_phases(root):
    for index, (name, subtitle) in enumerate(PHASES):
        x, width = LAYOUT["columns"][index]
        center = x + width / 2
        group = add(root, "g", id=f"phase-{name}")
        # Circle and numeral remain independently editable without fallback fonts.
        word_width = (67.5, 47.8, 51.3)[index]
        first_x = center - (word_width + 26) / 2
        add(group, "circle", cx=first_x + 9.5, cy=30.6, r=9.35,
            fill="none", stroke=PALETTE[name], stroke_width=0.95)
        label(group, first_x + 9.5, 36.7, str(index + 1), 17.6, name)
        label(group, first_x + 26, 38, name, FONTS["label"], name, "start")
        if " → " in subtitle:
            transition(group, center - 9.0, 62.9, subtitle, FONTS["label"], name)
        else:
            label(group, center, 62.9, subtitle, FONTS["label"], name)
        if index:
            boundary = LAYOUT["dividers"][index - 1]
            add(group, "line", x1=boundary, x2=boundary, y1=65.95, y2=392.4,
                stroke=PALETTE[name], stroke_width=1.54, stroke_dasharray="4.62 4.62")


def draw_lane(root, row, lane):
    key, name, border, intervals = lane
    group = add(root, "g", id=f"lane-{key}")
    y = LAYOUT["rows"][row]
    label(group, LAYOUT["label_right"], y + 40.35 - row * 0.12, name, FONTS["label"], anchor="end")
    for column, shorter_width, lines in intervals:
        x, width = LAYOUT["columns"][column]
        width = shorter_width or width
        cell = add(group, "g", id=f"{key}-{PHASES[column][0]}")
        add(cell, "rect", x=x, y=y, width=width, height=LAYOUT["height_box"],
            rx=LAYOUT["radius"], fill=PALETTE[key], stroke=PALETTE[border], stroke_width=1.04)
        multiline = len(lines) > 1
        for i, value in enumerate(lines):
            center = x + width / 2 - 0.6
            baseline = y + (28.25 + 24.65 * i if multiline else 40.4 - row * 0.07)
            size = FONTS["label" if multiline else "state"]
            if " → " in value:
                transition(cell, center - 13.0, baseline, value, size, "ink")
            else:
                label(cell, center, baseline, value, size)


def draw_axis(root):
    group = add(root, "g", id="time-axis")
    y = LAYOUT["axis_y"]
    for start, end in ((150.2, 576.5), (612.4, 1032)):
        add(group, "line", x1=start, x2=end, y1=y, y2=y, stroke=PALETTE["axis"], stroke_width=1.03)
    add(group, "path", d=f"M 1038 {y} l -9.6 -4.8 2.6 4.8 -2.6 4.8 Z", fill=PALETTE["axis"])
    label(group, 594.2, 406.95, "time", FONTS["note"])
    label(add(root, "g", id="barrier-note"), 591.45, 441.1, NOTE, FONTS["note"], "note")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "width": str(w),
                      "height": str(h), "viewBox": f"0 0 {w} {h}", "font-family": FONTS["family"]})
    add(root, "title").text = "Reconfiguration timeline"
    add(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    draw_phases(root)
    for row, lane in enumerate(LANES):
        draw_lane(root, row, lane)
    draw_axis(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
