# Paper Context — Figure 5
- **Paper**: Design Rules for Extreme-Edge Scientific Computing on AI Engines
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-202.pdf`

## Caption
> Fig. 5. Latency reduction of tiling a GEMM workload / dense layer of size (8,128,128) spatially, across PK columns and PN rows of compute tiles. The API tile size (SM, SK, SN) is fixed to (4,8,8). Each arrow shows the percentage change in latency upon doubling the number of compute tiles along row/column in the AIE array.

## Citing Paragraphs in Paper
- **[p.6]** Fig. 5 shows the benchmarking results of spatially tiling a workload of global size (8, 128, 128) across varying numbers of columns and rows of compute tiles, with API size fixed to (4, 8, 8). Along the negative-slope diagonals (i + j=const), the factor of parallelism, i.e., the number of compute tiles per
