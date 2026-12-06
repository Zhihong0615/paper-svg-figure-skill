---
name: paper-svg-figure
description: >
  Design and generate publication-grade academic paper vector figures (SVG) in Python
  from paper prose, technical descriptions, or reference images. Combines (1) a
  zero-dependency hardware/architecture SVG component library (scripts/hw_primitives.py),
  (2) 246 verified 1:1 SVG exemplars (mean ink_iou 0.953) from 35 top FPGA/architecture
  venues (FPGA, FCCM, FPL 2026) with Text-to-Figure design cards, and (3) a mandatory
  3-stage Visual Design & Reviewer Critic Loop. Use whenever asked to draw, design,
  redesign, or replicate a scientific/hardware/ML paper figure as editable vector SVG.
---

# Paper SVG Figure Design Skill (`paper-svg-figure`)

Create crisp, publication-grade academic vector figures (`.svg`) via parameterized Python scripts (`draw.py`).

> **Core Philosophy — Never Draw "LLM Box Slop"**:
> Naive one-shot LLM SVGs fail because models hardcode guesses, draw every component as a plain `<rect>`, leave huge empty voids, and skip visual inspection.
> This skill enforces a **3-Stage Protocol**: **(1) Visual Style Study + `layout_plan.md` → (2) Component-First `draw.py` via `hw_primitives.py` → (3) Mandatory 3-Round Visual Reviewer Critic Loop**.

---

## Stage 1: Visual Style Study & `layout_plan.md` (MANDATORY BEFORE ANY CODE)

**Do NOT write `draw.py` before completing Stage 1.**

1. **Search the Exemplar Library** for the closest top-venue visual pattern:
   ```bash
   python3 <SKILL_DIR>/scripts/search_exemplars.py --query "<keywords from user's paper prose>" --top 5
   ```
   Or pick from the **9 Visual Archetypes** (full index in `<SKILL_DIR>/references/CATALOG.md`):
   - **System Architecture & Teaser Overview**: `fccm26-18_fig01_p1`, `fccm26-27_fig01_p3`, `3748173.3779189_fig01_p2`
   - **Hardware Microarchitecture & Datapath**: `fpga26-20_fig04_p5`, `fpl26-206_fig05_p13`, `fpga26-20_fig01_p3`
   - **Compiler / System Pipeline & Workflow**: `fccm26-27_fig02_p5`, `fccm26-286_fig01_p4`, `fpga26-07_fig01_p3`
   - **Bit-Level / Quantization / Encoding**: `fpl26-185_fig02_p3`, `fccm26-18_fig02_p2`, `fpga26-20_fig02_p3`
   - **Physical Packaging / Floorplan / Board**: `fpl26-169_fig01_p1`, `3748173.3779189_fig08_p9`, `fpga26-20_fig09_p9`
   - **Radar & Multi-Dimensional Comparison**: `3748173.3779189_fig02_p2`
   - **Heatmap & Coverage Matrix**: `fpga26-03_fig05_p5`
   - **Pareto / Roofline / Scatter Plot**: `fpga26-07_fig02_p7`, `fccm26-286_fig02_p7`, `fpl26-174_fig02_p7`
   - **Evaluation Chart (Line / Bar / Speedup)**: `fpga26-03_fig04_p5`, `3748173.3779189_fig10_p10`, `fpga26-05_fig03_p8`

2. **ACTUALLY VIEW 1–2 Reference `replica.png` Images** (using your image-reading tool) + read their `design_case.md`:
   - Study their **visual density**, **proportion**, **color hierarchy** (pastel fills + darker matching strokes), and **which specialized hardware shapes** they use instead of plain boxes.
   - Remember: do NOT copy raw pixel coordinates from an exemplar's `draw.py` into a different topology — learn its **visual grammar**, then assemble your new figure cleanly with `hw_primitives.py`.

3. **Write a short `layout_plan.md`** in the working directory before coding:
   - **Canvas size & aspect ratio**: single-column (`~1000×700`) vs full-width (`~1400–2000 × 500–800`).
   - **Macro Skeleton**: e.g. Left→Mid→Right 3-stage zoom (`(a)/(b)/(c)`), Top overview + Bottom two detail panels, or Left/Right comparison.
   - **Zone Grid**: exact `(x, y, w, h)` budget for each major zone with uniform outer margins (`20–24 px`) and inter-zone gaps (`20–36 px`).
   - **Semantic Color Map**: pick ONE cohesive palette (`tellme_pastel`, `aie4ml_vivid`, or `ieee_muted`) and assign 3–4 colors strictly by hardware meaning (e.g., green = on-chip memory/LUT, blue = compute/activation, amber = quantization/control, rose = critical path/output).
   - **Component Mapping Table**: map every hardware block to a **dedicated primitive** from `scripts/hw_primitives.py` (never default everything to plain `<rect>`!).
   - **Signal / Arrow Routing List**: list every connection `(src → dst, color, style: pipe vs ortho vs dashed)` to guarantee zero crossing collisions.

---

## Stage 2: Component-First `draw.py` via `scripts/hw_primitives.py`

Import and use `<SKILL_DIR>/scripts/hw_primitives.py` (zero external dependencies) for all architecture / hardware / system diagrams:

```python
import sys
sys.path.insert(0, "<SKILL_DIR>/scripts")
from hw_primitives import SvgCanvas

c = SvgCanvas(1200, 560, palette="tellme_pastel")
```

### Required Hardware Primitives (22+ Components — Use Instead of Plain Rectangles!)
| Hardware Concept | Use `hw_primitives.py` Method |
| :--- | :--- |
| Subsystem / Stage container | `c.zone(..., style="dashed" \| "tab" \| "tinted", shadow=True)` |
| Multi-function horizontal swimlanes | `c.swimlane(..., label="RMSNorm")` (SkipOPU style) |
| Off-chip HBM / Stacked DRAM | `c.hbm_stack(..., dies=4, label="HBM2E")` |
| Crossbar / NoC Interconnect Switch | `c.crossbar(..., n_ports=4, label="AXI Crossbar")` |
| SRAM / BRAM / URAM / KV-Cache | `c.mem_stack(..., layers=3)` (3D stacked bank) |
| 3D LUT / Memory Table with live entries | `c.lut_table_3d(..., rows=[[...]], header="TL-LUT Bank")` |
| Tiled Matrix Grid (`A × B`) | `c.matrix_grid(..., highlights={(0,0): ("blue","A0")})` |
| Bit-level DSP packing strip | `c.bit_row(..., colors=[...], strike=True, right_label="36b")` |
| FIFO / Register / Vector stream (`P0..P7`) | `c.fifo_cells(..., cells=[...], cell_colors=[...])` |
| MUX / Demux / Arbiter | `c.mux(..., orientation="right" \| "down", gradient=True)` |
| Adder / ALU / Precompute tree | `c.adder_tree(..., leaves=4, op="+")` |
| Scalar/elementwise op (`+`, `×`, `÷√`, `σ`) | `c.op_circle(..., symbol="σ")` |
| 2D PE / Systolic / AIE Tile Array | `c.pe_grid(..., highlight=(0,2), cascade_arrows=True, broadcast_arrows=True)` |
| Wide metallic data bus / tensor stream | `c.pipe_arrow(..., width=16, gradient=True)` + `c.bus_tick(..., label="512b")` |
| Dimension curly brace (`N_TL`, `M×N`) | `c.curly_brace(..., side="top" \| "right", label="N_TL")` |
| Routing wire / control signal | `c.ortho_arrow(points, dashed=...)` or `c.curved_arrow(...)` |
| Macro-to-micro shaded zoom-in | `c.zoom_cone(src_rect, dst_rect, shaded=True)` |
| Overlapped execution schedule | `c.pipeline_staircase(..., stages=[...])` |
| Folded-corner User API / Code card | `c.code_card(..., lines=[...], title="USER API")` + `c.chip_icon(...)` |
| Math subscripts/superscripts & captions | `c.math_text(...)`, `c.subfig_label(...)`, `c.legend_bar(...)` |

- Keep `draw.py` cleanly parameterized with semantic `<g id="...">` groups so the user can edit any layer in Inkscape / Illustrator / Figma.
- For **data plots** (line, bar, scatter, heatmap), use `matplotlib` with `plt.rcParams["svg.fonttype"] = "none"` or pure SVG XML, consulting `<SKILL_DIR>/references/design_guidelines.md`.

---

## Stage 3: Mandatory Visual Reviewer Critic Loop (Minimum 2–3 Rounds)

**NEVER deliver an SVG after Round 1 without rendering and inspecting it with your own eyes!**

1. **Render SVG → PNG**:
   ```bash
   uv run <SKILL_DIR>/scripts/svg_to_png.py --svg out.svg --out out.png
   ```
   *(If replicating a reference `target.png` 1:1, run `render_and_diff.py` instead and aim for `ink_iou >= 0.88`, `mae <= 4.5`.)*

2. **Visually Read `out.png`** and grade it ruthlessly against the **7-Point IEEE/ACM Visual Reviewer Anti-Slop Checklist**:
   1. **No Plain-Box Slop**: Are memories 3D stacks, FIFOs slotted, MUXes trapezoids, reductions trees, buses wide pipe arrows — NOT a wall of identical rectangles?
   2. **Zero Text Collisions or Clipping**: Every label has ≥6 px breathing room inside its box; zero text overlaps any line, border, or arrow.
   3. **Print-Scale Legibility**: All labels remain crisp and readable when scaled down to IEEE/ACM column width (`3.33 in` single-col / `7.0 in` double-col).
   4. **Tight Information Density (No Dead Voids)**: No accidental >25% blank empty regions inside a container; sibling boxes share aligned edges and equal gaps.
   5. **Clean Arrow Routing**: Arrows terminate flush on component borders (never poking inside text or stopping 10 px short), with minimal crossings and clear color semantics.
   6. **Color Restraint**: Cohesive pastel fills + darker matching strokes (3–4 semantic hues max, not rainbow neon).
   7. **Self-Contained Narrative**: A reader skimming only the figure + `(a)/(b)` sub-labels + legend immediately grasps the paper's key architectural contribution.

3. **List every flaw found**, fix `draw.py`, re-render `out.png`, and visually verify again until **all 7 checklist items pass cleanly** (typically 2–3 rounds).

---

## Final Delivery
Deliver in the working directory:
- `layout_plan.md` (architectural visual blueprint)
- `draw.py` (clean, reproducible Python source)
- `out.svg` (editable vector SVG with `<g id="...">` groups)
- `out.png` (visually verified render)
- Optional LaTeX vector PDF command: `inkscape out.svg --export-filename=out.pdf`
