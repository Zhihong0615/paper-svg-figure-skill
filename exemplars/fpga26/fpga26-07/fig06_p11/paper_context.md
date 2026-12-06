# Paper Context — Figure 6
- **Paper**: HGQ: High Granularity Quantization for Real-time Neural Networks on FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-07.pdf`

## Caption
> Figure 6: Accuracy versus LUT consumption of the HLF JSC models on the OpenML and CERNBox datasets. Designs with circle markers use only LUTs for logical operations, while designs with pentagon markers use both LUTs and DSPs. Our designs are marked as "X", and uses only LUTs. choice for larger networks and broader deployments. As noted in related work, HGQ can also be combined with NeuraLUT-Assemble to further improve hardware efficiency; we leave this integration to future work.

## Citing Paragraphs in Paper
- **[p.9]** 5.3.1 HLF JSC tasks. We compare the performance of the models trained with HGQ against various prior efforts, including quan- tized neural networks, LUT-based models, decision forests, and symbolic models on the HLF JSC task. The accuracy, latency, Fmax, and on-chip resource utilization of various models are summarized in Tab. 2. To visualize the trade-off between accuracy and resource consumption, we also study accuracy versus LUT consumption in Fig. 6 for the two HLF JSC tasks. In both datasets, the HGQ-trained models outperform all previous methods based on quantized neu- ral networks by a large margin, both in terms of accuracy and resource usage, and achieve similar accuracy-resource trade-offs as the state-of-the-art decision forest and symbolic models.
