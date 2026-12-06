# Paper Context — Figure 5
- **Paper**: GraphLeap: Decoupling Graph Construction and Convolution for Vision GNN Acceleration on FPGA
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-237.pdf`

## Caption
> Fig. 5: End-to-End Inference Latency (ms) for ViG and GraphLeap variants (image resolution 224 × 224) across hardware platforms.

## Citing Paragraphs in Paper
- **[p.7]** A visual comparison of end-to-end inference latency across the evaluated platforms is provided in Fig. 5. As demonstrated in Table VI, while the GraphLeap reformulation yields modest algorithmic speedups on CPU and GPU (ranging from 1.03– 1.23×), its deployment on our dedicated FPGA accelerator provides a substantial performance leap, achieving up to a 95.7× speedup over the multithreaded CPU baseline. This gap in performance stems from the mismatch between Vision GNN workloads and throughput-oriented architectures. In particular, graph construction and neighborhood aggregation introduce fine-grained data dependencies, irregular memory accesses, and limited data reuse, which collectively hinder efficient parallelization on CPUs and GPUs. The GraphLeap reformulation defines a producer–consumer relationship be- tween graph construction and feature updates, enabling these stages to be tightly coupled in hardware and executed in a streaming fashion. Rather than storing intermediary graph- structures in off-chip memory, edges and features are gener- ated and consumed on-the-fly, significantly reducing memory traffic and eliminating redundant data movement.
