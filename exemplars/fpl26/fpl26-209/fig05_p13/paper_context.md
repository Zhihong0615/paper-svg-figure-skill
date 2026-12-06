# Paper Context — Figure 5
- **Paper**: ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-209.pdf`

## Caption
> Fig. 5. Overview of the hardware implementation workflow.

## Citing Paragraphs in Paper
- **[p.14]** Automated Design Generation Flow: As shown in Figure 5, once a Pareto-optimal pruned model is selected, our lightweight automated design generation flow maps the compressed model specification into synthesizable FPGA hardware through a systematic two-stage process. The first stage focuses on updating the configurations of the modular HLS templates. Given the per-layer channel dimensions for the selected pruned model as inputs, the generation flow automatically derives the corresponding template parameters and updates the design. Parameters unaffected by pruning remain unchanged from the original model specification. The second stage handles weight and quantization parameter extraction. The flow extracts all model weights, biases, quantization scales, and zero points from the compressed model, then transforms this data to align with the
