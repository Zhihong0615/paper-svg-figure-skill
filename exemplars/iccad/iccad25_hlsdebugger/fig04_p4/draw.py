"""Rebuild the two-head HLS Encoder schematic, using SVG user units in pixels."""

from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff",
    "inference": "#ddedd6",
    "training": "#f9f0cc",
    "context": "#fdd967",
    "token": "#fae5d4",
    "head": "#f8cdcc",
    "edge": "#042433",
    "head_edge": "#612b0f",
    "icon_edge": "#d1d9e6",
    "black": "#000000",
    "body": "#252525",
    "green": "#3b7d22",
    "orange": "#c04e15",
}
FONTS = {
    "serif": "Liberation Serif",
    "sans": "DejaVu Sans",
    "roman": "Nimbus Roman",
    "inter": "Inter",
    "lib_sans": "Liberation Sans",
    "lato": "Lato",
}
LAYOUT = {
    "canvas": (1104, 619),
    "inference": (20.7, 23.5, 932, 203),
    "training": (20.7, 229.3, 1063, 369.4),
    "loss_lane": (951.1, 20.8, 132.1, 210),
    "edge_width": 2.1,
    "input_stack": [
        (41.8, 29.4, 92.2, 36.7),
        (42, 74.2, 92.3, 23.2),
        (42, 102.3, 92.3, 22.6),
        (42, 149.9, 92.3, 22.6),
    ],
    "encoded_stack": [
        (367.4, 30.2, 92.3, 37),
        (367, 74.1, 92.4, 22.6),
        (366.2, 102.4, 92.3, 22.8),
        (366.4, 150.5, 92.3, 22.7),
    ],
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def style(fill, edge=None):
    return dict(
        fill=PALETTE[fill], stroke=PALETTE[edge] if edge else "none", stroke_width=LAYOUT["edge_width"]
    )


def box(parent, bounds, fill, edge=None, radius=0):
    x, y, w, h = bounds
    return element(parent, "rect", x=x, y=y, width=w, height=h, rx=radius, **style(fill, edge))


def polygon(parent, points, fill="paper"):
    return element(parent, "polygon", points=" ".join(f"{x},{y}" for x, y in points), **style(fill, "edge"))


def arrow(parent, start, tip, shaft, head, depth):
    """Seven vertices in local longitudinal/lateral coordinates."""
    x, y = start
    dx, dy = tip[0] - x, tip[1] - y
    length = (dx * dx + dy * dy) ** 0.5
    u, v = dx / length, dy / length
    outline = [
        (0, -shaft / 2),
        (length - depth, -shaft / 2),
        (length - depth, -head / 2),
        (length, 0),
        (length - depth, head / 2),
        (length - depth, shaft / 2),
        (0, shaft / 2),
    ]
    polygon(parent, [(x + a * u - b * v, y + a * v + b * u) for a, b in outline])


# (label, left origin, baseline, font size in pixels, family, weight, ink, x scale)
LABELS = {
    "input-cls": ("[CLS]", 56.798, 56.063, 23.405, "lato", 400, "body", 1.140718),
    "output-cls": ("[CLS]", 381.798, 56.063, 23.405, "lato", 400, "body", 1.140718),
    "encoder": ("HLS Encoder", 188.45, 56.0, 23.0, "inter", 700, "black", 1.033392),
    "inference": ("Inference process", 203.062, 210.784, 29.214, "inter", 400, "green", 1.050873),
    "training": ("Training process", 213.234, 268.761, 29.348, "inter", 400, "orange", 1.033131),
    "cls-head": ("MLP", 549.262, 57.12, 23.184, "serif", 400, "black", 0.9758),
    "token-head": ("MLP", 549.262, 169.12, 23.184, "serif", 400, "black", 0.9758),
    "bug-prediction": ("Bug Type Prediction", 690.505, 58.066, 26.288, "roman", 400, "black", 0.979738),
    "token-prediction": ("Token Prediction", 697.624, 172.115, 26.534, "roman", 400, "black", 0.972889),
    "label-loss-1": ("Label", 997.435, 140.115, 23.501, "inter", 400, "body", 1.005447),
    "label-loss-2": ("Loss", 997.891, 170.998, 23.176, "inter", 400, "body", 0.987035),
    "token-loss": ("Token Loss", 631.655, 253.998, 23.176, "inter", 400, "body", 0.967775),
    "tokenizer": ("Tokenizer", 48.98, 323.878, 23.173, "lato", 400, "black", 1.071507),
    "word-label": ("Word Label", 446.88, 319.002, 25.827, "roman", 400, "black", 0.987986),
    "token-label": ("Token Label", 703.2, 318.1, 25.8, "serif", 400, "black", 0.986),
    "bug-label": ("Bug Label", 950.505, 315.0, 26.0, "roman", 400, "black", 0.989439),
    "code-title": ("Buggy HLS Code", 52.823, 421.922, 22.719, "lato", 700, "black", 1.114679),
    "code-line-1": (
        "void kStreamWriteMultiByteSize(",
        53.997,
        483.186,
        26.288,
        "roman",
        400,
        "black",
        0.975814,
    ),
    "code-args": ("…)", 411.017, 482.759, 24.208, "serif", 700, "black", 1.061324),
    "code-brace": ("{", 61.148, 515.713, 28.128, "serif", 400, "black", 0.809947),
    "code-ellipsis": ("…", 72.023, 514.0, 26.0, "roman", 700, "black", 0.988506),
    "code-pragma": (
        "#pragma HLS array_partition dim=2",
        53.389,
        544.091,
        26.131,
        "serif",
        400,
        "black",
        0.976656,
    ),
    "code-more": ("…", 53.023, 575.0, 26.0, "roman", 700, "black", 0.988506),
    "annotation-title": ("Bug Annotation", 502.074, 422.95, 23.271, "lato", 700, "black", 1.087867),
    "snippet-title": ("Bug Snippet:", 504.391, 454.984, 24.894, "roman", 700, "black", 1.021503),
    "snippet": (
        "#pragma HLS array_partition dim=2",
        504.14,
        485.149,
        25.869,
        "serif",
        400,
        "black",
        0.985889,
    ),
    "info-title": ("Bug Information:", 504.267, 515.795, 24.606, "roman", 700, "black", 1.041465),
    "info-1": (
        "DID:Dim incorrect dimension for the pragma '#pragma",
        503.888,
        547.066,
        26.288,
        "roman",
        400,
        "black",
        0.973305,
    ),
    "info-2": ("HLS array_partition'", 504.391, 577.029, 25.867, "roman", 400, "black", 0.982185),
}


def label(parent, key):
    value, x, y, size, family, weight, ink, scale = LABELS[key]
    element(
        parent,
        "text",
        id="text-" + key,
        transform=f"translate({x} {y}) scale({scale} 1)",
        font_family=FONTS[family],
        font_size=size,
        font_weight=weight,
        fill=PALETTE[ink],
    ).text = value


def stack(parent, layout_key, text_key, dot_x, dot_y):
    g = group(parent, layout_key)
    for i, bounds in enumerate(LAYOUT[layout_key]):
        box(g, bounds, "token" if i else "context", "edge")
    for i in range(3):
        element(g, "circle", cx=dot_x, cy=dot_y + 6.8 * i, r=1.6, fill=PALETTE["black"])
    label(g, text_key)


def node(parent, key, bounds, fill, edge="edge", radius=7):
    g = group(parent, key)
    box(g, bounds, fill, edge, radius)
    label(g, key)


def inference(root):
    g = group(root, "inference-pipeline")
    stack(g, "input_stack", "input-cls", 84.4, 130.3)
    stack(g, "encoded_stack", "output-cls", 410.4, 131.2)
    icon = group(g, "encoder-icon")
    box(icon, (192.2, 69.1, 117.9, 90.1), "inference", "icon_edge")
    element(
        icon,
        "path",
        d="M234 83.5 L250.7 98.8 L268 83.5 M218.2 98.8 H284 V137.5 H218.2 Z M236.6 114.4 V122 M265.5 114.4 V122",
        fill="none",
        stroke=PALETTE["black"],
        stroke_width=7.9,
        stroke_linecap="round",
        stroke_linejoin="round",
    )
    label(icon, "encoder")
    for start, tip, shaft, head, depth in [
        ((144.7, 111.4), (187.1, 111.4), 17.4, 35.3, 17.5),
        ((316.7, 115.2), (362.4, 115.2), 17.6, 35.3, 17.5),
        ((473.7, 48.5), (519.6, 48.5), 17.5, 34.8, 17.5),
        ((629.6, 48.5), (677.4, 48.5), 20.5, 41, 20.5),
        ((478.8, 158.2), (524.6, 158.2), 17.5, 35.2, 17.5),
        ((632.5, 160.3), (678.5, 160.3), 17.5, 35.2, 17.5),
    ]:
        arrow(g, start, tip, shaft, head, depth)
    node(g, "cls-head", (531.7, 27.9, 82, 41.3), "head", "head_edge")
    node(g, "token-head", (531.7, 139.8, 82.1, 41.8), "head", "head_edge")
    node(g, "bug-prediction", (687.3, 28.6, 217.5, 39.9), "context")
    node(g, "token-prediction", (692.9, 140, 187, 45.8), "token")
    label(g, "inference")


def note(parent, name, bounds, fold, keys, underline):
    g = group(parent, name)
    x, y, w, h = bounds
    polygon(g, [(x, y), (x + w - fold, y), (x + w, y + fold), (x + w, y + h), (x, y + h)], "training")
    for key in keys:
        label(g, key)
    x1, x2, y = underline
    element(g, "line", x1=x1, x2=x2, y1=y, y2=y, stroke=PALETTE["black"], stroke_width=0.8)


def training(root):
    g = group(root, "training-pipeline")
    label(g, "training")
    node(g, "tokenizer", (36.2, 292.6, 127.4, 45), "training")
    node(g, "word-label", (443.7, 290.4, 131, 44.6), "token")
    node(g, "token-label", (697.9, 288.2, 140.4, 45.6), "token")
    node(g, "bug-label", (932.5, 286.2, 140.5, 45.8), "context")
    for start, tip, s, h, d in [
        ((87, 286.7), (87, 219), 17.6, 35.4, 17.6),
        ((87, 388.7), (87, 343.1), 17.6, 35.4, 17.6),
        ((512.8, 383.3), (512.8, 337.5), 17.6, 35.4, 17.6),
        ((973.2, 383.3), (973.2, 337.5), 17.6, 35.4, 17.6),
        ((176.7, 312.9), (437.9, 312.9), 20.4, 40.8, 20.4),
        ((583.8, 312.7), (688.7, 312.7), 23.3, 46.6, 23.3),
    ]:
        arrow(g, start, tip, s, h, d)
    losses = group(g, "loss-connections")
    # Open interiors expose the two phase colors beneath each loss connector.
    a = polygon(
        losses,
        [
            (788, 188.8),
            (805.4, 206.2),
            (796.8, 206.2),
            (796.8, 266.7),
            (805.4, 266.7),
            (788, 284.3),
            (770.2, 266.7),
            (779.2, 266.7),
            (779.2, 206.2),
            (770.2, 206.2),
        ],
    )
    a.set("fill", "none")
    b = polygon(
        losses,
        [
            (914.9, 62.2),
            (933.8, 43.3),
            (933.8, 52.7),
            (981.2, 52.7),
            (981.2, 259.1),
            (990.6, 259.1),
            (971.7, 278.1),
            (952.7, 259.1),
            (962.2, 259.1),
            (962.2, 71.7),
            (933.8, 71.7),
            (933.8, 81.1),
        ],
    )
    b.set("fill", "none")
    for key in ["token-loss", "label-loss-1", "label-loss-2"]:
        label(losses, key)
    note(
        g,
        "buggy-code",
        (26, 393.6, 441.9, 193.7),
        32,
        [k for k in LABELS if k.startswith("code-")],
        (53, 242, 423.4),
    )
    note(
        g,
        "bug-annotation",
        (477.6, 394.1, 599.4, 195.9),
        32.6,
        ["annotation-title", "snippet-title", "snippet", "info-title", "info-1", "info-2"],
        (502.7, 679.4, 424.4),
    )


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}"
    )
    bg = group(root, "phase-backgrounds")
    box(bg, (0, 0, w, h), "paper")
    for key, fill in [("training", "training"), ("loss_lane", "training"), ("inference", "inference")]:
        box(bg, LAYOUT[key], fill)
    inference(root)
    training(root)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
