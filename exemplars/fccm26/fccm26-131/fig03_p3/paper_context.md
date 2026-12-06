# Paper Context — Figure 3
- **Paper**: ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-131.pdf`

## Caption
> Figure 3: Post-training per-block APoT weight quantization.

## Citing Paragraphs in Paper
- **[p.3]** Per-Block Granularity. A major challenge in low-bit quan- tization is weight outliers, which skew dynamic ranges and degrade precision. Per-channel scaling is often too coarse to mitigate this. To address this, we implement fine-grained per- block quantization as illustrated in Figure 3. By reshaping the weight tensor into small, independent blocks with dedicated scaling factors, we ensure outlier influence is isolated to local regions, significantly preserving fidelity [31], [48], [49].
