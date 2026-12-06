# Paper Context — Figure 6
- **Paper**: KANELÉ: Kolmogorov-Arnold Networks for Efficient LUT-based Evaluation
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-04.pdf`

## Caption
> Figure 6: Ablation study of KANELÉ on the JSC OpenML benchmark demonstrating trade-offs between accuracy, pruning, and resource usage. (a) Accuracy improves steadily as hardware resources scale up with LUT and FF usage growing at roughly the same rate. (b) LUT/FF usage scales roughly linearly with the number of unpruned edges. (c) LUT/FF usage scales linearly with hidden layer width, confirming a direct mapping from learned activation functions (edges) to resources. (d) Decreasing activation bitwidths reduces LUT resource usage exponentially, with diminishing returns observed below 6 bits.

## Citing Paragraphs in Paper
- **[p.8]** We perform an ablation study for KANELÉ using the JSC OpenML dataset, shown in Figure 6. This analysis isolates the effect of four key design factors—accuracy, pruning, hidden layer width, and model bitwidth—on FPGA resource utilization (LUTs and FFs). It is seen that pruning and quantization provide the most effective levers for controlling hardware footprint, while hidden layer width and accuracy tuning allow fine-grained trade-offs between performance and efficiency. Another important conclusion is that the size of a
