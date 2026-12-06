"""Draw the FPGA optimisation heatmap. Run with Python 3 in the output directory."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "empty": "#E5E5E5",
    "red": "#D73026", "orange": "#FC8C59", "yellow_green": "#D8EF8B",
    "light_green": "#91CF5F", "green": "#199850",
}
FONTS = {"labels": "Liberation Mono", "values": "Liberation Serif",
         "headings": "Liberation Serif"}
LAYOUT = {
    "width": 1026, "height": 1402, "left": 415.4, "top": 377.75,
    "cell_width": 118.11, "cell_height": 59.055,
    "row_right": 384.65, "column_bottom": 364.35,
    "label_size": 28, "value_size": 30.5, "heading_size": 33,
}
STAGES = ("opt_design", "power_opt_design", "place_design",
          "phys_opt_des. (place)", "phys_opt_des. (route)")
# Each sparse row maps a zero-based stage index to its annotated value.
ROWS = [
    ("BRAM_Register", {2: 0}),
    ("BUFG_optimization", {0: 0, 1: 0}),
    ("Constant_propagation", {0: 178079}),
    ("Critical_Path", {3: 10735, 4: 0}),
    ("DSP_Register", {2: 0, 3: 0}),
    ("Reg._Int._Net_Repl.", {2: 0}),
    ("LUT_Combining", {2: 66597}),
    ("Post_Proc._Netlist", {0: 422, 1: 174}),
    ("Remap", {1: 50045}),
    ("Retarget", {0: 362065, 1: 4158}),
    ("Retime", {2: 0}),
    ("Shift_Register", {2: 7900}),
    ("Shift_Register_Opt.", {0: 0}),
    ("Shift_Reg._to_Pipeline", {2: 0}),
    ("Sweep", {0: 53238}),
    ("URAM_Register", {2: 0}),
    ("Very_High_Fanout", {2: 0}),
]
# Explicit assignments preserve the figure's published colour categories.
VALUE_COLORS = {0: "red", 174: "orange", 422: "orange", 4158: "yellow_green",
                7900: "light_green", 10735: "light_green",
                **dict.fromkeys((50045, 53238, 66597, 178079, 362065), "green")}


# Small baseline corrections optically centre labels with different ascenders
# and descenders in their cells. Unlisted labels use the default baseline.
ROW_BASELINE_ADJUST = {
    "BRAM_Register": -0.5, "BUFG_optimization": 0.5, "Constant_propagation": -0.5,
    "Critical_Path": 1, "Post_Proc._Netlist": 0.75, "Remap": -1, "Retarget": -1.25,
    "Retime": 3, "Shift_Register": -0.4, "Shift_Register_Opt.": -0.4,
    "Shift_Reg._to_Pipeline": -0.4, "URAM_Register": -0.4, "Very_High_Fanout": -0.5,
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {
        key.replace("_", "-"): f"{v:.5f}".rstrip("0").rstrip(".") if isinstance(v, float)
        else str(v) for key, v in attrs.items()
    })


def label(parent, string, x, y, font, size, anchor="middle", color="ink", **attrs):
    element(parent, "text", x=x, y=y, font_family=FONTS[font], font_size=size,
            fill=PALETTE[color], text_anchor=anchor, **attrs).text = str(string)


def draw_heatmap(svg):
    l = LAYOUT
    w, h = l["cell_width"], l["cell_height"]
    tiles = element(svg, "g", id="heatmap-cells")
    values = element(svg, "g", id="cell-values")
    labels = element(svg, "g", id="optimisation-labels")
    for i, (name, data) in enumerate(ROWS):
        y = l["top"] + i * h
        group = element(tiles, "g", id=f"cells-{name}")
        baseline = y + h / 2 + 8.2 + ROW_BASELINE_ADJUST.get(name, 0)
        label(labels, name, 0, 0, "labels", l["label_size"], "end",
              transform=f"translate({l['row_right']} {baseline:g}) scale(1 1.025)",
              letter_spacing=-0.18)
        for j in range(len(STAGES)):
            x = l["left"] + j * w
            value = data.get(j)
            color = "empty" if value is None else VALUE_COLORS[value]
            element(group, "rect", x=x, y=y, width=w, height=h, fill=PALETTE[color])
            if value is not None:
                label(values, value, x + w / 2, y + h / 2 + 10.2, "values",
                      l["value_size"], color="paper" if color in ("red", "green") else "ink")
    columns = element(svg, "g", id="stage-labels")
    for j, name in enumerate(STAGES):
        x = l["left"] + (j + 0.5) * w + 8.3
        label(columns, name, 0, 0, "labels", l["label_size"], "start",
              transform=f"translate({x:g} {l['column_bottom']}) rotate(-90) scale(1 1.025)", letter_spacing=-0.18)


def draw_headers(svg):
    headings = element(svg, "g", id="axis-headings")
    for name, x, y in [("Stage", 333.5, 296), ("Optimisation", 350.5, 356)]:
        sx = 1.075 if name == "Optimisation" else 1.025
        label(headings, name, 0, 0, "headings", LAYOUT["heading_size"], "end",
              transform=f"translate({x} {y}) scale({sx} 1)", font_weight="bold")
    arrows = element(headings, "g", id="direction-arrows", fill="none",
                     stroke=PALETTE["ink"], stroke_width=1.8)
    element(arrows, "path", d="M352.6 287.5 H381 M375 281.5 L381 287.5 L375 293.5")
    element(arrows, "path", d="M375.7 332.5 V361 M369.6 355 L375.7 361 L381.8 355")


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                     height=str(h), viewBox=f"0 0 {w} {h}")
    element(svg, "title").text = "FPGA optimisation counts by implementation stage"
    element(svg, "rect", id="background", width=w, height=h, fill=PALETTE["paper"])
    draw_heatmap(svg)
    draw_headers(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path("replica.svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
