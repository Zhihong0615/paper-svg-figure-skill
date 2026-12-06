"""Draw the L1DeepMETv2 architecture. All geometry is in reference pixels."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(paper="#FFFFFF", outline="#0D2332", module="#AEAEAE",
               detail="#D1D1D1", node="#2D5E7F", ink="#000000")
FONTS = dict(title=("Lato", 20.5, "normal", 1.02),
             label=("Inter", 13, "bold", 1.04), plus=("Liberation Sans", 20, "bold", 1.0))
LAYOUT = {
    "canvas": (1079, 504),
    # ID, title, horizontal limits, title origin and baseline
    "panels": [("input", "Input", 21.4, 135.9, 29.8, 46.1),
               ("processing", "Input Processing", 186.5, 551.1, 198.6, 45.9),
               ("gnn", "GNN", 605.1, 876.9, 613.7, 47.9),
               ("output", "Output", 929.4, 1057.1, 937.5, 47.1)],
    "panel_y": (21.55, 255.65),
    "nodes": [(52.7,106.0),(106.85,79.4),(106.85,139.4),(55.95,175.0),(104.6,215.4)],
    "edges": [(0,1),(0,2),(1,2),(2,3),(3,4)],
    # Panel, module ID, bounds, radius, label center, first baseline, lines
    "modules": [
        ("processing","normalization",(195.75,65.95,294.55,215.25),16.5,245.6,136.6,("Input","Normalization")),
        ("processing","embedding",(322.0,66.25,417.8,215.75),16.4,368.5,137.35,("Input","Embedding")),
        ("processing","fusion",(443.5,66.25,539.95,215.75),16.4,491.2,124.6,("Embedding","Fusion +","Preprocessing")),
        ("gnn","gnn-first",(635.95,63.85,720.6,213.25),14.2,678.4,145.0,("GNN","Layer")),
        ("gnn","gnn-second",(758.25,63.85,842.85,213.25),14.2,801.5,143.1,("GNN","Layer")),
        ("output","mlp",(950.95,63.35,1035.75,212.7),14.2,993.1,139.45,("Output","MLP"))],
    "stage_arrows": [(139.95,139.55),(556.4,142.45),(881.0,143.85)],
    "callout": (460.5,278.7,936.85,482.15),
    "detail_blocks": [
        ("skip","Skip Connection",(596.2,305.1,728.55,364.05),661.2,340.9),
        ("edgeconv","EdgeConv",(506.6,390.45,638.95,449.5),569.9,426.15),
        ("batchnorm","BatchNorm",(692.0,390.45,824.35,449.5),756.3,425.85)]
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def box(parent, bounds, radius=0, fill="paper", **attrs):
    x,y,right,bottom = bounds
    return element(parent, "rect", x=x, y=y, width=right-x, height=bottom-y,
                   rx=radius, fill=PALETTE[fill], stroke=PALETTE["outline"],
                   stroke_width=1.85, **attrs)


def label(parent, x, y, string, style="label", anchor="middle"):
    family,size,weight,width_scale = FONTS[style]
    element(parent,"text",transform=f"translate({x} {y}) scale({width_scale} 1)",font_family=family,font_size=size,font_weight=weight,
            text_anchor=anchor,fill=PALETTE["ink"]).text = string


def line(parent, points, tip=False, **attrs):
    if tip:
        attrs["marker_end"] = "url(#arrowhead)"
    element(parent,"polyline",points=" ".join(f"{x},{y}" for x,y in points),
            fill="none",stroke=PALETTE["ink"],stroke_width=attrs.pop("stroke_width",1.65),**attrs)


def overview(root):
    panels = {}
    top,bottom = LAYOUT["panel_y"]
    for key,title,left,right,x,y in LAYOUT["panels"]:
        panel = panels[key] = group(root,key)
        box(panel,(left,top,right,bottom))
        label(panel,x,y,title,"title","start")
    graph = group(panels["input"],"example-graph")
    nodes = LAYOUT["nodes"]
    for a,b in LAYOUT["edges"]:
        line(graph,[nodes[a],nodes[b]])
    for x,y in nodes:
        element(graph,"circle",cx=x,cy=y,r=13.35,fill=PALETTE["node"],
                stroke=PALETTE["outline"],stroke_width=1.85)
    for panel,key,bounds,r,cx,y,strings in LAYOUT["modules"]:
        block = group(panels[panel],key)
        box(block,bounds,r,"module")
        for i,string in enumerate(strings):
            label(block,cx,y+17.2*i,string)
    for key,x1,x2,y1,y2 in [("processing",295.4,321.3,140.45,141.0),
                              ("processing",418.5,442.8,140.9,140.9),
                              ("gnn",721.4,757.5,138.55,138.55)]:
        line(panels[key],[(x1,y1),(x2,y2)],True)
    arrows = group(root,"stage-transitions")
    for x,y in LAYOUT["stage_arrows"]:
        element(arrows,"path",d=f"M{x} {y-5.8} h31.5 v-5.8 l11.6 11.6 -11.6 11.6 v-5.8 H{x} Z",
                fill=PALETTE["paper"],stroke=PALETTE["ink"],stroke_width=1.9)


def detail(root):
    region = group(root,"gnn-layer-detail")
    for source,dest in [((760,209.1),(489,278.7)),((840.3,209.1),(912.6,278.7))]:
        line(region,[source,dest],stroke_width=1.15,stroke_dasharray="4.6 3.8")
    box(region,LAYOUT["callout"],34,"module")
    flow = group(region,"residual-paths")
    for points in [[(470,422.15),(506.4,422.15)],
                   [(487.8,422.15),(487.8,334.5),(596.1,334.5)],
                   [(728.6,334.5),(876.9,334.5),(876.9,402.3)],
                   [(639,420.0),(691.9,420.0)],[(824.3,419.85),(858.7,419.85)],
                   [(894.5,419.85),(929.1,419.85)]]:
        line(flow,points,True)
    for key,string,bounds,cx,baseline in LAYOUT["detail_blocks"]:
        block = group(region,key)
        box(block,bounds,9.8,"detail",stroke_dasharray="7.2 5.5")
        label(block,cx,baseline,string)
    addition = group(region,"addition")
    element(addition,"circle",cx=876.9,cy=419.9,r=17.45,fill=PALETTE["detail"],
            stroke=PALETTE["ink"],stroke_width=1.8,stroke_dasharray="7.2 5.5")
    label(addition,876.9,426.55,"+","plus")


def main():
    w,h = LAYOUT["canvas"]
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                      viewBox=f"0 0 {w} {h}")
    element(root,"title").text = "The L1DeepMETv2 model architecture"
    marker = element(element(root,"defs"),"marker",id="arrowhead",markerWidth=7.3,markerHeight=7.4,
                     refX=7.3,refY=3.7,orient="auto",markerUnits="userSpaceOnUse")
    element(marker,"path",d="M0 0 L7.3 3.7 L0 7.4 Z",fill=PALETTE["ink"])
    element(root,"rect",width=w,height=h,fill=PALETTE["paper"])
    overview(root)
    detail(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    main()
