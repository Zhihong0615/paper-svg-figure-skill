# Paper Context — Figure 8
- **Paper**: SPIMOE: Exploiting Hybrid Sparsity for Reasoning MoE Inference on Heterogeneous PIM Architectures
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_spimoe.pdf`

## Caption
> Figure 8: Design of sparse attention algorithm.

## Citing Paragraphs in Paper
- **[p.4]** Existing methods, such as Quest [28] and MInference [29] reduce computation via token skipping or mask-based sparsity, but the skipped KV entries remain physically resident. As illustrated in Fig. 8, we propose a two-level scheme: block sparse attention for per-step computation reduction, and reasoning-aware KV cache eviction for storage savings. Block Sparse Attention. The KV sequence of length 𝑠is parti- tioned into chunks of size 𝐵𝑐ℎ𝑢𝑛𝑘aligned with the SRAM macro row width. A representative key per chunk is obtained via mean pooling: ¯𝑘𝑗= 𝐵−1
