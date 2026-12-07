# Paper Context — Figure 2
- **Paper**: FSGen: Agile Fused and Sparse Accelerator Generator with Accurate Power Model for LLM Applications
- **Venue**: dac 2026
- **PDF**: `pdf/dac/dac26_fsgen.pdf`

## Caption
> Figure 2: Typical attention flows. (a) Prefill-Stage Multi-Head Attention (b) Decode-Stage Multi-Head Attention. in efficient design exploration. We now discuss the high-level fused operator dataflow (Sec. 3.1) and sparsity representations (Sec. 3.2).

## Citing Paragraphs in Paper
- **[p.2]** Fused operator dataflows are equivalent to multiple perfect loop nests sharing a common set of loop variables and iterators. We apply fused operator dataflows to important LLM layers, such as attention, feed-forward networks (FFN), KVQ generation, and normalization layers. Referring to Fig. 2, multi-head attention (MHA) consists of several tensor algebras. The fused operator iteration domain for the prefill stage is represented as several loop instances 𝑆𝑖, with iterators ®𝑛= (𝑏,𝑛,𝑚,ℎ,𝑑,𝑒,𝑜), which are the batch, query, key/value sequence, head, hidden size, and input/output embedding, respectively, and SM refers to softmax. The fused operator chains the softmax and output operations to the attention score, targeting the main bottleneck. 𝑆1,𝑆2,𝑆3 represent score calculation, softmax and the output matrix multiplication, respectively. The iterators and shapes can be inferred from Fig. 2.
