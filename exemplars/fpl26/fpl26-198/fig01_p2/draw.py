"""Rebuild Figure 1 from measured bin vertices and editable SVG primitives."""
from pathlib import Path
from xml.etree import ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "text": "#000000",
    "tick": "#888888", "graph-perp": "#ff4fff",
    "puppi-perp": "#ff2f0c", "graph-par": "#ff25ff", "puppi-par": "#ff0e0e",
}
FONTS = {"family": "Liberation Sans", "title": 20.35, "axis": 17,
         "tick": 14, "legend": 14.2}
LAYOUT = {"width": 914, "height": 457, "top": 39.92, "bottom": 403.25,
          "width_plot": 365.25, "x_origin": 16.53, "bin_pitch": 17.465,
          "zero_y": 386.75}
# Measured ordinate positions at the 20 equally spaced bin centers.
# Each panel has its own vertical scale; y decreases upwards in SVG.
PANELS = {
    "perp": dict(left=57.08, major=10, spacing=46.94, tick_count=8,
        graph=[346.7,285.6,248.6,223.6,219,212.4,193.2,192.5,201.9,177.4,
               168.6,182.4,225.1,210.9,162.6,173.1,164.4,268.5,124.7,386.6],
        puppi=[351.9,285.6,242.2,205.7,187.7,186.3,169.6,172.2,163.1,163.8,
               170.7,121.2,182.4,169.2,86.9,155.1,55.9,195.6,149.7,386.6]),
    "par": dict(left=528.12, major=25, spacing=44.24, tick_count=8,
        graph=[372.2,346.2,322,299.6,285.3,268.2,245.5,243.7,227.3,208.1,
               198.2,207.2,176.7,197.7,105.6,188.4,133.3,55.9,145.6,386.6],
        puppi=[373.5,347.7,324.2,301.1,287.4,271.9,255.5,238.9,232.1,194.3,
               200.5,187.4,117.2,180.7,137.3,170.2,81.1,182.9,145.4,386.6])
}


# Grid entries specify center, printed width, and opacity. Horizontal positions
# for the vertical rulings are offsets from the left panel border.
GRID_RULES = {
    "perp": {
        "x": [(16.605,.94,1), (104.355,1,1), (191.105,1.04,.97), (278.355,1,.93)],
        "y": [(386.425,1.04,1), (340.185,1.04,1), (292.92,1.04,.93), (245.93,1,.93),
              (198.665,1,.89), (152.425,1,.97), (105.185,1.04,1), (57.92,1.04,.97)],
    },
    "par": {
        "x": [(16.605,1.04,1), (104.355,1,1), (191.105,1.04,.89), (278.355,1,.89)],
        "y": [(386.425,1.04,1), (342.185,1.04,1), (297.67,1.04,.85), (253.43,1.04,1),
              (209.165,1,.97), (165.425,1,.85), (121.185,1.04,1), (76.67,1.04,.85)],
    },
}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def group(parent, name):
    return element(parent, "g", id=name)


def line(parent, x1, y1, x2, y2, color, width, **attrs):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
            stroke=PALETTE[color], stroke_width=width, **attrs)


def label(parent, x, y, content, style, anchor="start", **attrs):
    # Fractional type registration preserves the compact ROOT-style labels.
    if style == "tick":
        dx, dy, sx, sy = (-.44, 0, .9825, .988) if anchor == "middle" else (-.35, -.175, .979, .984)
    elif content == "Resolution":
        dx, dy, sx, sy = -.35, -.2625, 1, 1
    elif style == "title":
        dx, dy, sx, sy = -.44, .175, 1.0035, .974
    elif style == "legend":
        dx, dy, sx, sy = -.35, -.26, 1, 1.02
    else:
        dx, dy, sx, sy = -.35, -.35, 1, .97
    wrapper = element(parent, "g", transform=f"translate({x+dx} {y+dy}) scale({sx} {sy}) translate({-x} {-y})")
    element(wrapper, "text", x=x, y=y, text_anchor=anchor,
            font_size=FONTS[style], filter="url(#print-softness)", **attrs).text = str(content)


def define_grid_texture(defs, key, left):
    for orientation, start, period in [("h", left+13.42, 2.9367), ("v", 110.41, 2.941)]:
        vertical = orientation == "v"
        gradient = element(defs, "linearGradient", id=f"{key}-dots-{orientation}",
            gradientUnits="userSpaceOnUse", spreadMethod="repeat",
            x1=0 if vertical else start, x2=0 if vertical else start+period,
            y1=start if vertical else 0, y2=start+period if vertical else 0)
        for fraction, opacity in [(0, 1), (.15,.94), (.33,.68), (.5,.28),
                                  (.67,.58), (.85,.91), (1,1)]:
            element(gradient, "stop", offset=fraction, stop_color=PALETTE["text"],
                    stop_opacity=opacity*(.060 if key=="perp" else .073)*(.90 if vertical else .94))


def draw_frame(axes, defs, key, left, right, top, bottom):
    # A narrow tonal transition gives each printed rule its asymmetric edge.
    for side, pos, samples in [
        ("left", left, [( -1.1,107), (0.5,107), (1.5,231), (2,255)]),
        ("right", right, [(-1.8,255), (-.8,140), (.2,38), (.7,38)]),
        ("top", top, [(-2,255), (-1.42,228), (-.42,105), (.58,112), (1.5,255)]),
        ("bottom", bottom, [(-1.5,255), (-.75,152), (.25,22), (.75,22)])]:
        vertical = side in ("left", "right")
        start, end = pos+samples[0][0], pos+samples[-1][0]
        gradient = element(defs,"linearGradient",id=f"{key}-{side}-tone",
            gradientUnits="userSpaceOnUse", x1=start if vertical else 0,
            x2=end if vertical else 0, y1=0 if vertical else start,
            y2=0 if vertical else end)
        for offset, value in samples:
            element(gradient, "stop", offset=(pos+offset-start)/(end-start),
                    stop_color=f"rgb({value},{value},{value})")
        element(axes, "rect", x=start if vertical else left-.95,
                y=top if vertical else start,
                width=end-start if vertical else right-left+1.6,
                height=bottom-top if vertical else end-start,
                fill=f"url(#{key}-{side}-tone)")


def draw_panel(svg, key, panel):
    left = panel["left"]
    right = left + LAYOUT["width_plot"]
    top, bottom = LAYOUT["top"], LAYOUT["bottom"]
    x0, pitch = left + LAYOUT["x_origin"], LAYOUT["bin_pitch"]
    chart = group(svg, key)
    grid = group(chart, key+"-grid")
    axes = group(chart, key+"-axes")
    ticks = group(axes, key+"-ticks")
    # The grid inherits the print panel's regular, softly dotted screen.
    defs = element(chart, "defs")
    define_grid_texture(defs, key, left)
    # Major rulings are registered to the original chart's device coordinates.
    for i in range(20):
        x = x0 + i*pitch
        major = i % 5 == 0
        length = 8.0 if major else 3.8
        if major:
            offset, width, alpha = GRID_RULES[key]["x"][i//5]
            gx = left + offset
            element(grid, "line", x1=gx, x2=gx, y1=top, y2=bottom,
                    stroke=f"url(#{key}-dots-v)", stroke_width=width, stroke_opacity=alpha)
            label(axes, x, 417, i*20, "tick", "middle")
        for edge, direction in [(top, 1), (bottom, -1)]:
            line(ticks, x, edge, x, edge+direction*length, "tick", 1)
    for i in range(-2, panel["tick_count"]*5):
        y = LAYOUT["zero_y"] - i*panel["spacing"]/5
        if not top < y < bottom:
            continue
        major = i % 5 == 0
        length = 8.0 if major else 3.8
        if major:
            gy, width, alpha = GRID_RULES[key]["y"][i//5]
            element(grid, "line", x1=left, x2=right, y1=gy, y2=gy,
                    stroke=f"url(#{key}-dots-h)", stroke_width=width, stroke_opacity=alpha)
            label(axes, left-2.5, y+4.9, i*panel["major"]//5, "tick", "end")
        for edge, direction in [(left, 1), (right, -1)]:
            tick_y = y - (.43 if key=="par" else .02)
            line(ticks, edge, tick_y, edge+direction*length, tick_y, "tick", .93)
    draw_frame(axes, defs, key, left, right, top, bottom)
    label(chart, (left+right)/2, 35.3, f"u_{key} scaled resolution", "title", "middle")
    label(axes, right, 435.8, "Bin center", "axis", "end")
    axis_x = 33.8 if key=="perp" else 497.15
    label(axes, 0, 0, "Resolution", "axis", "end",
          transform=f"translate({axis_x} 42) rotate(-90)")
    data = group(chart, key+"-series")
    series_filter = element(defs, "filter", id=key+"-line-softness", color_interpolation_filters="sRGB")
    element(series_filter, "feGaussianBlur", stdDeviation=.372 if key=="perp" else .348)
    data.set("filter", f"url(#{key}-line-softness)")
    data.set("transform", f"translate({-.12 if key=='perp' else -.18} 0)")
    legend = group(chart, key+"-legend")
    for row, (series, name) in enumerate([("graph","Graph MET"), ("puppi","PUPPI MET")]):
        color = series+"-"+key
        points = " ".join(f"{x0+i*pitch:.3f},{y}" for i,y in enumerate(panel[series]))
        element(data, "polyline", id=key+"-"+series, points=points, fill="none",
                stroke=PALETTE[color], stroke_width=((1.15,1.04) if key=="perp" else (1.10,1.01))[row], stroke_linejoin="round")
        y = 59.55 + row*20.13
        line(legend, left+13.4, y, left+35.5, y, color, .95)
        label(legend, left+46.65, y+5.15, name, "legend")


def main():
    w,h = LAYOUT["width"], LAYOUT["height"]
    svg = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg", "width":str(w),
        "height":str(h), "viewBox":f"0 0 {w} {h}", "font-family":FONTS["family"],
        "fill":PALETTE["text"]})
    element(svg, "rect", id="background", width=w, height=h, fill=PALETTE["paper"])
    defs = element(svg, "defs")
    blur = element(defs, "filter", id="print-softness", x="-5%", y="-5%",
                   width="110%", height="110%", color_interpolation_filters="sRGB")
    element(blur, "feGaussianBlur", stdDeviation=".39")
    drawing = element(svg, "g", id="plots")
    for key, panel in PANELS.items():
        draw_panel(drawing, key, panel)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
