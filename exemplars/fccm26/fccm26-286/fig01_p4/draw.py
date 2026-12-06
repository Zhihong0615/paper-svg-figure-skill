"""Draw the HGQ-LUT workflow in the reference figure's pixel coordinates."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF", "ink": "#000000", "model": "#FFF2CC",
    "trace": "#FFCCD8", "ir": "#FBE6CF", "emu": "#D8F2F2",
    "ssa": "#F2BD31", "lut": "#D8E9D1", "schema": "#D8D1E8",
    "arrow": "#A3C1F4", "pipeline": "#666666",
}
FONTS = {
    "heading": ("DejaVu Sans", 700),
    "body": ("DejaVu Sans", 400),
    "body-lato": ("Lato", 400),
    "heavy": ("Lato", 900),
    "body-inter": ("Inter", 400),
    "heading-inter": ("Inter", 700),
    "small": ("Liberation Sans", 400),
}
LAYOUT = {
    "canvas": (1067, 530),
    # centerline bounds x, y, width, height, corner radius
    "model-training": (21.92, 21.65, 437.39, 135.64, 11.8),
    "symbolic-tracer": (534.53, 22.77, 414.94, 131.14, 11.8),
    "fast-emulation": (98.01, 173.2, 289.67, 65.02, 10.2),
    "bit-exact-emulation": (98.01, 249.22, 289.67, 93.21, 10.2),
    "da4ml-ir": (508, 201.87, 507.63, 173.78, 14.6),
    "ssa-form": (540.03, 260.82, 284.65, 106.36, 8.25),
    "lut-definitions": (856, 260.82, 115.25, 106.36, 8.25),
    "output": (24.58, 372.47, 437.34, 135.57, 11.9),
    "pipelining": (636.31, 423.65, 255.77, 84.7, 9.7),
}

@dataclass(frozen=True)
class Label:
    text: str
    x: float
    baseline: float
    size: float
    style: str
    scale_x: float = 1
    # Optional optical spacing, measured in canvas pixels from the line origin.
    # Omit when adapting a label to use the font's natural advances.
    origins: tuple = ()


LABELS = {
    "model-training": [
        Label("Model Definition&Training", 67.16, 57.79, 26.67, "heading", 0.8949,
              (0.0, 23.14, 39.82, 56.32, 72.74, 83.48, 85.99, 104.82, 120.84, 131.24, 138.76,
               156.24, 164.25, 175.24, 184.14, 200.26, 216.71, 237.23, 252.03, 263.7, 279.24,
               287.26, 304.24, 312.26, 329.32)),
        Label("LUT-Layers", 75.28, 121.89, 21.56, "body", 0.8906,
              (0.0, 11.17, 26.87, 37.77, 45.0, 56.67, 68.1, 79.29, 90.92, 99.2)),
        Label("Other layers or", 268.22, 104.92, 21.63, "body-inter", 0.9392,
              (0.0, 16.03, 24.33, 36.83, 48.91, 58.06, 62.32, 67.96, 79.07, 90.83, 102.91, 110.38,
               119.53, 125.67, 138.91)),
        Label("operations", 291.21, 133.87, 22.93, "body-lato", 0.9626,
              (0.0, 13.24, 26.43, 38.05, 46.12, 57.24, 65.62, 71.5, 84.5, 97.55)),
    ],
    "symbolic-tracer": [
        Label("Symbolic Tracer", 621.74, 61.75, 26.53, "heading", 0.9191,
              (0.0, 16.85, 32.5, 57.62, 74.38, 92.07, 99.57, 107.81, 118.78, 127.47, 142.31,
               153.95, 169.81, 182.07, 198.31)),
        Label("All operations lowered to DAIS", 576.05, 102.24, 24.84, "body-inter", 0.9201,
              (0.0, 16.18, 22.68, 32.97, 34.07, 49.22, 63.75, 77.54, 85.97, 99.29, 107.68, 114.07,
               129.25, 142.88, 153.16, 161.18, 167.07, 181.58, 200.75, 214.54, 222.75, 236.25,
               246.54, 257.29, 265.07, 275.36, 284.88, 300.0, 315.83, 322.63)),
        Label("L-LUTs are instantiated here", 590.21, 134.07, 24.37, "body-inter", 0.982,
              (0.0, 9.77, 19.5, 31.41, 48.53, 60.93, 71.7, 78.53, 92.15, 100.28, 111.05, 119.39,
               126.78, 139.93, 151.96, 160.03, 173.78, 188.96, 197.39, 204.03, 217.96, 225.28,
               238.78, 249.55, 259.78, 273.28, 288.15, 296.28)),
    ],
    "fast-emulation": [
        Label("Fast Emulation", 156.84, 199.92, 25.07, "heavy", 1.0545,
              (0.0, 14.15, 27.88, 39.0, 50.89, 54.0, 69.9, 92.12, 108.75, 115.65, 128.5, 139.05,
               145.91, 161.62)),
        Label("Fake quantization based", 123.1, 226.91, 22.93, "body-lato", 0.9626,
              (0.0, 10.73, 22.02, 33.04, 42.97, 50.04, 62.28, 75.23, 87.11, 99.35, 107.73, 113.49,
               123.23, 134.35, 142.23, 148.11, 161.11, 171.04, 178.35, 191.23, 202.66, 212.54,
               224.04)),
    ],
    "bit-exact-emulation": [
        Label("Bit-Exact Emulation", 126.05, 275.8, 24.22, "heading", 0.8934,
              (0.0, 16.73, 23.88, 32.97, 41.84, 55.44, 69.02, 83.28, 94.88, 104.61, 110.84,
               125.63, 148.26, 164.23, 171.52, 184.88, 194.73, 202.51, 217.18)),
        Label("DAIS: Interpreter-based", 112.04, 303.92, 21.11, "body", 0.8783,
              (0.0, 14.09, 27.21, 33.45, 45.27, 53.62, 56.21, 62.52, 75.27, 82.74, 94.32, 102.73,
               115.32, 123.24, 134.77, 142.24, 154.32, 161.63, 168.73, 181.1, 193.11, 203.24,
               214.38)),
        Label("RTL: GHDL and/or verilator", 112.39, 331.68, 20.48, "body-inter", 0.9868,
              (0.0, 12.56, 25.45, 36.19, 45.28, 46.11, 61.61, 76.53, 91.45, 100.55, 107.82,
               119.19, 131.69, 144.98, 152.53, 165.27, 174.36, 177.43, 188.69, 200.77, 208.66,
               214.66, 219.82, 231.87, 239.03, 252.27)),
    ],
    "da4ml-ir": [
        Label("da4ml IR (DAIS)", 667.68, 240.85, 26.15, "heading", 0.9467,
              (0.0, 16.89, 32.21, 48.36, 74.56, 85.71, 88.27, 96.97, 108.11, 121.02, 130.59,
               149.25, 167.27, 175.92, 192.21)),
    ],
    "ssa-form": [
        Label("DAIS in SSA Form", 583.58, 292.64, 23.78, "heading", 0.9139,
              (0.0, 17.01, 32.93, 41.11, 50.89, 61.18, 68.61, 78.39, 89.11, 103.11, 118.01, 127.8,
               138.95, 152.45, 167.72, 178.04)),
    ],
    "lut-definitions": [
        Label("L-LUTs", 874.05, 294.64, 23.78, "heading", 0.8907,
              (0.0, 12.56, 21.5, 34.84, 52.25, 65.08)),
        Label("Definition", 869.1, 318.57, 13.25, "heading", 0.9393,
              (0.0, 8.72, 18.03, 23.26, 25.43, 34.76, 39.98, 45.26, 47.12, 55.93)),
        Label("content", 893.73, 335.92, 10.67, "body", 0.95,
              (0.0, 5.64, 12.52, 19.25, 22.64, 29.52, 36.25)),
        Label("padding", 891.97, 352.2, 12.61, "body-lato", 0.9438,
              (0.0, 6.74, 13.37, 20.37, 27.09, 30.14, 36.91)),
    ],
    "operation-schema": [
        Label("Operation", 564.73, 319.84, 13.65, "heading", 0.8203,
              (0.0, 9.57, 18.01, 25.58, 31.68, 39.15, 44.35, 48.92, 56.75)),
        Label("opcode", 568.89, 336.8, 10.53, "small", 1.0654,
              (0.0, 6.87, 13.22, 19.0, 25.63, 32.5)),
        Label("data0,1", 613.4, 336.79, 11.0, "body-lato", 1.0603,
              (0.0, 6.37, 12.46, 16.37, 22.73, 29.28, 31.64)),
        Label("addr0,1", 568.75, 353.78, 10.41, "body", 0.9132,
              (0.0, 5.89, 12.89, 19.37, 23.74, 30.34, 33.13)),
        Label("dtype", 617.57, 353.99, 11.77, "body-lato", 0.9375,
              (0.0, 6.9, 10.59, 17.15, 24.0)),
    ],
    "io-config": [
        Label("I/O Config", 693.84, 319.74, 13.28, "heading", 0.8875,
              (0.0, 5.0, 9.64, 14.95, 22.42, 30.61, 39.42, 49.44, 54.63, 56.7)),
        Label("Metadata", 694.12, 340.73, 13.65, "heading-inter", 0.8482,
              (0.0, 11.4, 19.3, 24.67, 31.85, 40.67, 48.3, 53.67)),
    ],
    "output": [
        Label("Output", 197.78, 408.65, 26.91, "heading", 0.8924,
              (0.0, 20.18, 37.09, 48.71, 65.68, 82.59)),
        Label("RTL/HLS Source", 56.13, 472.17, 22.5, "body-inter", 0.8686,
              (0.0, 12.53, 26.42, 37.36, 45.62, 61.42, 72.11, 80.9, 89.61, 102.49, 115.64, 128.67,
               135.8, 146.64)),
        Label("tcl/Makefile", 290.73, 454.79, 21.34, "body", 0.8865,
              (0.0, 8.6, 19.61, 25.52, 33.64, 50.8, 62.49, 72.93, 86.08, 92.61, 99.11, 104.43)),
        Label("scripts", 316.32, 487.91, 22.93, "body-lato", 0.9504,
              (0.0, 9.82, 21.0, 29.04, 35.21, 47.68, 56.0)),
    ],
    "pipelining": [
        Label("Pipelining/retiming", 648.99, 456.73, 24.07, "heading", 0.9052,
              (0.0, 15.77, 23.34, 38.69, 53.27, 60.77, 67.18, 82.77, 90.18, 106.19, 121.01, 129.8,
               139.69, 153.9, 164.77, 171.61, 194.77, 202.18, 217.19)),
        Label("Heuristic Based", 684.0, 496.56, 22.19, "body", 0.9615,
              (0.0, 15.92, 29.33, 43.17, 52.5, 57.92, 68.75, 77.5, 83.67, 93.27, 101.42, 115.83,
               127.92, 138.92, 152.08)),
    ],
    "retracing-label": [
        Label("operation retracing", 21.08, -1027.85, 26.12, "body-lato", 0.9295,
              (0.0, 15.21, 29.97, 43.2, 52.23, 64.46, 73.48, 81.0, 95.5, 106.42, 115.2, 123.97,
               137.46, 146.2, 155.73, 168.95, 180.48, 187.5, 202.57)),
    ],
}


def element(parent, tag, **attributes):
    return ET.SubElement(parent, tag, {
        k.replace("_", "-"): str(v) for k, v in attributes.items()
    })


def group(parent, name, **attributes):
    return element(parent, "g", id=name, **attributes)


def box(parent, bounds, color, stroke=2.25):
    x, y, width, height, radius = bounds
    return element(parent, "rect", x=x, y=y, width=width, height=height,
                   rx=radius, fill=PALETTE[color], stroke=PALETTE["ink"],
                   stroke_width=stroke)


def panel(parent, name, color, stroke=2.25):
    node = group(parent, name)
    box(node, LAYOUT[name], color, stroke)
    return node


def arrow(parent, name, path):
    element(parent, "path", id=name, d=path, fill=PALETTE["arrow"],
            stroke=PALETTE["ink"], stroke_width=2.15, stroke_linejoin="round")


def draw_arrows(root):
    g = group(root, "workflow-connections")
    paths = {
        "train-to-trace": "M464.5 70.5 H501.5 V57.6 L526.5 85.5 501.5 113.2 V100.3 H464.5 Z",
        "train-to-fast": "M42.5 162.8 H56.9 L56.6 190.3 Q56.6 196.6 62 196.6 H68.6 V182.5 L93.6 202.9 68.6 223.5 V209 H62 Q42.5 209 42.5 191 Z",
        "trace-to-ir": "M748 157.9 H777.8 V172.5 H790.7 L762.9 197.6 735.2 172.5 H748 Z",
        "ir-to-emulator": "M504.5 291.4 H404.6 V277.4 L379.5 297.9 404.6 318.5 V304.3 H504.5 Z",
        "rtl-to-emulator": "M238.7 369.6 V363.4 H224.6 L245.1 338.2 265.6 363.4 H251.5 V369.6 Z",
        "ir-to-pipeline": "M748 379.9 H777.8 V394.5 H790.7 L762.9 419.6 735.2 394.5 H748 Z",
        "pipeline-to-output": "M626.8 452 H492 V439.1 L466.9 466.9 492 494.7 V481.8 H626.8 Z",
        "ir-to-trace": "M990.3 187.9 V97.7 Q990.3 91.3 984.7 91.3 H978.6 V105.9 L953.5 85.3 978.6 64.6 V78.8 H984.7 Q1004.8 78.8 1004.8 98 V187.9 Z",
    }
    for name, path in paths.items():
        arrow(g, name, path)


def build():
    w, h = LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      width=str(w), height=str(h), viewBox=f"0 0 {w} {h}")
    element(root, "title").text = "Overall workflow of the HGQ-LUT framework"
    element(root, "rect", width=w, height=h, fill=PALETTE["paper"])
    training = panel(root, "model-training", "model")
    for x in (36.8, 248.6):
        box(training, (x, 77.69, 195.3, 71.33, 6.3), "paper")
    panel(root, "symbolic-tracer", "trace")
    for name, rows in [("fast-emulation", [206.9]),
                       ("bit-exact-emulation", [284.66, 312.28])]:
        emu = panel(root, name, "emu", 1.95)
        for y in rows:
            box(emu, (107.9, y, 268.86, 25, 3.1), "paper", 1.17)
    ir = panel(root, "da4ml-ir", "ir")
    ssa = panel(ir, "ssa-form", "ssa", 1.65)
    op = group(ssa, "operation-schema")
    io = group(ssa, "io-config")
    for node, x in [(op, 557.65), (io, 687.5)]:
        box(node, (x, 304.5, 106.5, 56.6, 4.8), "schema", 0.94)
    for y in (325, 342):
        for x in (565.95, 610.1):
            box(op, (x, y, 44.1, 16.8, 2.5), "paper", 0.8)
    lut = panel(ir, "lut-definitions", "lut", 1.65)
    for y in (323.6, 340.5):
        box(lut, (876.4, y, 75.1, 16.8, 2.4), "paper", 0.8)
    out = panel(root, "output", "model")
    for x in (39.45, 251.27):
        box(out, (x, 428.47, 195.3, 71.32, 6.3), "paper")
    panel(root, "pipelining", "pipeline")
    draw_arrows(root)
    group(root, "retracing-label", transform="rotate(90)")
    for name, rows in LABELS.items():
        parent = root.find(f".//g[@id='{name}']")
        color = PALETTE["paper" if name == "pipelining" else "ink"]
        for line in rows:
            family, weight = FONTS[line.style]
            node = element(parent, "text", font_family=family, font_weight=weight,
                           font_size=line.size, fill=color,
                           transform=f"translate({line.x} {line.baseline}) scale({line.scale_x} 1)")
            if line.origins:
                node.set("x", " ".join(f"{v / line.scale_x:.3f}" for v in line.origins))
            node.text = line.text
    return root


if __name__ == "__main__":
    svg = build()
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)
