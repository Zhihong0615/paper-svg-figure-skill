# Paper Context — Figure 6
- **Paper**: ImageHD: Energy-Efficient On-Device Continual Learning of Visual Representations via Hyperdimensional Computing
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-257.pdf`

## Caption
> Fig. 6. hardware-efficient kMeans++ consolidation algorithm on GPU and FPGA.

## Citing Paragraphs in Paper
- **[p.7]** Fig. 6. Execution time comparison of Spectral clustering (GPU) and our hardware-efficient kMeans++ consolidation algorithm on GPU and FPGA.
- **[p.7]** We evaluate the performance of our hardware-efficient kMeans++ consolidation algorithm by measuring the total clustering execution time across the entire continual training stream for each dataset. Table VIII and Figure 6 summarize these results, capturing the impact of algorithmic and hardware optimizations. Comparing spectral clustering and k-means on GPU highlights the effect of algorithmic optimization: spectral clustering incurs high computational cost due to eigenvalue decomposition with cubic complexity, making it unsuitable for continual learning. Therefore, compared to spectral clustering, k-means yields an average speedup of 8-9× across datasets, with only negligible average reductions in clustering accuracy (−0.0035), purity (−0.0468), and NMI (−0.0006). We further compare k-means execution on GPU and FPGA to highlight the effect of architectural optimizations. Despite the GPU’s higher compute power, the FPGA achieves lower latency through our design, which combines simplified k-means ini- tialization via Top-M uniform sampling, a small number of Lloyd refinement iterations, and a streaming dataflow mapped
