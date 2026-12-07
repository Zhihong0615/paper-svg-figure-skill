"""Generate the four editable panels of DX100 Figure 3 with Python's standard library."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "comment": "#3b7d22",
    "panel": "#f2f2f2", "scratchpad": "#fff2cc",
    "indirect_interface": "#d0e0e3", "stream_interface": "#d1e0e3",
}
FONTS = {"serif": "Nimbus Roman", "mono": "Liberation Mono"}
LAYOUT = {
    "width": 2080, "height": 452, "stroke": 1.53,
    "serif_size": 31.01, "code_size": 26.465, "pitch": 15.255,
    "line_height": 33.37,
}
# All rectangles use (left, top, right, bottom) in canvas pixels.
PANELS = {
    "indirect-code": ((21.52, 21.64, 626.22, 379.94), "(a) Indirect Unit Functionality", 137.59, 425.19),
    "indirect-unit": ((630.26, 21.64, 1206.64, 379.94), "(b) Indirect Unit Architecture", 737.09, 424.18),
    "stream-code": ((1210.68, 20.97, 1718.98, 379.27), "(c) Stream Unit Functionality", 1274.86, 423.51),
    "stream-unit": ((1722.68, 20.97, 2053.68, 379.27), "(d) Stream Unit Architecture", 1707.20, 424.18),
}
CODE = {
    "indirect-code": (32.41, 60.15, [
        "// TC: Condition Tile", "// TS1: Index Tile", "// TS2: Value Tile (IST/IRMW)",
        "// TD: Destination Tile (ILD)", "for (i = 0; i < TILE; i++)",
        "   if (SPD[TC][i])", "      idx = SPD[TS1][i]",
        "      SPD[TD][i] = BASE[idx]   // ILD",
        "      BASE[idx] = SPD[TS2][i]  // IST",
        "      BASE[idx] += SPD[TS2][i] // IRMW",
    ]),
    "stream-code": (1221.55, 59.48, [
        "// TC: Condition Tile", "// TS: Value Tile (SST)", "// TD: Destination Tile (SLD)",
        "// Single Loop: i from F to G", "i = 0", "for(idx = F; idx < G; idx += S)",
        "  if (SPD[TC][i])", "    SPD[TD][i] = BASE[idx] //SLD",
        "    BASE[idx] = SPD[TS][i] //SST", "  i++",
    ]),
}
# Each module has its own box and editable labels (one baseline per line).
MODULES = {
    "indirect-unit": [
        ("scratchpad", (644.42,38.83,1189.79,100.18), [(848.40,77.68,"Scratchpad")]),
        ("controller", (644.42,126.13,779.92,192.87), [(648.65,167.34,"Controller")]),
        ("address-generator", (799.80,126.13,935.30,192.87), [(816.68,151.83,"Address"),(805.58,182.84,"Generator")]),
        ("word-table", (952.16,126.13,1047.55,192.87), [(965.75,151.83,"Word"),(965.59,182.84,"Table")]),
        ("word-modifier", (1066.76,126.13,1189.79,192.87), [(1094.24,151.83,"Word"),(1073.40,182.84,"Modifier")]),
        ("address-decoder", (714.53,218.82,856.09,285.56), [(737.33,244.53,"Address"),(735.59,275.54,"Decoder")]),
        ("row-table", (882.05,217.81,988.56,284.55), [(905.98,243.85,"Row"),(901.16,274.86,"Table")]),
        ("request-generator", (1016.20,217.81,1156.75,284.55), [(1036.56,243.85,"Request"),(1024.59,274.86,"Generator")]),
        ("interface", (644.42,311.18,1189.79,362.08), [(862.21,347.33,"Interface")]),
    ],
    "stream-unit": [
        ("scratchpad", (1734.82,35.46,2040.20,80.63), [(1818.68,69.59,"Scratchpad")]),
        ("controller", (1734.82,115.35,1876.38,186.13), [(1741.95,160.26,"Controller")]),
        ("word-modifier", (1914.47,115.35,2040.53,186.13), [(1943.30,146.10,"Word"),(1922.46,177.11,"Modifier")]),
        ("address-generator", (1735.15,216.80,1876.38,287.59), [(1756.08,247.56,"Address"),(1744.97,278.57,"Generator")]),
        ("request-table", (1914.47,216.80,2040.53,287.59), [(1927.48,247.56,"Request"),(1943.13,278.57,"Table")]),
        ("interface", (1734.82,318.26,2040.53,363.43), [(1832.63,352.39,"Interface")]),
    ],
}
# Connections are painted behind modules so the ports meet their outlines.
WIRES = {
    "indirect-unit": [
        (712.17,100,712.17,127),(867.55,100,867.55,127),(1135.52,100,1135.52,127),
        (779,159.50,801,159.50),(1047,159.50,1067,159.50),
        (828.45,192,828.45,219),(970.02,192,970.02,219),
        (856,251.18,883,251.18),(988,251.18,1017,251.18),
        (785.31,285,785.31,312),(935.3,284,935.3,312),
        (1086.31,284,1086.31,312),(1173.27,192,1173.27,312),
    ],
    "stream-unit": [
        (1805.60,80,1805.60,116),(1805.60,186,1805.87,217),
        (1977.50,80,1977.50,116),(1977.50,186,1977.50,217),
        (1876,252.20,1915,252.20),(1977.50,287,1977.50,319),
    ],
}


def group(parent, name):
    return ET.SubElement(parent, "g", id=name)


def rectangle(parent, bounds, fill, outline=True):
    x, y, right, bottom = bounds
    attrs = {"x": str(x), "y": str(y), "width": f"{right-x:.2f}",
             "height": f"{bottom-y:.2f}", "fill": PALETTE[fill]}
    if outline:
        attrs.update(stroke=PALETTE["ink"], **{"stroke-width": str(LAYOUT["stroke"]),
                                              "stroke-linejoin": "round"})
    return ET.SubElement(parent, "rect", attrs)


# Source typesetting advances, measured at the reference serif size. The two
# kerned word pairs retain the spacing of the original Times New Roman labels.
SERIF_ADVANCES = {
    **dict.fromkeys("Irf()", 10.235), **dict.fromkeys("tli", 8.502),
    **dict.fromkeys("ndouqbhp", 15.449),
    **dict.fromkeys("eac", 13.714), **dict.fromkeys("AGUD", 22.398),
    **dict.fromkeys("RC", 20.66), **dict.fromkeys("SF", 17.19),
    "s": 11.98, "T": 18.94, "W": 29.29, "M": 27.42, "m": 23.95, " ": 7.735,
}
KERNED_ADVANCES = {"Ta": 16.77, "Wo": 26.69, " A": 6.02}


# Optical offsets align substitute glyphs to the reference's Consolas grid.
CODE_BEARINGS = {
    **dict.fromkeys("()2BDGMT", (0, -0.5)), **dict.fromkeys("EFR", (0.5, -0.5)),
    **dict.fromkeys("/=", (0, 1)), **dict.fromkeys(";W]at", (0.5, 0)),
    **dict.fromkeys("[i", (-0.5, 0)), **dict.fromkeys("egmp", (0, 0.5)),
    "+": (0, 1.5), "1": (-0.5, -0.5), "<": (-1, 1.5), "f": (0.5, 1),
    "r": (-0.5, 0.5),
}


def label(parent, x, y, content, code=False, color="ink"):
    role = "mono" if code else "serif"
    size = LAYOUT["code_size" if code else "serif_size"]
    scale = 0.9625 if code else 1.0
    positions = []
    baselines = []
    cursor = 0.0
    for i, letter in enumerate(content):
        dx, dy = CODE_BEARINGS.get(letter, (0, 0)) if code else (0, 0)
        positions.append(f"{(cursor + dx) / scale:.3f}")
        baselines.append(str(dy))
        if code:
            cursor += LAYOUT["pitch"]
        else:
            pair = content[i:i + 2]
            cursor += KERNED_ADVANCES.get(pair, SERIF_ADVANCES.get(letter, size / 2))
    ET.SubElement(parent, "text", {
        "transform": f"translate({x:.3f} {(y if code else y + 0.125):.3f}) scale({scale} 1)",
        "x": " ".join(positions), "y": " ".join(baselines) if code else "0", "font-family": FONTS[role],
        "font-size": str(size), "fill": PALETTE[color],
    }).text = content


def code_panel(parent, key):
    x, top, lines = CODE[key]
    for index, line in enumerate(lines):
        row = group(parent, f"{key}-line-{index + 1}")
        y = top + index * LAYOUT["line_height"]
        body, marker, comment = line.partition("//")
        indent = len(body) - len(body.lstrip())
        if body.strip():
            label(row, x + indent * LAYOUT["pitch"], y, body.strip(), code=True)
        if marker:
            label(row, x + len(body) * LAYOUT["pitch"], y, marker + comment, True, "comment")


def architecture(parent, key):
    wires = group(parent, key + "-connections")
    for x1, y1, x2, y2 in WIRES[key]:
        ET.SubElement(wires, "line", x1=str(x1), y1=str(y1), x2=str(x2), y2=str(y2),
                      stroke=PALETTE["ink"], **{"stroke-width": str(LAYOUT["stroke"])})
    for name, bounds, labels in MODULES[key]:
        module = group(parent, f"{key}-{name}")
        fill = {"scratchpad": "scratchpad", "interface": key.split("-")[0] + "_interface"}
        rectangle(module, bounds, fill.get(name, "paper"))
        for x, y, content in labels:
            label(module, x, y, content)


def main():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                     viewBox=f"0 0 {w} {h}")
    ET.SubElement(svg, "title").text = "Stream and Indirect Access unit functionality and architecture"
    rectangle(svg, (0, 0, w, h), "paper", outline=False)
    for key, (bounds, caption, x, y) in PANELS.items():
        panel = group(svg, key)
        rectangle(panel, bounds, "paper" if key in CODE else "panel")
        if key in CODE:
            code_panel(panel, key)
        else:
            architecture(panel, key)
        label(group(panel, key + "-caption"), x, y, caption)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
