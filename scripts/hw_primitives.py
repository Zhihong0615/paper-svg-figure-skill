#!/usr/bin/env python3
"""Publication-grade SVG hardware & architecture diagram component library.

Zero external dependencies (Python standard library only). Distilled from 101
verified 1:1 vector exemplars from ACM FPGA, IEEE FCCM, and FPL 2026 papers.

Usage:
    import sys
    sys.path.insert(0, "<SKILL_DIR>/scripts")
    from hw_primitives import SvgCanvas

    c = SvgCanvas(1200, 620, palette="tellme_pastel")
    c.zone(30, 30, 540, 520, title="Accelerator Core", color="blue", style="dashed")
    c.mem_stack(60, 90, 140, 90, "Weight\nBRAM", layers=3, color="green")
    c.mux(240, 100, 42, 70, label="MUX", color="amber")
    c.save("out.svg")
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable, Sequence
from xml.etree import ElementTree as ET


# Each semantic color token is (fill, stroke, text_color)
PALETTES: dict[str, dict[str, tuple[str, str, str]]] = {
    "tellme_pastel": {
        "blue": ("#DCEAF7", "#4A7EBB", "#1B2A4A"),
        "green": ("#D9EAD3", "#5B9A4A", "#1E3A1E"),
        "amber": ("#FFF0C2", "#D49B2A", "#3D2B00"),
        "orange": ("#FCE2CC", "#D67A2E", "#422006"),
        "rose": ("#F9D8D8", "#C85A5A", "#4A1818"),
        "purple": ("#E8DFF2", "#8362AD", "#2D1B4E"),
        "teal": ("#D1EFEA", "#3B9A8C", "#133B36"),
        "slate": ("#F2F4F7", "#6B7280", "#1F2937"),
        "dark": ("#4B5563", "#1F2937", "#FFFFFF"),
        "ink": ("#1F2937", "#1F2937", "#1F2937"),
        "white": ("#FFFFFF", "#374151", "#111827"),
    },
    "aie4ml_vivid": {
        "blue": ("#CFE2F3", "#2B6CB0", "#1A365D"),
        "green": ("#C6E6C6", "#2F855A", "#1C4532"),
        "amber": ("#FDE68A", "#B7791F", "#451A03"),
        "orange": ("#FBD38D", "#C05621", "#4A1D08"),
        "rose": ("#FED7D7", "#C53030", "#63171B"),
        "purple": ("#E9D8FD", "#6B46C1", "#322659"),
        "teal": ("#B2F5EA", "#2C7A7B", "#1D4044"),
        "slate": ("#EDF2F7", "#4A5568", "#1A202C"),
        "dark": ("#374151", "#111827", "#FFFFFF"),
        "ink": ("#111827", "#111827", "#111827"),
        "white": ("#FFFFFF", "#2D3748", "#111827"),
    },
    "ieee_muted": {
        "blue": ("#E3ECF5", "#3B6998", "#162A3E"),
        "green": ("#E2EFE5", "#4D8A5E", "#1A3522"),
        "amber": ("#F7EED3", "#B8933B", "#3A2D0C"),
        "orange": ("#F7E4D5", "#BD6F38", "#3D1F0B"),
        "rose": ("#F3DFDF", "#AD5454", "#3E1717"),
        "purple": ("#EAE4F2", "#755F99", "#281D3B"),
        "teal": ("#DFEFEF", "#3D8282", "#153333"),
        "slate": ("#F3F4F6", "#6B7280", "#1F2937"),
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


class SvgCanvas:
    """High-level parametric SVG canvas for academic hardware/architecture figures."""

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
        # Soft drop shadow filter
        flt = _el(self.defs, "filter", id="soft-shadow", x="-6%", y="-6%", width="114%", height="118%")
        _el(flt, "feDropShadow", dx=0, dy=2, stdDeviation=2.2, flood_color="#000000", flood_opacity=0.12)

        # Dot hatch pattern (for highlighted tiles/modules)
        pat = _el(self.defs, "pattern", id="dot-hatch", width=8, height=8, patternUnits="userSpaceOnUse")
        _el(pat, "circle", cx=2.5, cy=2.5, r=1.2, fill="#6B7280", fill_opacity=0.45)

        # Diagonal hatch pattern
        dpat = _el(
            self.defs,
            "pattern",
            id="diag-hatch",
            width=8,
            height=8,
            patternUnits="userSpaceOnUse",
            patternTransform="rotate(45)",
        )
        _el(dpat, "line", x1=0, y1=0, x2=0, y2=8, stroke="#6B7280", stroke_width=1.4, stroke_opacity=0.35)

    def color(self, name_or_hex: str) -> tuple[str, str, str]:
        if name_or_hex in self.pal:
            return self.pal[name_or_hex]
        return (name_or_hex, "#374151", "#111827")

    def _ensure_marker(self, stroke_hex: str, size: float = 8.0) -> str:
        safe = stroke_hex.lstrip("#").lower()
        mid = f"arr-{safe}-{int(size)}"
        if mid not in self._markers:
            self._markers.add(mid)
            m = _el(
                self.defs,
                "marker",
                id=mid,
                viewBox="0 0 10 10",
                refX=8.5,
                refY=5,
                markerWidth=size,
                markerHeight=size,
                orient="auto-start-reverse",
                markerUnits="userSpaceOnUse",
            )
            _el(m, "path", d="M 0 1.2 L 9.5 5 L 0 8.8 L 2.2 5 Z", fill=stroke_hex)
        return f"url(#{mid})"

    def _ensure_vgrad(self, top_hex: str, bot_hex: str) -> str:
        gid = f"vg-{top_hex.lstrip('#').lower()}-{bot_hex.lstrip('#').lower()}"
        if gid not in self._grads:
            self._grads.add(gid)
            g = _el(self.defs, "linearGradient", id=gid, x1="0%", y1="0%", x2="0%", y2="100%")
            _el(g, "stop", offset="0%", stop_color=top_hex)
            _el(g, "stop", offset="100%", stop_color=bot_hex)
        return f"url(#{gid})"

    def group(self, gid: str, parent: ET.Element | None = None) -> ET.Element:
        return _el(parent if parent is not None else self.root, "g", id=gid)

    def text_lines(
        self,
        parent: ET.Element,
        cx: float,
        cy: float,
        text: str,
        size: float = 14,
        color: str = "#1F2937",
        bold: bool = False,
        italic: bool = False,
        anchor: str = "middle",
        family: str | None = None,
        line_height: float = 1.25,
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

    # ------------------------------------------------------------------
    # 1. Container Zones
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
        rx: float = 12,
        stroke_w: float = 2.0,
        title_size: float = 15,
        fill_opacity: float = 0.45,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a semantic container zone (dashed, solid, or header-tab)."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        dash = "7,5" if style == "dashed" else None
        bg_fill = fill if style in ("tinted", "tab", "solid") else "#FFFFFF"
        bg_op = fill_opacity if style == "tinted" else (0.28 if style == "dashed" else 1.0)
        if style == "dashed" and color == "slate":
            bg_fill, bg_op = "#FAFBFD", 1.0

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
        )

        if title:
            if title_pos == "tab":
                tab_h = title_size + 14
                _el(g, "rect", x=x, y=y, width=w, height=tab_h, rx=rx, fill=stroke)
                _el(g, "rect", x=x, y=y + tab_h - rx, width=w, height=rx, fill=stroke)
                self.text_lines(g, x + w / 2, y + tab_h / 2, title, size=title_size, color="#FFFFFF", bold=True)
            elif title_pos == "top-center":
                self.text_lines(g, x + w / 2, y - 10, title, size=title_size, color=txt, bold=True)
            elif title_pos == "top-right":
                self.text_lines(
                    g, x + w - 12, y + title_size + 6, title, size=title_size, color=txt, bold=True, anchor="end"
                )
            else:  # top-left inside
                self.text_lines(
                    g, x + 12, y + title_size + 6, title, size=title_size, color=txt, bold=True, anchor="start"
                )
        return g

    # ------------------------------------------------------------------
    # 2. Module Box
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
        rx: float = 8,
        stroke_w: float = 1.8,
        title_size: float = 14,
        sub_size: float = 11.5,
        bold: bool = True,
        dashed: bool = False,
        shadow: bool = False,
        hatch: str | None = None,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a styled hardware/software module block."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        _el(
            g,
            "rect",
            x=x,
            y=y,
            width=w,
            height=h,
            rx=rx,
            fill=fill,
            stroke=stroke,
            stroke_width=stroke_w,
            stroke_dasharray="5,3" if dashed else None,
            filter="url(#soft-shadow)" if shadow else None,
        )
        if hatch in ("dot", "diag"):
            _el(g, "rect", x=x, y=y, width=w, height=h, rx=rx, fill=f"url(#{hatch}-hatch)")

        if subtitle:
            self.text_lines(g, x + w / 2, y + h * 0.37, title, size=title_size, color=txt, bold=bold)
            self.text_lines(g, x + w / 2, y + h * 0.72, subtitle, size=sub_size, color=txt, bold=False)
        else:
            self.text_lines(g, x + w / 2, y + h / 2, title, size=title_size, color=txt, bold=bold)
        return g

    # ------------------------------------------------------------------
    # 3. 3D Stacked Memory / BRAM / LUT Bank
    # ------------------------------------------------------------------
    def mem_stack(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        layers: int = 3,
        dx: float = 6,
        dy: float = -5,
        color: str = "green",
        rx: float = 5,
        font_size: float = 13,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a 3D stacked SRAM / BRAM / LUT / Cache memory bank."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        for i in range(layers - 1, -1, -1):
            ox, oy = x + i * dx, y + i * dy
            _el(
                g,
                "rect",
                x=ox,
                y=oy,
                width=w,
                height=h,
                rx=rx,
                fill=fill,
                stroke=stroke,
                stroke_width=1.6,
            )
        self.text_lines(g, x + w / 2, y + h / 2, label, size=font_size, color=txt, bold=True)
        return g

    # ------------------------------------------------------------------
    # 4. Slotted FIFO / Register / Vector Strip
    # ------------------------------------------------------------------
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
        font_size: float = 11.5,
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
            _el(g, "rect", x=cx, y=y, width=cw, height=h, fill=cf, stroke=cs, stroke_width=1.3)
            if cell_txt:
                self.text_lines(g, cx + cw / 2, y + h / 2, cell_txt, size=font_size, color=ct, bold=True)

        _el(g, "rect", x=x, y=y, width=w, height=h, fill="none", stroke=base_stroke, stroke_width=1.8)
        if label:
            ly = y + h + 14 if label_pos == "bottom" else y - 10
            self.text_lines(g, x + w / 2, ly, label, size=font_size + 0.5, color=base_txt, bold=True)
        return g

    # ------------------------------------------------------------------
    # 5. Trapezoid MUX / Arbiter
    # ------------------------------------------------------------------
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
        font_size: float = 12,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a hardware trapezoid MUX or Arbiter."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        if orientation == "right":
            dy = h * taper
            pts = [(x, y), (x + w, y + dy), (x + w, y + h - dy), (x, y + h)]
        elif orientation == "left":
            dy = h * taper
            pts = [(x, y + dy), (x + w, y), (x + w, y + h), (x, y + h - dy)]
        elif orientation == "down":
            dx = w * taper
            pts = [(x, y), (x + w, y), (x + w - dx, y + h), (x + dx, y + h)]
        else:  # up
            dx = w * taper
            pts = [(x + dx, y), (x + w - dx, y), (x + w, y + h), (x, y + h)]

        pstr = " ".join(f"{_fmt(px)},{_fmt(py)}" for px, py in pts)
        _el(g, "polygon", points=pstr, fill=fill, stroke=stroke, stroke_width=1.8, stroke_linejoin="round")
        if label:
            self.text_lines(g, x + w / 2, y + h / 2, label, size=font_size, color=txt, bold=True)
        return g

    # ------------------------------------------------------------------
    # 6. Operator Circle (+, ×, ÷, ⊕, ⊗, σ)
    # ------------------------------------------------------------------
    def op_circle(
        self,
        cx: float,
        cy: float,
        r: float = 14,
        symbol: str = "+",
        color: str = "amber",
        font_size: float | None = None,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a circular arithmetic/reduction operator node."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        fill, stroke, txt = self.color(color)
        _el(g, "circle", cx=cx, cy=cy, r=r, fill=fill, stroke=stroke, stroke_width=1.8)
        fs = font_size if font_size is not None else r * 1.25
        self.text_lines(g, cx, cy, symbol, size=fs, color=txt, bold=True)
        return g

    # ------------------------------------------------------------------
    # 7. Binary Adder / ALU Reduction Tree
    # ------------------------------------------------------------------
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
        r = min(12.0, min(w, h) / (leaves * 2.2))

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
                else:  # right
                    px = x + r + frac * (w - 2 * r)
                    py = y + pos * h
                row_pts.append((px, py))
            coords.append(row_pts)

        # Draw edges first
        for lv in range(levels - 1):
            for i, (px, py) in enumerate(coords[lv]):
                tx, ty = coords[lv + 1][i // 2]
                _el(g, "line", x1=px, y1=py, x2=tx, y2=ty, stroke=stroke, stroke_width=1.6)

        # Draw operator circles
        for row_pts in coords:
            for px, py in row_pts:
                self.op_circle(px, py, r=r, symbol=op, color=color, parent=g)

        if label:
            self.text_lines(g, x + w / 2, y + h + 15, label, size=12, color=txt, bold=True)
        return g

    # ------------------------------------------------------------------
    # 8. 2D PE / Tile Array Grid (with optional cascade & broadcast)
    # ------------------------------------------------------------------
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
        gap_x: float = 16,
        gap_y: float = 16,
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
                    rx=6,
                    title_size=min(13, ch * 0.36),
                    hatch="dot" if is_hi else None,
                    parent=g,
                )
                if cascade_arrows and c < cols - 1:
                    self.ortho_arrow(
                        [(cx + cw, cy + ch / 2), (cx + cw + gap_x, cy + ch / 2)],
                        color="amber",
                        stroke_w=1.8,
                        parent=g,
                    )
                if broadcast_arrows and r < rows - 1:
                    self.ortho_arrow(
                        [(cx + cw / 2, cy + ch), (cx + cw / 2, cy + ch + gap_y)],
                        color="blue",
                        stroke_w=1.8,
                        parent=g,
                    )
        return g

    # ------------------------------------------------------------------
    # 9. Wide Shaded Dataflow Pipe Arrow
    # ------------------------------------------------------------------
    def pipe_arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        width: float = 18,
        head_len: float = 16,
        head_w: float = 28,
        color: str = "blue",
        label: str = "",
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a wide filled dataflow pipeline arrow (e.g., wide bus / activation stream)."""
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
        _el(g, "polygon", points=pstr, fill=fill, stroke=stroke, stroke_width=1.6, stroke_linejoin="round")
        if label:
            mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            self.text_lines(g, mx, my, label, size=11, color=txt, bold=True)
        return g

    # ------------------------------------------------------------------
    # 10. Orthogonal & Curved Arrows
    # ------------------------------------------------------------------
    def ortho_arrow(
        self,
        points: Sequence[tuple[float, float]],
        color: str = "ink",
        stroke_w: float = 2.0,
        dashed: bool = False,
        bidirectional: bool = False,
        arrow_size: float = 8.5,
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
            stroke_dasharray="5,4" if dashed else None,
            stroke_linejoin="round",
            marker_end=marker_end,
            marker_start=marker_start,
        )
        if label and len(points) >= 2:
            mid = len(points) // 2
            mx = (points[mid - 1][0] + points[mid][0]) / 2.0 + label_offset[0]
            my = (points[mid - 1][1] + points[mid][1]) / 2.0 + label_offset[1]
            self.text_lines(g, mx, my, label, size=11.5, color=txt, bold=True)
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
        stroke_w: float = 2.0,
        dashed: bool = False,
        dotted: bool = False,
        arrow_size: float = 8.5,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a smooth quadratic Bézier arrow (ideal for zoom transitions & callouts)."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        _, stroke, _ = self.color(color)
        dash = "2.5,4" if dotted else ("6,4" if dashed else None)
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

    # ------------------------------------------------------------------
    # 11. Zoom-In Callout Cone
    # ------------------------------------------------------------------
    def zoom_cone(
        self,
        src: tuple[float, float, float, float],
        dst: tuple[float, float, float, float],
        direction: str = "right",
        color: str = "slate",
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw dashed zoom-in lines linking src=(x,y,w,h) to expanded dst=(x,y,w,h)."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        _, stroke, _ = self.color(color)
        sx, sy, sw, sh = src
        dx, dy, dw, dh = dst
        if direction == "right":
            l1 = (sx + sw, sy, dx, dy)
            l2 = (sx + sw, sy + sh, dx, dy + dh)
        else:  # down
            l1 = (sx, sy + sh, dx, dy)
            l2 = (sx + sw, sy + sh, dx + dw, dy)
        for a, b, c, d in (l1, l2):
            _el(g, "line", x1=a, y1=b, x2=c, y2=d, stroke=stroke, stroke_width=1.5, stroke_dasharray="5,4")
        return g

    # ------------------------------------------------------------------
    # 12. Overlapped Dataflow Pipeline Staircase
    # ------------------------------------------------------------------
    def pipeline_staircase(
        self,
        x: float,
        y: float,
        stages: Sequence[str],
        stage_w: float = 96,
        stage_h: float = 26,
        step_x: float = 42,
        colors: Sequence[str] | None = None,
        font_size: float = 11.5,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw an overlapped execution pipeline staircase (e.g., LOAD / QUANT / MAC / WRITE)."""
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
                stroke_w=1.4,
                title_size=font_size,
                parent=g,
            )
        return g

    # ------------------------------------------------------------------
    # 13. Legend Bar & Subfigure Labels
    # ------------------------------------------------------------------
    def legend_bar(
        self,
        x: float,
        y: float,
        items: Iterable[tuple[str, str, str]],
        spacing: float = 155,
        font_size: float = 12,
        parent: ET.Element | None = None,
        gid: str | None = None,
    ) -> ET.Element:
        """Draw a horizontal legend bar. Each item is (kind, color, label), kind in ('box','line','dashed')."""
        g = _el(parent if parent is not None else self.root, "g", id=gid)
        cx = x
        for kind, col, lbl in items:
            fill, stroke, txt = self.color(col)
            if kind == "box":
                _el(g, "rect", x=cx, y=y - 6, width=18, height=12, rx=2, fill=fill, stroke=stroke, stroke_width=1.4)
            else:
                _el(
                    g,
                    "line",
                    x1=cx,
                    y1=y,
                    x2=cx + 22,
                    y2=y,
                    stroke=stroke,
                    stroke_width=2.2,
                    stroke_dasharray="5,3" if kind == "dashed" else None,
                    marker_end=self._ensure_marker(stroke, size=7),
                )
            self.text_lines(g, cx + 28, y, lbl, size=font_size, color=txt, bold=True, anchor="start")
            cx += spacing
        return g

    def subfig_label(
        self,
        cx: float,
        y: float,
        text: str,
        size: float = 15,
        parent: ET.Element | None = None,
    ) -> ET.Element:
        """Draw a serif bold academic subfigure caption such as '(a) Architecture Overview'."""
        g = parent if parent is not None else self.root
        return self.text_lines(g, cx, y, text, size=size, color="#111827", bold=True, family=self.serif)

    # ------------------------------------------------------------------
    # Save
    # ------------------------------------------------------------------
    def save(self, path: str | Path) -> Path:
        p = Path(path)
        ET.indent(self.root, space="  ")
        ET.ElementTree(self.root).write(p, encoding="utf-8", xml_declaration=True)
        return p
