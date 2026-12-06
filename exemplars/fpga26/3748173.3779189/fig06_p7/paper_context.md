# Paper Context — Figure 6
- **Paper**: 3748173.3779189
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/3748173.3779189.pdf`

## Caption
> Figure 6: Overview of the scalar engine and the resource sharing optimizations.

## Citing Paragraphs in Paper
- **[p.7]** As shown in Fig.6, our proposed scalar engine receives the DOT or AXPY outputs from the GEMV engine, converts the fixed-point re- sults to FP16 (dequantization), performs a suite of special functions and then converts the FP16 outputs back to fixed-point integers (dy- namic quantization) before sending the data back to the activation buffer for next MatMul. There are two main approaches to imple- menting the scalar engine. The overlay approach, which builds a fully featured functional unit that integrates all necessary compu- tational resources (multipliers, adders, exponential units) and pro- vides an instruction set to orchestrate these resources for operations (e.g., softmax or RMSNorm)[39][20]. However, instruction-driven computation disrupts the pipeline dataflow, and a one-size-fits-all unit can only guarantee functional support rather than efficient execution. The dataflow approach, more common in FPGA-based architectures[61][9], where dedicated pipeline logic is designed for each specific operator (e.g., softmax or RMSNorm). To prioritize efficiency, we adopt the dataflow approach. The function of each submodules in the scalar engine and the interconnections of the submodules labeled A to P are explained below.
