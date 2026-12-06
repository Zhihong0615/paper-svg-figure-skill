# Paper Context — Figure 7
- **Paper**: Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-141.pdf`

## Caption
> Fig. 7. Pyramidal level scaling with 𝐷𝑧∈[32, 64]. After a certain minimum, extra-level overhead exceeds the pyramidal benefits, worsening performance.

## Citing Paragraphs in Paper
- **[p.7]** Figure 7 reports end-to-end latency while scaling both parameters. Horizontal lines correspond to a 1-level pyramid, i.e., single-resolution registration over a sub-volume of depth 𝐷𝑧. We evaluate all configurations from 64 × 64 up to the original image size (512×512) with a step of 64. Each additional level introduces extra data transfers to the accelerator and an additional registration stage. Consequently, latency initially decreases until a minimum is reached; after that, the overhead of extra levels dominates and latency increases. Regarding 𝐷𝑧, smaller sub-volumes improve performance because fewer
