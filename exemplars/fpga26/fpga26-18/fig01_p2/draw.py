"""Draw the hydrogen 1s orbital comparison using only the standard library."""
from math import ceil, exp
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "sto": "#000000", "1g": "#984fa3",
    "2g": "#4caf49", "3g": "#387cb7", "4g": "#e3191c",
    "origin": "#aaaaaa", "frame": "#5c5c5c",
}
FONTS = {"serif": "Nimbus Roman", "legend": 34.77, "axis": 36.60}
LAYOUT = {
    "width": 983, "height": 480, "left": 20.38, "right": 962.57,
    "top": 20.37, "bottom": 356.52, "origin": 491.48, "unit": 102.44,
    "zero_amplitude": 346.0, "amplitude_scale": 296.55,
    "legend_line_x": 62.86, "legend_line_length": 80.04, "legend_text_x": 163.94,
    "legend_y": 47.11, "legend_step": 42.54, "tick_baseline": 401.21,
}
# (exponent, amplitude) pairs fitted to the published orbital profiles.
GAUSSIANS = {
    "1g": [(0.270981, 0.474410)],
    "2g": [(0.151618, 0.208364), (0.851879, 0.481781)],
    "3g": [(0.109772, 0.107017), (0.405613, 0.343893), (2.227517, 0.355538)],
    "4g": [(0.088550, 0.060296), (0.266236, 0.248618),
           (0.956437, 0.316909), (5.218216, 0.247312)],
}
# Lengths in pixels, including the short-long-short motif of STO-3G.
DASHES = {"sto": (), "1g": (8.864, 13.296), "2g": (17.728, 26.592),
          "3g": (8.864, 17.728, 53.184, 17.728, 8.864, 17.728),
          "4g": (53.184, 17.728, 8.864, 17.728)}


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def label(parent, x, y, words, size, italic=False):
    el = element(parent, "text", x=x, y=y, font_family=FONTS["serif"], font_size=size,
                 font_style="italic" if italic else "normal", fill=PALETTE["sto"])
    el.text = words


def stroke(parent, key, path):
    attrs = {"stroke_dasharray": " ".join(map(str, DASHES[key]))} if DASHES[key] else {}
    element(parent, "path", d=path, fill="none", stroke=PALETTE[key],
            stroke_width=5.32 if key == "sto" else 4.435, **attrs)


def profile(key, r):
    """Return the amplitude and radial derivative for cubic interpolation."""
    if key == "sto":
        # Finite sample spacing in the published plot slightly flattens the cusp.
        cutoff = 0.0046
        value = exp(-max(abs(r), cutoff))
        slope = -value if r > 0 else value
        return value, slope

    value = slope = 0.0
    for exponent, weight in GAUSSIANS[key]:
        term = weight * exp(-exponent * r * r)
        value += term
        slope -= 2 * exponent * r * term
    return value, slope


def curve_path(key, left, right):
    """Interpolate the analytic profile with cubic Hermite segments in SVG space."""
    l = LAYOUT
    count = ceil((right-left)/(0.14*l["unit"]))
    knots = [left + (right-left)*i/count for i in range(count+1)]
    cusp_width = 0.0046*l["unit"]
    cusp_edges = (l["origin"]-cusp_width, l["origin"]+cusp_width)
    if key == "sto" and left < cusp_edges[0] < cusp_edges[1] < right:
        knots = sorted([x for x in knots if abs(x-l["origin"]) > cusp_width] + list(cusp_edges))

    def point(x):
        value, slope = profile(key, (x-l["origin"])/l["unit"])
        return l["zero_amplitude"]-l["amplitude_scale"]*value, -l["amplitude_scale"]*slope/l["unit"]

    commands = [f"M{left:.3f},{point(left)[0]:.3f}"]
    for x0, x1 in zip(knots, knots[1:]):
        y0, slope0 = point(x0)
        y1, slope1 = point(x1)
        if key == "sto" and (x0,x1) == cusp_edges:
            commands.append(f"L{x1:.3f},{y1:.3f}")
            continue
        h = (x1-x0)/3
        commands.append(f"C{x0+h:.3f},{y0+h*slope0:.3f} "
                        f"{x1-h:.3f},{y1-h*slope1:.3f} {x1:.3f},{y1:.3f}")
    return " ".join(commands)


def curves(svg):
    l = LAYOUT
    plot = element(svg, "g", id="orbital-profiles")
    # Dash restarts in the source, expressed as fractions of the plot width.
    breaks = (0, 0.24146, 0.4848, 0.72825, 0.97168, 1)
    ends = [l["left"] + t*(l["right"]-l["left"]) for t in breaks]
    for key in DASHES:
        series = element(plot, "g", id="profile-" + key)
        for left, right in zip(ends, ends[1:]):
            stroke(series, key, curve_path(key, left, right))


def axes(svg):
    l = LAYOUT
    group = element(svg, "g", id="axes")
    for v in range(-4, 5):
        x = l["origin"]+v*l["unit"]
        for y, dy in [(l["top"],5.58), (l["bottom"],-5.58)]:
            element(group, "line", x1=x, x2=x, y1=y, y2=y+dy,
                    stroke=PALETTE["sto"], stroke_width=.445)
        if v < 0:
            element(group, "path", d=f'M{x-19.75} 391.85 h20.9', stroke=PALETTE["sto"],
                    stroke_width=1.55, stroke_linecap="round")
        label(group, x + (4.73 if v < 0 else -9.65), l["tick_baseline"], str(abs(v)), FONTS["axis"])
    element(group, "line", x1=l["origin"]+0.11, x2=l["origin"]+0.11, y1=l["top"], y2=l["bottom"],
            stroke=PALETTE["origin"], stroke_width=2.22)
    label(group, 440.16, 454.31, "r", FONTS["axis"], True)
    label(group, 464.36, 454.31, "[a.u.]", FONTS["axis"])


def legend(svg):
    l = LAYOUT
    group = element(svg, "g", id="legend")
    for i,key in enumerate(DASHES):
        row = element(group, "g", id="legend-"+key)
        y = l["legend_y"] + i*l["legend_step"]
        stroke(row, key, f'M{l["legend_line_x"]} {y} h{l["legend_line_length"]}')
        x = l["legend_text_x"]
        baseline = y+9.79
        if i:
            offsets = (0, 19.329, 39.944, 65.045, 76.621, 94.003)
            positions = " ".join(f"{x+dx:.3f}" for dx in offsets)
            label(row, positions, baseline, f"STO-{i}G", FONTS["legend"])
        else:
            label(row, x, baseline, "1", FONTS["legend"])
            label(row, x+17.38, baseline, "s", FONTS["legend"], True)
            slater_positions = (39.59, 58.925, 68.59, 84.025, 93.69, 109.125)
            positions = " ".join(f"{x+dx:.3f}" for dx in slater_positions)
            label(row, positions, baseline, "Slater", FONTS["legend"])
            label(row, x+120.01, baseline, "-type", FONTS["legend"])
            label(row, x+200.14, baseline, "orbital", FONTS["legend"])


def main():
    l = LAYOUT
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(l["width"]),
                     height=str(l["height"]), viewBox=f'0 0 {l["width"]} {l["height"]}')
    element(svg,"title").text = "Hydrogen 1s orbital and Gaussian contractions"
    element(svg,"rect", width=l["width"], height=l["height"], fill=PALETTE["paper"])
    axes(svg)
    curves(svg)
    frame = element(svg, "g", id="plot-frame")
    element(frame, "rect", x=round(l["left"])+0.5, y=round(l["top"])+0.5,
            width=round(l["right"]-l["left"]), height=round(l["bottom"]-l["top"]),
            fill="none", stroke=PALETTE["frame"], stroke_width=1)
    legend(svg)
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name("replica.svg"), encoding="utf-8",
                              xml_declaration=True)


if __name__ == "__main__":
    main()
