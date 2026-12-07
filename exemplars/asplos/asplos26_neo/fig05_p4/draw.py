"""Rebuild Neo Figure 5 as editable vector artwork. Run with python3 draw.py."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "grid": "#d2d3d2",
    "feature": "#d7f3dc", "sorting": "#74c69d", "raster": "#40916a",
    "reference": "#a42a2a", "reference_text": "#a32e2c",
}
FONTS = {"family": "Liberation Sans", "regular": 33.33, "share": 31.35, "caption": 33.33}
LAYOUT = dict(width=1038, height=459, top=95.5, bottom=345.35, plot_width=358.25,
              bar_width=77.65, axis_stroke=2.4, bar_stroke=3.1, reference=51.2)
RESOLUTIONS = ("HD", "FHD", "QHD")
STAGES = (("raster", "Rasterization"), ("sorting", "Sorting"), ("feature", "Feature Extraction"))
# GB per 60 frames in stacking order, estimated from the segment boundaries.
PANELS = (
    dict(key="gpu", title="(a) GPU Traffic", left=141.38, maximum=300, ylabel_x=45,
         stacks=((7.8,87.3,12.3),(11.1,162.2,12.0),(14.9,262.4,11.6)),
         shares=(81,88,91), share_baselines=(315.3,279.2,236.2),
         category_centers=(200.5,323.4,441.5), caption_x=317.1),
    dict(key="gscore", title="(b) GSCore Traffic", left=657.8, maximum=90, ylabel_x=565,
         stacks=((7.8,27.9,8.6),(11.6,40.6,8.5),(16.1,55.3,8.6)),
         shares=(63,67,69), share_baselines=(288.5,258.3,234.4),
         category_centers=(717,840,957.7), caption_x=836.1),
)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def rect(parent, x, y, width, height, fill, stroke_width=0, **attrs):
    return element(parent, "rect", x=x, y=y, width=width, height=height, fill=fill,
                   stroke=PALETTE["ink"] if stroke_width else "none",
                   stroke_width=stroke_width, **attrs)


def line(parent, x1, y1, x2, y2, width, color="ink", **attrs):
    return element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
                   stroke=PALETTE[color], stroke_width=width, **attrs)


def label(parent, x, y, value, size="regular", bold=False, anchor="middle", **attrs):
    # Small width corrections preserve the typography of the printed figure.
    scale = {"HD": (.995, 1.025), "FHD": (.975, 1.025), "QHD": (.986, 1.025),
             "Sorting": (1.023, .982)}.get(value, (1, 1))
    if size == "caption":
        scale = (.98, .982)
    if scale != (1, 1):
        attrs["transform"] = f"translate({x} {y}) scale({scale[0]} {scale[1]})"
        x = y = 0
    element(parent, "text", x=x, y=y, font_size=FONTS[size], text_anchor=anchor,
            font_weight="bold" if bold else "normal", **attrs).text = str(value)


def draw_legend(root):
    legend = group(root, "legend")
    rect(legend, 180.8,21.4,779,48.1, PALETTE["paper"],2.4, stroke_linejoin="round")
    for (key, name), x, tx in zip(reversed(STAGES), (196.5,535.1,716.9), (227,570,753.6)):
        entry = group(legend, "legend-" + key)
        rect(entry,x,34.7,21,21.2,PALETTE[key],2.4,stroke_linejoin="round")
        label(entry, tx,57, name, anchor="start")


def draw_panel(root, spec):
    key = spec["key"]
    panel = group(root, key)
    x, w = spec["left"], LAYOUT["plot_width"]
    top, base = LAYOUT["top"], LAYOUT["bottom"]
    maximum = spec["maximum"]

    def y(value):
        return base - value * (base - top) / maximum

    axes = group(panel, key + "-axes")
    for value in range(0, maximum + 1, maximum // 3):
        pos = y(value)
        if 0 < value < maximum:
            line(axes,x,pos,x+w,pos,3.1,"grid")
        line(axes,x-10.2,pos,x,pos,2.4)
        label(axes,x-(16.8 if key=="gpu" else 17.3),pos+10.5-(maximum-value)/maximum*.8,value,anchor="end")
    rect(axes,x,top,w,base-top,"none",LAYOUT["axis_stroke"])
    label(axes,0,0,"DRAM Traffic (GB)", transform=f'translate({spec["ylabel_x"]} 218) rotate(-90) translate(.75 0) scale(.978 1.025)')

    clip = element(element(panel, "defs"), "clipPath", id=key + "-plot-clip")
    rect(clip, x, top, w, base-top, PALETTE["paper"])
    bars = element(panel, "g", id=key+"-bars", clip_path=f"url(#{key}-plot-clip)")
    centers = [x + (i + .5)*w/len(RESOLUTIONS) for i in range(len(RESOLUTIONS))]
    for i, (name, center, stack) in enumerate(zip(RESOLUTIONS, centers, spec["stacks"])):
        bar = group(bars, f"{key}-{name.lower()}")
        total = 0
        for (stage, _), amount in zip(STAGES, stack):
            rect(bar,center-LAYOUT["bar_width"]/2,y(total+amount),LAYOUT["bar_width"],
                 y(total)-y(total+amount),PALETTE[stage],LAYOUT["bar_stroke"],
                 id=f"{key}-{name.lower()}-{stage}")
            total += amount
        line(axes,center,base,center,base+10.2,2.4)
        label(axes,spec["category_centers"][i],390,name)

    reference = group(panel,key+"-reference")
    ref = LAYOUT["reference"]
    line(reference,x,y(ref),x+w,y(ref),6.05,"reference",stroke_dasharray="22.3 9.7")
    label(reference,x-16.3,y(ref)+(11.3 if key=="gpu" else 14.8),ref,bold=True,anchor="end",
          fill=PALETTE["reference_text"])
    shares = group(panel,key+"-sorting-shares")
    for i, (center, baseline, share) in enumerate(zip(centers, spec["share_baselines"], spec["shares"])):
        label(shares,center+(i-1)*1.05,baseline-.15,f"{share}%",size="share",bold=True)
    label(panel,spec["caption_x"],433,spec["title"],size="caption",bold=True)


def main():
    width, height = LAYOUT["width"], LAYOUT["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}",
                      attrib={"font-family": FONTS["family"]})
    element(root,"title").text = "DRAM traffic for rendering 60 frames"
    rect(root,0,0,width,height,PALETTE["paper"])
    draw_legend(root)
    for spec in PANELS:
        draw_panel(root,spec)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration=True)


if __name__ == "__main__":
    main()
