"""Editable vector reconstruction of the TeLLMe KV260 floorplan figure.

All coordinates use the cropped paper figure's pixel coordinate system. The
placement field is a deterministic procedural illustration of its visible zones.
"""

from pathlib import Path
import math
import random
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#FFFFFF",
    "ink": "#000000",
    "tlmm": "#FFFF00",
    "rpa": "#00FFFF",
    "da": "#FF00FF",
    "norm": "#0000FF",
    "routing": "#268D96",
    "leader": "#747474",
    "region0": "#C8F00F",
    "region1": "#6C57BF",
    "region2": "#F00F8E",
    "region3": "#60A038",
    "pcb": "#3B8166",
    "pcb_light": "#518A74",
    "pcb_dark": "#396E56",
    "ic": "#2E2E2E",
    "fan": "#323232",
    "slot": "#0E0E0E",
    "metal": "#CBCDC8",
    "fastener": "#939081",
    "screen": "#001E00",
}
FONTS = {
    "serif": "Nimbus Roman",
    "sans": "Liberation Sans",
    "legend": "DejaVu Sans",
}
LAYOUT = {
    "size": (1046, 616),
    "board": (48, 178, 211, 196),
    "die": (291, 153, 704, 443),
    "fabric_left": 302,
    "fabric_right": 995,
    "upper": (171, 295),
    "lower": (367, 576),
    "region_pitch": 175,
    "legend_left": 54,
}
MODULES = [
    ("tlmm", "TLMM-FUSE & WBMU"),
    ("rpa", "RPA Unit (Prefill)"),
    ("da", "DA Unit (Decoding)"),
    ("norm", "RMSNorm-MAX"),
]


def el(parent, tag, **attrs):
    def val(v):
        return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)

    return ET.SubElement(
        parent,
        tag,
        {k.replace("_", "-"): val(PALETTE.get(v, v)) for k, v in attrs.items()},
    )


def group(parent, name, **attrs):
    return el(parent, "g", id=name, **attrs)


def rect(g, x, y, w, h, fill, **attrs):
    return el(g, "rect", x=x, y=y, width=w, height=h, fill=fill, **attrs)


def circ(g, x, y, r, fill, **attrs):
    return el(g, "circle", cx=x, cy=y, r=r, fill=fill, **attrs)


def line(g, x, y, xx, yy, color, width=1, **attrs):
    return el(
        g, "line", x1=x, y1=y, x2=xx, y2=yy, stroke=color, stroke_width=width, **attrs
    )


def label(g, x, y, s, face, size, weight=400, **attrs):
    el(
        g,
        "text",
        x=x,
        y=y,
        font_family=FONTS[face],
        font_size=size,
        font_weight=weight,
        **attrs,
    ).text = s


def gradient(defs, name, stops):
    g = el(defs, "linearGradient", id=name, x2="100%", y2="65%")
    for offset, color in stops:
        el(g, "stop", offset=offset, stop_color=color)


# Horizontal origins and baselines in the cropped paper coordinate system.
# The SVG keeps each line as one editable text object.
TEXT_ORIGINS = {
    'latency is 9 ms, with negligible accuracy loss, as shown in Table 2.': ("21.16 30.99 48.01 59.78 76.43 96.62 112.56 131.75 141.1 151.19 165.72 175.07 192.39 201.74 231.16 245.69 253.88 263.23 291.06 301.15 312.92 332.96 342.31 362.5 379.15 397.77 407.61 417.7 436.32 446.42 464.78 474.61 491.26 500.61 517.64 533.58 549.52 569.3 583.16 600.18 616.12 635.3 644.65 654.49 673.26 687.78 702.31 710.51 719.86 736.88 751.4 760.75 775.28 795.32 813.83 841.66 861.84 871.16 881.25 901.44 910.79 931.2 948.22 966.59 976.42 993.07 1002.42 1019.74", 46.4),
    'This latency is considered in our end-to-end performance results.': ("20.04 42.34 62.44 72.57 87.14 96.48 106.34 123.41 135.22 151.92 172.17 188.16 207.4 216.74 226.86 241.43 250.77 266.76 285.59 305.84 320.41 330.54 349.44 366.14 379.74 396.7 415.61 424.95 435.07 455.32 464.66 483.49 503.33 517.22 526.56 543.26 563.51 582.42 595.05 606.85 625.68 638.31 655.01 675.26 694.16 703.5 723.15 739.85 753.75 765.33 784.16 798.06 827.57 844.65 864.9 880.89 897.59 906.93 920.53 937.23 951.8 971.63 981.5 993.3 1007.87", 92.06),
    'DA Unit (Decoding)': ("82.55 97.64 111.23 115.33 130.45 143.08 148.92 156.73 161.2 167.59 183.01 195.13 207.1 219.6 232.38 238.22 250.84 262.18", 550.05),
    'RMSNorm-MAX': ("84.08 97.92 115.77 128.83 144.62 157.14 165.2 184.56 192.02 209.95 223.69", 577.07),
    'RPA Unit (Prefill)': ("83.41 97.23 109.38 123.01 127.3 142.48 155.1 160.95 168.69 173.2 179.59 192.63 200.46 212.58 219.89 225.67 232.16 238.66", 522.14),
    'AMD Kria KV 260': ("82.0 93.57 108.83 122.06 126.01 137.57 144.46 149.46 159.77 163.64 175.01 186.53 190.64 200.52 210.4", 402.33),
    'TLMM-FUSE & WBMU': ("82.0 93.01 104.17 122.07 139.99 147.44 159.15 174.33 187.37 199.86 203.92 218.68 223.11 243.6 257.04 274.94", 492.96),
}


def paper_label(parent, text, face, size, sx, dx=0, dy=0, weight=400):
    origins, baseline = TEXT_ORIGINS[text]
    positions = " ".join(f"{(float(x)+dx)/sx:.2f}" for x in origins.split())
    label(parent, positions, baseline+dy, text, face, size, weight,
          transform=f"scale({sx} 1)")


def paragraph(root):
    g = group(root, "latency-context")
    for text in list(TEXT_ORIGINS)[:2]:
        paper_label(g, text, "serif", 35.36, 1.04, 0.44, -0.24)


def board(root, defs):
    x, y, w, h = LAYOUT["board"]
    g = group(root, "kria-kv260", transform=f"translate({x} {y})")
    gradient(
        defs,
        "soldermask",
        [(0, "pcb_dark"), (0.44, "pcb"), (0.7, "pcb_light"), (1, "pcb_dark")],
    )
    gradient(
        defs,
        "aluminium",
        [(0, "#898E8D"), (0.2, "metal"), (0.76, "#AAAEAA"), (1, "#818681")],
    )
    gradient(
        defs,
        "cooler",
        [(0, "#565650"), (0.25, "#363532"), (0.75, "#282828"), (1, "#4B4A48")],
    )
    for d, opacity in [(7, 0.06), (5, 0.09), (3, 0.15)]:
        rect(g, d * 0.65, d, w + 2, h + 2, "ink", rx=8, opacity=opacity)
    rect(g, 0, 0, w, h, "url(#soldermask)", rx=5.5)
    rng = random.Random(260)
    tracks = group(g, "copper-and-silkscreen")
    for _ in range(250):
        xx = rng.uniform(3, w - 20)
        yy = rng.uniform(12, h - 14)
        dx = rng.uniform(0, 9)
        dy = rng.uniform(1, 6)
        length = rng.uniform(2, 10)
        el(
            tracks,
            "path",
            d=f"M{xx:.2f} {yy:.2f}h{dx:.2f}l{dy:.2f} {dy:.2f}v{length:.2f}",
            stroke=rng.choice(["#95AD98", "#216B53"]),
            stroke_width=0.5,
            fill="none",
            opacity=0.43,
        )
    chips = group(g, "surface-mount-components")
    for _ in range(580):
        xx = rng.uniform(4, w - 6)
        yy = rng.uniform(14, h - 5)
        width = rng.choice([1, 1.4, 2, 2.8, 3.2])
        height = rng.uniform(0.6, 1.9)
        rect(
            chips,
            xx,
            yy,
            width,
            height,
            rng.choice(["#799785", "#A1AB99", "#416A57", "#3D5449"]),
            rx=0.22,
        )
        rect(chips, xx, yy, 0.55, height, "metal", opacity=0.6)
    for xx, yy, ww, hh in [
        (50, 47, 24, 22),
        (121, 40, 14, 13),
        (165, 42, 13, 12),
        (48, 71, 4, 16),
        (94, 23, 9, 7),
        (65, 128, 7, 10),
        (56, 127, 12, 11),
        (46, 151, 4, 18),
        (32, 184, 27, 12),
        (63, 176, 29, 12),
        (113, 169, 17, 16),
        (143, 168, 8, 25),
        (9, 109, 4, 10),
        (27, 121, 8, 9),
        (75, 13, 9, 6),
        (30, 32, 11, 4),
    ]:
        rect(chips, xx - 0.9, yy - 0.8, ww + 1.8, hh + 1.6, "fastener", opacity=0.6)
        rect(chips, xx, yy, ww, hh, "ic", rx=0.65)
    for xx, yy in [
        (83, 43),
        (80, 60),
        (9, 79),
        (31, 45),
        (11, 133),
        (78, 166),
        (119, 30),
    ]:
        circ(chips, xx, yy, 2.4, "#A2A497")
        circ(chips, xx, yy, 1.0, "#514F49")
    rect(chips, 28, 42, 10, 12, "#D5D9CE", rx=1)
    for xx in [30, 34]:
        rect(chips, xx, 44, 2.2, 7, "#666866")
    for xx, yy in [
        (12, 29),
        (54, 88),
        (95, 185),
        (17, 140),
        (45, 141),
        (66, 157),
        (59, 55),
        (78, 33),
    ]:
        for k in range(5):
            rect(chips, xx, yy + 2.6 * k, 3 + k % 2, 0.65, "#B6C7B4", opacity=0.8)
    ports = group(g, "edge-connectors")
    for i, (xx, yy, ww, hh) in enumerate(
        [
            (18, -5, 12, 21),
            (40, -6, 22, 21),
            (77, -4, 17, 20),
            (106, -7, 18, 28),
            (137, -7, 18, 28),
            (166, -7, 24, 35),
            (155, 169, 22, 25),
        ]
    ):
        rect(ports, xx + 1, yy + 2, ww, hh, "#4C5D53", rx=1.5)
        rect(ports, xx, yy, ww, hh, "ic" if i == 0 else "url(#aluminium)", rx=1.6)
        if i == 0:
            rect(ports, xx + 2, yy + 1, 8, 12, "#383838", rx=1.8)
            el(ports, "path", d=f"M{xx + 2} {yy + 8}l4 8 4-8", fill="#1F211F")
        if i in (5, 6):
            for j in range(5):
                rect(ports, xx + 2 + j * 4, yy + hh - 2, 1, 4, "#747975")
        if 0 < i < 5:
            for t in (0.13, 0.66):
                rect(ports, xx + ww * t, yy + 1, 2, 5, "#767A76")
            if i < 3:
                rect(ports, xx + 4, yy + hh - 3, ww - 8, 2, "#585C58")
    for xx, yy in [(8, 9), (203, 9), (8, 187), (203, 187)]:
        circ(g, xx, yy, 5.8, "fastener")
        circ(g, xx, yy, 4.4, "#F9F8EF")
    cooler = group(g, "fan-and-heatsink")
    rect(cooler, 77, 56, 133, 105, "#555350", rx=5)
    for xx in [82, 205]:
        for yy in [62, 152]:
            circ(cooler, xx, yy, 5, "fastener")
            circ(cooler, xx, yy, 2.7, "#BDAF8F")
            circ(cooler, xx, yy, 1.4, "#625D55")
    rect(cooler, 92, 57, 104, 105, "url(#cooler)", rx=3)
    for i in range(14):
        yy = 63 + i * 6.6
        span = max(5, 47 - math.sqrt(max(0, 39**2 - (yy - 109) ** 2)))
        for xx in [95, 191 - span]:
            rect(cooler, xx, yy, span, 3.1, "slot", rx=1.4)
    cx, cy = 143.5, 109
    for radius, color in [
        (36, "#242424"),
        (33, "#090909"),
        (31, "#44423F"),
        (29.6, "#161616"),
    ]:
        circ(cooler, cx, cy, radius, color)
    for i in range(9):
        el(
            cooler,
            "path",
            d="M 139 94 Q 143 85 139 78 Q 151 77 154 82 Q 149 86 149 96 Z",
            fill="#2D2D2D",
            transform=f"rotate({40 * i} {cx} {cy})",
        )
    for r in [23.5, 18.2]:
        circ(cooler, cx, cy, r, "none", stroke="#454441", stroke_width=1.2)
    circ(cooler, cx, cy, 15, "fan")
    el(
        cooler,
        "path",
        d="M138 104h11v11l-3.7-3.7v-3.8h-3.8z M138 108.8l3 3h3.7l-3.3 3.4H138z",
        fill="#EEEDEB",
    )


# Each cross section lists the right edge of a placement domain and its
# mixture of resource owners. Repeating a letter increases its share of sites.
OWNERS = dict(Y="tlmm", C="rpa", M="da", B="norm", T="routing", K="screen")
BANDS = [
    (171, 186, [(548,"M"),(632,"MMMMMMMMMT"),(667,"TTMY"),(931,"Y"),(995,"T")]),
    (186, 212, [(462,"M"),(630,"MMMMMMMMMMMY"),(662,"MMTY"),(963,"Y"),(995,"TTTY")]),
    (212, 230, [(368,"M"),(391,"MMYY"),(480,"MMMMMCY"),(526,"MMYYT"),(623,"MMMMTCY"),(658,"MMY"),(995,"Y")]),
    (230, 245, [(377,"M"),(391,"MMY"),(620,"YYYYCCY"),(675,"MMYCY"),(995,"YYYYYYYYTY")]),
    (245, 257, [(380,"MMMYY"),(642,"CCCCCCYYY"),(678,"YYYMM"),(995,"YYYYYYYYTY")]),
    (257, 269, [(336,"MMY"),(387,"CCYYM"),(636,"CCCCCCCYY"),(672,"CYMY"),(995,"YYYYYYYYYT")]),
    (269, 285, [(340,"M"),(378,"C"),(423,"CCYYMT"),(620,"CCCCCCCYYT"),(675,"CCYCM"),(995,"YYYYYYYYYT")]),
    (285, 295.5, [(328,"M"),(628,"CCCCCCCCCTY"),(685,"CCMCY"),(760,"YYYYYC"),(942,"YYBYT"),(995,"YYYYB")]),
    (367, 392, [(345,"CCCCCCCCM"),(411,"C"),(578,"CCCCCCYCY"),(622,"C"),(680,"CCMCCMY"),(722,"YYYYC"),(816,"YYBCBT"),(911,"BBYYBT"),(995,"BBBBYBT")]),
    (392, 418, [(329,"CCMM"),(366,"C"),(419,"CCCCY"),(581,"CCCYYYC"),(623,"CCCY"),(678,"CCYCM"),(721,"YYYMY"),(820,"YYCTYC"),(905,"YBBCYT"),(947,"BBBBY"),(995,"B")]),
    (418, 454, [(359,"C"),(404,"CCCCYYY"),(623,"YYYYYYCCCT"),(680,"YYYYYYYC"),(727,"Y"),(786,"YYYYC"),(862,"YCCYYB"),(929,"BBYBT"),(995,"B")]),
    (454, 484, [(352,"C"),(396,"YYCCYT"),(568,"YYYYYCCYT"),(624,"YYYYYYC"),(727,"Y"),(796,"YYYYCC"),(868,"CYYMTC"),(933,"BBBTM"),(995,"B")]),
    (484, 503, [(345,"C"),(403,"YYCYC"),(622,"YYYYYYCC"),(652,"YYYYC"),(756,"YYYYYYYC"),(807,"YYYYMY"),(858,"CCMTCB"),(937,"BBBTBM"),(995,"B")]),
    (503, 534, [(374,"C"),(460,"CCYCYY"),(648,"YYYYCCC"),(758,"YYYYYYC"),(810,"YYBCY"),(920,"BBBBBTC"),(995,"BBBBBBBC")]),
    (534, 552, [(399,"C"),(495,"CCCCYY"),(639,"YYYYYYC"),(747,"Y"),(794,"YYYC"),(820,"MMYY"),(882,"MMMMMMB"),(953,"BBBMMBC"),(995,"BBMMB")]),
    (552, 576, [(410,"C"),(488,"CCCCCCY"),(530,"CCYYC"),(642,"YYYYYYYC"),(760,"Y"),(800,"YYYYM"),(861,"MMMMYMC"),(887,"MBBYY"),(995,"BBBBBBBBM")]),
]

# Pitch is a geometric property of the placement view. A resource may span
# several adjacent sites within a row. The clock region owns a common origin.
def placement(g, band, rng):
    top, bottom, domains = band
    left = LAYOUT["fabric_left"]
    pitch = 3.50
    x = left
    for edge,owners in domains:
        substrate = OWNERS[max(dict.fromkeys(owners), key=owners.count)]
        rect(g,x,top,edge-x,bottom-top,substrate)
        x=edge
    y = top
    while y < bottom:
        height = min(rng.choice([2.46, 2.95, 3.44]), bottom-y)
        x = left
        for boundary, owners in domains:
            end = boundary
            if end < LAYOUT["fabric_right"]:
                end += pitch*rng.choice([-3,-2,-1,0,0,1,2,3])
            if end <= x:
                continue
            base = OWNERS[max(dict.fromkeys(owners), key=owners.count)]
            rect(g,x,y,end-x,height+.22,base)
            if len(set(owners))>1:
                while x<end:
                    width=min(end-x,pitch*rng.choice([1,1,1,2,2,2,3,3,4,5]))
                    color=OWNERS[rng.choice(owners)]
                    if color!=base:
                        rect(g,x,y,width,height,color)
                    x+=width
            x=end
        y+=height

# Long horizontal gaps between columns of placed logic.
ROUTES = [
    (180, 4, [(302, 403), (420, 516), (533, 538), (635, 663), (898, 995)]),
    (196.25, 3.45, [(302, 389), (399, 403), (413, 425), (448, 509), (635, 663), (936, 995)]),
    (212, 4, [(302, 431), (442, 516), (526, 575), (600, 663), (957, 995)]),
    (229, 4, [(302, 380), (402, 489), (509, 571), (625, 995)]),
    (241, 3, [(302, 358), (399, 460), (578, 590), (651, 664), (884, 955)]),
    (264, 4, [(302, 379), (428, 467), (519, 575), (620, 647), (789, 808), (826, 839), (891, 940)]),
    (281, 4, [(302, 647), (651, 663), (768, 839), (856, 940)]),
    (375, 3, [(340, 358), (390, 403), (694, 793), (826, 911), (922, 968)]),
    (389, 4, [(302, 374), (550, 592), (625, 667), (826, 839), (957, 995)]),
    (401, 3, [(312, 364), (399, 445), (659, 677), (723, 736), (761, 807), (877, 901)]),
    (
        417,
        4,
        [
            (302, 315),
            (326, 344),
            (361, 389),
            (399, 431),
            (455, 475),
            (614, 670),
            (737, 752),
            (768, 780),
            (804, 866),
            (898, 911),
            (936, 982),
        ],
    ),
    (434, 3.5, [(302, 502), (533, 575), (600, 684), (797, 838), (905, 947)]),
    (451, 2.8, [(302, 487), (499, 618), (651, 677), (943, 968), (978, 995)]),
    (482, 4, [(302, 995)]),
    (502, 3, [(302, 345), (430, 471), (526, 625), (712, 749), (857, 995)]),
    (515, 5, [(302, 640), (651, 752), (773, 995)]),
    (534, 3, [(302, 389), (406, 474), (533, 618), (651, 751), (943, 995)]),
    (546, 2.7, [(302, 316), (533, 561), (578, 647), (651, 691), (768, 793)]),
]


# Dedicated horizontal site rows have a different background from the
# neighboring fabric. Each tuple gives the end of a contiguous color field.
CHANNELS = {
    180:[(626,"da"),(647,"tlmm"),(663,"routing"),(995,"tlmm")],
    196:[(636,"da"),(995,"tlmm")],
    212:[(619,"da"),(662,"tlmm"),(995,"tlmm")],
    241:[(400,"da"),(582,"tlmm"),(619,"da"),(995,"tlmm")],
    264:[(399,"da"),(630,"tlmm"),(652,"da"),(995,"tlmm")],
    281:[(995,"tlmm")],
    389:[(373,"da"),(540,"rpa"),(586,"routing"),(619,"rpa"),(681,"routing"),
         (706,"tlmm"),(826,"rpa"),(995,"routing")],
    417:[(643,"rpa"),(697,"da"),(825,"tlmm"),(995,"norm")],
    434:[(500,"rpa"),(795,"tlmm"),(995,"norm")],
    451:[(619,"rpa"),(941,"tlmm"),(995,"norm")],
    502:[(623,"rpa"),(649,"routing"),(710,"tlmm"),(805,"routing"),(995,"norm")],
    515:[(650,"#4C0C6E"),(915,"#00001B"),(995,"#545454")],
    534:[(390,"rpa"),(468,"tlmm"),(590,"rpa"),(638,"tlmm"),(769,"rpa"),
         (844,"da"),(943,"norm"),(995,"da")],
    546:[(645,"rpa"),(782,"tlmm"),(995,"da")],
}

def draw_channels(buses, rng):
    for y,h,runs in ROUTES:
        if y in (229,482):
            continue
        if y in CHANNELS:
            x=302
            for end,color in CHANNELS[y]:
                rect(buses,x,y,end-x,h,color)
                x=end
        rail_color={281:"#001E1B",434:"#000E1B",534:"#23040A",515:"#000004"}.get(y,"screen")
        for x,end in runs:
            rect(buses,x,y+.13,end-x,h-.2,rail_color)
    # The shadow over the DSP row is translucent and crosses module borders.
    for y in (212,241,264,467):
        rect(buses,302,y,693,1.75,"ink",opacity=.48)

    # A three-tone configuration bus carries a single continuous highlight.
    for y,h,left,right,color in [
        (229.2,2.2,302,477,"#B0149B"),(229.2,2.2,477,652,"#8ED180"),
        (229.2,2.2,652,825,"#0E4359"),(229.2,2.2,825,995,"#740E0E"),
        (231.3,1.9,302,477,"#190333"),(231.3,1.9,477,652,"#1A1934"),
        (231.3,1.9,652,995,"#16161B"),
        (482.25,1.5,302,995,"#030A0A"),(483.75,1.0,302,956,"#175455"),
        (484.75,2.6,302,956,"#34B4B6"),(487.35,1.1,302,956,"#297E88"),
        (488.45,1.55,302,956,"#2E543C"),(484.6,5.7,956,995,"da"),
        (513.9,1.5,302,650,"#53437C"),(515,1.15,650,995,"#090414"),
        (517.85,1,916,995,"#0C0C0C")]:
        rect(buses,left,y,right-left,h,color)
    for y, intervals,color in [
        (230,[(378,393),(451,462),(585,604),(626,636)],"#212029"),
        (390,[(309,335),(358,375)],"da"),
        (467,[(731,745),(778,808),(837,896),(918,951)],"da"),
        (485,[(315,344),(831,847)],"#22030A"),
        (503,[(310,322),(388,445),(708,720),(736,751),(943,995)],"#30050E")]:
        for left,right in intervals:
            rect(buses,left,y,right-left,2.4,color)
    for y in (295,366,575):
        rect(buses,302,y,693,1.0,"screen",opacity=.55)



def floorplan(root):
    g = group(root, "device-floorplan")
    rect(g, *LAYOUT["die"], "ink")
    rng = random.Random(209)
    fabric = group(g, "placed-logic")
    for band in BANDS:
        placement(group(fabric, f"placement-y{band[0]}"), band, rng)
    buses = group(g, "routing-channels")
    draw_channels(buses,rng)
    for y in [294, 363, 365, 367]:
        for _ in range(110):
            x = rng.randrange(302, 990)
            rect(
                buses,
                x,
                y + rng.random(),
                min(995 - x, rng.uniform(1, 6)),
                rng.uniform(0.6, 2),
                "#56452C",
                opacity=0.5,
            )
    regions = group(g, "clock-regions")
    for i in range(4):
        x = 300 + i * LAYOUT["region_pitch"]
        tint = f"region{i}"
        rect(regions, x + 11, 305, 75, 5.6, tint)
        rect(regions, x + 92, 305, min(82, 995 - x - 92), 5.6, tint)
        line(regions, x + 89, 295, x + 89, 366, "#0D1033", 2)
        label(
            regions,
            0,
            0,
            f"X1Y{i}",
            "sans",
            17,
            700,
            fill=tint if i < 2 else ["#6557BA", "#1281A6"][i - 2],
            transform=f"translate({x - 0.5} 294) rotate(90) scale(1.17 1)",
        )
        for yy, c in [(334.8, "#574021"), (363, "#363244"), (365, "#7D6420")]:
            line(
                regions,
                x + 7,
                yy,
                min(994, x + 173),
                yy,
                c,
                0.8,
                stroke_dasharray="1.6 1.3",
            )
    for x, c in [
        (293, "#808080"),
        (296, "#30304B"),
        (475, "#C3C113"),
        (647, "#01FFFE"),
        (650, "#C3C113"),
        (822, "#D0B735"),
        (825, "#EE168E"),
    ]:
        for top, bottom in [(153, 171), (295, 367), (576, 596)]:
            line(g, x + 0.5, top, x + 0.5, bottom, c)
    # Partial legend backing visible along the left edge of the inset.
    rect(g,291,467.4,12,37.6,"paper",opacity=.55)


def apparatus(root):
    guides=group(root,"magnification-guides")
    for seg in [(241.06,230.75,279.41,162.41),(236.11,339.53,283.43,588.88)]:
        line(guides,*seg,"leader",4.659,stroke_dasharray="13.978 4.659")
    paper_label(root,"AMD Kria KV 260","legend",16.38,.941,-.11,-.31,700)
    legend=group(root,"module-legend")
    for (color,name), x,y,w,h in zip(MODULES,
            [54.88,54.88,54.88,55.08],[478.02,507.30,535.38,563.31],
            [17.63]*4,[13.69,13.69,13.50,13.50]):
        rect(legend,x,y,w,h,color,stroke="ink",stroke_width=2.33)
        paper_label(legend,name,"legend",19.51,.940,-.11,-.06,700)


def main():
    w, h = LAYOUT["size"]
    root = ET.Element(
        "svg",
        {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(w),
            "height": str(h),
            "viewBox": f"0 0 {w} {h}",
        },
    )
    defs = el(root, "defs")
    rect(root, 0, 0, w, h, "paper")
    paragraph(root)
    board(root, defs)
    apparatus(root)
    floorplan(root)
    ET.indent(root)
    ET.ElementTree(root).write(
        Path(__file__).with_name("replica.svg"), encoding="utf-8", xml_declaration=True
    )


if __name__ == "__main__":
    main()
