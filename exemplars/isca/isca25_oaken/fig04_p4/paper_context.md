# Paper Context — Figure 4
- **Paper**: Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization
- **Venue**: isca 2025
- **PDF**: `pdf/isca/isca25_oaken.pdf`

## Caption
> Figure 4: Throughput of accelerators equipped with HBM and LPDDR memory when using (a) Llama2-13B and (b) OPT-30B (OOM refers to “Out-of-Memory.”). (c) Accelerator specifica- tion with HBM and LPDDR memory.

## Citing Paragraphs in Paper
- **[p.4]** Figure 4(a) and (b) present throughput comparison results for Llama2-13B and OPT-30B models using two accelerator variants with different memory types. We set both the input and output sequence length to 1K and use an existing LLM-customized acceler- ator [48]. Figure 4(c) lists the specifications of the two accelerators evaluated. For the smaller LLM model, both accelerators achieve sublinearly-scaling throughput as the batch size increases, with the HBM-based accelerator achieving the highest performance due to its superior bandwidth. However, for larger LLM models and batch sizes, scaling challenges become evident for the HBM-based accel- erator. In contrast, the LPDDR-based accelerator can accommodate larger batches, demonstrating the best performance.
