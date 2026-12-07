# Paper Context — Figure 2
- **Paper**: Rethinking Tiling and Dataflow for SpMM Acceleration: A Graph Transformation Framework
- **Venue**: micro 2025
- **PDF**: `pdf/micro/micro25_aquila.pdf`

## Caption
> Figure 2: Data reuse of traditional SpMM accelerators. Similarly, as shown in Figure 1(c), the row-based product (i.e., Gustavson) shares the inner-product’s goal of optimizing the reuse of the output matrix 𝐶, but mitigates some of the inefficiencies in accessing 𝐵. This dataflow processes 𝐴row by row: for each row 𝑛, it iterates over nonzeros 𝐴[𝑛,𝑘], fetches the corresponding row 𝐵[𝑘, :], scales it by 𝐴[𝑛,𝑘], and accumulates the result into 𝐶[𝑛, :]. While this improves access locality compared to inner-product, the reuse of 𝐵remains limited due to irregular sparsity, and the accumulation into 𝐶introduces synchronization overheads (e.g., multiple writes to the same row of 𝐶) when parallelized [25, 36].

## Citing Paragraphs in Paper
- (No additional citing paragraphs found outside caption.)
