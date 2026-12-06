# Design Case — fpl26-206 / fig04_p12.png

- **Paper**: SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation (`fpl26`)
- **Replica Source**: `draw.py` → `replica.svg`
- **Verification Metrics**: `ink_iou = 0.8719`, `MAE = 4.22`, `Match(≤30) = 95.89%`

## Source Context & Caption

# Paper Context — Figure 4
- **Paper**: SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-206.pdf`

## Caption
> Fig. 4. (a) The detailed design of mixed precision PE. (b) FP16 accumulation tree with BFP-FP conversion

## Citing Paragraphs in Paper
- **[p.10]** perform accumulation within a unified numerical domain. Specifically, as shown in Figure 4.(b), instead of materializing

## Adaptation Guide
Inspect top-level `PALETTE`, `FONTS`, and `LAYOUT` constants in `draw.py` to adapt this vector layout to your own paper.
