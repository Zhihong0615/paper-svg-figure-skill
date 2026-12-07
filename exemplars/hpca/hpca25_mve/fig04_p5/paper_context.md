# Paper Context — Figure 4
- **Paper**: Multi-Dimensional Vector ISA Extension for Mobile In-Cache Computing
- **Venue**: hpca 2025
- **PDF**: `pdf/hpca/hpca25_mve.pdf`

## Caption
> Fig. 4. Random memory access of h2v2 Upsample kernel: loading from (a) random row pointers to (b) 4D logical registers. (c) shows the SIMD lanes of the flattened-out physical registers.

## Citing Paragraphs in Paper
- **[p.5]** We observe that in some mobile data-parallel kernels, the outer-most loop (highest dimension) requires unique base addresses, while the inner loops follow the stride pattern. Figure 4 demonstrates this concept with an example of libjpeg library [57]. libjpeg allocates rows in separate memory loca- tions. h2v2 Upsample kernel replicates each pixel horizontally and vertically into 4 pixels. While the address in the 4th dimension is random (row pointers), other dimensions follow the stride values of 0 (replicate vertically), 1 (row pixels), and 0 (replicate horizontally). The random memory access instruction of MVE encodes the address of the input pointer array. MVE controller fetches the random base addresses from this array, and employs stride values for the inner dimensions as shown in Algorithm 1.
