# Paper Context — Figure 4
- **Paper**: Design Rules for Extreme-Edge Scientific Computing on AI Engines
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-202.pdf`

## Caption
> Fig. 4. Performance analysis of GEMM workloads with batch size of 8 implemented in a single compute tile, to measure the performance impact of API-level tiling strategies. Each two-column group along the x-axis corresponds to a workload size, with the number of operations increasing linearly by 4096 across groups; the two workloads within a group have the same number of operations but differ in asymmetry (QK-larger vs QN-larger). The y-axis shows the aie::mmul API sizes (SM, SK, SN) that are legal for the datatype i8×i8. We observe that the APIs (4, 8, 8) and (4, 16, 8) achieve the best performance across all workload sizes, and spatial tiling with larger QN consistently yields better performance.

## Citing Paragraphs in Paper
- **[p.6]** Fig. 4 shows the results of our benchmarking experiment, which sweeps the size and shape of a workload (8, QK, QN) in a single compute tile and measures the performance in GOP/s for all legal API sizes. We find that (4, 8, 8) and (4, 16, 8) consistently outperform other API tile shapes. While their performance is similar, (4, 8, 8) offers finer granularity, as it permits a minimum K of 16 (due to 2× unrolling), compared to 32 for the (4, 16, 8) shape. Therefore, we choose S=(4, 8, 8) for further analysis. We summarize this design rule as:
- **[p.6]** Furthermore, Fig. 4 also demonstrates the impact of work- load asymmetry. Performance is up to 2× higher when QN > QK than when QK > QN for a fixed single-compute-tile workload size, and this advantage carries over to the global workload. This is because the wide vector processing units and output accumulators are better utilized when the output dimension is larger.
