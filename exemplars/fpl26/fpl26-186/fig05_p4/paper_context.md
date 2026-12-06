# Paper Context — Figure 5
- **Paper**: NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-186.pdf`

## Caption
> Fig. 5: Mapping strategy for Attention computation using the pro- posed IMC-based FPGA. soft logic to reduce results from multiple crossbars, resulting in another area-performance tradeoff. Round 1 ranks candidate sizes on representative fully-connected layer (FC) workloads by Energy-Delay-Area Product (EDAP). Round 2 determines the IMC area budget, i.e. the per- centage of area of the FPGA spent on IMC blocks. On a fixed FPGA grid, IMC columns are progressively substituted for CLB, BRAM, and DSP columns. Each budget point is evaluated along two axes simultaneously: (1) Throughput on DL benchmarks, which increases with increasing IMC area, and (2) FlexScore (based on [18]), the normalized frequency degradation on non-DL benchmarks caused by the removal of general FPGA resources. The resulting throughput–flexibility Pareto front identifies balanced area budget for each IMC configuration.

## Citing Paragraphs in Paper
- **[p.4]** Fig. 5 illustrates the Attention head mapping onto the proposed FPGA. Linear Q/K/V projections use IMC crossbars with ACAM configured in log mode, producing log-domain outputs. DIMM stages (QKT , score×V ) operate entirely in the log domain. In the log domain, multiplications are replaced by additions (mapped to CLBs). In the IMC blocks used for
