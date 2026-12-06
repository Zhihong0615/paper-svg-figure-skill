# Paper Context — Figure 11
- **Paper**: LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-18.pdf`

## Caption
> Fig. 11. End-to-end and decode speedup of LUT-LLM and GPUs (both in 7nm process node) with BF16, INT8, and INT4 precisions.

## Citing Paragraphs in Paper
- **[p.8]** cache. Each channel on the V80 provides a 256-bit interface. The HBM clock is aligned with the kernel frequency to sustain a balanced read and write throughput. Consequently, the effective bandwidth utilized for loading lookup tables is 250 × 256 × 32/8/1024 = 250 GB/s. 2) Comparison with GPUs: Figure 11 reports the end-to- end latency and decoding speedup across all configurations. Leveraging quantized lookup tables, LUT-LLM achieves a 3.29× lower geometric-mean latency than the MI210 with INT8 quantization. On the A100, LUT-LLM delivers a 1.46× speedup over the FP16 baseline and 1.21× over the INT8 base- line. Notably, even compared to A100 with INT4 quantization, which reduces model storage by half relative to LUT-LLM, our approach still attains a 1.10× decoding speedup.
