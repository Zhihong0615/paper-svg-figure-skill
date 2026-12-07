# Paper Context — Figure 4
- **Paper**: FSGen: Agile Fused and Sparse Accelerator Generator with Accurate Power Model for LLM Applications
- **Venue**: dac 2026
- **PDF**: `pdf/dac/dac26_fsgen.pdf`

## Caption
> Figure 4: Fused operator dataflow optimizations.

## Citing Paragraphs in Paper
- **[p.3]** 4.1.1 Hetereogenous Tiling Strategy . When tilings of different PE arrays are the same, as in [8, 20], downstream arrays are under- utilized because they need to wait for valid upstream data. To improve utilization, we propose a heterogeneous tiling strategy. From Fig. 4 (a), downstream tilings can be smaller, as long as the bandwidth is less than the upstream bandwidth. The maximum utilization is when the bandwidths are matched.
- **[p.3]** 4.1.2 Fused Operator Intermediate Tensor Cache. Cache buffer sizes for each tensor in the dataflow can be tuned. We propose a multi-tensor caching strategy. As shown in Fig. 4 (b) for an MHA
