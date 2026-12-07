"""Generate the editable architecture diagram in Figure 5 of HLSDebugger."""

from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(
    white="#ffffff",
    ink="#000000",
    outline="#042433",
    layer="#f8cecc",
    brown="#622c0f",
    context="#e97132",
    annotation="#e2bca1",
    crimson="#c00000",
    blue="#215f9b",
    location="#a6caed",
    correct="#a6caec",
    generated="#f0b3b1",
    buggy="#efb3b0",
    red="#ff0000",
    badge="#861919",
)
FONTS = dict(serif="Liberation Serif", sans="DejaVu Sans", math="Liberation Serif", number="Liberation Sans")
LAYOUT = dict(
    canvas=(1092, 628),
    input=(22.30, 35.83, 257.08, 227.93, 32),
    encoder=(322.24, 38.03, 148.70, 126.31, 21),
    decoder=(306.99, 240.93, 220.5, 125.64, 21),
    type_panel=(702.54, 23.03, 1070.17, 109.27, 14.5),
    location_panel=(701.61, 116.9, 1069.52, 240.93, 21),
    generation_panel=(695.55, 255.59, 1068.89, 410.47, 26),
    supervision=(21.68, 435.31, 1068.89, 605.74, 28.5),
)
# Optical adjustments for the original wording, in local label coordinates.
# Family, x/y scales, x/y offsets, stroke width, letter spacing.
TYPE_FIT = {
    ("input-title", "Buggy HLS Code"): ("Lato", 1.12905, 1.01692, -0.6005, -0.0525, 0.53, 0.0),
    ("input-line-0", "..."): ("DejaVu Serif", 0.8075, 0.86364, 0.212, -0.05, 0.305, 0.0),
    ("input-line-1", "#pragma HLS"): ("Nimbus Roman", 1.0114, 1.01469, 0.4, -0.135, 0.155, 0.0),
    ("input-line-2", "array_partition"): ("Liberation Serif", 1.01141, 1.01293, 0.191, 0.575, 0.08, 0.0),
    ("input-line-3", "dim=2"): ("Liberation Serif", 1.01466, 0.98615, 0.493, -0.0395, 0.155, -0.05),
    ("input-line-4", "…"): ("Nimbus Roman", 1.02206, 0.9427, 0.238, -0.494, 0.305, 0.0),
    ("input-symbol-left", "["): ("DejaVu Sans", 0.76829, 0.95933, 0.163, 0.725, 0.001, -0.05),
    ("input-symbol-base", "C"): ("Nimbus Roman", 0.81765, 0.95042, 0.659, -1.0135, 0.945, -0.3),
    ("input-symbol-sub", "buggy"): ("Nimbus Roman", 1.18147, 0.96535, -1.427, -0.631, 0.195, 0.0),
    ("input-symbol-right", "]"): ("DejaVu Sans", 0.75, 0.95127, 4.1, 0.725, 0.23, 0.0),
    ("encoder-label", "Encoder"): ("Inter", 1.06256, 1.02035, 0.159, 0.292, 0.08, 0.025),
    ("encoder-ellipsis", "..."): ("Liberation Serif", 1.07317, 1.03125, -0.017, -0.512, 0.23, 0.0),
    ("cls-base", "E"): ("Nimbus Roman", 0.90361, 1.02874, 0.5, -0.406, 0.42, 0.0),
    ("cls-sub", "cls"): ("Liberation Serif", 1.06473, 0.93421, -1.001, -0.1705, 0.42, 0.225),
    ("tokens-open", "{"): ("Nimbus Roman", 1.05591, 1.04652, -0.703, -0.905, 0.53, -0.1),
    ("tokens-base", "E"): ("Nimbus Roman", 0.90663, 1.02874, 1.25, 0.394, 0.27, 0.0),
    ("tokens-sub", "i"): ("Nimbus Roman", 1.04167, 1.00704, -0.258, 1.2345, 0.57, -0.3),
    ("tokens-close", "}"): ("Nimbus Roman", 0.89516, 1.02899, -0.494, -0.97, 0.83, 0.0),
    ("type-base", "H"): ("Nimbus Roman", 0.89604, 1.03824, -0.021, 0.089, 0.12, -0.3),
    ("type-sub", "type"): ("Nimbus Roman", 1.23547, 0.99229, -0.841, -0.064, 0.27, -0.025),
    ("bug-base", "H"): ("Nimbus Roman", 0.89604, 1.04885, 0.079, 0.84, 0.12, 0.0),
    ("bug-sub", "bug"): ("Liberation Serif", 1.12653, 0.90576, -1.083, 0.734, 0.27, 0.225),
    ("heads-label", "Heads"): ("Nimbus Roman", 1.01013, 1.01923, 0.497, -0.258, 0.155, 0.05),
    ("decoder-ellipsis", "..."): ("Liberation Serif", 1.07317, 1.03125, -0.167, -0.262, 0.38, 0.0),
    ("decoder-label", "Decoder"): ("Inter", 1.0693, 1.01474, 0.303, -0.0645, 0.155, 0.0),
    ("prefix", "< start/>||{"): ("Liberation Serif", 1.0, 1.00437, 0.475, -0.2005, 0.08, 0.0),
    ("prior-token", "c"): ("Liberation Serif", 0.94068, 0.98592, 0.247, -0.3065, 0.495, -0.25),
    ("token-index", "i"): ("Liberation Serif", 1.13636, 0.9981, -0.214, -0.052, 0.12, 0.0),
    ("token-range", "i<k"): ("Liberation Serif", 1.10737, 1.05518, 0.521, 1.241, 0.42, 0.025),
    ("end-brace", "}"): ("DejaVu Serif", 0.77586, 1.0047, 1.562, 1.447, 0.38, 0.0),
    ("next-token-base", "c"): ("Nimbus Roman", 1.0, 1.08333, -0.1, -0.583, 0.42, -0.2),
    ("next-token-sub", "k"): ("Liberation Serif", 1.08889, 0.87611, -0.803, 0.03, 0.27, -0.35),
    ("type-title", "Bug Type Prediction:"): ("Lato", 1.13806, 1.01852, -1.796, -0.481, 0.605, 0.0),
    ("type-result", "DID"): ("Nimbus Roman", 1.00424, 1.02399, 0.577, -0.0655, 0.155, 0.025),
    ("pred-type-left", "["): ("Liberation Sans", 0.92568, 0.88211, 0.689, -1.69, 0.455, -0.3),
    ("pred-type-base", "T"): ("Nimbus Roman", 0.91456, 0.97081, -0.4345, -1.613, 0.795, -0.1),
    ("pred-type-right", "]"): ("DejaVu Sans", 0.78659, 0.95127, -1.459, 0.2375, 0.38, -0.05),
    ("location-title", "Bug Location Identification"): ("Inter", 1.06321, 0.9698, -1.988, -0.3095, 0.38, 0.0),
    ("location-line1", "#pragma HLS"): ("Nimbus Roman", 1.01036, 1.01783, 0.55, -0.2255, 0.23, 0.0),
    ("location-line2", "array_partition dim=2"): ("Liberation Serif", 1.01079, 0.99375, 0.291, -0.164, 0.155, 0.0),
    ("pred-location-left", "["): ("DejaVu Sans", 0.78659, 0.94492, 0.027, 0.6855, 0.305, -0.05),
    ("pred-location-base", "s"): ("Liberation Serif", 1.0573, 1.03516, 0.716, -0.864, 0.42, -0.1),
    ("pred-location-sub", "buggy"): ("Nimbus Roman", 1.17278, 0.96131, 0.519, -0.425, 0.195, 0.075),
    ("pred-location-right", "]"): ("DejaVu Sans", 0.76829, 0.95325, 5.7085, 0.773, 0.23, 0.0),
    ("correction-title", "Bug Correction Generation"): ("Inter", 1.05844, 0.98261, -1.031, -0.36, 0.305, 0.0),
    ("generated-line1", "#pragma HLS"): ("Nimbus Roman", 1.01036, 1.01303, 0.35, -0.338, 0.23, 0.0),
    ("generated-line2", "array_partition dim=4"): ("Liberation Serif", 1.0057, 0.99282, 0.795, -0.262, 0.23, 0.0),
    ("generated-label-left", "["): ("Liberation Sans", 0.90541, 0.89773, 0.314, -1.39, 0.38, 0.0),
    ("generated-label-base", "s"): ("Liberation Serif", 1.125, 1.02344, 0.175, -1.159, 0.42, -0.2),
    ("generated-label-sub", "gen"): ("Liberation Serif", 1.08974, 0.95086, 1.404, -0.591, 0.27, 0.175),
    ("generated-label-right", "]"): ("Liberation Sans", 0.93216, 0.9063, 3.3475, -1.2525, 0.23, -0.35),
    ("annotation-title", "Bug Annotation"): ("Lato", 1.12983, 1.03049, -0.706, -0.2325, 0.53, 0.0),
    ("target-type-left", "["): ("Liberation Sans", 0.90485, 0.89431, 0.989, -1.2955, 0.53, -0.15),
    ("target-type-base", "T"): ("Nimbus Roman", 0.90506, 0.98518, -0.236, -1.054, 0.72, 0.0),
    ("target-type-right", "]"): ("DejaVu Sans", 0.75, 0.94492, -1.3375, 0.398, 0.455, -0.2),
    ("information", "Bug Information:"): ("Nimbus Roman", 1.01249, 0.99764, 0.295, -0.3245, 0.23, 0.0),
    ("information-value", "DID"): ("Liberation Serif", 1.00112, 1.01724, -0.101, -0.303, 0.305, 0.05),
    ("correct-title", "Correct Snippet:"): ("Nimbus Roman", 1.01118, 1.00218, 0.037, -0.7565, 0.08, 0.0),
    ("correct-target-left", "["): ("Liberation Sans", 0.92568, 0.90434, 0.889, -1.6115, 0.455, -0.05),
    ("correct-target-base", "s"): ("Nimbus Roman", 1.24141, 1.03497, 1.056, -1.628, 0.495, 0.0),
    ("correct-target-sub", "correct"): ("Nimbus Roman", 1.14309, 0.92308, 0.779, -1.369, 0.42, 0.025),
    ("correct-target-right", "]"): ("Liberation Sans", 0.90972, 0.90384, 2.818, -1.5615, 0.53, 0.0),
    ("correct-line1", "#pragma HLS"): ("Nimbus Roman", 1.00905, 1.01059, 0.25, -0.211, 0.155, 0.0),
    ("correct-line2", "array_partition dim=1"): ("Liberation Serif", 1.00573, 0.99219, 0.4825, -0.1, 0.23, 0.0),
    ("bug-title", "Bug Snippet:"): ("Nimbus Roman", 1.00595, 1.0021, 0.198, -0.062, 0.155, 0.0),
    ("bug-target-left", "["): ("Liberation Sans", 0.91216, 0.88211, 1.055, -2.79, 0.68, 0.0),
    ("bug-target-base", "s"): ("Liberation Serif", 1.09015, 1.03516, 1.1095, -2.414, 0.345, 0.0),
    ("bug-target-sub", "buggy"): ("Nimbus Roman", 1.17568, 0.95759, 0.87, -2.2185, 0.195, 0.025),
    ("bug-target-right", "]"): ("Liberation Sans", 0.93056, 0.88211, 6.814, -2.79, 0.455, 0.0),
    ("bug-line1", "#pragma HLS"): ("Nimbus Roman", 1.00932, 1.00453, 0.05, -0.0385, 0.23, 0.0),
    ("bug-line2", "array_partition dim=2"): ("Liberation Serif", 1.00815, 0.97731, -0.007, -0.076, 0.305, 0.0),
    ("loss-1", "MLE Loss For Bug Fixing generation"): (
        "Liberation Serif",
        1.00866,
        1.01545,
        0.145,
        -0.175,
        0.155,
        0.0,
    ),
    ("loss-2", "Bug type prediction Loss"): ("Nimbus Roman", 1.01249, 1.01261, 0.295, -0.4835, 0.155, 0.0),
    ("loss-3", "Token classification Loss"): ("Liberation Serif", 1.00685, 0.9867, -0.3155, -0.4075, 0.23, 0.0),
}

KERNING = {
    "input-title": "0.18 -0.09 0.27 0 -0.27 -0.09 -1.24 -0.35 0.97 0.62 -1.15 1.51 0.44 0.44",
    "input-line-1": "-0.3 0.4 -0.1 -0.2 0.49 -0.2 -0.3 0.2 0.1 0 -0.2",
    "input-line-2": "0.1 0.1 0.2 -0.3 0.2 -0.89 0.69 -0.3 0.3 0.2 -0.1 -0.1 -0.2 -0.1 0.2",
    "input-line-3": "-0.3 0.39 0 -0.49 0",
    "input-symbol-sub": "0.25 -0.68 0 0.76 -0.17",
    "encoder-label": "0.09 0.09 -0.28 -0.09 0.09 -0.09 0.28",
    "type-sub": "-0.4 0.65 0.32 -1.13",
    "heads-label": "-0.2 0.4 -0.2 -0.1 0.2",
    "decoder-label": "0.09 0.09 0 -0.19 0 -0.09 0.09",
    "prefix": "-0.2 0.2 0.3 0 -0.5 0.4 0.1 -0.2 0.2 -0.3 0.1 -1.9",
    "type-title": "1.14 -0.09 0.26 -1.32 -0.44 -0.09 0 0.09 0.44 -1.23 -0.09 0.09 0.62 0.35 0.62 1.05 -0.35 0 0.35 0.7",
    "location-title": "1.79 -0.19 -1.03 -0.56 -0.28 -0.47 0.19 -0.28 0.28 0.19 0.19 0.38 -0.19 -0.19 0.09 0 0.19 0.09 0.28 -0.19 -0.56 0.19 0 0 0.28 0.19 0.28",
    "location-line1": "-0.3 0.3 0 -0.3 0.59 -0.2 -0.3 0.2 0.1 0 0",
    "location-line2": "0.1 0.1 -0.1 0 0.2 -0.89 0.69 -0.3 0.2 0.3 -0.3 0.1 -0.2 -0.1 -0.1 0.3 -0.3 0.3 0.1 -0.49 -0.1",
    "pred-location-sub": "0.26 -0.77 0.09 0.77 -0.17",
    "correction-title": "0.85 -0.19 -1.04 0.38 -1.23 0.57 0.19 -0.38 -0.19 0.19 0.09 0.57 0.28 0.09 -0.19 -0.09 0.38 -0.19 0.09 0.19 -0.57 0.09 0.28 0.28 0.28",
    "generated-line1": "-0.2 0.1 0.3 -0.3 0.59 -0.2 -0.3 -0 0 0.4 -0.49",
    "generated-line2": "-0.5 0.3 -0.1 0 0.1 0 0.1 -0.2 0.4 0 0 0.1 0 -0.1 -0.2 0.1 -0.1 0.2 0.1 -0.4 -0.1",
    "annotation-title": "0.27 0 0.27 -0.53 -0.62 -0.53 0.53 0 0.35 0.44 0.27 -0.53 0.27 0.53",
    "information": "0 -0.3 -0.2 0.49 -0.59 0 0.69 0.1 0 0 -0.4 0.59 -0.3 0 -0.2 0",
    "correct-title": "0.1 0.3 -0.1 0.2 -0.59 0 0.3 -0.2 0.2 -0.2 0.1 -0.2 -0.3 0.3 0.3 -0.59",
    "correct-target-sub": "0.35 -0.7 -0.17 0.7 0.26 -0.35 -0.52",
    "correct-line1": "-0.2 -0.1 0.4 -0.3 0.59 -0.2 -0.3 0.1 0 0.4 -0.5",
    "correct-line2": "-0.4 0.2 0 -0.1 0.1 -1.09 1.39 -0.3 0.3 0.1 -0.1 0.1 0 -0.1 0 -0.1 0.1 0.1 0.1 0 -0.2",
    "bug-title": "-0.1 -0.2 0.2 0.1 0.1 0 0.2 -0.2 -0.3 0.3 0.4 -0.6",
    "bug-target-sub": "0.26 -0.68 0.09 0.6 0",
    "bug-line1": "-0.4 0.3 0 -0.2 0.5 -0.2 -0.2 0.2 0.1 0.1 0",
    "bug-line2": "-0.3 0.4 -0.3 0 0.4 -0.4 0.1 -0.2 0.3 0.3 -0.4 0.2 -0.2 0 -0.1 0.2 -0.2 0.5 -0.1 0.1 -0.6",
    "loss-1": "0 0.1 0.3 -0.4 0.1 -0.2 0.4 -0.1 -0.2 -0.2 0.1 0 0.1 0.1 0 0 -0.1 -0.1 0.2 -0.59 0.69 -0.1 -0.2 0.1 -0.1 -0.1 0.1 -0.1 0.3 -0.3 0.5 -0.2 0 -0.2",
    "loss-2": "0.3 -0.2 0.4 -0.49 0.49 -0.4 -0.3 0.59 -0.4 -0.1 0 0.49 -0.4 0.3 -0.1 0.1 -0.2 -0.2 0 0.1 0 -0.3 -0.1 0.2",
    "loss-3": "-0.3 0.1 -0.3 0.1 0.2 0.2 -0.4 0.6 -0.3 0 0 0 0.4 0 -0.6 0.1 0.5 -0.1 0 -0.1 -0.1 0.3 -0.2 0.3 -0.1",
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(g, x, y, w, h, fill="white", stroke="outline", r=0, **kw):
    return element(
        g,
        "rect",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=r,
        fill=PALETTE[fill],
        stroke=PALETTE[stroke],
        stroke_width=2.25,
        **kw,
    )


def path(g, d, stroke="outline", fill="none", width=2.25):
    return element(
        g, "path", d=d, stroke=PALETTE.get(stroke, stroke), fill=PALETTE.get(fill, fill), stroke_width=width
    )


def panel(g, key):
    x, y, r, b, cut = LAYOUT[key]
    path(g, f"M{x} {y} H{r - cut} L{r} {y + cut} V{b} H{x} Z", fill="white")


def arrow(g, x, y, w, h, head):
    half = h / 2
    path(
        g,
        f"M{x} {y - half / 2} H{x + w - head} V{y - half} L{x + w} {y} L{x + w - head} {y + half} V{y + half / 2} H{x} Z",
        fill="white",
    )


def txt(g, ident, value, x, y, size=26, family="serif", bold=False, italic=False):
    font, sx, sy, dx, dy, weight, spacing = TYPE_FIT.get((ident, value), (FONTS[family], 1, 1, 0, 0, 0, 0))
    node = element(
        g,
        "text",
        id=ident,
        transform=f"translate({x + dx:g} {y + dy:g}) scale({sx} {sy})",
        font_family=font,
        font_size=size,
        font_weight="bold" if bold else "normal",
        font_style="italic" if italic else "normal",
    )
    node.set("stroke", PALETTE["ink"])
    node.set("stroke-width", str(weight))
    node.set("letter-spacing", str(spacing))
    node.set("stroke-linejoin", "round")
    if (ident, value) in TYPE_FIT and ident in KERNING:
        node.set("dx", KERNING[ident])
    node.text = value


def heading(g, key, s, x, y, underline=0):
    txt(g, key, s, x, y, 23, "sans", True)
    if underline:
        path(g, f"M{x} {y + 1.65} h{underline}", "ink", width=1.05)


def badge(g, x, y, n):
    node = group(g, f"{g.get('id')}-badge-{n}")
    element(node, "circle", cx=x, cy=y, r=12.3, fill="white", stroke=PALETTE["badge"], stroke_width=1.15)
    element(
        node,
        "text",
        x=x,
        y=y + 5.5,
        text_anchor="middle",
        font_size=16,
        font_family=FONTS["number"],
        fill=PALETTE["badge"],
    ).text = str(n)


def notation(g, key, x, y, letter, sub, brackets=False, hat=False):
    """Math label assembled from a base letter, editable subscript and delimiters."""
    if brackets:
        txt(g, key + "-left", "[", x, y, 26, "sans", True)
        x += 10
    txt(g, key + "-base", letter, x, y, 26, "math", brackets, True)
    if hat:
        path(g, f"M{x + 1} {y - 18} l6 -4 l6 4", "ink", width=2)
    x += {"C": 17, "s": 12, "H": 18, "E": 16, "c": 12, "T": 17}[letter]
    if sub:
        txt(g, key + "-sub", sub, x, y + 5, 21, "math", brackets, True)
        x += {"buggy": 57, "correct": 69, "gen": 34, "type": 38, "bug": 34, "cls": 26, "i": 6, "k": 11}[sub]
    if brackets:
        txt(g, key + "-right", "]", x, y, 26, "sans", True)


def network(root):
    g = group(root, "buggy-input")
    panel(g, "input")
    heading(g, "input-title", "Buggy HLS Code", 30, 68.5, 194)
    for i, (s, y) in enumerate(
        [("...", 97), ("#pragma HLS", 128.5), ("array_partition", 159.4), ("dim=2", 191.2), ("…", 222.4)]
    ):
        txt(g, "input-line-" + str(i), s, 34, y)
    notation(g, "input-symbol", 154.7, 205, "C", "buggy", True)
    arrow(g, 265, 97.4, 47, 36, 17.5)
    g = group(root, "encoder")
    rect(g, *LAYOUT["encoder"][:4], r=LAYOUT["encoder"][4])
    heading(g, "encoder-label", "Encoder", 343.5, 63.5)
    for x in (345.1, 419.4):
        rect(g, x, 77.1, 30.8, 76.4, "layer", "brown", 5)
    txt(g, "encoder-ellipsis", "...", 388.3, 118.1)
    g = group(root, "encoded-representations")
    rect(g, 479.82, 25.92, 78.49, 149.53, "layer", "brown", 13.5)
    rect(g, 487.73, 36.76, 63.27, 36.26, "layer", "brown", 6)
    rect(g, 487.73, 87.67, 63.27, 75.67, "layer", "brown", 11)
    notation(g, "cls", 495.3, 63.8, "E", "cls")
    txt(g, "tokens-open", "{", 493.4, 135.4)
    notation(g, "tokens", 504, 133.6, "E", "i")
    txt(g, "tokens-close", "}", 528.3, 135.4)
    g = group(root, "prediction-heads")
    rect(g, 569.4, 21.8, 104.3, 195.5, r=21, stroke_dasharray="9 6.3")
    for key, y, sub in [("type", 31.1, "type"), ("bug", 116.2, "bug")]:
        w = 82.4 if key == "type" else 79.6
        rect(g, 580.9, y, w, 44.3, r=7)
        notation(g, key, 589.1, y + 28, "H", sub)
        ay = y + 22.4 if key == "type" else y + 22.5
        path(g, f"M551 {ay} H574", "ink")
        path(g, f"M573 {ay - 4.5} l8 4.5 l-8 4.5 Z", "none", "ink")
        arrow(g, 666.3, y + 19.1 if key == "type" else y + 23.5, 35.5, 35.5, 17.6)
    txt(g, "heads-label", "Heads", 588.7, 202.4)
    g = group(root, "decoder")
    rect(g, *LAYOUT["decoder"][:4], r=LAYOUT["decoder"][4])
    for x, y in [(335.85, 255.57), (394.68, 254.91), (471.84, 250.51)]:
        rect(g, x, y, 30.8, 76.8, "layer", "brown", 5)
    txt(g, "decoder-ellipsis", "...", 438, 323)
    heading(g, "decoder-label", "Decoder", 373.5, 357.1)
    g = group(root, "cross-attention")
    path(g, "M519 175.5 V208.4 H317.7 V294 H328", "context")
    for x, end, top, bottom in [
        (317.7, 336.8, 275.9, 294),
        (376.2, 394.6, 273.5, 293.2),
        (445.9, 471.4, 273.6, 289.2),
    ]:
        path(g, f"M{x} 208.4 V{bottom} H{end - 6} M{x} {top} H{end - 6}", "context")
        for y in (top, bottom):
            path(g, f"M{end - 8.8} {y - 4.6} l9 4.6 l-9 4.6 Z", "none", "context")
    g = group(root, "autoregressive-decoding")
    txt(g, "prefix", "< start/>||{", 33.5, 305.1, 29)
    txt(g, "prior-token", "c", 155.6, 305, 29, "math", False, True)
    txt(g, "token-index", "i", 168, 312, 22, "math", False, True)
    txt(g, "token-range", "i<k", 169, 293.5, 23, "math", False, True)
    txt(g, "end-brace", "}", 206, 305, 29)
    arrow(g, 247.1, 293.6, 46.8, 38.4, 19.5)
    arrow(g, 537.2, 290, 48.4, 42.8, 20.6)
    notation(g, "next-token", 593.5, 296, "c", "k")
    arrow(g, 638.3, 290, 48.6, 42.8, 20.9)
    path(g, "M605.7 303 V387.9 H132 V325", "ink")
    path(g, "M127.5 327.4 L132 318.3 L136.5 327.4 Z", "none", "ink")


def outputs(root):
    g = group(root, "bug-type-prediction")
    panel(g, "type_panel")
    rect(g, 714.6, 26.6, 312.35, 42.59, "annotation", "crimson")
    heading(g, "type-title", "Bug Type Prediction:", 727.6, 57.4)
    txt(g, "type-result", "DID", 974, 57.3)
    badge(g, 1045.4, 45.8, 1)
    notation(g, "pred-type", 955.2, 99.6, "T", "", True, True)
    g = group(root, "bug-location-identification")
    panel(g, "location_panel")
    heading(g, "location-title", "Bug Location Identification", 709.4, 148.1, 319)
    badge(g, 1047.1, 146.2, 2)
    rect(g, 711.45, 166.53, 259.59, 66.16, "location", "blue")
    txt(g, "location-line1", "#pragma HLS", 718, 191.9)
    txt(g, "location-line2", "array_partition dim=2", 718, 223.3)
    notation(g, "pred-location", 974.1, 227, "s", "buggy", True, True)
    g = group(root, "bug-correction-generation")
    panel(g, "generation_panel")
    heading(g, "correction-title", "Bug Correction Generation", 711.7, 283.7, 316)
    badge(g, 1042, 278.2, 3)
    rect(g, 706.98, 303.92, 289.74, 67.12, "generated", "red")
    txt(g, "generated-line1", "#pragma HLS", 723.4, 334.1)
    txt(g, "generated-line2", "array_partition dim=4", 723.4, 365.5)
    notation(g, "generated-label", 991.6, 399.3, "s", "gen", True)


def training(root):
    g = group(root, "supervision-examples")
    panel(g, "supervision")
    heading(g, "annotation-title", "Bug Annotation", 29.9, 471.6, 182)
    badge(g, 231, 460.9, 1)
    notation(g, "target-type", 250, 468.9, "T", "", True)
    rect(g, 29.59, 489.37, 282.48, 42.27, "annotation", "crimson")
    txt(g, "information", "Bug Information:", 40, 517.9, 26, bold=True)
    txt(g, "information-value", "DID", 237.5, 517.8)
    for key, x, title, bx, lab, sub, box, color, stroke, end in [
        (
            "correct",
            351.9,
            "Correct Snippet:",
            557.9,
            575,
            "correct",
            (347.66, 478.82, 252.58, 67.15),
            "correct",
            "blue",
            1,
        ),
        ("bug", 740.2, "Bug Snippet:", 901.6, 919, "buggy", (733.66, 480.44, 252.61, 60.10), "buggy", "red", 2),
    ]:
        txt(g, key + "-title", title, x, 471.3, 26, bold=True)
        badge(g, bx, 460.7, 2 if key == "correct" else 3)
        notation(g, key + "-target", lab, 468.7, "s", sub, True)
        rect(g, *box, color, stroke)
        txt(g, key + "-line1", "#pragma HLS", x, 502.2 if end == 1 else 502.7)
        txt(g, key + "-line2", f"array_partition dim={end}", x, 533.6 if end == 1 else 534.2)
    g = group(root, "combined-loss")
    for i, (cx, cy, x, y, label) in enumerate(
        [
            (34.2, 576.6, 49.4, 586, "MLE Loss For Bug Fixing generation"),
            (466.9, 578.1, 481.3, 585.2, "Bug type prediction Loss"),
            (775.6, 574.2, 790.5, 584.8, "Token classification Loss"),
        ],
        1,
    ):
        badge(g, cx, cy, i)
        txt(g, "loss-" + str(i), label, x, y)


def main():
    w, h = LAYOUT["canvas"]
    root = ET.Element(
        "svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h), viewBox=f"0 0 {w} {h}"
    )
    element(root, "title").text = "HLSDebugger encoder, decoder, predictions and training losses"
    element(root, "rect", width=w, height=h, fill=PALETTE["white"])
    blur = element(element(root, "defs"), "filter", id="edge-softening", color_interpolation_filters="sRGB")
    element(blur, "feGaussianBlur", stdDeviation="0.35")
    artwork = element(root, "g", id="architecture", filter="url(#edge-softening)")
    network(artwork)
    outputs(artwork)
    training(artwork)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
