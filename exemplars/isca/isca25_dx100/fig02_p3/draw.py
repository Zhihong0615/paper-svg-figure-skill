"""Draw Figure 2 of DX100 in its original 988 × 488 coordinate system."""
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "ink": "#000000", "paper": "#ffffff", "panel": "#f2f2f2",
    "core": "#ddeaf5", "cream": "#fff2cc", "l2": "#e2dab9",
    "noc": "#daf3d0", "llc": "#fdc086", "mc": "#d3a071",
    "fuser": "#ead1dc", "alu": "#cfe2f3", "controller": "#d9ead3",
    "coherency": "#f3cccc", "stream": "#fce5cd", "indirect": "#d9d2e9",
    "interface": "#e5fbff", "port": "#d0e0e3",
}
FONTS = {"serif": "Nimbus Roman", "normal": 36, "small": 32}
LAYOUT = {
    "canvas": (988, 488), "stroke": 1.8,
    "system": (21.85, 20.98, 397.03, 419.04),
    "architecture": (424.93, 20.98, 966.85, 419.04),
    "caption_baseline": 459.9,
}

# Each module has an id, bounds (left, top, right, bottom), fill, and
# one or more lines of text with independent centers and baselines.
SYSTEM = [
    ("core-1", (45.79, 41.28, 191.11, 92.82), "core", [("Core 1",118,80.1)]),
    ("core-m", (234.18, 41.28, 379.93, 92.82), "core", [("Core M",307,80.1)]),
    ("l1-first", (43.98, 116.92, 92.07, 156.35), "cream", [("L1",68,149)]),
    ("l2-first", (107.89, 116.92, 189.82, 156.0), "l2", [("L2",148.8,149)]),
    ("l2-last", (234.18, 116.92, 316.02, 156.0), "l2", [("L2",275,149)]),
    ("l1-last", (331.27, 116.92, 379.76, 156.35), "cream", [("L1",355.5,149)]),
    ("llc", (35.33, 263.2, 164.95, 314.82), "llc", [("LLC",100.2,302)]),
    ("dx100", (261.85, 260.08, 384.53, 312.16), "paper", [("DX100",323.1,299)]),
    ("mc-1", (34.97, 363.06, 191.11, 407.88), "mc", [("MC 1",113,398)]),
    ("mc-n", (234.18, 363.06, 377.05, 407.88), "mc", [("MC N",305.6,399)]),
]
UNITS = [
    ("register-file",(444.02, 41.28, 635.76, 92.82),"cream",[("RegisterFile",539.7,80.1)]),
    ("range-fuser",(645.24, 41.88, 836.87, 92.98),"fuser",[("Range Fuser",741,81.2)]),
    ("alu",(846.76, 41.28, 946.27, 92.82),"alu",[("ALU",896.4,83)]),
    ("controller",(444.02, 126.85, 613.11, 177.94),"controller",[("Controller",528.6,165)]),
    ("scratchpad",(628.4, 126.85, 946.27, 177.94),"cream",[("Scratchpad",787.4,165)]),
    ("coherency-agent",(471.92, 209.21, 625.87, 285.13),"coherency",
     [("Coherency",548.7,239,32),("Agent",548.7,272,32)]),
    ("stream-access",(668.33, 211.15, 789.87, 287.13),"stream",
     [("Stream",729,244),("Access",729,276)]),
    ("indirect-access",(801.03, 210.43, 945.95, 286.35),"indirect",
     [("Indirect",873.5,243),("Access",873.5,275)]),
]
INTERFACE = ("interface",(444.02, 312.98, 945.07, 408.5),"interface",[("Interface (IF)",694.5,348)])
PORTS = [
    ("core-if",(456.98, 360.35, 578.87, 401.02),"port",[("Core IF",517.8,394)]),
    ("cache-if",(593.18, 360.35, 737.24, 401.02),"port",[("Cache IF",665.3,394)]),
    ("memory-if",(752.07, 360.35, 934.97, 401.02),"port",[("Memory IF",843.6,394)]),
]
SYSTEM_WIRES = [
    "M68.2 92V117", "M355.2 92V117", "M92 136.7L108 136.4",
    "M316 136.4L332 136.7", "M174 156V192", "M254.3 156V185",
    "M100 264V211.2H137", "M282 208.5H327.5L328 260",
    "M177.8 239V363", "M245.6 236V363",
]
UNIT_WIRES = [
    "M493 92V127", "M770.2 92V127", "M920 92V127", "M457 178V313",
    "M641 178V313", "M756.2 178V212", "M911.9 178V211",
    "M548.6 285V313", "M729 287V313", "M873.5 286V313",
]
DASHED_WIRES = [
    "M561.9 127V109.7H874V92", "M691.5 93V110", "M531.7 178V209",
    "M531.7 192.5H857.4V211", "M704.7 192.5V211", "M625 247.3H641",
]
# The network cloud uses overlapping lobes with short visible interior seams.
CLOUD = (
    "M142 203.4C137 194 153 181.3 180.2 187.2"
    "C185.6 179.5 201 179.7 212.7 184C217 177.9 232.6 178.1 240.7 182.3"
    "C253 175.9 271.1 179.5 274.2 188.4C289 189.8 294 200.1 285.7 205.9"
    "C302.6 216.8 285.1 227.4 270.2 228.1C270.6 238.5 250 243 236.4 238.6"
    "C229.3 251.5 203 253 190 243.1C176.5 247.8 155 245.3 150.1 236.1"
    "C134.7 238.7 122.7 229.9 134.6 220.6C119.3 216.6 126.3 202.2 142 203.4Z"
)
SEAMS = ("M142 203.4l2 .6 M180.2 187.2l5 2.8 M212.7 184l-1 2.7 "
         "M240.7 182.3l-2.4 3 M285.7 205.9l-4.2 2.7 M270.2 228.1q0-8-12.6-11.8 "
         "M236.4 238.6l1.1-3.2 M190 243.1l-3.4-3.3 M150.1 236.1l2.8-.6 "
         "M134.6 220.6l9.5 1.4")

# Relative glyph origins preserve the typesetting of the source figure.
# Unlisted labels use normal font spacing and centered alignment.
TYPESETTING = {
    ('system-integration', '(a) System Integration'): (36, (-161.0, -149.2, -133.0, -121.8, -112.0, -92.2, -74.0, -60.0, -50.2, -34.8, -6.7, 2.3, 14.0, 32.0, 42.2, 58.0, 76.0, 87.2, 103.5, 113.7, 123.2, 141.5)),
    ('core-1', 'Core 1'): (36, (-48.0, -24.0, -6.0, 6.0, 22.0, 30.5)),
    ('core-m', 'Core M'): (36, (-55.5, -31.5, -13.5, -1.0, 14.7, 23.5)),
    ('l1-first', 'L1'): (35.6, (-19.6, 2.2)),
    ('l2-first', 'L2'): (35.6, (-19.8, 1.7)),
    ('l2-last', 'L2'): (35.6, (-19.8, 2.0)),
    ('l1-last', 'L1'): (35.6, (-20.1, 1.7)),
    ('llc', 'LLC'): (35.6, (-33.9, -11.9, 9.9)),
    ('dx100', 'DX100'): (35.6, (-52.7, -26.6, -1.1, 17.2, 35.0)),
    ('mc-1', 'MC 1'): (36, (-39.9, -8.3, 15.4, 22.4)),
    ('mc-n', 'MC N'): (36, (-45.5, -13.5, 10.5, 19.5)),
    ('network-on-chip', 'NOC'): (36, (-37.8, -12.1, 14.1)),
    ('dx100-architecture', '(b) DX100 Architecture'): (35.6, (-172.1, -159.5, -141.2, -129.6, -120.4, -94.2, -68.5, -50.5, -33.0, -15.9, -8.3, 17.9, 30.0, 46.1, 64.1, 74.0, 83.7, 99.5, 115.5, 125.7, 143.5, 155.3)),
    ('register-file', 'RegisterFile'): (36, (-87.4, -63.2, -47.4, -29.4, -19.7, -5.4, 4.3, 19.8, 32.1, 52.1, 62.1, 71.6)),
    ('range-fuser', 'Range Fuser'): (36.4, (-90.5, -66.7, -50.5, -32.5, -14.1, 1.6, 10.7, 30.7, 48.1, 62.3, 78.2)),
    ('alu', 'ALU'): (36.4, (-37.6, -11.0, 10.5)),
    ('controller', 'Controller'): (35.6, (-73.5, -49.5, -32.0, -13.9, -3.8, 8.1, 26.1, 36.3, 45.9, 61.7)),
    ('scratchpad', 'Scratchpad'): (36, (-79.6, -59.6, -43.9, -32.1, -15.6, -6.1, 9.8, 27.6, 45.6, 61.8)),
    ('coherency-agent', 'Coherency'): (32.5, (-70.0, -48.8, -32.1, -15.8, -2.1, 9.2, 23.4, 39.6, 53.8)),
    ('coherency-agent', 'Agent'): (32.5, (-39.8, -16.1, 0.2, 14.4, 30.6)),
    ('stream-access', 'Stream'): (36, (-50.8, -30.8, -20.8, -8.5, 6.4, 22.4)),
    ('stream-access', 'Access'): (36.4, (-51.2, -24.7, -8.8, 7.4, 23.1, 36.5)),
    ('indirect-access', 'Indirect'): (36, (-55.9, -43.9, -25.6, -7.6, 2.1, 13.9, 29.8, 45.8)),
    ('indirect-access', 'Access'): (36, (-51.1, -24.8, -8.9, 7.4, 23.1, 36.6)),
    ('interface', 'Interface (IF)'): (36, (-95.9, -83.9, -65.7, -55.7, -40.4, -27.7, -16.7, -0.2, 16.0, 31.5, 39.8, 52.0, 64.2, 84.2)),
    ('core-if', 'Core IF'): (36, (-55.3, -31.3, -13.0, -1.3, 14.7, 23.2, 35.4)),
    ('cache-if', 'Cache IF'): (36, (-65.8, -42.0, -25.5, -9.5, 8.7, 24.5, 33.2, 45.5)),
    ('memory-if', 'Memory IF'): (36, (-82.1, -50.1, -34.6, -6.6, 11.6, 23.4, 41.6, 49.9, 62.1)),
}

def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})

def group(parent, name):
    return element(parent, "g", id=name)

def rect(parent, bounds, color, outlined=True):
    x,y,right,bottom = bounds
    return element(parent, "rect", x=x, y=y, width=round(right-x,3),
                   height=round(bottom-y,3), fill=PALETTE[color],
                   stroke=PALETTE["ink"] if outlined else "none")

def label(parent, string, x, baseline, size=None):
    setting = TYPESETTING.get((parent.get("id"), string))
    anchor = "middle"
    if setting:
        size, offsets = setting
        x = " ".join(f"{x + offset:.2f}" for offset in offsets)
        anchor = "start"
    element(parent, "text", x=x, y=baseline, text_anchor=anchor,
            font_family=FONTS["serif"], font_size=size or FONTS["normal"]).text=string


def module(parent, spec):
    name,bounds,color,lines=spec
    part=group(parent,name)
    rect(part,bounds,color)
    for line in lines:
        label(part,*line)
    return part

def paths(parent, name, routes, dash=None):
    layer=group(parent,name)
    for route in routes:
        attrs={"stroke_dasharray":dash} if dash else {}
        element(layer,"path",d=route,stroke=PALETTE["ink"],fill="none",**attrs)
    return layer

def draw():
    w,h=LAYOUT["canvas"]
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width=str(w),height=str(h),
                   viewBox=f"0 0 {w} {h}",attrib={"stroke-width":str(LAYOUT["stroke"]),
                   "stroke-linejoin":"round"})
    rect(svg,(0,0,w,h),"paper",False)
    sys=group(svg,"system-integration")
    rect(sys,LAYOUT["system"],"panel")
    paths(sys,"system-links",SYSTEM_WIRES)
    for part in SYSTEM:
        module(sys,part)
    for index,y in enumerate([72.6,387.5]):
        dots=group(sys,["core-ellipsis","mc-ellipsis"][index])
        for x in [200.1,212,223.9]:
            element(dots,"circle",cx=x+(1.5 if index==0 else 0),cy=y,r=2.8)
    noc=group(sys,"network-on-chip")
    element(noc,"path",d=CLOUD,fill=PALETTE["noc"],stroke=PALETTE["ink"])
    paths(noc,"cloud-seams",[SEAMS])
    label(noc,"NOC",205.5,227)
    label(sys,"(a) System Integration",207.2,LAYOUT["caption_baseline"])
    zoom=paths(svg,"magnification-guides",["M384.5 260L424.8 21","M384.5 312.4L424.8 419.1"],"9 6")
    zoom.set("stroke-width","2.2")
    arch=group(svg,"dx100-architecture")
    rect(arch,LAYOUT["architecture"],"panel")
    paths(arch,"unit-links",UNIT_WIRES)
    paths(arch,"dashed-unit-links",DASHED_WIRES,"5.2 2")
    for part in UNITS:
        module(arch,part)
    interface=module(arch,INTERFACE)
    for part in PORTS:
        module(interface,part)
    label(arch,"(b) DX100 Architecture",695.7,LAYOUT["caption_baseline"])
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"),encoding="utf-8",
                              xml_declaration=True)

if __name__=="__main__":
    draw()
