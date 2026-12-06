# Paper Context — Figure 5
- **Paper**: HGQ: High Granularity Quantization for Real-time Neural Networks on FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-07.pdf`

## Caption
> Figure 5: Distributions of the weights and data activations bit-widths of the HGQ models for the muon tracking task.

## Citing Paragraphs in Paper
- **[p.9]** as those arising from the control logic for processing element sched- uling, or FIFOs for buffering added at implementation time when needed, are not currently accounted for in EBOPs. In these cases, the actual resource consumption will be higher than what EBOPs predicts. For example the SVHN classifier, which requires addi- tional FIFO buffers and intensive muxing logic that are not modeled in EBOPs, is shown on the lower plot of Fig. 3. We validate that the resulting models have heterogeneous bit-widths as expected, and we show respectively the distribution of the bit-widths for the weights and activations of a few representative models in Fig. 4 and Fig. 5 for the HLF JSC CERNBox and the muon tracking tasks. The bit-widths are shown to distribute across a wide range, with the ma- jority of the weights being quantized to zero bits (pruned), and the bit-widths becoming smaller in general as the model performance is traded off for lower resource consumption.
