# Paper Context — Figure 12
- **Paper**: LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-18.pdf`

## Caption
> Fig. 12. Energy efficiency (tokens per Joule) of LUT-LLM and GPUs with BF16, INT8, and INT4 precision.

## Citing Paragraphs in Paper
- **[p.9]** We then compare the energy efficiency, as shown in Figure 12. While all GPUs benefit from quantization due to reduced off-chip memory traffic and specialized low-bit tensor core, LUT-LLM maintains a substantial advantage, achieving 6.6× higher geomean energy efficiency than MI210. For A100, LUT-LLM remains 3.05 ∼5.94× more energy efficient in geomean. Moreover, the efficiency gap between LUT-LLM and GPUs widens as output length increases, underscoring the scalability of LUT-LLM for long output sequences.
