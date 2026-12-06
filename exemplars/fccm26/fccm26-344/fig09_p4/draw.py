"""Draw the page-four paragraph fragment that introduces NetCilk Figure 9."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {"paper": "#FFFFFF", "ink": "#000000"}
FONTS = {"body": "Nimbus Roman"}
LAYOUT = {
    "width": 1023, "height": 151, "crop_top": 20,
    "font_size": 39.02,
}

# Horizontal origins for the typeset characters, including spaces, in crop pixels.
# Explicit origins retain the PDF's kerning and full justification on each line.
LINES = (
    ("previous-sentence", 25, "the remote task server avoids participating in the inter-FPGA",
     (
         19.5, 30, 49.5, 67, 80.5, 93.5, 111, 141.5, 161, 172, 189, 203, 214, 231,
         246.5, 266, 279.5, 295, 312, 325, 344, 361.5, 374.5, 388, 404.5, 423.5, 443,
         454, 473.5, 488.5, 502.5, 522, 539, 552, 563, 574, 591, 602, 621.5, 639, 649.5,
         660.5, 680, 699.5, 713.5, 724.5, 744, 757.5, 768.5, 788, 805.5, 819, 830,
         849.5, 860.5, 877.5, 890, 903, 924.5, 946.5, 974.5,
     )),
    ("paragraph-ending", 72, "load balancing.",
     (
         19.5, 30, 49.5, 67, 86.5, 100, 119.5, 137, 148, 165, 184.5, 202, 213, 232.5,
         252,
     )),
    ("architecture-introduction", 122, "The internal design of the remote task server is shown in",
     (
         58.5, 82, 101.5, 119, 135, 145.5, 165, 176, 193.5, 206.5, 226, 243, 254, 270,
         289.5, 307, 322, 333, 352.5, 372, 388, 407.5, 420.5, 436, 447, 466.5, 484, 500,
         513, 530, 560.5, 580, 591, 608, 624, 635, 652, 667.5, 687, 703, 718, 735.5,
         748.5, 767.5, 784.5, 797.5, 813.5, 824.5, 839.5, 855.5, 870.5, 890, 908.5, 937,
         956.5, 972, 983,
     )),
)


def draw_line(parent, name, baseline, sentence, origins):
    group = ET.SubElement(parent, "g", id=name)
    if len(sentence) != len(origins):
        raise ValueError(f"{name} needs one horizontal origin per character")
    line = ET.SubElement(group, "text", y=str(baseline),
                         x=" ".join(f"{x:g}" for x in origins))
    line.text = sentence


def build_svg():
    w, h = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    ET.SubElement(root, "title").text = "Paragraph introducing the remote task server design"
    ET.SubElement(root, "rect", width=str(w), height=str(h), fill=PALETTE["paper"])
    clip = ET.SubElement(ET.SubElement(root, "defs"), "clipPath", id="excerpt")
    ET.SubElement(clip, "rect", x="0", y=str(LAYOUT["crop_top"]), width=str(w),
                  height=str(h - LAYOUT["crop_top"]))
    body = ET.SubElement(root, "g", {"id": "body-text", "clip-path": "url(#excerpt)",
                        "font-family": FONTS["body"], "font-size": str(LAYOUT["font_size"]),
                        "fill": PALETTE["ink"]})
    for line in LINES:
        draw_line(body, *line)
    return root


if __name__ == "__main__":
    ET.ElementTree(build_svg()).write(Path(__file__).with_name("replica.svg"),
                                      encoding="utf-8", xml_declaration=True)
