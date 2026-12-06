# Paper Context — Figure 11
- **Paper**: ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-131.pdf`

## Caption
> Figure 11: Normalized throughput and energy efficiency across varying input resolutions. The GPU baseline is normalized to one.

## Citing Paragraphs in Paper
- **[p.8]** 3) Throughput and Energy Scaling: Figure 11 evaluates the scalability of throughput and energy efficiency across varying input resolutions. The results highlight the severe inefficiency of GPUs when handling the low-workload scenarios typical of edge deployment. At low resolutions, the GPU suffers from compute under-utilization, as the short sequence lengths fail to saturate its massive parallel cores. In contrast, our FPGA pipeline operates with minimal startup latency, delivering immediate throughput. This results in a peak acceleration of over 9× at 96×96, with an average speedup of 4.96× for ViM- t and 2.14× for ViM-s across all resolutions relative to the quantized GPU. Furthermore, ViM-Q demonstrates exceptional energy efficiency. Even as the resolution increases and the GPU begins to amortize its overhead, our design maintains a decisive advantage. Overall, we achieve an average energy efficiency gain of 59.8× for ViM-t and 26.1× for ViM-s.
