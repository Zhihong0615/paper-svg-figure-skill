"""Generate Figure 3 as a syntax-highlighted, editable SVG listing."""
from pathlib import Path
import re
from xml.etree import ElementTree as ET

PALETTE = dict(paper="#FFFFFF", panel="#F2F2EA", frame="#7F7F7F",
               ink="#000000", keyword="#0000FF", doc="#9300D1", comment="#009900")
FONTS = dict(code="Liberation Mono", numbers="Nimbus Roman")
LAYOUT = dict(width=1130, height=640, left=84.5, top=22.95, right=1107.4,
              bottom=616.65, rule=4.15, number_right=57.6, code_left=99.0,
              baseline=61.2, leading=33.21, cell=17.43, code_size=29.06,
              number_size=20.76, glyph_height=.86, thinning=1.1)
LINES = [
    'def PerBlock_APoT_WeightQuant(w, B, Q):',
    '    """',
    '    w : weights, B : block size, Q : APoT levels',
    '    """',
    '    # 1. Reshape tensor into blocks',
    '    w_blk = reshape(w, (-1, B))',
    '    # 2. Compute Per-Block Scale',
    '    s = max(abs(w_blk), axis=1)',
    '    # 3. Normalize and Clip',
    '    w_n = clamp(w_blk / s, -1, 1)',
    '    # 4. Extract Sign and Magnitude',
    '    sign = sign(w_n)',
    '    mag  = abs(w_n)',
    '    # 5. Map Magnitude to nearest APoT level',
    '    idx = argmin(|mag - Q|)',
    '    val = Q[idx]',
    '    return val, sign, s',
]
TOKENS = re.compile(r'\b(?:def|return)\b|\b(?:reshape|max|abs|clamp|sign|argmin)(?=\()')


def element(parent, tag, **attributes):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v)
                                       for k, v in attributes.items()})


def colored_runs(line, in_doc):
    if in_doc or line.lstrip().startswith('"""'):
        yield 0, line, "doc"
    elif line.lstrip().startswith('#'):
        yield 0, line, "comment"
    else:
        start = 0
        for match in TOKENS.finditer(line):
            yield start, line[start:match.start()], "ink"
            yield match.start(), match.group(), "keyword"
            start = match.end()
        yield start, line[start:], "ink"


def draw_panel(svg, d):
    group = element(svg, "g", id="listing-frame")
    element(group, "rect", width=d["width"], height=d["height"], fill=PALETTE["paper"])
    element(group, "rect", x=d['left'], y=d['top'], width=d['right']-d['left'],
            height=d['bottom']-d['top'], fill=PALETTE['panel'],
            stroke=PALETTE['frame'], stroke_width=d['rule'])


def draw_listing(svg, d):
    numbers = element(svg, "g", id="line-numbers", font_family=FONTS["numbers"],
                      font_size=d["number_size"], text_anchor="end", fill=PALETTE["frame"])
    listing = element(svg, "g", id="pseudocode", font_family=FONTS["code"],
                      font_size=d["code_size"])
    in_doc = False
    for i, line in enumerate(LINES):
        y = d["baseline"] + i*d["leading"]
        element(numbers, "text", x=d["number_right"], y=y).text = str(i+1)
        row = element(listing, "g", id=f"line-{i+1:02}", aria_label=line.strip(),
                      transform=f"translate({d['code_left']} {y:.3f}) scale(1 {d['glyph_height']})")
        for offset, run, color in colored_runs(line, in_doc):
            # Keep spaces on the same cell grid across syntax-color changes.
            offset += len(run)-len(run.lstrip())
            run = run.strip()
            if run:
                node = element(row, "text", x=round(offset*d["cell"], 3), y=0,
                               fill=PALETTE[color], stroke=PALETTE["panel"],
                               stroke_width=d["thinning"])
                node.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                if run == '"""':
                    node.set("stroke-width", "0")
                # Match the heavier low rules of the printed typewriter face.
                parts = run.split("_")
                node.text = parts[0]
                for part in parts[1:]:
                    rule = element(node, "tspan", baseline_shift="-1", stroke_width="0")
                    rule.text = "_"
                    rule.tail = part
        if line.count('"""') % 2:
            in_doc = not in_doc


def main():
    d = LAYOUT
    svg = ET.Element("svg", dict(xmlns="http://www.w3.org/2000/svg",
                                 width=str(d["width"]), height=str(d["height"]),
                                 viewBox=f"0 0 {d['width']} {d['height']}"))
    element(svg, "title").text = "Post-training per-block APoT weight quantization"
    draw_panel(svg, d)
    draw_listing(svg, d)
    crop = element(svg, "g", id="crop-edge-detail")
    element(crop, "ellipse", cx=20.55, cy=618.6, rx=.57, ry=1.75,
            fill=PALETTE["ink"])

    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
