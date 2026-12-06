# Paper Context — Figure 8
- **Paper**: LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-18.pdf`

## Caption
> Fig. 8. (a) Partial sum with 1D lookup tables requires more memory capacity to store the tables and longer latency to access data for accumulation. (b) Partial sum in 2D-PSum needs smaller memory and fewer memory ports to have high parallelism in accumulation.

## Citing Paragraphs in Paper
- **[p.6]** After retrieving the closest centroid index, LUT-LLM will perform table lookups and accumulations to compute matrix multiplications. Naive memory-based computation accesses 1D lookup tables for every element in the output dimension. With a limited number of memory ports (Figure 8(a)), the partial sum takes multiple cycles. To execute table lookup efficiently, we construct 2D lookup tables for the dot-product outputs and perform lookups with a dedicated engine. Element (i, j) in each table is the dot product between centroid i in activation codebook and centroid j in weight codebook. Illustrated in Figure 8(b), given the incoming input centroid index received from BPCSUs, the 2D-PSum first accesses the row of 2D lookup tables with the corresponding index, and extracts to a LUT row register. Meanwhile, the centroid indices of the weight vectors are prefetched and stored in a register of length-G, where G is the quantization group size. Then, the dot product result of each weight vector is retrieved and expanded by looking up the LUT row register using the weight
