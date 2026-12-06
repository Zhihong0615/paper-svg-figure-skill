# Paper Context — Figure 6
- **Paper**: Design Rules for Extreme-Edge Scientific Computing on AI Engines
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-202.pdf`

## Caption
> Fig. 6. Latency impact of exhausting the available AIE columns. We use a dense model with 8 layers, each of size (8,192,192), datatype i8×i8, and API tile size (4, 8, 8) each implemented in PK×PN=12 compute tiles so other latency factors remain unchanged. We then vary the spatial tiling asymmetry (PK, PN). The results show that column-wise expansion improves performance only up to the single-band column limit; once layers spill into multiple bands, resource contention introduces a latency penalty.

## Citing Paragraphs in Paper
- **[p.7]** array. We therefore examine the performance implications of this preferred spatial tiling strategy once it exceeds the physical width of the device. When this occurs, subsequent layers must be placed in “bands” [13], which are additional rows of compute tiles above the initial layers (Fig. 6). This architectural shift results in a measurable performance loss.
- **[p.7]** To quantify the impact of column exhaustion, we conduct a sweep of spatial-tiling asymmetries in Fig. 6. We used a constant model with 8 layers, 192 input/output features, and a batch size of 8. This configuration was selected to maximize the number of available sweep points while remaining within AIE hardware constraints. The datatype was fixed at i8×i8 using the (4, 8, 8) API. To account for manual unrolling by a factor of 2× and prevent latency impact from uneven spatial tiling, we ensured that each compute tile processed a minimum workload of (8, 16, 16). The current implementation of AIE4ML limits the usable array width to 31 columns. Nevertheless, the analysis is not tied to this specific limit and would remain valid if this restriction were relaxed, with the relevant transition occurring at a different column count.
