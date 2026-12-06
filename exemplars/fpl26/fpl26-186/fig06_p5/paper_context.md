# Paper Context — Figure 6
- **Paper**: NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-186.pdf`

## Caption
> Fig. 6: Overview of our analytical simulator. VTR-reported Fmax and resource counts are combined with the energy model to produce per-layer latency and energy estimates.

## Citing Paragraphs in Paper
- **[p.5]** In this work, we use VTR [20] for FPGA frequency and area evaluation. We also build a simulator for latency and energy profiling. A block diagram of the simulator is shown in Fig. 6. The mapping strategy for each end-to-end benchmark, informed by its RTL implementation, is input to the simulator, along with the specifications of the IMC block (such as rows, columns, area, energy). A scheduling block follows this mapping strategy and partitions the layers across three compute paths: weight-persistent GEMMs on IMC blocks, DIMM operations (QKT , softmax, score×V ) on both the IMC block and CLBs, and other operations such as LayerNorm, Residual, Maxpooling on the CLBs. A performance profiler tracks inter- and intra-layer overlap, and a metrics tracker produces the total energy and end-to-end latency by aggre- gating per-layer metrics. The simulator models both ACAM and ADC based IMC blocks. Each benchmark is implemented in Verilog and synthesized through VTR to obtain Fmax and resource counts, which are fed into the simulator as well. The energy calculation in our simulator includes three components:
