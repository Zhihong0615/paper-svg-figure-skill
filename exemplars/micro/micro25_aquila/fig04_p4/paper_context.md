# Paper Context — Figure 4
- **Paper**: Rethinking Tiling and Dataflow for SpMM Acceleration: A Graph Transformation Framework
- **Venue**: micro 2025
- **PDF**: `pdf/micro/micro25_aquila.pdf`

## Caption
> Figure 4: The impacts of matrix tiling on SpMM: (a) row-wise, (b) column-wise, and (c) proposed non-contiguous tiling.

## Citing Paragraphs in Paper
- **[p.3]** However, source and target vertex counts determine dense ma- trix storage requirements. When vertices span multiple partitions, the corresponding dense matrix rows require multiple accesses. We use two graph theory primitives for non-contiguous tiling: vertex decomposition, which breaks high-degree vertices into lower-degree ones (previewed in Figure 4(c)), and adaptive depth traversal (ADT), which clusters highly connected vertices. The decomposed vertex structure can reduce the 𝐾and 𝑁dimensions of the produced tiles for dense matrices, whereas the adaptive depth traversal can cluster nonzero elements within each row and column into a single tile, improving the data reuse of each tile.
- **[p.3]** Matrix tiling partitions a large matrix to meet the limited storage capacity. Current SpMM tiling techniques, such as nonzero based scheduling and adaptive tiling [12, 23, 49], emphasize the quantity of nonzero elements while neglecting their coordinate information. This often incurs (1) increased on-chip storage demand for dense and output matrices or (2) compromised data reuse due to the re- dundant data fetches. For example, as shown in Figure 4(a) and (b), if matrix 𝐴employs either row or column-wise tiling, the row or column dimensions of matrices 𝐵and 𝐶must be adjusted accord- ingly to ensure dimension matching. This results in compromised
- **[p.4]** data reuse and increased on-chip storage demands. To address this issue, we propose non-contiguous tiling that does not adhere to strict row or column index ordering as shown in Figure 4(c).
