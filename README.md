# paper-svg-figure-skill

A reusable **Agent Skill** (compatible with **Codex CLI**, **Antigravity**, and **Claude Code**) for designing and generating **publication-grade academic paper vector figures (SVG)** in Python.

Backed by **391 verified 1:1 vector SVG exemplars** replicated from **67 top-venue Computer Architecture, EDA & FPGA papers (ISCA, MICRO, HPCA, ASPLOS, DAC, ICCAD, FPGA, FCCM, FPL 2025–2026)** — every exemplar includes parameterized Python source (`draw.py`), editable vector output (`replica.svg`), preview (`replica.png`), verification metrics (`metrics.json`), and a **Text-to-Figure design card** (`design_case.md`) mapping the original paper prose to visual design choices.

## Benchmark Summary
- **Exemplars**: **391** verified 1:1 templates across 9 visual archetypes (**67 papers**, **9 top venues**: `ISCA` 25 · `MICRO` 23 · `HPCA` 21 · `ASPLOS` 25 · `DAC` 22 · `ICCAD` 29 · `FPGA` 75 · `FCCM` 81 · `FPL` 90)
- **Mean `ink_iou`**: **0.9544** (Median: **0.9594**)
- **Mean `MAE`**: **2.90** (Median: **2.79**)
- **100% Pure Parametric Vector SVG**: Clean `<g id="...">` groups, editable text, zero raster tracing — opens directly in Inkscape, Adobe Illustrator, or Figma.

## Archetype Breakdown

| Visual Archetype | Count |
| :--- | ---: |
| Hardware Microarchitecture & Datapath | 109 |
| Compiler / System Pipeline & Workflow | 89 |
| Evaluation Chart (Line / Bar / Speedup) | 88 |
| Bit-Level / Quantization / Encoding Diagram | 37 |
| Pareto / Roofline / Scatter Plot | 26 |
| Physical Packaging / Floorplan / Board | 18 |
| System Architecture & Teaser Overview | 17 |
| Heatmap & Coverage Matrix | 6 |
| Radar & Multi-Dimensional Comparison | 1 |

Browse the full indexed catalog in [references/CATALOG.md](references/CATALOG.md).

## Installation as an Agent Skill

### Codex CLI
```bash
git clone https://github.com/Zhihong0615/paper-svg-figure-skill.git ~/.codex/skills/paper-svg-figure
```

### Antigravity
```bash
git clone https://github.com/Zhihong0615/paper-svg-figure-skill.git ~/.gemini/antigravity/skills/paper-svg-figure
```

### Claude Code
```bash
git clone https://github.com/Zhihong0615/paper-svg-figure-skill.git ~/.claude/skills/paper-svg-figure
```

## Quick CLI Usage

Search exemplars matching a paragraph from your paper:
```bash
python3 scripts/search_exemplars.py --query "prefill decode attention quantization pipeline" --top 5
```

Render an SVG to PNG for visual self-check (via `uv` + `resvg-py`):
```bash
uv run scripts/svg_to_png.py --svg out.svg --out out.png
```

Compare a replica SVG 1:1 against a reference PNG:
```bash
uv run scripts/render_and_diff.py \
  --svg replica.svg --target target.png \
  --out-png replica.png --out-compare compare.png --out-metrics metrics.json
```

## Repository Structure
```text
paper-svg-figure-skill/
├── SKILL.md                      # Universal Agent Skill (3-Stage Protocol + 7-Point Anti-Slop Checklist)
├── README.md
├── scripts/
│   ├── hw_primitives.py          # Zero-dep Top-Venue Hardware SVG Component Library (3D mem, MUX, FIFO, ALU tree, PE grid, pipe arrows, zoom cones)
│   ├── search_exemplars.py       # Keyword & archetype search across all 101 exemplars
│   ├── svg_to_png.py             # Fast resvg SVG -> PNG renderer
│   └── render_and_diff.py        # 1:1 visual diff heatmap & IoU/MAE scorer
├── references/
│   ├── CATALOG.md                # Categorized index of all 101 exemplars
│   ├── index.json                # Machine-readable exemplar metadata
│   └── design_guidelines.md      # Top-venue visual grammar & LaTeX export tips
└── exemplars/
    └── <venue>/<paper_id>/<fig>/
        ├── draw.py               # Parameterized Python SVG source
        ├── replica.svg           # Editable vector SVG
        ├── replica.png           # Rendered PNG preview
        ├── design_case.md        # Text-to-Figure mapping & adaptation guide
        ├── paper_context.md      # Original caption & citing prose paragraphs
        └── metrics.json          # 1:1 verification metrics
```
