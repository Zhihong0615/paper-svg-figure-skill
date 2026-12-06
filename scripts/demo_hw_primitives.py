#!/usr/bin/env python3
"""Top-venue FPGA LLM Accelerator showcase built entirely with hw_primitives.py (V2).

Demonstrates all 22+ hardware primitives in a tight, high-density multi-panel
composition matching ACM FPGA / IEEE FCCM publication standards.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hw_primitives import SvgCanvas


def build_demo(out_svg: str) -> None:
    c = SvgCanvas(1480, 760, palette="tellme_pastel")

    # =========================================================================
    # PANEL (a): Full-Width Hardware Accelerator Architecture (Top)
    # =========================================================================
    p_top = c.group("panel-a-architecture")

    # 1. Left: Off-Chip HBM2E + Crossbar DMA Interface
    c.zone(20, 26, 200, 424, title="Memory & DMA", color="teal", style="tab", title_pos="tab", parent=p_top)
    c.hbm_stack(46, 68, 148, 92, dies=4, label="HBM2E (460 GB/s)", color="teal", parent=p_top)
    c.pipe_arrow(120, 162, 120, 198, width=16, head_len=12, head_w=24, color="silver", parent=p_top)
    c.bus_tick(120, 176, "512b", label_offset=(28, 0), parent=p_top)
    c.crossbar(44, 202, 152, 92, n_ports=4, color="slate", label="AXI Crossbar", parent=p_top)
    c.ortho_arrow([(120, 294), (120, 326)], color="blue", stroke_w=2.0, parent=p_top)
    c.mem_stack(46, 330, 142, 46, "KV-Cache\nURAM Bank", layers=3, dx=5, dy=-4, color="blue", font_size=11.5, parent=p_top)
    c.fifo_cells(38, 398, 164, 24, cells=["P0", "P1", "P2", "P3"], color="amber", label="DMA Stream", font_size=9.5, parent=p_top)

    # Metallic bus pipes from DMA to Compute Array
    c.pipe_arrow(222, 140, 272, 140, width=16, head_len=13, head_w=25, color="blue", label="Act", parent=p_top)
    c.pipe_arrow(222, 352, 272, 352, width=16, head_len=13, head_w=25, color="green", label="W", parent=p_top)

    # 2. Center-Left: 2D Tile Array + Matrix Tiling View
    c.zone(274, 26, 286, 424, title="2D Compute Array", color="slate", style="dashed", title_pos="top-center", parent=p_top)
    c.pe_grid(
        294, 68, 246, 178, rows=3, cols=3, cell_label="Tile",
        color="blue", highlight=(0, 2), cascade_arrows=True, broadcast_arrows=True,
        gap_x=16, gap_y=13, parent=p_top,
    )
    c.curly_brace(294, 63, 540, 63, depth=6, side="top", label="N_cols = 3", parent=p_top)
    # Tiled Matrix A x Matrix B preview below the PE grid
    c.matrix_grid(
        294, 274, 98, 98, rows=4, cols=4,
        highlights={(0, 0): ("blue", "A0"), (0, 1): ("blue", "A1"), (1, 0): ("purple", "A2"), (1, 1): ("purple", "A3")},
        title="Activation Tile", parent=p_top,
    )
    c.op_circle(415, 323, r=12, symbol="×", color="amber", parent=p_top)
    c.matrix_grid(
        438, 274, 98, 98, rows=4, cols=4,
        highlights={(0, 0): ("green", "W0"), (1, 0): ("green", "W1"), (0, 1): ("amber", "W2"), (1, 1): ("amber", "W3")},
        title="Weight Tile", parent=p_top,
    )
    c.fifo_cells(294, 404, 246, 22, cells=["C0", "C1", "C2", "C3", "C4", "C5"], color="teal", label="On-Chip Partial-Sum Buffer", font_size=9.5, parent=p_top)

    # Shaded Zoom Cone from highlighted Tile(0,2) -> Detailed LUT-Fused Compute Unit
    c.zoom_cone((469, 68, 71, 51), (602, 26, 456, 424), direction="right", color="amber", shaded=True, parent=p_top)

    # 3. Center-Right: Detailed LUT-Fused Compute Unit (TeLLMe style)
    c.zone(602, 26, 456, 424, title="Detailed LUT-Fused Tile Microarchitecture", color="orange", style="tab", title_pos="tab", shadow=True, parent=p_top)

    # Top row inside detailed unit: INT8 Quant -> Precompute Tree
    c.zone(618, 66, 178, 114, title="INT8 Dynamic Quant", color="amber", style="tinted", title_size=11.5, rx=7, parent=p_top)
    c.op_circle(650, 128, r=14, symbol="×", color="amber", parent=p_top)
    c.ortho_arrow([(664, 128), (686, 128)], color="ink", stroke_w=1.6, parent=p_top)
    c.module_box(688, 104, 96, 48, title="Stream\nQuantize", subtitle="FP16→INT8", color="white", rx=5, title_size=11, sub_size=9.5, parent=p_top)

    c.pipe_arrow(798, 128, 846, 128, width=14, head_len=11, head_w=22, color="silver", label="INT8", parent=p_top)

    c.zone(850, 66, 192, 114, title="Precompute Tree", color="purple", style="tinted", title_size=11.5, rx=7, parent=p_top)
    c.adder_tree(866, 94, 160, 74, leaves=4, op="+", color="purple", orientation="down", parent=p_top)

    # Vertical flow down to 3D LUT Table + MUX/Arbiter
    c.ortho_arrow([(946, 180), (946, 206)], color="purple", stroke_w=2.0, parent=p_top)

    # Left-middle: Bypass + Arbiter + MUX
    c.zone(618, 206, 212, 146, title="Bypass & Arbiter", color="rose", style="tinted", title_size=11.5, rx=7, parent=p_top)
    c.fifo_cells(630, 238, 122, 26, cells=["G0", "G1", "G2", "G3"], color="blue", label="Idx Queue", font_size=9.5, parent=p_top)
    c.module_box(630, 294, 122, 42, title="FP16 Bypass", subtitle="Residual Path", color="white", rx=5, title_size=11, sub_size=9.5, parent=p_top)
    c.mux(770, 236, 46, 102, label="ARB", orientation="right", color="orange", font_size=10.5, parent=p_top)
    c.ortho_arrow([(752, 251), (770, 258)], color="blue", stroke_w=1.5, parent=p_top)
    c.ortho_arrow([(752, 315), (770, 308)], color="rose", stroke_w=1.5, parent=p_top)

    # Right-middle: 3D Stacked LUT Table with actual entries + curly brace
    c.lut_table_3d(
        850, 214, 140, 134,
        rows=[["+a", "-a", "+b"], ["-b", "+c", "-c"], ["a+b", "a-b", "b+c"], ["a+c", "b-c", "0"]],
        layers=3, dx=6, dy=-5, color="green", header="TL-LUT Bank", font_size=10, parent=p_top,
    )
    c.curly_brace(1006, 214, 1006, 348, depth=6, side="right", label="N_TL", parent=p_top)
    c.ortho_arrow([(816, 287), (848, 287)], color="green", stroke_w=2.0, label="Q Reads", label_offset=(0, -10), parent=p_top)

    # Bottom row inside detailed unit: INT32 Accumulator -> FP16 Dequant -> Output Buffer
    c.ortho_arrow([(934, 348), (934, 376)], color="green", stroke_w=2.0, parent=p_top)
    c.module_box(862, 378, 174, 54, title="INT32 Accumulator", subtitle="Group Reduction", color="blue", rx=6, title_size=12, sub_size=10, gradient=True, parent=p_top)
    c.ortho_arrow([(862, 405), (812, 405)], color="ink", stroke_w=2.0, parent=p_top)
    c.module_box(704, 378, 106, 54, title="FP16\nDequant", color="green", rx=6, title_size=11.5, gradient=True, parent=p_top)
    c.ortho_arrow([(704, 405), (674, 405)], color="ink", stroke_w=2.0, parent=p_top)
    c.module_box(618, 378, 54, 54, title="Out\nBuf", color="slate", rx=5, title_size=10.5, parent=p_top)

    # Connector from Detailed Unit to Nonlinear Engine
    c.pipe_arrow(1060, 238, 1106, 238, width=16, head_len=12, head_w=24, color="blue", label="Vec", parent=p_top)

    # 4. Far Right: SkipOPU-Style Multi-Lane Nonlinear Processing Engine
    c.zone(1108, 26, 352, 424, title="Tile-Based Nonlinear Engine", color="blue", style="tab", title_pos="tab", shadow=True, parent=p_top)
    c.swimlane(1120, 62, 328, 114, label="RMSNorm", color="blue", label_side="left", parent=p_top)
    c.swimlane(1120, 182, 328, 122, label="Softmax", color="green", label_side="left", parent=p_top)
    c.swimlane(1120, 310, 328, 126, label="SwiGLU / RoPE", color="rose", label_side="left", parent=p_top)

    # RMSNorm lane internals
    c.op_circle(1164, 104, r=14, symbol="x²", color="blue", parent=p_top)
    c.ortho_arrow([(1178, 104), (1210, 104)], color="blue", stroke_w=1.7, parent=p_top)
    c.module_box(1212, 82, 88, 44, title="Mean/Var", subtitle="1/D Tree", color="white", rx=5, title_size=11, sub_size=9.5, parent=p_top)
    c.ortho_arrow([(1300, 104), (1328, 104)], color="blue", stroke_w=1.7, parent=p_top)
    c.op_circle(1344, 104, r=14, symbol="÷√", color="amber", parent=p_top)
    c.ortho_arrow([(1358, 104), (1382, 104)], color="blue", stroke_w=1.7, parent=p_top)
    c.module_box(1384, 82, 54, 44, title="γ·x", color="teal", rx=5, title_size=12, parent=p_top)

    # Softmax lane internals
    c.module_box(1140, 206, 78, 44, title="Max\nReduce", color="white", rx=5, title_size=10.5, parent=p_top)
    c.ortho_arrow([(1218, 228), (1246, 228)], color="green", stroke_w=1.7, parent=p_top)
    c.module_box(1248, 202, 74, 52, title="LUT\nexp(x)", color="teal", rx=6, title_size=11.5, gradient=True, parent=p_top)
    c.ortho_arrow([(1322, 228), (1348, 228)], color="green", stroke_w=1.7, parent=p_top)
    c.op_circle(1364, 228, r=14, symbol="÷Σ", color="amber", parent=p_top)
    c.ortho_arrow([(1378, 228), (1412, 228), (1412, 264)], color="green", stroke_w=1.7, parent=p_top)
    c.fifo_cells(1338, 266, 100, 20, cells=5, color="blue", label="Out FIFO", label_pos="top", font_size=9, parent=p_top)

    # SwiGLU / RoPE lane internals
    c.module_box(1140, 330, 76, 40, title="ROT\nMEM", color="purple", rx=5, title_size=10.5, parent=p_top)
    c.ortho_arrow([(1216, 350), (1248, 350)], color="rose", stroke_w=1.7, parent=p_top)
    c.op_circle(1264, 350, r=14, symbol="⊗", color="rose", parent=p_top)
    c.ortho_arrow([(1278, 350), (1308, 350)], color="rose", stroke_w=1.7, parent=p_top)
    c.op_circle(1324, 350, r=14, symbol="σ", color="orange", parent=p_top)
    c.ortho_arrow([(1338, 350), (1368, 350)], color="rose", stroke_w=1.7, parent=p_top)
    c.module_box(1370, 330, 68, 40, title="Gate\nOut", color="white", rx=5, title_size=10.5, parent=p_top)

    c.subfig_label(740, 474, "(a) End-to-End Heterogeneous FPGA LLM Accelerator Microarchitecture", parent=p_top)

    # =========================================================================
    # BOTTOM ROW: PANELS (b), (c), (d)
    # =========================================================================
    # PANEL (b): Bit-Level DSP Packing & RoPE Memory Reordering
    p_b = c.group("panel-b-bit-packing")
    c.zone(20, 498, 520, 198, title="Bit-Level Packing & Vector Alignment", color="slate", style="solid", title_size=12.5, parent=p_b)
    c.bit_row(
        42, 548,
        ["rose", "rose", "pad", "pad", "blue", "blue", "pad", "pad", "green", "green", "pad", "pad", "orange", "orange"],
        r=7.5, gap=3, right_label="18b Packed W", parent=p_b,
    )
    c.bit_row(
        42, 578,
        ["rose", "rose", "rose", "rose", "blue", "blue", "blue", "blue", "green", "green", "green", "green", "orange", "orange"],
        r=7.5, gap=3, strike=True, right_label="36b Products", parent=p_b,
    )
    c.fifo_cells(
        42, 616, 476, 30,
        cells=["P0", "P0'", "P1", "P1'", "P2", "P2'", "P3", "P3'"],
        cell_colors=["amber", "rose", "amber", "rose", "amber", "rose", "amber", "rose"],
        label="Consecutive RoPE Pair Stream (Zero Bank Conflict)",
        font_size=10, parent=p_b,
    )
    c.subfig_label(280, 718, "(b) DSP Bit-Packing & Vector Alignment", parent=p_b)

    # PANEL (c): Overlapped Dataflow Pipeline Schedule
    p_c = c.group("panel-c-schedule")
    c.zone(560, 498, 460, 198, title="Overlapped Token-Level Pipeline Schedule", color="slate", style="solid", title_size=12.5, parent=p_c)
    c.pipeline_staircase(
        584, 536,
        ["LOAD", "QUANT", "LUT-MAC", "DEQUANT", "NONLIN", "WRITE"],
        stage_w=92, stage_h=22, step_x=52,
        colors=["teal", "amber", "blue", "green", "rose", "purple"],
        parent=p_c,
    )
    c.subfig_label(790, 718, "(c) Dataflow Overlapping Schedule", parent=p_c)

    # PANEL (d): Compiler & Runtime User API
    p_d = c.group("panel-d-api")
    c.zone(1040, 498, 420, 198, title="End-to-End Compiler Flow", color="purple", style="tinted", title_size=12.5, parent=p_d)
    c.code_card(
        1060, 540, 212, 138,
        lines=[
            ("# 1. Parse & lower IR", "comment"),
            ("ir = compile(model)", "code"),
            ("# 2. LUT pack & place", "comment"),
            ("hw = ir.map_fpga()", "code"),
            ("# 3. Emit bitstream", "comment"),
            ("hw.deploy('kv260')", "code"),
        ],
        title="USER API", color="amber", parent=p_d,
    )
    c.ortho_arrow([(1274, 608), (1320, 608)], color="purple", stroke_w=2.0, bidirectional=True, parent=p_d)
    c.zone(1324, 540, 118, 138, title="", color="green", style="solid", rx=8, parent=p_d)
    c.chip_icon(1383, 588, size=50, pins=4, color="dark", label="FPGA", parent=p_d)
    c.text_lines(p_d, 1383, 646, "Overlay\nBitstream", size=11.5, color="#143616", bold=True)
    c.subfig_label(1250, 718, "(d) Compiler & Deployment API", parent=p_d)

    # =========================================================================
    # GLOBAL SEMANTIC LEGEND BAR
    # =========================================================================
    c.legend_bar(
        195, 744,
        [
            ("line", "blue", "Activation / Vector Flow"),
            ("line", "green", "Weight / LUT Read"),
            ("line", "amber", "Partial-Sum Cascade"),
            ("line", "rose", "Nonlinear / Residual"),
            ("dashed", "slate", "Zoom / Control"),
        ],
        spacing=225,
    )

    c.save(out_svg)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "demo_hw_primitives.svg"
    build_demo(out)
    print(f"Wrote {out}")
