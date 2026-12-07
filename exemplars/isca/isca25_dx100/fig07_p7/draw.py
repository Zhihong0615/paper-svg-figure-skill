"""Draw Figure 7 as editable SVG. Run with python3 draw.py."""
from itertools import groupby
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "navy": "#00274B",
    "highlight": "#CCEAC4", "comment": "#3B7D22",
}
FONTS = {"code": "DejaVu Sans Mono", "caption": "Liberation Serif", "alternate": "Liberation Mono"}
LAYOUT = {
    "canvas": (872, 1223), "right": 850.85, "stroke": 1.78,
    "code_size": 29, "caption_size": 32.05, "column": 17.59,
    "line_step": 38.45, "inset": 12.4, "label_right": 837.5,
}

# Each line has a three-column indentation level and editable text.
# Asterisks delimit bold operation names.
PANELS = [
    dict(id="a", name="legacy-gather", box=(21.65, 21.82, 151.18),
         baseline=58.15, highlight=None, lines=[
             (0, "for(i = 0; i < N; i++)"), (1, "v = A[B[i]]"),
             (1, "compute(v)")]),
    dict(id="b", name="tiled-loop", box=(21.65, 204, 411.43),
         baseline=240.70, highlight=(204, 288.88), lines=[
             (0, "for(base = 0; base < N; base += TILE)"),
             (1, "for(i = base; i < base + TILE; i++)"),
             (2, "%B_i = load B, i"), (2, "%A_B_i = load A, %B_i"),
             (2, "compute(%A_B_i)")]),
    dict(id="c", name="packed-load", box=(22.83, 463.42, 825.83),
         baseline=500.10, highlight=(513.31, 700.14), lines=[
             (0, "for(base = 0; base < N; base += TILE)"),
             (1, "%A_p = *alloc_queue*(TILE)"),
             (1, "*packed_load*(i = base; i < base + TILE; i++)"),
             (2, "%B_i = load B, i"), (2, "%A_B_i = load A, %B_i"),
             (2, "*enqueue* %A_p, i, %A_B_i"),
             (1, "for(i = base; i < base + TILE; i++)"),
             (2, "v = *dequeue* %A_p, i"), (2, "compute(v)")]),
    dict(id="d", name="dx100-api", box=(22.83, 877.82, 1201.39),
         baseline=914.50, highlight=(962.31, 1078.88), lines=[
             (0, "// %T0 and %T1 are tile IDs", "comment"),
             (0, "for(base = 0; base < N; base += TILE)"),
             (1, "*DX100.SLD*(B, %T0, base, base + TILE, 1)"),
             (1, "*DX100.ILD*(A, %T1, %T0)"), (1, "*DX100.Wait*(%T1)"),
             (1, "for(i = base; i < base + TILE; i++)", "navy"),
             (2, "v = load %T1, i"), (2, "compute(v)")]),
]
PASSES = [
    (436.4, 188.05, "Lower from C++ to MLIR, applying tiling"),
    (436.8, 448.1, "Identify indirections and hoist them out of loop"),
    (436.7, 862.09, "Map packed operations to DX100 APIs"),
]


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def rect(parent, x, y, w, h, fill, **attrs):
    return element(parent, "rect", x=x, y=y, width=w, height=h, fill=fill, **attrs)


# Optical substitutions keep the original fixed-width grid with Linux fonts.
# Each entry sets a character class, font role, em size and optical offset.
TYPE_STYLES = [
    ("oupmnv", "alternate", 30, 0, -0.05),
    ("IL1DE[]", "alternate", 31.2, -0.45, -0.15),
    ("N", "alternate", 31, -0.4, -0.15),
    ("T", "alternate", 29.8, -0.2, -0.95),
    ("%", "alternate", 30.6, -1.2, 0),
    ("(", "alternate", 30.8, 0.05, -0.4),
    (")", "alternate", 30, -0.45, -0.75),
    ("_", "alternate", 33.3, -2.25, 2.25),
    ("f", "code", 27.7, 0, 1.6),
    ("r", "code", 30.5, -2, 1),
    ("+", "code", 29.7, -0.25, 0.75),
    (";", "code", 32.7, -0.8, 0.75),
    ("<", "alternate", 25.1, -0.2, -0.3),
    (",", "code", 32, -0.4, 0.1),
    ("abceds", "code", 28.7, 0.2, 0),
    ("i", "code", 29.2, 0.15, -0.15),
    ("t", "code", 29.3, -0.75, 0.3),
    ("A", "code", 30.2, -0.1, 0.75),
    ("=", "code", 27.5, 0.75, 0),
    ("l", "alternate", 31, -0.4, -0.15),
    ("0", "alternate", 31.2, -0.45, 0),
    ("B", "code", 28.2, 0.4, -0.25),
]
BOLD_STYLES = [
    ("0X1Ilik", "alternate", 31, -0.65, -0.25),
    ("eup", "alternate", 30.2, -0.05, -0.25),
    ("acdqnLWDS.t", "code", 29.6, -0.15, 0.05),
    ("_", "code", 30.8, -0.85, -1.25),
    ("o", "code", 30.3, -0.4, 0),
]


def font_profile(styles):
    return {char: (role, size, dx, dy) for chars, role, size, dx, dy in styles
            for char in chars}


REGULAR_PROFILE = font_profile(TYPE_STYLES)
BOLD_PROFILE = font_profile(BOLD_STYLES)


def code_line(group, x, y, content, color="ink"):
    line = element(group, "text", y=y, font_family=FONTS["code"],
                   fill=PALETTE[color], font_size=LAYOUT["code_size"])
    pitch = LAYOUT["column"]
    for index, run in enumerate(content.split("*")):
        bold = index % 2
        styles = BOLD_PROFILE if bold else REGULAR_PROFILE
        default = ("code", LAYOUT["code_size"], 0, 0)
        for (role, size, dx, dy), letters in groupby(run, lambda c: styles.get(c, default)):
            word = "".join(letters)
            positions = " ".join(f"{x + dx + i*pitch:.2f}" for i in range(len(word)))
            element(line, "tspan", x=positions, y=round(y + dy, 2),
                    font_family=FONTS[role], font_size=size,
                    font_weight="bold" if bold else "normal").text = word
            x += len(word) * pitch


def draw_panel(svg, panel):
    left, top, bottom = panel["box"]
    width = LAYOUT["right"] - left
    group = element(svg, "g", id=panel["name"])
    if panel["highlight"]:
        start, end = panel["highlight"]
        rect(group, left, start, width, end - start, PALETTE["highlight"], id=f"highlight-{panel['id']}")
    border = "ink" if panel["id"] == "a" else "navy"
    rect(group, left, top, width, bottom - top, "none", stroke=PALETTE[border],
         stroke_width=LAYOUT["stroke"], stroke_linejoin="round")
    for index, (indent, content, *color) in enumerate(panel["lines"]):
        x = left + LAYOUT["inset"] + indent * 3 * LAYOUT["column"]
        code_line(group, x, panel["baseline"] + index * LAYOUT["line_step"], content, *color)
    element(group, "text", x=LAYOUT["label_right"], y=panel["baseline"],
            text_anchor="end", font_family=FONTS["caption"],
            font_size=LAYOUT["caption_size"]).text = f"({panel['id']})"


def draw_pass(svg, number, x, y, description):
    group = element(svg, "g", id=f"pass-{number}")
    label = element(group, "text", x=x, y=y, text_anchor="middle",
                    font_family=FONTS["caption"], font_size=LAYOUT["caption_size"])
    element(label, "tspan", font_weight="bold", font_style="italic").text = f"Pass{number}"
    element(label, "tspan", font_weight="bold").text = ":"
    element(label, "tspan").text = " " + description


def main():
    w, h = LAYOUT["canvas"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}", attrib={"{http://www.w3.org/XML/1998/namespace}space": "preserve"})
    rect(svg, 0, 0, w, h, PALETTE["paper"])
    for i, panel in enumerate(PANELS):
        draw_panel(svg, panel)
        if i < len(PASSES):
            draw_pass(svg, i + 1, *PASSES[i])
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
