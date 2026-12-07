# Paper Context — Figure 7
- **Paper**: L²C²: Enhancing Large-scale Chiplets for Agent Long-Context LLM Inference with Sparse and Distributed Attention
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_l2c2.pdf`

## Caption
> Figure 7: Comm, Comp, and Memory Access latency trends.

## Citing Paragraphs in Paper
- **[p.4]** Based on the above minor modification of the implementation, the bottleneck of attention shifts with the input sequence length 𝑁. Fig. 7 illustrates how the latencies of communication, memory access, and computation scale with 𝑁under a fixed cache length 𝑃. The dashed lines represent the communication latency of Q-transfer and KV-transfer. Q-transfer has a steeper slope with 𝑁for more heads, while KV-transfer has a larger intercept due to long cache.
- **[p.4]** In most multi-turn long-context partial-prefill cases, communica- tion is not the efficiency bottleneck. In agent scenarios, the average input sequence length per turn is reported to be 429 [24]; therefore, we need to transfer only the Q of these few tokens. However, these tokens still require attention against the cached context spanning hundreds of K tokens, leading to heavy memory access volume even under SpAt. As shown in Fig. 7, communication latency is lower than that of memory access for such moderate 𝑁and large 𝑃. In particular, for the MCM, the communication curve further shifts downward compared to conventional GPU clusters; this is attrib- uted to more efficient NoI, which further mitigates communication overhead. Cutting-edge interconnects for large-scale GPU clusters, like NVL72 [16], produce analogous outcomes.
- **[p.5]** Split-Comm does not always outperform Ring Attention. With a large 𝑁, the numerous Q form a massive tensor that requires deep tiling to fit within the on-chip SRAM. Tiling and the timesteps in Ring Attention both slice the computation, incurring similar redundant memory accesses. Fig. 7 also shows the memory access of Split-Comm: it is lower than Ring when 𝑁is small, but grad- ually approaches the Ring as 𝑁increases. When 𝑁is large, the communication overhead of Split-Comm leads to negative gains.
