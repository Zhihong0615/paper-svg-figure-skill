# Paper Context — Figure 12
- **Paper**: L²C²: Enhancing Large-scale Chiplets for Agent Long-Context LLM Inference with Sparse and Distributed Attention
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_l2c2.pdf`

## Caption
> Figure 12: Memory access saving of Split-Comm.

## Citing Paragraphs in Paper
- **[p.7]** 6.3.1 Memory Access Saving of Split-Comm. Fig. 12 compares the KV cache access latency of Ring Attention and Split-Comm for 𝑃=512k as 𝑁increases from 16 to 128K. It can be seen that in SpAt, Split-Comm reduces KV cache memory access by up to a notable 5.49× when 𝑁= 256, which is close to the typical partial-prefill length in applications [24]. But the memory access saving varies with 𝑁in a non-trivial trend. When 𝑁=16, such a small number of Q select different KV blocks without overlap, which limits the benefit of token merging in Split-Comm attention. As 𝑁increases, overlapped KV selections become prevalent, causing Ring to fall far behind Split-Comm in the middle of Fig. 12. Within this range, Ring Attention requires a near-complete traversal of KV cache during every timestep, whereas Split-Comm facilitates the reuse of the KV cache across more Q. As 𝑁exceeds 4k and continues to scale, the memory latency gap between the two methods gradually diminishes. In such cases, both Q and KV are large, requiring tiling to fit within the on-chip SRAM. Tiling also partitions attention between tokens into steps, causing the practical implementations of Split-Comm and Ring Attention to gradually converge.
