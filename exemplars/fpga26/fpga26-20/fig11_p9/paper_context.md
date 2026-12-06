# Paper Context — Figure 11
- **Paper**: TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-20.pdf`

## Caption
> Figure 11: TeLLMe LLM Inference Latency Breakdown (Length = 128)

## Citing Paragraphs in Paper
- **[p.9]** Our inference latency breakdown in Fig. 11 reveals distinct com- putational characteristics between the prefill and decoding phases on FPGA. The decoding phase is predominantly memory-bound, with performance limited by memory bandwidth due to weight loading and KV cache accesses, while the prefill phase is compute- bound, requiring substantial parallel matrix operations. By lever- aging the KV cache, decoding attention processes only a single
