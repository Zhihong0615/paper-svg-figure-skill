# Paper Context — Figure 17
- **Paper**: TensorPrism: Rethinking Sparse High-Order Tensor Acceleration via Co-Occurrence Graph
- **Venue**: isca 2026
- **PDF**: `pdf/isca/isca26_tensorprism.pdf`

## Caption
> Fig. 17. Area breakdown of TensorPrism Accelerator.

## Citing Paragraphs in Paper
- **[p.13]** Figure 17 presents the area breakdown of TensorPrism’s accelerator. At the accelerator level, the GLB consumes 50% of the total area, and the PE Array takes 46.6% of the total accelerator area. Within each PE, the Contraction Engine dom- inates at 86.2%, which includes 77.4% of the area allocated to local buffers and registers and 15.1% of the area for MACs. These ratios reflect the design choice to provision substantial local storage per PE, enabling the graph-based dataflow to exploit temporal reuse without frequent GLB accesses. The co- occurrence graph scheduler only incurs 1.9% overhead of total area, in which the cost analyzer takes 62.9% of the scheduler area for partition metadata management.
