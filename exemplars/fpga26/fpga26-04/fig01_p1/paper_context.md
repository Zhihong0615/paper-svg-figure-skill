# Paper Context — Figure 1
- **Paper**: KANELÉ: Kolmogorov-Arnold Networks for Efficient LUT-based Evaluation
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-04.pdf`

## Caption
> Figure 1: From the Kolmogorov-Arnold Representation Theorem to efficient KAN FPGA inference.

## Citing Paragraphs in Paper
- **[p.2]** with summation at nodes (Fig. 1). This activation-centric formu- lation aligns naturally with LUTs: each learnable spline defined on a fixed domain can be quantized, pruned, and directly mapped to LUTs. In the literature, although KANs have been shown to outperform MLPs in settings such as PDE solving and scientific computing [27, 28], their practical deployment has been hindered by slow inference and costly hardware realizations [20, 41]. The only prior FPGA implementation concluded KANs were impractical, due to expensive spline evaluations and high resource usage [41].
- **[p.3]** As illustrated in Fig. 1, KANs extend MLPs by learning activations directly, offering greater representational flexibility while preserv- ing a structured, layer-wise graph.
