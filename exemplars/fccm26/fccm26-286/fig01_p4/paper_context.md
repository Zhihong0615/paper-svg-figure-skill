# Paper Context — Figure 1
- **Paper**: HGQ-LUT: Fast LUT-Aware Training and Efficient Architectures for DNN Inference
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-286.pdf`

## Caption
> Figure 1. The overall workflow of the HGQ-LUT framework, with the LUT- layer natively supported in both HGQ and da4ml.

## Citing Paragraphs in Paper
- **[p.4]** Both LUT-Dense and LUT-Conv layers are natively sup- ported in the HGQ and da4ml toolchains, enabling easy integration of LUT-based layers with other arithmetic-based layers in one unified workflow. The overall workflow is shown in Fig. 1: after the user first trains and validates the model in HGQ, the trained model is then passed to da4ml to be lowered into DAIS, and then emitted as Verilog or VHDL for hardware synthesis. Bit-exact simulation is supported at both the DAIS (no compilation required) and RTL levels (requires compilation with GHDL [18] and/or Verilator [19]) for functional verification.
