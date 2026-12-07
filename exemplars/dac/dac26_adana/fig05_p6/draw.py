"""Draw Adana Figure 5 as editable, exploded pie sectors and serif text."""
from dataclasses import dataclass
from math import cos, radians, sin
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "shadow": "#7f7f7f",
    "MM": "#ffc866", "QUANT": "#a3a3ee", "SRAM": "#c1e083",
    "DEC": "#a5a5a5", "PE": "#ffe24c", "AT": "#aadcfa",
    "DQ": "#f3a5a5", "ACC": "#e6bbe6",
}
FONTS = {"family": "Liberation Serif", "name": 26, "share": 24, "caption": 31}
LAYOUT = {"width": 913, "height": 439, "shadow_offset": 4.41,
          "caption_baseline": 411, "crop_top": 20}


@dataclass(frozen=True)
class Slice:
    name: str
    percent: float
    # Sweep in degrees from the unrounded data; display percentages are rounded.
    sweep: float
    center: tuple
    name_pos: tuple
    share_pos: tuple


@dataclass(frozen=True)
class Panel:
    key: str
    caption: str
    caption_x: float
    caption_origins: tuple
    radius: float
    start_angle: float
    slices: tuple


PANELS = (
    Panel("accelerator", "(a) Accelerator", 204.05,
          (0, 8.84, 22.91, 32, 39.76, 60.83, 74.01, 87.19, 100.95,
           109.08, 122.85, 134.31, 148.38, 158.11, 173.63), 127.16, -60, (
        Slice("MM", 29.4, 105.94, (294.87, 202.43), (266.5, 150), (211.1, 94.7)),
        Slice("QUANT", 10.4, 37.43, (290.25, 210.08), (220.25, 225.1), (139.4, 229.6)),
        Slice("SRAM", 60.2, 216.63, (302.93, 215.16), (337, 265), (405.8, 336.9)),
    )),
    Panel("mm-engine", "(b) MM Engine", 660.52,
          (0, 9.55, 24.73, 35, 41.61, 67.45, 94, 100.99, 118.14,
           134.83, 150.23, 158.57, 175.27), 124.85, 160, (
        Slice("DEC", 0.5, 1.86, (747.36, 213.5), (687, 260), (608.5, 274.8)),
        Slice("PE", 60.7, 218.42, (763.26, 217.47), (802.5, 267), (863, 338.1)),
        Slice("AT", 10.5, 37.84, (758.58, 200.12), (772, 135), (837.9, 97.8)),
        Slice("DQ", 21.9, 78.78, (749.33, 203.18), (690, 159), (640.5, 109.8)),
        Slice("ACC", 6.4, 23.10, (746.83, 211.4), (671, 232), (599.5, 241)),
    )),
)


def group(parent, key):
    return ET.SubElement(parent, "g", id=key)


def label(parent, value, position, role):
    x, y = position
    width_scale = {"name": .955, "share": .98, "caption": .977}[role]
    if value == "AT":
        width_scale = 1.05
    node = ET.SubElement(parent, "text", transform=f"translate({x} {y}) scale({width_scale} 1)", attrib={
        "font-size": str(FONTS[role]), "text-anchor": "middle"})
    node.text = value


def sector(center, radius, start, sweep):
    cx, cy = center

    def rim(angle):
        return f"{cx + radius*cos(radians(angle)):.3f} {cy + radius*sin(radians(angle)):.3f}"

    return (f"M {cx} {cy} L {rim(start)} A {radius} {radius} 0 "
            f"{int(sweep > 180)} 0 {rim(start-sweep)} Z")


def draw_panel(svg, panel):
    layer = group(svg, panel.key)
    wedges = group(layer, panel.key + "-sectors")
    angle = panel.start_angle
    offset = LAYOUT["shadow_offset"]
    for item in panel.slices:
        component = group(wedges, "sector-" + item.name)
        path = sector(item.center, panel.radius, angle, item.sweep)
        ET.SubElement(component, "path", d=path, fill=PALETTE["shadow"],
                      opacity="0.5", transform=f"translate({offset} {offset})")
        ET.SubElement(component, "path", d=path, fill=PALETTE[item.name])
        angle -= item.sweep

    labels = group(layer, panel.key + "-labels")
    for item in panel.slices:
        pair = group(labels, "label-" + item.name)
        label(pair, item.name, item.name_pos, "name")
        label(pair, f"{item.percent:.1f}%", item.share_pos, "share")
    caption = group(layer, panel.key + "-caption")
    # Character origins retain the original typesetting with an installed serif.
    origins = panel.caption_origins or (0,)
    xs = " ".join(f"{panel.caption_x + offset:.2f}" for offset in origins)
    ET.SubElement(caption, "text", x=xs, y=str(LAYOUT["caption_baseline"]),
                  attrib={"font-size": str(FONTS["caption"])}).text = panel.caption


def draw():
    w, h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     width=str(w), height=str(h), viewBox=f"0 0 {w} {h}",
                     attrib={"font-family": FONTS["family"], "fill": PALETTE["ink"]})
    ET.SubElement(svg, "title").text = "Area breakdown of the Adana accelerator and MM engine"
    ET.SubElement(svg, "rect", width=str(w), height=str(h), fill=PALETTE["paper"])
    # The source crop includes a few descenders from the preceding sentence.
    clip = ET.SubElement(ET.SubElement(svg, "defs"), "clipPath", id="page-crop")
    ET.SubElement(clip, "rect", x="20", y=str(LAYOUT["crop_top"]), width="873", height="12")
    fragment = group(svg, "preceding-paragraph")
    fragment.set("clip-path", "url(#page-crop)")
    for word, x in (("breakdown", -16), ("of", 164), ("the", 203), ("components", 261),
                    ("in", 457), ("the", 497), ("Adana", 555), ("accelerator.", 657)):
        ET.SubElement(fragment, "text", x=str(x), y="21", attrib={"font-size": "38"}).text = word
    for panel in PANELS:
        draw_panel(svg, panel)
    ET.indent(svg, space="  ")
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),
                              encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    draw()
