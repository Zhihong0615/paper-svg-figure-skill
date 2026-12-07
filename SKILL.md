---
name: paper-svg-figure
description: >
  Design and generate publication-grade academic paper vector figures (SVG) in Python
  from paper prose, technical descriptions, or reference images. Backed by 391 verified
  1:1 SVG exemplars (mean ink_iou 0.954) from 67 top Computer Architecture, EDA & FPGA
  papers (ISCA, MICRO, HPCA, ASPLOS, DAC, ICCAD, FPGA, FCCM, FPL 2025–2026), an
  exemplar-transplant workflow, hardware SVG primitives, and a mandatory Side-by-Side
  Top-Venue Benchmark Critic Loop. Use whenever asked to draw,
  design, redesign, or replicate a scientific/hardware/ML paper figure as editable SVG.
---

# Paper SVG Figure Design Skill (`paper-svg-figure`)

Create crisp, publication-grade academic vector figures (`.svg`) via parameterized Python scripts (`draw.py`).

> **Hard Truth About LLM Figure Generation — Read Before Drawing**:
> Agents are world-class *builders* (able to replicate a top-venue figure at 0.95+ IoU),
> but poor *from-scratch graphic designers*. When left to improvise, agents almost always
> produce "washed-out pastel box slop": giant boxes with tiny ant-sized text, huge dead voids,
> faint pastel-on-pastel borders, and boring left-to-right 4-box layouts.
>
> **How this skill solves that**:
> 1. **Exemplar-Transplant First**: Do NOT invent visual styling from scratch — pick a real top-venue exemplar (`replica.png` + `draw.py`) and transplant its exact contrast, stroke crispness, font-to-box ratio, tight packing, and narrative composition.
> 2. **Mandatory Side-by-Side Benchmark Critic**: NEVER evaluate your draft `out.png` in isolation (agents blindly praise their own drafts!). Always stitch your draft directly beneath the real top-venue benchmark (`side_by_side_critic.py`) and ruthlessly close every visual gap over 2–3 iterations.

---

## Stage 1: Pick a Top-Venue Benchmark & Write `layout_plan.md` (MANDATORY)

**Do NOT write `draw.py` before completing Stage 1.**

1. **Search the 391 Verified Exemplars** for the closest top-venue narrative & visual structure:
   ```bash
   python3 <SKILL_DIR>/scripts/search_exemplars.py --query "<keywords from user's paper prose>" --top 5
   ```
   Or pick from flagship benchmarks (full 391-item catalog in `<SKILL_DIR>/references/CATALOG.md`):
   - **Central Spine + Symmetric Zoom Expansion + Fusion Overlays**: `fpga26-20_fig01_p3` (TeLLMe v2 Fig. 1)
   - **High-Density Hardware Unit + Sub-Panels `(a)/(b)/(c)`**: `fpga26-20_fig04_p5` (TeLLMe), `isca25_oaken_fig08_p8` (Oaken), `micro25_pimba_fig08_p7` (Pimba), `dac26_adana_fig04_p4` (Adana)
   - **Heterogeneous System / CXL-PIM / MoE-PIM / Chiplets / In-Switch**: `asplos25_cent_fig04_p5` (CENT), `micro26_nelssa_fig04_p5` (NELSSA), `hpca26_cais_fig05_p6` (CAIS), `iccad26_spimoe_fig09_p5` (SPIMOE), `iccad26_l2c2_fig05_p3` (L²C²)
   - **NPU / Polymorphic Core / PE Array / Agile Generator**: `micro25_pytorchsim_fig02_p6` (PyTorchSim), `isca26_morphatron_fig03_p6` (Morphatron), `asplos26_attenio_fig08_p9` (AttenIO), `dac26_fsgen_fig06_p4` (FSGen)
   - **Multi-Lane Nonlinear / Heterogeneous Engine**: `fpl26-206_fig05_p13` (SkipOPU Fig. 5)
   - **3-Stage Hierarchical Zoom (`Kernel → Layer → Chip`)**: `fccm26-27_fig01_p3` (AIE4ML Fig. 1)
   - **Near-Core Decompression & 3D Roofline**: `micro25_deca_fig06_p6` (DECA), `micro25_deca_fig07_p7`
   - **Motivation Charts + Challenge/Contribution Teaser**: `fccm26-18_fig01_p1` (LUT-LLM Fig. 1)
   - **EDA / Compiler / HLS / Polyhedral CIM Flow**: `fccm26-27_fig02_p5` (AIE4ML), `iccad26_polycim_fig02_p3` (PolyCIM), `iccad25_hippo_fig01_p3` (HIPPO), `iccad25_hlsdebugger_fig02_p3` (HLSDebugger)
   - **Bit-Level DSP Packing / Quantization**: `fpl26-185_fig02_p3`, `dac26_hap_fig05_p4` (HAP)
   - **2.5D/3D/3.5D Packaging, Floorplan Legalization & Thermal**: `fpl26-169_fig01_p1`, `dac26_cool_fig02_p2` (COOL), `iccad26_floorplan_legalization_fig02_p3`
   - **Multi-Panel Radar Comparison**: `3748173.3779189_fig02_p2`
   - **Annotated Sparse Heatmap / Coverage Matrix**: `fpga26-03_fig05_p5`
   - **Multi-Series Evaluation Line / Bar Plot**: `fpga26-03_fig04_p5`, `3748173.3779189_fig10_p10`

2. **ACTUALLY VIEW the Benchmark `replica.png` AND Read its `draw.py` + `design_case.md`**:
   - Extract its concrete **visual DNA**:
     - Background container color (typically neutral light gray `#F2F2F2` so it recedes)
     - Operator color coding (distinct, high-contrast saturated fills like yellow/cyan/magenta/mint/orange with **crisp dark outlines `1.4–2.0px #1A1A1A`** and **bold black text** — NOT faint pastel-on-pastel!)
     - Font-to-box ratio (labels bold and large, filling **~60–75% of box height**)
     - Tight packing (0–4px between fused sub-blocks, 2–4px padding for dashed hardware-fusion overlays, zero wasted voids)
     - Narrative trick (concrete example tokens, symmetric zoom-out expansion, single compact bottom legend bar)

3. **Write a concise `layout_plan.md`** before coding:
   - Chosen benchmark exemplar path (`BENCHMARK_PNG`).
   - Exact narrative structure (what is the focal story, what zooms out of what, what concrete example makes it intuitive).
   - Zone coordinates & tight spacing budget (no dead voids >15–20 px).
   - High-contrast semantic color map (1 color = 1 operator/signal type, dark crisp strokes).
   - Signal/arrow routing list with zero text collisions.

---

## Stage 2: Write Parameterized `draw.py` (Transplant Benchmark DNA)

Choose the cleaner approach for your figure:
- **Approach A (Recommended for Architecture / Microarchitecture Figures — Direct Style Transplant)**:
  Start from the benchmark exemplar's `draw.py` styling (its exact palette, dark crisp stroke widths, tight box/text proportions, dashed fusion boxes, and layout grammar) and replace/adapt the topology for the user's paper.
- **Approach B (Composable Hardware Primitives)**:
  Import `<SKILL_DIR>/scripts/hw_primitives.py` for specialized hardware shapes (`lut_table_3d`, `mem_stack`, `hbm_stack`, `swimlane`, `mux`, `adder_tree`, `pe_grid`, `matrix_grid`, `bit_row`, `crossbar`, `pipe_arrow`, `bus_tick`, `curly_brace`, `zoom_cone`, `pipeline_staircase`, `code_card`, `chip_icon`) — **but ALWAYS match the benchmark's crisp dark strokes, bold large typography, and tight zero-void packing** (never leave loose pastel gaps!).
- **Data Plots (Line / Bar / Pareto / Heatmap)**:
  Use `matplotlib` with `plt.rcParams["svg.fonttype"] = "none"` or clean parametric SVG, consulting `<SKILL_DIR>/references/design_guidelines.md`.

### Hard Visual Rules (Non-Negotiable)
1. **No Pure-Pastel Fog**: Operator boxes must have distinct hues and crisp dark borders (`#1F2937` / `#222222`, `1.4–2.0px`), while outer grouping zones stay neutral (`#F2F2F2` / `#FAFAFA`) so operators pop.
2. **Bold Print-Scale Typography**: Never put small text inside a huge box. Size boxes tightly around bold text (~60–75% vertical fill) so the figure remains punchy when scaled down to IEEE/ACM column width (`3.33 in` single-col / `7.0 in` double-col).
3. **Zero Dead Voids**: Pack related operators tightly (0–6 px apart). Use tight dashed overlay boxes (`2–4 px` padding) to highlight hardware fusion/co-design boundaries directly on top of the algorithm flow.
4. **Semantic Shapes**: Cylinders/3D stacks for memory/cache, trapezoids for MUX/RoPE/arbiter, circles for `⊕`/`⊗`/`σ`, slotted strips for FIFOs/vectors, ellipses for tokens/IO.
5. **Pure Parametric SVG**: No `<image>` embeds, no raster tracing; group layers cleanly with `<g id="...">` for Inkscape/Illustrator/Figma editing.

---

## Stage 3: Mandatory Side-by-Side Benchmark Critic Loop (Minimum 2–3 Rounds)

**NEVER judge `out.png` in isolation!** Always compare it side-by-side against the real top-venue benchmark:

1. **Render `out.svg` → `out.png`**:
   ```bash
   uv run <SKILL_DIR>/scripts/svg_to_png.py --svg out.svg --out out.png
   ```
2. **Generate the Side-by-Side Benchmark Comparison**:
   ```bash
   uv run <SKILL_DIR>/scripts/side_by_side_critic.py \
     --ref <SKILL_DIR>/<BENCHMARK_REPLICA_PNG> \
     --draft out.png \
     --out critic_compare.png
   ```
   *(If replicating a reference `target.png` 1:1, use `render_and_diff.py` instead and aim for `ink_iou >= 0.88`, `mae <= 4.5`.)*
3. **Visually Read `critic_compare.png`** and ruthlessly critique **YOUR DRAFT vs. TOP-VENUE BENCHMARK** on all 5 axes:
   - **Sharpness & Contrast**: Does my draft look as crisp and punchy as the benchmark, or washed-out/foggy?
   - **Font Weight & Box Fill**: Are my labels as bold and proportional to their boxes as the benchmark at the same width?
   - **Packing Density**: Where does my draft waste whitespace compared to the benchmark? Tighten those gaps!
   - **Narrative Clarity**: Does a reader grasp the paper's core hardware innovation in 3 seconds from the layout, fusion overlays, and legend?
   - **Geometry Hygiene**: Zero text clipping/overlap, arrows flush on box borders, aligned sibling edges.
4. **Fix every single gap in `draw.py`**, re-render `out.png` and `critic_compare.png`, and visually verify again until your draft genuinely stands shoulder-to-shoulder with the top-venue benchmark (minimum 2–3 rounds).

---

## Final Delivery
Deliver in the working directory:
- `layout_plan.md` (chosen benchmark + visual blueprint)
- `draw.py` (clean, reproducible Python source)
- `out.svg` (editable vector SVG with `<g id="...">` groups)
- `out.png` (visually verified render)
- `critic_compare.png` (side-by-side proof against the top-venue benchmark)
- Optional LaTeX vector PDF export: `inkscape out.svg --export-filename=out.pdf`
