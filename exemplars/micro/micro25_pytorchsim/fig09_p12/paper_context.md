# Paper Context — Figure 9
- **Paper**: PyTorchSim: A Comprehensive, Fast, and Accurate NPU Simulation Framework
- **Venue**: micro 2025
- **PDF**: `pdf/micro/micro25_pytorchsim.pdf`

## Caption
> Figure 9: Normalized runtime for GEMM operations on a chiplet-based NPU under different weight tensor mapping choices.

## Citing Paragraphs in Paper
- **[p.12]** These estimates closely align with the trend shown in Fig. 9, showing up to 6.0× slowdown in the best case and 20.3× in the worst case relative to the monolithic design. The greater slowdown from the simulation result (e.g., 20.3× slowdown from simulation vs. ∼11.8× slowdown from analysis for the worse-case mapping) can be attributed to the fact that the off-chip link bandwidth is only 32 GB/s in each direction whereas the local HBM bandwidth can be fully utilized for both reads and writes due to the differences in the interface. The degradation clearly results of the limited off-chip link bandwidth when remote accesses dominate. This analysis illus- trates how workload-to-chiplet mapping directly impacts effective bandwidth and performance. Other scenarios with contention for shared resources can be similarly modeled, and mitigation tech- niques for them can be evaluated using the cycle-accurate models for the resources. Other NPU simulators’ limitations: SMAUG and STONNE do not support large SA and multi-core NPUs, respectively. Others do not support a cycle-accurate interconnect model. Even if mNPUsim is extended to support it, it has lower simulation speed and accuracy.
