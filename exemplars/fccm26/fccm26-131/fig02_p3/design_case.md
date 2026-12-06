# Design Case — fccm26-131 / fig02_p3.png

- **Paper**: ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA (`fccm26`)
- **Replica Source**: `draw.py` → `replica.svg`
- **Verification Metrics**: `ink_iou = 0.8985`, `MAE = 6.25`, `Match(≤30) = 92.01%`

## Source Context & Caption

# Paper Context — Figure 2
- **Paper**: ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-131.pdf`

## Caption
> Figure 2: Input images and the corresponding input activation distri- butions of the output projections at the 22nd layer in the tiny ViM model variant.

## Citing Paragraphs in Paper
- **[p.3]** prior art [22]–[24], [27]–[29], [37], [38], we retain the SSM module in high precision to avoid severe error accumulation from recurrent state updates. Activation quantization faces dual challenges. First, similar to other large vision models, ViM exhibits persistent channel-wise outliers driven by weight distributions [22]–[24]. Second, the model generates highly dynamic, input-dependent per-token outliers [22], [24]–[26], [29], as shown in Figure 2. This compound variability renders standard static quantization ineffective. Regarding weights, the distribution is typically Gaussian, making uniform quantiza- tion inefficient as it wastes quantization levels on sparse tails. Consequently, a non-uniform scheme is essential to minimize bit-width without compromising accuracy.

## Adaptation Guide
Inspect top-level `PALETTE`, `FONTS`, and `LAYOUT` constants in `draw.py` to adapt this vector layout to your own paper.
