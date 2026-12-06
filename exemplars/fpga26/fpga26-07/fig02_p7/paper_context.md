# Paper Context — Figure 2
- **Paper**: HGQ: High Granularity Quantization for Real-time Neural Networks on FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-07.pdf`

## Caption
> Figure 2: Overall workflow of the HGQ framework. The dark blue flow uses the da4ml backend, and the brown flow uses the hls4ml backend with optional DA optimizations.

## Citing Paragraphs in Paper
- **[p.3]** We developed a reusable HGQ framework and released it as a free and open-source software under the LGPL-3 license. The Vivado/Vitis® FPGA back-ends are supported through integration with da4ml [80] and hls4ml [75], free and open-source libraries that transform machine learning algorithms into hardware designs. In particular, da4ml targets designs with initiation interval (II) of 1, optimizes the design with distributed arithmetic (DA), and can emit Verilog and VHDL code for various back-ends, while hls4ml is more general and emits HLS code for multiple back-ends, including Vivado/Vitis® HLS and Intel® HLS. The end-to-end workflow is illustrated in Fig. 2.
- **[p.7]** The overall workflow of using HGQ is shown in Fig. 2. A user first constructs a model with HGQ-provided quantized layers in the same way as the original Keras model, and then trains the model like any other Keras models in their preferred manner. After training, the user may convert the model into a synthesizable RTL/HLS design with either the da4ml or hls4ml backend, and follow the respective workflow to obtain an RTL design to integrate into their FPGA implementation. While heterogeneous activation quantization is not supported, users may choose to export the models to QONNX format for other backends, such as FINN.
