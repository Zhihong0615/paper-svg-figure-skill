# Paper Context — Figure 8
- **Paper**: TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-20.pdf`

## Caption
> Figure 8: Detailed Design of Decoding Attention

## Citing Paragraphs in Paper
- **[p.8]** The computational load per step 𝑂(𝑁𝑑model) is significantly lower than the total matmul in prefill attention, 𝑂(𝑁2𝑑model). However, this phase requires fetching the large Kcache and Vcache matrices from memory (e.g., off-chip DDR) in every layer. Consequently, the decoding phase is often memory-bandwidth bound, especially as the sequence length 𝑁grows. This heterogeneity of these work- loads necessitates a system-level balance between performance and resource utilization to achieve optimal end-to-end efficiency. For decoding attention, the marginal benefits of adding extra compute resources diminish compared with prefill attention. To address this, we decouple the fusion between QKT multiplication (fetch K𝑐𝑎𝑐ℎ𝑒) and the weighted aggregation with V (fetch V𝑐𝑎𝑐ℎ𝑒), since these two operations are dominated by memory access. Fig. 8 illustrates the hardware architecture of our decoding attention design. The query input Q (single token) is pre-loaded on-chip, while the Kcache and Vcache is loaded from off-chip DDR via AXI interface. We utilize a stream-like dataflow within the module to conceal the computation latency. We use an online softmax algorithm that partially fuses the softmax with QKT vector-matrix multiplication. The intermediate attention score is stored in the on-chip stream buffer, so no off-chip memory access is required in softmax computation.
