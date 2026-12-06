#!/usr/bin/env python3
"""Publication-grade SVG hardware & architecture diagram component library (V2).

Zero external dependencies (Python standard library only). Distilled from 246
verified 1:1 vector exemplars from ACM FPGA, IEEE FCCM, and FPL 2026 papers.

Includes 22+ high-craft top-venue hardware primitives:
  - Containers & Structure: zone, swimlane, zoom_cone, curly_brace, subfig_label, legend_bar
  - Compute & Control:      module_box, pe_grid, mux, adder_tree, op_circle, crossbar, chip_icon
  - Memory & Data Layout:   mem_stack, lut_table_3d, hbm_stack, fifo_cells, matrix_grid, bit_row
  - Dataflow & Schedules:   pipe_arrow (with gradient), ortho_arrow, curved_arrow, bus_tick,
                            pipeline_staircase, code_card, math_text
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable, Sequence
from xml.etree import ElementTree as ET


# Each semantic color token is (fill, stroke, text_color)
PALETTES: dict[str, dict[str, tuple[str, str, str]]] = {
    "tellme_pastel": {
        "blue": ("#D6E8F8", "#2E6DA4", "#102A43"),
        "green": ("#D7EED8", "#3D8B40", "#143616"),
        "amber": ("#FFF0BD", "#C88A16", "#3D2600"),
        "orange": ("#FDE0C2", "#CC6B1E", "#421D05"),
        "rose": ("#FAD7D7", "#B84242", "#471414"),
        "purple": ("#E6DCF5", "#724FA3", "#261542"),
        "teal": ("#CBEFE9", "#288578", "#0F3630"),
        "slate": ("#F1F3F6", "#5A6577", "#1A202C"),
        "silver": ("#E5E7EB", "#4B5563", "#111827"),
        "dark": ("#3B4252", "#1F2937", "#FFFFFF"),
        "ink": ("#1F2937", "#1F2937", "#1F2937"),
        "white": ("#FFFFFF", "#374151", "#111827"),
    },
    "aie4ml_vivid": {
        "blue": ("#C8E1FA", "#1E5AA8", "#102A4C"),
        "green": ("#C5E8C8", "#27794B", "#123823"),
        "amber": ("#FDE68A", "#B47010", "#421D03"),
        "orange": ("#FCD2A2", "#C05621", "#471C06"),
        "rose": ("#FCCACA", "#B91C1C", "#541111"),
        "purple": ("#E4D4FA", "#643CB5", "#2B1854"),
        "teal": ("#B5F0E6", "#1F7A73", "#0E3835"),
        "slate": ("#EDF0F5", "#4A5568", "#1A202C"),
        "silver": ("#E2E8F0", "#475569", "#0F172A"),
        "dark": ("#334155", "#0F172A", "#FFFFFF"),
        "ink": ("#111827", "#111827", "#111827"),
        "white": ("#FFFFFF", "#2D3748", "#111827"),
    },
    "ieee_muted": {
        "blue": ("#E0EAF5", "#35618F", "#15283B"),
        "green": ("#DFECE2", "#447D54", "#18301F"),
        "amber": ("#F6ECCE", "#AD872F", "#38290A"),
        "orange": ("#F6E2D0", "#B56730", "#3B1D09"),
        "rose": ("#F2DADA", "#A34B4B", "#3B1515"),
        "purple": ("#E8E1F2", "#6D5691", "#251A38"),
        "teal": ("#DCEEEE", "#357878", "#132E2E"),
        "slate": ("#F2F3F5", "#606B7D", "#1E2530"),
        "silver": ("#E5E7EB", "#4B5563", "#111827"),
        "dark": ("#475569", "#1E293B", "#FFFFFF"),
        "ink": ("#1E293B", "#1E293B", "#1E293B"),
        "white": ("#FFFFFF", "#475569", "#1E293B"),
    },
}

FONTS = {
    "sans": "Liberation Sans, Inter, DejaVu Sans, sans-serif",
    "serif": "Liberation Serif, DejaVu Serif, serif",
    "mono": "Liberation Mono, DejaVu Sans Mono, monospace",
}


def _fmt(v: float | int | str) -> str:
    if isinstance(v, float):
        return f"{v:.2f}".rstrip("0").rstrip(".")
    return str(v)


def _el(parent: ET.Element, tag: str, text: str | None = None, **attrs) -> ET.Element:
    clean = {k.replace("_", "-"): _fmt(v) for k, v in attrs.items() if v is not None}
    node = ET.SubElement(parent, tag, clean)
    if text is not None:
        node.text = str(text)
    return node


def _lighten(hex_col: str, factor: float = 0.45) -> str:
    h = hex_col.lstrip("#")
    if len(h) != 6:
        return hex_col
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = int(r + (255 - r) * factor)
    g = int(g + (255 - g) * factor)
    b = int(b + (255 - b) * factor)
    return f"#{r:02x}{g:02x}{b:02x}"


def _darken(hex_col: str, factor: float = 0.14) -> str:
    h = hex_col.lstrip("#")
    if len(h) != 6:
        return hex_col
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = int(r * (1.0 - factor))
    g = int(g * (1.0 - factor))
    b = int(b * (1.0 - factor))
    return f"#{r:02x}{g:02x}{b:02x}"


class SvgCanvas:
    """High-level parametric SVG canvas for publication-grade hardware & architecture figures."""

    def __init__(
        self,
        width: int,
        height: int,
        palette: str = "tellme_pastel",
        bg: str = "#FFFFFF",
        font_family: str = "sans",
    ) -> None:
        self.width = width
        self.height = height
        self.pal = PALETTES.get(palette, PALETTES["tellme_pastel"])
        self.font = FONTS.get(font_family, font_family)
        self.serif = FONTS["serif"]
        self.mono = FONTS["mono"]

        self.root = ET.Element(
            "svg",
            {
                "xmlns": "http://www.w3.org/2000/svg",
                "width": str(width),
                "height": str(height),
                "viewBox": f"0 0 {width} {height}",
            },
        )
        self.defs = _el(self.root, "defs")
        self._markers: set[str] = set()
        self._grads: set[str] = set()
        self._init_defs()

        if bg:
            _el(self.root, "rect", id="background", x=0, y=0, width=width, height=height, fill=bg)

    def _init_defs(self) -> None:
        # Soft elevation drop shadow
        flt = _el(self.defs, "filter", id="soft-shadow", x="-8%", y="-8%", width="118%", height="122%")
        _el(flt, "feDropShadow", dx=0, dy=1.8, stdDeviation=2.0, flood_color="#0F172A", flood_opacity=0.13)

        # Dot hatch pattern (for highlighted tiles/modules)
        pat = _el(self.defs, "pattern", id="dot-hatch", width=7, height=7, patternUnits="userSpaceOnUse")
        _el(pat, "circle", cx=2.2, cy=2.2, r=1.15, fill="#64748B", fill_opacity=0.45)

        # Diagonal hatch pattern
        dpat = _el(
            self.defs,
            "pattern",
            id="diag-hatch",
            width=7,
            height=7,
            patternUnits="userSpaceOnUse",
            patternTransform="rotate(45)",
        )
        _el(dpat, "line", x1=0, y1=0, x2=0, y2=7, stroke="#64748B", stroke_width=1.3, stroke_opacity=0.35)

    def color(self, name_or_hex: str) -> tuple[str, str, str]:
        if name_or_hex in self.pal:
            return self.pal[name_or_hex]
        return (name_or_hex, _darken(name_or_hex, 0.35), "#111827")

    def _ensure_marker(self, stroke_hex: str, size: float = 8.0) -> str:
        safe = stroke_hex.lstrip("#").lower()
        mid = f"arr-{safe}-{int(round(size * 10))}"
        if mid not in self._markers:
            self._markers.add(mid)
            m = _el(
                self.defs,
                "marker",
                id=mid,
                viewBox="0 0 10 10",
                refX=8.6,
                refY=5,
                markerWidth=size,
                markerHeight=size,
                orient="auto-start-reverse",
                markerUnits="userSpaceOnUse",
            )
            _el(m, "path", d="M 0.5 1.3 L 9.5 5 L 0.5 8.7 L 2.4 5 Z", fill=stroke_hex)
        return f"url(#{mid})"

    def _ensure_vgrad(self, top_hex: str, bot_hex: str, horiz: bool = False) -> str:
        tag = "hg" if horiz else "vg"
        gid = f"{tag}-{top_hex.lstrip('#').lower()}-{bot_hex.lstrip('#').lower()}"
        if gid not in self._grads:
            self._grads.add(gid)
            g = _el(
                self.defs,
                "linearGradient",
                id=gid,
                x1="0%",
                y1="0%",
                x2="100%" if horiz else "0%",
                y2="0%" if horiz else "100%",
            )
            _el(g, "stop", offset="0%", stop_color=top_hex)
            _el(g, "stop", offset="100%", stop_color=bot_hex)
        return f"url(#{gid})"

    def _ensure_pipe_grad(self, base_hex: str, horiz: bool = True) -> str:
        """Metallic/cylindrical 3-stop gradient for wide dataflow pipes."""
        tag = "ph" if horiz else "pv"
        gid = f"{tag}-{base_hex.lstrip('#').lower()}"
        if gid not in self._grads:
            self._grads.add(gid)
            g = _el(
                self.defs,
                "linearGradient",
                id=gid,
                x1="0%",
                y1="0%",
                x2="0%" if horiz else "100%",
                y2="100%" if horiz else "0%",
            )
            _el(g, "stop", offset="0%", stop_color=_darken(base_hex, 0.12))
            _el(g, "stop", offset="42%", stop_color=_lighten(base_hex, 0.55))
            _el(g, "stop", offset="100%", stop_color=_darken(base_hex, 0.16))
        return f"url(#{gid})"

    def group(self, gid: str, parent: ET.Element | None = None) -> ET.Element:
        return _el(parent if parent is not None else self.root, "g", id=gid)

    def text_lines(
        self,
        parent: ET.Element,
        cx: float,
        cy: float,
        text: str,
        size: float = 13.5,
        color: str = "#1F2937",
        bold: bool = False,
        italic: bool = False,
        anchor: str = "middle",
        family: str | None = None,
        line_height: float = 1.22,
    ) -> ET.Element:
        lines = [ln for ln in str(text).split("\n")]
        step = size * line_height
        start_y = cy - (len(lines) - 1) * step / 2.0 + size * 0.35
        t = _el(
            parent,
            "text",
            x=cx,
            y=start_y,
            font_family=family or self.font,
            font_size=size,
            font_weight="bold" if bold else "normal",
            font_style="italic" if italic else "normal",
            fill=color,
            text_anchor=anchor,
        )
        for i, ln in enumerate(lines):
            _el(t, "tspan", text=ln, x=cx, dy=0 if i == 0 else step)
        return t

    def math_text(
        self,
        parent: ET.Element,
        x: float,
        y: float,
        parts: Sequence[tuple[str, str]],
        size: float = 14,
        color: str = "#111827",
        anchor: str = "middle",
        bold: bool = False,
    ) -> ET.Element:
        """Render crisp mathematical labels with italic variables, subscripts, and superscripts.

        parts: list of (text, style) where style is one of 'norm', 'it', 'sub', 'sup', 'sub_it', 'sup_it'.
        Example: [("f", "it"), ("in", "sub_it"), ("(1)", "sup")] -> f_in^(1)
        """
        t = _el(
            parent,
            "text",
            x=x,
            y=y,
            font_family=self.serif,
            font_size=size,
            font_weight="bold" if bold else "normal",
            fill=color,
            text_anchor=anchor,
        )
        for txt, st in parts:
            attrs: dict[str, object] = {}
            if "it" in st:
                attrs["font_style"] = "italic"
            if st.startswith("sub"):
                attrs["font_size"] = size * 0.72
                attrs["dy"] = size * 0.28
            elif st.startswith("sup"):
                attrs["font_size"] = size * 0.72
                attrs["dy"] = -size * 0.36
            _el(t, "tspan", text=txt, **attrs)
            # Reset baseline after sub/sup if followed by more tokens
            if st.startswith("sub"):
                _el(t, "tspan", text="", dy=-size * 0.28)
            elif st.startswith("sup"):
                _el(t, "tspan", text="", dy=size * 0.36)
        return t

    # ------------------------------------------------------------------
    # 1. Containers & Swimlanes
    # ------------------------------------------------------------------
    def zone(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str = "",
        color: str = "slate",
        style: str = "dashed",
        title_pos: str = "top-left",
        rx: float = 10,
        stroke_w: float = 1.8,
        title_size: float = 14,
        fill_opacity: float = 0.55,
        shadow: bool = False,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a semantic container zone (dashed, tinted, solid, or header-tab)."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        dash = "6,4" if style == "dashed" else None
        bg_fill = fill if style in ("tinted", "tab", "solid") else "#FFFFFF"
        bg_op = fill_opacity if style == "tinted" else (0.24 if style == "dashed" else 1.0)
        if style == "dashed" and color == "slate":
            bg_fill, bg_op = "#FAFBFC", 1.0

        _el(
            g,
            "rect",
            x=x,
            y=y,
            width=w,
            height=h,
            rx=rx,
            fill=bg_fill,
            fill_opacity=bg_op,
            stroke=stroke,
            stroke_width=stroke_w,
            stroke_dasharray=dash,
            filter="url(#soft-shadow)" if shadow else None,
        )

        if title:
            if title_pos == "tab":
                tab_h = title_size + 12
                grad = self._ensure_vgrad(_lighten(stroke, 0.14), stroke)
                _el(g, "rect", x=x, y=y, width=w, height=tab_h, rx=rx, fill=grad)
                _el(g, "rect", x=x, y=y + tab_h - rx, width=w, height=rx, fill=stroke)
                self.text_lines(g, x + w / 2, y + tab_h / 2, title, size=title_size, color="#FFFFFF", bold=True)
            elif title_pos == "top-center":
                self.text_lines(g, x + w / 2, y - 9, title, size=title_size, color=txt, bold=True)
            elif title_pos == "top-right":
                self.text_lines(
                    g, x + w - 10, y + title_size + 4, title, size=title_size, color=txt, bold=True, anchor="end"
                )
            else:
                self.text_lines(
                    g, x + 10, y + title_size + 4, title, size=title_size, color=txt, bold=True, anchor="start"
                )
        return g

    def swimlane(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        color: str = "blue",
        label_side: str = "left",
        label_size: float = 13.5,
        fill_opacity: float = 0.42,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a SkipOPU-style horizontal functional swimlane band with crisp edge label."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        _el(
            g,
            "rect",
            x=x,
            y=y,
            width=w,
            height=h,
            fill=fill,
            fill_opacity=fill_opacity,
            stroke=stroke,
            stroke_width=1.4,
        )
        if label:
            lx = x + 10 if label_side == "left" else x + w - 10
            anch = "start" if label_side == "left" else "end"
            self.text_lines(g, lx, y + h - 12, label, size=label_size, color=txt, bold=True, anchor=anch, family=self.serif)
        return g

    # ------------------------------------------------------------------
    # 2. Compute & Control Modules
    # ------------------------------------------------------------------
    def module_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        subtitle: str = "",
        color: str = "blue",
        rx: float = 6,
        stroke_w: float = 1.5,
        title_size: float = 13,
        sub_size: float = 10.5,
        bold: bool = True,
        dashed: bool = False,
        shadow: bool = False,
        gradient: bool = False,
        hatch: str | None = None,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a styled hardware/software module block with optional gradient, shadow, or hatch."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        box_fill = self._ensure_vgrad(_lighten(fill, 0.35), _darken(fill, 0.05)) if gradient else fill
        _el(
            g,
            "rect",
            x=x,
            y=y,
            width=w,
            height=h,
            rx=rx,
            fill=box_fill,
            stroke=stroke,
            stroke_width=stroke_w,
            stroke_dasharray="5,3" if dashed else None,
            filter="url(#soft-shadow)" if shadow else None,
        )
        if hatch in ("dot", "diag"):
            _el(g, "rect", x=x, y=y, width=w, height=h, rx=rx, fill=f"url(#{hatch}-hatch)")

        if subtitle:
            self.text_lines(g, x + w / 2, y + h * 0.36, title, size=title_size, color=txt, bold=bold)
            self.text_lines(g, x + w / 2, y + h * 0.72, subtitle, size=sub_size, color=txt, bold=False)
        else:
            self.text_lines(g, x + w / 2, y + h / 2, title, size=title_size, color=txt, bold=bold)
        return g

    def chip_icon(
        self,
        cx: float,
        cy: float,
        size: float = 34,
        pins: int = 4,
        color: str = "dark",
        label: str = "",
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a crisp IC / FPGA chip icon with peripheral pins."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        body = size * 0.68
        pin_len = size * 0.16
        x0, y0 = cx - body / 2, cy - body / 2
        # Pins on all 4 sides
        for i in range(pins):
            frac = (i + 0.5) / pins
            px = x0 + frac * body
            py = y0 + frac * body
            _el(g, "line", x1=px, y1=y0 - pin_len, x2=px, y2=y0, stroke=stroke, stroke_width=1.8)
            _el(g, "line", x1=px, y1=y0 + body, x2=px, y2=y0 + body + pin_len, stroke=stroke, stroke_width=1.8)
            _el(g, "line", x1=x0 - pin_len, y1=py, x2=x0, y2=py, stroke=stroke, stroke_width=1.8)
            _el(g, "line", x1=x0 + body, y1=py, x2=x0 + body + pin_len, y2=py, stroke=stroke, stroke_width=1.8)
        _el(g, "rect", x=x0, y=y0, width=body, height=body, rx=3, fill=fill, stroke=stroke, stroke_width=1.8)
        inner = body * 0.58
        _el(g, "rect", x=cx - inner / 2, y=cy - inner / 2, width=inner, height=inner, rx=1.5, fill="none", stroke=txt, stroke_width=1.1, stroke_opacity=0.65)
        if label:
            self.text_lines(g, cx, cy, label, size=max(8.5, body * 0.34), color=txt, bold=True)
        return g

    def mux(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str = "MUX",
        orientation: str = "right",
        taper: float = 0.22,
        color: str = "amber",
        font_size: float = 11.5,
        gradient: bool = True,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a hardware trapezoid MUX or Arbiter."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        poly_fill = self._ensure_vgrad(_lighten(fill, 0.3), _darken(fill, 0.05)) if gradient else fill
        if orientation == "right":
            dy = h * taper
            pts = [(x, y), (x + w, y + dy), (x + w, y + h - dy), (x, y + h)]
        elif orientation == "left":
            dy = h * taper
            pts = [(x, y + dy), (x + w, y), (x + w, y + h), (x, y + h - dy)]
        elif orientation == "down":
            dx = w * taper
            pts = [(x, y), (x + w, y), (x + w - dx, y + h), (x + dx, y + h)]
        else:
            dx = w * taper
            pts = [(x + dx, y), (x + w - dx, y), (x + w, y + h), (x, y + h)]

        pstr = " ".join(f"{_fmt(px)},{_fmt(py)}" for px, py in pts)
        _el(g, "polygon", points=pstr, fill=poly_fill, stroke=stroke, stroke_width=1.6, stroke_linejoin="round")
        if label:
            self.text_lines(g, x + w / 2, y + h / 2, label, size=font_size, color=txt, bold=True)
        return g

    def op_circle(
        self,
        cx: float,
        cy: float,
        r: float = 12,
        symbol: str = "+",
        color: str = "amber",
        font_size: float | None = None,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a circular arithmetic/reduction operator node."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        _el(g, "circle", cx=cx, cy=cy, r=r, fill=fill, stroke=stroke, stroke_width=1.6)
        fs = font_size if font_size is not None else r * 1.25
        self.text_lines(g, cx, cy, symbol, size=fs, color=txt, bold=True)
        return g

    def adder_tree(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        leaves: int = 4,
        op: str = "+",
        color: str = "purple",
        orientation: str = "down",
        label: str = "",
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a clean binary reduction / precompute tree."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        _, stroke, txt = self.color(color)
        levels = max(2, int(round(math.log2(max(2, leaves)))) + 1)
        r = min(11.0, min(w, h) / (leaves * 2.3))

        coords: list[list[tuple[float, float]]] = []
        for lv in range(levels):
            n_nodes = max(1, leaves // (2**lv))
            frac = lv / max(1, levels - 1)
            row_pts: list[tuple[float, float]] = []
            for i in range(n_nodes):
                pos = (i + 0.5) / n_nodes
                if orientation == "down":
                    px = x + pos * w
                    py = y + r + frac * (h - 2 * r)
                else:
                    px = x + r + frac * (w - 2 * r)
                    py = y + pos * h
                row_pts.append((px, py))
            coords.append(row_pts)

        for lv in range(levels - 1):
            for i, (px, py) in enumerate(coords[lv]):
                tx, ty = coords[lv + 1][i // 2]
                _el(g, "line", x1=px, y1=py, x2=tx, y2=ty, stroke=stroke, stroke_width=1.5)

        for row_pts in coords:
            for px, py in row_pts:
                self.op_circle(px, py, r=r, symbol=op, color=color, parent=g)

        if label:
            self.text_lines(g, x + w / 2, y + h + 13, label, size=11.5, color=txt, bold=True)
        return g

    def crossbar(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        n_ports: int = 4,
        color: str = "slate",
        label: str = "Crossbar",
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a hardware crossbar / interconnect switch fabric with port matrix."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        _el(g, "rect", x=x, y=y, width=w, height=h, rx=6, fill=fill, stroke=stroke, stroke_width=1.6)
        pad = 10
        for i in range(n_ports):
            frac = (i + 0.5) / n_ports
            py = y + pad + frac * (h - 2 * pad)
            px = x + pad + frac * (w - 2 * pad)
            _el(g, "line", x1=x + 5, y1=py, x2=x + w - 5, y2=py, stroke=stroke, stroke_width=1.0, stroke_opacity=0.45)
            _el(g, "line", x1=px, y1=y + 5, x2=px, y2=y + h - 5, stroke=stroke, stroke_width=1.0, stroke_opacity=0.45)
            # Highlight diagonal switch dots
            _el(g, "circle", cx=px, cy=py, r=2.6, fill=stroke)
        if label:
            _el(g, "rect", x=x + w * 0.16, y=y + h / 2 - 9, width=w * 0.68, height=18, rx=3, fill="#FFFFFF", fill_opacity=0.88)
            self.text_lines(g, x + w / 2, y + h / 2, label, size=10.5, color=txt, bold=True)
        return g

    def pe_grid(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        rows: int = 3,
        cols: int = 4,
        cell_label: str = "PE",
        color: str = "slate",
        highlight: tuple[int, int] | None = None,
        cascade_arrows: bool = False,
        broadcast_arrows: bool = False,
        gap_x: float = 14,
        gap_y: float = 14,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a 2D systolic / AIE tile array with optional cascade & broadcast interconnects."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        cw = (w - (cols - 1) * gap_x) / cols
        ch = (h - (rows - 1) * gap_y) / rows

        for r in range(rows):
            for c in range(cols):
                cx = x + c * (cw + gap_x)
                cy = y + r * (ch + gap_y)
                is_hi = highlight == (r, c)
                self.module_box(
                    cx,
                    cy,
                    cw,
                    ch,
                    title=cell_label,
                    color="amber" if is_hi else color,
                    rx=5,
                    title_size=min(12.5, ch * 0.36),
                    hatch="dot" if is_hi else None,
                    parent=g,
                )
                if cascade_arrows and c < cols - 1:
                    self.ortho_arrow(
                        [(cx + cw, cy + ch / 2), (cx + cw + gap_x, cy + ch / 2)],
                        color="amber",
                        stroke_w=1.7,
                        arrow_size=6.5,
                        parent=g,
                    )
                if broadcast_arrows and r < rows - 1:
                    self.ortho_arrow(
                        [(cx + cw / 2, cy + ch), (cx + cw / 2, cy + ch + gap_y)],
                        color="blue",
                        stroke_w=1.7,
                        arrow_size=6.5,
                        parent=g,
                    )
        return g

    # ------------------------------------------------------------------
    # 3. Memory, LUT Tables, Matrices, FIFOs, Bit-Packing
    # ------------------------------------------------------------------
    def mem_stack(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        layers: int = 3,
        dx: float = 5.5,
        dy: float = -4.5,
        color: str = "green",
        rx: float = 4,
        font_size: float = 12.5,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a 3D stacked SRAM / BRAM / LUT / Cache memory bank."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        for i in range(layers - 1, -1, -1):
            ox, oy = x + i * dx, y + i * dy
            layer_fill = _lighten(fill, 0.16 * i) if i > 0 else fill
            _el(g, "rect", x=ox, y=oy, width=w, height=h, rx=rx, fill=layer_fill, stroke=stroke, stroke_width=1.5)
        self.text_lines(g, x + w / 2, y + h / 2, label, size=font_size, color=txt, bold=True)
        return g

    def lut_table_3d(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        rows: Sequence[Sequence[str]],
        layers: int = 3,
        dx: float = 6,
        dy: float = -5,
        color: str = "green",
        header: str = "",
        font_size: float = 10.5,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a TeLLMe-style 3D stacked LUT / Memory table showing actual entries inside the front slice."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        for i in range(layers - 1, 0, -1):
            _el(
                g,
                "rect",
                x=x + i * dx,
                y=y + i * dy,
                width=w,
                height=h,
                rx=3,
                fill=_lighten(fill, 0.22 * i),
                stroke=stroke,
                stroke_width=1.4,
            )
        # Front table slice
        _el(g, "rect", x=x, y=y, width=w, height=h, rx=3, fill=fill, stroke=stroke, stroke_width=1.7)
        top_y = y
        if header:
            hh = font_size + 8
            _el(g, "rect", x=x, y=y, width=w, height=hh, rx=3, fill=stroke)
            self.text_lines(g, x + w / 2, y + hh / 2, header, size=font_size, color="#FFFFFF", bold=True)
            top_y = y + hh

        n_r = max(1, len(rows))
        n_c = max(1, max(len(r) for r in rows))
        rh = (y + h - top_y) / n_r
        cw = w / n_c
        for ri, row in enumerate(rows):
            ry = top_y + ri * rh
            if ri > 0:
                _el(g, "line", x1=x, y1=ry, x2=x + w, y2=ry, stroke=stroke, stroke_width=0.9, stroke_opacity=0.55)
            for ci, val in enumerate(row):
                cx = x + ci * cw
                if ci > 0 and ri == 0:
                    _el(g, "line", x1=cx, y1=top_y, x2=cx, y2=y + h, stroke=stroke, stroke_width=0.9, stroke_opacity=0.55)
                if val:
                    self.text_lines(g, cx + cw / 2, ry + rh / 2, val, size=font_size, color=txt, bold=True, family=self.mono)
        return g

    def hbm_stack(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        dies: int = 4,
        label: str = "HBM2E",
        color: str = "teal",
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a 3D stacked HBM / DRAM memory module with base logic die."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        base_h = h * 0.24
        die_gap = 3.0
        die_h = (h - base_h - dies * die_gap) / max(1, dies)
        # Base logic die
        _el(g, "rect", x=x - 3, y=y + h - base_h, width=w + 6, height=base_h, rx=3, fill=stroke, stroke="#1F2937", stroke_width=1.4)
        self.text_lines(g, x + w / 2, y + h - base_h / 2, label, size=11, color="#FFFFFF", bold=True)
        # Stacked DRAM dies
        for i in range(dies):
            dy = y + i * (die_h + die_gap)
            _el(g, "rect", x=x, y=dy, width=w, height=die_h, rx=2.5, fill=self._ensure_vgrad(_lighten(fill, 0.3), fill), stroke=stroke, stroke_width=1.3)
        return g

    def fifo_cells(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        cells: Sequence[str] | int = 6,
        color: str = "blue",
        cell_colors: Sequence[str] | None = None,
        label: str = "",
        label_pos: str = "bottom",
        font_size: float = 10.5,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a slotted FIFO queue, register bank, or vector element strip."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        labels = [""] * cells if isinstance(cells, int) else list(cells)
        n = max(1, len(labels))
        cw = w / n
        _, base_stroke, base_txt = self.color(color)

        for i, cell_txt in enumerate(labels):
            cname = cell_colors[i] if (cell_colors and i < len(cell_colors)) else color
            cf, cs, ct = self.color(cname)
            cx = x + i * cw
            _el(g, "rect", x=cx, y=y, width=cw, height=h, fill=cf, stroke=cs, stroke_width=1.15)
            if cell_txt:
                self.text_lines(g, cx + cw / 2, y + h / 2, cell_txt, size=font_size, color=ct, bold=True)

        _el(g, "rect", x=x, y=y, width=w, height=h, fill="none", stroke=base_stroke, stroke_width=1.7)
        if label:
            ly = y + h + 13 if label_pos == "bottom" else y - 9
            self.text_lines(g, x + w / 2, ly, label, size=font_size + 0.5, color=base_txt, bold=True)
        return g

    def matrix_grid(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        rows: int = 4,
        cols: int = 4,
        highlights: dict[tuple[int, int], tuple[str, str]] | None = None,
        title: str = "",
        gap: float = 2.0,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw an AIE4ML-style tiled matrix grid with color-coded sub-tiles."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        cw = (w - (cols - 1) * gap) / cols
        ch = (h - (rows - 1) * gap) / rows
        hl = highlights or {}
        for r in range(rows):
            for c in range(cols):
                cx = x + c * (cw + gap)
                cy = y + r * (ch + gap)
                if (r, c) in hl:
                    cname, lbl = hl[(r, c)]
                    fill, stroke, txt = self.color(cname)
                else:
                    fill, stroke, txt, lbl = "#FFFFFF", "#94A3B8", "#334155", ""
                _el(g, "rect", x=cx, y=cy, width=cw, height=ch, rx=1.5, fill=fill, stroke=stroke, stroke_width=1.1)
                if lbl:
                    self.text_lines(g, cx + cw / 2, cy + ch / 2, lbl, size=min(10.5, ch * 0.52), color=txt, bold=True, family=self.serif, italic=True)
        if title:
            self.text_lines(g, x + w / 2, y + h + 13, title, size=12, color="#111827", bold=False, italic=True, family=self.serif)
        return g

    def bit_row(
        self,
        x: float,
        y: float,
        colors: Sequence[str],
        r: float = 7.5,
        gap: float = 2.5,
        strike: bool = False,
        right_label: str = "",
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a bit-packing circle strip (like FPL-185 multiplier packing)."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        step = 2 * r + gap
        for i, col in enumerate(colors):
            cx = x + r + i * step
            if col == "pad":
                _el(g, "circle", cx=cx, cy=y, r=r, fill="#D1D5DB", stroke="none")
            else:
                fill, stroke, _ = self.color(col)
                _el(g, "circle", cx=cx, cy=y, r=r, fill=fill, stroke=stroke, stroke_width=1.4)
                if strike:
                    _el(g, "line", x1=cx - r, y1=y, x2=cx + r, y2=y, stroke="#111827", stroke_width=1.1)
        if right_label:
            rx = x + len(colors) * step + 6
            self.text_lines(g, rx, y, right_label, size=11.5, color="#111827", bold=True, anchor="start")
        return g

    # ------------------------------------------------------------------
    # 4. Dataflow Pipes, Arrows, Bus Ticks, Curly Braces, Code Cards
    # ------------------------------------------------------------------
    def pipe_arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        width: float = 16,
        head_len: float = 14,
        head_w: float = 26,
        color: str = "silver",
        label: str = "",
        gradient: bool = True,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a wide metallic/gradient-shaded dataflow pipeline arrow."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist < 1e-3:
            return g
        ux, uy = dx / dist, dy / dist
        px, py = -uy, ux
        shaft_end = max(0.0, dist - head_len)
        hw, hh = width / 2.0, head_w / 2.0

        pts = [
            (x1 + px * hw, y1 + py * hw),
            (x1 + ux * shaft_end + px * hw, y1 + uy * shaft_end + py * hw),
            (x1 + ux * shaft_end + px * hh, y1 + uy * shaft_end + py * hh),
            (x2, y2),
            (x1 + ux * shaft_end - px * hh, y1 + uy * shaft_end - py * hh),
            (x1 + ux * shaft_end - px * hw, y1 + uy * shaft_end - py * hw),
            (x1 - px * hw, y1 - py * hw),
        ]
        pstr = " ".join(f"{_fmt(a)},{_fmt(b)}" for a, b in pts)
        is_horiz = abs(dx) >= abs(dy)
        pfill = self._ensure_pipe_grad(fill, horiz=is_horiz) if gradient else fill
        _el(g, "polygon", points=pstr, fill=pfill, stroke=stroke, stroke_width=1.4, stroke_linejoin="round")
        if label:
            mx, my = (x1 + x1 + ux * shaft_end) / 2.0, (y1 + y1 + uy * shaft_end) / 2.0
            self.text_lines(g, mx, my, label, size=10.5, color=txt, bold=True)
        return g

    def ortho_arrow(
        self,
        points: Sequence[tuple[float, float]],
        color: str = "ink",
        stroke_w: float = 1.8,
        dashed: bool = False,
        bidirectional: bool = False,
        arrow_size: float = 8.0,
        label: str = "",
        label_offset: tuple[float, float] = (0, -8),
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a clean orthogonal polyline arrow."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        _, stroke, txt = self.color(color)
        marker_end = self._ensure_marker(stroke, size=arrow_size)
        marker_start = marker_end if bidirectional else None
        d = " ".join(
            f"{'M' if i == 0 else 'L'} {_fmt(px)} {_fmt(py)}" for i, (px, py) in enumerate(points)
        )
        _el(
            g,
            "path",
            d=d,
            fill="none",
            stroke=stroke,
            stroke_width=stroke_w,
            stroke_dasharray="5,3.5" if dashed else None,
            stroke_linejoin="round",
            marker_end=marker_end,
            marker_start=marker_start,
        )
        if label and len(points) >= 2:
            mid = len(points) // 2
            mx = (points[mid - 1][0] + points[mid][0]) / 2.0 + label_offset[0]
            my = (points[mid - 1][1] + points[mid][1]) / 2.0 + label_offset[1]
            self.text_lines(g, mx, my, label, size=10.5, color=txt, bold=True)
        return g

    def curved_arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        cx: float,
        cy: float,
        color: str = "slate",
        stroke_w: float = 1.9,
        dashed: bool = False,
        dotted: bool = False,
        arrow_size: float = 8.0,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a smooth quadratic Bézier arrow."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        _, stroke, _ = self.color(color)
        dash = "2.2,4.2" if dotted else ("5.5,3.5" if dashed else None)
        _el(
            g,
            "path",
            d=f"M {_fmt(x1)} {_fmt(y1)} Q {_fmt(cx)} {_fmt(cy)} {_fmt(x2)} {_fmt(y2)}",
            fill="none",
            stroke=stroke,
            stroke_width=stroke_w,
            stroke_dasharray=dash,
            stroke_linecap="round" if dotted else None,
            marker_end=self._ensure_marker(stroke, size=arrow_size),
        )
        return g

    def bus_tick(
        self,
        x: float,
        y: float,
        label: str,
        color: str = "ink",
        size: float = 6.0,
        label_offset: tuple[float, float] = (0, -11),
        parent: ET.Element | None = None,
    ) -> ET.Element:
        """Draw a hardware bus bit-width slash tick ('/' across a wire) with width annotation."""
        g = _el(parent if parent is not None else self.root, "g")
        _, stroke, txt = self.color(color)
        _el(g, "line", x1=x - size * 0.6, y1=y + size, x2=x + size * 0.6, y2=y - size, stroke=stroke, stroke_width=1.6)
        self.text_lines(g, x + label_offset[0], y + label_offset[1], label, size=10, color=txt, bold=True, family=self.mono)
        return g

    def curly_brace(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        depth: float = 9.0,
        side: str = "top",
        label: str = "",
        color: str = "ink",
        parent: ET.Element | None = None,
    ) -> ET.Element:
        """Draw a publication-style horizontal or vertical dimension curly brace."""
        g = _el(parent if parent is not None else self.root, "g")
        _, stroke, txt = self.color(color)
        if side in ("top", "bottom"):
            s = -1.0 if side == "top" else 1.0
            xm = (x1 + x2) / 2.0
            q = min(depth, abs(x2 - x1) * 0.18)
            d = (
                f"M {_fmt(x1)} {_fmt(y1)} "
                f"Q {_fmt(x1)} {_fmt(y1 + s * depth * 0.55)} {_fmt(x1 + q)} {_fmt(y1 + s * depth * 0.55)} "
                f"L {_fmt(xm - q)} {_fmt(y1 + s * depth * 0.55)} "
                f"Q {_fmt(xm)} {_fmt(y1 + s * depth * 0.55)} {_fmt(xm)} {_fmt(y1 + s * depth)} "
                f"Q {_fmt(xm)} {_fmt(y1 + s * depth * 0.55)} {_fmt(xm + q)} {_fmt(y1 + s * depth * 0.55)} "
                f"L {_fmt(x2 - q)} {_fmt(y1 + s * depth * 0.55)} "
                f"Q {_fmt(x2)} {_fmt(y1 + s * depth * 0.55)} {_fmt(x2)} {_fmt(y1)}"
            )
            lx, ly = xm, y1 + s * (depth + 11)
        else:
            s = -1.0 if side == "left" else 1.0
            ym = (y1 + y2) / 2.0
            q = min(depth, abs(y2 - y1) * 0.18)
            d = (
                f"M {_fmt(x1)} {_fmt(y1)} "
                f"Q {_fmt(x1 + s * depth * 0.55)} {_fmt(y1)} {_fmt(x1 + s * depth * 0.55)} {_fmt(y1 + q)} "
                f"L {_fmt(x1 + s * depth * 0.55)} {_fmt(ym - q)} "
                f"Q {_fmt(x1 + s * depth * 0.55)} {_fmt(ym)} {_fmt(x1 + s * depth)} {_fmt(ym)} "
                f"Q {_fmt(x1 + s * depth * 0.55)} {_fmt(ym)} {_fmt(x1 + s * depth * 0.55)} {_fmt(ym + q)} "
                f"L {_fmt(x1 + s * depth * 0.55)} {_fmt(y2 - q)} "
                f"Q {_fmt(x1 + s * depth * 0.55)} {_fmt(y2)} {_fmt(x1)} {_fmt(y2)}"
            )
            lx, ly = x1 + s * (depth + 13), ym
        _el(g, "path", d=d, fill="none", stroke=stroke, stroke_width=1.4, stroke_linecap="round")
        if label:
            self.text_lines(g, lx, ly, label, size=11.5, color=txt, bold=True, italic=True, family=self.serif)
        return g

    def zoom_cone(
        self,
        src: tuple[float, float, float, float],
        dst: tuple[float, float, float, float],
        direction: str = "right",
        color: str = "slate",
        shaded: bool = True,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a dashed zoom-in cone (with optional subtle translucent fill) from src to dst."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, _ = self.color(color)
        sx, sy, sw, sh = src
        dx, dy, dw, dh = dst
        if direction == "right":
            poly = [(sx + sw, sy), (dx, dy), (dx, dy + dh), (sx + sw, sy + sh)]
            l1, l2 = (sx + sw, sy, dx, dy), (sx + sw, sy + sh, dx, dy + dh)
        else:
            poly = [(sx, sy + sh), (dx, dy), (dx + dw, dy), (sx + sw, sy + sh)]
            l1, l2 = (sx, sy + sh, dx, dy), (sx + sw, sy + sh, dx + dw, dy)
        if shaded:
            pstr = " ".join(f"{_fmt(a)},{_fmt(b)}" for a, b in poly)
            _el(g, "polygon", points=pstr, fill=fill, fill_opacity=0.22, stroke="none")
        for a, b, c, d in (l1, l2):
            _el(g, "line", x1=a, y1=b, x2=c, y2=d, stroke=stroke, stroke_width=1.5, stroke_dasharray="5,3.5")
        return g

    def code_card(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        lines: Sequence[tuple[str, str]],
        title: str = "USER API",
        color: str = "amber",
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw an AIE4ML-style folded-corner dashed code/API card with syntax coloring.

        lines: sequence of (text, kind) where kind in ('comment', 'code', 'kw').
        """
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, _ = self.color(color)
        fold = 16
        pts = [(x + fold, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y + fold)]
        pstr = " ".join(f"{_fmt(a)},{_fmt(b)}" for a, b in pts)
        _el(g, "polygon", points=pstr, fill=_lighten(fill, 0.35), stroke=stroke, stroke_width=1.4, stroke_dasharray="5,3")
        if title:
            self.module_box(x + w * 0.2, y - 13, w * 0.68, 24, title=title, color="blue", rx=5, title_size=11.5, gradient=True, parent=g)
        cmap = {"comment": "#15803D", "code": "#991B1B", "kw": "#1D4ED8"}
        step = (h - 24) / max(1, len(lines))
        for i, (txt, kind) in enumerate(lines):
            ly = y + 20 + i * step + step * 0.35
            self.text_lines(g, x + 10, ly, txt, size=10.5, color=cmap.get(kind, "#1F2937"), bold=(kind == "code"), anchor="start", family=self.mono)
        return g

    def pipeline_staircase(
        self,
        x: float,
        y: float,
        stages: Sequence[str],
        stage_w: float = 88,
        stage_h: float = 22,
        step_x: float = 36,
        colors: Sequence[str] | None = None,
        font_size: float = 10.5,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw an overlapped execution pipeline staircase."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        default_cols = ["teal", "amber", "blue", "green", "purple", "slate"]
        for i, name in enumerate(stages):
            col = colors[i % len(colors)] if colors else default_cols[i % len(default_cols)]
            self.module_box(
                x + i * step_x,
                y + i * stage_h,
                stage_w,
                stage_h,
                title=name,
                color=col,
                rx=3,
                stroke_w=1.3,
                title_size=font_size,
                parent=g,
            )
        return g

    def legend_bar(
        self,
        x: float,
        y: float,
        items: Iterable[tuple[str, str, str]],
        spacing: float = 155,
        font_size: float = 11.5,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a horizontal legend bar. Each item is (kind, color, label), kind in ('box','line','dashed')."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        cx = x
        for kind, col, lbl in items:
            fill, stroke, txt = self.color(col)
            if kind == "box":
                _el(g, "rect", x=cx, y=y - 5.5, width=16, height=11, rx=2, fill=fill, stroke=stroke, stroke_width=1.4)
            else:
                _el(
                    g,
                    "line",
                    x1=cx,
                    y1=y,
                    x2=cx + 22,
                    y2=y,
                    stroke=stroke,
                    stroke_width=2.0,
                    stroke_dasharray="5,3" if kind == "dashed" else None,
                    marker_end=self._ensure_marker(stroke, size=6.5),
                )
            self.text_lines(g, cx + 27, y, lbl, size=font_size, color=txt, bold=True, anchor="start")
            cx += spacing
        return g

    def subfig_label(
        self,
        cx: float,
        y: float,
        text: str,
        size: float = 14.5,
        parent: ET.Element | None = None,
    ) -> ET.Element:
        """Draw a serif bold academic subfigure caption such as '(a) Detailed Design of ...'."""
        g = parent if parent is not None else self.root
        return self.text_lines(g, cx, y, text, size=size, color="#111827", bold=True, family=self.serif)

    def save(self, path: str | Path) -> Path:
        p = Path(path)
        ET.indent(self.root, space="  ")
        ET.ElementTree(self.root).write(p, encoding="utf-8", xml_declaration=True)
        return p
