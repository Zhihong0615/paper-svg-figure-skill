"""Editable schematic of the TAPAS architecture, ASPLOS 2025, Fig. 18."""
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = dict(white="#ffffff", black="#000000", banner="#f2da95", tile="#ffbf00",
               allocator = "#f9e807", frontend="#f2f4d8", endpoint="#dbeff2",
               balancer = "#c1edfb", aisle="#e8f2d4", row="#badb7e",
               saas = "#b6dfa8", iaas="#baac8c", config="#549e38",
               config_edge = "#1d3f11", route="#bf0000", profile="#d3cab6")
FONTS = {"normal": "Lato", "bold": "DejaVu Sans"}
LAYOUT = {"canvas": (1041, 686), "profiles": (76.55, 21.08, 942.42, 129.07),
          "rows": ((521.7, 261.3, 225.4, 361.5), (762.3, 260.2, 225.4, 361.6)),
          "frontend": (216.38, 404.71, 213.07, 222.29),
          "allocator": (250.18, 261.3, 149.56, 105.51)}
# Each entry pairs a tile rectangle with a main label and its subscript origins.
PROFILE_TILES = [
    # (x, y, width, height), (main, main_x), (subscript, sub_x)
    ((390.52, 61.54, 92.19, 37.90), ("T", 413.83), ("GPU", 426.36)),
    ((390.52, 105.59, 92.19, 38.93), ("T", 413.23), ("inlet", 426.55)),
    ((489.88, 61.54, 98.34, 37.90), ("T", 505.62), ("outside", 516.51)),
    ((489.88, 106.62, 98.34, 36.88), ("Load", 501.09), ("DC", 554.36)),
    ((595.39, 61.54, 122.92, 38.93), ("Power", 604.68), ("GPU", 674.98)),
    ((595.39, 106.62, 121.90, 36.88), ("Load", 613.16), ("GPU", 666.42)),
    ((725.49, 61.54, 140.34, 38.93), ("Power", 736.57), ("Server", 806.87)),
    ((725.49, 106.62, 140.34, 36.88), ("Power", 744.06), ("Row", 814.36)),
    ((875.05, 61.54, 135.22, 38.93), ("Airflow", 884.26), ("Aisle", 964.39)),
    ((875.05, 106.62, 135.22, 37.90), ("Airflow", 885.90), ("Serv", 966.03)),
]



def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v)
                         for k, v in attrs.items() if v is not None})


def group(parent, name):
    return node(parent, "g", id=name)


def color(name):
    return PALETTE.get(name, name)


def rect(g, x, y, w, h, fill, edge="black", sw=1.4, dash=None):
    return node(g, "rect", x=x, y=y, width=w, height=h, fill=color(fill),
                stroke = color(edge), stroke_width=sw, stroke_dasharray=dash,
                stroke_linejoin = "round")


def path(g, d, edge="black", sw=1.4, fill="none", dash=None):
    return node(g, "path", d=d, fill=color(fill), stroke=color(edge),
                stroke_width = sw, stroke_dasharray=dash, stroke_linejoin="round",
                stroke_linecap = "round")


# Character advances in em units keep the original diagram's compact typesetting.
ADVANCES = {'bold': {'A': 0.606,
          'B': 0.561,
          'C': 0.529,
          'I': 0.267,
          'L': 0.423,
          'M': 0.874,
          'P': 0.532,
          'V': 0.591,
          'a': 0.494,
          'c': 0.418,
          'd': 0.537,
          'e': 0.503,
          'f': 0.316,
          'g': 0.474,
          'i': 0.246,
          'l': 0.246,
          'n': 0.537,
          'o': 0.538,
          'r': 0.355,
          's': 0.388,
          't': 0.337,
          'u': 0.537,
          'ﬁ': 0.554},
 'italic': {'I': 0.252, 'd': 0.514, 'e': 0.478, 'l': 0.229},
 'normal': {' ': 0.226,
            '-': 0.31,
            '.': 0.23,
            '/': 0.386,
            '1': 0.507,
            '2': 0.507,
            '3': 0.507,
            'A': 0.579,
            'B': 0.544,
            'C': 0.533,
            'D': 0.615,
            'E': 0.488,
            'F': 0.459,
            'G': 0.631,
            'I': 0.252,
            'L': 0.42,
            'M': 0.855,
            'N': 0.646,
            'O': 0.662,
            'P': 0.517,
            'R': 0.522,
            'S': 0.459,
            'T': 0.487,
            'U': 0.642,
            'V': 0.567,
            'a': 0.479,
            'b': 0.525,
            'c': 0.423,
            'd': 0.525,
            'e': 0.498,
            'f': 0.282,
            'g': 0.471,
            'i': 0.229,
            'k': 0.455,
            'l': 0.229,
            'm': 0.799,
            'n': 0.525,
            'o': 0.527,
            'p': 0.525,
            'q': 0.525,
            'r': 0.349,
            's': 0.391,
            't': 0.335,
            'u': 0.525,
            'v': 0.4475,
            'w': 0.715,
            'y': 0.442,
            '…': 0.69,
            'ﬁ': 0.529,
            'ﬂ': 0.529,
            'ﬄ': 0.808}}


KERNING = {
    "normal": {"re": -.013, "ro": -.016, "nt": -.009, "te": -.011,
               "S-": .017, "st": -.011, "ta": -.013, "nf": -.006,
               "ra": -.021, "at": -.009, "to": -.010, "ay": -.019,
               "et": -.005, "Po": -.020, "we": -.009, "rv": .009,
               "Te": -.089, "n-": .006},
    "bold": {"nf": -.005, "ra": -.022, "at": -.010, "ca": -.006, "ro": -.012},
}


def label(g, x, baseline, s, em, weight="normal", style="normal"):
    """Position a text run using measured advances in the selected display face."""
    advances = ADVANCES[style if style != "normal" else weight]
    kx, ky, dx, dy = (.75, .858, -.2, .3) if weight == "bold" else (.85, .9, .2, 0)
    locations = []
    cursor = 0
    for index, c in enumerate(s):
        locations.append(f"{cursor/kx:.3f}")
        pair = s[index:index+2]
        cursor += (advances.get(c, 0.5) + KERNING[weight].get(pair, 0)) * em
    t = node(g, "text", transform=f"translate({x+dx} {baseline+dy}) scale({kx} {ky})",
             x = " ".join(locations), y=0, font_family=FONTS[weight], font_size=em,
             font_weight = weight, font_style=style)
    t.text = s
    return t


def database(g, x, y, w=30, h=36):
    p = node(g, "g", transform=f"translate({x} {y}) scale({w/30} {h/36})")
    path(p, "M0 4.2 C0 -1.4 30 -1.4 30 4.2 V31.8 C30 37.4 0 37.4 0 31.8 Z")
    for y0 in (4.2, 13.3, 22.4):
        path(p, f"M0 {y0} c0 5.6 30 5.6 30 0")
    for indicator_y in (8.7, 17.9, 27.0):
        node(p, "circle", cx=26.8, cy=indicator_y, r=.65)


def parcel(g, x, y, opened=False):
    p = node(g, "g", transform=f"translate({x} {y})")
    if opened:
        d = ("M0.7 7.2 11.9 0.6 17.5 5.3 23.1 0.6 34.4 7.2 29.5 12 34.4 17 29.8 20 29.8 26 17.5 33.5 "
             "5.2 26 5.2 20 0.7 17 5.6 12 Z M5.6 12 17.5 5.3 29.5 12 17.5 19.5 Z M5.2 20 11.9 24 "
             "17.5 19.5 23.1 24 29.8 20 M17.5 19.5 V33.5 M20 27 l4 -2 v2 l-4 2 Z")
    else:
        d = ("M0 8 13.5 0 27 8 27 23 13.5 31 0 23 Z M0 8 13.5 16 27 8 "
             "M13.5 16 V31 M16 18 l4 -2 v2 l-4 2 Z M5 5 18 13")
    path(p, d, sw=.9)


def arrow(g, points, edge, sw, head, halfwidth, dash=None):
    """Polyline with an oriented triangular tip, sized in canvas units."""
    x, y = points[-1]
    dx, dy = x - points[-2][0], y - points[-2][1]
    length = hypot(dx, dy)
    dx, dy = dx/length, dy/length
    a, b = x-head*dx, y-head*dy
    path(g, "M"+" L".join(f"{i} {j}" for i, j in [*points[:-1], (a, b)]),
         edge, sw, dash=dash)
    path(g, f"M{x} {y} L{a-dy*halfwidth} {b+dx*halfwidth} "
            f"L{a+dy*halfwidth} {b-dx*halfwidth} Z", "none", 0, edge)


def profiles(root):
    g = group(root, "profiles")
    rect(g, *LAYOUT["profiles"], "banner", "banner", 2.05, "23.23 30.97")
    database(g, 471, 32.8, 21, 24)
    label(g, 500.82, 53.86, "Profiles", 29.707, "bold")
    rect(g, 85.26, 61.54, 164.92, 81.95, "tile")
    rect(g, 257.35, 61.54, 126, 82.97, "tile")
    label(g, 153.5, 94.83, "LLM", 27.658)
    label(g, 96.6, 127.61, "Temp/Power", 27.658)
    label(g, 266.92, 91.76, "DC layout", 27.658)
    path(g, "M116 73.7 V98.4 H140.7", sw=2.4)
    for x, y in [(121.17, 93.63), (122.75, 88.5), (128.28, 89.29), (128.28, 83.76), (133.41, 82.18), (138.94, 82.18), (138.94, 76.26)]:
        node(g, "circle", cx=x, cy=y, r=1.6)
    for x in (267.08, 290.64, 315.23, 338.79, 363.37):
        for offset in (0, 8.2):
            w = 4.1 if x == 315.23 and offset == 0 else 5.12
            rect(g, x+offset, 100.98, w, 33.8, "none", sw=1.7)
    for bounds, (name, x), (subscript, sub_x) in PROFILE_TILES:
        rect(g, *bounds, "tile")
        baseline = 89.71 if bounds[1] < 100 else 133.76
        label(g, x, baseline, name, 27.658)
        label(g, sub_x, baseline + 6.15, subscript, 18.439)


def cluster(root):
    g = group(root, "datacenter")
    for x, y, h in [(535.98, 187.54, 416.92), (524.71, 200.86, 417.95), (513.44, 213.15, 417.95)]:
        rect(g, x, y, 483.5, h, "aisle", dash="15.49 20.65")
    label(g, 714.78, 245.42, "Aisle 1", 29.707)
    row_groups = []
    for i, geometry in enumerate(LAYOUT["rows"], 1):
        r = group(g, f"row-{i}")
        row_groups.append(r)
        x, y, w, h = geometry
        rect(r, x, y, w, h, "row")
        label(r, x+9.3, y+32.26, f"Row {i}", 29.707)
    r1, r2 = row_groups

    def vm(p, x, y, w, name):
        saas = name.startswith("SaaS")
        q = group(p, "vm-"+name.lower())
        rect(q, x, y, w, 45.07, "saas" if saas else "iaas")
        if saas:
            rect(q, x+w-43.08, y+8.19, 36.88, 28.68, "config", "config_edge", 3)
            label(q, x+w-32.55, y+28.17, "IC", 19.463, "bold")
        else:
            parcel(q, x+8.8, y+(8.1 if name=="IaaS-1" else 5.6))
        label(q, x+(59.7 if saas else 63.4), y+(32.27 if name=="IaaS-1" else 31.24), name, 29.707)
    vm(r1, 533.93, 310.47, 201.8, "SaaS-B")
    vm(r1, 533.93, 389.34, 201.8, "IaaS-1")
    vm(r2, 771.59, 310.47, 202.83, "IaaS-2")
    vm(r2, 771.59, 388.32, 202.83, "SaaS-C")
    parcel(r2, 777.58, 394.17, True)
    vm(r2, 771.59, 563.49, 202.83, "IaaS-3")
    for r, x in [(r1, 624), (r2, 862)]:
        label(r, x, 373, "…", 29.707)
    rect(r1, 533.93, 435.44, 201.8, 47.12, "none", dash="16 20")
    label(r1, 612.31, 467.71, "Idle", 29.707, style="italic")
    for i, (r, x, y) in enumerate([(r1, 533.42, 484.1), (r2, 771.07, 435.95)]):
        q = group(r, f"saas-a-instance-{i+1}")
        rect(q, x, y, 202.83, 124.97, "saas", "route", 4)
        parcel(q, x+(6.51 if i else 5.48), y+(5.34 if i else 4.39), True)
        label(q, x+59.8, y+32.78, "SaaS-A", 29.707)
        rect(q, x+(10.7 if i else 9.7), y+42.5, (183.4 if i else 184.4), 73.8, "config", "config_edge", 3.2)
        database(q, x+14.5+(3.5 if i else 0), y+46.9)
        label(q, x+(52.98 if i else 52.43), y+70.68, "Instance", 29.707, "bold")
        label(q, x+(23.40 if i else 22.85), y+107.56, "Configurator", 29.707, "bold")


def controllers(root):
    g = group(root, "cluster-vm-allocator")
    rect(g, *LAYOUT["allocator"], "allocator", sw=2.7)
    database(g, 259.3, 277.7, 29, 34.7)
    label(g, 302.6, 305.86, "VM", 29.707, "bold")
    label(g, 267.98, 342.73, "Allocator", 29.707, "bold")
    g = group(root, "saas-frontends")
    rect(g, *LAYOUT["frontend"], "frontend", dash="15.49 20.65")
    label(g, 229, 437, "SaaS Frontends", 29.707)
    for x, y, w in [(251.2, 448.76, 163.9), (238.91, 461.05, 163.9), (227.64, 473.34, 162.88)]:
        rect(g, x, y, w, 144.44, "endpoint")
    label(g, 236.48, 505.61, "Endpoint A", 29.707)
    rect(g, 238.4, 522, 140.34, 82.97, "balancer", sw=4.2)
    database(g, 246, 528.7)
    label(g, 278.62, 554.78, "Load", 29.707, "bold")
    label(g, 254.21, 591.66, "Balancer", 29.707, "bold")


def actors(root):
    g = group(root, "operator")
    # Hard hat, hair, face, collar and vest.
    for d in ["M57.3 337 V322 Q58 315 71 310 L76 308 Q68 297 71 285 L97 285 Q100 297 94 308 L99 311 Q111 315 112 322 V337 Q100 344 70 341 Q62 340 57.3 337 Z",
              "M68 309 Q65 297 69 286 M98 286 Q105 296 99 311",
              "M67 284 H100 M70 284 Q71 272 79 270 Q81 264 89 267 Q91 268 91 271 Q98 273 99 284 M79 270 L80 276 M91 270 L89 276",
              "M72 292 Q84 290 88 286 Q91 290 97 292 Q95 305 84 305 Q75 304 72 292 Z",
              "M77 303 L75 309 Q83 315 93 309 L91 303 M69 312 L65 331.8 H82 M76 310 L82.5 326 V341 M94 310 L86.5 326 V341 M100 313 L104.4 332 H87 M65 332 V340 M104.4 332 V340"]:
        path(g, d, sw=1.85)
    label(g, 26.23, 375.51, "SaaS/IaaS", 29.707)
    label(g, 29.9, 412.39, "Operator", 29.707)
    g = group(root, "saas-user")
    node(g, "circle", cx=78.5, cy=539.3, r=15.3, fill="none", stroke="black", stroke_width=2)
    path(g, "M46.8 592 V577 C46.8 568 66 561 78.5 561 S110.3 568 110.3 577 V592", sw=2)
    label(g, 18.97, 627.51, "SaaS User", 29.707)


def flows(root):
    g = group(root, "profiling-and-profile-consumers")
    for tip in [(291.15, 279.88), (273.74, 530.66), (563.92, 530.66), (711.34, 318.30), (803.92, 482.42), (949.54, 396.27)]:
        arrow(g, [(548.25, 150.66), tip], "profile", 3.07, 9.22, 7.68, "0.01 6.145")
    arrow(g, [(777.8, 186.5), (777.8, 150.5)], "profile", 3, 9, 7, "6 6")
    label(g, 787.28, 176.78, "Offline profiling", 24.585)
    label(g, 259.62, 177.81, "Profile used for", 24.585)
    label(g, 254.47, 207.52, "decision-making", 24.585)
    g = group(root, "vm-placement")
    arrow(g, [(113, 315.3), (250.14, 314.56)], "black", 3.07, 9.22, 7.68)
    label(g, 104, 275.2, "IaaS/SaaS VM", 24.585)
    label(g, 126.6, 304.83, "creations", 24.585)
    path(g, "M401 314.5 H466.6 V546.8", "black", 3, "none", "6 6")
    for y in [332.9, 412.41, 546.81]:
        arrow(g, [(467, y), (533.7, y)], "black", 3, 9, 7.5, "6 6")
    label(g, 438, 274.3, "VM", 24.585)
    label(g, 402.66, 303.81, "Placement", 24.585)
    g = group(root, "request-routing")
    arrow(g, [(113, 564.6), (238, 564.6)], "route", 3, 9, 8)
    label(g, 142, 522, "LLM", 24.585)
    label(g, 115.5, 551.71, "Inference", 24.585)
    path(g, "M308.5 605 V640.8 H872.7", "route", 3)
    for x, y in [(634.6, 609.3), (872.7, 561.8)]:
        arrow(g, [(x, 640.8), (x, y)], "route", 3, 9, 8)
    label(g, 397, 661.3, "SaaS-A request routing among instances", 24.585)


def main():
    w, h=LAYOUT["canvas"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                    height = str(h), viewBox=f"0 0 {w} {h}")
    node(root, "title").text="TAPAS architecture overview"
    rect(root, 0, 0, w, h, "white", "none")
    profiles(root)
    cluster(root)
    controllers(root)
    actors(root)
    flows(root)
    ET.indent(root)
    ET.ElementTree(root).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                               xml_declaration = True)


if __name__ == "__main__":
    main()
