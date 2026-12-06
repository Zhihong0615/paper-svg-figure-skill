# Top-Venue Paper SVG Design Guidelines (FPGA / FCCM / FPL / Architecture)

Distilled from 101 verified 1:1 vector replicas across 17 FPGA/FCCM/FPL 2026 papers.

## 1. Visual Hierarchy & Layout
- **2-column vs 1-column aspect ratios**:
  - Single-column figure: ~3.33 in wide (~1000 px at 300 DPI). Keep text large enough to remain legible at 100% print scale.
  - Full-width (double-column) figure: ~7.0 in wide (~2100 px at 300 DPI). Ideal for 3-stage architecture overviews, multi-panel teasers, and wide datapaths.
- **Semantic Grouping**: Wrap every logical module in `<g id="...">` (e.g., `id="kernel-block"`, `id="legend"`, `id="arrows"`) so the resulting SVG opens cleanly in Inkscape, Illustrator, or Figma for last-mile manual tweaks.
- **Consistent Whitespace**: Maintain uniform padding (16–24 px at 300 DPI) around outer borders and between sibling containers.

## 2. Color Palettes (Print- & Colorblind-Friendly)
- **Pastel container fills + darker matching strokes**:
  - Soft Blue: fill `#DCEAF7` / `#DAE8FC`, stroke `#4A7EBB` / `#6C8EBF`
  - Soft Green: fill `#D9EAD3` / `#D5E8D4`, stroke `#6AA84F` / `#82B366`
  - Soft Peach/Orange: fill `#FCE5CD` / `#FFE6CC`, stroke `#D9822B` / `#D79B00`
  - Soft Rose/Red: fill `#F4CCCC` / `#F8CECC`, stroke `#B85450` / `#C0392B`
  - Soft Purple: fill `#E8DFF0` / `#E1D5E7`, stroke `#8E6BBF` / `#9673A6`
  - Neutral Slate: fill `#F3F3F3` / `#E5E5E5`, stroke `#666666`
- **Dataflow Arrow Color Semantics**:
  - Use distinct colors for orthogonal signal types (e.g., blue = activation/input broadcast, amber/gold = partial-sum cascade, red = output/critical path, dashed = control/zoom/annotation).
- **High-Contrast Text on Colored Cells**:
  - White text (`#FFFFFF`) on saturated/dark fills (red, dark green, navy); black/charcoal text (`#000000` / `#222222`) on pastel/light fills.

## 3. Typography & Fonts
Use widely installed metric-compatible fonts so `resvg` / Inkscape / browsers render identically:
- **Serif (IEEE/ACM body & math-like labels)**: `"Liberation Serif"`, `"DejaVu Serif"`
- **Sans-serif (clean block diagrams & axis labels)**: `"Liberation Sans"`, `"Inter"`, `"DejaVu Sans"`
- **Monospace (code snippets, API calls, pass/flag names)**: `"Liberation Mono"`, `"DejaVu Sans Mono"`
- **Math symbols**: `"DejaVu Math TeX Gyre"`, `"DejaVu Serif"` (use `<tspan baseline-shift="sub/super" font-size="72%">` for crisp subscripts/superscripts).

## 4. Parametric Python SVG Construction Best Practices
- Put all colors in a top-level `PALETTE` dict, fonts in `FONTS`, and coordinates/gaps in `LAYOUT`.
- Build repeated hardware structures (PE arrays, tile grids, FIFO banks, bit circles, radar polygons) with loops and helper functions — never copy-paste 50 raw XML `<rect>` lines.
- Define reusable `<marker>` arrowheads, `<pattern>` hatches, and `<linearGradient>` fills inside `<defs>`.
- For data plots (`matplotlib`), set `plt.rcParams["svg.fonttype"] = "none"` so text stays editable in SVG.

## 5. Exporting for LaTeX
- Keep `.svg` as the editable source of truth.
- Convert to vector PDF for LaTeX (`\includegraphics{fig.pdf}`):
  ```bash
  inkscape replica.svg --export-filename=replica.pdf
  ```
